import os
import struct
import tempfile
import unittest

import pythoncom
from win32com import storagecon

from vpmu_patcher import cli, convert, rom, script, table  # noqa: F401 (cli: it must at least import)
import vpxfile

WPC = "\r\n".join([
    "Option Explicit",
    "Const UseVPMModSol = 2",
    "'Const cGameName = \"mm_10\"",
    "Const cGameName=\"mm_109b\" 'rom",
    "ExecuteGlobal GetTextFile(\"controller.vbs\")",
    "LoadVPM \"03060000\", \"WPC.VBS\", 3.50",
    "Sub Table1_exit():Controller.Pause = False:Controller.Stop:End Sub",
    "Sub Hit : DOF 101, DOFOn : Controller.B2SSetData 1, 1 : End Sub", ""])
HEAD = 'Const cGameName = "mm_109"\nLoadVPM "", "WPC.VBS", 3.5\n'


class Script(unittest.TestCase):
    def test_converts_a_wpc_table(self):
        p = script.patch(WPC)
        self.assertEqual(p.set, "mmr_300")
        for expected in ["Const cGameName=\"mmr_300\" 'rom", "'Const cGameName = \"mm_10\"",
                         'Const B2ScGameName = "mm_109b"', 'LoadVPMALT "", "WPC.VBS", 3.50',
                         "Function VPMUController()", "Sub DOF(DOFevent, State) : DOFALT",
                         "Controller.Stop : vpmuStopB2S:End Sub", "B2SController.B2SSetData 1, 1"]:
            self.assertIn(expected, p.script)
        self.assertEqual(p.warnings, [])
        self.assertEqual(p.script.count("\n"), p.script.count("\r\n"))
        self.assertLess(p.script.index('ExecuteGlobal "Sub LoadVPinMAME'), p.script.index("LoadVPMALT"))

    def test_patching_twice_changes_nothing_more(self):
        once = script.patch(WPC)
        self.assertEqual(script.patch(once.script).script, once.script)

    def test_set_can_be_chosen(self):
        text = 'Const cGameName = "cc_13"\nLoadVPM "", "WPC.VBS", 3.5\n'
        self.assertEqual(script.patch(text, "ccr_117").set, "ccr_117")

    def test_refuses_what_it_cannot_run(self):
        for text in ['Const cGameName = "rush"\nLoadEM\n',
                     'Const cGameName = "x"\nLoadVPM "", "sam.vbs", 3.1\n',
                     'Const cGameName = "tz_92"\nLoadVPM "", "WPC.VBS", 3.1\n']:
            with self.assertRaises(script.Refused, msg=text):
                script.patch(text)

    def test_spike2_tables_keep_their_set_and_controller(self):
        p = script.patch('Const cGameName = "dpool_116"\nConst swTilt = 91\n'
                         'LoadVPM "", "spike2.vbs", 3.61\n')
        self.assertEqual(p.set, "dpool_116")
        self.assertNotIn("VPMUController", p.script)
        self.assertIn("spike2.vbs declares this: Const swTilt = 91", p.script)

    def test_guards_unchecked_changed_lamps_only(self):
        unchecked = HEAD + "  chg = Controller.ChangedLamps\n  For i = 0 To UBound(chg)\n"
        self.assertIn("  If Not IsArray(chg) Then chg = Array()", script.patch(unchecked).script)
        checked = HEAD + "chg = Controller.ChangedLamps\nIf Not IsEmpty(chg) Then\n"
        self.assertNotIn("IsArray", script.patch(checked).script)

    def test_modsol_is_opt_in(self):
        text = 'Const cGameName = "mb_106b"\nConst UseVPMModSol = 1\nLoadVPM "", "WPC.VBS", 3.5\n'
        self.assertIn("UseVPMModSol = 1", script.patch(text).script)
        self.assertIn("UseVPMModSol = 2", script.patch(text, modsol=True).script)


def record(tag, payload=b""):
    return vpxfile.biff_record(tag, payload)


def make_table(path, script_bytes, items):
    """The least of a .vpx: version, GameData, items and a matching signature."""
    gamedata = (record("SEDT", struct.pack("<i", len(items)))
                + record("CODE", struct.pack("<I", len(script_bytes)) + script_bytes) + record("ENDB"))
    mode = storagecon.STGM_CREATE | storagecon.STGM_READWRITE | storagecon.STGM_SHARE_EXCLUSIVE
    root = pythoncom.StgCreateDocfile(path, mode, 0)
    stg = root.CreateStorage("GameStg", mode, 0, 0)

    def put(name, data):
        stream = stg.CreateStream(name, mode, 0, 0)
        stream.Write(data)

    put("Version", struct.pack("<i", 1080))
    put("GameData", gamedata)
    for i, item in enumerate(items):
        put("GameItem%d" % i, item)
    put("MAC", b"\0" * 16)
    del stg, root
    vpxfile.write_patched(path, path + ".signed")      # signs it
    os.replace(path + ".signed", path)


