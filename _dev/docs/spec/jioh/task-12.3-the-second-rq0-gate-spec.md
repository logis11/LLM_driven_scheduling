# 12.3 — The second RQ0 gate spec

Sub-task 12.3 of 인지오's Phase 12 (`_dev/docs/spec/jioh/phase-12-the-calibrated-table-and-the-second-rq0-gate.md`, decisions 9 and 10; the open item of `_dev/docs/spec/jioh/task-12.2-the-route-change.md`), decided on 2026-11-21: the second RQ0 gate spec, a file of its own beside `harness/experiments/rq0-gate.yaml`, its first pin before any tuning run and its final pin after sub-task 12.6's responses, and the contract's statement of the second gate's table.

## Scope

- The second spec's file, its first pin, its final pin and what each may hold (decisions 1 to 7).
- What the second gate runs on, what it carries from the first gate, and which reading decides a pass (decisions 8 to 11).
- Each of the first gate's reporting lines, statements and guard exemptions carried, redefined or dropped (decisions 12 to 18).
- What a fail and what an `invalid` verdict lead to (decisions 19 and 20).
- The statement on the second asking (decision 21).
- The data contracts' statement of the second gate's table, and the memo to 인경민 and 박이안 (decisions 22 and 23).

Out of scope: the tuning set and the tuning procedure (sub-task 12.4); the smoke, the cost response's machine-side measures and the rule for a table row a guard failure forces to change (sub-task 12.6); the second gate run and its blind reading (sub-task 12.7); the other docs that state the earlier arrangement of the two tables, which follow in the docs sweep (sub-task 12.8).

## Locked decisions

### 1. The file

The second RQ0 gate spec is `harness/experiments/rq0-second-gate.yaml`, its experiment id `rq0-second-gate`.

### 2. The first pin

The first pin is a complete spec: the judging files, the criterion, N, every reporting line and its reading rule, every statement, and what a fail leads to are closed at it. Its driver table pin carries the path alone, `daemon/driver-table/calibrated.yaml`; the lint accepts the spec and reports it as at its first pin, and the runner refuses to run it. The first pin is the commit on `main` that adds the spec, with a harness changelog entry recording the spec's SHA-256.

### 3. The final pin

The final pin is a second harness changelog entry recording the spec's new SHA-256. It may touch only:

1. the calibrated table's SHA-256;
2. a program's version string, where a defect fix moved it;
3. a guard exemption that guard evidence forces, with its reason;
4. reporting lines shed for cost (decision 5).

### 4. The diff check

A check compares the final spec against the first-pin commit and fails on any change outside decision 3's list.

### 5. What the cost response may change

The cost response may remove a reporting line's runs whole, never part of one, an axis's points together. It never touches the criterion's 1,938 runs — the 19 judging files' `fixed`, `oracle` and 100 `random` runs under the primary boot default — the 32 reporting core files, the carried-half-width lines, N, or a reading rule. A removed line stays in the spec, marked not run, with the cost evidence beside it.

The shed order is fixed at the first pin, the axis covering the fewest judging files first, ties by more runs freed: the chain scale, the first segment's length, the trace replay, the venue factor, the boot-default sweep. Shedding stops at the first point where the run fits.

The statement `n-grounding` loses its sentence letting N change by a harness changelog entry when the cost is unaffordable.

### 6. A deviation

A change outside decision 3's list is a deviation. It is made only before the gate run starts, on evidence that reads no judging-file score under the calibrated table, by a harness changelog entry stating the change, its cause and that evidence. The diff check reports it as outside the list. The spec carries a statement listing every deviation, which the report prints. The judging files, K, g, N and the `random` reading never deviate.

The first spec's header rule — nothing changes after execution begins except by a harness changelog entry made before any run — is replaced by decisions 2 to 6.

### 7. The first pin in the tuning run's record

The spec's header states that the tuning run's record names the first pin's commit and the spec's SHA-256.

### 8. The programs, the scorer and the dataset

The second gate runs on the current programs: `simulator@841dc81131cb`, the scorer reading the oracle's improvement over `fixed` with its sign, the second bless's dataset and its 78 variants, and the daemon as it stands. The spec states that K, g, N, the judging files and the `random` reading are the first gate's, and that the computation differs from the first run's by three corrections, each cited to its entry in `docs/rq0-run-record.md`: the scorer's sign (sub-task 11.1), the fork-slot wait (sub-task 11.2), the re-measurement (sub-task 11.3). It names both figures for the prior table and says which is which: the first verdict, 5 of 19, and the post hoc reading on the corrected programs, 4 of 19, not a verdict.

### 9. What decides a pass

A pass is 10 or more of the 19 judging files at g = 0.5 under the primary boot default, on the pinned table and dataset. The phase's decision reads that reading alone. A range over an axis is a stated limit of the verdict. The one thing that holds a verdict provisional is the re-measurement contingency (decision 14).

### 10. Carried as they are

The three conditions, the `focus` telemetry shape, the primary boot default, the judging, reporting and variant file lists, the Layer-1 exclusions, the `provenance_share` exemption for `c6-dual` under `oracle`, and the statement `held-out-rows`.

### 11. The judging set

The statement `judging-set` carries the set by reference: the 19 files are the first gate's, admitted by its rule as read on 2026-10-09; the rule is not re-applied to the calibrated table; no file leaves or enters the set, whatever the tuned rows are. The sentences of the statement and of the five notes that rest on the dataset and the executor are carried. The sentences that rest on the prior table's rows — the two rows tying on the EDF files, the cap axis inert, none between the two EDF rows — are kept as the first gate's reading on the prior table, marked as not asserted of the calibrated table. The clause making a no-headroom judging file a trigger for the table check is dropped. A judging file with no headroom on every term stays in the set and counts as not meeting g. The spec states that a file whose two rows no longer differ on its term on the calibrated table stays in the 19 and counts as not meeting g.

