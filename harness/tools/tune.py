#!/usr/bin/env python3
"""tune: the tuning procedure — a tuning procedure and a machine configuration → the calibrated table and its
tuning record (sub-task 12.4; the run is sub-task 12.5).

    tune.py --procedure experiments/calibrated-table-tuning.yaml --machine MACHINE.yaml [--workers N]
            [--heavy-workers N] [--quiet] [--root REPO] [--smoke | --read-only | --lint] [--out-dir DIR]
            [--write-table]
    tune.py --procedure experiments/calibrated-table-tuning.yaml --read-only --points-dir DIR [--table PATH]

`--lint` checks the procedure and its tuning set and runs nothing. `--smoke` runs the boot default's point on
every tuning file and reads guards and cost alone, no term opened (decision 21); it writes `smoke/` under the
procedure's runs directory and, with `--out-dir`, `smoke.json` and `smoke.md` there. Without either the tuning run:
the boot default's point on every file, every point on every file of a scored cell, then the points file, the
waits, the per-run trace hash list (`runs.sha256.csv`), the record (`record.json`, `record.md`) and the table
(`calibrated.yaml`) under the runs directory; `--read-only` reads them again from the points file and the waits,
running nothing. `--out-dir` also writes there the committed copies beside the procedure (12.5 spec, decision 5):
`record.json.gz`, `points.csv.gz` and `waits.csv.gz`, each hash printed over its uncompressed bytes, `record.md`
and `runs.sha256.csv`; `--write-table` writes the table at the procedure's table path. `--read-only --points-dir
DIR` re-reads the table from the points file and the waits in DIR — the committed copies, gzipped, or a runs
directory — writes nothing, and holds the bytes against the table at `--table` (the procedure's table path by
default): exit 1 unless they are the same. With `--write-table` it writes the re-read table there instead — a table
change made after the freeze (sub-task 12.6, decision 9) — and with `--out-dir` the re-read's record beside it,
`record.json.gz` and `record.md`, the points file and the waits left as they are. Each run's trace, records and aggregates are deleted as it finishes and
its outcome kept in its run directory (`outcome.json`); a call met again reads a finished run's outcome in place of
running it. One line per finished run goes to stderr unless `--quiet`. Exit 1 when the procedure is refused, a run
failed or the reading stopped; otherwise 0."""
import argparse
import dataclasses
import hashlib
import json
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))

from harness.runner import RunError, load_machine  # noqa: E402
from harness.tuning import (TuningError, load_procedure, plan, read, render, render_smoke, smoke,  # noqa: E402
                            tune, write_committed, write_record, write_reread)

REPO = pathlib.Path(__file__).resolve().parents[2]


