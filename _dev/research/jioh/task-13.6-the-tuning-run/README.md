# 13.6 — the tuning run and the freeze: working folder

Closed 2026-12-17 for the pivot. The tuning run ended that day at 14:29 KST, exit 0; its outcomes, record, table, logs and machine configuration were deleted uncommitted (sub-task 13.10), so the paths below under `runs/`, the record folder and `run/stops.jsonl` no longer exist. `daemon/driver-table/calibrated.yaml` is the table of the first tuning run.

Spec: `_dev/docs/spec/jioh/task-13.6-the-tuning-run-and-the-freeze.md`. The procedure: `harness/experiments/calibrated-table-second-tuning.yaml`; its record folder `harness/experiments/calibrated-table-second-tuning/`.

| file | what |
|---|---|
| `smoke.sh` | decision 12's smoke: the 160 tuning files once under the boot default through the tool's full pipeline (`tune.py --smoke`), detached under `caffeinate`; `start.json`, `stop.json` and `smoke/` (`smoke.json`, `smoke.md`) beside it, progress in `runs/calibrated-table-second-tuning.smoke.log` |
| `read_smoke.py` | the smoke's reading from `smoke/smoke.json` alone, no term: decision 5's stop, the waits between 15 s and 30 s, decision 3's wall projection against 80 h and the memory the pools hold at once; `smoke-reading.json`, `smoke-reading.md` |
| `rehearsal.py` | decision 12's rehearsal over a stand-in: a scratch copy of the committed procedure, 32 draw-1 files with two modes tuned, a 14-point grid; read for exit codes, files and the censored counts' lines, its output discarded |
| `tuning_run.py` | the run's launcher: `start` from a clean main, `restart` after a machine cause, `redo` after a program defect's fix, `status`; the tool under `caffeinate`, its copies to `harness/experiments/calibrated-table-second-tuning/`, the table at its path |
| `run/` | `starts.jsonl` and `stops.jsonl`, every launch and stop with its commit and the hashes of what the restart stamp covers |

The machine configuration is `runs/calibrated-table-second-tuning.machine.yaml` (git-ignored): `simulator@1507d5c64b93`, `daemon@5db07b22fe7e`, a cache of its own.
