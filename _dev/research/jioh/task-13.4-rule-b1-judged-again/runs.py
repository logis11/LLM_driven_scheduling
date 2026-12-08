"""The whole-file runs of 13.4 (spec decisions 5, 6, 9 and 13): every run the experiment spec `experiment.yaml` names,
each the daemon and the simulator through the invocation contract — twice, byte-identical, the execution cache's —
by the harness's own `invoke` (harness/tools/harness/runner.py), and nothing more: no records, no aggregates, no
score. Each run leaves its schedule and its trace in `<runs_dir>/<experiment>/<workload>/<run>/`, and `runs.csv` lists
every run with its trace's SHA-256.

    python3 -I runs.py --spec experiment.yaml --machine MACHINE.yaml [--workers N] [--heavy-workers N] [--only W,...]
    python3 -I runs.py --spec experiment.yaml --lint

The lint checks every pin of the spec against the bytes, the two program versions against the machine
configuration, and each tuning cell's point against the row the pinned table composes. The runner refuses to run on
a lint error. A run already done (its trace in place, its hash in the cache entry) is read, not run again."""

import argparse
import csv
import dataclasses
import hashlib
import json
import pathlib
import subprocess
import sys
from concurrent.futures import ProcessPoolExecutor

import yaml

HERE = pathlib.Path(__file__).resolve().parent
REPO = HERE.parents[3]
sys.path.insert(0, str(REPO / "harness" / "tools"))
from harness import runner, search, tuning  # noqa: E402
from harness.reruns import row_points  # noqa: E402

COLUMNS = ("set", "workload_id", "run", "condition", "point", "trace_sha256", "trace_bytes", "seconds")