### 12. The cap band line — dropped

The cap band line is dropped, with the statement `cap-band`, the three `driver_table_alternatives` pins, the four C2 pair guard exemptions for the band's tables, and the sentence of `n-grounding` on the band's cost. Its reason, stated in the second spec: the line reads how far the verdict rests on the unwanted rows' cap as a design value, and on a table tuned per row no row carries a design-value cap.

### 13. The table's structure — a computed line

The statement `prior-table-structure` is redefined as a reporting line whose rule is fixed at the first pin. The evaluator reads the pinned table's bytes and prints the table's number of distinct default configurations and, per judging file, how many of the 32 rows compose the same configuration as the row its scored segment maps to. No score is read. The routing clause — a fail concentrated in the duplicate-heavy class going to the table check first — is dropped.

### 14. The carried-half-width lines and the re-measurement contingency

The two carried-half-width lines are carried. The statement `re-measurement-contingency` is narrowed: it fires only when the count at a bound lands on the other side of K = 10 from the primary's. A judging file crossing g without that is reported as a range over that axis. When it fires, the table is not re-tuned, the files holding the re-measured entry are re-run, and the spec states that the table was tuned on the earlier library.

### 15. The chain-scale lines

Both chain-scale lines are carried. In the statement `sensitivity-lines`, the starvation guard's first cause reads "oracle when the row its segment maps to defaults to EDF" in place of "oracle always".

### 16. The boot-default sweep

All ten points are carried. The 100 ms point keeps its pre-stated no-reading, and the longest-wait line keeps its clause leaving that point out of the reopen condition.

### 17. The lines and statements carried with their reading rules

Carried, their wording changed only where decision 8 changed the programs and the dataset:

- the reporting lines — the floor band, the g band, the headroom count, the seed standard error, the exclusion accuracy, the Layer-1 headline, `random` beats `oracle`, the venue factor, the first segment's length, the trace replay, the input wake count, the longest wait, the bounding pair;
- the statements — `idle-class-files`, `executor-assumptions`, `g-grounding`, `k-grounding`, `n-grounding`, `claim-links`, `random-reading`, `layer1-interval`, `simulator-conformance`.

`random` beats `oracle` gains a reason stating what it flags on a tuned table: a row tuned on the tuning set whose tuning did not transfer to the judging file. `simulator-conformance` pins the fixed simulator and adds its fork-slot unit test and mutant to what shows conformance. Its requirement that the daemon is byte-identical to the harness's mock daemon on the spec's whole run list is shown again on the calibrated table before the run, in sub-task 12.6's smoke.

### 18. The C2 pair guard

The rule of a conditional exemption is written at the first pin: if the two rows a C2 pair exercises compose byte-identical default configurations on the frozen table, the `c2_pair` guard is exempt on that pair's `oracle` runs, its reason that the rows are identical by tuning. The exemption is entered at the final pin from the table's bytes alone. The pair's judging halves stay in the 19.

### 19. What a fail leads to

The statement `failure-procedure` is replaced. A fail is final for this gate: no re-tuning, no further gate on these 19 files; link 1 of `docs/research-claims.md`'s chain is reported as not shown on this dataset; the actual experiment does not open; what comes after is the team's decision.

A read-only configuration search then classifies every failing judging file, on the calibrated table, with the first search's findings definitions: no spread, or spread the calibrated table missed — the tuning not having transferred from the tuning set to that file, reported as a limit of a table tuned on disjoint files. Nothing the search finds is written into a table. Its grid is the committed tuning procedure's grid (sub-task 12.4), named by reference. Its search spec is written only if the gate fails.

### 20. What an `invalid` verdict leads to

A non-exempt guard failure on a run the criterion reads is handled in the blind reading, with the gaps unseen. Its cause is placed. If the cause is a row's configuration, the row is changed by the rule sub-task 12.6 fixes for the smoke, named by reference, the change recorded as made after the freeze, and every run that reads that row re-run. The report is opened only then. The record states that part of the matrix ran twice.

### 21. The statement on the second asking

A new statement, echoed into the report: the gate was asked first on the prior table and failed, 5 of 19 against K = 10; all 19 judging files' results under the prior table were seen before this spec was written; the judging files, K, g, N and the `random` reading are the same; the table is tuned once on a tuning set disjoint from the core set and its variants, by a procedure committed before any tuning run; the three corrections of decision 8 and the post hoc figure of 4 of 19; the second verdict is always reported with the first beside it, and a pass is a pass of the second asking, not a replacement of the first.

### 22. The contract's statement of the second gate's table

`docs/data-contracts.md` §10 reads: the prior table "ran the first RQ0 gate and serves as the baseline of RQ5's fragility check"; the calibrated table "runs the second RQ0 gate and every reported result". §12's glossary row follows. Nothing else of §10 changes — no format, schema, lint or program. The change lands by a §14 changelog entry decided by 인지오, in force as written, citing `docs/memos/2026-11-21-the-route-change.md` as what informed 인경민 and 박이안.

### 23. The memo

One new memo under `docs/memos/` at the first pin, in Korean, to 인경민 and 박이안, closed: nothing is asked. It carries what the second spec carries, what it drops or redefines, what a pass and what a fail lead to; to 인경민 — the simulator pinned at `simulator@841dc81131cb` and the longest-wait line's reopen condition, a judging file's run past 15 s reopening the executor-net question with him; to 박이안 — the `random` reading he confirmed carried unchanged.

## Invariants

- The first verdict stands as run.
- The judging files, K, g, N and the `random` reading are the first gate's and change at no pin and by no deviation.
- The first pin precedes any tuning run.
- The table is tuned once; nothing a search finds is written into a table.
