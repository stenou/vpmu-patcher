# vpmu-patcher

Copies a VPX table so it runs the real game on the VPMU plugin. Python 3.13, Windows. Tests:
`python -I -m unittest discover -s tests -t .` (needs `pip install -r requirements.txt`).
Run the tool from source: `python run.py <table.vpx> [--map <file>] [--set <set>] [-n] [-f]`.

- `vpmu_patcher/upstream/` and `maps/*.json` are copies of Pinball Asset Decryptor's files. Do not edit them to
  change behaviour: change `vpmu_patcher/convert.py` instead. The only edits allowed are keys added to a map
  (`vpmu`, `mute_sounds`, `swap_lamps`), each listed in `vpmu_patcher/upstream/UPSTREAM.md`.
- Never put ROMs, SD card images, `devices.tsv` or tables in the repo. ROM sets are the makers' software.
- A release bumps `__version__` in `vpmu_patcher/__init__.py`. Commit only when asked.
- `.claude/settings.local.json` is personal and not committed.

## The user's machine

- Converted tables go in `C:\vpinball\tables\<original table name> (VPMU)\`: the `.vpx` and `.nix` named the
  same, and the ROM zip in `pinmame\roms` beside them. The folder name is the table's name.
- Downloaded files stay in `C:\Users\steve\Downloads` and are untrusted: work on copies in the scratchpad.
- For anything about how a table plays or looks, use the `improve-vpx-*` skills (user-level).

## Adding a table

See the `add-table` skill.
