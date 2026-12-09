# 13.4 — Rule B1 judged again on the corrected dataset

Sub-task 13.4 of 인지오's Phase 13 (`_dev/docs/spec/jioh/phase-13-the-merged-foregrounds-and-the-rq0-gate-asked-again.md`, decision 3), decided on 2026-12-08: the executor's two class rules — rule B1, the batch class, and rule B2, the periodic class (`docs/memos/2026-09-09-batch-class-rule-for-the-simulator.md` §3) — judged on the dataset as sub-task 13.3 corrected and blessed it, a change asked of 인경민 by a memo where a problem remains, and the changed rule judged again. *Amended 2026-12-09: 인지오 fixes the simulator within 13.4, and a memo lets 인경민 know what changed and why (decisions 8, 9).*

## Scope

- The test for "a problem remains", for rule B1 and for rule B2 (decisions 1 to 4).
- The evidence: a static reading and whole-file runs on the corrected files, and what is read from them (decisions 5 to 7).
- The memo to 인경민, its proposal, and when the sub-task is done (decisions 8, 9).
- A cause outside the two rules (decision 10).
- The batch class rule memo's own text, and every other statement of the class rules and their grounds (decisions 11, 14).
- Where the verdict is recorded and how the sub-task lands (decisions 12, 13, 15).

Out of scope: any fix to the dataset's model (decision 10); the third RQ0 gate spec (13.5); the tuning run (13.6); the dataset guidebook's account of the merged compile (13.9); any score on the corrected model.

## Locked decisions

### 1. The test for rule B1

The test is the purpose the memo's §5 gives the rule: it "only makes sure the cap protects what the scoring measures (the wake-to-run wait, the frames) and lands on what the row means it for (work that never gives the CPU back)", with what the scoring measures read as today's terms — `input_latency` and `app_latency`, the queue behind a task's own work counted (`docs/harness/metrics.md` §6.12, §6.13). A problem remains where, on a corrected file, a scored wake meets a batch-class thread on its path, so that a `batch_bandwidth_cap` or LOTTERY's `batch_share` stands between that wake and its service. A cap or share that reaches a thread other than the background job's is a problem where that thread's batch-class time is on a scored path, and a stated limit elsewhere.

### 2. The real foregrounds that run long without a voluntary block

GIMP's unsharp-mask filter, Thunderbird's send and Chrome's page load — rule B1's own case in the audit record (`_dev/docs/audit/jioh/2026-11-29-the-foreground-model-audit.md`) — are judged case by case by decision 1. Where a scored wake arrives while the thread is batch class, a problem remains. Where none falls inside the run, it is a stated limit, handed to the third RQ0 gate spec as what the file cannot show.

### 3. One instance suffices

No numeric threshold. Every nonzero count is traced to its cause: the real thread's own long run, queueing behind the background job, or a cause outside the two rules (decision 10). The verdict is "a problem remains" if any instance stands after tracing. An instance the static reading finds at a slice counts at that slice whatever point a file was run under. The extent — counts per file, per slice and per cause — goes into the memo.

### 4. Rule B2, the periodic class, is inside the verdict

The test is the memo's §3: the periodic class "is exactly the set EDF treats as its deadline class, and exactly what the harness calls a chain, so the three definitions coincide". A problem remains where the harness scores a job on a thread the simulator does not hold periodic, and where the simulator holds a thread periodic that is on no scored chain or job. The first step is confirming what EDF does with the call's and the two players' jobs, whose cycle starts the corrected files carry as waits on a `cycle:` channel and not as a `TIMER` (13.3 changelog, D22).

### 5. The evidence is staged

First a static reading, from the compiled files and the published streams, with no run: a scored wake whose recorded time falls inside a recorded run already past one slice. It is a lower bound. Then whole-file runs on the corrected model, by an experiment spec committed before the runs and pinned to the bless and the simulator's commit, read by a diagnostics script committed before the runs. The script's output is fixed to class quantities: each task's CPU and batch-class share, and per scored term the count of wakes that met a batch-class thread on their path. No latency value, no miss count, no P99, and no record or score derived from the traces.

### 6. The files and the configurations

The static reading runs at each of the eight slices of the tuning procedure's grid (`harness/experiments/calibrated-table-tuning.yaml`: 0.5, 1, 2, 5, 10, 20, 50, 100 ms). The whole-file runs: every core file — the 51 base files and the 78 sensitivity variants — under the boot default and under `oracle` with the current calibrated table; every one of the 160 tuning files under the boot default's point and under its row's point. The static reading covers the same files. The five generated sets are not run or read. The verdict is stated as holding at those points; queueing at the grid's points not run is a stated limit, handed to sub-task 13.7 as an open item for the frozen table's points.

