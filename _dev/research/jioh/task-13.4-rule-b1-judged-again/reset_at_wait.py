"""13.4's measurement for the change to rule B1 (spec decision 8, as amended 2026-12-09), committed before it is run.

The change measured: rule B1's counter — a task's CPU since its last voluntary block (the batch-class memo §3; the
simulator's `batch()`, simulator/src/sim.cpp) — also resets at every WAIT the task completes without blocking, its
wake already pending on the channel or in the mailbox (stage X's `ready(cause=wake)` line inside an occupancy).

Read only on the boot-default runs: the core set's `fixed` runs and the tuning set's `boot@…` runs. The boot default
(`harness/boot-defaults/ostep.json`, MLFQ with `batch_bandwidth_cap` null) has no cap and no class share, so nothing in
those runs acts on the class: the trace is the one either counter would give, and each task's batch-class CPU under
both counters is read exactly from it.

One class quantity and nothing else — no latency value, no miss count, no record or score: per run and application
instance, the CPU, the batch-class CPU under today's counter (`batch_now_us`, as `diagnose.py` reads it) and under the
changed counter (`batch_reset_us`), and whether the instance is a scored application of the file (`scored`: the
entity of one of its latency terms, `input_latency`, `app_latency` or a `job` term on an application).

    python3 -I reset_at_wait.py --runs <runs_dir>/<experiment>/runs.csv --out reset/ [--workers N]

Writes `reset/instances.csv.gz`."""

import argparse
import collections
import csv
import gzip
import json
import pathlib
import sys
from concurrent.futures import ProcessPoolExecutor

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import diagnose  # noqa: E402
import paths  # noqa: E402

FIELDS = ("set", "workload_id", "run", "instance", "scored", "tasks", "cpu_us", "batch_now_us", "batch_reset_us")
SCORED_METRICS = ("input_latency", "app_latency", "job")


def boot_default_run(run):
    return run == "fixed" or run.startswith("boot@")


def analyse(job):
    set_, wid, run, run_dir, workload_file, core = job
    run_dir = pathlib.Path(run_dir)
    f = paths.load(workload_file)
    tasks = f["tasks"]
    periodic = paths.periodic(f)
    scored = {t["entity"] for t in paths.terms_of(paths.scoring_spec(), wid, core) if t["metric"] in SCORED_METRICS}
    schedule = json.loads((run_dir / "schedule.json").read_text())["schedule"]
    slice_us = diagnose.slice_of(schedule[0]["config"])

    now, reset = collections.Counter(), collections.Counter()         # each counter, by task
    cpu, bnow, breset = collections.Counter(), collections.Counter(), collections.Counter()
    running = {}                                                         # task -> the start of its open part

    def charge(task, t):
        """The open part of an occupancy up to t, under both counters."""
        s = running[task]
        d = t - s
        cpu[task] += d
        if task not in periodic:
            b0, r0 = now[task], reset[task]
            bnow[task] += max(0, (b0 + d) - max(b0, slice_us))
            breset[task] += max(0, (r0 + d) - max(r0, slice_us))
        now[task] += d
        reset[task] += d
        running[task] = t

    for e in diagnose.stream(run_dir / "trace.jsonl.gz"):
        ev = e.get("event")
        t = e.get("t")
        task = e.get("task")
        if ev == "run_start":
            running[task] = t
        elif ev == "run_end":
            if task not in running:
                continue
            charge(task, t)
            del running[task]
            if e.get("reason") == "block":
                now[task] = reset[task] = 0
        elif ev == "x_block":
            now[task] = reset[task] = 0
        elif ev == "ready" and e.get("cause") == "wake" and task in running:
            charge(task, t)                                              # a WAIT completed without a block
            reset[task] = 0
        elif ev == "config_applied":
            slice_us = diagnose.slice_of(schedule[e["index"]]["config"])

    rows = collections.defaultdict(lambda: [0, 0, 0, 0])
    for task in cpu:
        inst = diagnose.instance(task, tasks)
        r = rows[inst]
        r[0] += 1; r[1] += cpu[task]; r[2] += bnow[task]; r[3] += breset[task]
    return [{"set": set_, "workload_id": wid, "run": run, "instance": inst, "scored": int(inst in scored),
             "tasks": n, "cpu_us": c, "batch_now_us": b, "batch_reset_us": br}
            for inst, (n, c, b, br) in sorted(rows.items())]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--runs", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--workers", type=int, default=4)
    args = ap.parse_args()
    jobs = [j for j in diagnose.jobs_of(args.runs) if boot_default_run(j[2])]
    rows = []
    with ProcessPoolExecutor(args.workers) as ex:
        for done, (r, job) in enumerate(zip(ex.map(analyse, jobs, chunksize=1), jobs), 1):
            rows += r
            print(f"[{done}/{len(jobs)}] {job[1]}/{job[2]}", file=sys.stderr, flush=True)
    out = pathlib.Path(args.out)
    out.mkdir(parents=True, exist_ok=True)
    rows.sort(key=lambda r: (r["set"], r["workload_id"], r["run"], r["instance"]))
    with gzip.open(out / "instances.csv.gz", "wt", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=FIELDS, lineterminator="\n")
        w.writeheader()
        w.writerows(rows)


if __name__ == "__main__":
    main()
