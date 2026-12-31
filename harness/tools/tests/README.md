# harness/tools/tests

| File | What it holds |
|---|---|
| `test_reader.py` | a workload file read as a stream, in the bytes it holds; what the measures need of it; a solo view; the trace's format |
| `test_primitives.py` | each measure on a trace written by hand |
| `test_scorer.py` | the harm and the share, a rule's value by work, the comparisons, a shape's ratio of sums — on values written by hand |
| `test_reading.py` | an answer set against the labels; the check on an answer and a process's default held to the daemon's own |
| `test_index.py` | the index's works; every built file held to its record of the index |
| `test_runner.py` | the runs of a file and the settings held to the daemon's; files of the dataset run to the end under all seven conditions, their solo runs, reading and report |
| `test_mock_simulator.py` | the mock simulator against the contracts |
| `mocks/` | the mock simulator and the hand-written answerer: [README](mocks/README.md) |
| `fixtures/` | two reference fixtures of the simulator, which its own check reads; no test here does: [README](fixtures/README.md) |
| `conftest.py` | the files the suite runs, the machine fixtures, and a record written by hand |

The tests marked `slow` run six files of the dataset to the end on the mock simulator; `make files` writes them, and a test on a file that is not built is skipped. No test asks a model: the answers of the LLM conditions are the hand-written answerer's, kept in a store the daemon then reads with `--offline`.

```
make test-quick   # without the slow tests
make test
```
