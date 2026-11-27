# Task 12.6 — the pre-run smoke and the cost response

Working folder for `_dev/docs/spec/jioh/task-12.6-the-pre-run-smoke-and-the-cost-response.md` (decision 25). Run every script from the repository root.

- `re-read.md` — the re-read under the widened exclusion: what forced it, the rule, the hashes, each changed row.
- `defaults_failing.py PROCEDURE TABLE` — a table's distinct default configurations that fail a guard or hold a wait over 30 s on another cell's scored tuning files, from the points file's `out` column.
- `survivors.py PROCEDURE` — the grid's points surviving the out-of-pick rule over every scored tuning file.
- `compare_tables.py --before TABLE --after TABLE` — per row, what changed between two calibrated tables and why.
- `run_lengths.py FILE_ID ...` — each task's CPU runs between possible voluntary blocks, read off the compiled core files (a lower bound on its real runs); `run-lengths.md`, its output on the files the pair review's appended section reads.
- `pair_directions.py [MODE ...]` — after the smoke (2026-11-27): each same-mode pair's two picked points read on both of its cells' tuning files — mean quantity, whether the cell's best beats it by the floor, each term's reading, the picked configuration at every cap; `pair-directions.md`, `pair-directions.json`, on the six pairs the pair review's finding 7 names. The committed points file alone; no core file read.
- `deletions.md` — decision 21's first tier, deleted before the smoke on 인지오's word; its second tier and the smoke's score-bearing outputs after it.

## The smoke

- `smoke.sh` — the launcher, run detached: the daemon check, then the first part, then the second; `start.json` and `steps.jsonl` beside it.
- `daemon_check.py` — decision 17: the integration gate's `daemon` part on the second RQ0 gate spec's run list at N = 100, the smoke's spec copy with the table's SHA-256 entered; `daemon-check/`.
- The first part (decision 14): `harness/tools/run.py --seed-count 2` on that copy, 1,026 runs, under `runs/second-gate-smoke/`; the runner's stdout and exit code in `runs/second-gate-smoke.sealed/`, never opened.
- `coverage.py` — decision 15: the 12 non-boot default configurations held for the whole file on each of the 19 judging files, 228 runs, guards and waits alone; `coverage/`.
- `band.py` — every wait at or over a floor by `wait_check.py`'s four readings, with its start and end; checked against `wait_check.waits`.
- The machine configuration `runs/second-gate-smoke.machine.yaml` (not committed): `simulator@841dc81131cb`, `daemon@62c71f0d2de0`, 4 light workers and 1 heavy, `heavy_mb` 50, its own cache `runs/second-gate-smoke.cache`.
- `read_smoke.py` — decisions 6–8, 16 and 19: the first part read for guards and cost alone — every run finished, the failed guards marked by whether a run the criterion reads holds them, every wait over 30 s with decision 7's placement, the 15 s to 30 s band on the judging files' runs, the run times, memory and bytes; `smoke-reading.json`, `smoke-reading.md`.
- `project.py` — decision 20: 10.4's upper projection carried, scaled to the 13,668 runs; `projection.json`.

## The readings — 2026-11-26 to 2026-11-27

Launched 2026-11-26 19:47:45 +0900 at `8bd24bd2`, the tree clean, 178.5 GB free (`start.json`); no restart. The daemon check 19:47:45–20:20:47, the first part 20:20:47–23:26:23, the second 23:26:23–23:45:14 (`steps.jsonl`).

- **The daemon check** (`daemon-check/daemon.json`): passed — 13,668 of 13,668 runs compared, all identical; the spec copy `4e68ba0f…`, the run list `c822839b…`.
- **The first part** (`smoke-reading.md`): 1,026 of 1,026 runs finished, none failed; the stages 10,663 s of runs, then 195 s aggregates and scores, 65 s guards, 58 s grades, 117 s report. Peak memory at most 10,016 MB (`c6-dual`).
  - 12 failed guards, none on a run the criterion reads but the exempt one: `c6-dual`'s `provenance_share` under `oracle`, the spec's exemption; `starvation_floor` on the `fixed` run under the boot default `ostep-slice-100000us` on `c1-ml-train`, `c7-ml-train`, `c1-transcode`, `c7-transcode` and `c3-creation`; `starvation_floor` on `random-1` on `c2-p2a@chain-x1.2`, `c2-p2a@chain-x1.4`, `c2-p2b@chain-x1.2` and `c2-p2b@chain-x1.4`, `edf-s500-cnone` holding `steam` 60 s (statement `sensitivity-lines`); `tick_count` on `random-1` and `random-2` on `c4-compile`.
  - 133 waits over 30 s, none on a run the criterion reads: 129 on the `fixed` run under `ostep-slice-100000us` (`c1-ml-train`, `c7-ml-train`, `c1-transcode`, `c7-transcode`, `c3-creation`, `c2-p1a`, at most 288.1 s), 4 on the chain variants under `edf-s500-cnone`. Recorded with their runs (decision 8); the table does not change.
