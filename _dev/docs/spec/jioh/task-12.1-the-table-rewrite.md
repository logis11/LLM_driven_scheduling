# 12.1 — The table rewrite

> Superseded on 2026-11-21 by `_dev/docs/spec/jioh/phase-12-the-calibrated-table-and-the-second-rq0-gate.md`. "The Phase 12 spec" here is the one this spec was written under, committed in `308922a7` and removed on 2026-11-21.

Sub-task 12.1 of 인지오's Phase 12 (the Phase 12 spec of `308922a7`, decisions 1, 2, 3, 8 and 9), decided on 2026-11-21: the prior driver table rewritten from reasons — which knobs a rule may set, what a rule rests on and how it is confirmed, the limit on retries, the value a knob takes where no rule stands, the check on the composed rows, the file, the driver table format's change and the restated definition, the agreement, the pair review, and the freeze.

## Scope

- The method: the knobs, the hold-out, the rules and their confirmations, the retry limit, the fallback, the composed check (decisions 1 to 10).
- The file the rewritten table is (decision 11).
- The contract change: the `evidence` list, the evidence document and the lint, the restated definition, the pair lint's exemption, the agreement (decisions 12 to 16).
- The pair review of the rewritten table (decision 17).
- The freeze (decision 18).

Out of scope: cap-band tables derived from the rewritten table, whose reporting line is the second RQ0 gate spec's (sub-task 12.2); any run on a held-out file.

## Locked decisions

### 1. The knobs a rule may set

The algorithm, the cap and the params are open. A param value enters the table only as the output of a derivation written in the rule: the executor's documented rule and a measured program property the dataset library carries. No value is taken for being the best of several run values. The cap may be null.

### 2. Nothing from a held-out file enters

The held-out files are the Phase 12 spec's decision 3's: the nine judging files the configuration search did not run, their variant files and `c2-p2a-idle`. No rule cites a case on a held-out file, no trace of a held-out file gets a new reading, and no sentence of the rewritten table quotes a measurement from one. A mechanism whose only case is on a held-out file is traced afresh on an allowed file before a rule rests on it.

