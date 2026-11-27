# Deletions before the smoke — 2026-11-26

Decision 21's first tier, on 인지오's word of 2026-11-26: everything under `runs/` but the first gate's folder, `runs/rq0-gate` (and its sealed folder `runs/rq0-gate.sealed`); the logs, the machine configurations and the spec copies, a few MB together, kept. Free on the data volume 117.9 GiB before, 166.1 GiB after.

| deleted | size | its record, committed |
|---|---|---|
| `runs/rq0-gate-rerun/` | 15 GB | 11.2's rerun of the criterion's runs on `simulator@841dc81131cb`; read by the configuration search's picks, whose report and hashes are committed (`harness/experiments/rq0-config-search/`) |
| `runs/rq0-config-search/`, `runs/rq0-config-search.cache/` | 10 GB, 9.7 GB | `harness/experiments/rq0-config-search/` — `report.json`, `report.md`, `points.csv`, `runs.sha256.csv` |
| `runs/calibrated-table-tuning/`, `runs/calibrated-table-tuning.cache/` | 2.7 GB, 2.8 GB | `harness/experiments/calibrated-table-tuning/` — the record, the points file, the waits, `runs.sha256.csv` |
| `runs/integration-gate/` | 2.6 GB | `_dev/research/jioh/task-10.2-integration-gate/` — each part's `<part>.json` and `<part>.log` |
| `runs/rq0-gate-11-3-current/` | 0.4 GB | `_dev/research/jioh/task-11.3-the-re-measurement/` |
| `runs/rq0-table-rewrite/`, `runs/rq0-table-rewrite.cache/` | 1.5 MB | `_dev/research/jioh/task-12.1-the-table-rewrite/` |
| `runs/.cache/` | 1.2 GB | the runner's default execution cache (`harness/runner.yaml`), the earlier runs' program outputs |

The second tier (the first gate's `aggregates.csv`, 73.4 GB) and the third (its run directories, about 26 GB) wait on the upper disk projection and on 인지오's word.

## The second tier — 2026-11-27

The upper disk projection (`projection.json`) is 200.0 GB against 178.5 GB free at the smoke's start, 21.5 GB over. Decision 21's second tier, on 인지오's word of 2026-11-27: the first gate's `runs/rq0-gate/aggregates.csv`, 73,370,157,147 bytes, last written 2026-11-18 04:11. Its readings are committed in `harness/experiments/rq0-gate/` — `report.json.gz`, `report.md`, `runs.sha256.csv` and `post-hoc/`. Free on the data volume 161.1 GB before, 234.5 GB after, with the smoke's outputs still on the disk; the budget becomes 251.9 GB, the free space at the smoke's start with the file's bytes added, and the upper projection is within it. The third tier is not reached.

## The smoke's score-bearing outputs — 2026-11-27

Decision 16, on 인지오's word of 2026-11-27, after the projection (`projection.json`) had taken their sizes; none of them was opened. `aggregates.csv` stays, no scored term read from it; `grade-manifest.json` stays, the runner writing only run identities and paths into it.

| deleted | bytes | written |
|---|---|---|
| `runs/second-gate-smoke/scores.csv` | 915,421 | 2026-11-26 23:22 |
| `runs/second-gate-smoke/grades.csv` | 36,946 | 2026-11-26 23:24 |
| `runs/second-gate-smoke/report.json` | 4,984,706 | 2026-11-26 23:26 |
| `runs/second-gate-smoke/report.md`, the report's rendering | 616,581 | 2026-11-26 23:26 |
| `runs/second-gate-smoke.sealed/` — the runner's `stdout` and `exit` | 261, 2 | 2026-11-26 23:26 |
