#!/usr/bin/env python3
"""The daemon check (12.6 spec, decision 17): the integration gate's `daemon` part — the configured daemon and the
harness's mock daemon on the second RQ0 gate spec's whole run list at N = 100, on the calibrated table, every
schedule and log compared byte for byte (`harness/tools/harness/integration.py`, `part_daemon`). The spec is the
smoke's copy with the table's SHA-256 entered (`runs/second-gate-smoke.spec.yaml`), the runner refusing a spec at
its first pin. Writes `daemon.json` and `daemon.log` into `daemon-check/` beside this file. Run from the root:

    daemon_check.py --machine runs/second-gate-smoke.machine.yaml --spec runs/second-gate-smoke.spec.yaml"""
import argparse
import pathlib
import sys

HERE = pathlib.Path(__file__).resolve().parent
REPO = HERE.parents[3]
sys.path.insert(0, str(REPO / "harness" / "tools"))
from harness import integration as gate  # noqa: E402
from harness.runner import load_machine  # noqa: E402


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--machine", required=True)
    ap.add_argument("--spec", required=True)
    ap.add_argument("--workers", type=int, default=6)
    ap.add_argument("--heavy", type=int, default=2)
    ap.add_argument("--limit", type=int, default=None, help="the first N runs alone — a dry run, never a pass")
    ap.add_argument("--out", default=str(HERE / "daemon-check"))
    a = ap.parse_args()
    out = pathlib.Path(a.out)
    out.mkdir(exist_ok=True)
    doc = gate.part_daemon(load_machine(a.machine, REPO), out, pathlib.Path(a.spec).resolve(), workers=a.workers,
                           heavy=a.heavy, limit=a.limit, progress=lambda m: print(m, flush=True))
    print(f"daemon check: {'passed' if doc['passed'] else 'FAILED'} → {out / 'daemon.json'}", flush=True)
    return 0 if doc["passed"] else 1


if __name__ == "__main__":
    sys.exit(main())
