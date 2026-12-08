# vpmu-patcher

Patches Visual Pinball X tables to run on the [VPMU](https://github.com/VPMUnleashed/vpmu) plugin.

> **Early release.** The John Wick and Jurassic Park conversions have had short play tests. Other
> tables have had little or none. Please report what works and what does not.

## Use

You need a VPX version with plugin support, the VPMU plugin installed and enabled, and your own ROM set
for the game. This tool includes no ROMs or tables.

1. Download `vpmu-patcher-windows-x64.zip` from the Releases page and unzip it. Nothing else needs
   installing.
2. Put your ROM set's zip in `pinmame\roms` beside the table:

   ```
   My Table\
     My Table.vpx
     pinmame\
       roms\
         jw_102.zip
   ```

   A table with no ROM ([converting](#converting-tables-with-no-rom-experimental)) needs it **before you
   run the tool**. A table already built on a ROM ([patching](#patching-tables-built-on-a-rom)) needs it
   only to play, and can use PinMAME's own `roms` folder instead.
3. Drag the table onto `vpmu-patcher.exe`, or run it from a terminal:

   ```
   .\vpmu-patcher.exe "C:\Tables\My Table\My Table.vpx"
   ```

4. Play the new `My Table (VPMU).vpx` beside your table. Your original is not changed.

The table's `.directb2s`, `.ini`, `.pov` and `.nix` files are copied or created to match the new name. If
a `.vbs` with the table's name is beside it, that script is used, as it is the one VPX runs.

| Option | |
|---|---|
| `-n`, `--dry-run` | report the changes, write nothing |
| `-o <file>` | name the new table |
| `-f`, `--force` | overwrite an existing new table |
| `--set <set>` | choose the ROM set, e.g. `ccr_117` |
| `--map <file>` | convert using this map |
| `--rom <zip>` | convert using a ROM set kept elsewhere (VPMU still needs it to play) |
| `--modsol` | when patching, set `UseVPMModSol = 2` (lamp fades); check the flashers afterwards |
| `--link-dmd` | when patching, link DMD flashers that have no LINK to VPMU's display |
| `--script-out <file>` | also save the new script, to review it |

## Patching: tables built on a ROM

| Table's system script | Result |
|---|---|
| `WPC.VBS`: Attack From Mars, Cactus Canyon, Medieval Madness, Monster Bash, FunHouse | moved to the remake's set (`afmr_100`, `ccr_115`, `mmr_300`, `mbr_103`, `fh2_11`) |
| `spike2.vbs`, `cgc.vbs` | missing requirements filled in |
| other system scripts | refused: VPMU does not run those machines |

It changes `cGameName` (keeping the old name as `B2ScGameName`), switches to `LoadVPMALT`, sends B2S
and DOF calls to `B2SController`, adds the `PinMAMETimer` and `PulseTimer` timers, checks
`ChangedLamps` with `IsArray` and moves display links to VPMU. It does not set up SPIKE 2 trough,
end-of-stroke or mech switches.

## Converting: tables with no ROM (experimental)

A scripted table of a Stern SPIKE 2 game can be wired to run the real game's code instead of its own
rules. This needs a *map* saying which table object stands for which switch, coil and light.

Built in:

| Table | ROM set |
|---|---|
| Deadpool by JPSalas (6.10 and 7.01) | `dpool_116` |
| John Wick Legend by JPSalas & marty | `jw_102` |
| Jurassic Park Pro Le 4.02 by JPSalas & marty (its T-Rex does not move) | `jpark_116h` |

In a converted game, **End** opens the coin door, **7 8 9 0** are the service buttons and the lockbar
key is the Action Button.

### Other tables

A table with no ROM and no map stops with "this table loads no PinMAME system script".

1. Look for your game in
   [Pinball Asset Decryptor's maps](https://github.com/davidvanderburgh/pinball-asset-decryptor/tree/main/tools/spike2_emu/vpx)
   (`*.shadow.json`), or [write one](#writing-a-map).
2. Try it without writing anything, naming the map and ROM set:

   ```
   .\vpmu-patcher.exe "My Table.vpx" --map deadpool_pro.shadow.json --set dpool_116 -n
   ```

3. Run the same command without `-n`, then play the new table.

To use drag and drop instead, put the map in a `maps` folder beside `vpmu-patcher.exe` and add its ROM
set to the map, for example `"vpmu": {"set": "dpool_116"},`. The map's `detect` words pick the table, and
your maps come before the built-in ones.

> **A map contains VBScript that ends up in your table and runs on your PC. Only use maps you trust.**

Warnings about missing objects or switch names can mean the map was made for another version of the
table. Some upstream maps depend on that project's own controller, which this tool does not replace; it
warns about the cases it can detect.

### Table sounds

A conversion silences the table's own music, voices and effects, and keeps the playfield's noises. It
judges by name, so a themed effect can slip through. Silence it by listing it in the map's
`mute_sounds`, using the name in the VPX editor's Sound Manager or in the script's `PlaySound` calls.

## Writing a map

Start small, with just enough to start a game and serve a ball, then add to it.

### 1. Check the table can be converted

- VPMU lists the game as a Stern SPIKE 2 title. To make its ROM set from your own SD card image, use the
  VPMU repository's `rom-builder`:
  `.\Build-RomSet.ps1 -Image <card>.sdcard.raw -OutDir <folder>`.
- The table's script has a `cGameName`, loads `controller.vbs`, and has `SolLFlipper` and `SolRFlipper`
  subs.
- The table has a drain kicker, a ball release kicker and a timer (usually `PulseTimer`).

### 2. List what the machine has

This needs this repository and Python 3, but no extra packages. Run it in the repository folder with
your ROM set:

```
python -c "from vpmu_patcher import rom; d = rom.read(r'C:\path\jw_102.zip'); [print('switch id', i, ' number', n, name) for i, (n, name) in sorted(d.switches.items())]; [print('coil', list(a), ' number', n) for a, n in sorted(d.coils.items())]; [print('lamp', list(a), ' number', n, name) for a, (n, name) in sorted(d.leds.items())]" > devices.txt
```

A map uses the **switch id**, and the **`[node, index]`** pair of a coil or lamp. The tool turns them
into the machine's own numbers. Do not share `devices.txt`: it comes from the game's software.

### 3. Find the table's object names

Open the table in the VPX editor and click each trigger, target, kicker and light to read its name.
The script (`--script-out` saves a copy) shows which `..._Hit` subs belong to what.

### 4. Write the map

Save this as `mytable.shadow.json` and replace the values. The numbers shown are John Wick's.

```json
{
  "title": "mytable",
  "detect": ["JOHN WICK Script"],
  "vpmu": {"set": "jw_102"},

  "cabinet": {"start": 1036, "left_flipper": 1065, "right_flipper": 1064,
              "launch": 1034, "launch_key": "LockBarKey", "coin": 1039},

  "trough": {"release": "BallRelease", "drain": "Drain", "balls": 6, "kick": [90, 4],
             "switches": [75, 74, 73, 72, 71, 70, 76]},

  "plunger": {"lane_trigger": "swPlungerRest", "lane_switch": 66, "autoplunge": "plungerIM"},

  "switches": {
    "sw1": {"id": 59, "event": "hit", "name": "LEFT OUTLANE"},
    "LeftSlingShot": {"id": 68, "event": "slingshot", "name": "LEFT SLINGSHOT"}
  },

  "solenoids": {
    "1": {"coil": [8, 1], "name": "TROUGH", "callback": "bsTrough.SolOut"},
    "2": {"coil": [8, 4], "name": "AUTO PLUNGER", "callback": "PadAutoPlunge"}
  },

  "lamps": {
    "Light40": {"leds": [[8, 12]]},
    "Light48": {"leds": [[9, 54], [9, 55], [9, 56]], "rgb": true}
  },

  "retrofit_timers": {"PinMAMETimer": {"clone": "PulseTimer", "interval_ms": 1}},

  "neuter": ["BallRelease.CreateBall", "BallRelease.Kick"],
  "quiet_subs": []
}
```

| Key | What to put |
|---|---|
| `detect` | text found in this table's script and no other |
| `vpmu.set` | the ROM set to run |
| `cabinet` | **1000 + the switch id** of Start, the two flipper buttons, the Action Button and Left Coin |
| `trough` | the ids of Trough 1 to 6, then Trough Jam; `kick` is the release direction and strength |
| `plunger` | the shooter lane trigger and its id; `autoplunge` is the table's impulse plunger |
| `switches` | object name to id. `event` is `hit`, `hold` (stays on while the ball is there), `spin` or `slingshot` |
| `solenoids` | any unused number (not 34, 36, 46 or 48), the coil's address and what it does on the table |
| `saucers` | a kicker that holds a ball: `"MyKicker": {"switch": id, "dir": 150, "power": 10}`, with a solenoid whose callback is `bsMyKicker.SolOut` |
| `lamps` | light name to its lamp. Give `rgb` inserts their red, green and blue in that order |
| `neuter` | script text that creates or launches balls, which the machine now does |
| `quiet_subs` | the table's own light shows and rules, so they stop fighting the game |

Name the slingshot and bumper switches with `SLING` or `BUMPER` in them: the tool uses that to turn
them off when the game does.

### 5. Test it

Convert as in [Other tables](#other-tables), adding `-f` to overwrite your previous attempt. Add switches
and lamps a few at a time; VPX's `vpinball.log` lists the switches and coils the game saw.

For more map features (locks, drop targets, adding triggers or lights the table lacks), read the
built-in `john_wick_pro.shadow.json` and the notes at the top of `vpmu_patcher/upstream/vpxshadow.py`.
Not all of them have been tried with VPMU.

To build your map into the tool, add it to `vpmu_patcher/maps/` and open a pull request. Never include
ROMs or tables.

## Sharing patched tables

A patched table is still its authors' work. Ask them before passing it on.

## Building

Windows, Python 3.13:

```
python -m pip install -r requirements-build.txt
python -m unittest discover -s tests -t .
.\tools\build.ps1
```

## Credits and licence

Converting is built on [Pinball Asset Decryptor](https://github.com/davidvanderburgh/pinball-asset-decryptor)
by David Vanderburgh (MIT): the maps, the script generator and the table writer, copied into
`vpmu_patcher/upstream/` and `vpmu_patcher/maps/`.

MIT; see [LICENSE](LICENSE). The release lists what it bundles in `THIRD-PARTY-LICENSES.txt`. This is
an independent project, not affiliated with VPMU, Visual Pinball, Pinball Asset Decryptor or any
pinball manufacturer.
