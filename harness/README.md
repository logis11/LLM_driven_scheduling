# harness

The harness runs the files of the dataset under the seven conditions and turns the traces into the numbers the paper reports. It schedules nothing and decides nothing: it starts the daemon and the simulator, reads what they write, measures, and reports.

```
workload file ──► daemon ──► schedule ──► simulator ──► trace ──► values ──► report
                    │                                               ▲
                    └──► record ────────────────────────────────────┘
```

The simulator reads the workload file beside the schedule, and what a file holds is read from the dataset's index. Under an LLM condition the trace goes back to the daemon for its next step.

Every number is defined in [`docs/harness/metrics.md`](../docs/harness/metrics.md); the formats read are in [`docs/data-contracts.md`](../docs/data-contracts.md).

## What it does for one file

1. Reads what the file holds from the dataset's index, `dataset/build.index.json`: the application in front, the jobs, which tasks are one work.
2. Reads the file once as a stream, for what the measures need of it.
3. Runs the file under each condition and setting. A condition written in one step is the daemon once and the simulator once; an LLM condition is a loop of the two until the daemon's record says `complete`. Two one-step runs whose schedules hold the same entries are one run of the simulator.
4. Takes each run's measures from its trace: the response to a keystroke or to a pointer-driven application's events, late cycles of a video or a call, a job's time to finish.
5. Under an LLM condition, sets each answer against the labels: the reading. The reading of the three rule conditions, which the measures document adds as exploratory (§8, the reading), is not computed here.
6. Takes each scored work's **solo run**: the simulator under the Linux default on a view of the file that holds that work alone. The views are made from the situation's file with nothing else open, and its two levels share the runs; a work that is all its file holds takes the values of the file's own Linux default run.
7. Keeps the values, and each run's schedule and record. The traces, the views and a workload file the runner wrote are deleted.

The report then forms, per scored work, the harm — its number under the Linux default less its number in the solo run — the amount each condition removes and its share of the harm, sets each run of an LLM condition against the Linux default, each rule and the ground truth, and sums by shape within one kind of measure and one level.

## Layout

| Path | What |
|---|---|
| `tools/run.py` | run files of the dataset under the conditions |
| `tools/report.py` | write the report's tables from the kept values |
| `tools/lint.py` | the checks of `make lint` |
| `tools/harness/` | the library: [README](tools/harness/README.md) |
| `tools/tests/` | the suite, and the mock simulator it runs on: [README](tools/tests/README.md) |
| `runner.example.yaml` | how a machine starts the programs; copy to `runner.yaml`, which is git-ignored |
| `boot-defaults/` | twelve scheduler configurations of the project's first direction, which no run here reads; kept for the simulator's tree, which reads one, and held to their schema by `make lint`: [README](boot-defaults/README.md) |
| `tools/tests/fixtures/` | two reference fixtures of the simulator, read by its check and its replay tool and by no test here: [README](tools/tests/fixtures/README.md) |
| `CHANGELOG.md` | what the tree's programs changed |

## Use

```
make files        # the files the suite runs, and the catalogue
make lint
make test-quick   # the suite without the tests marked slow
make test         # the whole suite: eight files run to the end on the mock simulator, four under all seven
                  # conditions, two under the Linux default, and two, by the mock's own tests, under a
                  # schedule with no entry

python3 tools/run.py --machine runner.yaml --name trial --files gimp--export--alone --settings cut --report \
        --conditions linux_default focus_rule catalogue combined_rule ground_truth
python3 tools/report.py --runs ../runs/trial
```

The commands are written from `harness/`. `runs_dir`, like every relative path in the machine configuration, resolves against the repository root; a path on the command line resolves against the directory it is typed in.

`run.py` takes the files as ids or patterns over the index's ids, and runs all seven conditions where `--conditions` is not given. A file that is not built is written by the machine configuration's `build_command` and removed again. With `repeat` on, as in the example configuration, every program is started twice and its outputs are held equal byte for byte. `--settings cut` runs the combined rule at 27 of its 150 settings. An LLM condition needs `--model`, `--effort` and `--store`, the store of answers; `--askings` is how many times each file is asked, one where it is not given, and `--offline` refuses any question the store does not hold.

The example configuration runs the mock simulator, a test fixture: no value of a run under it is a result.

## The earlier harness

The harness of the project's first direction, in which an LLM's reading chose a scheduler's configuration — the records, the scores, the guards, the grader, the evaluator of its first gate (RQ0), the tuning — was removed on 2026-12-31 and is at the tag `harness-before-14.11`.
