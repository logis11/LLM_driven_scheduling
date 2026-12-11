"""The tuning procedure (sub-task 12.4, `_dev/docs/spec/jioh/task-12.4-the-tuning-set-and-the-tuning-procedure.md`;
the Phase 12 spec, decisions 5–7): the calibrated table tuned per row on the driver table tuning set.

A tuning procedure (`harness/experiments/<tuning>.yaml`, schema `experiments/schema/tuning-procedure.schema.json`)
names the point's condition and telemetry, the boot default, the grid, how a point is read, the pick, the
identical-pair statement, the table's sentences, the record, and the pins. `lint_procedure` checks it against its
schema and the pins' bytes and expands the grid: the count it states, every point a legal configuration, no point
twice, the boot default and each algorithm's schema default at each cap among the points, every algorithm at every
cap. `plan` adds the tuning set: the files the pinned manifest names, each artifact's bytes the manifest's, each
file's cell and core file, and the scoring spec with each tuning file's entry, its core file's terms verbatim.

A point is one configuration applied where the oracle applies its row: the oracle condition under a table whose
every row is the point's configuration (`point_table`), run by the runner's own `process_run` — the configuration
search's run (`search.work`), with its trace, records and aggregates deleted as the run goes and its outcome kept
in its run directory, which a restart reads in place of the run. `tune` runs the boot default's point on every
file, then every point on every file of each cell that carries a scored term, writes the points file, the waits
and the per-run trace hash list (`runs.sha256.csv`), and reads them: per row the objective (the configuration
search's quantity, its mean over the cell's files), the two passes of the pick, the entries' basis and sentences, the
identical pairs, the table, and the record. `smoke` runs the boot default's point alone on every file and reads its
guards, its waits and its cost, no term opened. `read` rebuilds the record and the table from the points file and
the waits alone — the runs directory's or the committed copies, gzipped, that `write_committed` writes beside the
procedure (sub-task 12.5) — so re-reading reproduces the table's bytes.

Every judgement applied here is data in the procedure, never a constant in code.
"""

import csv
import gzip
import hashlib
import json
import os
import pathlib
import shutil
import subprocess
import sys
import time
from dataclasses import dataclass, field
from fractions import Fraction
from typing import Dict, List, Optional, Tuple

import jsonschema
import yaml

from . import guards, runner, scorer, scoring, search
from .outputs import write_csv

HARNESS = pathlib.Path(__file__).resolve().parents[2]
REPO = HARNESS.parent
EXPERIMENTS = HARNESS / "experiments"
PROCEDURE_SCHEMA = EXPERIMENTS / "schema" / "tuning-procedure.schema.json"
RECORD_SCHEMA = EXPERIMENTS / "schema" / "tuning-record.schema.json"
BOOT_SCHEMA = search.BOOT_SCHEMA
CONFIG_SCHEMA = REPO / "daemon" / "tools"

PINS = ("tuning_set", "scoring_spec", "guard_spec", "boot_default")
GATE_PINS = ("second_gate_spec", "third_gate_spec")   # the RQ0 gate spec a procedure is tuned for, at its first pin
LATENCY = ("input_latency", "app_latency")
POINT_COLUMNS = ("workload_id", "point", "order", "algorithm", "batch_bandwidth_cap", "params", "out",
                 "entity", "metric", "aggregate", "direction", "weight", "value", "censored", "rows", "censored_rows")
SMOKE_COLUMNS = ("workload_id", "mode", "background_wanted", "seconds", "peak_rss_mb", "bytes", "kept_bytes",
                 "trace_bytes", "guards_failed", "longest_wait_us", "wait_kind", "wait_task", "over")
WAIT_COLUMNS = ("workload_id", "point") + search.WAIT_COLUMNS[2:]
HASH_COLUMNS = ("workload_id", "condition", "point", "telemetry", "trace_sha256")
HASHES = "runs.sha256.csv"
INF = "inf"


class TuningError(ValueError):
    """A refusal: the procedure is not legal, the inputs are not the pinned ones, or the reading cannot proceed."""


def is_tuning_procedure(doc) -> bool:
    return isinstance(doc, dict) and "tuning" in doc


def lint_with_set(proc, root) -> List[str]:
    """`lint_procedure` and then the tuning set's files against their manifest (`plan`), as strings."""
    errors = lint_procedure(proc, root)
    if errors:
        return errors
    try:
        plan(proc, root)
    except TuningError as exc:
        return [str(exc)]
    return []


def load_procedure(path):
    with open(path, "r", encoding="utf-8") as f:
        return yaml.safe_load(f)


def _sha256(path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


fmt = scorer.fmt


def _config_schema():
    if str(CONFIG_SCHEMA) not in sys.path:
        sys.path.insert(0, str(CONFIG_SCHEMA))
    from drivertable import config_schema                 # noqa: E402  daemon/tools/drivertable/config_schema.py
    return config_schema


# ------------------------------------------------------------------ the grid

def schema_default_config(algorithm, cap) -> dict:
    """An algorithm's schema default at a cap, composed as the mapper composes a missing entry (data-contracts §10):
    the config schema's defaults with the cap, LOTTERY's batch_share min(schema default, cap)."""
    params = _config_schema().schema_default(algorithm)
    if algorithm == "LOTTERY" and cap is not None:
        params["batch_share"] = min(params["batch_share"], cap)
    return search.canonical({"algorithm": algorithm, "params": params, "batch_bandwidth_cap": cap})


def moves(config, boot) -> int:
    """How many values a configuration moves from the boot default (decision 13): the algorithm, the cap and each
    parameter counting one each; under another algorithm than the boot default's, every parameter is a moved value."""
    n = int(config.get("batch_bandwidth_cap") != boot.get("batch_bandwidth_cap"))
    params = config.get("params") or {}
    if config["algorithm"] != boot["algorithm"]:
        return 1 + n + len(params)
    return n + sum(1 for k, v in params.items() if (boot.get("params") or {}).get(k) != v)


def caps_of(points) -> List:
    out = []
    for p in points:
        c = p.config["batch_bandwidth_cap"]
        if c not in out:
            out.append(c)
    return out


def point_table(config) -> dict:
    """The table whose every row is `config`: the 32 (mode, background_wanted) rows, each row's cap, default
    algorithm and that entry's params the point's. The daemon composes every row to `config`."""
    cs = _config_schema()
    algorithm = config["algorithm"]
    rows = [{"mode": m, "background_wanted": w, "batch_bandwidth_cap": config.get("batch_bandwidth_cap"),
             "default": algorithm, "justification": "a tuning point",
             "entries": {algorithm: {"params": dict(config.get("params") or {}), "basis": "tuned",
                                     "justification": "a tuning point"}}}
            for m in cs.MODES for w in (True, False)]
    return {"role": "calibrated", "rows": rows}


# ------------------------------------------------------------------ the lint and the plan

@dataclass
class Plan:
    """What a legal procedure expands to with its tuning set."""
    proc: dict
    points: List[search.Point]
    by_id: Dict[str, search.Point]
    boot: str                                        # the boot default's point id
    boot_config: dict
    schema_defaults: Dict[Tuple[str, object], str]   # (algorithm, cap) -> point id
    manifest: dict
    workloads: Dict[str, pathlib.Path]               # tuning file id -> compiled artifact
    cells: Dict[Tuple[str, bool], List[str]]         # (mode, background_wanted) -> its files, by draw
    core: Dict[str, str]                             # tuning file id -> core file id
    scoring_spec: dict

    def terms(self, wid) -> List[dict]:
        entry = (self.scoring_spec.get("files") or {}).get(wid)
        return [] if not entry else [
            {"entity": scorer._term_key(t)[0], "metric": t["metric"], "aggregate": scorer._term_key(t)[2],
             "direction": t["direction"], "weight": fmt(Fraction(str(t["weight"])))} for t in entry["terms"]]

    def scored(self, cell) -> bool:
        return all(self.terms(w) for w in self.cells[cell])


def _schema_errors(doc, schema_path):
    validator = jsonschema.Draft202012Validator(json.loads(pathlib.Path(schema_path).read_text()))
    out = []
    for err in sorted(validator.iter_errors(doc), key=lambda e: [str(p) for p in e.absolute_path]):
        where = "/".join(str(p) for p in err.absolute_path)
        out.append(f"{where + ': ' if where else ''}{err.message}")
    return out


def _git_show(root, commit, path) -> Optional[bytes]:
    done = subprocess.run(["git", "-C", str(root), "show", f"{commit}:{path}"], capture_output=True)
    return done.stdout if done.returncode == 0 else None


def _is_ancestor(root, commit) -> bool:
    return subprocess.run(["git", "-C", str(root), "merge-base", "--is-ancestor", commit, "HEAD"],
                          capture_output=True).returncode == 0


def gate_pin(proc) -> Tuple[str, dict]:
    """(the pin's name, the pin): the RQ0 gate spec the procedure is tuned for, at its first pin — the second
    (sub-task 12.4) or the third (sub-task 13.6)."""
    pins = proc.get("pins") or {}
    named = [n for n in GATE_PINS if n in pins]
    return (named[0], pins[named[0]] or {}) if named else (GATE_PINS[0], {})


def pin_errors(proc, root) -> List[str]:
    """Each file pin against its bytes; the guard spec's version; the RQ0 gate spec at its first pin, the pinned
    commit an ancestor of HEAD holding the pinned bytes."""
    root = pathlib.Path(root)
    errors = []
    pins = proc.get("pins") or {}
    for name in PINS:
        pin = pins.get(name) or {}
        path = root / str(pin.get("path", ""))
        if not path.is_file():
            errors.append(f"pins/{name}: {pin.get('path')!r} is not a file under {root}")
            continue
        actual = _sha256(path)
        if actual != pin.get("sha256"):
            errors.append(f"pins/{name}: sha256 {actual} of {pin.get('path')} != pinned {pin.get('sha256')}")
    gpin = pins.get("guard_spec") or {}
    gpath = root / str(gpin.get("path", ""))
    if gpath.is_file() and "version" in gpin:
        version = str((yaml.safe_load(gpath.read_text()) or {}).get("version"))
        if version != str(gpin["version"]):
            errors.append(f"pins/guard_spec: version {version!r} != pinned {gpin['version']!r}")
    name, gate = gate_pin(proc)
    data = _git_show(root, gate.get("commit", ""), gate.get("path", ""))
    if data is None:
        errors.append(f"pins/{name}: no {gate.get('path')!r} at commit {gate.get('commit')!r}")
    elif hashlib.sha256(data).hexdigest() != gate.get("sha256"):
        errors.append(f"pins/{name}: {gate.get('path')} at {gate.get('commit')} is not the pinned bytes")
    elif not _is_ancestor(root, gate["commit"]):
        errors.append(f"pins/{name}: commit {gate['commit']} is not an ancestor of HEAD")
    return errors


def canonical_block(value) -> str:
    """A block's parsed value as canonical JSON — what decision 2's check (sub-task 13.6) holds byte for byte."""
    return json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=False)


