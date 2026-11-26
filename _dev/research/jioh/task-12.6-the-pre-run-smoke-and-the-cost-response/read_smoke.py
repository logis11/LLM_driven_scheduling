#!/usr/bin/env python3
"""The smoke's first part read for guards and cost alone (12.6 spec, decisions 6–8, 16 and 19). Opens only the guard
table (`guards.csv`), the run times, memory and bytes (`run-times.csv`), the runner's progress lines (stderr), each
run's schedule and its trace through `simulator/tools/wait_check.py`'s four readings (`band.py`); never `scores.csv`,
the grades, the report or the sealed folder. Run from the repository root:

    read_smoke.py [--exp runs/second-gate-smoke] [--spec runs/second-gate-smoke.spec.yaml]
                  [--log runs/second-gate-smoke.log] [--workers 4]

Writes `smoke-reading.json` and `smoke-reading.md` beside this file:

- whether every run finished: the progress lines, one per run, none `FAILED`, and `run-times.csv` with a row each;
- every failed guard, each marked whether a run the criterion reads holds it (decision 8: a judging file's `fixed`
  run under the primary boot default, its `oracle` run and each `random` seed's, under the focus telemetry and the
  pinned table) and whether the spec's `guard_exemptions` cover it;
- every wait over 30 s, and for one on a run the criterion reads, decision 7's placement: (1) whether the same
  reading also fails on that file's `fixed` run; (2) the configurations in force during it, read from the trace's
  `config_applied` lines and the schedule's entries, and whether one of them holds more than 30 s of it;
- every wait in the 15 s to 30 s band on a judging file's runs, with its file, run, task, kind and the
  configurations in force (decision 19);
- the run times, peak memory and bytes, summarised per file."""
import argparse
import collections
import concurrent.futures
import csv
import gzip
import json
import pathlib
import re
import sys

import yaml

HERE = pathlib.Path(__file__).resolve().parent
REPO = HERE.parents[3]
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(REPO / "harness" / "tools"))
import band as bandmod  # noqa: E402
from harness import search  # noqa: E402

BAND_US = 15_000_000
FLOOR_US = 30_000_000
CRITERION = re.compile(r"^(fixed|oracle|random-\d+)~focus$")


def applied(trace_gz, schedule):
    """[(t, point id)]: each configuration's start, from the trace's `config_applied` lines and the schedule."""
    entries = schedule["schedule"]                         # the config schedule (docs/data-contracts.md §7)
    out = []
    with gzip.open(trace_gz, "rb") as f:
        for line in f:
            if b'"config_applied"' in line[:40]:
                e = json.loads(line)
                out.append((int(e["t"]), search.point_id(entries[int(e["index"])]["config"])))
    return out


def in_force(timeline, a, b):
    """{point id: µs of [a, b) it was in force}."""
    held = collections.Counter()
    for k, (t, pid) in enumerate(timeline):
        u = timeline[k + 1][0] if k + 1 < len(timeline) else b
        lo, hi = max(a, t), min(b, u)
        if hi > lo:
            held[pid] += hi - lo
    return dict(held)