### 7. The count is a class quantity

The count of scored wakes that met a batch-class thread on their path is stated as a class quantity read under the phase's invariant, and it is added to the results-seen disclosure in `docs/rq0-run-record.md`.

### 8. The memo to 인경민 carries a proposal

Where a problem remains, a memo from 인지오 to 인경민 states the problem, its extent by cause in summary, and a proposed change with its simulator-side action plan, and points to the record (decision 12). Rule B1 and rule B2 go in the one memo. The proposal is designed in a session of its own after the diagnostics are read, on that evidence and on no score. *Amended 2026-12-09: 인지오 makes the change in the simulator inside 13.4, designed in that session on that evidence and on no score; the memo to 인경민 states what changed and why — the problem, its extent by cause in summary, the change and its grounds — and points to the record (decision 12). Rule B1 and rule B2 go in the one memo.*

### 9. When the sub-task is done

When 인경민's change is in the simulator and the same committed experiment spec and diagnostics script, re-pinned to the new simulator commit as a recorded re-pin, have been run again and read under decision 5: every instance that remains traced to a cause, and either gone or recorded as a stated limit. The other exit: 인경민 does not agree, or 인경민 and 인지오 agree no change is made — the instances are recorded as limits and handed to sub-task 13.5 as what the gate cannot show on those files. *Amended 2026-12-09: the change is 인지오's — done when it is in the simulator and the re-run is read as above; the other exit, 인지오 makes no change, the instances recorded as limits and handed to 13.5.*

### 10. A cause outside the two rules comes back to 인지오

An instance traced to something left in the dataset's model, or to something outside both the dataset and the two rules — the scored terms' definitions, the simulator's executor beyond the two class rules, the daemon, the harness's measurement — is put to 인지오 after the diagnostics have finished over every file. Nothing of that kind is fixed inside 13.4. 인지오 decides: a correction with a re-bless, a re-scope of the phase (Phase 13 spec, decision 1), or a stated limit.

### 11. The batch class rule memo is corrected in place

A third dated `Correction` section in `docs/memos/2026-09-09-batch-class-rule-for-the-simulator.md`, in the form of its corrections of 2026-10-17 and 2026-11-19, lists each statement that no longer holds with its reading on the corrected dataset, from this sub-task's diagnostics: the scored wait as `ready_wait` with cause `wake` (§4, §5); a burst's tail not touching the wake-to-run wait (§4); an editor's keystroke burst of 80–90 ms (§4); the compositor as a `TIMER` task (§4); the download never reaching a slice (§4); and, in the 2026-10-17 correction, "no core file has a compositor" and "the wake-to-run wait is protected as §4 says". It lands in the same commit as the memo of decision 8 and points to it. If the rule changes, it gains a line pointing to where the changed rule is stated once it is in the simulator.

### 12. Where the verdict is recorded

A record under `_dev/docs/audit/jioh/`, in the form of the foreground model audit's: the test, the static reading, the diagnostics, every instance by file, slice and cause, the periodic class, the verdict, and after the change the second reading. The working analyses, scripts and outputs under `_dev/research/jioh/task-13.4-<name>/`. One dated entry in `docs/rq0-run-record.md`, stating the verdict and pointing to the record.

### 13. How the sub-task lands

On `main`. The experiment spec and the diagnostics script are committed on `main` before the runs.

### 14. Every statement of the class rules is brought up to date inside 13.4

Every statement about the class rules and their grounds — who is in which class, what the cap and the share reach, what the scored terms measure against them — normative and descriptive, is brought up to date before the sub-task closes, whether or not a change is agreed. Sub-task 13.9 keeps the account of how the dataset compiles. The editors' burst figure is corrected in 13.4 wherever it is used to argue about the class; the dataset guidebook's own tables are 13.9's.

### 15. The build read

The main checkout's `dataset/build/` is rebuilt from the blessed library before anything is read.

## Invariants

- No score on the corrected model is read.
- The executor sees no process name and no ground truth, and stays identical across every condition (the memo's §1); a proposal keeps that.
- Each deletion waits on 인지오's word: the whole-file runs' traces, kept until the sub-task closes; the 13.3 worktree, removed only after the rebuild of decision 15.

## Open items

- The change's content (decision 8), decided in its own session.
