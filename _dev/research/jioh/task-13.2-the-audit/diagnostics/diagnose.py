"""The trace diagnostics (13.2 spec, decisions 6-8) over every core file and every tuning file.

Per run and per scored latency term (`input_latency`, `app_latency`; `docs/harness/metrics.md` §6.12, §6.13), inside
the term's window when it has one:
  - the share of the term's latency, summed over its wakes, during which the term's own task held the lane — the
    wake queued behind the task's own earlier work (findings-8-14's `selfwait.py`), over all wakes and over the
    slowest tenth, where the P99 lives;
  - the task's CPU over the whole run and the share of it received while batch class.
Per run also every task's CPU and batch share (for whose the batch class is).

The batch class is rebuilt from the trace by rule B1 (`docs/memos/2026-09-09-batch-class-rule-for-the-simulator.md`
§3, the simulator's `batch()`, `simulator/src/sim.cpp:506-515`): a task is batch class once its CPU since its last
voluntary block reaches the running configuration's slice — `timeslice_us`, EDF's `residual_timeslice_us`, FIFO's
boot default 10 ms (`sim.cpp:934-936`) — the slice read from the run's schedule at each `config_applied`; the count
resets at a `run_end` with reason `block` and at an `x_block`; never for a periodic task (rule B2: a task whose
program, or whose spawn-table entry's program, holds a TIMER — the core and tuning sets carry no WAKE op).

    python3 -I diagnose.py --core OUT.csv [--workers N]       # 129 core files x {fixed, oracle}, runs/rq0-second-gate
    python3 -I diagnose.py --tuning OUT.csv [--workers N]     # runs/audit-tuning-reruns, from its reruns.csv
"""
import argparse
import bisect
import collections
import csv
import gzip
import json
import pathlib
import sys
from concurrent.futures import ProcessPoolExecutor

REPO = pathlib.Path(__file__).resolve().parents[5]
sys.path.insert(0, str(REPO / "harness" / "tools"))
import yaml  # noqa: E402

LATENCY = ("input_latency", "app_latency")
FIELDS = ("set", "workload_id", "condition", "role", "point", "entity", "metric", "window", "wakes", "p99_ms",
          "self_share", "self_share_slowest_tenth", "fg_cpu_s", "fg_batch_share", "fg_periodic", "others")


def slice_of(config):
    a, p = config["algorithm"], config.get("params") or {}
    if a == "EDF":
        return p["residual_timeslice_us"]
    if a == "FIFO":
        return 10000
    return p["timeslice_us"]


def periodic_tasks(workload):
    out = set()
    for e in workload["events"]:
        if e["op"] != "arrive":
            continue
        if any(i["op"] == "TIMER" for i in e.get("program", [])):
            out.add(e["id"])
        for c in e.get("spawn_table") or []:
            if any(i.get("op") == "TIMER" for i in c.get("program", [])):
                out.add(c.get("id") or c.get("sid") or c.get("name"))
    return out


