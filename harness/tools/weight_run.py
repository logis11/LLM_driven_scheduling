#!/usr/bin/env python3
"""Score the weight conditions of branch exp/cfs-weights on coreset files, with the harness's own scorer.

    weight_run.py --files c2-p1a,c1-office --out DIR
                  [--conditions fixed,focus,random,oracle] [--seeds 1,2,3] [--telemetry focus]
                  [--oracle-dir DIR] [--responses STORE.jsonl --offline] [--context-switch-us N]

`harness/tools/harness/runner.py` drives `main`'s experiments: driver-table pins, the daemon's
`--driver-table` flag, the results cache. None of that carries over to this branch. This program is the
branch's minimal runner. For each file and condition it runs the daemon (`daemon.run`, as the CLI would),
the simulator, the records build and the aggregates exactly as the runner does. It then scores every run
with `harness.scorer.score` against `fixed` and the searched `oracle` (`weight_oracle.py`, read from
--oracle-dir and searched there when absent).

Writes DIR/scores.csv (the scorer's file rows), DIR/terms.csv (its term rows) and DIR/<file>/<run>/ with
each run's schedule and log. Prints one line per file and condition. One file at a time, one simulator at a
time: the memory note on this machine.
"""

import argparse
import csv
import json
import os
import pathlib
import resource
import subprocess
import sys

HERE = pathlib.Path(__file__).resolve().parent
REPO = HERE.parents[1]
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(REPO / "daemon"))

import daemon as dm  # noqa: E402
import weight_oracle  # noqa: E402
from harness import aggregates as agg  # noqa: E402
from harness import records, scoring  # noqa: E402
from harness.scorer import COLUMNS, score  # noqa: E402

BUILD = REPO / "dataset" / "build" / "coreset-single"


def run_one(wid, workload, doc, boot, condition, seed, telemetry, spec, sim, out_dir, mem, **kw):
    """One run: schedule, trace, records, aggregates. Returns the aggregate rows."""
    name = condition + (f"-s{seed}" if seed is not None else "")
    d = out_dir / wid / name
    d.mkdir(parents=True, exist_ok=True)
    schedule, log = dm.run(doc, condition, boot, seed=seed, telemetry=telemetry, **kw)
    (d / "schedule.json").write_text(json.dumps(schedule, indent=1))
    (d / "log.json").write_text(json.dumps(log, indent=1))
    trace = d / "trace.jsonl"
    p = subprocess.run([sim, "--workload", workload, "--schedule", str(d / "schedule.json"), "--out-trace", str(trace)],
                       stdout=subprocess.DEVNULL, stderr=subprocess.PIPE, text=True,
                       preexec_fn=lambda: resource.setrlimit(resource.RLIMIT_AS, (mem, mem)))
    if p.returncode != 0:
        raise SystemExit(f"{wid} {name}: simulator exit {p.returncode}: {p.stderr.strip()[-300:]}")
    rows, _ = records.build(workload, trace, seed="" if seed is None else str(seed),
                            schedule_path=d / "schedule.json", telemetry=telemetry)
    trace.unlink()
    return agg.compute_aggregates(rows, scoring.windows_from_spec(spec, wid), scoring.interactive_from_spec(spec, wid))


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--files", required=True, help="comma-separated workload ids under dataset/build/coreset-single")
    ap.add_argument("--out", required=True)
    ap.add_argument("--conditions", default="fixed,focus,random,oracle")
    ap.add_argument("--seeds", default="1,2,3", help="random's seeds")
    ap.add_argument("--telemetry", default="focus", choices=dm.TELEMETRY)
    ap.add_argument("--boot-default", default=str(REPO / "harness" / "boot-defaults" / "cfs.json"))
    ap.add_argument("--oracle-dir", default=None, help="<wid>.oracle.json files; searched and written here when absent")
    ap.add_argument("--responses", default=None, help="llm: the record/replay store")
    ap.add_argument("--offline", action="store_true", help="llm: refuse a store miss")
    ap.add_argument("--model", default=dm.DEFAULT_MODEL)
    ap.add_argument("--effort", default="medium", choices=dm.EFFORTS)
    ap.add_argument("--context-switch-us", type=int, default=None)
    ap.add_argument("--sim", default=str(REPO / "simulator" / "src" / "sim"))
    ap.add_argument("--scoring-spec", default=str(REPO / "harness" / "scoring" / "scoring-spec.yaml"))
    ap.add_argument("--mem-gb", type=float, default=3.5)
    ap.add_argument("--allow-big", action="store_true")
    a = ap.parse_args(argv)

    out = pathlib.Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    oracle_dir = pathlib.Path(a.oracle_dir) if a.oracle_dir else out / "oracles"
    oracle_dir.mkdir(parents=True, exist_ok=True)
    conditions = a.conditions.split(",")
    if "fixed" not in conditions or "oracle" not in conditions:
        raise SystemExit("the scorer normalises by fixed and oracle: both must be among --conditions")
    spec = scoring.load_spec(a.scoring_spec)
    boot = json.loads(pathlib.Path(a.boot_default).read_text())
    mem = int(a.mem_gb * (1 << 30))
    cs = {"context_switch_us": a.context_switch_us}
    all_aggs = []
    for wid in a.files.split(","):
        workload = str((BUILD / f"{wid}.workload.json").resolve())
        if os.path.getsize(workload) > weight_oracle.BIG and not a.allow_big:
            raise SystemExit(f"{wid}: over 50 MB — pass --allow-big, and run nothing else beside it")
        doc = json.loads(pathlib.Path(workload).read_text())
        oracle_file = oracle_dir / f"{wid}.oracle.json"
        if not oracle_file.exists():
            args = ["--workload", workload, "--boot-default", a.boot_default, "--out", str(oracle_file),
                    "--sim", a.sim, "--scoring-spec", a.scoring_spec, "--mem-gb", str(a.mem_gb)]
            if a.context_switch_us is not None:
                args += ["--context-switch-us", str(a.context_switch_us)]
            weight_oracle.main(args + (["--allow-big"] if a.allow_big else []))
        oracle = dm.read_oracle(oracle_file, wid)
        llm = None
        if "llm" in conditions:
            if not a.responses:
                raise SystemExit("llm needs --responses")
            llm = {"store": dm.ResponseStore(a.responses, a.offline), "model": a.model, "effort": a.effort,
                   "call": dm.call_claude}
        for c in conditions:
            seeds = [int(s) for s in a.seeds.split(",")] if c in dm.DRAWING else [None]
            for seed in seeds:
                kw = dict(cs)
                if c == "oracle":
                    kw["oracle"] = oracle
                if c == "llm":
                    kw["llm"] = llm
                all_aggs.extend(run_one(wid, workload, doc, boot, c, seed, a.telemetry, spec, a.sim, out, mem, **kw))
        del doc

    term_rows, file_rows = score(all_aggs, spec)
    for name, rows in (("scores.csv", file_rows), ("terms.csv", term_rows)):
        with open(out / name, "w", newline="") as f:
            w = csv.DictWriter(f, fieldnames=COLUMNS)
            w.writeheader()
            w.writerows(rows)
    for r in file_rows:
        seed = f" seed {r['seed']}" if r["seed"] else ""
        print(f"{r['workload_id']:12s} {r['condition']:8s}{seed:8s} score {r['score']}  "
              f"(no headroom {r['n_no_headroom']}/{r['n_terms']}, censored {r['n_censored']})")
    return 0


if __name__ == "__main__":
    sys.exit(main())