def carried_errors(proc, root) -> List[str]:
    """Sub-task 13.6, decision 2: each block `carried` names, its parsed value the same as the earlier file's,
    byte for byte in canonical JSON."""
    carried = proc.get("carried")
    if not carried:
        return []
    path = pathlib.Path(root) / carried["path"]
    if not path.is_file():
        return [f"carried: {carried['path']!r} is not a file under {root}"]
    earlier = load_procedure(path)
    return [f"carried: the block {b!r} is not {carried['path']}'s" for b in carried["blocks"]
            if b not in proc or b not in earlier or canonical_block(proc[b]) != canonical_block(earlier[b])]


def grid_errors(proc, boot_config) -> List[str]:
    """The grid against decisions 8–10's structural checks."""
    errors = []
    points = search.expand_grid(proc["grid"])
    by_key, counts = {}, {}
    validator = jsonschema.Draft202012Validator(json.loads(BOOT_SCHEMA.read_text()))
    for p in points:
        counts[p.config["algorithm"]] = counts.get(p.config["algorithm"], 0) + 1
        bad = jsonschema.exceptions.best_match(validator.iter_errors(p.config))
        if bad is not None:
            errors.append(f"grid: point {p.id} is not a legal configuration: {bad.message}")
        share, cap = (p.config["params"] or {}).get("batch_share"), p.config["batch_bandwidth_cap"]
        if share is not None and cap is not None and share > cap:
            errors.append(f"grid: point {p.id}: batch_share {share} exceeds the cap {cap}")
        if p.key in by_key:
            errors.append(f"grid: point {p.id} appears twice")
        by_key[p.key] = p
    if len(points) != proc["grid"]["points"]:
        errors.append(f"grid: the blocks expand to {len(points)} points "
                      f"({', '.join(f'{a} {n}' for a, n in counts.items())}), the procedure states "
                      f"{proc['grid']['points']}")
    if search.config_key(boot_config) not in by_key:
        errors.append("grid: the boot default is not a point")
    caps = caps_of(points)
    for algorithm in _config_schema().ALGORITHMS:
        for cap in caps:
            if not any(p.config["algorithm"] == algorithm and p.config["batch_bandwidth_cap"] == cap for p in points):
                errors.append(f"grid: {algorithm} has no point at cap {cap}")
            elif search.config_key(schema_default_config(algorithm, cap)) not in by_key:
                errors.append(f"grid: {algorithm}'s schema default at cap {cap} is not a point")
    return errors


def lint_procedure(proc, root) -> List[str]:
    """Every problem with a tuning procedure (a dict, or a path to one), as strings; empty means legal. The tuning
    set's files are checked by `plan`."""
    if not isinstance(proc, dict):
        proc = load_procedure(proc)
    root = pathlib.Path(root)
    errors = _schema_errors(proc, PROCEDURE_SCHEMA)
    if errors:
        return errors
    errors += pin_errors(proc, root)
    errors += carried_errors(proc, root)
    boot_path = root / proc["pins"]["boot_default"]["path"]
    if not boot_path.is_file():
        return errors
    if boot_path.stem != proc["boot_default"]:
        errors.append(f"boot_default: {proc['boot_default']!r} is not the pinned file's stem {boot_path.stem!r}")
    errors += grid_errors(proc, json.loads(boot_path.read_text()))
    return errors


def tuning_records(manifest) -> Dict[str, dict]:
    """{tuning file id: its record}, from the manifest's `tuning` section, each with its artifact's relpath."""
    out = {}
    for rel, record in (manifest.get("tuning") or {}).items():
        wid = pathlib.PurePosixPath(rel).name[:-len(".workload.json")]
        out[wid] = dict(record, _artifact=rel)
    return out


def plan(proc, root, verify_bytes=True) -> Plan:
    """The procedure expanded with its tuning set, or a `TuningError` naming every problem."""
    if not isinstance(proc, dict):
        proc = load_procedure(proc)
    root = pathlib.Path(root)
    errors = lint_procedure(proc, root)
    if errors:
        raise TuningError("; ".join(errors))
    pins = proc["pins"]
    manifest_file = root / pins["tuning_set"]["path"]
    manifest = json.loads(manifest_file.read_text())
    build = manifest_file.parent / "build"
    records = tuning_records(manifest)
    if not records:
        raise TuningError(f"{pins['tuning_set']['path']}: no `tuning` section")
    workloads, cells, core = {}, {}, {}
    for wid, record in sorted(records.items(), key=lambda kv: (kv[1]["cell"]["mode"],
                                                                 not kv[1]["cell"]["background_wanted"],
                                                                 kv[1]["draw"])):
        path = build / record["_artifact"]
        if not path.is_file():
            errors.append(f"{wid}: no compiled workload at {path} (run `make -C dataset tuning-set`)")
            continue
        if verify_bytes and _sha256(path) != manifest["artifacts"].get(record["_artifact"]):
            errors.append(f"{wid}: {path} is not the artifact the tuning set's manifest pins")
            continue
        workloads[wid] = path
        cells.setdefault((record["cell"]["mode"], bool(record["cell"]["background_wanted"])), []).append(wid)
        core[wid] = record["core"]
    if errors:
        raise TuningError("; ".join(errors))
    cs = _config_schema()
    want = {(m, w) for m in cs.MODES for w in (True, False)}
    if set(cells) != want:
        raise TuningError(f"the tuning set covers {len(cells)} of the 32 cells; missing {sorted(want - set(cells))}")
    sizes = {len(v) for v in cells.values()}
    if len(sizes) != 1:
        raise TuningError(f"the cells hold different numbers of files: {sorted(sizes)}")
    base = scoring.load_spec(root / pins["scoring_spec"]["path"])
    spec = scoring.with_tuning(base, {wid: core[wid] for wid in workloads})
    points = search.expand_grid(proc["grid"])
    by_key = {p.key: p for p in points}
    boot_config = search.canonical(json.loads((root / pins["boot_default"]["path"]).read_text()))
    return Plan(proc=proc, points=points, by_id={p.id: p for p in points}, boot=by_key[search.config_key(boot_config)].id,
                boot_config=boot_config,
                schema_defaults={(a, c): by_key[search.config_key(schema_default_config(a, c))].id
                                 for a in cs.ALGORITHMS for c in caps_of(points)},
                manifest=manifest, workloads=workloads, cells=cells, core=core, scoring_spec=spec)


