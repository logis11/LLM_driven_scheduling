# harness/tools

| File | What |
|---|---|
| `run.py` | runs files of the dataset under the conditions and keeps each file's values in `<runs_dir>/<plan>/<file>/measures.json` |
| `report.py` | writes the report's tables from a plan's kept values into `<runs_dir>/<plan>/report/` |
| `lint.py` | `make lint`: the example machine configuration loads; the settings the runner goes through are the daemon's; the dataset's index loads; the files of `boot-defaults/` validate against their schema |
| `harness/` | the library the three are thin commands over: [README](harness/README.md) |
| `tests/` | the suite and its mocks: [README](tests/README.md) |
| `requirements.txt` | what the suite needs; the daemon's and the dataset's requirements beside it |

```
python3 tools/run.py --machine runner.yaml --name NAME --files ID_OR_PATTERN … \
        [--conditions C …] [--settings all|cut] \
        [--model M --effort E --askings K --store STORE.jsonl] [--offline] [--workers N] [--report]
python3 tools/report.py --runs RUNS_DIR/NAME [--out DIR]
```

The commands are written from `harness/`, and run from any directory. A relative path in the machine configuration resolves against the repository root, `runs_dir` among them; a path on the command line resolves against the directory it is typed in, so that from `harness/`, with the example's `runs_dir`, a plan's values are at `--runs ../runs/NAME`. Where `--conditions` is not given all seven are run; an LLM condition needs `--model`, `--effort` and `--store`.
