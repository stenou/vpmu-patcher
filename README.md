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

   A table with no ROM ([converting](#converting-tables-with-no-rom)) needs it **before you
   run the tool**. A table already built on a ROM ([patching](#patching-tables-built-on-a-rom)) needs it
   only to play, and can use PinMAME's own `roms` folder instead.
3. Drag the table onto `vpmu-patcher.exe`, or run it from a terminal:

   ```
   .\vpmu-patcher.exe "C:\Tables\My Table\My Table.vpx"
   ```

4. Play the new `My Table (VPMU).vpx` beside your table. Your original is not changed.

## Converting: tables with no ROM

Some tables are scripted recreations of a Stern SPIKE 2 game, with no ROM. The tool can wire them to run
the real game's code instead. This is experimental, and needs a *map* that says which part of the table
stands for which switch and light.

### Tables with a built-in map

Nothing more to do: follow [Use](#use) with the ROM set shown. These maps are the `.json` files in the
`maps` folder beside `vpmu-patcher.exe`.

| Table | ROM set |
|---|---|
| Deadpool by JPSalas (6.10 and 7.01) | `dpool_116` |
| Godzilla Limited Edition 2.6 by marty02 | `godzilla_116h` |
| John Wick Legend by JPSalas & marty | `jw_102` |
| Jurassic Park Pro Le 4.02 by JPSalas & marty (its T-Rex does not move) | `jpark_116h` |

In the game, **End** opens the coin door, **7 8 9 0** are the service buttons and the lockbar key is the
Action Button.

### Tables without a built-in map

1. **Get a map.** Open
   [Pinball Asset Decryptor's maps](https://github.com/davidvanderburgh/pinball-asset-decryptor/tree/main/tools/spike2_emu/vpx),
   click the `.shadow.json` file for your game, and use **Download raw file**. Save it beside
   `vpmu-patcher.exe`. No map for your game? [Write your own](MAPS.md).
2. **Find your ROM set's name** in [VPMU's list of games](https://github.com/VPMUnleashed/vpmu#readme),
   for example `dpool_116` for Deadpool Pro. Put that zip in `pinmame\roms` beside the table.
3. **Convert.** In a terminal in the tool's folder, give it your table, the map and the set's name:

   ```
   .\vpmu-patcher.exe "C:\Tables\My Table\My Table.vpx" --map deadpool_pro.shadow.json --set dpool_116
   ```

4. **Play** the new `My Table (VPMU).vpx`. A map made for another version of the table, or one you see
   warnings from, may leave some shots or lights not working.

> **A map contains code that ends up in your table and runs on your PC. Only use maps you trust.**

## Patching: tables built on a ROM

These need no map: follow [Use](#use). It works for:

- Chicago Gaming remakes and FunHouse on `WPC.VBS` tables: Attack From Mars, Cactus Canyon, Medieval
  Madness, Monster Bash, FunHouse. The table is moved to the remake's ROM set (`afmr_100`, `ccr_115`,
  `mmr_300`, `mbr_103`, `fh2_11`).
- Tables already using `spike2.vbs` or `cgc.vbs`: anything missing is filled in. SPIKE 2 trough,
  flipper end-of-stroke and mech switches are not set up.

Other ROM tables are refused, as VPMU does not run those machines.

## Options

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
