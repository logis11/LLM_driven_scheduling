"""Re-runs of the tuning run's own runs, their traces kept (sub-task 13.2, `_dev/docs/spec/jioh/task-13.2-the-audit.md`,
decision 7): the trace diagnostics' runs on the driver table tuning set.

A reruns spec (`harness/experiments/<reruns>.yaml`, a top-level `reruns` key; schema
`experiments/schema/reruns-spec.schema.json`) pins the tuning procedure, the tuning run's per-run trace hash list and
the calibrated table by path and SHA-256, and names per cell the point its row composes. `lint` checks the pins'
bytes, each cell's point against the row the pinned table holds, and every run against the hash list. `plan` gives
the runs: on every tuning file the boot default's point, and where its cell's row composes another point, that point
— each a run of the tuning run, the oracle condition under a table whose every row is the point (`tuning.point_run`).
`rerun` runs them by the tuning procedure's own `work` with nothing deleted, checks each run's trace against the hash
the tuning run recorded, and writes `reruns.csv` under the reruns' runs directory.

Every judgement applied here is data in the spec, never a constant in code."""

import csv
import dataclasses
import hashlib
import json
import pathlib
from typing import Dict, List, Optional, Tuple

import jsonschema
import yaml

from . import runner, search, tuning

HARNESS = pathlib.Path(__file__).resolve().parents[2]
SCHEMA = HARNESS / "experiments" / "schema" / "reruns-spec.schema.json"
PINS = ("procedure", "hashes", "table")
COLUMNS = ("workload_id", "cell", "role", "point", "trace_sha256", "recorded_sha256", "match", "run_dir")


class RerunsError(ValueError):
    pass


def is_reruns_spec(doc) -> bool:
    return isinstance(doc, dict) and "reruns" in doc


def load(path) -> dict:
    return yaml.safe_load(pathlib.Path(path).read_text())