def read_run(job):
    wid, name, run_dir, workload = job
    trace = run_dir / "trace.jsonl.gz"
    waits, longest = bandmod.read(trace, workload, BAND_US)
    schedule = json.loads((run_dir / "schedule.json").read_text())
    timeline = applied(trace, schedule)
    return {"workload_id": wid, "run": name, "longest": longest,
            "waits": [{"length_us": w[0], "kind": w[1], "task": w[2], "start_us": w[3], "end_us": w[4],
                       "in_force": in_force(timeline, w[3], w[4])} for w in waits]}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--exp", default=str(REPO / "runs/second-gate-smoke"))
    ap.add_argument("--spec", default=str(REPO / "runs/second-gate-smoke.spec.yaml"))
    ap.add_argument("--log", default=str(REPO / "runs/second-gate-smoke.log"))
    ap.add_argument("--build", default=str(REPO / "dataset/build/coreset-single"))
    ap.add_argument("--workers", type=int, default=4)
    a = ap.parse_args()
    exp, spec = pathlib.Path(a.exp), yaml.safe_load(open(a.spec))
    judging = set(spec["files"]["judging"])
    exemptions = spec.get("guard_exemptions") or []

    lines = pathlib.Path(a.log).read_text().splitlines()
    progress = [l for l in lines if l.startswith("[")]
    failed_lines = [l for l in progress if " FAILED: " in l] + [l for l in lines if "run(s) failed" in l]
    errors = [l for l in lines if l.startswith("error:")]
    with open(exp / "run-times.csv", newline="") as f:
        times = list(csv.DictReader(f))
    total = int(progress[-1].split("]")[0].split("/")[1]) if progress else None
    finished = {"progress_lines": len(progress), "runs_listed": total, "run_times_rows": len(times),
                "failed": failed_lines, "errors": errors,
                "every_run_finished": bool(progress) and not failed_lines and not errors
                and len(progress) == total == len(times)}

    def criterion(wid, cond, table, seed, boot, tel):
        name = cond + (f"-{seed}" if seed else "")
        return wid in judging and not boot and "@" not in table and CRITERION.match(f"{name}~{tel}") is not None

    def exempt(wid, cond, guard):
        return any(e["guard"] == guard and e.get("workload") in (None, wid)
                   and cond in (e.get("conditions") or [cond]) for e in exemptions)

    guard_fail = []
    with open(exp / "guards.csv", newline="") as f:
        for r in csv.DictReader(f):
            if r["result"] != "fail":
                continue
            guard_fail.append({**{k: r[k] for k in ("workload_id", "condition", "table", "seed", "boot_default",
                                                    "telemetry", "guard", "reason")},
                               "criterion": criterion(r["workload_id"], r["condition"], r["table"], r["seed"],
                                                      r["boot_default"], r["telemetry"]),
                               "exempt": exempt(r["workload_id"], r["condition"], r["guard"])})

    jobs = []
    for wdir in sorted(p for p in exp.iterdir() if p.is_dir()):
        for rdir in sorted(p for p in wdir.iterdir() if p.is_dir() and (p / "trace.jsonl.gz").is_file()):
            jobs.append((wdir.name, rdir.name, rdir, pathlib.Path(a.build) / f"{wdir.name}.workload.json"))
    with concurrent.futures.ProcessPoolExecutor(a.workers) as pool:
        runs = list(pool.map(read_run, jobs, chunksize=4))
    by = {(r["workload_id"], r["run"]): r for r in runs}

    over, bandl = [], []
    for r in runs:
        crit = r["workload_id"] in judging and CRITERION.match(r["run"]) is not None
        for w in r["waits"]:
            row = {"workload_id": r["workload_id"], "run": r["run"], **w}
            if w["length_us"] > FLOOR_US:
                row["criterion"] = crit
                if crit:
                    fx = by.get((r["workload_id"], "fixed~focus"))
                    fixed_fails = fx is not None and fx["longest"][w["kind"]] > FLOOR_US
                    one = [p for p, us in w["in_force"].items() if us > FLOOR_US]
                    row["placement"] = {"fixed_also_fails": fixed_fails, "held_over_30s": one,
                                        "a_rows_configuration": (not fixed_fails) and len(one) == 1,
                                        "the_configuration": one[0] if (not fixed_fails and len(one) == 1) else None}
                over.append(row)
            elif w["length_us"] >= BAND_US and r["workload_id"] in judging:
                bandl.append(row)

    per_file = collections.defaultdict(list)
    for t in times:
        per_file[t["workload_id"]].append(t)
    cost = {w: {"runs": len(ts), "max_seconds": max(float(t["seconds"]) for t in ts),
                "max_peak_rss_mb": max(int(t["peak_rss_mb"]) for t in ts),
                "max_bytes": max(int(t["bytes"]) for t in ts)} for w, ts in sorted(per_file.items())}
    doc = {"finished": finished, "traces_read": len(runs), "guard_failures": guard_fail,
           "waits_over_30s": over, "band_15_30s": bandl, "cost_per_file": cost}
    (HERE / "smoke-reading.json").write_text(json.dumps(doc, indent=1) + "\n")

    md = ["# The smoke's first part, read for guards and cost alone", "",
          f"- every run finished: {finished['every_run_finished']} — {finished['progress_lines']} progress lines of "
          f"{finished['runs_listed']}, {finished['run_times_rows']} rows in `run-times.csv`, "
          f"{len(failed_lines)} failed, {len(errors)} errors",
          f"- traces read through the wait check: {len(runs)}",
          f"- failed guards: {len(guard_fail)} — on a run the criterion reads, not exempt: "
          f"{sum(1 for g in guard_fail if g['criterion'] and not g['exempt'])}",
          f"- waits over 30 s: {len(over)} — on a run the criterion reads: {sum(1 for o in over if o['criterion'])}",
          f"- waits in the 15 s to 30 s band on a judging file's runs: {len(bandl)}", ""]
    if guard_fail:
        md += ["## Failed guards", "", "| file | run | guard | criterion | exempt | reason |", "|---|---|---|---|---|---|"]
        md += [f"| `{g['workload_id']}` | {g['condition']}{'-' + g['seed'] if g['seed'] else ''}"
               f"{'+' + g['boot_default'] if g['boot_default'] else ''} {g['table']} {g['telemetry']} | {g['guard']} | "
               f"{g['criterion']} | {g['exempt']} | {g['reason']} |" for g in guard_fail]
        md.append("")
    if over:
        md += ["## Waits over 30 s", "", "| file | run | task | kind | s | criterion | in force (s) | placement |",
               "|---|---|---|---|---|---|---|---|"]
        for o in over:
            force = ", ".join(f"`{p}` {us / 1e6:.1f}" for p, us in sorted(o["in_force"].items(), key=lambda x: -x[1]))
            md.append(f"| `{o['workload_id']}` | {o['run']} | {o['task']} | {o['kind']} | {o['length_us'] / 1e6:.1f} | "
                      f"{o['criterion']} | {force} | {json.dumps(o.get('placement'))} |")
        md.append("")
    if bandl:
        md += ["## The 15 s to 30 s band on the judging files' runs", "",
               "| file | run | task | kind | s | in force (s) |", "|---|---|---|---|---|---|"]
        for b in bandl:
            force = ", ".join(f"`{p}` {us / 1e6:.1f}" for p, us in sorted(b["in_force"].items(), key=lambda x: -x[1]))
            md.append(f"| `{b['workload_id']}` | {b['run']} | {b['task']} | {b['kind']} | {b['length_us'] / 1e6:.1f} | "
                      f"{force} |")
        md.append("")
    (HERE / "smoke-reading.md").write_text("\n".join(md) + "\n")
    print("\n".join(md[:8]))
    return 0


if __name__ == "__main__":
    sys.exit(main())
