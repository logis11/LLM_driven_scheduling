# 12.6 — The pre-run smoke and the cost response

Sub-task 12.6 of 인지오's Phase 12 (`_dev/docs/spec/jioh/phase-12-the-calibrated-table-and-the-second-rq0-gate.md`, decision 11), decided on 2026-11-26: the calibrated table (`daemon/driver-table/calibrated.yaml`) changed after its freeze on the failures the tuning run recorded, its second freeze, the smoke of the changed table read for guards and cost alone, and the disk and the wall time of the second RQ0 gate run made to fit. It fixes the rule the second RQ0 gate spec's statement `invalid-verdict` names for a row a guard failure forces to change (`harness/experiments/rq0-second-gate.yaml`), and closes the open item of `_dev/docs/spec/jioh/task-12.5-the-tuning-run-and-the-freeze.md`.

## Scope

- The table change the tuning record's failures force: what a row changes to, how much of the table it covers, when it is made, on what evidence (decisions 1 to 5).
- The rule for a core file that still fails, how a failure's cause is placed, and which runs' failures reach the table (decisions 6 to 8).
- What follows the re-read: the second freeze, the pair review, the contract's sentence, the second RQ0 gate spec's deviation, a pass made impossible by the table's bytes (decisions 9 to 13).
- The smoke: its two parts, its unopened scores, the daemon check, what it runs on (decisions 14 to 18).
- The 15-second reopen condition (decision 19).
- The cost: the projection, the two budgets, what makes room on the disk, the shed order (decisions 20 to 22).
- A program defect, guard exemptions, the record and the memos (decisions 23 to 26).

Out of scope: the second RQ0 gate run and its blind reading (sub-task 12.7); the second RQ0 gate spec's final pin (sub-task 12.3), which takes what this sub-task produces; the docs sweep (sub-task 12.8).

## Locked decisions

### 1. A row whose default configuration starves a task off its own cell is changed

The tuning run put all 820 grid points on all 150 scored tuning files, and its committed points and waits files (`harness/experiments/calibrated-table-tuning/`) hold every point's guards and waits on every cell. Read from them on 2026-11-26, no quantity opened: 10 of the 14 distinct default configurations of the table frozen at `a1faefc6`, on 12 of its 32 rows, fail a guard or hold a wait over 30 s on tuning files of a cell other than their own — the cells of `c1-compile`, `c7-compile`, `c1-ml-train`, `c7-ml-train`, `c1-transcode` and `c7-transcode`, all judging files. The `random` condition draws one of the 32 rows at every telemetry set change (the second RQ0 gate spec, statement `random-reading`), so the gate run puts every row's default configuration on every judging file, and a wait over 30 s on a run the criterion reads makes the verdict invalid (statements `sensitivity-lines` and `invalid-verdict`).

Such a row is changed, under the Phase 12 spec's decision 11 — a table change a guard failure forces, recorded as made after the freeze. No exemption is entered for it and the executor gains no starvation net.

### 2. What a row changes to: the procedure's own pick over the safe points

The tuning procedure's out-of-pick rule (`harness/experiments/calibrated-table-tuning.yaml`, decision 15) is widened from "any of the cell's five files" to any of the 150 scored tuning files: a point whose run fails a guard of the pinned guard spec, or holds a wait over 30 s by any of the four readings of `simulator/tools/wait_check.py`, on any scored tuning file is out of every row's pick. The objective, the floor, the ties, the fewest-values-moved rule and the entries' rules are the procedure's, unchanged, and the same tool re-reads the committed copies.

The objective's rule for a term whose value under `fixed` is 0 stays per cell. The 10 idle files carry no evidence: only the boot default ran on them. 754 of the 820 points survive the widened exclusion — 474 of 534 MLFQ points, all 48 EDF points, all 232 LOTTERY points, none of the 6 FIFO points.

The Phase 12 spec's "on the guard evidence alone" is read as shutting out a judging-file score: the re-read reads the tuning record's quantities.

### 3. The whole table is re-read

All 32 rows, their defaults and their entries, are the tool's output under the widened exclusion, byte for byte. The record states, for each changed row, whether its own default configuration failed or it changed through its tie set. Every row's FIFO entry is its algorithm's schema default with the failure named (the procedure's decision 16).

### 4. Before the smoke, on the tuning record alone

The re-read is made before the smoke, from the committed points and waits files alone; no judging file's guard is read to make it. The change is stated as forced by failures the tuning run recorded, not by the smoke. The rule of decisions 2 and 3 was fixed before any of its results was computed.

### 5. Which decision governs

The widened exclusion is a change to a pick rule after quantities were read, which `_dev/docs/spec/jioh/task-12.4-the-tuning-set-and-the-tuning-procedure.md`, decision 22, excludes for the tuning run. The Phase 12 spec's decision 11 governs a table change a guard failure forces, and the change is made under it. The tuning set, the grid, the objective and every other pick rule stay as committed.

