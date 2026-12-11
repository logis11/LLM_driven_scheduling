#!/usr/bin/env python3
"""The rehearsal (13.6 spec, decision 12, carrying the 12.5 spec's decision 6): the tuning tool end to end on the real simulator and daemon over a small
stand-in, after the pre-launch commit and before the launch. Run from the repository root:

    python3 _dev/research/jioh/task-13.6-the-tuning-run/rehearsal.py [--scratch DIR] [--keep]

The stand-in is a scratch copy of the committed procedure, `tuning: calibrated-table-second-tuning-rehearsal`, its runs
and caches under the scratch directory and never under `runs/`, so the tuning run reuses none of its outcomes:

  - a scratch manifest of the tuning set's draw-1 files, one per cell, each artifact's bytes the committed manifest's
    (the tool needs all 32 cells); every file but those of two modes, `gaming` and `mail`, given the idle cells' core
    file, which carries no scored term, so four cells are tuned;
  - a reduced grid of 14 points that still holds what the tool's lint requires: the boot default, every algorithm at
    both caps, each one's schema default there.

It is read for the tool's exit codes and for its files existing and validating — the record against its schema,
the table through the daemon's lint, the hash list's lines, the table re-read from the committed copies to the
same bytes, and the censored counts' lines (13.6 spec, decision 4) on every tuned row — and no quantity is
opened or printed. Its output is discarded: the scratch directory is removed unless
`--keep`. Exit 0 when every check holds."""
import argparse
import copy
import csv
import json
import pathlib
import re
import shutil
import subprocess
import sys
import tempfile

import yaml

HERE = pathlib.Path(__file__).resolve().parent
REPO = HERE.parents[3]
sys.path.insert(0, str(REPO / "harness" / "tools"))
sys.path.insert(0, str(REPO / "daemon" / "tools"))
from harness import tuning  # noqa: E402
from drivertable.lint import lint_table  # noqa: E402

PROCEDURE = REPO / "harness" / "experiments" / "calibrated-table-second-tuning.yaml"
MANIFEST = REPO / "dataset" / "build.tuning-set.manifest.json"
MACHINE = REPO / "runs" / "calibrated-table-second-tuning.machine.yaml"
TABLE_SCHEMA = REPO / "daemon" / "driver-table" / "schema" / "driver-table.schema.json"
TUNED_MODES = ("gaming", "mail")
GRID = {"points": 14, "blocks": [
    {"algorithm": "MLFQ", "cross": {"batch_bandwidth_cap": [None, 0.5], "timeslice_us": [10000, 2000],
                                    "boost_interval_us": [100000], "num_queues": [3], "timeslice_growth": [2]}},
    {"algorithm": "EDF", "cross": {"batch_bandwidth_cap": [None, 0.5], "residual_timeslice_us": [10000, 2000]}},
    {"algorithm": "LOTTERY", "cross": {"timeslice_us": [10000]},
     "with": [{"batch_bandwidth_cap": None, "batch_share": 0.15}, {"batch_bandwidth_cap": None, "batch_share": 0.455},
              {"batch_bandwidth_cap": 0.5, "batch_share": 0.15}, {"batch_bandwidth_cap": 0.5, "batch_share": 0.5}]},
    {"algorithm": "FIFO", "cross": {"batch_bandwidth_cap": [None, 0.5]}}]}
COMMITTED = ("record.json.gz", "points.csv.gz", "waits.csv.gz", "record.md", "runs.sha256.csv")
RUNS_DIR = ("points.csv", "waits.csv", "runs.sha256.csv", "record.json", "record.md", "calibrated.yaml")


