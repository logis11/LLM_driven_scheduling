#!/usr/bin/env python3
"""Check every downloaded asset this group uses against its sha256: dataset/meas-releases.yaml's entry, or — for a
release no carried tag names (meas-ci-2026-09-14, the unpinned D3 campaign) — the digest GitHub's API reports
(`gh release view <tag> --json assets`, passed here as --digest NAME=SHA).

verify.py SOURCES_DIR [--digest RELEASE/NAME=SHA ...]
"""
import argparse
import hashlib
import os

import yaml

USED = {"meas-ci-2026-09-18": ["meas-playback-six.zip"],
        "meas-ci-2026-09-20": ["meas-playback-webrtc.zip"],
        "meas-ci-2026-09-14": ["meas-playback.zip"],
        "meas-ci-desktop-2026-10-05b": [f"meas-desktop-chrome-hidden-r{k}-full-{r}.zip" for k, r in
                                        [(1, 37281847886), (2, 37282164033), (3, 37281847886), (4, 37281764593),
                                         (5, 37281847886)]],
        "meas-ci-desktop-2026-09-20": [f"meas-desktop-{a}-r{k}.zip" for a in ("element", "steam") for k in (1, 2, 3)]}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("sources")
    ap.add_argument("--digest", action="append", default=[])
    a = ap.parse_args()
    known = {}
    for tag, rels in yaml.safe_load(open("dataset/meas-releases.yaml"))["campaigns"].items():
        for rel in rels:
            for asset in rel["assets"]:
                known[(rel["release"], asset["name"])] = asset["sha256"]
    for d in a.digest:
        k, v = d.split("=")
        rel, name = k.split("/")
        known[(rel, name)] = v
    for rel, names in USED.items():
        for name in names:
            p = os.path.join(a.sources, rel, name)
            if not os.path.exists(p):
                print(f"MISSING {rel}/{name}")
                continue
            h = hashlib.sha256()
            with open(p, "rb") as f:
                for chunk in iter(lambda: f.read(1 << 20), b""):
                    h.update(chunk)
            want = known.get((rel, name))
            print(f"{'OK' if want == h.hexdigest() else 'MISMATCH'} {rel}/{name} {h.hexdigest()}"
                  f"{'' if want else ' (no recorded digest)'}")


if __name__ == "__main__":
    main()
