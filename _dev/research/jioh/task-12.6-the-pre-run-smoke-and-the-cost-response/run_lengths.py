#!/usr/bin/env python3
"""Each task's CPU runs between possible voluntary blocks, read off a compiled core file's programs (the dataset's
designs; the pair review's appended section, 12.6 spec, decision 10). A run is the sum of consecutive `RUN`s up to
the next `WAIT`, `SLEEP`, `TIMER` or `FORK`; each of those is counted as a block, though a `WAIT` whose wake is
already pending does not block (`simulator/src/sim.cpp`, B1) — so a task's real runs are at least these, and the
share of its CPU in runs of at least a slice is a lower bound on the share it spends in the batch class at that slice
(rule B1 of docs/memos/2026-09-09-batch-class-rule-for-the-simulator.md). A periodic `LOOP` body is read once. An
orchestrator's spawned children (its `spawn_table`) are pooled into one line, `<id>/children`. Run from the
repository root:

    run_lengths.py FILE_ID ... [--coreset DIR]"""
import argparse
import json
import pathlib

BLOCKS = {"WAIT", "SLEEP", "TIMER", "FORK"}
SLICES_MS = (10, 20, 50, 100)


def runs(program):
    out, cur = [], 0
    for op in program:
        if op["op"] == "RUN":
            cur += op["us"]
        elif op["op"] == "LOOP":
            out += runs(op["body"])
        elif op["op"] in BLOCKS:
            if cur:
                out.append(cur)
            cur = 0
    if cur:
        out.append(cur)
    return out


def pct(xs, q):
    xs = sorted(xs)
    return xs[min(len(xs) - 1, int(q * len(xs)))] if xs else 0


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("files", nargs="+")
    ap.add_argument("--coreset", default="dataset/build/coreset-single")
    a = ap.parse_args()
    head = "| file | task | class | CPU (s) | runs | p50 (ms) | p99 (ms) | max (ms) | " + " | ".join(
        f"CPU in runs ≥ {s} ms" for s in SLICES_MS) + " |"
    print(head)
    print("|" + "---|" * (8 + len(SLICES_MS)))
    for fid in a.files:
        doc = json.loads((pathlib.Path(a.coreset) / f"{fid}.workload.json").read_text())
        lines = []
        for e in doc["events"]:
            if e.get("op") != "arrive" or not e.get("program"):
                continue
            lines.append((e["id"], e.get("declared_class", "normal"), runs(e["program"])))
            if e.get("spawn_table"):
                lines.append((f"{e['id']}/children", e.get("declared_class", "normal"),
                              [r for c in e["spawn_table"] for r in runs(c["program"])]))
        for tid, cls, rs in lines:
            tot = sum(rs)
            if not tot:
                continue
            share = [sum(r for r in rs if r >= s * 1000) / tot for s in SLICES_MS]
            print(f"| `{fid}` | `{tid}` | {cls} | {tot / 1e6:.2f} | {len(rs)} | "
                  f"{pct(rs, .5) / 1000:.1f} | {pct(rs, .99) / 1000:.1f} | {max(rs) / 1000:.1f} | "
                  + " | ".join(f"{x:.2f}" for x in share) + " |")


if __name__ == "__main__":
    main()
