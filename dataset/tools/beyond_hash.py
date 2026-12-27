#!/usr/bin/env python3
"""Which files change beyond the library's hash, and which demands move, against HEAD.

Every artifact pins the library by its git blob hash (wlc/library.py, `git_blob_hex`) in its `meta`, so any edit to
archetypes.yaml changes every artifact's bytes. The manifest also pins each artifact without its `meta` (`bodies`).
After compile.py: the files whose bodies are not HEAD's, those only one of the two holds among them, and each demand
that differs from HEAD's.

beyond_hash.py   (from dataset/)
"""

import json
import subprocess


def moved(head, new):
    """{file: (HEAD's value, the new one)} for every value that differs, None where one of the two holds no such
    file."""
    return {k: (head.get(k), new.get(k)) for k in sorted({*head, *new}) if head.get(k) != new.get(k)}


def main():
    head = json.loads(subprocess.check_output(["git", "show", "HEAD:./build.manifest.json"]))
    new = json.load(open("build.manifest.json"))
    bodies, demands = moved(head.get("bodies", {}), new["bodies"]), moved(head["demand"], new["demand"])
    print(f"{len(bodies)} of {len(new['bodies'])} files change beyond the library's hash")
    for rel in bodies:
        print(f"  {rel}")
    print(f"{len(demands)} demands move")
    for rel, (old, now) in demands.items():
        print(f"  {rel}: {old} -> {now}")


if __name__ == "__main__":
    main()
