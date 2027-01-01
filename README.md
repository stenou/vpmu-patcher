# vpmu-patcher

Makes a copy of a Visual Pinball X table that runs the real game on the
[VPMU](https://github.com/VPMUnleashed/vpmu) plugin.

## Use

### 1. Check your table is supported

| Your table | ROM set you need |
|---|---|
| Deadpool by JPSalas 7.01 | `dpool_116` |
| Godzilla Limited Edition 2.6 by marty02 | `godzilla_116h` |
| Godzilla Pro Colour and B&W Mod 1.0 by Desdinova | `godzilla_116` |
| John Wick Legend by JPSalas & marty | `jw_102` |
| Foo Fighters (Original 2025) 7.0.0 by JPSalas (a Pro table; untested) | `ff_105` |
| Jurassic Park Pro Le 4.02 by JPSalas & marty (the T-Rex does not move) | `jpark_116h` |
| Star Wars LE 0.8 VR TFC MOD by TreeFarmerCharlie (untested; from Llyrric's Pro layout) | `swars_131h` |
| Black Knight: Sword of Rage LE by Vinch52 & Meakin68 (untested) | `bksor_119h` |
| Attack From Mars, Cactus Canyon, Medieval Madness, Monster Bash or FunHouse, built on `WPC.VBS` | `afmr_100`, `ccr_115`, `mmr_300`, `mbr_103` or `fh2_11` |
| Tales of the Arabian Nights, built on `WPC.VBS` (untested) | `totanr_0992` |
| Whirlwind, built on `S11.VBS` (untested) | `whirltc_070` |
| A table already made for `spike2.vbs` or `cgc.vbs` | the one it names |

Not listed? See [Other tables](#other-tables).

### 2. Get ready

- VPX 10.9 or newer, with the VPMU plugin 1.2.16 or newer installed and enabled.
- Your own ROM set. This tool includes no ROMs or tables;
  [VPMU explains how to make a set](https://github.com/VPMUnleashed/vpmu#making-a-rom-set).
- `vpmu-patcher-windows-x64.zip` from the Releases page, unzipped. Nothing needs installing.

### 3. Put the ROM set beside your table

Make the folders `pinmame\roms` next to the table and put the ROM zip there. Do not unzip it.

```
My Table\
  My Table.vpx
  pinmame\
    roms\
      jw_102.zip
```

### 4. Drag your table onto `vpmu-patcher.exe`

A window shows what it did. Press Enter to close it.

### 5. Play the new table

Open `My Table (VPMU).vpx`, in the same folder. Your original table is not changed.

## If it does not work

| The window says | What to do |
|---|---|
| `converting this table needs ....zip` | put that ROM set in `pinmame\roms` beside the table ([step 3](#3-put-the-rom-set-beside-your-table)) |
| `this table loads no PinMAME system script` | there is no built-in map for this table: see [Other tables](#other-tables) |
| `this table loads ... VPMU only runs tables built on ...` | VPMU does not run this table's machine |
| `... exists; use --force to replace it` | delete or rename the earlier `(VPMU)` table, then try again |

### VPMU says the table's script is out of date

VPMU 1.2.16 changed how a table starts it, and will stop supporting the old way.

- **Converted by vpmu-patcher 0.2.12 or older:** convert your original table again, and use the new copy.
- **Any other table:** drag it onto `vpmu-patcher.exe`. The new copy starts the new way.

## Other tables

A table of a Stern SPIKE 2 game that has no ROM can be converted if you have a *map* for it. A map says
which part of the table is which switch and light of the real machine. This is experimental.

> **A map contains code that ends up in your table and runs on your PC. Only use maps you trust.**

1. **Get a map.** Open
   [Pinball Asset Decryptor's maps](https://github.com/davidvanderburgh/pinball-asset-decryptor/tree/main/tools/spike2_emu/vpx),
   click the `.shadow.json` file for your game, and use **Download raw file**. Save it beside
   `vpmu-patcher.exe`, not in the `maps` folder. No map for your game? [Write one](MAPS.md).
2. **Find the ROM set's name** in [VPMU's list of games](https://github.com/VPMUnleashed/vpmu#readme),
   and put that zip in `pinmame\roms` beside your table.
3. **Convert.** Drag and drop does not work for this. Open a terminal in the tool's folder and give it your
   table, the map and the set's name. For example, with the Iron Maiden map:

   ```
   .\vpmu-patcher.exe "C:\Tables\Iron Maiden\Iron Maiden.vpx" --map iron_maiden_le.shadow.json --set iron_118h
   ```

4. **Play** the new table.

Not every map works:

- A map fits one particular table and version. With another, shots or lights may not work.
- Maps for Batman, Foo Fighters, Jaws and Rush convert, but some mechanisms will not work.
- Maps for Spike 1 and Spooky games are refused, and downloaded `.vpxmap.json` files are not supported.

## Options

For use from a terminal.

| Option | |
|---|---|
| `-n`, `--dry-run` | report the changes, write nothing |
| `-o <file>` | name the new table |
| `-f`, `--force` | overwrite an existing new table |
| `--set <set>` | choose the ROM set |
| `--map <file>` | convert using this map |
| `--rom <zip>` | convert using a ROM set kept elsewhere (VPMU still needs it to play) |
| `--modsol` | for `WPC.VBS`, `S11.VBS`, `spike2.vbs` and `cgc.vbs` tables: lamp fades (`UseVPMModSol = 2`) |
| `--link-dmd` | for the same tables: link unlinked DMD flashers to VPMU's display |
| `--script-out <file>` | also save the new script, to review it |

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
`vpmu_patcher/upstream/` and `maps/`.

MIT; see [LICENSE](LICENSE). The release lists what it bundles in `THIRD-PARTY-LICENSES.txt`. This is
an independent project, not affiliated with VPMU, Visual Pinball, Pinball Asset Decryptor or any
pinball manufacturer.
