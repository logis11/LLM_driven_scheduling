#!/usr/bin/env python3
"""rerun: the tuning run's own runs re-run with their traces kept, each trace held against the hash the tuning run
recorded (sub-task 13.2, decision 7; `harness/tools/harness/reruns.py`).

    rerun.py --spec experiments/audit-tuning-reruns.yaml --machine MACHINE.yaml [--workers N] [--heavy-workers N]
    rerun.py --spec experiments/audit-tuning-reruns.yaml --lint

Writes `runs/<reruns>/reruns.csv`: per run its file, cell, role (the boot default's point or the row's), point, trace
hash, the recorded hash and whether they match. Exit 0 when every run ran and every trace matched; 2 on a mismatch;
1 on a failed run or a refusal."""
import argparse
import dataclasses
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))

from harness.reruns import RerunsError, lint, load, rerun  # noqa: E402
from harness.runner import RunError, load_machine  # noqa: E402
from harness.tuning import TuningError  # noqa: E402

REPO = pathlib.Path(__file__).resolve().parents[2]


def print_progress(done, total, run, out, err=sys.stderr):
    what = ("FAILED: " + out["failure"]) if "failure" in out else f"{out['seconds']:.0f} s"
    print(f"[{done}/{total}] {run.workload_id}/{run.name} {what}", file=err, flush=True)


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--spec", required=True)
    ap.add_argument("--machine", default=None)
    ap.add_argument("--workers", type=int, default=None)
    ap.add_argument("--heavy-workers", type=int, default=None)
    ap.add_argument("--root", default=str(REPO))
    ap.add_argument("--lint", action="store_true")
    args = ap.parse_args()
    root = pathlib.Path(args.root)
    if args.lint:
        errors = lint(load(args.spec), root)
        for e in errors:
            print(e)
        return 1 if errors else 0
    if not args.machine:
        ap.error("--machine is required to run")
    try:
        machine = load_machine(args.machine, root)
        if args.workers is not None:
            machine = dataclasses.replace(machine, workers=args.workers)
        if args.heavy_workers is not None:
            machine = dataclasses.replace(machine, heavy_workers=args.heavy_workers)
        result = rerun(args.spec, machine, root, print_progress)
    except (RerunsError, TuningError, RunError) as e:
        print(f"refused: {e}", file=sys.stderr)
        return 1
    print(f"{len(result.rows)} runs ({result.ran} run, {result.reused} kept outcomes read); "
          f"{len(result.mismatched)} trace(s) differ from the tuning run's; {len(result.failed)} failed")
    for r in result.mismatched:
        print(f"  differs: {r['workload_id']} {r['point']}: {r['trace_sha256']} against {r['recorded_sha256']}")
    if result.failed:
        return 1
    return 2 if result.mismatched else 0


if __name__ == "__main__":
    sys.exit(main())