### 6. A core file that still fails: the same rule, with the evidence added

When the smoke or the gate run's blind reading finds a failed guard or a wait over 30 s on a run the criterion reads, and its cause is placed as a row's configuration (decision 7), that configuration's grid point joins the excluded points, named with the core file, the run and the guard or wait reading. The evidence added is that reading alone, never a score. The tool re-reads the whole table, the table is frozen again, and the change is recorded as made after the freeze. Every run that reads a row whose bytes changed is re-run, the set computed from the two tables' bytes: after a smoke failure, before the projection is taken; after a gate-run failure, as the statement `invalid-verdict` says. This is the rule that statement names.

### 7. How a cause is placed as a row's configuration

With the gaps unseen, the cause is a row's configuration when both hold:

1. the same reading does not fail on that file's `fixed` run in the same smoke or run;
2. for a wait, one configuration is in force for more than 30 s of it, read from the trace's configuration changes — that configuration is the one excluded.

Everything else goes to a decision session before anything changes: a reading that also fails under `fixed`, which reopens the executor-net question with 인경민 (`_dev/docs/spec/jioh/task-10.4-cold-smoke-and-cost-response.md`, decision 17); a wait over 30 s that no single configuration holds for 30 s; a failed guard that is not a wait.

Two readings here are decisions of this spec and rest on no reference: "more than 30 s under one configuration", which applies the guard's threshold to a single configuration, and a wait built across a configuration change being no row's.

### 8. Only a run the criterion reads changes the table

A core-file failure changes the table only on a run the criterion reads — a judging file's `fixed` run under the primary boot default, its `oracle` run, each `random` seed's. A failure on a reporting file, a variant or a sweep point is recorded with its run, as the pinned spec says.

The table keeps its EDF rows. The first cold smoke showed EDF starving `steam` behind the frame chain on `c3-evening` and on the chain-scaled variants of `c2-p2a` and `c2-p2b` (statement `sensitivity-lines`). The exclusion is safe on the tuning set and on the criterion's runs, not safe everywhere; this is a named limit.

### 9. The second freeze

The procedure file gains the exclusion's scope and a list of changes made after the freeze, separate from its `deviations`; its new SHA-256 is recorded in the harness changelog. The table is rewritten at the same path, `daemon/driver-table/calibrated.yaml`; the first freeze's bytes stay in git at `a1faefc6`, and the tool reproduces them from the earlier procedure. The second freeze takes two steps, as the first did (the 12.5 spec, decision 12): the table committed as the tool wrote it, then frozen after the pair review's appended section, the re-read from the committed files and the daemon's lint shown at both. The second freeze's SHA-256 is the one sub-task 12.3's final pin takes.

### 10. The pair review of the changed table

A dated section is appended to `docs/daemon/calibrated-table-pair-review.md`, after the re-read and before the second freeze and the smoke. Every pair with a changed row among the 35 — the 16 same-mode pairs, the three C2 row-pairs, the 16 C7 pairs — is judged again by the same rules and sources; every pair with both rows byte-identical to before is carried by reference to its judgement. The per-judging-file count (the 12.5 spec, decision 11) is recomputed over all 19 by the second RQ0 gate spec's own reader.

### 11. A pass made impossible by the table's bytes

If fewer than 10 of the 19 judging files can meet g on the changed table's bytes, the full matrix still runs, as pinned (the Phase 12 spec, decision 11). The appended pair review says in plain words that a pass is impossible, and the memo of decision 26 tells 인경민 and 박이안 before the run.

### 12. The contract's sentence

`docs/data-contracts.md` §10 gains the exclusion's sentence beside "scored best", by a §14 changelog entry decided by 인지오, in force as written. Nothing of the format, the schema, the lint or the daemon changes. The second freeze waits on no one.

### 13. The deviation in the second RQ0 gate spec

The re-read is a deviation of `harness/experiments/rq0-second-gate.yaml`. Its statement `the-second-asking` gains the sentence: after the tuning run, the pick's exclusion was widened from the cell's files to every tuning file, on the tuning record's guard and wait readings, and the table re-read from the committed points by the same tool. The statement `deviations` lists it with its cause and its evidence, the harness changelog carries its entry, the diff check reports it as outside the final pin's list, and the report prints it.

### 14. The smoke's first part: the second RQ0 gate spec's run list at seed count 2

A throwaway copy of the second RQ0 gate spec with the changed table's SHA-256 entered and the seed count at 2, on the real simulator and the real daemon with a cold cache: all 129 files, 1,026 runs — 14 on each of the 19 judging files, 14 on each of the 32 reporting files, 4 on each of the 78 variant files.

### 15. The smoke's second part: the coverage runs

