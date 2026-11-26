# Task 12.6 — the pre-run smoke and the cost response

Working folder for `_dev/docs/spec/jioh/task-12.6-the-pre-run-smoke-and-the-cost-response.md` (decision 25). Run every script from the repository root.

- `re-read.md` — the re-read under the widened exclusion: what forced it, the rule, the hashes, each changed row.
- `defaults_failing.py PROCEDURE TABLE` — a table's distinct default configurations that fail a guard or hold a wait over 30 s on another cell's scored tuning files, from the points file's `out` column.
- `survivors.py PROCEDURE` — the grid's points surviving the out-of-pick rule over every scored tuning file.
- `compare_tables.py --before TABLE --after TABLE` — per row, what changed between two calibrated tables and why.
- `run_lengths.py FILE_ID ...` — each task's CPU runs between possible voluntary blocks, read off the compiled core files (a lower bound on its real runs); `run-lengths.md`, its output on the files the pair review's appended section reads.
- `deletions.md` — decision 21's first tier, deleted before the smoke on 인지오's word.

## The smoke

- `smoke.sh` — the launcher, run detached: the daemon check, then the first part, then the second; `start.json` and `steps.jsonl` beside it.
- `daemon_check.py` — decision 17: the integration gate's `daemon` part on the second RQ0 gate spec's run list at N = 100, the smoke's spec copy with the table's SHA-256 entered; `daemon-check/`.
- The first part (decision 14): `harness/tools/run.py --seed-count 2` on that copy, 1,026 runs, under `runs/second-gate-smoke/`; the runner's stdout and exit code in `runs/second-gate-smoke.sealed/`, never opened.
- `coverage.py` — decision 15: the 12 non-boot default configurations held for the whole file on each of the 19 judging files, 228 runs, guards and waits alone; `coverage/`.
- `band.py` — every wait at or over a floor by `wait_check.py`'s four readings, with its start and end; checked against `wait_check.waits`.
- The machine configuration `runs/second-gate-smoke.machine.yaml` (not committed): `simulator@841dc81131cb`, `daemon@62c71f0d2de0`, 4 light workers and 1 heavy, `heavy_mb` 50, its own cache `runs/second-gate-smoke.cache`.
- `read_smoke.py` — decisions 6–8, 16 and 19: the first part read for guards and cost alone — every run finished, the failed guards marked by whether a run the criterion reads holds them, every wait over 30 s with decision 7's placement, the 15 s to 30 s band on the judging files' runs, the run times, memory and bytes; `smoke-reading.json`, `smoke-reading.md`.
- `project.py` — decision 20: 10.4's upper projection carried, scaled to the 13,668 runs; `projection.json`.
