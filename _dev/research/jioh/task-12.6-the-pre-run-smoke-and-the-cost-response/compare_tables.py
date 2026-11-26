#!/usr/bin/env python3
"""The re-read against the first freeze (12.6 spec, decision 3): per row of the two calibrated tables, whether its
default configuration and each entry changed, and for each change whether the earlier point is out of the pick under
the widened exclusion — its own run failed on some scored tuning file — or, the earlier point surviving, the entry
followed the row's new cap or the row changed through its tie set. Reads the two tables' bytes and the points file's `out` column alone; no quantity.

    compare_tables.py --before TABLE --after TABLE [--procedure YAML] [--points-dir DIR]"""
import argparse
import pathlib
import sys

import yaml

REPO = pathlib.Path(__file__).resolve().parents[4]
sys.path.insert(0, str(REPO / "harness" / "tools"))
from harness import search, tuning  # noqa: E402


def point_of(row, algorithm, by_key):
    cfg = {"algorithm": algorithm, "batch_bandwidth_cap": row["batch_bandwidth_cap"],
           "params": row["entries"][algorithm]["params"]}
    return by_key[search.config_key(search.canonical(cfg))]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--before", required=True)
    ap.add_argument("--after", required=True)
    ap.add_argument("--procedure", default=str(REPO / "harness/experiments/calibrated-table-tuning.yaml"))
    ap.add_argument("--points-dir", default=str(REPO / "harness/experiments/calibrated-table-tuning"))
    a = ap.parse_args()
    plan = tuning.plan(tuning.load_procedure(a.procedure), REPO, verify_bytes=False)
    pts = tuning.read_points(tuning.output_file(a.points_dir, "points.csv"))
    scored = [w for c, fs in plan.cells.items() if plan.scored(c) for w in fs]
    failed = {p.id: sorted({w for w in scored if pts[w][p.id]["out"]}) for p in plan.points}
    by_key = {p.key: p.id for p in plan.points}
    before = yaml.safe_load(open(a.before))["rows"]
    after = yaml.safe_load(open(a.after))["rows"]
    print("| row | what | before | after | the earlier point |")
    print("|---|---|---|---|---|")
    counts = {"default": 0, "entry": 0}
    for b, n in zip(before, after):
        assert (b["mode"], b["background_wanted"]) == (n["mode"], n["background_wanted"])
        row = f"{b['mode']}/{str(b['background_wanted']).lower()}"
        changes = []
        bd, nd = point_of(b, b["default"], by_key), point_of(n, n["default"], by_key)
        if bd != nd:
            changes.append(("default", bd, nd))
        for alg in b["entries"]:
            if alg in (b["default"], n["default"]):
                continue
            bp, np_ = point_of(b, alg, by_key), point_of(n, alg, by_key)
            if bp != np_ or b["entries"][alg] != n["entries"][alg]:
                changes.append((f"{alg} entry", bp, np_))
        for what, bp, np_ in changes:
            counts["default" if what == "default" else "entry"] += 1
            fs = failed[bp]
            cells = ", ".join(sorted({f.rsplit("-", 1)[0] for f in fs}))
            if bp == np_:
                why = "the same point; its justification changed"
            elif fs:
                why = f"out: failed on {len(fs)} scored file(s) ({cells})"
            elif what != "default" and b["batch_bandwidth_cap"] != n["batch_bandwidth_cap"]:
                why = "survives: the row's cap changed, the entry read at the new cap"
            else:
                why = "survives: changed through its tie set"
            print(f"| {row} | {what} | `{bp}` | `{np_}` | {why} |")
    print(f"\n{counts['default']} default(s) changed, {counts['entry']} non-default entr(ies) changed.")


if __name__ == "__main__":
    sys.exit(main())
