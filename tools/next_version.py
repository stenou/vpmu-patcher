"""Print the next release version, chosen by semver from the commits since the last v* tag.

    python tools/next_version.py [--bump major|minor|patch]

Conventional Commits decide the level: `type!:` or a BREAKING CHANGE footer is major, `feat:` is
minor, anything else is patch. While the major version is 0, everything shifts down one level
(breaking is minor, feat is patch) so a breaking change does not jump to 1.0.0 by accident;
pass --bump major to do that on purpose.
"""
import argparse
import re
import subprocess
import sys

LEVELS = ("patch", "minor", "major")


def git(*args):
    return subprocess.run(["git", *args], capture_output=True, text=True, check=True).stdout


def last_tag():
    try:
        return git("describe", "--tags", "--abbrev=0", "--match", "v[0-9]*").strip()
    except subprocess.CalledProcessError:
        return None


def level_of(messages, major):
    """The bump the commit messages call for."""
    level = 0
    for msg in messages:
        subject = msg.splitlines()[0] if msg.strip() else ""
        if re.match(r"^\w+(\([^)]*\))?!:", subject) or re.search(r"^BREAKING[ -]CHANGE:", msg, re.M):
            level = max(level, 2)
        elif re.match(r"^feat(\([^)]*\))?:", subject):
            level = max(level, 1)
    return max(level - 1, 0) if major == 0 else level


def bump(version, level):
    major, minor, patch = version
    if level == 2:
        return (major + 1, 0, 0)
    if level == 1:
        return (major, minor + 1, 0)
    return (major, minor, patch + 1)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--bump", choices=("auto",) + LEVELS[::-1], default="auto")
    args = ap.parse_args()

    tag = last_tag()
    current = tuple(int(n) for n in tag[1:].split(".")) if tag else (0, 0, 0)
    if args.bump == "auto":
        messages = [m for m in git("log", "--no-merges", "--format=%B%x00", f"{tag}..HEAD" if tag else "HEAD").split("\0") if m.strip()]
        if not messages:
            sys.exit(f"no commits since {tag}: nothing to release")
        level = level_of(messages, current[0])
    else:
        level = LEVELS.index(args.bump)
    print("%d.%d.%d" % bump(current, level))


if __name__ == "__main__":
    main()
