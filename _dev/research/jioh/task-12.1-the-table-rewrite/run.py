#!/usr/bin/env python3
"""One run of 12.1 on the current programs and dataset: `fixed`, or `oracle` under a driver table — a committed
one, or a base table with knobs of some rows moved — through the harness runner's own `process_run` (the daemon
and the simulator through the invocation contract, each executed twice and cached, the records and aggregates
built as for any run), the pinned guard spec's guards on it and `simulator/tools/wait_check.py`'s readings of its
trace, as the configuration search reads a point (`harness/tools/harness/search.py`, `work`).

    python3 run.py <workload_id> <name> --fixed
    python3 run.py <workload_id> <name> --table daemon/driver-table/prior.yaml
    python3 run.py <workload_id> <name> --table daemon/driver-table/prior.yaml \\
        --set 'dev/false.batch_bandwidth_cap=null' --set 'dev/false.params.boost_interval_us=20000' \\
        --set 'render/true.algorithm=MLFQ'

A `--set` names a row as `<mode>/<true|false>` and one of: `batch_bandwidth_cap`, `params.<name>` of the row's
default entry, or `algorithm` (the default and its entry; the entry's params from the boot default for MLFQ, EDF's
residual slice and LOTTERY's quantum the boot slice, LOTTERY's share the row's cap or the schema's, FIFO none —
unless `params.*` sets follow). VALUE is JSON. A moved table is written beside the run as `table.yaml`.

Outputs: the run under `runs/rq0-table-rewrite/<workload_id>/<name>~focus/` (local; `runs/` is not committed), and
`runs/<workload_id>/<name>/` beside this script — `result.json` (the programs' versions, the dataset manifest's
hash, the table's hash, the schedule's entries, every scored term's value, the guards that failed, the waits, the
trace's hash) and `aggregates.csv`."""
import argparse
import csv
import gzip
import hashlib
import json
import pathlib
import sys

import yaml

HERE = pathlib.Path(__file__).resolve().parent
REPO = HERE.parents[3]
sys.path.insert(0, str(REPO / "harness" / "tools"))
from harness import guards, runner, scoring, search  # noqa: E402

SCORING = REPO / "harness" / "scoring" / "scoring-spec.yaml"
GUARDS = REPO / "harness" / "guards" / "guard-spec.yaml"
MANIFEST = REPO / "dataset" / "build.manifest.json"
VARIANTS = REPO / "dataset" / "build.variants.manifest.json"
BOOT = REPO / "harness" / "boot-defaults" / "ostep.json"
MACHINE = REPO / "runs" / "rq0-table-rewrite.machine.yaml"
EXPERIMENT = "rq0-table-rewrite"
VERSIONS = {"simulator": "simulator@841dc81131cb", "daemon": "daemon@62c71f0d2de0"}
WAIT_FLOOR = 30_000_000
MACHINE_TEXT = f"""# 12.1's runs on the home machine: the current programs, a cache of their own; never committed
daemon:
  command: [python3, daemon/daemon.py]
  version: {VERSIONS['daemon']}
simulator:
  command: [simulator/src/sim]
  version: {VERSIONS['simulator']}
build_dir: dataset/build/coreset-single
boot_defaults_dir: harness/boot-defaults
runs_dir: runs
cache_dir: runs/{EXPERIMENT}.cache
workers: 4
heavy_workers: 1
heavy_mb: 50
"""


def sha256(path) -> str:
    return hashlib.sha256(pathlib.Path(path).read_bytes()).hexdigest()


def entry_params(algorithm, cap):
    boot = json.loads(BOOT.read_text())
    slice_us = boot["params"]["timeslice_us"]
    if algorithm == "MLFQ":
        return dict(boot["params"])
    if algorithm == "EDF":
        return {"residual_timeslice_us": slice_us}
    if algorithm == "LOTTERY":
        return {"batch_share": min(0.5, cap) if cap is not None else 0.5, "timeslice_us": slice_us}
    return {}