The allowed core-set files are 72 (the build's ground truth and `dataset/build.variants.manifest.json`): the ten judging files the search ran, their 31 variants, and 31 others — the non-judging C1 bases, `c2-p1b`, `c2-p3b` and the C3 to C7 files outside the judging set.

12.1 hands sub-task 12.2 a list of what was seen on the held-out files beyond the prior table's own results: the five counterfactuals of the degraded-oracle case table (`_dev/research/jioh/task-11.2-the-degraded-oracle/cases.md`: `c1-compile`, `c1-ml-train`, `c2-p3a` twice, `c2-p1a`), the boot-default sweep, the cap band and the `random` seeds.

### 3. Which of the first table's rules are restated

- A rule of `daemon/driver-table/prior.yaml`'s header that rests on a reference and that no case contradicts is carried.
- A value a degraded-oracle case contradicts is restated. The case is the contradiction and the mechanism reading; it is not the restated rule's confirmation.
- A value the header rests on a stated assumption or a design choice — the interactive-only and periodic wanted rows' 0.5 cap, the unwanted rows' 0.05 where no case has tested it, a LOTTERY row's `batch_share` equal to its cap — is treated as a contradicted one.

### 4. A rule is written over a property

A restated rule names a property of the programs in the situation, read from the dataset library or the scoring spec, and every row whose programs have the property takes the rule's value. The header lists each rule's rows and the property that puts them there. A row's value is derivable from the header and the library.

### 5. The scoring spec is a permitted input

A rule may read which terms a situation scores and their weights (`harness/scoring/scoring-spec.yaml`) as the statement of what the situation wants. The step from there to a knob value needs a mechanism; proportionality between a weight and a cap is not assumed.

### 6. A rule's confirmation

A restated rule is confirmed by a counterfactual at its derived value: the programs on the path checked against their references, and the named term moving in the predicted direction past the floor — 1,000 µs for latency-type terms, 0.01 for fraction-type. The confirming run is one whose outcome no existing record holds: on an allowed file the configuration search did not run, or at a configuration off the search's grid (`harness/experiments/rq0-config-search.yaml`). The search's points on the ten files serve for where to look and for trace readings of a mechanism, never as a confirmation.

Every restated rule has at least one confirmation on the current programs and dataset. Where a rule's property covers more than one row with an allowed file, at least one confirmation is on a file of a row other than the one where the mechanism was first read.

### 7. The prediction is committed before its run

A prediction is a commit made before its run. It names the file, the exact configuration run, the term, the direction, the threshold, the programs' version strings and the dataset build. The result is a later commit that names the prediction's commit.

### 8. Two predictions at most

A rule gets at most two predictions, the failed one kept. After a second failure the mechanism is recorded as unexplained, no rule rests on it, and the knob takes the fallback (decision 9). A composed row that fails its check (decision 10) gets one new case; if the recomposed row fails again, its changed knobs take the fallback.

### 9. The fallback

A knob whose restated rule did not stand takes the boot default's value for that knob — MLFQ, the boot params, no cap — and the row states that it makes no claim there.

### 10. The composed check

After the rules are composed into rows, the whole table is run as `oracle` under the `focus` telemetry shape at the primary boot default, once on each of the 72 allowed files, and read against a `fixed` run on the same programs and dataset. The bar, stated before the run: no scored term worse than `fixed` by the floor or more. A guard failure that invalidates the run and that the file's `fixed` run does not have fails the check for the row in force at that time. `c1-idle` and `c7-idle`, which carry no scored term, are read on guards alone. A composed row that is a point of the search's grid on a searched file is read from `harness/experiments/rq0-config-search/points.csv`.

The check sets no bar on the gap. A failing row goes back as a new case with a new reading and prediction (decision 8).

Three rows have no allowed file — `ml-train` / `background_wanted: true`, `office` / `background_wanted: false`, `meeting` / `background_wanted: false`. They stand on their rules alone, and the table says so on those rows.

### 11. The rewritten table is a file of its own

The rewritten table is `daemon/driver-table/prior-from-reasons.yaml`, `role: prior`. `daemon/driver-table/prior.yaml` and the three cap-band tables (`prior-floor-0.2.yaml`, `prior-floor-0.333.yaml`, `prior-floor-0.5.yaml`) stay byte for byte; the first RQ0 gate spec and the configuration search spec pin them as they are.

### 12. The `evidence` list

The driver table format gains an optional `evidence` list at the row and at the entry, parallel to `sources`. A row or an entry resting on a traced mechanism carries it. `basis` keeps its three values.

### 13. The evidence document and the lint

An `evidence` item is a case id that is a heading in one evidence document under `docs/daemon/`, status record. The document holds each case's mechanism, the programs on the path, the prediction and the result, and points at the working folder for the scripts, the run outputs and the hashes. The lint resolves every `evidence` id against the document as it resolves `sources` against `docs/references.md`. The `sources` requirement is unchanged; `evidence` is optional.

### 14. The restated definition

`docs/data-contracts.md` §10's definition reads:

> The **prior table** is written from reasons and is not tuned: every value rests on a reference, the executor's documented rules, or a traced mechanism confirmed by a counterfactual predicted before its run, and no value is taken for scoring best among candidates. Exactly one entry per row, `basis: theory`, one sentence of justification on the row and on the entry; a row or an entry resting on a traced mechanism carries `evidence`. Two files carry the role: `prior.yaml`, written from theory before any measurement, which ran the first RQ0 run and is kept as run; and `prior-from-reasons.yaml`, the prior table in force, which runs the second RQ0 run and serves as the baseline of RQ5's fragility check. `llm_algo` runs on neither.

§10's "Files:" line and §12's glossary row follow it. `docs/research-proposal.md`'s "Two tables" paragraph is restated the same way, in this sub-task or in the docs sweep (sub-task 12.5).

### 15. The pair lint's exemption

Where the evidence leaves a mode's two rows composing to identical default configurations, the rows carry a statement that the attribute has no shown effect for that mode, and the lint accepts the pair only with that statement. The exemption is written into the contract changelog entry only if the case occurs. 12.1 hands sub-task 12.2 the list of exempted modes.

### 16. The agreement

One memo to 인경민 and 박이안 at the start of the sub-task carries the contract change: the `evidence` list, the restated definition with its two files, and the pair lint's exemption as a conditional clause. The contract changelog entry lands as proposed, and the schema and the lint change on `main` under it. The entry is marked in force when both have agreed, verbally to 인지오, dated. The freeze waits on it.

### 17. The pair review

A pair review of `prior-from-reasons.yaml` is written before the freeze, a document of its own beside `docs/daemon/prior-table-pair-review.md`, which stays the record of `prior.yaml`. It carries the same three lists — the 16 same-mode pairs, the three C2 row-pairs as the judging files exercise them, the 16 C7 pairs — as written judgement, with no run. It includes any pair declared identical under decision 15 and the three rows no allowed file exercises.

### 18. The freeze

The freeze is one commit on `main` in which: `prior-from-reasons.yaml` passes the schema and the lint; every `evidence` id resolves and every confirmation in the evidence document has its prediction commit and its result; the composed check has passed; the pair review is in; and the contract changelog entry is in force with both agreements dated. The date, the commit and the file's SHA-256 are recorded in a freeze section of the evidence document. A table change a guard failure forces afterwards (Phase 12 spec, decision 7) is appended there as made after the freeze, with its guard evidence.

## Invariants

- No candidate row is run on a held-out file before the second RQ0 run (Phase 12 spec, decision 3).
- The configuration search's pattern says where to look; it is never the reason written in the table (Phase 12 spec, decision 2).
- The first verdict stands as run; nothing it rested on changes a byte.

## Open items

- Whether an `oracle` run differs between the `focus` and `names` telemetry shapes is not verified; decision 10 reads `focus` alone.
