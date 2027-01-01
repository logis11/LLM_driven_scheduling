# daemon/

The daemon: at each query point it decides a nice value or a policy for the processes that matter, and writes the schedule the simulator applies. Its input, its output and its command line are contracts in `docs/data-contracts.md` — the process table (§4), the process list (§5), the schedule (§7), the daemon's record (§8), the trace's `process_end` line (§9), the invocation (§11). What was decided for it is `_dev/docs/spec/jioh/task-14.10-the-daemon.md`.

```
daemon.py                     # the command line: one step of one run
rules/names.yaml              # the combined rule's name list, held to docs/daemon/combined-rule.md §5 by a test
tools/
  conditions/table.py         # the daemon's view of a workload file, and the snapshots
  conditions/values.py        # the values every process holds as the schedule is written
  conditions/rules.py         # the combined rule and the whole-app focus rule
  conditions/catalogue.py     # the CachyOS catalogue, as ananicy-cpp reads and applies it
  conditions/llm.py           # what the LLM is sent, the check on its answer, the store of answers
  tests/                      # make test
catalogue/                    # not committed: make catalogue
```

```sh
pip install -r tools/requirements.txt
make test         # no network: the LLM conditions run from a stand-in for the call
make catalogue    # fetch the CachyOS catalogue at its pinned commit into catalogue/ananicy-rules/
make version      # daemon@<12 hex>, the hash of the source the daemon runs
```

## The seven conditions

| `--condition` | What it does | Its options |
|---|---|---|
| `linux_default` | nothing: a schedule with no entry | none |
| `focus_rule` | the whole-app focus rule: the process holding the focus and all its descendants raised | `--front` |
| `catalogue` | what ananicy-cpp gives with the CachyOS catalogue, to each process as it starts | `--catalogue` |
| `combined_rule` | the combined rule at one setting | `--front`, `--raised`, `--lowered` |
| `ground_truth` | each job labelled as one that can be put off, put in `SCHED_IDLE` as it starts | none |
| `llm_two_answers` | the LLM names the processes that can give way; they are put in `SCHED_IDLE` | `--responses`, `--model`, `--effort`, `--sample` |
| `llm_nice` | the LLM gives the processes it moves a nice value | the same |

What the Linux default, the CachyOS catalogue and the ground truth do, and their limits, is in `docs/daemon/catalogue-and-ground-truth-conditions.md`. The two rules are fixed in `docs/daemon/combined-rule.md`. The two LLM conditions' wording is in `tools/conditions/llm.py`; it was fixed on 2026-12-29 and is not changed (`docs/daemon/llm-conditions.md`).

## One step, or a loop

The first five conditions need no trace, and one invocation writes the whole schedule:

```sh
python3 daemon.py --workload /abs/….workload.json \
                  --condition combined_rule --front -10 --raised -5 --lowered idle \
                  --out-schedule /abs/…/schedule.json --out-record /abs/…/record.json
```

An LLM condition reads the whole list of processes, so it has to know who has ended on their own, and that is the simulator's to say. One invocation is one step: the first is given nothing, every later one the schedule the step before wrote and the trace of the run under it. A step adds at most one entry. The runner alternates the daemon and the simulator until a record says `"complete": true`.

```sh
python3 daemon.py --workload /abs/….workload.json --condition llm_nice \
                  --responses /abs/…/answers.jsonl --model <id> --effort medium --sample 0 \
                  --schedule-in /abs/…/step-3/schedule.json --trace /abs/…/step-3/trace.jsonl.gz \
                  --out-schedule /abs/…/step-4/schedule.json --out-record /abs/…/step-4/record.json
```

- **The store of answers** (`--responses`) keeps every answer with the time it took, keyed by what was asked and the number of the asking (`--sample`). A step asks again nothing a step before it asked; `--offline` refuses a question the store does not hold.
- **The time an answer takes.** An entry is stamped at the query point plus the time the answer took, measured at the call. `--latency-us N` gives every answer the delay `N` in its place, the answers the same.
- **Which answer is applied.** Every answer that can be read is applied when it arrives, except one that arrives after the answer to a later question was applied, or at the file's end or after it. An answer that changes no value writes no entry.
- **The check on an answer.** A nice value outside -20 to 19 is brought to the end of the range; a value that is not an integer, or a `pid` not in the snapshot the question was asked on, is left out; of one `pid` named twice the later stands; an answer that cannot be read whole writes no entry. Each is in the record.
- **The call** goes to Anthropic's API, behind one function (`call_anthropic`). A refusal is the model's answer and is passed to no other model. An answer that does not come fails the step.

Every required option must be given, an option the condition does not take is refused, nothing goes to standard output, and exit 0 means both files were written.
