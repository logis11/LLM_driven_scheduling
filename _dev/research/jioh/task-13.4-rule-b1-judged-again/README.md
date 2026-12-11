# 13.4 — rule B1 judged again: working analyses

The working files behind sub-task 13.4 (spec `_dev/docs/spec/jioh/task-13.4-rule-b1-judged-again.md`): the executor's two class rules — rule B1, the batch class, and rule B2, the periodic class (`docs/memos/2026-09-09-batch-class-rule-for-the-simulator.md` §3) — judged on the dataset as 13.3 corrected and blessed it.

- `paths.py` — what a scored wake's path is on a corrected file, read from the compiled file: the scored terms followed, rule B2's periodic class as the simulator computes it, the chains as the harness reads them, rule B1's batch-class time over a span.
- `static_reading.py` — the static reading (decision 5's first stage): each scored application's threads walked as the compiled file places them, nothing else on the machine, every scored wake followed hop by hop and read at each of the tuning grid's eight slices. Output `static/`.
- `periodic_class.py` — rule B2 against the harness's scored jobs and chains (decision 4). Output `periodic/`.
- `experiment.yaml` — the whole-file runs (decisions 5, 6, 9), pinned to the bless, the programs and the diagnostics script; committed before any run.
- `runs.py` — runs the experiment spec: the daemon and the simulator through the invocation contract, traces kept, no records.
- `diagnose.py` — the trace diagnostics: each task's CPU and batch-class share, and per scored term the count of wakes that met a batch-class thread on their path, by cause. Output `diagnostics/`.
- `reset_at_wait.py` — the measurement for the change to rule B1 (decision 8): on the boot-default runs, each instance's batch-class CPU under today's counter and under one that also resets at a WAIT completed without a block; committed before it is run. Output `reset/`.
- `second/` — the second reading, after the re-pin to simulator@1507d5c64b93 and the scripts' changes (`experiment.yaml` `repins`, `script_changes`): the runs again, then `static/`, `periodic/` and `diagnostics/` as above, written under `second/`.
- `stretches.py` — the second reading's remaining instances traced to their cause, written after its diagnostics were read: for each row where a cap, LOTTERY or EDF acts and a path's own thread was in the batch class, the serving thread's batch-class stretches in the trace, each with the request it lies in and the thread's lag behind its recorded timeline. Output `second/stretches.csv`.
- `test_diagnose.py` — the scripts on a hand-made fixture with a known answer and on the simulator's own trace of it.

The runs' traces were under `runs/task-13.4-class-runs/` and, for the second reading, `runs/task-13.4-second/task-13.4-class-runs/` (git-ignored), with their caches; both were deleted on 인지오's word on 2026-12-10, after the sub-task closed (the record, `_dev/docs/audit/jioh/2026-12-10-rule-b1-judged-again.md`, 2026-12-11). The commands below read them and cannot be run again; their outputs in this folder stay.

## Commands

```
python3 -I static_reading.py --out static/ --workers 6
python3 -I periodic_class.py --out periodic/ --workers 6
python3 -I runs.py --spec experiment.yaml --lint --machine MACHINE.yaml
python3 -I runs.py --spec experiment.yaml --machine MACHINE.yaml
python3 -I diagnose.py --runs runs/task-13.4-class-runs/runs.csv --out diagnostics/ --set core
python3 -I diagnose.py --runs runs/task-13.4-class-runs/runs.csv --out diagnostics/ --set tuning
python3 -I reset_at_wait.py --runs runs/task-13.4-class-runs/runs.csv --out reset/ --workers 6
python3 -I static_reading.py --out second/static/ --workers 6
python3 -I periodic_class.py --out second/periodic/ --workers 6
python3 -I diagnose.py --runs runs/task-13.4-second/task-13.4-class-runs/runs.csv --out second/diagnostics/ --set core
python3 -I diagnose.py --runs runs/task-13.4-second/task-13.4-class-runs/runs.csv --out second/diagnostics/ --set tuning
python3 -I stretches.py --runs runs/task-13.4-second/task-13.4-class-runs/runs.csv --terms second/diagnostics/ --out second/
python3 -I -m pytest test_diagnose.py -q
```

Each needs the packages of `dataset/tools/requirements.txt` and `harness/tools/requirements.txt`, and `dataset/build/` rebuilt from the blessed library (`make -C dataset dataset variants generated tuning-set check`, decision 15). The machine configuration names the simulator and the daemon at the versions `experiment.yaml` pins (`make -C simulator/src version`, `make -C daemon version`).
