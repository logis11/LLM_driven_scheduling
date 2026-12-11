# 13.5 — The third RQ0 gate spec at its first pin

Sub-task 13.5 of 인지오's Phase 13 (`_dev/docs/spec/jioh/phase-13-the-merged-foregrounds-and-the-rq0-gate-asked-again.md`, decision 6), decided on 2026-12-11: the third RQ0 gate spec, a file of its own beside `harness/experiments/rq0-gate.yaml` and `harness/experiments/rq0-second-gate.yaml`, at its first pin — link 1 of `docs/research-claims.md`'s chain read at the attribute level, the mode held and the attribute flipped — and what the daemon, the scoring spec and the guard spec change before that pin.

## Scope

- The compared arm, where it flips, the judging set, the gap, K, and what becomes of `random` (decisions 1 to 6).
- The daemon's new condition, the scoring spec's change and the guard spec's (decisions 7 to 9).
- The limits handed from sub-task 13.4 (decision 10).
- The reporting lines and the run matrix (decision 11).
- What a fail and what a pass lead to (decisions 12 and 13).
- The statement on the third asking (decision 14).
- What is carried from the second RQ0 gate spec (decision 15).
- The documents and the memo, and how the sub-task lands (decisions 16 and 17).

Out of scope: the tuning run and the freeze (sub-task 13.6); the pre-run smoke and the final pin (sub-task 13.7); the third RQ0 gate run and its blind reading (sub-task 13.8); the docs sweep (sub-task 13.9).

## Locked decisions

### 1. The compared arm

The criterion reads link 1 by a new deterministic condition, `oracle_attribute_flipped`, against `oracle`: at a query point it answers the ground truth's mode with `background_wanted` negated. One run per file, no seed.

### 2. Where it flips

At every telemetry set change. The condition's answer is the ground truth's label at the query point with `background_wanted` negated, wherever it is asked. On the four pair files — `c2-p1a`, `c2-p2a`, `c2-p2b`, `c2-p3a` — the first segment, the foreground alone, labelled `background_wanted: true` by the recognition vocabulary's convention for a segment with no sustained background work, runs under the flipped row; the spec states it as a limit, and a reporting line prints, per pair file, whether the two rows of the first segment's mode compose the same configuration on the pinned table, read off the table's bytes.

### 3. The judging set

The 19 judging files are carried by reference: no file leaves or enters the set, and the admission rule is not re-applied. The criterion's `label_pairs` is replaced: a judging file's two rows are its scored segment's row and the same mode's row with the attribute flipped, read off the pinned table. The spec states that `c2-p1a` and `c2-p3a` are read against their own mode's `background_wanted: false` row — `ml-train`'s and `render`'s — and not against the row of the file across their pair, `c2-p1b`'s `indexing` and `c2-p3b`'s `backup`.

### 4. The gap

The gap's formula, g = 0.5 and the no-headroom rule are carried unchanged; the compared value is the single `oracle_attribute_flipped` run's score in place of a seed mean. The spec states as a limit that the gap joins link 1 and link 2: a judging file where the flipped row costs and `oracle` does not improve on `fixed` counts as not meeting g. A reporting line prints, per judging file, the flipped arm's score against `fixed`; it reads no new run.

### 5. K and the identical-rows rule

K = 10 of 19 is carried. The identical-rows rule is carried on decision 3's rows: a judging file whose two rows compose byte-identical default configurations on the pinned table stays in the 19 and counts as not meeting g, whatever its gap. The spec states that K does not shrink with the number of files that can meet. A reporting line prints the count of judging files whose two rows differ and the count among those meeting g.

### 6. `random`

`random` is kept as one reporting line: on the 19 judging files, under the primary boot default, N = 100, read by the second RQ0 gate's criterion word for word — the count of files whose `random`-against-`oracle` gap meets g. The verdict never reads it. The statements `random-reading` and `n-grounding` and the lines "seed standard error" and "`random` beats `oracle`" are carried for that line alone. Every sensitivity line reads the flipped arm. `random`'s rows on the two Layer-1 lines rest on the 19 judging files.

### 7. The daemon's condition

