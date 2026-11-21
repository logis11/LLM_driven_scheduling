# 12.2 — The route change

Sub-task 12.2 of 인지오's Phase 12 (`_dev/docs/spec/jioh/phase-12-the-calibrated-table-and-the-second-rq0-gate.md`, decisions 3 and 4), decided on 2026-11-21: the dated entry in `docs/rq0-run-record.md` recording the route as changed, the memo informing 인경민 and 박이안, and the withdrawal of sub-task 12.1's driver table format change.

## Scope

- The run record's entry: where it sits, what it states the route changed from, its ground, its sentence on RQ5 (decisions 1 to 4).
- The memo to 인경민 and 박이안 (decision 5).
- The withdrawal: the contract changelog entry, the restored contract text, the daemon's schema, lint and tests, the unsent memo, the evidence document, the working folder, the docs index (decisions 6 to 9).
- How the sub-task lands (decision 10).

Out of scope: the other docs that state the earlier route, which follow in the docs sweep (sub-task 12.8); the contract's statement of which table the second RQ0 gate runs on (open item).

## Locked decisions

### 1. Where the entry sits

The entry is a new `### 2026-11-21 — the route change (sub-task 12.2)` under `## The failure procedure` in `docs/rq0-run-record.md`, after the configuration search's entry. Nothing above it is edited; the header's `Updated` date moves.

### 2. What the route is changed from

The entry states the change against three texts, each sentence beside the text it quotes:

- The first RQ0 gate spec's statement `failure-procedure` (`harness/experiments/rq0-gate.yaml`), its third clause — "spread the prior table missed means the table is rewritten": the clause is followed; the form of the rewrite, a table tuned on a tuning set, is one the statement did not name.
- Phase 12's first spec, committed in `308922a7` and removed on 2026-11-21: the form of the rewrite changed, from a prior table written from reasons with nine judging files held out to the calibrated table tuned on a tuning set disjoint from the files the gate judges.
- `docs/data-contracts.md` §10, where the prior table "runs the RQ0 gate": the second RQ0 gate's oracle runs on the calibrated table.

The configuration search's entry of 2026-11-21 stands as written; the reading of decision 4 is added beside it.

The entry carries what the Phase 12 spec's decision 3 lists: the first verdict final as run — fail, 5 of 19 judging files against K = 10 — the configuration search read as RQ5's check of the prior table, the table rewritten as the calibrated table on a disjoint tuning set, the gate re-asked on it under a criterion pinned before tuning.

### 3. The ground

The entry states the ground of the change in one sentence, as two facts beside each other: Phase 12's first spec (`308922a7`, decision 3) stated that all 19 judging files' results under the prior table were seen before the rewrite; the tuning set is disjoint from the core set and its variants, and the tuning procedure is committed before any tuning run.

### 4. The sentence on RQ5 states its reach

The configuration search is read as the third of the three checks `docs/research-proposal.md`'s RQ5 paragraph names — "how far each row sits from the best configuration a search can find for that situation" — on the prior table, for the rows the search's ten files exercise, under the limits the configuration search's entry states. The sentence points at that entry's table, the row's quantity beside the best point's. It states what the reading is not: the first two of RQ5's checks, or a check of the calibrated table. RQ5's measured checks stay outside Phase 12.

### 5. The memo

One new memo under `docs/memos/`, dated 2026-11-21, in Korean, to 인경민 and 박이안, closed: nothing is asked. It carries:

- the route — the first verdict final, the table rewritten as the calibrated table tuned once on a new generated tuning set covering all 32 driver-table cells, disjoint from the core set and its variants, the second RQ0 gate spec pinned before any tuning run on the first gate's 19 judging files and criterion;
- the withdrawal — the data contracts' changelog entry of 2026-11-21 proposed and withdrawn, the schema and the lint as they were before it, the daemon's version string unchanged, no agreement owed;
- to 인경민 — the simulator unchanged;
- to 박이안 — the calibrated table arriving with all four entries per row, the entries `llm_algo` reads;
- the identical-pair case of the Phase 12 spec's decision 7 as a heads-up: both agreements are asked in sub-task 12.5, only if the case occurs.

`docs/memos/2026-11-21-configuration-search-result.md` gets no appended note.

### 6. The contract changelog entry

`docs/data-contracts.md` §14's entry of 2026-11-21 stays in place, its text as written. It opens "Withdrawn 2026-11-21 (jioh 12.2), never in force" and closes with one sentence stating where its parts went: §10's text and §12's glossary row restored, the schema and the lint reverted, the memo it answers removed unsent and readable at `215c3943`, the evidence document moved to the working folder.

### 7. The restore is verbatim

The four passages of `docs/data-contracts.md` that `215c3943` changed — §10's "Files:" line, the prior table's definition, the lint paragraph, §12's glossary row — return byte for byte to their text before that commit. The daemon's schema, its lint, its test file and the daemon README's lint line return to their content before that commit.

### 8. The evidence document

`docs/daemon/prior-from-reasons-evidence.md` moves into `_dev/research/jioh/task-12.1-the-table-rewrite/` as `cap-cases.md`. The two case sections, `cap-parks-foreground` and `cap-parks-job`, and the paragraph stating what a run named in a case is stay byte for byte. The title and the introduction are replaced by a statement of what the file is: exploratory mechanism evidence from the superseded sub-task 12.1, two cases on the cap each predicted before its run, no driver table resting on them, `prior-from-reasons.yaml` not written. The `> Status:` header and the empty `## Freeze` section are removed.

### 9. The unsent memo, the working folder, the docs index

`docs/memos/2026-11-21-the-prior-table-from-reasons.md` is removed. The working folder's README names `cap-cases.md` in place of the evidence document and states that the sub-task is superseded; the folder's other files stay as they are. `docs/README.md` loses its four lines for the evidence document and the unsent memo.

### 10. How it lands

Two commits on `main`. The first is the withdrawal (decisions 6 to 9). The second is the route change — the run record's entry, the memo and its lines in the docs index — and cites the first.

Before the first commit:

- the daemon's schema, lint, test file and README are identical to their content before `215c3943`;
- `docs/data-contracts.md` differs from its content before `215c3943` by §14's entry alone;
- the daemon's lint and tests pass, `prior.yaml` and the three cap-band tables clean;
- the daemon's version string is `daemon@62c71f0d2de0`;
- a search of the repository for `prior-from-reasons` and for the removed memo's name finds only the superseded 12.1 spec, the working folder, §14's withdrawn entry and, after the second commit, the run record's entry.

## Invariants

- The two cap cases' predictions and results are not edited.
- The record is append-only: no earlier entry of `docs/rq0-run-record.md` changes.

## Open items

- `docs/data-contracts.md` §10 and §12's glossary row, as restored, state that the prior table runs the RQ0 gate and do not state that the second RQ0 gate runs on the calibrated table. The contract's restatement, a change to a frozen contract, is left to the session of sub-task 12.3, the second RQ0 gate spec.
