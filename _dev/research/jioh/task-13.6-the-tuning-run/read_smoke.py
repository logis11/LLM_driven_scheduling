#!/usr/bin/env python3
"""The smoke's reading (13.6 spec, decisions 3 and 5): from `smoke/smoke.json` alone — no term, no score — the stop
of decision 5 (a failed guard of the pinned guard spec, or a wait over 30 s by any of the four readings of
`simulator/tools/wait_check.py`, under the boot default on any scored tuning file), the waits between 15 s and 30 s
(listed, to 인경민 in the memo), and decision 3's projection: the tool's upper wall projection — each file's one
measured run standing for every one of its runs, counted cold — against 80 hours, and the memory the run's pools
hold at once, each pool's workers at its largest file's peak, against the machine's. Writes `smoke-reading.json`
and `smoke-reading.md` beside this file. Exit 1 when decision 5's stop holds."""
import json
import os
import pathlib
import subprocess
import sys

import yaml

HERE = pathlib.Path(__file__).resolve().parent
REPO = HERE.parents[3]
MACHINE = REPO / "runs" / "calibrated-table-second-tuning.machine.yaml"
LIMIT_US, LIST_US, WALL_H = 30_000_000, 15_000_000, 80


def main():
    smoke = json.loads((HERE / "smoke" / "smoke.json").read_text())
    machine = yaml.safe_load(MACHINE.read_text())
    sys.path.insert(0, str(REPO / "harness" / "tools"))
    from harness import tuning
    plan = tuning.plan(tuning.load_procedure(REPO / "harness/experiments/calibrated-table-second-tuning.yaml"), REPO)
    scored = {w for c, ws in plan.cells.items() if plan.scored(c) for w in ws}
    files = smoke["files"]
    failed = [{"workload_id": f["workload_id"], "guards_failed": f["guards_failed"]} for f in files
              if f["guards_failed"] and f["workload_id"] in scored]
    over = [f for f in files if f["longest_wait_us"] > LIMIT_US and f["workload_id"] in scored]
    band = [{k: f[k] for k in ("workload_id", "mode", "background_wanted", "longest_wait_us", "wait_kind", "wait_task")}
            for f in files if LIST_US <= f["longest_wait_us"] <= LIMIT_US]
    heavy = {w for w in scored if plan.workloads[w].stat().st_size >= machine["heavy_mb"] * (1 << 20)}
    light_rss = max((f["peak_rss_mb"] for f in files if f["workload_id"] in scored - heavy), default=0)
    heavy_rss = max((f["peak_rss_mb"] for f in files if f["workload_id"] in heavy), default=0)
    mem_mb = machine["workers"] * light_rss + (machine["heavy_workers"] * heavy_rss if heavy else 0)
    total_mb = int(subprocess.run(["sysctl", "-n", "hw.memsize"], capture_output=True, text=True).stdout) >> 20
    p = smoke["projection"]
    hours = p["wall_seconds_estimate"] / 3600
    doc = {"runs": smoke["runs"], "wall_seconds": smoke["wall_seconds"],
           "stop": bool(failed or over), "guard_failures": failed,
           "waits_over_30s": [{k: f[k] for k in ("workload_id", "longest_wait_us", "wait_kind", "wait_task")}
                              for f in over],
           "waits_15_to_30s": band,
           "projection": {**p, "wall_hours": round(hours, 1), "within_80h": hours <= WALL_H},
           "memory": {"light_workers": machine["workers"], "light_peak_rss_mb": light_rss,
                      "heavy_workers": machine["heavy_workers"], "heavy_peak_rss_mb": heavy_rss,
                      "heavy_mb": machine["heavy_mb"], "heavy_files": len(heavy),
                      "pools_at_once_mb": mem_mb, "machine_mb": total_mb}}
    (HERE / "smoke-reading.json").write_text(json.dumps(doc, indent=1) + "\n")
    lines = ["# 13.6 — the smoke's reading", "",
             f"{smoke['runs']} runs under the boot default in {smoke['wall_seconds']} s wall; read for guards, waits "
             "and cost alone, no term opened.", "",
             f"- **Decision 5's stop**: {'holds' if doc['stop'] else 'does not hold'} — {len(failed)} scored file(s) "
             f"with a failed guard, {len(over)} with a wait over 30 s.",
             f"- **Waits between 15 s and 30 s** (to 인경민 in the memo): {len(band) or 'none'}."]
    lines += [f"  - `{b['workload_id']}`: {b['longest_wait_us']} µs, {b['wait_kind']}, task `{b['wait_task']}`"
              for b in band]
    lines += [f"- **Decision 3's projection**: {p['runs']} runs, {p['run_seconds']} run-seconds at the boot "
              f"default's times ({p['heavy_files']} heavy files); at {p['workers']} workers and {p['heavy_workers']} "
              f"heavy worker(s) about {round(hours, 1)} h wall against 80 h — "
              f"{'within' if hours <= WALL_H else 'over'}; {p['kept_bytes']} bytes kept.",
             f"- **Memory**: {machine['workers']} light workers at {light_rss} MB and {machine['heavy_workers']} "
             f"heavy at {heavy_rss} MB (heavy at {machine['heavy_mb']} MB and over, {len(heavy)} files) — about "
             f"{mem_mb} MB at once against the machine's {total_mb} MB."]
    (HERE / "smoke-reading.md").write_text("\n".join(lines) + "\n")
    print("\n".join(lines))
    return 1 if doc["stop"] else 0


if __name__ == "__main__":
    sys.exit(main())