def moved_table(base_path, sets) -> dict:
    doc = yaml.safe_load(pathlib.Path(base_path).read_text())
    rows = {(r["mode"], r["background_wanted"]): r for r in doc["rows"]}
    for s in sets:
        lhs, value = s.split("=", 1)
        key, field = lhs.split(".", 1)
        mode, wanted = key.split("/")
        row = rows[(mode, {"true": True, "false": False}[wanted])]
        value = json.loads(value)
        if field == "batch_bandwidth_cap":
            row["batch_bandwidth_cap"] = value
        elif field == "algorithm":
            row["default"] = value
            row["entries"] = {value: {"params": entry_params(value, row["batch_bandwidth_cap"]), "basis": "theory",
                                      "justification": "moved by run.py"}}
        elif field.startswith("params."):
            row["entries"][row["default"]]["params"][field.split(".", 1)[1]] = value
        else:
            raise SystemExit(f"--set {s}: unknown field {field!r}")
    return doc


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("workload_id")
    ap.add_argument("name")
    how = ap.add_mutually_exclusive_group(required=True)
    how.add_argument("--fixed", action="store_true")
    how.add_argument("--table")
    ap.add_argument("--set", action="append", default=[], dest="sets")
    args = ap.parse_args()
    if args.fixed and args.sets:
        raise SystemExit("--set moves a table's rows; fixed reads none")
    if not MACHINE.is_file():
        MACHINE.write_text(MACHINE_TEXT)
    machine = runner.load_machine(MACHINE, REPO)
    for prog, version in VERSIONS.items():
        if getattr(machine, prog).version != version:
            raise SystemExit(f"{MACHINE}: {prog} {getattr(machine, prog).version} where 12.1 runs {version}")
    wid = args.workload_id
    workload = machine.build_dir / f"{wid}.workload.json"
    exp_dir = machine.runs_dir / EXPERIMENT
    held = json.loads((HERE / "allowed-files.json").read_text())["held_out"]
    if wid in held:
        raise SystemExit(f"{wid} is held out (12.1 spec, decision 2): no run of 12.1 touches it")

    run_dir_name = f"{args.name}~focus"
    if args.fixed:
        table_path = REPO / "daemon" / "driver-table" / "prior.yaml"      # read by no fixed run; the contract's flag
        run = runner.RunSpec(workload_id=wid, condition="fixed", table="", seed="", boot_default="",
                             boot_file=BOOT, workload_file=workload, telemetry="focus")
    else:
        base = REPO / args.table if not pathlib.Path(args.table).is_absolute() else pathlib.Path(args.table)
        if args.sets:
            table_path = exp_dir / "tables" / f"{wid}-{args.name}.yaml"
            table_path.parent.mkdir(parents=True, exist_ok=True)
            table_path.write_text(f"# {base.name} with {args.sets} — written by run.py, never committed\n"
                                  + yaml.safe_dump(moved_table(base, args.sets), sort_keys=False))
        else:
            table_path = base
        run = runner.RunSpec(workload_id=wid, condition="oracle", table=f"prior@{args.name}", seed="",
                             boot_default="", boot_file=BOOT, workload_file=workload, telemetry="focus",
                             table_file=table_path)
        run_dir_name = run.name
    variants = json.loads(VARIANTS.read_text())["artifacts"]
    variant_ids = {pathlib.Path(k).name.removesuffix(".workload.json") for k in variants}
    spec = scoring.with_variants(scoring.load_spec(SCORING),
                                 {wid: workload} if wid in variant_ids else {})
    run_ctx = runner.RunContext(machine=machine, exp_dir=exp_dir, table_path=table_path, scoring_spec=spec,
                                harness=runner.harness_version())
    ctx = search.SearchContext(run_ctx=run_ctx, guard_spec=guards.load_spec(GUARDS),
                               t_ends={wid: search._wait_check().t_end_of(str(workload))}, wait_floor=WAIT_FLOOR)

    out = runner.process_run(run, run_ctx)
    if "failure" in out:
        raise SystemExit(f"{wid}/{run.name}: {out['failure']}")
    run_dir = exp_dir / wid / run.name
    rows = out.pop("aggregates")
    gr = search._guard_run(run, run_dir, out["messages"])
    guard_rows = guards.evaluate([gr], ctx.guard_spec, rows, spec)
    waits = search.wait_reading(run_dir / "trace.jsonl.gz", ctx.t_ends[wid], WAIT_FLOOR)
    terms = search.term_values(rows, spec["files"][wid]["terms"], f"{wid}/{run.name}") if wid in spec["files"] else []
    schedule = json.loads((run_dir / "schedule.json").read_text())
    with gzip.open(run_dir / "trace.jsonl.gz", "rt") as f:
        sim = json.loads(f.readline()).get("sim")
    result = {"workload_id": wid, "name": args.name, "condition": run.condition,
              "simulator": sim, "daemon": machine.daemon.version, "dataset_manifest_sha256": sha256(MANIFEST),
              "variants_manifest_sha256": sha256(VARIANTS),
              "table": None if args.fixed else {"base": str(pathlib.Path(args.table)), "sets": args.sets,
                                                "sha256": sha256(table_path)},
              "schedule": [{"t_us": e["t_us"], "config": e["config"], "provenance": e.get("provenance")}
                           for e in schedule["schedule"]],
              "terms": terms,
              "guards_failed": [{k: g.get(k) for k in ("guard", "value", "threshold", "reason")}
                                for g in guard_rows if g.get("result") == "fail"],
              "waits": waits, "trace_sha256": (run_dir / "trace.rerun.sha256").read_text().split()[0]}
    dest = HERE / "runs" / wid / args.name
    dest.mkdir(parents=True, exist_ok=True)
    (dest / "result.json").write_text(json.dumps(result, indent=1, default=str) + "\n")
    with open(dest / "aggregates.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0].keys()), lineterminator="\n")
        w.writeheader()
        w.writerows(rows)
    print(json.dumps({k: result[k] for k in ("workload_id", "name", "simulator", "terms", "guards_failed", "waits")},
                     indent=1, default=str))


if __name__ == "__main__":
    main()
