#!/usr/bin/env python3
"""The smoke's second part (12.6 spec, decision 15): each distinct default configuration of the calibrated table
other than the boot default held for the whole file on each of the second RQ0 gate spec's 19 judging files — the
oracle condition under a table whose every row is that configuration, the focus telemetry, the primary boot
default — read for its guards and the wait check alone, no term opened. Each run's records and aggregates are deleted
once its guards are read, its trace once its waits are read; its outcome (`outcome.json`) is kept. Writes
`coverage/coverage.json` and `coverage/coverage.md` beside this file (`--out`). Run from the repository root:

    coverage.py --machine runs/second-gate-smoke.machine.yaml [--table daemon/driver-table/calibrated.yaml]
                [--only FILE POINT --out DIR]"""
import argparse
import concurrent.futures
import datetime
import hashlib
import json
import multiprocessing
import pathlib
import shutil
import sys
import time

import yaml

HERE = pathlib.Path(__file__).resolve().parent
REPO = HERE.parents[3]
sys.path.insert(0, str(REPO / "harness" / "tools"))
sys.path.insert(0, str(HERE))
from harness import drivertable, guards, runner, scoring, search, tuning  # noqa: E402
import band as bandmod  # noqa: E402

GATE = REPO / "harness" / "experiments" / "rq0-second-gate.yaml"
EXP = "second-gate-smoke-coverage"
BAND_US = 15_000_000
FLOOR_US = 30_000_000


def configs(table_path, boot):
    """{point id: {config, rows}} for each distinct default configuration of the table as the daemon composes it
    (`drivertable.compose_row`), the boot default's left out."""
    table = drivertable.read_driver_table(table_path)
    out = {}
    for row in sorted(table.rows, key=lambda r: (r[0], not r[1])):
        cfg = search.canonical(json.loads(drivertable.compose_row(table.rows[row])))
        if search.config_key(cfg) == search.config_key(boot):
            continue
        out.setdefault(search.point_id(cfg), {"config": cfg, "rows": []})["rows"].append(
            f"{row[0]}/{str(row[1]).lower()}")
    return out


CTX = None


def _init(ctx):
    global CTX
    CTX = ctx


