# 12.7 — The second RQ0 gate run

Sub-task 12.7 of 인지오's Phase 12 (`_dev/docs/spec/jioh/phase-12-the-calibrated-table-and-the-second-rq0-gate.md`, decision 11), decided on 2026-11-27: the full matrix of the second RQ0 gate spec (`harness/experiments/rq0-second-gate.yaml`, at its final pin, SHA-256 `4e68ba0f…`) on the calibrated table (`daemon/driver-table/calibrated.yaml`, SHA-256 `c99e1f67…`), run once from the tunnel with the home machine kept on for three days; its blind reading, its verdict, its record and a memo to the team. It closes the open item of `_dev/docs/spec/jioh/task-12.6-the-pre-run-smoke-and-the-cost-response.md` — whether the gate run starts from the smoke's cache — and carries the first run's spec, `_dev/docs/spec/jioh/task-10.5-the-rq0-run.md`, where this spec says so.

## Scope

- The state the run starts from: the smoke's files on disk, the free space, the harness source against the smoke's (decisions 1 and 10).
- The run: how it is started and kept alive from the tunnel, what runs beside it, an interruption, the three days (decisions 2 to 5).
- The reading: the blind reading, its outcomes, the opening (decisions 6 and 8).
- Where the sub-task ends (decision 7).
- What is carried from the first run's spec (decision 9).
- The start (decision 11).

Out of scope: the read-only configuration search the second RQ0 gate spec's statement `failure-procedure` names on a fail; a rerun a table change forces; the removal of the run's outputs from disk; the docs sweep (sub-task 12.8); the hold-time plan's step 1.