def analyse(job):
    run_dir, workload_file, terms, meta = job
    run_dir = pathlib.Path(run_dir)
    workload = json.loads(pathlib.Path(workload_file).read_text())
    periodic = periodic_tasks(workload)
    schedule = json.loads((run_dir / "schedule.json").read_text())["schedule"]
    entities = {t["entity"] for t in terms}
    occ = collections.defaultdict(list)
    since = collections.defaultdict(int)
    cpu, bcpu = collections.Counter(), collections.Counter()
    running = {}
    slice_us = slice_of(schedule[0]["config"])
    for line in gzip.open(run_dir / "trace.jsonl.gz", "rb"):
        e = json.loads(line)
        ev = e.get("event")
        if ev == "run_start":
            running[e["task"]] = e["t"]
        elif ev == "run_end":
            t = e["task"]
            a = running.pop(t, None)
            if a is None:
                continue
            d = e["t"] - a
            if t in entities:
                occ[t].append((a, e["t"]))
            cpu[t] += d
            if t not in periodic:
                before = since[t]
                since[t] += d
                bcpu[t] += max(0, since[t] - max(before, slice_us))
            if e.get("reason") == "block":
                since[t] = 0
        elif ev == "x_block":
            since[e["task"]] = 0
        elif ev == "config_applied":
            slice_us = slice_of(schedule[e["index"]]["config"])
    recs = collections.defaultdict(list)
    with gzip.open(run_dir / "records.csv.gz", "rt") as f:
        for r in csv.DictReader(f):
            if r["metric"] in LATENCY and r["entity"] in entities:
                recs[(r["entity"], r["metric"])].append((float(r["t"]), float(r["value"])))
    others = sorted(((t, cpu[t]) for t in cpu if t not in entities), key=lambda x: -x[1])[:3]
    others_s = "; ".join(f"{t} {c / 1e6:.1f}s b{bcpu[t] / max(1, c):.2f}" for t, c in others)
    rows = []
    for term in terms:
        ent, met = term["entity"], term["metric"]
        if met not in LATENCY:
            continue
        w = term.get("window") or {}
        lo, hi = w.get("start_us", float("-inf")), w.get("end_us", float("inf"))
        spans = occ.get(ent, [])
        starts = [a for a, _ in spans]

        def own(a0, b0):
            i = max(0, bisect.bisect_right(starts, a0) - 1)
            s = 0
            while i < len(spans) and spans[i][0] < b0:
                a, b = spans[i]
                s += max(0, min(b, b0) - max(a, a0))
                i += 1
            return s
        lat = sorted((v, own(t, t + v)) for t, v in recs.get((ent, met), []) if lo <= t < hi)
        n = len(lat)
        tot = sum(v for v, _ in lat)
        top = lat[int(0.9 * n):]
        tt = sum(v for v, _ in top)
        rows.append({**meta, "entity": ent, "metric": met, "window": f"{w.get('start_us', '')}-{w.get('end_us', '')}" if w else "",
                     "wakes": n, "p99_ms": f"{lat[min(n - 1, int(.99 * n))][0] / 1e3:.1f}" if n else "",
                     "self_share": f"{sum(s for _, s in lat) / tot:.3f}" if tot else "",
                     "self_share_slowest_tenth": f"{sum(s for _, s in top) / tt:.3f}" if tt else "",
                     "fg_cpu_s": f"{cpu[ent] / 1e6:.2f}", "fg_batch_share": f"{bcpu[ent] / max(1, cpu[ent]):.3f}",
                     "fg_periodic": ent in periodic, "others": others_s})
    if not rows:
        rows.append({**meta, "entity": "", "metric": "no latency term", "others": others_s})
    return rows


def terms_of(spec, wid):
    files = spec["files"]
    entry = files.get(wid) or files.get(wid.split("@", 1)[0]) or {}
    return entry.get("terms") or []


def core_jobs():
    spec = yaml.safe_load((REPO / "harness/scoring/scoring-spec.yaml").read_text())
    build = REPO / "dataset/build/coreset-single"
    gate = REPO / "runs/rq0-second-gate"
    jobs = []
    for d in sorted(p for p in gate.iterdir() if p.is_dir()):
        wid = d.name
        wf = build / f"{wid}.workload.json"
        if not wf.is_file():
            continue
        for cond in ("fixed", "oracle"):
            rd = d / f"{cond}~focus"
            if (rd / "trace.jsonl.gz").is_file():
                jobs.append((str(rd), str(wf), terms_of(spec, wid),
                             {"set": "core", "workload_id": wid, "condition": cond, "role": "", "point": ""}))
    return jobs


def tuning_jobs():
    spec = yaml.safe_load((REPO / "harness/scoring/scoring-spec.yaml").read_text())
    manifest = json.loads((REPO / "dataset/build.tuning-set.manifest.json").read_text())
    core = {pathlib.Path(a).name.removesuffix(".workload.json"): r["core"] for a, r in manifest["tuning"].items()}
    runs = REPO / "runs"
    jobs = []
    with open(runs / "audit-tuning-reruns" / "reruns.csv", newline="") as f:
        for r in csv.DictReader(f):
            wid = r["workload_id"]
            jobs.append((str(runs / r["run_dir"]), str(REPO / "dataset/build/tuning-set-single" / f"{wid}.workload.json"),
                         terms_of(spec, core[wid]),
                         {"set": "tuning", "workload_id": wid, "condition": "oracle", "role": r["role"],
                          "point": r["point"]}))
    return jobs


def main():
    ap = argparse.ArgumentParser()
    g = ap.add_mutually_exclusive_group(required=True)
    g.add_argument("--core")
    g.add_argument("--tuning")
    ap.add_argument("--workers", type=int, default=6)
    args = ap.parse_args()
    jobs, out = (core_jobs(), args.core) if args.core else (tuning_jobs(), args.tuning)
    rows = []
    with ProcessPoolExecutor(args.workers) as ex:
        for k, rs in enumerate(ex.map(analyse, jobs, chunksize=1), 1):
            rows.extend(rs)
            print(f"[{k}/{len(jobs)}] {rs[0]['workload_id']} {rs[0]['condition']}", file=sys.stderr, flush=True)
    rows.sort(key=lambda r: (r["workload_id"], r["condition"], r["role"], r["entity"], r["metric"]))
    with open(out, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=FIELDS, lineterminator="\n")
        w.writeheader()
        w.writerows(rows)


if __name__ == "__main__":
    main()