def work(run):
    """One configuration on one judging file: the runner's process_run, the guards, every wait at or over 15 s by
    wait_check's four readings; then the records, aggregates and trace deleted."""
    ctx = CTX
    out = runner.process_run(run, ctx["run_ctx"])
    if "failure" in out:
        return {"failure": out["failure"]}
    run_dir = ctx["run_ctx"].exp_dir / run.workload_id / run.name
    rows = out.pop("aggregates")
    out.pop("grade_rows", None)
    gr = search._guard_run(run, run_dir, out["messages"])
    gs = guards.evaluate([gr], ctx["guard_spec"], rows, ctx["run_ctx"].scoring_spec)
    del rows
    trace = run_dir / "trace.jsonl.gz"
    waits, longest = bandmod.read(trace, run.workload_file, BAND_US)
    res = {"guards_failed": [f"{g['guard']}: {g['reason']}" for g in gs if g["result"] == "fail"],
           "waits": [list(w) for w in waits], "longest": longest,
           "trace_sha256": (run_dir / "trace.rerun.sha256").read_text().split()[0],
           "trace_bytes": trace.stat().st_size, "seconds": out["seconds"], "peak_rss": out["peak_rss"],
           "bytes": out["bytes"]}
    trace.unlink(missing_ok=True)
    shutil.rmtree(out["simulator_entry"], ignore_errors=True)
    for name in runner.RESULT_FILES:
        (run_dir / name).unlink(missing_ok=True)
    shutil.rmtree(out["results_entry"], ignore_errors=True)
    (run_dir / "outcome.json").write_text(json.dumps(res, indent=1, default=str) + "\n")
    return res


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--machine", required=True)
    ap.add_argument("--table", default=str(REPO / "daemon/driver-table/calibrated.yaml"))
    ap.add_argument("--only", nargs=2, metavar=("FILE", "POINT"), default=None, help="one run alone — a dry run")
    ap.add_argument("--out", default=str(HERE / "coverage"))
    a = ap.parse_args()
    machine = runner.load_machine(a.machine, REPO)
    gate = yaml.safe_load(GATE.read_text())
    boot_file = machine.boot_defaults_dir / f"{gate['boot_defaults']['primary']}.json"
    boot = search.canonical(json.loads(boot_file.read_text()))
    cs = configs(a.table, boot)
    exp_dir = machine.runs_dir / EXP
    tables = exp_dir / "tables"
    tables.mkdir(parents=True, exist_ok=True)
    for pid, c in cs.items():
        (tables / f"{pid}.yaml").write_text(f"# coverage table {pid}: every row the one configuration — "
                                            "12.6's coverage runs, never committed\n"
                                            + yaml.safe_dump(tuning.point_table(c["config"]), sort_keys=False))
    runs = [runner.RunSpec(workload_id=w, condition="oracle", table=f"calibrated@{pid}", seed="", boot_default="",
                           boot_file=boot_file, workload_file=machine.build_dir / f"{w}.workload.json",
                           telemetry="focus", table_file=tables / f"{pid}.yaml")
            for pid in cs for w in gate["files"]["judging"]]
    if a.only:
        runs = [r for r in runs if (r.workload_id, r.table_stem) == tuple(a.only)]
    run_ctx = runner.RunContext(machine=machine, exp_dir=exp_dir, table_path=pathlib.Path(a.table),
                                scoring_spec=scoring.load_spec(REPO / gate["pins"]["scoring_spec"]["path"]),
                                harness=runner.harness_version())
    ctx = {"run_ctx": run_ctx, "guard_spec": guards.load_spec(REPO / gate["pins"]["guard_spec"]["path"])}
    started = time.time()
    print(f"{len(cs)} configurations × {len(gate['files']['judging'])} judging files = {len(runs)} runs",
          flush=True)
    heavy = [r for r in runs if runner.is_heavy(r, machine)]
    light = [r for r in runs if not runner.is_heavy(r, machine)]
    spawn = multiprocessing.get_context("spawn")
    pools = [concurrent.futures.ProcessPoolExecutor(machine.workers, mp_context=spawn, initializer=_init,
                                                    initargs=(ctx,)),
             concurrent.futures.ProcessPoolExecutor(max(1, machine.heavy_workers), mp_context=spawn,
                                                    initializer=_init, initargs=(ctx,), max_tasks_per_child=1)]
    futs = {pools[0].submit(work, r): r for r in sorted(light, key=lambda r: -r.workload_file.stat().st_size)}
    futs.update({pools[1].submit(work, r): r for r in sorted(heavy, key=lambda r: -r.workload_file.stat().st_size)})
    results = []
    for k, f in enumerate(concurrent.futures.as_completed(futs), 1):
        r, out = futs[f], f.result()
        results.append({"workload_id": r.workload_id, "point": r.table_stem, "rows": cs[r.table_stem]["rows"],
                        **out})
        what = "FAILED: " + out["failure"] if "failure" in out else f"{out['seconds']:.0f} s"
        print(f"[{k}/{len(runs)}] {r.workload_id}/{r.name} {what}", flush=True)
    for p in pools:
        p.shutdown(wait=True)
    results.sort(key=lambda x: (x["point"], x["workload_id"]))
    over = [x for x in results if "failure" not in x and any(w[0] > FLOOR_US for w in x["waits"])]
    gfail = [x for x in results if x.get("guards_failed")]
    bandl = [dict(zip(("length_us", "kind", "task", "start_us", "end_us"), w), workload_id=x["workload_id"],
                  point=x["point"]) for x in results if "failure" not in x for w in x["waits"]
             if BAND_US <= w[0] <= FLOOR_US]
    doc = {"started": datetime.datetime.fromtimestamp(started).astimezone().isoformat(timespec="seconds"),
           "wall_seconds": round(time.time() - started), "table": str(pathlib.Path(a.table)),
           "table_sha256": hashlib.sha256(pathlib.Path(a.table).read_bytes()).hexdigest(),
           "configurations": {p: c["rows"] for p, c in cs.items()}, "runs": len(runs),
           "failed": [f"{x['workload_id']}/{x['point']}: {x['failure']}" for x in results if "failure" in x],
           "guard_failures": [{"workload_id": x["workload_id"], "point": x["point"], "failed": x["guards_failed"]}
                              for x in gfail],
           "waits_over_30s": [{"workload_id": x["workload_id"], "point": x["point"],
                               "waits": [w for w in x["waits"] if w[0] > FLOOR_US]} for x in over],
           "band_15_30s": bandl, "results": results}
    out_dir = pathlib.Path(a.out)
    out_dir.mkdir(exist_ok=True)
    (out_dir / "coverage.json").write_text(json.dumps(doc, indent=1, default=str) + "\n")
    lines = [f"# The coverage runs — {doc['started']}", "",
             f"{len(cs)} configurations × 19 judging files, {len(runs)} runs, {doc['wall_seconds']} s wall; table "
             f"SHA-256 `{doc['table_sha256']}`. Guards and waits alone, no term opened.", "",
             f"- failed runs: {len(doc['failed'])}", f"- runs with a failed guard: {len(gfail)}",
             f"- runs with a wait over 30 s: {len(over)}", f"- waits in the 15 s to 30 s band: {len(bandl)}", ""]
    for x in gfail:
        lines.append(f"- guard: `{x['workload_id']}` under `{x['point']}`: {'; '.join(x['guards_failed'])}")
    for x in over:
        for w in x["waits"]:
            if w[0] > FLOOR_US:
                lines.append(f"- over 30 s: `{x['workload_id']}` under `{x['point']}`: {w[2]} {w[0] / 1e6:.1f} s "
                             f"({w[1]}, from {w[3] / 1e6:.1f} s)")
    for b in bandl:
        lines.append(f"- band: `{b['workload_id']}` under `{b['point']}`: {b['task']} {b['length_us'] / 1e6:.1f} s "
                     f"({b['kind']})")
    (out_dir / "coverage.md").write_text("\n".join(lines) + "\n")
    print(f"coverage: {len(doc['failed'])} failed, {len(gfail)} with a failed guard, {len(over)} over 30 s, "
          f"{len(bandl)} in the band; {out_dir / 'coverage.json'}")
    return 1 if doc["failed"] else 0


if __name__ == "__main__":
    sys.exit(main())