class Table(unittest.TestCase):
    def test_writes_a_table_that_reads_back_and_verifies(self):
        link = b"ctrl://PinMAME/display?id=0"
        flasher = (struct.pack("<i", 20) + record("NAME", vpxfile.wide("Screen"))
                   + record("LINK", struct.pack("<I", len(link)) + link) + record("ENDB"))
        with tempfile.TemporaryDirectory() as folder:
            source, output = os.path.join(folder, "in.vpx"), os.path.join(folder, "out.vpx")
            make_table(source, b"old caf\xe9", [flasher])
            with open(source, "rb") as f:
                untouched = f.read()

            t = table.Table(source)
            self.assertEqual((t.script, t.encoding), ("old caf\xe9", "latin-1"))
            streams, items, changes, warnings = table.plan_items(t.vpx.items)
            self.assertEqual(len(changes), 3)
            table.write(source, output, gamedata=t.gamedata_with("new caf\xe9"),
                        new_items=items, streams=streams)

            done = vpxfile.VpxTable(output)
            self.assertTrue(done.verify())
            self.assertEqual(done.gamedata_field("CODE")[4:], b"new caf\xe9")
            self.assertEqual(done.item_count(), 3)
            self.assertEqual([done.item_info(d)[1] for d in done.items],
                             ["Screen", "PinMAMETimer", "PulseTimer"])
            self.assertIn(b"ctrl://VPMU/display?id=0", done.items[0])
            done.ole.close()
            with open(source, "rb") as f:
                self.assertEqual(f.read(), untouched)


