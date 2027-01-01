---
name: add-table
description: Add support for a new Visual Pinball table (a .vpx plus the game's SD card image or ROM set) to vpmu-patcher, and install the converted table. Use when the user gives a .vpx and asks for it to be supported or converted for VPMU.
---

# Add a table to vpmu-patcher

1. **Find the ROM set name** in VPMU's README table of games (`https://github.com/VPMUnleashed/vpmu`). The
   code version matters: the user's SD card image names it (e.g. `1_19_0` is `bksor_119h` for the LE).
2. **Find a map.** Upstream's are in `davidvanderburgh/pinball-asset-decryptor`, `tools/spike2_emu/vpx/`
   (raw files from raw.githubusercontent.com). Copy it to `maps/`, add `"vpmu": {"set": "<set>"}`, and note
   it in `vpmu_patcher/upstream/UPSTREAM.md`. No map: see `MAPS.md`. WPC, S11, `spike2.vbs` and `cgc.vbs` tables
   need no map (see `script.py`).
3. **Build the ROM set** from the `.sdcard.raw` with a fresh clone of the VPMU repo, in a new scratchpad folder:
   `powershell -NoProfile -ExecutionPolicy Bypass -File scripts\spike2\Build-Spike2RomSet.ps1 -Image <raw> -OutDir <dir>`.
   It checks the ROM CRCs. `.claude/settings.local.json` may need a permission rule for it.
4. **Convert a copy** of the table in the scratchpad, with `pinmame\roms\<set>.zip` beside it:
   `python run.py <copy> --script-out <file.vbs> -f`. Without `--map`, it finds the map by its `detect` words.
5. **Fix what fails in `vpmu_patcher/convert.py`**, not in upstream files, and add a test. Read the new script:
   VPMU's start (`script.START`; the plugin adds spike2.vbs there) must come after controller.vbs and
   `Const cGameName`, and before any code that uses core.vbs classes. The script must not load core.vbs itself:
   the plugin then adds nothing. VPMU moves the motor toys and closes their switches (`toy_rules` in its
   `spike2_devices.cpp`), so the table must not. A table with its own loader subs instead of `controller.vbs`
   (Sword of Rage) is handled by `_own_loader`.
6. **Test the converted copy** before installing (load the `improve-vpx-table` skill for the paths). Run the
   visuals skill's `capture.py` with Blender's Python (`-I -B`) on the converted table, with `pinmame\roms\<set>.zip`
   beside it, then read only the lines this launch added to `%APPDATA%\VPinballX\10.9\vpinball.log`
   (note its line count first):
   - good: `Game found: name=<set>`, the ROM files loading, `Offering the table's script the spike2 system script`, no `vbscript` error
     lines (a `MsgBox` line is not an error: see below), and a playfield image with its lights on;
   - ignore: `ledcontrol.vbs`/`GlobalPlugIn.vbs` not found, `RegRead`/`RegWrite ... not implemented`, PuP
     "Screen not found" (the capture copy has no `pupvideos`), `Unknown game setting 'volume'`;
   - the table's own loader copy may log a `MsgBox` about registry settings: it comes from the original table;
   - a script error here means a convert.py fix, so go back to step 5.
   Capture is attract mode only. It cannot start a game, so it does not test flippers, Start, the plunger,
   trough, kickers or switches. Say so, and give the user this list to try: the machine's display, flippers
   (and the upper flipper on an LE), Start, plunger and ball release, slingshots, bumpers, targets. Failures
   show in `vpinball.log` as the switches the game saw.
7. **Install** into `C:\vpinball\tables\<table name> (VPMU)\` (see CLAUDE.md).
8. **Finish:** README table row, version bump, tests pass. Commit only if asked.
