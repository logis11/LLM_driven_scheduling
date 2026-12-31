#!/usr/bin/env python3
"""Run files of the dataset under the conditions, and keep the values of the measures.

    run.py --machine runner.yaml --name NAME --files ID_OR_PATTERN [...]
           [--conditions C [...]] [--settings all|cut]
           [--model ID --effort LEVEL --askings K --store ANSWERS.jsonl [--offline]]
           [--workers N] [--report]

`--machine` says how this machine starts the daemon and the simulator (harness/runner.example.yaml).
Everything of the plan is on the command line: the files, by id or by a pattern over the index's ids;
the conditions, all seven where none is named; the combined rule's settings, the 150 or the 27 of
`docs/daemon/combined-rule.md` §7; and, for the two LLM conditions, the model, the effort, how many
times a file is asked, and the store of answers. Each file's values go to
`<runs_dir>/<name>/<file>/measures.json`; a file whose values are kept under the same programs and plan
is not run again. `--report` writes the report's tables to `<runs_dir>/<name>/report/` at the end.

Exit 0 when every file has its values.
"""

import argparse
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))

from harness import report, runner  # noqa: E402


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--machine", required=True)
    ap.add_argument("--name", required=True, help="the plan's name: its directory under runs_dir")
    ap.add_argument("--files", required=True, nargs="+")
    ap.add_argument("--conditions", nargs="+", default=list(runner.CONDITIONS), choices=runner.CONDITIONS)
    ap.add_argument("--settings", default="all", choices=("all", "cut"))
    ap.add_argument("--model")
    ap.add_argument("--effort")
    ap.add_argument("--askings", type=int, default=1)
    ap.add_argument("--store")
    ap.add_argument("--offline", action="store_true")
    ap.add_argument("--workers", type=int, default=1)
    ap.add_argument("--report", action="store_true")
    args = ap.parse_args(argv)
    try:
        machine = runner.load_machine(args.machine)
        store = None if args.store is None else str(pathlib.Path(args.store).resolve())
        plan = runner.Plan(name=args.name, files=args.files, conditions=tuple(args.conditions), settings=args.settings,
                           model=args.model, effort=args.effort, askings=args.askings, store=store, offline=args.offline)
        results = runner.run(machine, plan, workers=args.workers,
                             progress=lambda fid, what: print(f"{fid}: {what}", file=sys.stderr, flush=True))
    except runner.RunError as exc:
        print(f"run: {exc}", file=sys.stderr)
        return 1
    failed = {fid: why for fid, why in results.items() if why}
    print(f"{len(results) - len(failed)} of {len(results)} files have their values", file=sys.stderr)
    if args.report and not failed:
        where = machine.runs_dir / plan.name
        tables = report.write(where, where / "report")
        print(f"the report: {where / 'report'} ({sum(tables.values())} rows in {len(tables)} tables)", file=sys.stderr)
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