인지오 adds `oracle_attribute_flipped` to `daemon/daemon.py` and to the harness's mock daemon inside 13.5, as the daemon's owner. Where the ground truth carries no `background_wanted`, the condition gives no answer and the run falls back, as `oracle` does. `docs/data-contracts.md` §12's condition row gains the condition, by a §14 changelog entry decided by 인지오, in force as written. No memo goes to 박이안. The first pin pins the daemon's new version string.

### 8. The scoring spec

`c3-workday`'s mailer term reads `app_latency`, the mailer's own wakes, as `c7-mail`'s term does, in place of `input_latency`. The scoring spec lint gains a check: a latency term whose entity has no wake of that kind in the compiled file. The scoring spec's new SHA-256 is pinned at the first pin.

### 9. The guard spec

The guard spec moves to version 1.5, its new SHA-256 pinned at the first pin. `oracle_attribute_flipped` takes every guard `random` takes: `starvation_floor`, `determinism`, `utilisation_sanity`, `tick_count`, `provenance_share`, `config_age` and `validation_matches_provenance`. `c2_pair` does not apply to it. `c6-dual`'s `provenance_share` exemption is extended to it.

### 10. The limits handed from sub-task 13.4

One statement per limit, each with its content, its counts and its record, echoed into the report:

- a replayed serving thread running up to its recorded departure with scored deliveries never served;
- a serving thread's single request run past the running slice in the batch class, rule B1's own case;
- the batch class's other threads of a scored application, off its scored path;
- LOTTERY leaving a non-batch serving thread undrawn until its recorded departure;
- `c2-p1a@seg1-120s` scoring the editor's `input_latency` on 4 keystrokes.

The "input wake count" line is extended: per judging file and latency term, the row count and the censored count under each of `fixed`, `oracle` and `oracle_attribute_flipped`, and the same on the first-segment-length variants. No rule hangs on the line.

### 11. The reporting lines and the run matrix

Carried with their reading rules unchanged, the compared arm `oracle_attribute_flipped`: the boot-default sweep's ten points with the 100 ms point's pre-stated no-reading, the floor band, the g band, the headroom count, the venue factor, the first segment's length, the trace replay, the two chain-scale lines, the two carried-half-width lines, the longest wait with its 15 s reopen condition, the bounding pair, the table's structure, and the five notes.

New lines beside those of decisions 2, 4, 5 and 10:

- "the flipped row beats `oracle`", per judging file;
- a check on the condition, read before the report is opened: in the Layer-1 grades of every `oracle_attribute_flipped` run, every query is mode-correct and attribute-incorrect.

The run matrix: all 51 core files under `fixed`, `oracle` and `oracle_attribute_flipped` (153 runs), `random` at N = 100 on the 19 judging files (1,900), the 78 variants under the three conditions (234), and the sweep's `fixed` reruns (510). The cost response and its shed order are carried as written.

### 12. What a fail leads to

The second RQ0 gate spec's statement `failure-procedure` is carried as written: a fail is final for this gate, no re-tuning, no further gate on these 19 files; link 1 at the attribute level is reported as not shown on this dataset; the actual experiment does not open; what comes after is the team's decision. The statement discloses that the same clause of the second RQ0 gate spec's statement was crossed once, with its ground and the run record's route change entry of 2026-11-29. No reopen clause is written. The read-only configuration search is carried, its search spec written only if the gate fails.

### 13. What a pass leads to

A pass opens the actual experiment as the next phase. The spec states exactly what was shown: link 1 at the attribute level, on this dataset and the frozen table, on the third asking. It is reported with the two earlier fails beside it, the earlier `random` reading's count beside it whatever that count is, and every stated limit and range; those limits are carried into the experiment's record. Nothing else conditions the opening.

### 14. The statement on the third asking

A statement, echoed into the report:

