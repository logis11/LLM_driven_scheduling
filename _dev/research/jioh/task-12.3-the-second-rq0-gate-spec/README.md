# 12.3 — the second RQ0 gate spec: working folder

Sub-task 12.3 (`_dev/docs/spec/jioh/task-12.3-the-second-rq0-gate-spec.md`): the second RQ0 gate spec, `harness/experiments/rq0-second-gate.yaml`.

## `integration-gate/` — the fixed simulator shown again, 2026-11-21

The integration gate's `unit` and `replay` parts (`harness/tools/integration_gate.py --parts unit replay`) on `simulator@841dc81131cb`, the simulator the second spec pins. They are the evidence behind the second spec's statement `simulator-conformance`. Each part wrote `<part>.json` (passed or not, when, the version it checked, its figures) and `<part>.log` (its full output), as the gate's own results do (`_dev/research/jioh/task-10.2-integration-gate/`).

| part | what it ran | result |
|---|---|---|
| `unit` | the seven unit test files of `simulator/tests/` on the binary, then the six mutants of `simulator/tests/mutants.py`, `fork-wait-keeps-burst` among them, each test failing on its mutant | passed: the seven pass, each mutant fails its test |
| `replay` | the nine fixtures with a trace under `harness/tools/tests/fixtures/`, each replayed twice through the binary with the invocation contract's flags | passed: every case's fields equal the 2026-11-14 gate's `replay.json` but for `header_sim` |

The machine configuration was the home machine's `harness/runner.yaml` with the simulator's version set to `simulator@841dc81131cb`. The `daemon` and `short` parts were not run: the daemon's comparison with the mock daemon on the second spec's run list needs the calibrated table, and it is shown in the pre-run smoke (sub-task 12.6).
