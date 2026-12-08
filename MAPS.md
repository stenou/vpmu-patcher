# Writing a map

A map is a JSON file saying which part of a table stands for which switch, coil and light of the real
machine. Name it `*.shadow.json` and use it as described in
[Tables without a built-in map](README.md#tables-without-a-built-in-map). Add `-n` to try it without
writing anything.

To use drag and drop instead, put the map in a `maps` folder beside `vpmu-patcher.exe` and include
`vpmu.set`. The map's `detect` words pick the table, and your maps come before the built-in ones.

Start small, with just enough to start a game and serve a ball, then add to it.

## 1. Check the table can be converted

- VPMU lists the game as a Stern SPIKE 2 title. To make its ROM set from your own SD card image, use the
  VPMU repository's `rom-builder`:
  `.\Build-RomSet.ps1 -Image <card>.sdcard.raw -OutDir <folder>`.
- The table's script has a `cGameName`, loads `controller.vbs`, and has `SolLFlipper` and `SolRFlipper`
  subs.
- The table has a drain kicker, a ball release kicker and a timer (usually `PulseTimer`).

## 2. List what the machine has

This needs this repository and Python 3, but no extra packages. Run it in the repository folder with
your ROM set:

```
python -c "from vpmu_patcher import rom; d = rom.read(r'C:\path\jw_102.zip'); [print('switch id', i, ' number', n, name) for i, (n, name) in sorted(d.switches.items())]; [print('coil', list(a), ' number', n) for a, n in sorted(d.coils.items())]; [print('lamp', list(a), ' number', n, name) for a, (n, name) in sorted(d.leds.items())]" > devices.txt
```

A map uses the **switch id**, and the **`[node, index]`** pair of a coil or lamp. The tool turns them
into the machine's own numbers. Do not share `devices.txt`: it comes from the game's software.

## 3. Find the table's object names

Open the table in the VPX editor and click each trigger, target, kicker and light to read its name.
The script (`--script-out` saves a copy) shows which `..._Hit` subs belong to what.

## 4. Write the map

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

## 5. Test it

Convert with your map, adding `-f` to overwrite your previous attempt. Add switches
and lamps a few at a time; VPX's `vpinball.log` lists the switches and coils the game saw.

For more map features (locks, drop targets, adding triggers or lights the table lacks), read the
built-in `john_wick_pro.shadow.json` and the notes at the top of `vpmu_patcher/upstream/vpxshadow.py`.
Not all of them have been tried with VPMU.

To build your map into the tool, add it to `vpmu_patcher/maps/` and open a pull request. Never include
ROMs or tables.

## Table sounds

A conversion silences the table's own music, voices and effects, and keeps the playfield's noises. It
judges by name, so a themed effect can slip through. Silence it by listing it in the map's
`mute_sounds`, using the name in the VPX editor's Sound Manager or in the script's `PlaySound` calls.

Some upstream maps depend on Pinball Asset Decryptor's own controller, which this tool does not replace;
it warns about the cases it can detect.
