# 14.13 — The end check on the mock simulator

Sub-task 14.13 of 인지오's Phase 14 (`_dev/docs/spec/jioh/phase-14-the-pivot.md`, decision 12), decided on 2027-01-01: the end check divided in two, and its first part — what does not rest on the simulator's values — run on the harness's mock simulator, with the files both parts run drawn once. It renumbers the sub-tasks after it (decision 2) and hands the second part on (decision 22).

Read for these decisions, on 2027-01-01:

- The tracker's entry of 14.13 and the Phase 14 spec; `docs/harness/metrics.md` §6, §7.5, §10 and §11; `docs/daemon/combined-rule.md` §7 and §10; `docs/daemon/llm-conditions.md` §7 and §8; `docs/research-claims.md` §5 and §6; `docs/research-proposal.md` §8; `docs/memos/2026-12-31-the-files-end.md` §3 and `docs/memos/2027-01-01-the-docs-after-the-pivot.md` §1 and §7; `harness/tools/tests/mocks/README.md`; `dataset/README.md` and `.github/workflows/dataset.yml`.
- The code: `harness/tools/harness/runner.py`, its run of a condition written in one step and its lock on the store of answers; `daemon/tools/conditions/llm.py`, the store of answers and the request to the API; `daemon/daemon.py`, where it loads the workload file.
- The remote: no branch holds an EEVDF simulator. The simulator on `main` is the CFS weights of 2026-12-15, and 인경민's one remote branch, `exp/cfs-weights`, ends on that day.
- `dataset/build.index.json`, counted: 2,809 situations in eleven shapes, the smallest of 6; eight applications in front, evenly in each of the six shapes with one; twenty job entries, fourteen waited for and six that can be put off.
- A draw of three situations a shape with no condition, made 20,000 times: every application in 46 % of the draws, every job entry in 0.6 %, 3.3 job entries left out on average, both in 0.3 %.
- Runs made for it on the mock simulator, kept nowhere, no model asked: `writer--build-terminal--open` (1,421 s) built and run under the Linux default with its two solo runs in 48 s; the same file under `llm_nice` with the tests' hand-written answerer, one asking, 4 questions, 217 s in all.
- One step of the daemon under the combined rule on three built files: 2.4 s and 2.9 GB of memory on a file of 252 MB, 9.7 s and 4.4 GB on one of 1.0 GB, 94.6 s on one of 3.1 GB. Nearly all of a file is its `events`; its `processes` are 40 kB in the first.
- A row of the store of answers on a snapshot of 129 processes: about 31 kB, the prompt in it.
- Two sources, read by a subagent in the copies their authors host (decision 6).
- The prices of the three models, from the table of 2026-12-10 the Claude API skill carries; a look at the live documentation was refused. Estimates made from them, each an estimate: the run of decision 8 about $115, the measurement of decision 11 about $26.

## Scope

- The end check divided, and the sub-tasks' numbers (decisions 1 and 2).
- The files drawn, for 14.13 and 14.14 alike (decisions 3 to 7).
- The run's settings (decisions 8 to 11).
- What the run may change (decisions 12 and 13).
- What is done before the first run (decisions 14 to 18).
- The whole build compiled on Linux (decision 19).
- What ends 14.13, what it records and what it hands on (decisions 20 to 23).

Out of scope: the harness joined to the EEVDF simulator and everything that rests on its values (sub-task 14.14, decision 22); the simulator compared with real Linux (sub-task 14.15); the main experiment, its model or models and its effort (outside Phase 14).

## Locked decisions

### 1. The end check is divided in two

인경민's EEVDF simulator is not on the remote. The end check is divided by whether a thing rests on the simulator's values: what does not is done first, on the harness's mock simulator (`harness/tools/tests/mocks/`), no value of which is a result; what does waits for the EEVDF simulator.

### 2. The sub-task is two, and the numbers after it move

14.13 is the end check on the mock simulator. 14.14 is the end check on the EEVDF simulator. The simulator compared with real Linux, 14.14 until now, is 14.15. The Phase 14 spec and the tracker carry a line of the renumbering, as for the renumbering of 2026-12-20, and the documents that name the numbers are brought to the new ones. This spec is of 14.13; 14.14 is grilled when the EEVDF simulator arrives.