Each distinct default configuration of the changed table other than the boot default is held for the whole file on each of the 19 judging files, read for its guards and the wait check alone, no term opened. The coverage runs are not in the gate spec's run list; they are the smoke's second part, with a record of their own. A failure goes to decisions 6 and 7 before the gate run starts. A whole-file hold shows each configuration alone, not the sequences `random` builds.

### 16. The scores stay unopened

The smoke runs through every end stage. The runner's stdout and exit code go to a sealed folder. The readings are made by a script that opens only the guard table, the run times, the memory and the bytes, and the traces through `simulator/tools/wait_check.py`. Once the projection has taken their sizes, `scores.csv`, the grades, the report, its rendering and the sealed folder are deleted, and the record states the deletion. `aggregates.csv` stays; no scored term's value is read from it. No one opens the score-bearing outputs.

### 17. The daemon check

The integration gate's `daemon` part: `daemon/daemon.py` and the harness's mock daemon on the second RQ0 gate spec's whole run list at N = 100, on the changed table, byte for byte (the second RQ0 gate spec, statement `simulator-conformance`).

### 18. What the smoke runs on

The smoke runs the harness source and the worker configuration the gate run uses — 4 light workers and 1 heavy — and a harness change after it reruns the smoke. A machine cause — a killed process, a full disk — is a restart. The projection is taken only from a smoke in which every run finished.

### 19. The 15-second reopen condition

The smoke's two parts list every wait in the 15 s to 30 s band on a judging file's runs, each with its file, task, configuration and kind. If the list is not empty, 인지오 takes the executor-net question to 인경민 before the final pin, with that list, and his answer is recorded in a memo. No net: the gate run proceeds; in its blind reading the pinned condition fires as written, a wait of a kind on the list answered by the recorded answer, a kind not on it taken to him anew. A net needed: the sub-task stops short of the final pin and the phase is re-planned. The pinned spec's text does not change.

### 20. The projection and the two budgets

The upper projection of the 10.4 spec's decision 12, scaled to the second matrix's 13,668 runs, counted cold. The cost is carried when the upper wall projection is at most 80 hours and the upper disk projection is at most the free space measured at the smoke's start.

### 21. What makes room on the disk

Three tiers, each on 인지오's word at the time it is reached, before any reporting line is shed (measured 2026-11-26: 121 GB free, `runs/` 143 GB):

1. before the smoke — everything under `runs/` but the first gate's folder, `runs/rq0-gate`: about 50 GB, each with its record committed;
2. only if the upper disk projection is still over — the first gate's `aggregates.csv`, 73.4 GB;
3. only if still over — the first gate's run directories, about 26 GB, their trace hashes committed in `harness/experiments/rq0-gate/runs.sha256.csv`.

### 22. Shedding

A reporting line is shed only after decision 21's three tiers, in the pinned shed order, stopping at the first point where the run fits. Over on wall time after the deletions: the shed order directly; N never changes. A shed line is entered as `not_run` with the cost evidence at sub-task 12.3's final pin.

### 23. A program defect

The 12.4 spec's decision 22 is carried as written. A fix that touches anything the tuning run's restart stamp covers — `simulator/src`, the daemon, the tuning set's build, the scoring and guard specs, the harness package the tuning tool runs — leads to the tuning run redone in full, then the re-read, the second freeze, the pair review's section and the smoke again. A fix that touches only what the tuning run never executed reruns the smoke alone. Which side a fix falls on is read off the restart stamp's file list.

### 24. Guard exemptions

An exemption is never the response to a failure a configuration causes. At the final pin the exemptions are the C2 pair exemption read from the changed table's bytes (statement `c2-pair-exemption`) and any by-construction case of the `c6-dual` kind.

### 25. The record

A research folder for task 12.6 under `_dev/research/jioh/` holds the smoke's figures, the two parts' readings, the projection and the 15 s to 30 s list. The harness changelog takes one entry for the re-read and the second freeze and one for the cost response. `docs/rq0-run-record.md` gets no entry.

### 26. The memos

One closed memo under `docs/memos/`, in Korean, to 인경민 and 박이안 at the second freeze: the table changed after the freeze and why, its new hash, the changed rows, the identical pairs and the judging files' count as they now stand; to 박이안 — every row's FIFO entry at its schema default with the failure named. A second memo, to 인경민, only if decision 19's list is not empty.

## Invariants

- Nothing between the second freeze and the gate run's blind reading reads a judging-file score under the calibrated table.
- The table is the tool's output, byte for byte; nothing in it is edited by hand.
- A core file's guard reaches the table only through a run the criterion reads.
- Each deletion waits on 인지오's word.

## Open items

- For the next phase: `docs/data-contracts.md` §10 gives the `llm_algo` condition "that algorithm's entry from the same row", and the tuning record shows FIFO starving tasks on the compile, ml-train and transcode cells. The second RQ0 gate applies no non-default entry.
- For sub-task 12.7's session: whether the gate run starts from the smoke's cache.
