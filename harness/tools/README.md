# tools

All of the harness's code: the `harness` Python package, one command-line tool per stage, the tests, and the two mocks that stand in for the daemon and the simulator in the suite and in `make smoke` (`../runner.example.yaml`). Since the integration gate of 2026-11-14 (10.2) the runner's machine configuration runs the real programs, `simulator/src/sim` and `daemon/daemon.py`. Python 3.12; dependencies in `requirements.txt`. Every command runs from the `harness/` directory and takes named flags only.

## The commands, in pipeline order

| command | in → out | exit codes |
|---|---|---|
| `records.py` | one (run file, trace) pair, plus the config schedule → one records CSV; guard messages on stderr | 0 |
| `score.py` | records CSVs or directories of them → an aggregates CSV and a scores CSV | 0 |
| `guards.py` | a run-set manifest and the aggregates CSV → the guards CSV | 2 if any guard failed |
| `grade.py` | a manifest of recognition logs with ground truth and the driver table → one recognition records CSV per run and the grades CSV | 2 if the oracle was not perfect on a graded point |
| `evaluate.py` | a per-experiment spec and the four files above → `report.json` and `report.md` | 0 pass, 2 fail or invalid, 1 refusal |
| `run.py` | a per-experiment spec and a machine configuration → every run invoked, every stage above, the report | 1 a failed run, else the verdict's |
| `smoke.py` | a generated throwaway spec over the compiled coreset, run through `run.py`'s path with the mocks | 0 once a report is written |
| `integration_gate.py` | the machine configuration's simulator and daemon → the integration gate's four parts (unit tests and mutants, fixture replay, daemon against the mock daemon on the RQ0 gate spec's run list, a short run) and their results; `--status` reads them against the gate spec's version pins (10.2) | 0 every part passed, else 1 |
| `tune.py` | a tuning procedure and a machine configuration → the boot default's point on every tuning file, then every point of the grid on every file of a scored cell, the pick per row, the calibrated table and the tuning record; `points.csv`, `waits.csv`, `runs.sha256.csv` (every run's trace hash), `record.json`, `record.md` and `calibrated.yaml` under `runs/<tuning>/`; in `--out-dir` the committed copies — `record.json.gz`, `points.csv.gz` and `waits.csv.gz`, each hash printed over its uncompressed bytes, `record.md` and `runs.sha256.csv` (12.5); the table at the procedure's path with `--write-table`; each run's trace, records and aggregates deleted as it finishes, its outcome kept beside it and read again by a restart; `--smoke` the boot default alone, guards and cost read, no term opened; `--read-only` the record and the table again from the points file; `--read-only --points-dir DIR` the table re-read from the points file and the waits in `DIR`, the committed copies or a runs directory, held against the table at `--table` (the procedure's path), nothing written; `--lint` (12.4); a procedure pins the RQ0 gate spec it is tuned for at its first pin, the second or the third, names the blocks it carries from an earlier procedure file, checked equal by the lint, and with `record.censored_counts` prints each latency term's row and censored counts under the boot default and the picked point (13.6) | 1 a refused procedure, a failed run, a stopped reading or a re-read table not the bytes held against, else 0 |
| `row_pairs.py` | an RQ0 gate spec and, with `--table`, another driver table → the spec's own reader of each judging file's two rows on the table's bytes — under `row_pair: attribute_flipped` (the third RQ0 gate spec) its scored segment's row and the same mode's with `background_wanted` flipped, under `label_pairs` (the second) the pair's two rows — whether they compose byte-identical default configurations, and the count of judging files whose rows differ; `--json`. No run, no score (13.6) | 1 a spec naming neither, or a refusal of the reader |
| `search.py` | a search spec and a machine configuration → the boot default's and the row's points run and checked against the corrected runs, then every point of the grid on every file the spec names, the reading and the route; `report.json` and `report.md` under `runs/<search>/`, and with `--out-dir` in that directory too (the committed copy beside the spec); `--checks-only`, `--read-only` (11.4) | 1 a refused spec, a failed run or a check that did not reproduce its run, else 0 |

And three lints, the diff check, and one checker that is not part of the harness:

| command | checks |
|---|---|
| `lint.py` | every fixture pair under the frozen contracts, its expected files against the schemas, every boot-default file against its schema |
| `scoring_lint.py` | the scoring spec against its schema, the compiled coreset, and the dataset's recipes |
| `guards_lint.py` | the guard spec against its schema, the code's guard registry, and the C2 pair recipe |
| `experiment_lint.py` | every per-experiment spec against its schema, the build, the pinned scoring spec's terms, the registries, and its pins — on an executed spec, one whose run record is committed beside it, a pin the working tree no longer matches is a note, not an error; a search spec (a top-level `search` key) by the search's own lint, its pins read as an executed spec's once its report is committed beside it; a tuning procedure (a top-level `tuning` key) by the tuning's own lint and its tuning set's files against their manifest, its pins read so once its record is committed beside it |
| `pin_diff.py` | a spec at its final pin against its first pin, the commit that added it (12.3): every difference one of the final pin's four items — the driver table's SHA-256, a program's version string, a guard exemption appended with its reason, a reporting line shed for cost — or outside them, the comments compared as text; and the C2 pair guard's exemptions against the pairs whose rows compose one configuration on the pinned table. Exit 1 on anything outside the list |
| `check_mlfq_levels.py` | the `x_mlfq_level` trace lines the readers skip, against each switch window; a diagnostic for the simulator, not a harness stage |

`--help` on any command prints its flags. `make lint`, `make test-quick`, `make test`, `make test-full`, and `make smoke` in the parent directory run the lints, the suite without its slow tests, the suite as CI runs it, the whole suite, and the smoke; `make gate` and `make gate-status` run the integration gate on `runner.yaml` and read its results.

## Layout

- `harness/` — the package the commands and the runner call. [harness/README.md](harness/README.md) explains how the modules fit together.
- `tests/` — the pytest suite, the hand-written fixtures with their expected outputs, and the mocks. [tests/README.md](tests/README.md).

## Conventions the code keeps

- The harness never imports the daemon's or the dataset's modules. Where it must reproduce their logic, a test pins the two: the driver-table composition against the daemon's, the OSTEP boot default against the config schema's defaults.
- Numbers are integers or exact fractions until they are formatted for a file, and files carry decimal strings, never floats. Two runs of the same input produce byte-identical files.
- Every judgement is data: the scoring spec, the guard spec, the per-experiment spec, and the search spec. A constant in code is a bug.
