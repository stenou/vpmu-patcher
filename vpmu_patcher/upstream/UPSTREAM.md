# Copied from Pinball Asset Decryptor

`vpxfile.py`, `vpxshadow.py`, `vpxsounds.py` and `../maps/*.shadow.json` are unchanged copies from
<https://github.com/davidvanderburgh/pinball-asset-decryptor> (`tools/spike2_emu/vpx/`),
commit e89d7da0216b65e85f78bdc696514e38f6e77eb3. MIT licence, see `LICENSE` here.

One exception: `../maps/jurassic_park_le.shadow.json` has two keys added here, `vpmu` and
`mute_sounds`. Keep them when replacing it with a newer copy.

Do not edit the others: change `../convert.py` instead, so a newer copy can be dropped in.