def refuse_outside(plan_: Plan, workload_file) -> None:
    """The tuning tool refuses a workload outside the tuning set's manifest (decision 4)."""
    if pathlib.Path(workload_file) not in set(plan_.workloads.values()):
        raise TuningError(f"{workload_file}: not a file of the tuning set's manifest")


# ------------------------------------------------------------------ the runs

@dataclass
class TuneContext:
    """What a worker reads beyond its run — sent once to each worker process."""
    run_ctx: runner.RunContext
    guard_spec: dict
    t_ends: Dict[str, int]
    wait_floor: int
    terms: Dict[str, List[dict]]          # the scoring spec's terms per file; empty in the smoke (no term opened)
    delete_traces: bool
    delete_records: bool
    workload_sha: Dict[str, str]          # each tuning file's artifact hash, the manifest's
    table_sha: Dict[str, str]             # each point table's hash
    boot_sha: str


OUTCOME_KEYS = ("guards", "waits", "terms", "trace_sha256", "seconds", "peak_rss", "bytes", "kept_bytes",
                "trace_bytes", "executed", "cached", "results_cached")


def stamp(run: runner.RunSpec, ctx: TuneContext) -> dict:
    """What a run's outcome was read under: the harness's code, the two programs' versions, the input files' bytes,
    the condition, the telemetry and the terms read. A kept outcome is reused only under an equal stamp."""
    machine = ctx.run_ctx.machine
    return {"harness": ctx.run_ctx.harness, "daemon": machine.daemon.version, "simulator": machine.simulator.version,
            "workload_sha256": ctx.workload_sha[run.workload_id], "table_sha256": ctx.table_sha[run.table_stem],
            "boot_sha256": ctx.boot_sha, "condition": run.condition, "telemetry": run.telemetry,
            "terms": json.loads(json.dumps(ctx.terms.get(run.workload_id) or []))}


def kept_outcome(run: runner.RunSpec, ctx: TuneContext) -> Optional[dict]:
    """A finished run's outcome from its run directory (`outcome.json`), when its stamp is the run's; else None."""
    path = ctx.run_ctx.exp_dir / run.workload_id / run.name / "outcome.json"
    if not path.is_file():
        return None
    doc = json.loads(path.read_text())
    if doc.get("stamp") != stamp(run, ctx):
        return None
    return {k: doc[k] for k in OUTCOME_KEYS}


def point_run(plan_: Plan, wid: str, pid: str, machine: runner.Machine, tables_dir) -> runner.RunSpec:
    proc = plan_.proc
    refuse_outside(plan_, plan_.workloads[wid])
    return runner.RunSpec(workload_id=wid, condition=proc["point"]["condition"], table=f"calibrated@{pid}", seed="",
                          boot_default="", boot_file=machine.boot_defaults_dir / f"{proc['boot_default']}.json",
                          workload_file=plan_.workloads[wid], telemetry=proc["point"]["telemetry"],
                          table_file=pathlib.Path(tables_dir) / f"{pid}.yaml")


def run_name(plan_: Plan, pid: str) -> str:
    return f"{plan_.proc['point']['condition']}@{pid}~{plan_.proc['point']['telemetry']}"


def work(run: runner.RunSpec, ctx: TuneContext) -> dict:
    """One point on one file: the runner's `process_run`, the guards on it, the wait check on its trace, and — in
    the tuning run — the scored terms' values; then the trace deleted, the run directory's link and the simulator's
    execution-cache entry that holds it (decision 24), and the records and aggregates, the results-cache entry and
    the run directory's links to it (decided on the smoke's cost, decision 21); the outcome written beside them,
    `outcome.json` under the run's stamp, which a restart reads in place of the run. Returns the outcome."""
    out = runner.process_run(run, ctx.run_ctx)
    if "failure" in out:
        return out
    run_dir = ctx.run_ctx.exp_dir / run.workload_id / run.name
    rows = out.pop("aggregates")
    out.pop("grade_rows", None)
    gr = search._guard_run(run, run_dir, out["messages"])
    out["guards"] = guards.evaluate([gr], ctx.guard_spec, rows, ctx.run_ctx.scoring_spec)
    trace = run_dir / "trace.jsonl.gz"
    out["waits"] = search.wait_reading(trace, ctx.t_ends[run.workload_id], ctx.wait_floor)
    terms = ctx.terms.get(run.workload_id) or []
    out["terms"] = term_counts(rows, terms, search.term_values(rows, terms, f"{run.workload_id}/{run.name}")
                               if terms else [])
    del rows
    out["trace_sha256"] = (run_dir / "trace.rerun.sha256").read_text().split()[0]
    out["trace_bytes"] = trace.stat().st_size
    if ctx.delete_traces:
        trace.unlink(missing_ok=True)
        shutil.rmtree(out["simulator_entry"], ignore_errors=True)
    if ctx.delete_records:
        for name in runner.RESULT_FILES:
            (run_dir / name).unlink(missing_ok=True)
        shutil.rmtree(out["results_entry"], ignore_errors=True)
    out["kept_bytes"] = runner._bytes_on_disk([run_dir, out["daemon_entry"], out["results_entry"]])
    doc = {"stamp": stamp(run, ctx), **{k: out[k] for k in OUTCOME_KEYS}}
    tmp = run_dir / f".outcome.json.{os.getpid()}"
    tmp.write_text(json.dumps(doc, indent=1, default=str) + "\n")
    tmp.replace(run_dir / "outcome.json")
    return {k: out[k] for k in OUTCOME_KEYS}


def term_counts(agg_rows, terms, values) -> List[dict]:
    """Each term's value (`search.term_values`, in the terms' order) with, for a latency term, its row count and its
    censored count in the run's aggregates — the `count` and `censored_count` rows beside the term's own key
    (docs/harness/metrics.md §8) — sub-task 13.6, decision 4; empty for any other term."""
    index = scorer._runs(agg_rows)
    run = next(iter(index.values())) if len(index) == 1 else {}
    out = []
    for term, v in zip(terms, values):
        rows = censored = ""
        if term["metric"] in LATENCY:
            key = scorer._term_key(term)
            rows = int(run.get(key[:2] + ("count",) + key[3:], 0))
            censored = int(run.get(key[:2] + ("censored_count",) + key[3:], 0))
        out.append({**v, "rows": rows, "censored_rows": censored})
    return out


_CTX: Optional[TuneContext] = None


def _init_worker(ctx: TuneContext):
    global _CTX
    _CTX = ctx


def _work(run):
    return work(run, _CTX)


def run_all(runs, ctx: TuneContext, progress=None):
    """Every run's `work`, as (run, outcome) pairs in the order they finish — `runner.run_all`'s two pools."""
    import concurrent.futures
    import multiprocessing
    machine = ctx.run_ctx.machine
    total = len(runs)
    if machine.workers <= 1:
        for k, run in enumerate(runs, 1):
            out = work(run, ctx)
            if progress:
                progress(k, total, run, out)
            yield run, out
        return
    by_size = sorted(runs, key=lambda r: -r.workload_file.stat().st_size)
    heavy = [r for r in by_size if runner.is_heavy(r, machine)]
    light = [r for r in by_size if not runner.is_heavy(r, machine)]
    spawn = multiprocessing.get_context("spawn")
    pools = [concurrent.futures.ProcessPoolExecutor(max_workers=machine.workers, mp_context=spawn,
                                                    initializer=_init_worker, initargs=(ctx,))]
    if heavy:
        pools.append(concurrent.futures.ProcessPoolExecutor(max_workers=max(1, machine.heavy_workers),
                                                            mp_context=spawn, initializer=_init_worker,
                                                            initargs=(ctx,), max_tasks_per_child=1))
    try:
        futures = {pools[0].submit(_work, r): r for r in light}
        futures.update({pools[-1].submit(_work, r): r for r in heavy})
        for k, fut in enumerate(concurrent.futures.as_completed(futures), 1):
            run, out = futures[fut], fut.result()
            if progress:
                progress(k, total, run, out)
            yield run, out
    finally:
        for pool in pools:
            pool.shutdown(wait=True, cancel_futures=True)


