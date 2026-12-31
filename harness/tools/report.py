#!/usr/bin/env python3
"""Write the report's tables from the values a plan's runs kept.

    report.py --runs RUNS_DIR/NAME [--out DIR]

Reads every `<file>/measures.json` under the plan's directory and writes the tables of
`docs/harness/metrics.md` §10 into `--out`, `<runs>/report/` where it is not given. Runs nothing.
"""

import argparse
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))

from harness import report, scorer  # noqa: E402


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--runs", required=True)
    ap.add_argument("--out")
    args = ap.parse_args(argv)
    runs = pathlib.Path(args.runs)
    try:
        tables = report.write(runs, args.out or runs / "report")
    except (scorer.ScoreError, OSError, ValueError) as exc:
        print(f"report: {exc}", file=sys.stderr)
        return 1
    for name, rows in tables.items():
        print(f"{name}.csv: {rows} rows")
    return 0


if __name__ == "__main__":
    sys.exit(main())
