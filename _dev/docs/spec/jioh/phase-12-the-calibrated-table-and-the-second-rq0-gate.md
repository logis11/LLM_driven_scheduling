# Phase 12 — The calibrated table and the second RQ0 gate

인지오's Phase 12 in `_dev/TODO.md`, re-scoped on 2026-11-21 in place of the same day's spec (`_dev/docs/spec/jioh/phase-12-the-table-rewrite-and-the-second-rq0-run.md`, superseded): the first RQ0 verdict final as run, the calibrated driver table tuned on a tuning set disjoint from the files the gate judges by a procedure committed before any tuning run, and the RQ0 gate re-asked on that table under a criterion pinned before tuning.

## Scope

- The route change recorded, and sub-task 12.1's work withdrawn or kept.
- The second RQ0 gate spec.
- The driver table tuning set and the tuning procedure.
- The tuning run, the calibrated table frozen, and its pair review.
- The pre-run smoke and the cost response.
- The second RQ0 gate run and its verdict.
- The docs the phase changes brought to its end state.

Out of scope: the actual experiment and the RQ1–RQ4 experiment specs; RQ5's measured checks; the naturalistic set; workload redesign; what follows the second verdict; the hold-time plan's step 1, which comes after the second gate run, on its table.

## Locked decisions

### 1. The phase ends on the second verdict

Phase 12 holds the calibrated table and the second RQ0 gate, through the gate's run and verdict. The actual experiment is the next phase, opened only on a pass.

### 2. The route

The first RQ0 verdict stands as run, final: fail, 5 of 19 judging files against K = 10. The configuration search (sub-task 11.4) is read as RQ5's check of the prior table — how far each row sits from the best configuration a search finds (`docs/research-proposal.md`, RQ5). The table is rewritten as the calibrated table (`docs/data-contracts.md` §10), tuned on a tuning set disjoint from the files the gate judges, and the gate is re-asked on it.

### 3. The route change recorded at the phase's start

A dated entry in `docs/rq0-run-record.md` records the route as changed: the first verdict final as run, the configuration search read as RQ5's check of the prior table, the table rewritten as the calibrated table on a disjoint tuning set, the gate re-asked on it under a criterion pinned before tuning. A memo informs 인경민 and 박이안. The other docs that state the earlier route follow in the docs sweep.

### 4. Sub-task 12.1's work

The four commits of 12.1 stay (`215c3943`, `fe24bf53`, `3dceb36f`, `6aac3431`). The driver table format change is withdrawn: the data contracts' changelog entry of 2026-11-21 is marked withdrawn, §10's definition of the prior table and §12's glossary row are restored, the schema's `evidence` list and its lint are reverted, and the unsent memo is removed. The two cap cases — `cap-parks-foreground`, confirmed, and `cap-parks-job`, its first prediction failed — move into the working folder (`_dev/research/jioh/task-12.1-the-table-rewrite/`), kept as exploratory mechanism evidence.

### 5. The tuning set

A new generated set covering all 32 driver-table cells: the `background_wanted: true` cells from the sixteen C1 timelines, the `false` cells from the C7 counterpart recipes, each file on seeds and offsets of its own. No tuning file is a core-set file or one of their variants. Its composition is fixed together with the tuning procedure (`docs/workload/building-plan.md` §4).

### 6. The tuning procedure

The procedure is committed before any tuning run. Every choice it makes — the grid, the objective, the per-row pick, ties, the four entries per row — is stated with a reason that is a reference, the executor's documented rules, the scoring spec or arithmetic, and never a reading of a core-set file. Its grid covers the schema's ranges by a stated rule.

### 7. The calibrated table

The calibrated table is as `docs/data-contracts.md` §10 defines it: tuned per row on the tuning set, all four entries present, `basis: tuned` where the search moved a value, its default the algorithm whose tuned entry scored best. A mode whose two rows tune to byte-identical default configurations keeps the tuned values; both rows state that the attribute showed no effect on that mode on the tuning set, and the lint accepts such a pair on the calibrated table only with that statement. The lint's change lands by a contract changelog entry with 인경민's and 박이안's agreement, only if the case occurs.

### 8. The pair review

A pair review of the calibrated table is written before its freeze, a document of its own beside `docs/daemon/prior-table-pair-review.md`. It carries the same three lists — the 16 same-mode pairs, the three C2 row-pairs as the judging files exercise them, the 16 C7 pairs — as written judgement with no run, any pair stated identical under decision 7 included.

### 9. The second RQ0 gate spec

The second RQ0 gate spec is a file of its own beside the first (`harness/experiments/rq0-gate.yaml`), pinned before any tuning run; its final pin follows the smoke's responses. It carries the first gate's 19 judging files and its criterion: K = 10 of 19, g = 0.5, N = 100 seeds, and `random` as one uniform draw over the 32 driver-table rows. Each of the first gate's reporting lines is carried, redefined or dropped, its reason stated in the second spec.

### 10. Tuned once

The calibrated table is tuned once for this gate: a second fail is not followed by re-tuning, a new procedure or a new tuning set. What a fail leads to is stated in the second gate spec before its run; its content is decided in that spec's session.

### 11. The second gate run

The second RQ0 gate run is the full matrix the first RQ0 run was, run once. Before it, a smoke of the frozen table reads guards and cost alone, its scores unopened; a table change a guard failure forces is made on the guard evidence alone and recorded as made after the freeze. The disk and the wall time are made to fit: the first run was 19,425 runs in 45 h 26 min and took 254.4 GB; 133 GB is free on 2026-11-21. The blind reading comes before the report; the verdict, the record and a memo to the team follow.

### 12. Structure of the phase

12.1 is closed as superseded; the same day's Phase 12 spec and 12.1's spec stay, each marked superseded at its top. Seven sub-tasks:

- **12.2 — the route change.** Decision 3's entry and memo; decision 4.
- **12.3 — the second RQ0 gate spec.** Decisions 9 and 10; its final pin after 12.6's responses.
- **12.4 — the tuning set and the tuning procedure.** Decisions 5 and 6, and decision 7's rule for an identical pair in the procedure.
- **12.5 — the tuning run and the freeze.** The calibrated table tuned and committed, its hash recorded; decision 8's pair review; decision 7's contract change if the case occurs.
- **12.6 — the pre-run smoke and the cost response.** Decision 11's smoke, the disk and the wall time.
- **12.7 — the second RQ0 gate run.** Decision 11's run, the blind reading, the verdict, the record, the memo.
- **12.8 — the docs sweep.** The docs the phase changed, the docs index, the TODO; the Backlog's hold-time item after the second gate run, on its table.

12.2 first; 12.3 and 12.4 in parallel; 12.5 after 12.3's pin and 12.4's procedure; then 12.6; then 12.3's final pin; then 12.7; 12.8 last.

## Invariants

- The first verdict stands as run.
- The second RQ0 gate spec is pinned before any tuning run.
- No tuning run touches a core-set file or one of their variants.
- A defect found in the simulator, the daemon, the driver table or the harness is fixed by 인지오, and its owner is told afterwards; every fix to a program moves its version string (Phase 11 spec, decision 5, carried).
