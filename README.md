# vpmu-patcher

Patches Visual Pinball X tables to run on the [VPMU](https://github.com/VPMUnleashed/vpmu) plugin.

> **Early release.** The new tables pass VPX's integrity check and their scripts compile, but they
> have had little or no play-testing. Please report what works and what does not.

## Use

1. Download `vpmu-patcher-windows-x64.zip` from the Releases page and unzip it. Nothing else needs
   installing.
2. In a terminal in that folder, run it on your table:

   ```
   .\vpmu-patcher.exe "C:\Tables\Medieval Madness\Medieval Madness.vpx"
   ```

3. Play the new `... (VPMU).vpx` it writes beside your table. Your original is not changed.

To play, you also need a VPX version with plugin support, the VPMU plugin installed and enabled, and
your own ROM set for the game. This tool includes no ROMs or tables.

| Option | |
|---|---|
| `-n`, `--dry-run` | report the changes, write nothing |
| `--set <set>` | choose the ROM set, e.g. `ccr_117` |
| `--map <file>` | convert a table with no ROM using this map |
| `--rom <zip>` | the ROM set to convert with |
| `--modsol` | set `UseVPMModSol = 2` (lamp fades); check the flashers afterwards |
| `--link-dmd` | link DMD flashers that have no LINK to VPMU's display |
| `--script-out <file>` | also save the new script, to review it |
| `-o <file>`, `-f` | output name; overwrite it |

The table's `.directb2s`, `.ini`, `.nix` and `.pov` files are copied to match the new name. If a `.vbs`
with the table's name is beside it, that script is the one used, as it is the one VPX runs.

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
rules. This needs a *map* saying which table object stands for which switch and light.

Built in: **John Wick Legend** (JPSalas & marty), with `jw_102`. Put `jw_102.zip` in `pinmame\roms`
beside the table, or give `--rom`. In the game, **End** opens the coin door, **7 8 9 0** are the
service buttons and the lockbar key is the Action Button.

### Your own maps

Maps are Pinball Asset Decryptor's `*.shadow.json` format. Use one with `--map`, or put it in a `maps`
folder beside `vpmu-patcher.exe`, where its `detect` words pick the table and it comes before the
built-in ones. Add `"vpmu": {"set": "..."}` to name the ROM set, or give `--set`.

> **A map contains VBScript that ends up in your table and runs on your PC. Only use maps you trust.**

Other games are untested. Some of that project's maps depend on its own controller, which this tool
does not replace; it warns about the cases it can detect.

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
by David Vanderburgh (MIT): the maps, the script generator and the table writer, copied unchanged into
`vpmu_patcher/upstream/` and `vpmu_patcher/maps/`.

MIT; see [LICENSE](LICENSE). The release lists what it bundles in `THIRD-PARTY-LICENSES.txt`. This is
an independent project, not affiliated with VPMU, Visual Pinball, Pinball Asset Decryptor or any
pinball manufacturer.
