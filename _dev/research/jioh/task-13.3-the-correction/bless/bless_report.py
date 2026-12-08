#!/usr/bin/env python3
"""The third bless's report (13.3 spec, decision 26; plan step 12): over every manifest under dataset/ — the core
set's, the 78 sensitivity variants', the tuning set's and the five generated sets' — against the manifests the
branch's base committed (the second bless, 2026-11-21): the artifacts added and removed, those whose bytes change
beyond the library's hash (dataset/tools/beyond_hash.py's rule), the segment utilizations that move, and the build's
sizes.

    bless_report.py <worktree> [--base REF] [--out FILE]     (after `make -C dataset dataset variants generated
                                                              tuning-set`, before the manifests are committed)
"""
import argparse
import json
import pathlib
import subprocess
import sys

MANIFESTS = ["build.manifest.json", "build.variants.manifest.json", "build.tuning-set.manifest.json",
             "build.transition-grid.manifest.json", "build.return-grid.manifest.json",
             "build.flap-stress.manifest.json", "build.distractor-grid.manifest.json",
             "build.familiarity-ladder.manifest.json"]


def sha(entry):
    return entry if isinstance(entry, str) else entry["sha256"]


def util(d):
    return None if d is None else d.get("utilization")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("worktree")
    ap.add_argument("--base", default="HEAD")
    ap.add_argument("--out", default=str(pathlib.Path(__file__).resolve().parent / "bless-report.json"))
    a = ap.parse_args()
    D = pathlib.Path(a.worktree) / "dataset"
    sys.path.insert(0, str(D / "tools"))
    from beyond_hash import beyond_hash
    git = lambda *x: subprocess.check_output(["git", *x], cwd=D).decode()
    new_blob = git("hash-object", "archetypes.yaml").strip()
    old_blob = git("rev-parse", f"{a.base}:./archetypes.yaml").strip()
    out = {"base": git("rev-parse", "--short", a.base).strip(),
           "library_blob": {"base": old_blob, "working_tree": new_blob}, "manifests": {}}
    for name in MANIFESTS:
        head = json.loads(git("show", f"{a.base}:./{name}"))
        new = json.loads((D / name).read_text())
        built, sizes = {}, {}
        for rel in new["artifacts"]:
            b = (D / "build" / rel).read_bytes()
            built[rel] = b
            sizes[rel] = len(b)
        head_hashes = {rel: sha(e) for rel, e in head["artifacts"].items()}
        moved = beyond_hash(built, head_hashes, new_blob, old_blob)
        del built
        hd, nd = head.get("demand") or {}, new.get("demand") or {}
        moves = {k: [util(hd.get(k)), util(v)] for k, v in nd.items() if util(hd.get(k)) != util(v)}
        wl = {k: v for k, v in sizes.items() if k.endswith(".workload.json")}
        big = max(wl, key=wl.get) if wl else None
        rec = {"artifacts": len(new["artifacts"]), "artifacts_base": len(head["artifacts"]),
               "added": sorted(set(new["artifacts"]) - set(head["artifacts"])),
               "removed": sorted(set(head["artifacts"]) - set(new["artifacts"])),
               "beyond_hash": len(moved), "beyond_hash_files": moved if len(moved) < 60 else moved[:60],
               "utilization_moves": len(moves),
               "utilization_moves_largest": sorted(((k, v) for k, v in moves.items() if None not in v),
                                                   key=lambda kv: -abs(kv[1][1] - kv[1][0]))[:10],
               "bytes": sum(sizes.values()), "workload_bytes_largest": [big, wl.get(big)]}
        out["manifests"][name] = rec
        print(f"{name}: {rec['artifacts']} artifacts (base {rec['artifacts_base']}, +{len(rec['added'])} "
              f"-{len(rec['removed'])}), {rec['beyond_hash']} beyond the library's hash, {rec['utilization_moves']} "
              f"utilizations move, {rec['bytes'] / 1e9:.2f} GB, largest {big} {wl.get(big)}", flush=True)
    pathlib.Path(a.out).write_text(json.dumps(out, indent=1) + "\n")
    return 0


if __name__ == "__main__":
    sys.exit(main())
