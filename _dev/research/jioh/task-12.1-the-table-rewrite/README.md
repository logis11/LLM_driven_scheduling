# The table rewrite (12.1)

The working folder of sub-task 12.1 (`_dev/docs/spec/jioh/task-12.1-the-table-rewrite.md`), superseded on 2026-11-21 (`_dev/docs/spec/jioh/phase-12-the-calibrated-table-and-the-second-rq0-gate.md`, decision 4): `prior-from-reasons.yaml` was not written, and the two cap cases are kept in `cap-cases.md` as exploratory mechanism evidence. The paths in the files are relative to the repository root; each script runs from there.

| file | what it holds |
|---|---|
| `allowed.py`, `allowed-files.json` | the 57 held-out files and the 72 allowed ones (decision 2), each allowed file's rows from its ground truth |
| `rules.md` | each rule of `prior.yaml`'s header, carried or restated (decision 3), the cases on allowed files that bear on it; the rows and their allowed files |
| `held-out-seen.md` | what was seen on the held-out files beyond the prior table's own results, handed to 12.2 (decision 2) |
| `cap-cases.md` | the two cap cases, `cap-parks-foreground` and `cap-parks-job`: each one's rule, mechanism, property, rows, prediction, result and the programs on its path; `docs/daemon/prior-from-reasons-evidence.md` until 12.2 |
| `props.py` | each task's runs as compiled, the CPU between two blocking steps that rule B1 counts; `behind_own_run`, the share of a task's scored wakes arriving while it runs a stretch past one slice — the properties the cap rules read |
| `run.py` | one run on the current programs and dataset — `fixed`, or `oracle` under a table, a committed one or one with knobs of some rows moved — through the harness runner's own run, the guards and the wait readings on it; its `result.json` and `aggregates.csv` under `runs/<file>/<name>/`, the run itself under `runs/rq0-table-rewrite/` at the repository's root, not committed. Checked against the configuration search: `oracle` under `prior.yaml` on `c7-dev` reproduces the search's row point's trace (`b1c3a40d…`), and `fixed` the case table's P99, 1,750,097.40 µs (`runs/c7-dev/fixed/`) |
