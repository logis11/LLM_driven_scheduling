# Phase 12 — The table rewrite and the second RQ0 run

> Superseded on 2026-11-21 by `_dev/docs/spec/jioh/phase-12-the-calibrated-table-and-the-second-rq0-gate.md`.

인지오's Phase 12 in `_dev/TODO.md`, decided on 2026-11-21: the route the configuration search named (`docs/rq0-run-record.md`, the failure procedure's 2026-11-21 entry) — the prior driver table (`daemon/driver-table/prior.yaml`) rewritten, the second RQ0 gate spec pinned before its run, the second RQ0 run and its verdict (Phase 11 spec, `_dev/docs/spec/jioh/phase-11-rq0-failure-procedure-diagnosis.md`, decision 1). Phase 11 ended with the first verdict final — fail, 5 of 19 judging files against K = 10 — and the route: the table is rewritten, 8 of the search's 10 files at spread the prior table missed.

## Scope

- The prior driver table rewritten: its header's rules restated, every row following from them, the table frozen before the second RQ0 gate spec pins it.
- The driver table format's change and the contract's definition of the prior table restated (`docs/data-contracts.md` §10).
- The second RQ0 gate spec, a file of its own beside the first (`harness/experiments/rq0-gate.yaml`).
- The pre-run smoke and the cost response.
- The second RQ0 run and its verdict.
- The docs the phase changes brought to its end state.

Out of scope: the calibrated table and the driver table tuning set; workload redesign; what follows the second verdict; the hold-time plan's step 1 (Phase 11 spec, decision 10: after the second RQ0 run); the RQ1–RQ4 experiment specs.

## Locked decisions

### 1. The oracle's table is written from reasons

The second RQ0 run's oracle is perfect recognition under a table written from reasons: each row a judgement that stands on its evidence (decision 2). No row takes a configuration for being the best point of the configuration search on a file. A row's algorithm may change where a reason supports it, FIFO included, which the prior table's header names on no row.

Read on 2026-11-21 from the search's points (`harness/experiments/rq0-config-search/points.csv`), every parameter at its boot value: under MLFQ no cap exceeds `fixed` on six of the ten files (`c7-dev`, `c7-video-edit`, `c7-compile`, `c7-photo`, `c7-ml-train`, `c7-render`), and FIFO is the best such point on eight of the ten, at a cap that differs by file.

### 2. What a rule may rest on

A restated rule rests on references (`docs/references.md`), the executor's documented rules, and mechanisms shown as the degraded-oracle sub-task showed its cases (11.2, `_dev/research/jioh/task-11.2-the-degraded-oracle/cases.md`): the programs on the path checked against their references, and a counterfactual predicted before its run. Where the degraded-oracle case table holds no case for a rule, a new trace reading is done first. The configuration search's pattern says where to look; it is never the reason written in the table.

### 3. The held-out files

The nine judging files the configuration search did not run are held out: `c2-p1a`, `c2-p2a`, `c2-p2b`, `c2-p3a`, `c1-compile`, `c1-ml-train`, `c7-browsing`, `c7-office`, `c7-meeting`. With them, the files that are one of the nine rebuilt: their variant files and `c2-p2a-idle`. No candidate row is run on a held-out file before the second RQ0 run.

Rules are traced and confirmed on the ten judging files the search ran — `c7-transcode`, `c7-gaming`, `c1-transcode`, `c7-dev`, `c7-video-edit`, `c7-compile`, `c1-render`, `c7-photo`, `c7-ml-train`, `c7-render` — and on the files outside the held-out group, the pair halves `c2-p1b` and `c2-p3b` and the C1 bases among them.

The criterion reads all 19 judging files. The second RQ0 gate spec prints the count on the ten and the count on the nine as two lines, and states that all 19 judging files' results under the prior table were seen before the rewrite.

### 4. The criterion is carried unchanged

The second RQ0 gate spec carries the first's criterion: K = 10 of 19, g = 0.5, N = 100 seeds, the same 19 judging files, and `random` as one uniform draw over the 32 driver-table rows.

### 5. The prior table is rewritten once

The second verdict is final for a table written from reasons: a fail is not followed by another rewrite of the prior table. The second RQ0 gate spec states, before its run, what a fail leads to; that statement's content is decided in the gate spec sub-task's session.

### 6. The second run is the full matrix

The second RQ0 run is the full matrix the first was. Every reporting line whose reason still holds on the rewritten table is carried; a line whose premise the rewrite removes is redefined or dropped in the gate spec sub-task's session, its reason stated in the second spec. The disk and the wall time are made to fit by a sub-task before the run: the first run was 19,425 runs in 45 h 26 min and took 254.4 GB; 139 GB is free on 2026-11-21.

### 7. The freeze comes before the smoke

The rewritten table is committed and its hash recorded before any run touches a held-out file. The pre-run smoke runs the frozen table on all files and, on the held-out files, reads guards and cost alone, their scores unopened. A table change a guard failure forces is made on the guard evidence alone and recorded as made after the freeze. The smoke's size and its response to a failure are decided in its sub-task's session.

### 8. The format gains a mark for a traced mechanism

The driver table format (`docs/data-contracts.md` §10, frozen 2026-09-07) gains one way for an entry to state that it rests on a traced mechanism and to point at its evidence; `role: prior` and one entry per row are unchanged. The contract's definition of the prior table, "written from theory before any measurement", is restated. Both land by a contract changelog entry with 인경민's and 박이안's agreement (the freeze rule, `docs/data-contracts.md` §13). The mark's name and what the lint requires of it are decided in the rewrite sub-task's session.

### 9. Structure of the phase

Five sub-tasks:

- **12.1 — the table rewrite.** The header's rules restated on decision 2's evidence, traced within decision 3's boundary; every row from the restated rules; decision 8's format change and restated definition, agreed; the table frozen, its hash recorded.
- **12.2 — the second RQ0 gate spec.** A file of its own; decision 4's criterion; each reporting line carried, redefined or dropped with its reason (decision 6); decision 3's two count lines and its sentence; what a fail leads to (decision 5); the table, the programs and the dataset pinned.
- **12.3 — the pre-run smoke and the cost response.** Decision 7's smoke; the disk and the wall time made to fit; the pinned programs shown conformant on the versions the second spec names.
- **12.4 — the second RQ0 run.** Run once; the blind reading before the report; the verdict, the record, a memo to the team.
- **12.5 — the docs sweep.** The docs the phase changed, the docs index, the TODO.

12.1 first; 12.2 after the freeze; 12.3 after 12.2, the spec's final pin after 12.3's responses; then 12.4; 12.5 last. Nothing runs in parallel.

The phase closes when the second verdict is recorded and the docs are swept. What follows a pass or a fail is the next phase.

## Invariants

- The first verdict stands as run (Phase 11 spec, decision 2).
- The second RQ0 gate spec is pinned before its run; anything the smoke changes lands by a harness changelog entry before the run.
- No candidate row is run on a held-out file before the second RQ0 run.
- A defect found in the simulator, the daemon, the driver table or the harness is fixed by 인지오, and its owner is told afterwards; every fix to a program moves its version string (Phase 11 spec, decision 5, carried).