def stand_in(scratch: pathlib.Path):
    """The scratch manifest, procedure and machine configuration."""
    manifest = json.loads(MANIFEST.read_text())
    idle_core = next(r["core"] for r in manifest["tuning"].values()
                     if r["cell"]["mode"] == "idle" and r["cell"]["background_wanted"])
    keep = {rel: dict(r, core=r["core"] if r["cell"]["mode"] in TUNED_MODES else idle_core)
            for rel, r in manifest["tuning"].items() if r["draw"] == 1}
    small = {"artifacts": {rel: manifest["artifacts"][rel] for rel in keep}, "tuning": keep}
    (scratch / "build").symlink_to(MANIFEST.parent / "build")
    mpath = scratch / "build.tuning-set.manifest.json"
    mpath.write_text(json.dumps(small, indent=2, sort_keys=True) + "\n")
    proc = yaml.safe_load(PROCEDURE.read_text())
    proc = copy.deepcopy(proc)
    proc["tuning"] = "calibrated-table-second-tuning-rehearsal"
    proc.pop("carried", None)                     # the reduced grid is not the first procedure's
    proc["grid"] = copy.deepcopy(GRID)
    proc["pins"]["tuning_set"] = {"path": str(mpath), "sha256": tuning._sha256(mpath)}
    ppath = scratch / "calibrated-table-second-tuning-rehearsal.yaml"
    ppath.write_text(yaml.safe_dump(proc, sort_keys=False, allow_unicode=True))
    machine = yaml.safe_load(MACHINE.read_text())
    machine.update(runs_dir=str(scratch / "runs"), cache_dir=str(scratch / "cache"))
    mach = scratch / "machine.yaml"
    mach.write_text(yaml.safe_dump(machine, sort_keys=False))
    return ppath, mach, len(keep), 4 * (GRID["points"] - 1)


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--scratch", default=None)
    ap.add_argument("--keep", action="store_true")
    args = ap.parse_args()
    scratch = pathlib.Path(args.scratch or tempfile.mkdtemp(prefix="tuning-rehearsal-"))
    scratch.mkdir(parents=True, exist_ok=True)
    failures = []

    def check(ok, what):
        print(f"  {'ok  ' if ok else 'FAIL'} {what}")
        if not ok:
            failures.append(what)

    try:
        ppath, mach, files, further = stand_in(scratch)
        tune = [sys.executable, str(REPO / "harness" / "tools" / "tune.py"), "--procedure", str(ppath)]
        lint = subprocess.run(tune + ["--lint"], cwd=REPO, capture_output=True, text=True)
        check(lint.returncode == 0, f"the stand-in lints clean ({files} files): exit {lint.returncode}")
        if lint.returncode:
            print(lint.stderr.strip())
            return 1
        committed = scratch / "committed"
        run = subprocess.run(tune + ["--machine", str(mach), "--quiet", "--out-dir", str(committed)], cwd=REPO,
                             capture_output=True, text=True)
        check(run.returncode == 0, f"the tuning tool's run: exit {run.returncode}")
        if run.returncode:
            print("\n".join(line for line in run.stderr.splitlines() if line.startswith(("error", "stopped", "  "))))
            return 1
        exp = scratch / "runs" / "calibrated-table-second-tuning-rehearsal"
        for name in RUNS_DIR:
            check((exp / name).is_file(), f"runs directory: {name}")
        for name in COMMITTED:
            check((committed / name).is_file(), f"committed copies: {name}")
        record = json.loads((exp / "record.json").read_text())
        try:
            tuning.validate_record(record)
            check(True, "the record against tuning-record.schema.json")
        except tuning.TuningError as exc:
            check(False, f"the record against its schema: {exc}")
        check(len(record["rows"]) == 32, "the record holds 32 rows")
        tuned = [r for r in record["rows"] if r["scored"]]
        check(len(tuned) == 2 * len(TUNED_MODES) and all(
            len(r.get("censored_counts") or []) == len(r["files"]) for r in tuned),
            "the censored counts' lines on every tuned row, one per file (13.6 spec, decision 4)")
        check("censored (boot)" in (exp / "record.md").read_text(), "the censored counts in the record's rendering")
        errors = lint_table(exp / "calibrated.yaml", TABLE_SCHEMA)
        check(errors == [], f"the table through the daemon's lint ({len(errors)} error(s))")
        for e in errors:
            print(f"      {e}")
        with open(committed / "runs.sha256.csv", newline="") as f:
            hashes = list(csv.DictReader(f))
        check(len(hashes) == files + further, f"the hash list holds {len(hashes)} runs, {files} + {further} expected")
        check(all(re.fullmatch(r"[0-9a-f]{64}", h["trace_sha256"]) for h in hashes), "every trace hash is 64 hex")
        check(list(hashes[0]) == list(tuning.HASH_COLUMNS), "the hash list's columns")
        gz = {n: tuning.content_sha256(committed / n) for n in ("points.csv.gz", "waits.csv.gz")}
        check(gz["points.csv.gz"] == record["points_sha256"], "points.csv.gz's hash over its uncompressed bytes")
        check(gz["waits.csv.gz"] == record["waits_sha256"], "waits.csv.gz's hash over its uncompressed bytes")
        reread = subprocess.run(tune + ["--read-only", "--points-dir", str(committed), "--table",
                                        str(exp / "calibrated.yaml")], cwd=REPO, capture_output=True, text=True)
        check(reread.returncode == 0 and "the same bytes as" in reread.stdout,
              f"the table re-read from the committed copies to the same bytes: exit {reread.returncode}")
    finally:
        if not args.keep:
            shutil.rmtree(scratch, ignore_errors=True)
    print(f"rehearsal: {'clean' if not failures else f'{len(failures)} check(s) failed'}"
          f"{'' if args.keep else '; the scratch directory removed'}")
    return 0 if not failures else 1


if __name__ == "__main__":
    sys.exit(main())