def _context(plan_: Plan, machine, exp_dir, root, smoke) -> TuneContext:
    root = pathlib.Path(root)
    pins = plan_.proc["pins"]
    tables = pathlib.Path(exp_dir) / "tables"
    records = tuning_records(plan_.manifest)
    run_ctx = runner.RunContext(machine=machine, exp_dir=exp_dir, table_path=exp_dir / "tables" / f"{plan_.boot}.yaml",
                                scoring_spec=plan_.scoring_spec, harness=runner.harness_version())
    wc = search._wait_check()
    return TuneContext(run_ctx=run_ctx, guard_spec=guards.load_spec(root / pins["guard_spec"]["path"]),
                       t_ends={w: wc.t_end_of(str(p)) for w, p in plan_.workloads.items()},
                       wait_floor=int(plan_.proc["pick"]["out_of_pick"]["longest_wait_us"]),
                       terms={} if smoke else {w: (plan_.scoring_spec["files"].get(w) or {}).get("terms") or []
                                               for w in plan_.workloads},
                       delete_traces=bool(plan_.proc["record"].get("delete_traces")),
                       delete_records=bool(plan_.proc["record"].get("delete_records")),
                       workload_sha={w: plan_.manifest["artifacts"][records[w]["_artifact"]] for w in plan_.workloads},
                       table_sha={p.stem: _sha256(p) for p in tables.glob("*.yaml")},
                       boot_sha=_sha256(machine.boot_defaults_dir / f"{plan_.proc['boot_default']}.json"))


def write_tables(plan_: Plan, tables_dir, procedure_name, pids=None):
    tables_dir = pathlib.Path(tables_dir)
    tables_dir.mkdir(parents=True, exist_ok=True)
    for p in plan_.points:
        if pids is not None and p.id not in pids:
            continue
        path = tables_dir / f"{p.id}.yaml"
        text = (f"# the table of point {p.id}: every row the one configuration — generated by "
                f"harness/tools/harness/tuning.py from {procedure_name}, never committed\n"
                + yaml.safe_dump(point_table(p.config), sort_keys=False))
        if not path.is_file() or path.read_text() != text:
            path.write_text(text)


@dataclass
class Result:
    record: Optional[dict] = None
    table: Optional[bytes] = None
    smoke: Optional[dict] = None
    failed: List[str] = field(default_factory=list)
    stopped: Optional[str] = None
    exp_dir: Optional[pathlib.Path] = None
    ran: int = 0                          # runs executed in this call
    reused: int = 0                       # runs whose kept outcome was read in place of the run


def run_or_reuse(runs, ctx: TuneContext, result: Result, progress=None):
    """(run, outcome) for every run: a kept outcome under the run's stamp read, every other run executed."""
    pending = []
    for run in runs:
        kept = kept_outcome(run, ctx)
        if kept is None:
            pending.append(run)
        else:
            result.reused += 1
            yield run, kept
    for run, out in run_all(pending, ctx, progress):
        result.ran += 1
        yield run, out


def _begin(proc_path, machine, root):
    root = pathlib.Path(root)
    proc = load_procedure(proc_path)
    refused = runner.program_pin_errors(proc, machine)
    if refused:
        raise TuningError("the procedure's program pins do not match the machine configuration: " + "; ".join(refused))
    plan_ = plan(proc, root)
    exp_dir = machine.runs_dir / proc["tuning"]
    return proc, plan_, exp_dir


def smoke(proc_path, machine: runner.Machine, root, progress=None) -> Result:
    """Decision 21's smoke: the boot default's point on every tuning file, read for guards and cost alone — no
    term opened. Writes `smoke/` under the procedure's runs directory: the guards, the waits and the costs."""
    proc, plan_, exp_dir = _begin(proc_path, machine, root)
    write_tables(plan_, exp_dir / "tables", pathlib.Path(proc_path).name, pids={plan_.boot})
    ctx = _context(plan_, machine, exp_dir, root, smoke=True)
    runs = [point_run(plan_, w, plan_.boot, machine, exp_dir / "tables") for w in plan_.workloads]
    result = Result(exp_dir=exp_dir)
    outcomes = {}
    t0 = time.time()
    for run, out in run_or_reuse(runs, ctx, result, progress):
        if "failure" in out:
            result.failed.append(f"{run.workload_id}/{run.name}: {out['failure']}")
            continue
        outcomes[run.workload_id] = out
    wall = time.time() - t0
    out_dir = exp_dir / "smoke"
    out_dir.mkdir(parents=True, exist_ok=True)
    if result.failed:
        (out_dir / "failures.json").write_text(json.dumps(result.failed, indent=1) + "\n")
        result.stopped = f"{len(result.failed)} run(s) failed"
        return result
    result.smoke = smoke_report(plan_, outcomes, wall, machine)
    write_smoke(result.smoke, outcomes, plan_, out_dir)
    return result


def smoke_report(plan_: Plan, outcomes, wall, machine) -> dict:
    """The smoke's reading: per file its guards, its longest wait and its cost; the tuning run's cost projected from
    it — each scored cell's files under every further point at its boot-default run's time and kept bytes."""
    record = tuning_records(plan_.manifest)
    files = []
    for wid, o in sorted(outcomes.items()):
        failed = [f"{g['guard']}: {g['reason']}" for g in o["guards"] if g["result"] == "fail"]
        cell = record[wid]["cell"]
        files.append({"workload_id": wid, "mode": cell["mode"], "background_wanted": cell["background_wanted"],
                      "seconds": o["seconds"], "peak_rss_mb": round(o["peak_rss"] / (1 << 20)), "bytes": o["bytes"],
                      "kept_bytes": o["kept_bytes"], "trace_bytes": o["trace_bytes"], "guards_failed": failed,
                      "longest_wait_us": o["waits"]["longest_us"], "wait_kind": o["waits"]["kind"],
                      "wait_task": o["waits"]["task"], "over": o["waits"]["over"]})
    scored = {w for cell, ws in plan_.cells.items() if plan_.scored(cell) for w in ws}
    further = len(plan_.points) - 1
    by = {f["workload_id"]: f for f in files}
    cpu = sum(by[w]["seconds"] for w in scored) * further
    kept = sum(by[w]["kept_bytes"] for w in scored) * further
    heavy = [w for w in scored if plan_.workloads[w].stat().st_size >= machine.heavy_mb * (1 << 20)]
    heavy_s = sum(by[w]["seconds"] for w in heavy) * further
    light_s = cpu - heavy_s
    wall_est = max(light_s / max(1, machine.workers), heavy_s / max(1, machine.heavy_workers))
    return {"files": files, "runs": len(files), "wall_seconds": round(wall, 1),
            "guard_failures": sum(1 for f in files if f["guards_failed"]),
            "waits_over": sum(1 for f in files if f["over"]),
            "projection": {"scored_files": len(scored), "further_points": further,
                           "runs": len(scored) * further, "run_seconds": round(cpu),
                           "heavy_files": len(heavy), "heavy_run_seconds": round(heavy_s),
                           "workers": machine.workers, "heavy_workers": machine.heavy_workers,
                           "wall_seconds_estimate": round(wall_est), "kept_bytes": kept,
                           "peak_trace_bytes": max((by[w]["trace_bytes"] for w in scored), default=0)}}


def write_smoke(report, outcomes, plan_, out_dir):
    write_csv(({**f, "guards_failed": "; ".join(f["guards_failed"])} for f in report["files"]), SMOKE_COLUMNS,
              out_dir / "files.csv")
    write_csv((g for w in sorted(outcomes) for g in outcomes[w]["guards"]), guards.COLUMNS, out_dir / "guards.csv")
    (out_dir / "smoke.json").write_text(json.dumps(report, indent=1) + "\n")


