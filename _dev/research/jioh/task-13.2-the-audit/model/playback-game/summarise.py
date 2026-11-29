#!/usr/bin/env python3
"""Tabulate records.py's per-repeat JSON outputs (out/<label>-r<k>.json) per label, as ranges over the repeats.

summarise.py OUT_DIR
"""
import glob
import json
import os
import sys


def get(d, path):
    for k in path.split("."):
        if d is None:
            return None
        d = d.get(k) if isinstance(d, dict) else None
    return d


FIELDS = ["cpu_share", "tree_threads", "cpus_ms", "demand.share_k_ge.1", "demand.share_k_ge.2", "demand.share_k_ge.3",
          "demand.mean_k_when_any", "demand.max_k", "running.share_ge.2", "running.share_ge.3", "running.max",
          "tree_busy_stretch_ms.p99", "tree_busy_stretch_ms.max", "tree_busy_stretch_ms.n_ge_10ms",
          "tree_busy_stretch_ms.n_ge_100ms", "saturated_seconds", "per_second_cpu.max",
          "ref.woken_by", "ref.sch_delay_ms.p99", "ref.sch_delay_ms.max", "ref.interval_ms.p50", "ref.interval_ms.p99",
          "ref.in_saturated_seconds.sch_delay_ms.p99", "ref.in_saturated_seconds.sch_delay_ms.max",
          "ref.in_saturated_seconds.interval_ms.p99", "ref.in_saturated_seconds.interval_ms.max",
          "cycles.n", "cycles.period_ms", "cycles.work_ms.mean", "cycles.work_ms.max", "cycles.ref_share_of_work",
          "cycles.last_segment_end_from_start_ms.p50", "cycles.work_over_period_share",
          "cycles.in_saturated_seconds.cycles", "cycles.in_saturated_seconds.work_over_period",
          "per_process.n", "per_process.k_ge_2_max", "per_process.k_ge_2_over_k_ge_1_max",
          "per_process.max_stretch_ms", "per_process.threads"]


def main():
    by = {}
    for f in sorted(glob.glob(os.path.join(sys.argv[1], "*.json"))):
        label = os.path.basename(f).rsplit("-r", 1)[0]
        by.setdefault(label, []).append(json.load(open(f)))
    for label, runs in by.items():
        print(f"## {label} ({len(runs)} repeats: {', '.join(str(r.get('repeat')) for r in runs)})")
        for fld in FIELDS:
            vals = [get(r, fld) for r in runs]
            if all(v is None for v in vals):
                continue
            nums = [v for v in vals if isinstance(v, (int, float))]
            if nums and len(nums) == len(vals):
                print(f"  {fld}: {min(nums)} – {max(nums)}")
            else:
                print(f"  {fld}: " + " | ".join(json.dumps(v) for v in vals))
        tl = {}
        for r in runs:
            for k, v in (r.get("thread_longest_wake_ms") or {}).items():
                tl[k] = max(tl.get(k, 0), v)
        print("  thread_longest_wake_ms (max over repeats): " +
              ", ".join(f"{k} {v}" for k, v in sorted(tl.items(), key=lambda kv: -kv[1])[:6]))
        tc = {}
        for r in runs:
            for k, v in (r.get("thread_cpu_ms") or {}).items():
                tc[k] = tc.get(k, 0) + v / len(runs)
        tot = sum(tc.values()) or 1
        print("  thread CPU share of the tree (mean): " +
              ", ".join(f"{k} {v / tot:.3f}" for k, v in sorted(tc.items(), key=lambda kv: -kv[1])[:8]))
        g = {}
        for r in runs:
            for e in r.get("wake_graph_top") or []:
                g[(e["waker"], e["wakee"])] = g.get((e["waker"], e["wakee"]), 0) + e["n"] / len(runs)
        print("  wake graph (mean per repeat, top 10): " +
              "; ".join(f"{a}->{b} {n:.0f}" for (a, b), n in sorted(g.items(), key=lambda kv: -kv[1])[:10]))


if __name__ == "__main__":
    main()
