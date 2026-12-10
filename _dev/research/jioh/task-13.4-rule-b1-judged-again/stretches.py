"""The second reading's remaining instances, traced to their cause: written after the second reading's diagnostics
were read, to trace the rows they left.

For every row of `diagnostics/terms.csv` where a cap, LOTTERY or EDF acts and a thread holding a scored wake was itself
in the batch class (`own` > 0), the term's serving thread (`paths.scored`) is read in the run's trace: each stretch in
which it is in rule B1's batch class — its CPU since the last reset at least the running configuration's slice, reset
at an `x_block` and at a `ready(cause=wake)` line written while it holds the lane (stage AI) — with the configuration
in force when it crossed the slice, the stretch's wall time and CPU, the preemptions and the cap parks of the thread
inside it, and the request it lies in: the k-th `ready(cause=wake)` line completes the k-th WAIT or WAIT_UNTIL in
program order (docs/harness/metrics.md §11, items 1–2), and the request's CPU is the RUNs from that WAIT to the next.
Where that WAIT is a WAIT_UNTIL, the lag is the line's time less its recorded time: how far behind its recorded
timeline the thread was when the request began.

    python3 -I stretches.py --runs <runs_dir>/<experiment>/runs.csv --terms second/diagnostics/ --out second/

Writes `stretches.csv`, one row per stretch. No latency value, miss count, record or score is computed or written."""

import argparse
import csv
import gzip
import json
import pathlib
import sys
from concurrent.futures import ProcessPoolExecutor

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import paths  # noqa: E402

FIFO_SLICE_US = 10000
FIELDS = ("set", "workload_id", "run", "term", "own", "parked", "thread", "stretch", "algorithm", "cap", "slice_us",
          "cross_us", "end_us", "wall_us", "cpu_us", "request_cpu_us", "one_request", "lag_us", "preempts",
          "cap_parks")


def requests(program):
    """The CPU of each request: the RUNs after the k-th WAIT or WAIT_UNTIL, up to the next; and each wait's op."""
    waits, cpu = [], []
    for op in program:
        if op["op"] in ("WAIT", "WAIT_UNTIL"):
            waits.append(op)
            cpu.append(0)
        elif op["op"] == "RUN" and cpu:
            cpu[-1] += op["us"]
    return waits, cpu


def trace(job):
    row, run_dir, wf = job
    f = paths.load(wf)
    terms = paths.terms_of(paths.scoring_spec(), row["workload_id"], row["core"] or None)
    tid = [t for t in paths.scored(f, terms) if t["key"] == row["term"]][0]["end"][0]
    waits, req = requests(f["tasks"][tid]["program"])
    sched = json.loads((run_dir / "schedule.json").read_text())["schedule"]
    cfg, slice_us = None, FIFO_SLICE_US
    burst, run, k, kstart, cross, pre, parks, lag = 0, None, -1, -1, None, 0, 0, None
    out = []

    def close(t):
        nonlocal cross
        if cross is not None:
            rc = req[kstart] if 0 <= kstart < len(req) else None
            out.append({**{x: row[x] for x in ("set", "workload_id", "run", "term", "own", "parked")}, "thread": tid,
                        "stretch": len(out), "algorithm": cfg["algorithm"], "cap": cfg.get("batch_bandwidth_cap"),
                        "slice_us": slice_us, "cross_us": cross, "end_us": t, "wall_us": t - cross, "cpu_us": burst,
                        "request_cpu_us": rc, "one_request": int(rc == burst), "lag_us": lag, "preempts": pre,
                        "cap_parks": parks})
        cross = None

    def add(d):
        nonlocal burst, cross
        if cross is None and burst < slice_us <= burst + d:
            cross = now - (burst + d - slice_us)
        burst += d

    with gzip.open(run_dir / "trace.jsonl.gz", "rt") as fh:
        for line in fh:
            e = json.loads(line)
            ev, now = e["event"], e.get("t")
            if ev == "config_applied":
                cfg = sched[e["index"]]["config"]
                p = cfg["params"]
                slice_us = p.get("timeslice_us") or p.get("residual_timeslice_us") or FIFO_SLICE_US
                continue
            if e.get("task") != tid:
                continue
            if ev == "run_start":
                run = now
            elif ev == "run_end":
                add(now - run)
                run = None
                pre += e["reason"] == "preempt"
            elif ev == "x_block":
                close(now)
                burst, pre, parks = 0, 0, 0
            elif ev == "x_cap_park" and e.get("in"):
                parks += cross is not None
            elif ev == "ready" and e.get("cause") == "wake":
                k += 1
                if run is not None:          # a WAIT met at once: the request ends here
                    add(now - run)
                    run = now
                    close(now)
                    burst, pre, parks = 0, 0, 0
                kstart = k
                w = waits[k] if k < len(waits) else None
                lag = now - w["t"] if w and w["op"] == "WAIT_UNTIL" else None
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--runs", required=True)
    ap.add_argument("--terms", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--workers", type=int, default=4)
    args = ap.parse_args()
    runs_csv = pathlib.Path(args.runs)
    core = {w: None for w, _ in paths.core_files()}
    files = {w: p for w, p in paths.core_files()}
    for w, p, c in paths.tuning_files():
        files[w], core[w] = p, c
    jobs = []
    for s in ("core", "tuning"):
        for r in csv.DictReader(open(pathlib.Path(args.terms) / f"terms.{s}.csv")):
            if (r["algorithm"] == "MLFQ" and r["cap"] == "none") or not int(r["own"] or 0):
                continue
            r["core"] = core[r["workload_id"]] or ""
            jobs.append((r, runs_csv.parent / r["workload_id"] / r["run"], files[r["workload_id"]]))
    rows = []
    with ProcessPoolExecutor(args.workers) as ex:
        for i, out in enumerate(ex.map(trace, jobs, chunksize=1)):
            rows += out
            print(f"[{i + 1}/{len(jobs)}] {jobs[i][0]['workload_id']}/{jobs[i][0]['run']}", file=sys.stderr, flush=True)
    out = pathlib.Path(args.out)
    out.mkdir(parents=True, exist_ok=True)
    paths.write_csv(out / "stretches.csv", rows, FIELDS)


if __name__ == "__main__":
    main()