def print_progress(done, total, run, out, err=sys.stderr):
    if "failure" in out:
        what = "FAILED: " + out["failure"]
    else:
        what = f"{'records from the cache' if out['results_cached'] else 'built'} in {out['seconds']:.0f} s"
    print(f"[{done}/{total}] {run.workload_id}/{run.name} {what}", file=err, flush=True)


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--procedure", required=True)
    ap.add_argument("--machine", default=None)
    ap.add_argument("--workers", type=int, default=None)
    ap.add_argument("--heavy-workers", type=int, default=None)
    ap.add_argument("--quiet", action="store_true")
    ap.add_argument("--root", default=str(REPO))
    mode = ap.add_mutually_exclusive_group()
    mode.add_argument("--smoke", action="store_true")
    mode.add_argument("--read-only", action="store_true")
    mode.add_argument("--lint", action="store_true")
    ap.add_argument("--out-dir", default=None)
    ap.add_argument("--write-table", action="store_true")
    ap.add_argument("--points-dir", default=None)
    ap.add_argument("--table", default=None)
    args = ap.parse_args()
    root = pathlib.Path(args.root)
    if args.points_dir and not args.read_only:
        print("error: --points-dir is read with --read-only alone", file=sys.stderr)
        return 1
    if args.out_dir and args.points_dir and not args.write_table:
        print("error: --out-dir with --points-dir writes the re-read's record beside its table, with --write-table",
              file=sys.stderr)
        return 1
    try:
        proc = load_procedure(args.procedure)
        if args.lint:
            p = plan(proc, root)
            print(f"{args.procedure}: lint clean — {len(p.points)} points, {len(p.workloads)} tuning files in "
                  f"{len(p.cells)} cells, the boot default {p.boot}")
            return 0
        if args.points_dir:
            record, table = read(args.procedure, args.points_dir, root)
            against = pathlib.Path(args.table) if args.table else root / proc["table"]["path"]
            sha = hashlib.sha256(table).hexdigest()
            if args.write_table:
                against.write_bytes(table)
                print(f"the re-read table from {args.points_dir}, SHA-256 {sha}: written at {against}")
                if args.out_dir:
                    for name, digest in write_reread(record, args.out_dir).items():
                        print(f"{pathlib.Path(args.out_dir) / name}: SHA-256 {digest}"
                              f"{' over the uncompressed bytes' if name.endswith('.gz') else ''}")
                return 0
            if not against.is_file():
                print(f"the re-read table, SHA-256 {sha}; no table at {against}", file=sys.stderr)
                return 1
            same = against.read_bytes() == table
            print(f"the re-read table from {args.points_dir}, SHA-256 {sha}: "
                  f"{'the same bytes as' if same else 'not the bytes of'} {against}")
            return 0 if same else 1
        if not args.machine:
            print("error: --machine is required except with --lint", file=sys.stderr)
            return 1
        machine = load_machine(args.machine, root)
        if args.workers is not None:
            machine = dataclasses.replace(machine, workers=args.workers)
        if args.heavy_workers is not None:
            machine = dataclasses.replace(machine, heavy_workers=args.heavy_workers)
        exp_dir = machine.runs_dir / proc["tuning"]
        progress = None if args.quiet else print_progress
        if args.smoke:
            result = smoke(args.procedure, machine, root, progress=progress)
            for f in result.failed:
                print(f"  {f}", file=sys.stderr)
            if result.stopped:
                print(f"stopped: {result.stopped}", file=sys.stderr)
                return 1
            for d in [exp_dir / "smoke"] + ([pathlib.Path(args.out_dir)] if args.out_dir else []):
                d.mkdir(parents=True, exist_ok=True)
                (d / "smoke.json").write_text(json.dumps(result.smoke, indent=1) + "\n")
                (d / "smoke.md").write_text(render_smoke(result.smoke), encoding="utf-8")
            s = result.smoke
            print(f"smoke: {s['runs']} runs, {s['guard_failures']} file(s) with a failed guard, {s['waits_over']} "
                  f"with a wait over the bound; the tuning run projected at {s['projection']['runs']} runs, about "
                  f"{s['projection']['wall_seconds_estimate']} s wall; in {exp_dir / 'smoke'}")
            return 0
        if args.read_only:
            record, table = read(args.procedure, exp_dir, root)
        else:
            result = tune(args.procedure, machine, root, progress=progress)
            for f in result.failed:
                print(f"  {f}", file=sys.stderr)
            if result.stopped:
                print(f"stopped: {result.stopped}", file=sys.stderr)
                return 1
            record, table = result.record, result.table
    except (TuningError, RunError, OSError, ValueError, KeyError) as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 1
    exp_dir.mkdir(parents=True, exist_ok=True)
    write_record(record, exp_dir / "record.json")
    (exp_dir / "record.md").write_text(render(record), encoding="utf-8")
    if args.out_dir:
        for name, sha in write_committed(record, exp_dir, args.out_dir).items():
            print(f"{pathlib.Path(args.out_dir) / name}: SHA-256 {sha}"
                  f"{' over the uncompressed bytes' if name.endswith('.gz') else ''}")
    (exp_dir / "calibrated.yaml").write_bytes(table)
    if args.write_table:
        (root / proc["table"]["path"]).write_bytes(table)
    print(f"the calibrated table, SHA-256 {record['table_sha256']}; identical pairs "
          f"{record['identical_pairs'] or 'none'}; record in {exp_dir / 'record.json'}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
