#!/usr/bin/env python3
"""The held-out files and the 72 allowed files (12.1 spec, decision 2), each file's rows, read from the build.

    python3 allowed.py            # writes allowed-files.json beside this script and prints the summary

Held out: the nine judging files the configuration search did not run, their variant files and `c2-p2a-idle`
(the Phase 12 spec of `308922a7`, decision 3). Allowed: every other core-set file and variant — the ten judging files the search ran,
their variants, and the core files outside the judging set. A file's rows are the (mode, background_wanted) of its
ground-truth segments."""
import json
import pathlib
import re

REPO = pathlib.Path(__file__).resolve().parents[4]
BUILD = REPO / "dataset" / "build" / "coreset-single"
SEARCH = ["c7-transcode", "c7-gaming", "c1-transcode", "c7-dev", "c7-video-edit", "c7-compile", "c1-render",
          "c7-photo", "c7-ml-train", "c7-render"]
HELD_JUDGING = ["c2-p1a", "c2-p2a", "c2-p2b", "c2-p3a", "c1-compile", "c1-ml-train", "c7-browsing", "c7-office",
                "c7-meeting"]


def stem(key):
    return re.sub(r"^coreset-single/|\.workload\.json$", "", key)


def main():
    core = sorted(stem(k) for k in json.loads((REPO / "dataset" / "build.manifest.json").read_text())["artifacts"])
    variants = {stem(k): stem(a["base"]) for k, a in
                json.loads((REPO / "dataset" / "build.variants.manifest.json").read_text())["artifacts"].items()}
    held = set(HELD_JUDGING) | {v for v, b in variants.items() if b in HELD_JUDGING} | {"c2-p2a-idle"}
    files = []
    for f in core + sorted(variants):
        if f in held:
            continue
        segs = json.loads((BUILD / f"{f}.workload.json").read_text())["ground_truth"]
        files.append({"workload_id": f, "base": variants.get(f),
                      "group": "searched" if f in SEARCH else ("variant" if f in variants else "other"),
                      "rows": [[s["mode"], s.get("attributes", {}).get("background_wanted")] for s in segs]})
    out = {"held_out": sorted(held), "allowed": files}
    (pathlib.Path(__file__).parent / "allowed-files.json").write_text(json.dumps(out, indent=1) + "\n")
    groups = {g: sum(1 for f in files if f["group"] == g) for g in ("searched", "variant", "other")}
    print(f"held out {len(held)}; allowed {len(files)}: {groups}")


if __name__ == "__main__":
    main()
