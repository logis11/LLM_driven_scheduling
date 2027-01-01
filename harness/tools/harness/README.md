# harness/tools/harness

The library. Each module's docstring names the section of `docs/harness/metrics.md` it implements, `outputs.py`'s aside, which implements none.

| Module | What |
|---|---|
| `index.py` | what a file holds, read from `dataset/build.index.json`: its works, each with its kind of measure, its tasks, its label and whether it is scored |
| `reader.py` | a workload file as a stream, one event at a time; what the measures need of it; a solo view of each scored work; the trace, line by line, held to its format |
| `primitives.py` | the measures of one run from its trace: the response to a keystroke and to an application's other outside events, the cycles, a job's time; the guards of the stimulus |
| `runner.py` | the machine configuration, the plan, the runs of a file, the daemon and the simulator started and their outputs kept; the solo runs; the guard of determinism |
| `reading.py` | an LLM's answers set against the labels, and what the daemon's record says of an LLM run. The reading of the three rule conditions, which `docs/harness/metrics.md` §8 adds as exploratory, is not here |
| `scorer.py` | per work: the harm, the amount removed and the share; a rule's value at the setting the work did best at; the LLM against each other condition; whether one setting of a rule is as good as an LLM run on every scored work and better on one |
| `report.py` | the tables |
| `outputs.py` | a table written to CSV and read from it |

The flow for one file is `index` → `reader.prepare` → `runner` (which calls `primitives.measure` on every trace and `reading.read` on every LLM run) → `measures.json`. `report.write` reads the kept `measures.json` files and the index, and `scorer.score` what it hands over of them: a change to either needs no run made again.