def sha256(path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def load(path):
    return yaml.safe_load(pathlib.Path(path).read_text())


def lint(spec, machine=None):
    errors = []
    for name, pin in spec["pins"].items():
        if "path" in pin:
            p = REPO / pin["path"]
            if not p.is_file():
                errors.append(f"pins/{name}: no file at {pin['path']}")
            elif sha256(p) != pin["sha256"]:
                errors.append(f"pins/{name}: {pin['path']} is not the pinned bytes")
        if "commit" in pin:
            ok = subprocess.run(["git", "-C", str(REPO), "merge-base", "--is-ancestor", pin["commit"], "HEAD"],
                                capture_output=True).returncode == 0
            if not ok:
                errors.append(f"pins/{name}: {pin['commit']} is not an ancestor of HEAD")
    if machine is not None:
        for role in ("simulator", "daemon"):
            want = spec["pins"][role]["version"]
            have = getattr(machine, role).version
            if want != have:
                errors.append(f"pins/{role}: the spec pins {want}, the machine configuration names {have}")
    table = row_points(yaml.safe_load((REPO / spec["pins"]["table"]["path"]).read_text()))
    cells = spec["tuning"]["cells"]
    for key in sorted(set(table) ^ set(cells)):
        errors.append(f"tuning/cells/{key}: not one to one with the pinned table's rows")
    for key in sorted(set(table) & set(cells)):
        if table[key] != cells[key]:
            errors.append(f"tuning/cells/{key}: {cells[key]}, but the pinned table's row composes {table[key]}")
    return errors


@dataclasses.dataclass(frozen=True)
class Run:
    set: str
    workload_id: str
    name: str
    condition: str
    point: str
    workload_file: pathlib.Path
    table_file: pathlib.Path


def plan(spec, tables_dir):
    """Every run: each core file under each core condition; each tuning file under the boot default's point and,
    where its cell's row composes another, the row's point — the oracle condition under a table whose every row is
    the point (the tuning procedure's decision 6)."""
    build = REPO / "dataset" / "build"
    runs = []
    table = REPO / spec["pins"]["table"]["path"]
    for name in spec["core"]["manifests"]:
        m = json.loads((REPO / spec["pins"][name]["path"]).read_text())
        for art in sorted(m["artifacts"]):
            wid = pathlib.Path(art).name.removesuffix(".workload.json")
            for c in spec["core"]["conditions"]:
                runs.append(Run("core", wid, c, c, "", build / art, table))
    boot = search.point_id(search.canonical(json.loads((REPO / spec["pins"]["boot_default"]["path"]).read_text())))
    m = json.loads((REPO / spec["pins"]["tuning_set"]["path"]).read_text())
    tables_dir.mkdir(parents=True, exist_ok=True)
    for art, rec in sorted(m["tuning"].items()):
        wid = pathlib.Path(art).name.removesuffix(".workload.json")
        cell = f"{rec['cell']['mode']}/{'true' if rec['cell']['background_wanted'] else 'false'}"
        for role, pid in (("boot", boot), ("row", spec["tuning"]["cells"][cell])):
            if role == "row" and pid == boot:
                continue
            runs.append(Run("tuning", wid, f"{role}@{pid}", "oracle", pid, build / art, tables_dir / f"{pid}.yaml"))
    grid = {p.id: p.config for p in search.expand_grid(load(REPO / spec["pins"]["procedure"]["path"])["grid"])}
    for pid in sorted({r.point for r in runs if r.point}):
        config = grid[pid]   # the tuning procedure's grid names every point a row composes
        text = (f"# the table of point {pid}: every row the one configuration — written by "
                f"_dev/research/jioh/task-13.4-rule-b1-judged-again/runs.py, never committed\n"
                + yaml.safe_dump(tuning.point_table(config), sort_keys=False))
        p = tables_dir / f"{pid}.yaml"
        if not p.is_file() or p.read_text() != text:
            p.write_text(text)
    return runs


_CTX = {}


def _init(machine, spec, exp_dir):
    _CTX.update(machine=machine, spec=spec, exp_dir=exp_dir)


def work(run: Run):
    import time
    t0 = time.time()
    machine, spec, exp_dir = _CTX["machine"], _CTX["spec"], _CTX["exp_dir"]
    run_dir = exp_dir / run.workload_id / run.name
    run_dir.mkdir(parents=True, exist_ok=True)
    boot = REPO / spec["pins"]["boot_default"]["path"]
    try:
        runner.invoke(machine.daemon, "daemon", machine.cache_dir, run.condition, "",
                      inputs={"workload": run.workload_file, "driver-table": run.table_file, "boot-default": boot},
                      outputs={"out-schedule": run_dir / "schedule.json", "out-log": run_dir / "log.json"},
                      stderr_log=run_dir / "daemon.stderr.log", telemetry=spec["telemetry"])
        s = runner.invoke(machine.simulator, "simulator", machine.cache_dir, run.condition, "",
                          inputs={"workload": run.workload_file, "schedule": run_dir / "schedule.json"},
                          outputs={"out-trace": run_dir / "trace.jsonl"},
                          stderr_log=run_dir / "simulator.stderr.log", with_condition=False, packed=("trace.jsonl",))
        trace = run_dir / "trace.jsonl.gz"
        trace.unlink(missing_ok=True)
        runner._place(runner.packed_output(s.entry, "trace.jsonl"), trace)
        digest = runner.packed_rerun_sha256(s.entry, "trace.jsonl")
        (run_dir / "trace.rerun.sha256").write_text(digest + "\n")
        sim = runner._trace_sim(trace)
        if sim != machine.simulator.version:
            raise runner.RunError(f"trace header names {sim!r}, the machine configuration {machine.simulator.version!r}")
    except (runner.RunError, OSError, ValueError) as exc:
        return {"failure": f"{run.workload_id}/{run.name}: {exc}"}
    return {"set": run.set, "workload_id": run.workload_id, "run": run.name, "condition": run.condition,
            "point": run.point, "trace_sha256": digest, "trace_bytes": trace.stat().st_size,
            "seconds": round(time.time() - t0, 1)}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--spec", required=True)
    ap.add_argument("--machine")
    ap.add_argument("--workers", type=int)
    ap.add_argument("--heavy-workers", type=int)
    ap.add_argument("--only", default="")
    ap.add_argument("--lint", action="store_true")
    args = ap.parse_args()
    spec = load(args.spec)
    machine = runner.load_machine(args.machine, REPO) if args.machine else None
    errors = lint(spec, machine)
    for e in errors:
        print(e, file=sys.stderr)
    if errors:
        return 1
    if args.lint:
        print("lint clean")
        return 0
    if machine is None:
        ap.error("--machine is required to run")
    exp_dir = machine.runs_dir / spec["experiment"]
    runs = plan(spec, exp_dir / "tables")
    if args.only:
        keep = set(args.only.split(","))
        runs = [r for r in runs if r.workload_id in keep]
    heavy_bytes = machine.heavy_mb * 1024 * 1024
    light = [r for r in runs if r.workload_file.stat().st_size < heavy_bytes]
    heavy = [r for r in runs if r.workload_file.stat().st_size >= heavy_bytes]
    rows, failed, done = [], [], 0
    for batch, n in ((light, args.workers or machine.workers), (heavy, args.heavy_workers or machine.heavy_workers)):
        with ProcessPoolExecutor(n, initializer=_init, initargs=(machine, spec, exp_dir)) as ex:
            for out in ex.map(work, batch, chunksize=1):
                done += 1
                if "failure" in out:
                    failed.append(out["failure"])
                    print(f"[{done}/{len(runs)}] FAILED {out['failure']}", file=sys.stderr, flush=True)
                else:
                    rows.append(out)
                    print(f"[{done}/{len(runs)}] {out['workload_id']}/{out['run']} {out['seconds']:.0f} s",
                          file=sys.stderr, flush=True)
    rows.sort(key=lambda r: (r["set"], r["workload_id"], r["run"]))
    name = "runs.csv" if not args.only else "runs.only.csv"
    with open(exp_dir / name, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=COLUMNS, lineterminator="\n")
        w.writeheader()
        w.writerows(rows)
    if failed:
        (exp_dir / "failures.json").write_text(json.dumps(failed, indent=1) + "\n")
    print(f"{len(rows)} runs, {len(failed)} failed")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