Fixed elsewhere and not reopened: the criterion and what a pass, a fail and an invalid verdict lead to (the second RQ0 gate spec's statements `pass-reading`, `failure-procedure`, `invalid-verdict`); how a failure's cause is placed and what a table change re-runs (the 12.6 spec, decisions 6 to 8); the worker configuration — 4 light workers, 1 heavy, `heavy_mb` 50 (the 12.6 spec, decision 18).

## Locked decisions

### 1. The run is cold

The smoke's cache, `runs/second-gate-smoke.cache`, and the smoke's outputs, `runs/second-gate-smoke`, are deleted whole before the run, on 인지오's word. The smoke's record stays `_dev/research/jioh/task-12.6-the-pre-run-smoke-and-the-cost-response/`. The run does not start with less than 200.0 GB free, the 12.6 record's upper disk projection. The first gate's run directories stay.

### 2. The run is started detached, with a sleep hold of its own

The run is started from the tunnel, detached from every terminal, the tunnel and any Claude session, in a process group of its own, and holds the machine awake itself for its whole life. It is watched by reconnecting through the tunnel and reading its log and the launcher's record. A stop is seen at the next reconnect; a resume is started the same way. The 10.5 spec's "started and watched on the home M1 Pro directly" is restated for this run.

### 3. Beside the run: one watching conversation and docs-only work

From the start to the end of the end stages the machine carries, beside the run, one conversation for watching, in which prose under `docs/` and `_dev/` is edited and committed. Nothing that executes the harness, its suite, the simulator, the daemon or the dataset build; no other project's heavy work. The other sessions on the machine are closed before the start. The memory pressure and the swap in use are recorded at the start, and the run's record states what ran beside the run.

### 4. A resume compares the trees the run executes

The second run's launcher is a copy of the first run's, in a research folder for task 12.7 under `_dev/research/jioh/`; the first run's launcher stays as it ran. A run stopped with no source changed is started again from its own caches, and is the same run. A resume is allowed only when the trees of `harness`, `simulator`, `daemon` and `dataset`, the second RQ0 gate spec's hash, the machine configuration's hash and both program versions equal the first start's; otherwise it is refused. A commit that touches only `docs/` or `_dev/` does not refuse a resume. The kill and the resume are exercised once on the short run before the start, the outputs compared byte for byte with an uninterrupted pass.

### 5. The three days are a hard limit

If the machine must go off before the run has finished, the launcher is stopped deliberately, the stop recorded with its time, the runs finished and its cause, and the run resumes as the same run when the machine is next on, under decision 4. N stays 100 and no reporting line is shed after the start. A rerun the blind reading forces is not started inside the window: it waits on a decision session. The 10.5 spec's "no stop on time" is restated for this run.

### 6. The blind reading is chained to the finish; the opening is on 인지오's word

The blind reading runs as soon as the runner's end stages finish, unattended, and writes its output to the record folder. The report, the runner's verdict line and its exit code stay sealed. The opening is made in a session, on 인지오's word, after he has read the blind reading's output. A reading that is not clear opens nothing: a failure a row's configuration causes goes to the 12.6 spec's decisions 6 and 7; a wait of 15 s to 30 s of a kind 인경민's answer of 2026-11-27 did not cover goes to him anew; anything else goes to a decision session.

### 7. The sub-task ends at the verdict, the record and the memo, on any outcome

On a fail, the run's record and the memo state the read-only configuration search of the statement `failure-procedure` as owed; it goes to the phase that follows, as a sub-task of its own with its own spec session. Nothing of its search spec is written before the opening.

### 8. Three outcomes of the blind reading: clear, answered, not clear

The reading is *answered* when its only findings on the runs the criterion reads are `ready_done` waits of 15 s to 30 s, each listed with its file, run, task, configuration and seconds — read by kind, as the 12.6 spec's decision 19 says, not by file or configuration. An answered reading is opened with the settlement named: `docs/memos/2026-11-27-the-compile-wait-and-the-starvation-net.md`, 인경민's answer, no net. A wait in that band of another kind (`ready_open`, `preempt_done`, `preempt_open`), a wait over 30 s, or a non-exempt guard failure on a run the criterion reads is *not clear*.

### 9. Carried from the first run's spec

The 10.5 spec's decisions, as they read for this run:

- **A failed run stops the run** (decision 10): at the first failed run the run is stopped, automatically, and the stop recorded. A source fix is made by a harness changelog entry; a fix under the harness source reruns the smoke (the 12.6 spec, decision 18), and one that touches what the tuning run's restart stamp covers redoes the tuning run (the 12.6 spec, decision 23). A failure with no source cause resumes under decision 4.
- **The slow-run flag** (decision 11): a run that takes more than 6 times its file's slowest run in the 12.6 smoke is flagged — a reading of time alone — and recorded; it is profiled after the run. The multiple is the 10.5 record's.
- **The report's place and form** (decision 12): `harness/experiments/rq0-second-gate/`, beside the second RQ0 gate spec — `report.json.gz` and `report.md`. The run's operational files go into the research folder for task 12.7.
- **A hash manifest; nothing deleted by 12.7** (decision 13): `harness/experiments/rq0-second-gate/runs.sha256.csv`, every run's trace hash and records hash. The run's outputs stay on disk; their removal is a later decision.
- **The run's record** (decision 14): a dated entry appended to `docs/rq0-run-record.md` — the dates, the machine, the cost, the verdict and the reporting lines, the blind reading's outcome, every stop and start, what ran beside the run, the wall time and the disk against the projection, the paths of the report and the hash manifest.
- **Both links' lines of `docs/research-claims.md`** (decision 15): restated with the second verdict beside the first, which stands as run; outcomes only, in the second RQ0 gate spec's terms, citing the run's record.
- **The re-measurement contingency fired does not hold 12.7 open** (decision 16): the outcome is recorded as provisional, the re-measurement owed.
- **A result memo** (decision 17): one memo to 인경민 and 박이안 under `docs/memos/`, in Korean, written after the run's record, on any outcome.

### 10. A harness change is a change to what a run executes

The 12.6 spec's decision 18, "a harness change after it reruns the smoke", is read as a change to what a run executes: the package `harness/tools/harness/`, as the runner's `harness_version()` hashes it, the entry script `harness/tools/run.py`, and the specs a run reads. Since the smoke's commit `8bd24bd2` the `harness` tree differs by the second RQ0 gate spec's final pin, the bytes the smoke ran; by `harness/CHANGELOG.md`; and by `harness/tools/tests/test_second_gate.py`, the test the final pin's commit `70e462b0` restated. The smoke is not rerun. The run's record states this reading and the one file.

### 11. The run starts on 인지오's word, after a pre-start report

Before the start, the blind reading is run once on the smoke's outputs, guards and waits alone. The pre-start report gives the resume exercise's result, that reading's result, the free space, the commit, and what is running on the machine. 인지오 then gives the deletion's word (decision 1) and the start's word together. The three days begin at the start.

## Invariants

- The report, the runner's verdict line and its exit code are not read before the blind reading is done and 인지오 has read its output.
- Nothing between the start and the opening reads a judging-file score under the calibrated table.
- No pre-run work changes what a run executes (decision 10).
- The matrix is run once; N is 100; no reporting line is shed after the start.
- Each deletion waits on 인지오's word.

## Open items

- Left to the implementation: how the chained blind reading is wired to the launcher's finish; the short run's spec and machine configuration for the resume exercise.
