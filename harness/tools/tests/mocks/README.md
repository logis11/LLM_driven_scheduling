# mocks

A test double of the simulator, on which the harness's tests run the runner, the solo runs, the measures and the report. It is a test fixture: **no value of it is a result**, and nothing here belongs in the simulator's tree.

`simulator.py` is the library, `mock_simulator.py` the command, which speaks the simulator's side of the invocation contract (`docs/data-contracts.md` §11):

```
python3 mock_simulator.py --workload W.json --schedule S.json --out-trace T.jsonl[.gz]
```

The three flags are required. The trace is gzipped when its path ends in `.gz`. Exit 0 means the trace was written; a refused input is named on stderr, exits non-zero and writes nothing. The same workload and schedule give the same bytes, gzipped or not. Nothing is imported from the harness.

## What it follows

- **The workload file** (`docs/data-contracts.md` §4): `meta.id`, `meta.duration_us`, `processes` and `events`. The run covers `[0, duration_us]`, and what is still running then is left open: its last `run_start` has no `run_end`.
- **The programs** (`docs/simulator/interpretation-contract.md` §3 and §5): every op, wakes held with depth, the `timer:` channel's one held wake with its `wake_drop` line, spawn tables under `fork_cap`, the wait for the children.
- **The schedule** (`docs/data-contracts.md` §7): the starting values from the process table and the parent, a child started mid-run on its nearest listed ancestor's values at every instant, an entry in force at once on the threads that run and wait, every refusal, the `ignored` list.
- **The trace** (`docs/data-contracts.md` §9), with one `process_end` line for each listed process that ends, by the rule of when a process has ended (§5 there, rule 5).

## Its scheduling

It is not EEVDF, and no more than is needed for the values to have an effect:

- One lane. Each runnable thread has a virtual runtime: the lane time it held, divided by its weight — the kernel's `sched_prio_to_weight` for a `normal` thread, 3 for an `idle` one.
- The lane goes to the runnable thread with the least virtual runtime, the earlier arrival at a tie, for a slice of `base_slice_us` of work. A thread that wakes begins no lower than the least of the runnable ones, so a sleeper saves up no claim.
- A `normal` thread that becomes runnable takes the lane from an `idle` one at once. No other wake preempts: it waits for the end of the slice.
- When the lane goes to another thread than the last to hold it, `context_switch_us` of lane time passes at the head of the occupancy, before its work.
- An entry that changes a weight charges the time so far at the old weight and rescales what each thread is ahead by, as lane time, to the new one.

What it leaves out: lag and eligibility, virtual deadlines, preemption between `normal` threads at a wake, and everything else of EEVDF.

## The hand-written answerer

`scripted_daemon.py` is `daemon/daemon.py` itself with the one function that calls the API replaced: the same snapshots, keys, checks, schedule and record. Its answers are written from the names in the snapshot and its focus: the processes of a fixed list of names give way, and with the number of the asking (`--sample`, 0 the first) odd those of the waited-for jobs as well, so that two askings of a file differ. Under `llm_nice` a process that gives way is given nice 10, one of a waited-for job -5 where the number is even, and the one holding the focus -10. A third asking under `llm_nice` would write an answer with faults for the daemon's check to repair — a `pid` not of the snapshot and, where a process gives way, that process named a second time with a value out of range; no test makes a third asking, and the check is tested by the daemon's own `daemon/tools/tests/test_llm.py`. The suite fills a store of answers with the first two askings, and the daemon proper then reads that store with `--offline` and writes the same files. No answer of it is a model's.
