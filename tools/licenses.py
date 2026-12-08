"""Writes THIRD-PARTY-LICENSES.txt for what the built program bundles. Usage: licenses.py <out>"""
import os
import sys
from importlib import metadata

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
NAMES = ("olefile", "pycryptodome", "pywin32", "pyinstaller")


def text(path):
    with open(path, encoding="utf-8", errors="replace") as f:
        return f.read()


def section(title, body):
    return "%s\n%s\n%s\n%s\n" % ("=" * 78, title, "=" * 78, body.strip() + "\n")


out = ["Software bundled with vpmu-patcher, with its licences.\n",
       section("Pinball Asset Decryptor (table maps and script generator)",
               text(os.path.join(ROOT, "vpmu_patcher", "upstream", "LICENSE"))),
       section("Python %s" % sys.version.split()[0], text(os.path.join(sys.base_prefix, "LICENSE.txt")))]
for name in NAMES:
    dist = metadata.distribution(name)
    found = [f for f in dist.files or []
             if f.name.lower().startswith(("license", "copying", "notice"))]
    body = "\n".join(text(f.locate()) for f in found) or (
        "Licence: %s\n%s" % (dist.metadata.get("License") or dist.metadata.get("License-Expression"),
                             dist.metadata.get("Home-page") or ""))
    out.append(section("%s %s" % (name, dist.version), body))

with open(sys.argv[1], "w", encoding="utf-8") as f:
    f.write("\n".join(out))