def tune(proc_path, machine: runner.Machine, root, progress=None) -> Result:
    """The tuning run (sub-task 12.5): the boot default's point on every file, then every point on every file of a
    scored cell, the points file, and the reading — the record and the table."""
    proc, plan_, exp_dir = _begin(proc_path, machine, root)
    tables = exp_dir / "tables"
    write_tables(plan_, tables, pathlib.Path(proc_path).name)
    ctx = _context(plan_, machine, exp_dir, root, smoke=False)
    result = Result(exp_dir=exp_dir)
    outcomes: Dict[tuple, dict] = {}
    times = []

    def go(runs):
        for run, out in run_or_reuse(runs, ctx, result, progress):
            if "failure" in out:
                result.failed.append(f"{run.workload_id}/{run.name}: {out['failure']}")
                continue
            outcomes[(run.workload_id, run.table_stem)] = out
            times.append((run.workload_id, run.table_stem, out["seconds"], round(out["peak_rss"] / (1 << 20)),
                          out["bytes"], out["kept_bytes"]))

    scored = [w for cell, ws in plan_.cells.items() if plan_.scored(cell) for w in ws]
    go([point_run(plan_, w, plan_.boot, machine, tables) for w in plan_.workloads])     # every file: the reference
    if not result.failed:
        go([point_run(plan_, w, p.id, machine, tables) for w in scored for p in plan_.points if p.id != plan_.boot])
    with open(exp_dir / "run-times.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["workload_id", "point", "seconds", "peak_rss_mb", "bytes", "kept_bytes"])
        w.writerows(sorted(times))
    if result.failed:
        (exp_dir / "failures.json").write_text(json.dumps(result.failed, indent=1) + "\n")
        result.stopped = f"{len(result.failed)} run(s) failed"
        return result
    write_outputs(plan_, outcomes, exp_dir)
    result.record, result.table = read(proc_path, exp_dir, root)
    return result


def out_reasons(outcome, proc) -> List[str]:
    """What took a point's run out of the pick (decision 15): each failed guard, and a wait over the bound."""
    rule = proc["pick"]["out_of_pick"]
    reasons = []
    if rule.get("guards"):
        reasons += [f"{g['guard']}: {g['reason']}" for g in outcome["guards"] if g["result"] == "fail"]
    w = outcome["waits"]
    if w["longest_us"] > int(rule["longest_wait_us"]):
        reasons.append(f"wait_check: {w['task']} waited {w['longest_us']} µs ({w['kind']})")
    return reasons


def write_outputs(plan_: Plan, outcomes: Dict[tuple, dict], exp_dir):
    """The points file the reading reads, the guards, the waits, and the per-run trace hash list (12.5 spec,
    decision 5)."""
    exp_dir = pathlib.Path(exp_dir)
    order = {p.id: p.order for p in plan_.points}
    keys = sorted(outcomes, key=lambda k: (k[0], order[k[1]]))
    write_csv((g for k in keys for g in outcomes[k]["guards"]), guards.COLUMNS, exp_dir / "guards.csv")
    write_csv(({"workload_id": k[0], "point": k[1], **outcomes[k]["waits"]} for k in keys), WAIT_COLUMNS,
              exp_dir / "waits.csv")
    point = plan_.proc["point"]
    write_csv(({"workload_id": k[0], "condition": point["condition"], "point": k[1], "telemetry": point["telemetry"],
                "trace_sha256": outcomes[k]["trace_sha256"]} for k in keys), HASH_COLUMNS, exp_dir / HASHES)
    rows = []
    for wid, pid in keys:
        o, p = outcomes[(wid, pid)], plan_.by_id[pid]
        base = {"workload_id": wid, "point": pid, "order": p.order, "algorithm": p.config["algorithm"],
                "batch_bandwidth_cap": "" if p.config["batch_bandwidth_cap"] is None else p.config["batch_bandwidth_cap"],
                "params": json.dumps(p.config["params"], sort_keys=True, separators=(",", ":")),
                "out": "; ".join(out_reasons(o, plan_.proc))}
        for t in o["terms"]:
            rows.append({**base, **{k: t.get(k, "") for k in ("entity", "metric", "aggregate", "direction", "weight",
                                                               "value", "censored", "rows", "censored_rows")}})
    write_csv(rows, POINT_COLUMNS, exp_dir / "points.csv")


def output_file(directory, name) -> pathlib.Path:
    """`name` in `directory` — the runs directory's plain file, or the committed copy, `name` gzipped."""
    directory = pathlib.Path(directory)
    plain = directory / name
    return plain if plain.is_file() or not (directory / f"{name}.gz").is_file() else directory / f"{name}.gz"


def _open_text(path):
    path = pathlib.Path(path)
    if path.suffix == ".gz":
        return gzip.open(path, "rt", newline="", encoding="utf-8")
    return open(path, newline="", encoding="utf-8")


def content_sha256(path) -> str:
    """The SHA-256 of a file's bytes, uncompressed — a gzipped file read through gzip."""
    path = pathlib.Path(path)
    if path.suffix != ".gz":
        return _sha256(path)
    h = hashlib.sha256()
    with gzip.open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def read_points(path) -> Dict[str, Dict[str, dict]]:
    """The points file back as {workload: {point: {values, out}}}."""
    out: Dict[str, Dict[str, dict]] = {}
    with _open_text(path) as f:
        for r in csv.DictReader(f):
            p = out.setdefault(r["workload_id"], {}).setdefault(
                r["point"], {"values": [], "censored": [], "counts": [],
                             "out": [x for x in r["out"].split("; ") if x]})
            p["values"].append(Fraction(r["value"]))
            p["censored"].append(int(r["censored"]))
            if r.get("rows"):        # a latency term's row and censored counts (sub-task 13.6, decision 4)
                p["counts"].append({"entity": r["entity"], "metric": r["metric"], "aggregate": r["aggregate"],
                                    "rows": int(r["rows"]), "censored_rows": int(r["censored_rows"])})
    return out


def read_waits(path) -> Dict[Tuple[str, str], int]:
    out = {}
    with _open_text(path) as f:
        for r in csv.DictReader(f):
            out[(r["workload_id"], r["point"])] = int(r["longest_us"])
    return out


def _gzip_bytes(data: bytes) -> bytes:
    """`data` gzipped with no name and no time in the header, so the same bytes give the same file."""
    import io
    buf = io.BytesIO()
    with gzip.GzipFile(filename="", mode="wb", fileobj=buf, mtime=0) as f:
        f.write(data)
    return buf.getvalue()


def write_committed(record, exp_dir, out_dir) -> Dict[str, str]:
    """The tuning run's committed copies beside the procedure (12.5 spec, decision 5): the record, the points file and
    the waits file gzipped, the record's rendering, and the per-run trace hash list. Returns {file: the SHA-256 of
    its bytes uncompressed}."""
    exp_dir, out_dir = pathlib.Path(exp_dir), pathlib.Path(out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    text = json.dumps(record, indent=1, ensure_ascii=False, default=str) + "\n"
    files = {"record.json": text.encode("utf-8"), "points.csv": (exp_dir / "points.csv").read_bytes(),
             "waits.csv": (exp_dir / "waits.csv").read_bytes()}
    hashes = {}
    for name, data in files.items():
        (out_dir / f"{name}.gz").write_bytes(_gzip_bytes(data))
        hashes[f"{name}.gz"] = hashlib.sha256(data).hexdigest()
    (out_dir / "record.md").write_text(render(record), encoding="utf-8")
    shutil.copyfile(exp_dir / HASHES, out_dir / HASHES)
    for name in ("record.md", HASHES):
        hashes[name] = _sha256(out_dir / name)
    return hashes


def write_reread(record, out_dir) -> Dict[str, str]:
    """A re-read's record beside the committed copies it was read from (sub-task 12.6, decision 9): `record.json.gz`
    and `record.md`; the points file, the waits and the hash list stay as the tuning run wrote them. Returns {file:
    the SHA-256 of its bytes, uncompressed}."""
    out_dir = pathlib.Path(out_dir)
    data = (json.dumps(record, indent=1, ensure_ascii=False, default=str) + "\n").encode("utf-8")
    (out_dir / "record.json.gz").write_bytes(_gzip_bytes(data))
    (out_dir / "record.md").write_text(render(record), encoding="utf-8")
    return {"record.json.gz": hashlib.sha256(data).hexdigest(), "record.md": _sha256(out_dir / "record.md")}


# ------------------------------------------------------------------ the reading

def floors_of(proc):
    f = proc["reading"]["floors"]
    return scorer.floors_for(Fraction(str(f["latency_us"])), Fraction(str(f["fraction"])))


@dataclass(frozen=True)
class Q:
    """A point's quantity on a file or its mean over a cell: finite, or above every finite one (decision 7), the
    infinite ones ordered by the raw value of the term that made them so (`key`: (file, term) and its value)."""
    value: Fraction = Fraction(0)
    inf: Optional[tuple] = None                    # ((file, term index), raw value, direction) when infinite

    def rank(self):
        if self.inf is None:
            return (0, self.value)
        (_where, raw, direction) = self.inf
        return (1, -raw if direction == "lower" else raw)

    def text(self):
        return INF if self.inf is not None else fmt(self.value)


def file_quantity(terms, fixed, values, floors) -> Tuple[Optional[Q], List[str]]:
    """(the point's quantity on one file, the terms that take it out of the pick): the configuration search's
    quantity, a term whose fixed value is 0 read as its limit (decision 7)."""
    total = wsum = Fraction(0)
    infinite, worsened = [], []
    for i, (t, f, v) in enumerate(zip(terms, fixed, values)):
        w = Fraction(t["weight"])
        wsum += w
        imp = search._improve(t["direction"], f, v)
        floor = floors[t["aggregate"]]
        if abs(imp) < floor:
            continue
        if f == 0:
            if imp > 0:
                infinite.append((i, v, t["direction"]))
            else:
                worsened.append(f"{t['entity']} {t['aggregate']} worsened by {fmt(-imp)} over a fixed value of 0")
            continue
        total += w * (imp / f)
    if worsened:
        return None, worsened
    if infinite:
        if len(infinite) > 1:
            raise TuningError("a point improves two terms over a fixed value of 0; decision 7 orders such points by "
                              "one term's raw value")
        i, v, d = infinite[0]
        return Q(inf=(i, v, d)), []
    return Q(value=total / wsum), []


def beats(a_values, b_values, terms, floors) -> bool:
    """Whether a point with `a_values` beats one with `b_values` by the floor or more on any term (one file)."""
    return any(search._improve(t["direction"], b, a) >= floors[t["aggregate"]]
               for t, a, b in zip(terms, a_values, b_values))


@dataclass
class Pick:
    """One pass of the pick over its candidates."""
    point: Optional[str]
    best: Optional[str]
    tied: List[str]
    candidates: int
    quantity: Dict[str, Q]


def pick_among(candidates: List[str], q: Dict[str, Q], values: Dict[str, Dict[str, list]], files, terms_of,
               floors, order, boot_config, configs, reference: Optional[str] = None) -> Pick:
    """Decisions 12 and 13 over `candidates`: the best (the highest mean quantity, the first in the grid's order
    among equal ones), the points tied with it to the floor, and the pick among them — `reference` when it is tied
    (decision 14), else the fewest values moved from the boot default, then the highest mean quantity, then the grid's
    order."""
    if not candidates:
        return Pick(point=None, best=None, tied=[], candidates=0, quantity={})
    ranked = sorted(candidates, key=lambda p: (-q[p].rank()[0], -q[p].rank()[1], order[p]))
    best = ranked[0]
    if any(q[p].inf is not None for p in candidates):
        kinds = {q[p].inf[0] for p in candidates if q[p].inf is not None}
        if len(kinds) > 1:
            raise TuningError("points of one pick improve different terms over a fixed value of 0; decision 7 orders "
                              "such points by one term's raw value")
    tied = [p for p in candidates
            if not any(beats(values[best][w], values[p][w], terms_of(w), floors) for w in files)]
    if reference is not None and reference in tied:
        chosen = reference
    else:
        chosen = min(tied, key=lambda p: (moves(configs[p], boot_config), -q[p].rank()[0], -q[p].rank()[1],
                                          order[p]))
    return Pick(point=chosen, best=best, tied=sorted(tied, key=lambda p: order[p]), candidates=len(candidates),
                quantity={p: q[p] for p in candidates})


SCOPES = ("cell", "every-scored-file")


def out_of_pick_files(plan_: Plan, cell) -> List[str]:
    """The files whose guards and waits take a point out of `cell`'s pick (decision 15): the cell's own five, or —
    under `out_of_pick.scope: every-scored-file`, the exclusion widened after the freeze (sub-task 12.6, decision
    2) — every file of every scored cell, the cell's own first, the others in the plan's order."""
    scope = plan_.proc["pick"]["out_of_pick"].get("scope", "cell")
    if scope not in SCOPES:
        raise TuningError(f"pick/out_of_pick/scope: {scope!r} is not one of {SCOPES}")
    own = list(plan_.cells[cell])
    if scope == "cell":
        return own
    return own + [w for c, fs in plan_.cells.items() if c != cell and plan_.scored(c) for w in fs]


def read_row(plan_: Plan, cell, points: Dict[str, Dict[str, dict]]) -> dict:
    """One row's pick from its cell's files' points (decisions 6, 7, 11–17)."""
    proc, floors = plan_.proc, floors_of(plan_.proc)
    files = plan_.cells[cell]
    order = {p.id: p.order for p in plan_.points}
    configs = {p.id: p.config for p in plan_.points}
    row = {"mode": cell[0], "background_wanted": cell[1], "files": files}
    if not plan_.scored(cell):
        row.update({"scored": False, "moved": False, "point": plan_.boot, "entries": {}, "out": []})
        return row
    guarded = out_of_pick_files(plan_, cell)
    missing = [f"{w}/{p.id}" for w in guarded for p in plan_.points if p.id not in points.get(w, {})]
    if missing:
        raise TuningError(f"{len(missing)} point(s) absent from the points file, the first {missing[0]}")
    defect = [f"{w}/{pid}: {r}" for w in guarded for pid, o in points[w].items() for r in o["out"]
              if r.split(":", 1)[0] in proc["pick"]["defect_guards"]]
    if defect:
        raise TuningError("a program defect (decision 17): " + "; ".join(defect[:5]))
    boot_out = {w: points[w][plan_.boot]["out"] for w in guarded if points[w][plan_.boot]["out"]}
    fixed = {w: points[w][plan_.boot]["values"] for w in files}
    others = [w for w in guarded if w not in files]
    out, q, per_file, values = [], {}, {}, {}
    for p in plan_.points:
        reasons, quants = [], []
        for w in others:
            reasons += [f"{w}: {r}" for r in points[w][p.id]["out"]]
        for w in files:
            o = points[w][p.id]
            if o["out"]:
                reasons += [f"{w}: {r}" for r in o["out"]]
                continue
            fq, worse = file_quantity(plan_.terms(w), fixed[w], o["values"], floors)
            if worse:
                reasons += [f"{w}: {r}" for r in worse]
                continue
            quants.append((w, fq))
        if reasons:
            out.append({"point": p.id, "failed": reasons})
            continue
        values[p.id] = {w: points[w][p.id]["values"] for w in files}
        per_file[p.id] = {w: fq for w, fq in quants}
        infs = [fq for _, fq in quants if fq.inf is not None]
        if infs:
            if len(infs) > 1:
                raise TuningError(f"{p.id}: infinite on {len(infs)} files; decision 7 orders such points by one "
                                  "term's raw value")
            w = next(w for w, fq in quants if fq.inf is not None)
            q[p.id] = Q(inf=((w,) + (infs[0].inf[0],), infs[0].inf[1], infs[0].inf[2]))
        else:
            q[p.id] = Q(value=sum((fq.value for _, fq in quants), Fraction(0)) / len(files))
    read = [p.id for p in plan_.points if p.id in q]
    terms_of = plan_.terms
    first = pick_among(read, q, values, files, terms_of, floors, order, plan_.boot_config, configs,
                       reference=plan_.boot if plan_.boot in q else None)
    if first.point is None:
        raise TuningError(f"row {cell}: every point is out of the pick")
    chosen = configs[first.point]
    moved = first.point != plan_.boot
    cap = chosen["batch_bandwidth_cap"]
    entries = {chosen["algorithm"]: {"point": first.point, "basis": "tuned" if moved else "schema-default",
                                     "default": True, "pick": first}}
    for algorithm in _config_schema().ALGORITHMS:
        if algorithm == chosen["algorithm"]:
            continue
        cands = [p for p in read if configs[p]["algorithm"] == algorithm and configs[p]["batch_bandwidth_cap"] == cap]
        sd = plan_.schema_defaults[(algorithm, cap)]
        second = pick_among(cands, q, values, files, terms_of, floors, order, plan_.boot_config, configs,
                            reference=sd if sd in q else None)
        if second.point is None:
            failures = [o for o in out if configs[o["point"]]["algorithm"] == algorithm
                        and configs[o["point"]]["batch_bandwidth_cap"] == cap]
            entries[algorithm] = {"point": sd, "basis": "schema-default", "failed": failures, "pick": second}
        else:
            entries[algorithm] = {"point": second.point,
                                  "basis": "schema-default" if second.point == sd else "tuned", "pick": second}
    best_beats_boot = not (plan_.boot in q and plan_.boot in first.tied)
    row.update({"scored": True, "moved": moved, "point": first.point, "pick": first, "entries": entries,
                "out": out, "boot_out": boot_out, "best_beats_boot": best_beats_boot,
                "per_file": per_file.get(first.point, {})})
    return row


def identical_case(plan_: Plan, a: dict, b: dict) -> Optional[str]:
    """Decision 18's case for a mode whose two rows compose byte-identical default configurations, or None when the
    pair is not identical. `no-gain-past-the-floor` as restated before the tuning run (12.5 spec, decisions 3 and
    4): on neither row does the best point beat the boot default by the floor. Two scored rows of one configuration
    are both moved or both at the boot default, and a scored row stays at the boot default exactly when its best
    point does not beat it by the floor, so the three cases cover every pair whose two rows are both scored or both
    not; a pair of one scored row and one without a term is refused."""
    if search.config_key(plan_.by_id[a["point"]].config) != search.config_key(plan_.by_id[b["point"]].config):
        return None
    if not a["scored"] and not b["scored"]:
        return "no-scored-term"
    if a["scored"] and b["scored"]:
        if a["moved"] and b["moved"]:
            return "the-same-tuned-point"
        if not a["best_beats_boot"] and not b["best_beats_boot"]:
            return "no-gain-past-the-floor"
    raise TuningError(f"mode {a['mode']}: the two rows compose one configuration in none of decision 18's three cases")


def _say(template, **kw) -> str:
    return " ".join(template.split()).format(**kw)


def table_rows(plan_: Plan, rows: Dict[tuple, dict]) -> List[dict]:
    """The calibrated table's rows from the picks, in the table's order: each mode's `true` row, then its `false`."""
    proc = plan_.proc
    say = proc["table"]["justification"]
    ip = proc["identical_pair"]
    cases = {}
    for mode in _config_schema().MODES:
        case = identical_case(plan_, rows[(mode, True)], rows[(mode, False)])
        if case:
            cases[mode] = case
    out = []
    for mode in _config_schema().MODES:
        for wanted in (True, False):
            r = rows[(mode, wanted)]
            config = plan_.by_id[r["point"]].config
            n = len(r["files"])
            if not r["scored"]:
                text = _say(say["row_no_terms"], files=n)
            elif r["moved"]:
                pk = r["pick"]
                text = _say(say["row_moved"], files=n, point=r["point"], quantity=pk.quantity[r["point"]].text(),
                            best=pk.best, best_quantity=pk.quantity[pk.best].text(), tied=len(pk.tied))
            else:
                pk = r["pick"]
                text = _say(say["row_boot"], files=n, best=pk.best, best_quantity=pk.quantity[pk.best].text())
            if r.get("boot_out"):
                text += " " + _say(say["row_boot_out"], failures="; ".join(
                    f"{w}: {', '.join(v)}" for w, v in sorted(r["boot_out"].items())))
            if mode in cases:
                text += " " + ip["sentence"].format(case=ip["cases"][cases[mode]])
            entries = {}
            for algorithm in _config_schema().ALGORITHMS:
                if not r["scored"]:
                    entry_config = schema_default_config(algorithm, config["batch_bandwidth_cap"]) \
                        if algorithm != config["algorithm"] else config
                    entries[algorithm] = {"params": dict(entry_config["params"]), "basis": "schema-default"}
                    continue
                e = r["entries"][algorithm]
                params = dict(plan_.by_id[e["point"]].config["params"])
                entry = {"params": params, "basis": e["basis"]}
                if e.get("default") and e["basis"] == "tuned":
                    entry["justification"] = _say(say["entry_default"], point=e["point"])
                elif e.get("failed") is not None:
                    entry["justification"] = _say(say["entry_failed"], algorithm=algorithm, failures="; ".join(
                        f"{o['point']} ({'; '.join(o['failed'])})" for o in e["failed"]))
                elif e["basis"] == "tuned":
                    pk = e["pick"]
                    entry["justification"] = _say(say["entry_tuned"], algorithm=algorithm, candidates=pk.candidates,
                                                  point=e["point"], quantity=pk.quantity[e["point"]].text(),
                                                  best=pk.best, best_quantity=pk.quantity[pk.best].text(),
                                                  tied=len(pk.tied))
                entries[algorithm] = entry
            doc = {"mode": mode, "background_wanted": wanted, "batch_bandwidth_cap": config["batch_bandwidth_cap"],
                   "default": config["algorithm"], "justification": text}
            if mode in cases:
                doc[ip["field"]] = cases[mode]
            doc["entries"] = entries
            out.append(doc)
    return out


def table_bytes(plan_: Plan, rows, proc_sha, points_sha) -> bytes:
    """The calibrated table's bytes: a header naming what wrote it, then the document."""
    header = ("# The calibrated driver table — the tuning tool's output, byte for byte (harness/tools/tune.py; the\n"
              f"# tuning procedure {plan_.proc['tuning']}, SHA-256 {proc_sha}; its points file, SHA-256\n"
              f"# {points_sha}). Contract: docs/data-contracts.md §10. Nothing here is edited by hand.\n")
    doc = {"role": "calibrated", "rows": table_rows(plan_, rows)}
    return (header + yaml.safe_dump(doc, sort_keys=False, allow_unicode=True, width=120)).encode("utf-8")


def censored_counts(plan_: Plan, r: dict, points) -> List[dict]:
    """Sub-task 13.6, decision 4: per file of a scored row, each latency term's row count and censored count under
    the boot default and under the picked point, from the points file; no rule reads them."""
    out = []
    for w in r["files"]:
        boot, picked = points[w][plan_.boot]["counts"], points[w][r["point"]]["counts"]
        if len(boot) != len(picked):
            raise TuningError(f"{w}: the points file holds the latency terms' counts on one of the boot default and "
                              f"{r['point']} alone")
        out.append({"workload_id": w, "terms": [
            {"entity": b["entity"], "metric": b["metric"], "aggregate": b["aggregate"],
             "boot": {"rows": b["rows"], "censored_rows": b["censored_rows"]},
             "picked": {"rows": p["rows"], "censored_rows": p["censored_rows"]}} for b, p in zip(boot, picked)]})
    return out


def record_rows(plan_: Plan, rows: Dict[tuple, dict], waits: Dict[tuple, int], points=None) -> List[dict]:
    """Decision 25: per row the picked point, its mean and its spread across the five draws, the longest wait on
    each file under the picked point marked against the reopen condition, the ties, the entries and the points out
    of the pick; where the procedure's `record.censored_counts` asks it (sub-task 13.6, decision 4), each latency
    term's row and censored counts under the boot default and the picked point."""
    reopen = int(plan_.proc["record"]["reopen_us"])
    counts = bool(plan_.proc["record"].get("censored_counts"))
    out = []
    for cell in sorted(rows, key=lambda c: (c[0], not c[1])):
        r = rows[cell]
        entry = {"mode": cell[0], "background_wanted": cell[1], "files": r["files"], "scored": r["scored"],
                 "point": r["point"], "moved": r["moved"]}
        if r["scored"]:
            pk = r["pick"]
            draws = [r["per_file"][w].text() for w in r["files"]]
            finite = [r["per_file"][w].value for w in r["files"] if r["per_file"][w].inf is None]
            entry.update({"quantity": pk.quantity[r["point"]].text(), "draws": draws,
                          "spread": fmt(max(finite) - min(finite)) if len(finite) == len(draws) else INF,
                          "best": pk.best, "best_quantity": pk.quantity[pk.best].text(), "tied": pk.tied,
                          "read": pk.candidates, "out": r["out"],
                          "boot_out": {w: v for w, v in sorted(r["boot_out"].items())},
                          "entries": {a: {"point": e["point"], "basis": e["basis"],
                                          **({"tied": len(e["pick"].tied), "read": e["pick"].candidates}
                                             if e["pick"].point else {"failed": len(e.get("failed") or [])})}
                                      for a, e in r["entries"].items()}})
            if counts:
                entry["censored_counts"] = censored_counts(plan_, r, points)
        entry["longest_waits"] = [{"workload_id": w, "longest_us": waits.get((w, r["point"])),
                                   "over_reopen": (waits.get((w, r["point"])) or 0) > reopen}
                                  for w in r["files"] if (w, r["point"]) in waits]
        out.append(entry)
    return out


def read(proc_path, exp_dir, root) -> Tuple[dict, bytes]:
    """The record and the table from the tuning run's points file and waits (`write_outputs`) — re-readable
    without a run (decision 23), from the runs directory or from the committed copies, gzipped (`write_committed`);
    each file's hash is over its uncompressed bytes."""
    proc_path, exp_dir = pathlib.Path(proc_path), pathlib.Path(exp_dir)
    proc = load_procedure(proc_path)
    plan_ = plan(proc, root, verify_bytes=False)
    points_file, waits_file = output_file(exp_dir, "points.csv"), output_file(exp_dir, "waits.csv")
    points = read_points(points_file)
    rows = {cell: read_row(plan_, cell, points) for cell in plan_.cells}
    waits = read_waits(waits_file)
    proc_sha, points_sha = _sha256(proc_path), content_sha256(points_file)
    data = table_bytes(plan_, rows, proc_sha, points_sha)
    cases = {m: identical_case(plan_, rows[(m, True)], rows[(m, False)]) for m in _config_schema().MODES}
    try:
        shown = proc_path.resolve().relative_to(pathlib.Path(root).resolve())
    except ValueError:
        shown = proc_path
    record = {"tuning": proc["tuning"], "procedure": str(shown), "procedure_sha256": proc_sha,
              "points_sha256": points_sha, "waits_sha256": content_sha256(waits_file), "table": proc["table"]["path"],
              "table_sha256": hashlib.sha256(data).hexdigest(), "read": time.strftime("%Y-%m-%dT%H:%M:%S%z"),
              "pins": proc["pins"], "points": len(plan_.points), "files": len(plan_.workloads),
              "boot_default": plan_.boot, "floors": proc["reading"]["floors"],
              "reopen_us": proc["record"]["reopen_us"],
              "rows": record_rows(plan_, rows, waits, points),
              "identical_pairs": {m: c for m, c in cases.items() if c},
              "changes": proc.get("changes") or {}, "statements": proc.get("statements") or []}
    validate_record(record)
    return record, data


def validate_record(record):
    validator = jsonschema.Draft202012Validator(json.loads(RECORD_SCHEMA.read_text()))
    error = jsonschema.exceptions.best_match(validator.iter_errors(json.loads(json.dumps(record, default=str))))
    if error is not None:
        raise TuningError(f"record: {error.message} at {'/'.join(str(p) for p in error.absolute_path)}")


def write_record(record, path):
    pathlib.Path(path).write_text(json.dumps(record, indent=1, ensure_ascii=False, default=str) + "\n",
                                  encoding="utf-8")


# ------------------------------------------------------------------ the renderings

def _table(headers, rows):
    out = ["| " + " | ".join(headers) + " |", "|" + "---|" * len(headers)]
    out += ["| " + " | ".join(str(c) for c in r) + " |" for r in rows]
    return "\n".join(out)


def render(record) -> str:
    """The tuning record as Markdown; every number is the JSON's."""
    lines = [f"# {record['tuning']} — the tuning record", "",
             f"Procedure `{record['procedure']}`, SHA-256 `{record['procedure_sha256']}`; points file SHA-256 "
             f"`{record['points_sha256']}`, waits file SHA-256 `{record['waits_sha256']}`, both over the "
             f"uncompressed bytes; read {record['read']}. {record['points']} points on {record['files']} "
             f"tuning files; fixed the boot default's point `{record['boot_default']}`; floors "
             f"{record['floors']['latency_us']} µs and {record['floors']['fraction']}. The table "
             f"`{record['table']}`, SHA-256 `{record['table_sha256']}`.", "",
             "## Rows", "",
             _table(["row", "point", "moved", "mean", "the five draws", "spread", "best", "tied", "out of the pick",
                     "waits over the reopen condition"],
                    [[f"{r['mode']}, {str(r['background_wanted']).lower()}", f"`{r['point']}`", r["moved"],
                      r.get("quantity", "no term"), ", ".join(r.get("draws", [])), r.get("spread", ""),
                      f"`{r['best']}`" if r.get("best") else "", len(r.get("tied", [])), len(r.get("out", [])),
                      sum(1 for x in r["longest_waits"] if x["over_reopen"])] for r in record["rows"]]), ""]
    if record["identical_pairs"]:
        lines += ["## Identical pairs", "", _table(["mode", "case"], [[m, c] for m, c in
                                                                    record["identical_pairs"].items()]), ""]
    for r in record["rows"]:
        if not r["scored"]:
            continue
        lines += [f"## {r['mode']}, background_wanted {str(r['background_wanted']).lower()}", "",
                  f"Picked `{r['point']}`, mean {r['quantity']} (draws {', '.join(r['draws'])}; spread "
                  f"{r['spread']}); best `{r['best']}` at {r['best_quantity']}, {len(r['tied'])} tied, "
                  f"{r['read']} read.", ""]
        lines += [_table(["algorithm", "point", "basis", "tied / read or failed"],
                         [[a, f"`{e['point']}`", e["basis"],
                           f"{e['tied']} / {e['read']}" if "tied" in e else f"failed {e['failed']}"]
                          for a, e in r["entries"].items()]), ""]
        lines += [_table(["file", "longest wait (µs)", "over the reopen condition"],
                         [[f"`{x['workload_id']}`", x["longest_us"], x["over_reopen"]]
                          for x in r["longest_waits"]]), ""]
        if r.get("censored_counts"):
            lines += ["Each latency term's rows and censored rows, under the boot default and the picked point "
                      "(a censored row enters its term at the serving thread's end minus the wake time, a lower "
                      "bound):", ""]
            lines += [_table(["file", "term", "rows (boot)", "censored (boot)", "rows (picked)", "censored (picked)"],
                             [[f"`{c['workload_id']}`", f"{t['entity']} {t['metric']} {t['aggregate']}",
                               t["boot"]["rows"], t["boot"]["censored_rows"], t["picked"]["rows"],
                               t["picked"]["censored_rows"]] for c in r["censored_counts"] for t in c["terms"]]), ""]
        if r["boot_out"]:
            lines += ["The boot default is out of the pick: " + "; ".join(
                f"`{w}`: {', '.join(v)}" for w, v in r["boot_out"].items()) + ".", ""]
        if r["out"]:
            lines += [f"Out of the pick ({len(r['out'])}):", ""]
            lines += [f"- `{o['point']}` — {'; '.join(o['failed'])}" for o in r["out"]] + [""]
    lines += ["## Changes", "", f"Defects: {len(record['changes'].get('defects') or [])}; deviations: "
              f"{len(record['changes'].get('deviations') or [])}.", ""]
    for kind in ("defects", "deviations"):
        for c in record["changes"].get(kind) or []:
            lines += [f"- {kind[:-1]}: {c}"]
    lines += ["", "## Statements", ""]
    for s in record["statements"]:
        lines += [f"**{s['id']}.** {s['text'].strip()}", ""]
    return "\n".join(lines).rstrip() + "\n"


def render_smoke(report) -> str:
    """The smoke's reading as Markdown: guards, waits and cost; no term."""
    p = report["projection"]
    lines = ["# The tuning smoke — the boot default on every tuning file", "",
             f"{report['runs']} runs in {report['wall_seconds']} s wall; {report['guard_failures']} file(s) with a "
             f"failed guard, {report['waits_over']} with a wait over the out-of-pick bound. Read for guards and "
             "cost alone, no term opened (decision 21).", "",
             "## The tuning run's cost, projected", "",
             f"{p['scored_files']} files of the scored cells × {p['further_points']} further points = {p['runs']} "
             f"runs, {p['run_seconds']} run-seconds at the boot default's times ({p['heavy_files']} heavy files, "
             f"{p['heavy_run_seconds']} s of them); at {p['workers']} workers and {p['heavy_workers']} heavy "
             f"worker(s) about {p['wall_seconds_estimate']} s wall; {p['kept_bytes']} bytes kept as the procedure "
             f"runs it, the largest trace {p['peak_trace_bytes']} bytes while its run lives.", "",
             "## Files", "",
             _table(["file", "row", "seconds", "peak RSS (MB)", "bytes", "kept bytes", "guards failed",
                     "longest wait (µs)", "over"],
                    [[f"`{f['workload_id']}`", f"{f['mode']}, {str(f['background_wanted']).lower()}", f["seconds"],
                      f["peak_rss_mb"], f["bytes"], f["kept_bytes"], "; ".join(f["guards_failed"]) or "none",
                      f["longest_wait_us"], f["over"]] for f in report["files"]])]
    return "\n".join(lines).rstrip() + "\n"


__all__ = ["Plan", "Q", "Result", "TuningError", "beats", "content_sha256", "file_quantity", "identical_case",
           "is_tuning_procedure", "lint_procedure", "lint_with_set",
           "load_procedure", "moves", "output_file", "pick_among", "plan", "point_table", "read", "read_row", "render",
           "render_smoke", "schema_default_config", "smoke", "table_bytes", "table_rows", "tune", "write_committed"]
