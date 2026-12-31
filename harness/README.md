# harness

The harness runs the files of the dataset under the seven conditions and turns the traces into the numbers the paper reports. It schedules nothing and decides nothing: it starts the daemon and the simulator, reads what they write, measures, and reports.

```
                         ┌──► daemon ──► schedule + record ──┐
dataset index + file ────┤                                   ├──► measures ──► report
                         └──► simulator ──► trace ───────────┘
```

Every number is defined in [`docs/harness/metrics.md`](../docs/harness/metrics.md); the formats read are in [`docs/data-contracts.md`](../docs/data-contracts.md).

## What it does for one file

1. Reads what the file holds from the dataset's index, `dataset/build.index.json`: the application in front, the jobs, which tasks are one work.
2. Reads the file once as a stream: what the measures need of it, and a view of it for each scored work that holds that work alone.
3. Runs the simulator on each view under the Linux default: the **solo run**, a work with nothing beside it.
4. Runs the file under each condition and setting. A condition written in one step is the daemon once and the simulator once; an LLM condition is a loop of the two until the daemon's record says `complete`.
5. Takes each run's measures from its trace: the response to a keystroke or to a pointer-driven application's events, late cycles of a video or a call, a job's time to finish.
6. Under an LLM condition, sets each answer against the labels: the reading.
7. Keeps the values and deletes the trace.

The report then forms, per work, the harm — the Linux default less the solo run — and the share of it each condition removes, sets the LLM against each rule, and sums by shape.

## Layout

| Path | What |
|---|---|
| `tools/run.py` | run files of the dataset under the conditions |
| `tools/report.py` | write the report's tables from the kept values |
| `tools/lint.py` | the checks of `make lint` |
| `tools/harness/` | the library: [README](tools/harness/README.md) |
| `tools/tests/` | the suite, and the mock simulator it runs on: [README](tools/tests/README.md) |
| `runner.example.yaml` | how a machine starts the programs; copy to `runner.yaml`, which is git-ignored |
| `boot-defaults/` | read by the simulator's tests alone: [README](boot-defaults/README.md) |
| `tools/tests/fixtures/` | two reference fixtures of the simulator, read by its check alone: [README](tools/tests/fixtures/README.md) |
| `CHANGELOG.md` | what the tree's programs changed |

## Use

```
make files        # the files the suite runs, and the catalogue
make lint
make test-quick   # seconds
make test         # six of them run to the end on the mock simulator under all seven conditions

python3 tools/run.py --machine runner.yaml --name trial --files 'gimp--export--*' --settings cut --report
python3 tools/report.py --runs runs/trial
```

`run.py` takes the files as ids or patterns over the index's ids. A file that is not built is written by the machine configuration's `build_command` and removed again. `--settings cut` runs the combined rule at 27 of its 150 settings. Under an LLM condition `--store` names the store of answers, `--askings` how many times each file is asked, and `--offline` refuses any question the store does not hold.

The example configuration runs the mock simulator, a test fixture: no value of a run under it is a result.

## Before 14.11

The harness of the project's first direction — the records, the scores, the guards, the grader, the RQ0 gate's evaluator, the tuning — is at the tag `harness-before-14.11`.
