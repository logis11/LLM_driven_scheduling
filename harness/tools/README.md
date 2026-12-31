# harness/tools

| File | What |
|---|---|
| `run.py` | runs files of the dataset under the conditions and keeps each file's values in `<runs_dir>/<plan>/<file>/measures.json` |
| `report.py` | writes the report's tables from a plan's kept values into `<runs_dir>/<plan>/report/` |
| `lint.py` | `make lint`: the example machine configuration loads; the settings the runner goes through are the daemon's; the dataset's index loads; the boot defaults validate |
| `harness/` | the library the three are thin commands over: [README](harness/README.md) |
| `tests/` | the suite and its mocks: [README](tests/README.md) |
| `requirements.txt` | what the suite needs; the daemon's and the dataset's requirements beside it |

```
python3 tools/run.py --machine runner.yaml --name NAME --files ID_OR_PATTERN … \
        [--conditions C …] [--settings all|cut] \
        [--model M --effort E --askings K --store STORE.jsonl] [--offline] [--workers N] [--report]
python3 tools/report.py --runs runs/NAME [--out DIR]
```

Both are run from the repository root or from `harness/`; a relative path of the machine configuration resolves against the repository root.