1. the two earlier askings and their verdicts, standing as run: on the prior table, fail, 5 of 19 against K = 10; on the calibrated table, fail, 9 of 19;
2. what was seen before this spec was written: all 19 judging files' results under both tables, on the dataset's merged foreground model; the second gate's tuning run and its points; the class counts of sub-task 13.4's two readings on the corrected model; no score on the corrected model;
3. what is the same: the 19 judging files, K, g, the gap's formula and the no-headroom rule;
4. what differs, each cited to its record: the dataset's foreground model, corrected and blessed (sub-task 13.3); the simulator's stages AI and AJ (sub-task 13.4); `c3-workday`'s mailer term (decision 8); the compared arm; the calibrated table tuned again by the committed tuning procedure;
5. the compared arm was changed from `random` over the 32 rows to the attribute flipped, decided on 2026-11-29 in the Phase 13 spec, after the second verdict was seen; no direction of the change's effect on the count is claimed; the earlier reading is run again on the corrected model as a reporting line that decides nothing. Its ground: the second RQ0 gate spec's statement `judging-set`, that on the four EDF judging files the `random` gap reads "mode recognition, with the attribute's row difference unmeasured", and `docs/research-claims.md`'s form of the claim, "workloads where the correct policy differs and neither behaviour nor declared class settles it";
6. the third verdict is always reported with the first and the second beside it, and a pass is a pass of the third asking, not a replacement of either.

### 15. Carried from the second RQ0 gate spec

- The file is `harness/experiments/rq0-third-gate.yaml`, its experiment id `rq0-third-gate`.
- The first pin, the final pin and what it may touch, the diff check, and the rule of a deviation. The judging files, K, g, the gap's formula, and the `random` line's N and reading never deviate.
- The tuning run's record names the first pin's commit and the spec's SHA-256.
- What decides a pass: 10 or more of the 19 at g = 0.5 under the primary boot default; a range over an axis is a stated limit.
- The re-measurement contingency as the second spec narrowed it, the `invalid` verdict's rule, and the `c2_pair` conditional exemption under `oracle`.
- The `focus` telemetry shape, the primary boot default, the three file lists, the Layer-1 exclusions, the statement `held-out-rows`, and the grounding statements for g and K.

The statements that describe the dataset and the executor — `judging-set`'s sentences, `idle-class-files`, `executor-assumptions`, `simulator-conformance` — are re-read against the corrected build and `simulator@1507d5c64b93`, with no score. A sentence that cannot be re-read without a score is kept as the earlier gate's reading, marked as not asserted of the corrected model. `simulator-conformance` pins `simulator@1507d5c64b93` and adds stages AI and AJ's tests to what shows conformance.

### 16. The documents and the memo

- `docs/data-contracts.md`: §12's condition row (decision 7); §10, §12 and the contract index's driver table row state that the calibrated table ran the second RQ0 gate and, tuned again on the rebuilt tuning set, runs the third RQ0 gate and every reported result; one §14 changelog entry.
- `docs/research-claims.md`: the RQ0 passage gains the third gate's reading.
- `docs/rq0-run-record.md`: one dated entry for the first pin — its commit, the spec's SHA-256 and what differs from the second RQ0 gate spec.
- `docs/harness/metrics.md` and `daemon/README.md`, where they list the conditions and the extended line; `docs/README.md`'s index rows.
- One memo under `docs/memos/`, in Korean, to 인경민 alone, closed: what the third spec carries, what changed, what a pass and what a fail lead to, the stated limits; the simulator pinned at `simulator@1507d5c64b93` and the longest-wait line's reopen condition; the daemon's new condition as a fact.

### 17. How the sub-task lands

The code — the daemon's condition and the mock, the condition's name in the harness's schemas, the guard spec, the scoring spec's term and the lint check, the evaluator and the runner reading the new arm — lands in a worktree branch, tested on the harness's mock fixtures only, the daemon checked byte for byte against the mock on the core files, and is merged to `main`. The first pin is a separate commit on `main` after the merge: the spec file with its harness changelog entry, the documents and the memo with it. The first run of `oracle_attribute_flipped` through the simulator and the scorer on a corrected file is sub-task 13.7's pre-run smoke.

## Invariants

- No score on the corrected model is read before the first pin; nothing in 13.5 scores a corrected file.
- The first and second RQ0 verdicts stand as run.
- An element of the second RQ0 gate spec is carried as it is unless the attribute-level reading forces it to change.

## Open items

- Not verified by a run before the first pin: that the scorer stops on `c3-workday`'s mailer term as the scoring spec stood, read from the code; the per-run time on the corrected files.