- **The second part** (`coverage/coverage.md`): 228 runs in 1,130 s, none failed, no wait over 30 s. 48 failed guards, all `c2_pair` on `c2-p1a`, `c2-p2a`, `c2-p2b` and `c2-p3a` under each of the 12 configurations, "partner not in the run set": `coverage.py` evaluates each run's guards alone, and under a table whose every row is one configuration a pair's two configuration sequences are the same by construction, so the C2 pair guard cannot pass on a coverage run. Every other guard passed on all 228 runs.
- **The projection** (`projection.json`, decision 20): upper wall 36.7 h — the heavy pool 35.09 h, the light 7.79 h, the end stages 1.61 h — against 80 h; upper disk 200.0 GB — the runs 147.7 GB, the experiment's own files 52.3 GB — against 178.5 GB, 21.5 GB over. The mean projection 28.36 h and 173.8 GB. After the second tier (`deletions.md`) the budget is 251.9 GB and the cost is carried; the third tier is not reached and no reporting line is shed.

## The 15 s to 30 s band on the judging files' runs (decision 19)

66 waits, each `ready_done`; 63 in the first part, 3 in the second. Grouped by file, run, task and the configuration in force through the whole wait:

| file | run | task | configuration | waits | s |
|---|---|---|---|---|---|
| `c1-compile` | `oracle`, `random-1`, `random-2` | `build.j2770.rm` | `lottery-s100000-w0.9-cnone` | 3 | 15.6 |
| `c1-compile` | `oracle`, `random-1`, `random-2` | `build.j2777.cc1` | `lottery-s100000-w0.9-cnone` | 3 | 15.5 |
| `c1-compile` | coverage | `build.j2770.rm` | `lottery-s100000-w0.9-cnone` | 1 | 15.6 |
| `c1-compile` | coverage | `build.j2777.cc1` | `lottery-s100000-w0.9-cnone` | 1 | 15.5 |
| `c1-compile` | coverage | `build.j2445.as` | `lottery-s50000-w0.9-cnone` | 1 | 16.9 |
| `c1-ml-train` | `fixed`, boot default `ostep-slice-100000us` | `editor` | `mlfq-s100000-b100000-q3-x2-cnone` | 5 | 18.5–28.3 |
| `c1-ml-train` | `fixed`, boot default `ostep-slice-100000us` | `hog` | `mlfq-s100000-b100000-q3-x2-cnone` | 1 | 22.1 |
| `c7-ml-train` | `fixed`, boot default `ostep-slice-100000us` | `editor` | `mlfq-s100000-b100000-q3-x2-cnone` | 5 | 18.5–28.3 |
| `c7-ml-train` | `fixed`, boot default `ostep-slice-100000us` | `hog` | `mlfq-s100000-b100000-q3-x2-cnone` | 1 | 22.6 |
| `c1-transcode` | `fixed`, boot default `ostep-slice-100000us` | `video-editor` | `mlfq-s100000-b100000-q3-x2-cnone` | 23 | 15.0–26.5 |
| `c7-transcode` | `fixed`, boot default `ostep-slice-100000us` | `video-editor` | `mlfq-s100000-b100000-q3-x2-cnone` | 21 | 15.0–26.6 |
| `c7-transcode` | `fixed`, boot default `ostep-slice-100000us` | `batch` | `mlfq-s100000-b100000-q3-x2-cnone` | 1 | 16.3 |

Each wait with its start and end: `smoke-reading.json` (`band_15_30s`) and `coverage/coverage.json`.
