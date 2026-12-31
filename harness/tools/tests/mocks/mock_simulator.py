#!/usr/bin/env python3
"""mock_simulator: the simulator's side of the invocation contract
(`docs/data-contracts.md` §11), served by the mock simulator in `simulator.py`.

    mock_simulator.py --workload WORKLOAD.json --schedule SCHEDULE.json
                      --out-trace TRACE.jsonl[.gz]

The three flags are required. Exit 0 after the trace is written; any other code
means it is not to be read. Nothing on stdout; diagnostics on stderr.
"""

import argparse
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))        # tests/: the mocks package

from mocks.simulator import MockSimulatorError, generate  # noqa: E402


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(prog="mock_simulator.py", description=__doc__.split("\n\n")[0], allow_abbrev=False)
    ap.add_argument("--workload", required=True, help="canonical workload file")
    ap.add_argument("--schedule", required=True, help="the daemon's schedule of nice values and policies")
    ap.add_argument("--out-trace", required=True, dest="out_trace", help="the trace; gzipped where it ends in .gz")
    args = ap.parse_args(argv)
    try:
        generate(args.workload, args.schedule, args.out_trace)
    except (MockSimulatorError, OSError) as exc:
        print(f"mock_simulator: {exc}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