def _sha256(path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def cell_key(mode, background_wanted) -> str:
    return f"{mode}/{'true' if background_wanted else 'false'}"


def row_points(table) -> Dict[str, str]:
    """Each row's point: the configuration the row composes — its cap, its default algorithm and that entry's params
    (data-contracts §10) — named as a grid point is."""
    out = {}
    for row in table["rows"]:
        a = row["default"]
        config = search.canonical({"algorithm": a, "params": row["entries"][a]["params"],
                                   "batch_bandwidth_cap": row.get("batch_bandwidth_cap")})
        out[cell_key(row["mode"], row["background_wanted"])] = search.point_id(config)
    return out


def read_hashes(path) -> Dict[Tuple[str, str, str, str], str]:
    with open(path, newline="", encoding="utf-8") as f:
        return {(r["workload_id"], r["condition"], r["point"], r["telemetry"]): r["trace_sha256"]
                for r in csv.DictReader(f)}


@dataclasses.dataclass
class Run:
    workload_id: str
    cell: str
    role: str                 # boot-default | row
    point: str


def lint(spec, root) -> List[str]:
    """Every problem with the spec, or [] — the schema, the pins' bytes, the cells against the table and the grid."""
    root = pathlib.Path(root)
    errors = [f"schema: {e.message}" for e in
              jsonschema.Draft202012Validator(json.loads(SCHEMA.read_text())).iter_errors(spec)]
    if errors:
        return errors
    for name in PINS:
        pin = spec["pins"][name]
        path = root / pin["path"]
        if not path.is_file():
            errors.append(f"pins/{name}: no file at {pin['path']}")
        elif _sha256(path) != pin["sha256"]:
            errors.append(f"pins/{name}: {pin['path']} is not the pinned bytes")
    if errors:
        return errors
    proc = tuning.load_procedure(root / spec["pins"]["procedure"]["path"])
    grid = {p.id for p in search.expand_grid(proc["grid"])}
    table = row_points(yaml.safe_load((root / spec["pins"]["table"]["path"]).read_text()))
    cells = spec["cells"]
    for key in sorted(set(table) - set(cells)):
        errors.append(f"cells: {key} missing")
    for key in sorted(set(cells) - set(table)):
        errors.append(f"cells/{key}: not a row of the pinned table")
    for key in sorted(set(cells) & set(table)):
        if cells[key] != table[key]:
            errors.append(f"cells/{key}: {cells[key]}, but the pinned table's row composes {table[key]}")
        if cells[key] not in grid:
            errors.append(f"cells/{key}: {cells[key]} is not a point of the procedure's grid")
    return errors


def plan(spec, root) -> Tuple[tuning.Plan, List[Run]]:
    """The tuning procedure's plan and the runs: every tuning file's boot default point, then its row's point where
    the row moved. Refuses a spec the lint does not pass, or a run the tuning run did not record."""
    root = pathlib.Path(root)
    errors = lint(spec, root)
    if errors:
        raise RerunsError("; ".join(errors))
    proc = tuning.load_procedure(root / spec["pins"]["procedure"]["path"])
    plan_ = tuning.plan(proc, root)
    hashes = read_hashes(root / spec["pins"]["hashes"]["path"])
    cond, tel = proc["point"]["condition"], proc["point"]["telemetry"]
    runs = []
    for (mode, wanted), wids in plan_.cells.items():
        key = cell_key(mode, wanted)
        for wid in wids:
            runs.append(Run(wid, key, "boot-default", plan_.boot))
            if spec["cells"][key] != plan_.boot:
                runs.append(Run(wid, key, "row", spec["cells"][key]))
    missing = [f"{r.workload_id}@{r.point}" for r in runs if (r.workload_id, cond, r.point, tel) not in hashes]
    if missing:
        raise RerunsError(f"{len(missing)} run(s) the tuning run did not record: {', '.join(missing[:5])}")
    return plan_, runs


@dataclasses.dataclass
class Result:
    rows: List[dict]
    failed: List[str]
    ran: int = 0
    reused: int = 0

    @property
    def mismatched(self) -> List[dict]:
        return [r for r in self.rows if not r["match"]]


def rerun(spec_path, machine: runner.Machine, root, progress=None) -> Result:
    """The runs, kept whole; each trace held against the tuning run's recorded hash; `reruns.csv` written."""
    root = pathlib.Path(root)
    spec = load(spec_path)
    plan_, runs = plan(spec, root)
    proc = plan_.proc
    refused = runner.program_pin_errors(proc, machine)
    if refused:
        raise RerunsError("the tuning procedure's program pins do not match the machine configuration: "
                          + "; ".join(refused))
    exp_dir = machine.runs_dir / spec["reruns"]
    tables = exp_dir / "tables"
    tuning.write_tables(plan_, tables, pathlib.Path(spec["pins"]["procedure"]["path"]).name,
                        pids={r.point for r in runs})
    ctx = dataclasses.replace(tuning._context(plan_, machine, exp_dir, root, smoke=False),
                              delete_traces=False, delete_records=False)
    hashes = read_hashes(root / spec["pins"]["hashes"]["path"])
    cond, tel = proc["point"]["condition"], proc["point"]["telemetry"]
    by_key = {(r.workload_id, r.point): r for r in runs}
    specs = [tuning.point_run(plan_, r.workload_id, r.point, machine, tables) for r in runs]
    result = Result(rows=[], failed=[])
    holder = tuning.Result(exp_dir=exp_dir)
    for run, out in tuning.run_or_reuse(specs, ctx, holder, progress):
        if "failure" in out:
            result.failed.append(f"{run.workload_id}/{run.name}: {out['failure']}")
            continue
        r = by_key[(run.workload_id, run.table_stem)]
        recorded = hashes[(r.workload_id, cond, r.point, tel)]
        result.rows.append({"workload_id": r.workload_id, "cell": r.cell, "role": r.role, "point": r.point,
                            "trace_sha256": out["trace_sha256"], "recorded_sha256": recorded,
                            "match": out["trace_sha256"] == recorded,
                            "run_dir": str((exp_dir / run.workload_id / run.name).relative_to(machine.runs_dir))})
    result.ran, result.reused = holder.ran, holder.reused
    result.rows.sort(key=lambda r: (r["workload_id"], r["role"]))
    with open(exp_dir / "reruns.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=COLUMNS, lineterminator="\n")
        w.writeheader()
        w.writerows(result.rows)
    if result.failed:
        (exp_dir / "failures.json").write_text(json.dumps(result.failed, indent=1) + "\n")
    return result