### 3. The files are drawn once, before any condition is run

One draw serves 14.13 and 14.14: both run the same files.

### 4. Three situations of each shape, both files of each

Three situations are drawn of each of the eleven shapes, and both files of a drawn situation are run, the one with nothing else open and the one with every other application open behind: 33 situations, 66 files. Three is design; the Phase 14 spec says "a few".

### 5. Every application in front and every job entry is in the draw

Draws are made in order, each of three situations a shape taken evenly among the shape's situations. The first draw in which each of the eight applications in front and each of the twenty job entries appears at least once is the draw. It is not a simple random sample: it leans to variety, and the estimate of cost made from its files carries that.

### 6. The rule of decision 5 is cited, as a minimum

The rule is the criterion Ammann and Offutt define as each-choice-used — "each choice should be used at least once" ("Using Formal Methods To Derive Test Frames in Category-Partition Testing", COMPASS '94, §4) — and Grindal, Offutt and Andler state over values as each-used, or 1-wise, coverage: "every interesting value of every parameter is included in at least one test case" ("Combination testing strategies: a survey", Software Testing, Verification and Reliability 15(3), 2005, §3.1). Both are entered in `docs/references.md` by its id-minting rule, as `ammann-compass94` and `grindal-stvr05`, each status saying that the copy its authors host was read, that the page numbers are that copy's, and that the publisher's typeset version was not read; for the first, Crossref gives pages 69–79 and its author's page 69–80.

The rule is described as a minimum and no more: every value appears at least once. Nothing is said of combinations of an application and a job, nor that the draw is enough. The definition in Ammann and Offutt's textbook was not read in a primary text and is not cited.

### 7. The seed comes from the committed index

The seed of a draw is made from the SHA-256 of `dataset/build.index.json` as committed, the words "end check" and the number of the attempt, 0 the first. The script that draws, the list of the files and the number of the attempt taken are committed in one commit before any condition is run on the files.

Stated with the draw: before it, one file, `writer--build-terminal--open`, was run on the mock simulator with no model asked (above).

### 8. Three models, each asked twice, at the effort `medium`

The run asks Claude Haiku 5.5, Claude Sonnet 5.6 and Claude Opus 5.6, the three the wording was tried on, each twice, at the effort `medium`, the effort the wording was fixed at (`docs/daemon/llm-conditions.md` §8). Two is design: the least at which the store keeps two askings of one question apart. The ten askings of `docs/harness/metrics.md` §6 are made in 14.14. The effort of the main experiment is not decided here.

### 9. The combined rule is run at all 150 settings

How many of a file's 150 schedules differ is recorded for each file, and handed to 14.14.

### 10. No program is started twice

The run is made with the runner's `repeat` off. It is on in 14.14.

### 11. One question is in flight at a time, and the time under several is measured apart

The run of the 66 files sends one request at a time. Whether the time an answer takes changes when several requests are in flight is measured apart, in a store of its own: the same 100 questions asked of each model with one, four and sixteen requests in flight. A level the API's rate limit refuses is recorded as that. The 100 and the three levels are design. How many requests are in flight in the main experiment is decided later, from this measurement.

### 12. The run is the first on the dataset, and after it only a program's fault is corrected

The run on the mock simulator is the first run of a condition through a simulator on the dataset. With it the correction `docs/daemon/combined-rule.md` §10 leaves open, how a fact is read from a line of the snapshot, is closed. The wording, the rules, the measures and the claim stay as fixed. A fault in a program is entered in the Corrections section of the document that owns it, with its date, its reason and what showed it, and the runs it touches are made again. What the run shows, the three models' reading among it, is recorded as seen before the main experiment (`docs/research-claims.md` §5).

### 13. The end check's values of a model are no ground for choosing the main experiment's model

The reading and the effect the end check shows of each model are not what the model or models of the main experiment are chosen on. What they are chosen on is the main experiment's spec to decide.

### 14. The daemon reads the part of the workload file it needs

Changed before the first run. The schedule and the record it writes are equal, byte for byte, to those before the change, held on the drawn files. The daemon's version changes with it.

### 15. The store of answers is read by question and locked by question

Changed before the first run. A step of the daemon reads the answers of its own questions and not the whole store, and the lock is held on one question and not on the store. A question is still asked once. The key and what an answer holds are unchanged. The sentence of `docs/data-contracts.md` §11 on the store's form is changed, with its changelog entry.

### 16. The report gives apart the situations whose jobs give way of their own

For each of the four shapes of the claim, the shape's number is given also for the situations in which every job that can be put off is the index or the scheduled backup — 363 of the 1,321 (`docs/research-claims.md` §6) — and for the rest. The number of the whole shape is unchanged. The table is added before the first run, with its date, and marked exploratory as `docs/harness/metrics.md` §11 has it.

### 17. The sentence on two runs of the same entries is brought to the code

`docs/harness/metrics.md` §6 says of the conditions written in one step, and not of every condition, that two runs whose schedules hold the same entries are one run of the simulator; the sentence carries its date. The runner is unchanged. How many of the LLM runs end on the same trace is counted from the hashes the runs keep, and handed to 14.14, where it is decided whether the loop runs a schedule once.

### 18. What 14.12 decided and handed here is done

The reading is coded for the three rule conditions, their schedules set against the labels as `docs/harness/metrics.md` §8 has it in its addition of 2027-01-01. The home machine's `harness/runner.yaml` is made again from `harness/runner.example.yaml`.

### 19. The whole build is compiled once on Linux

All 5,618 files are compiled again on Ubuntu under Python 3.12, by a CI workflow started by hand, and held against the committed manifest. `dataset/README.md` records the run, the versions of the system and of Python, and that every file was equal or which were not. The manifest's bytes are unchanged.

### 20. 14.13 ends when every drawn file has its values

Each of the 66 files has its values under every run. A file that fails is brought to its cause:

- a fault in a program of the experiment — the daemon, the harness, a tool of the dataset — is corrected as decision 12 has it, and the runs it touches are made again;
- a fault in the mock simulator is corrected in the mock, a test fixture with no Corrections section;
- a file of the dataset that is wrong is corrected in the dataset, and the manifest made again.

One failure is handed to 14.14 with its reason and not repaired: one that comes of the mock's scheduling not being EEVDF, judged by what `harness/tools/tests/mocks/README.md` lists as left out — lag and eligibility, virtual deadlines, preemption between `normal` threads at a wake.

The list of the files is not drawn again when the dataset is corrected.

### 21. What 14.13 records

A README in the sub-task's folder under `_dev/research/jioh/` holds: the questions a file asks; each model's tokens and the time its answers took; how many of the 150 schedules differ; how many LLM runs end on the same trace; the machine time a file takes; the measurement of decision 11; the compile of decision 19; the faults found and what was done with each. `docs/research-claims.md` §5 gains a row of what was seen.

### 22. What 14.14 takes over

- the harness joined to the EEVDF simulator, and where its trace differs from the mock's six readings (`docs/memos/2026-12-31-the-files-end.md` §3);
- the size of a trace;
- whether the combined rule's 150 settings and all 5,618 files can be run;
- the ten askings, and how many times the LLM is asked in the main experiment;
- the run of a part of the files with the operations' periods changed;
- `repeat` on;
- whether the loop of an LLM condition runs a schedule once.

14.14 runs the files 14.13 drew.

### 23. 인경민 is told by memo at the end

The store's form is a frozen contract's, and its change is told by memo (`docs/data-contracts.md` §13). The memo holds: the change of the store; the renumbering; the list of the 66 files 14.14 runs on his simulator; and what is still asked — how the EEVDF simulator charges a context switch, the thirteen points the contracts do not decide (`docs/simulator/simulator-guide.md` §8.3), and `duration_us`.

## Invariants

- No value of the mock simulator is a result.
- A run that asks a model is started after 인지오 approves it, on the estimate of its cost at that moment.
