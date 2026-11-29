# Task 12.7 — the second RQ0 gate run

Working folder for `_dev/docs/spec/jioh/task-12.7-the-second-rq0-gate-run.md`. Run every script from the repository root.

## Before the start

| file | what it holds |
|---|---|
| `rq0_run.py` | decisions 1, 2, 4, 5, 6, 8, 9: the launcher, a copy of the first run's (`_dev/research/jioh/task-10.5-the-rq0-run/rq0_run.py`) — `start`, `resume`, `stop --cause`, `status`, `open`. `--detach` puts it in a session and process group of its own, its output to `runs/rq0-second-gate.launcher.log`; `caffeinate -i -s -m -w <its pid>` holds the machine awake while it lives. A resume is held to the trees of `harness`, `simulator`, `daemon` and `dataset` at HEAD, the spec's hash, the machine configuration's hash and both program versions. The blind reading runs at the finish, unattended. `open` refuses unless the reading is `clear` or `answered`. Its record folder is `run/` |
| `blind_reading.py` | decisions 6 and 8: guards and waits alone — every non-exempt failed guard and every wait at or over 15 s of the four kinds on the runs the criterion reads, and on a judging file's other runs a `ready_done` wait past the `longest_wait` line's `reopen_us` under a boot default the line does not leave out; outcome `clear`, `answered` or `not clear`. 12.6's `band.py` and `read_smoke.py`'s configuration timeline. Writes `blind-reading.json`, `blind-reading.md`, `waits.csv` |
| `machine.yaml` | the machine configuration: `simulator@841dc81131cb`, `daemon@62c71f0d2de0`, 4 light workers and 1 heavy, `heavy_mb` 50, the cache `runs/rq0-second-gate.cache` |
| `smoke-run-times.csv` | the 12.6 smoke's first part's `run-times.csv`, copied before the smoke's outputs are deleted: the slow-run flag's reference |
| `resume_check.py`, `resume-check.json` | decision 4: the first run's short run (seven files, 28 runs) through this launcher, once uninterrupted and once started detached, killed and resumed |
| `stop-exercise.json` | decision 5's deliberate stop and a detached resume on the same short run; the refusals |
| `pre-start-reading/` | decision 11: the blind reading on the smoke's outputs (`runs/second-gate-smoke`, its spec copy) |

The hash manifest is the first run's `hash_manifest.py`, called with `--experiment-dir runs/rq0-second-gate --out harness/experiments/rq0-second-gate/runs.sha256.csv`.

**The harness since the smoke** (decision 10): from `8bd24bd2` to the start's commit the `harness` tree differs by `harness/experiments/rq0-second-gate.yaml` (the final pin, the bytes the smoke ran, `4e68ba0f…`), `harness/CHANGELOG.md` and `harness/tools/tests/test_second_gate.py`; the package `harness/tools/harness/` and `harness/tools/run.py` are unchanged. The smoke is not rerun.

**The resume** (2026-11-27, `resume-check.json`): SIGKILL to the detached launcher and the runner's process group at 10 of 28 runs, no stop written, one stray temporary entry left in the cache; the resume served those 10 runs' records from the results cache and built 18. The six experiment files and the 168 run files identical byte for byte to the uninterrupted pass's, and the two blind readings but for the time read. Uninterrupted 131.7 s; 59.6 s to the kill, 116.8 s resumed. The detached launcher in a process group of its own, the sleep hold alive with it and gone after the kill; the missing stop recorded at the resume; the report sealed at the end of both passes. The short run's blind reading is `not clear` on both passes: `c2_pair` on `c2-p2b`'s `oracle` run, its partner `c2-p2a` not among the seven files.

**The stop** (`stop-exercise.json`): `stop --cause` at 6 of 28 runs, the stop recorded with its cause, no runner and no sleep hold left; the detached resume finished the 28 runs and ran the blind reading. Refused: `open` on a not-clear reading, a resume of a finished run, a start over a start on record, a resume with a tree changed since the first start, a start with `runs/second-gate-smoke` on disk, a start under the free-space floor.

**The blind reading on the smoke's outputs** (`pre-start-reading/`, 1,026 runs, 76 the criterion reads, 403 s with 6 workers): `answered` — no non-exempt failed guard and no wait not clear on the criterion's runs; six `ready_done` waits of 15 s to 30 s, `c1-compile`'s `oracle`, `random-1` and `random-2` runs, `build.j2770.rm` 15.6 s and `build.j2777.cc1` 15.5 s, under `lottery-s100000-w0.9-cnone`. Outside the findings, the 12 failed guard rows and the waits the 12.6 record lists.

## The run

| file in `run/` | what it holds |
|---|---|
| `starts.jsonl` | the one start: 2026-11-27T18:45:53+0900 on `ef61cc67`, the four trees, the second RQ0 gate spec `4e68ba0f…`, the machine configuration `8ffff508…`, `simulator@841dc81131cb`, `daemon@62c71f0d2de0`, 4 workers, 1 heavy, `heavy_mb` 50, 247.3 GB free, 66 % of memory free, 4.8 GB of swap |
| `stops.jsonl` | the one stop: 2026-11-29T06:26:00+0900, finished, 13,668 runs |
| `rq0-second-gate.log`, `launcher.log` | the runner's progress lines, one per run; the launcher's own output |
| `run-times.csv`, `stage-times.csv` | each run's build time, peak memory and bytes; each stage's seconds |
| `runner-stdout.txt`, `exit-code` | the runner's verdict line and its exit code, 2, sealed until the opening |
| `readings.jsonl`, `blind-reading.json`, `blind-reading.md`, `blind-reading.log`, `waits.csv` | the chained blind reading, 06:26 to 07:16, answered; every run's longest wait of each kind |
| `opens.jsonl` | the opening: 2026-11-29T09:05:29+0900, the reading answered, the settlement named |

The run's record, the verdict and its lines: `docs/rq0-run-record.md`, the 2026-11-29 section.