class Convert(unittest.TestCase):
    def devices(self):
        d = rom.Devices()
        d.switches = {36: (93, "Start Button"), 75: (20, "Trough 1")}
        d.coils = {(8, 1): 1}
        return d

    def test_translates_switch_ids_to_the_machines_numbers(self):
        tail = ("Controller.Switch(1036) = True : vpmTimer.PulseSw 1075\n"
                "bsTrough.InitSw 0,1075,0\nController.Switch(9009) = True")
        self.assertEqual(convert.renumber(tail, self.devices()),
                         "Controller.Switch(93) = True : vpmTimer.PulseSw 20\n"
                         "bsTrough.InitSw 0,20,0\nController.Switch(swUp) = True")
        with self.assertRaises(convert.ConvertError):
            convert.renumber("vpmTimer.PulseSw 1099", self.devices())

    def test_translates_coils_and_reports_missing_ones(self):
        m = {"solenoids": {"9": {"coil": [8, 1]}, "46": {"coil": [8, 0]},
                           "5": {"coil": [9, 9], "name": "CAR"}}}
        missing = convert.translate_coils(m, self.devices())
        self.assertEqual(sorted(m["solenoids"]), ["1", "46"])
        self.assertEqual(len(missing), 1)

    def test_upper_flipper_listens_on_its_own_coil(self):
        m = {"solenoids": {"34": {"coil": [8, 7]}}}
        devices = self.devices()
        devices.coils[(8, 7)] = 9
        tail = 'SolCallback(sLRFlipper) = "R"\nSolCallback(sURFlipper) = "U"\n'
        self.assertEqual(convert.upper_flippers(tail, m, devices),
                         'SolCallback(sLRFlipper) = "R"\nSolCallback(9) = "U"\n')

    def test_follows_a_latched_post(self):
        m = {"switch_fakes": {"_": "why", "fork": {"kind": "latch", "up": [9, 4], "down": [9, 3], "switch": 84,
                                                   "callback": "PadForkPost", "name": "FORK"}}}
        devices = self.devices()
        devices.switches[84] = (52, "Fork Up")
        devices.coils.update({(9, 4): 14, (9, 3): 13})
        out = convert.latch_script(m, devices)
        for line in ("Controller.Switch(52) = up", "PadForkPost up", 'SolCallback(14) = "PadUp0"',
                     'SolCallback(13) = "PadDown0"'):
            self.assertIn(line, out)
        del devices.coils[(9, 3)]
        with self.assertRaises(convert.ConvertError):
            convert.latch_script(m, devices)
        self.assertEqual(convert.latch_script({}, devices), "")

    def test_swaps_the_lights_a_later_table_renamed(self):
        def lamps(script):
            m = {"swap_lamps": [{"when": 'myVersion = "7.', "lights": ["Light022", "Light023"]}],
                 "lamps": {"Light022": "left ramp", "Light023": "crossover"}}
            convert.swap_lights(m, script)
            return m["lamps"]

        self.assertEqual(lamps('Const myVersion = "7.0.0"'), {"Light022": "crossover", "Light023": "left ramp"})
        self.assertEqual(lamps('Const myVersion = "0.50"'), {"Light022": "left ramp", "Light023": "crossover"})

    def test_loads_spike2_after_controller_vbs(self):
        head = "\n".join(['Const cGameName = "John_wick_legend"', "LoadCoreFiles", "Sub LoadCoreFiles",
                          '    ExecuteGlobal GetTextFile("core.vbs")', '    If Err Then MsgBox "x"',
                          '    ExecuteGlobal GetTextFile("controller.vbs")', "End Sub",
                          "Sub Table1_Init", "    LoadEM", "End Sub"])
        out = convert.edit_table_part(head, "jw_102").split("\n")
        self.assertIn('Const B2ScGameName = "John_wick_legend"   \' the backglass and DOF name', out)
        self.assertEqual(out[out.index("LoadCoreFiles") + 1], 'LoadVPMALT "", "spike2.vbs", 3.61')
        self.assertNotIn('    ExecuteGlobal GetTextFile("core.vbs")', out)
        self.assertNotIn("    LoadEM", out)

    def test_drops_the_lamp_loop_of_an_already_patched_table(self):
        tail = ("Sub A\nEnd Sub\n'---- the machine's lamps: number 1000 + node\nSub PadLampsInit\nEnd Sub\n"
                "Sub PadDumpLamps(path)\n\tx = 1\nEnd Sub\nSub DMD_StartSplash : End Sub\n"
                "'---- the machine's coils\n")
        self.assertEqual(convert.drop_generated_lamps(tail),
                         "Sub A\nEnd Sub\nSub DMD_StartSplash : End Sub\n'---- the machine's coils\n")

    def test_a_users_map_comes_before_the_built_in_one(self):
        with tempfile.TemporaryDirectory() as folder:
            mine = os.path.join(folder, "mine.shadow.json")
            with open(mine, "w") as f:
                f.write('{"switches": {}, "trough": {}, "detect": ["JOHN WICK"]}')
            built_in = convert.map_folder()
            text = "' JOHN WICK Script JPSalas & marty"
            self.assertEqual(convert.find_map(text, folder), mine)
            self.assertTrue(convert.find_map(text, built_in).endswith("john_wick_pro.shadow.json"))
            self.assertIsNone(convert.find_map("another table", built_in))

    def test_spike2_loads_after_the_games_name(self):
        head = "\n".join(["LoadCoreFiles", "Sub LoadCoreFiles", 'ExecuteGlobal GetTextFile("controller.vbs")',
                          "End Sub", 'Const cGameName = "jpsdeadpool"', ""])
        out = convert.edit_table_part(head, "dpool_116").split("\n")
        self.assertLess(out.index("Const Spike2UseVPMU = True"), out.index('LoadVPMALT "", "spike2.vbs", 3.61'))

    def test_spike2_replaces_a_tables_own_loader(self):
        head = "\n".join(['Const cGameName = "bksor"', "LoadCoreFiles", "Sub LoadCoreFiles", "On Error Resume Next",
                          'ExecuteGlobal GetTextFile("core.vbs")', 'If Err Then MsgBox "no core.vbs"', "End Sub",
                          "Sub LoadVPMALT(a, b, c)", "LoadController(\"VPMALT\")", "End Sub",
                          "Sub LoadVPinMAME", "End Sub", "Sub LoadController(t)", "\tLoadVPinMAME", "End Sub", ""])
        out = convert.edit_table_part(head, "bksor_119h").split("\n")
        self.assertLess(out.index("Const Spike2UseVPMU = True"), out.index('LoadVPMALT "", "spike2.vbs", 3.61'))
        self.assertLess(out.index("On Error Goto 0"), out.index('LoadVPMALT "", "spike2.vbs", 3.61'))
        self.assertIn("Sub PadOldLoadVPinMAME", out)
        self.assertIn('\tLoadVPinMAME "", "spike2.vbs", 3.61', out)

    def test_service_buttons_use_spike2_names(self):
        tail = "Controller.Switch(9008) = True : PadArrow = 9011 : Controller.Switch(9010) = False"
        self.assertEqual(convert.renumber(tail, None),
                         "Controller.Switch(swEnter) = True : PadArrow = swCancel : Controller.Switch(swDown) = False")

    def test_every_shipped_map_names_its_set(self):
        folder = convert.map_folder()
        names = [n for n in os.listdir(folder) if n.endswith(".json")]
        self.assertEqual(len(names), 8)
        for name in names:
            m = convert.load_map(os.path.join(folder, name))
            self.assertTrue(convert.default_set(m) and m.get("detect"), name)

    def test_godzilla_map_matches_only_that_table(self):
        folder = convert.map_folder()
        marty = 'LoadVPM "01000000","SEGA.VBS",3.10\nSet mMagnaSave2 = New cvpmMagnet\nsub magnettimer002_timer()'
        self.assertTrue(convert.find_map(marty, folder).endswith("godzilla_le.vpxmap.json"))
        self.assertIsNone(convert.find_map('LoadVPM "01000000","SEGA.VBS",3.10 \' Godzilla', folder))


if __name__ == "__main__":
    unittest.main()
