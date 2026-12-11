# 13.6 — The tuning run and the freeze

Sub-task 13.6 of 인지오's Phase 13 (`_dev/docs/spec/jioh/phase-13-the-merged-foregrounds-and-the-rq0-gate-asked-again.md`, decision 5), decided on 2026-12-11: the calibrated table (`daemon/driver-table/calibrated.yaml`; `docs/data-contracts.md` §10) tuned again on the rebuilt tuning set by the committed tuning procedure (`_dev/docs/spec/jioh/task-12.4-the-tuning-set-and-the-tuning-procedure.md`, as `_dev/docs/spec/jioh/task-12.6-the-pre-run-smoke-and-the-cost-response.md` widened its out-of-pick rule), its pair review, and its freeze, after the third RQ0 gate spec's first pin (`harness/experiments/rq0-third-gate.yaml`, `fd7f0c8e`).

## Scope

- The procedure file the run executes and what it carries (decisions 1 and 2).
- The wall time the run may take (decision 3).
- The objective and a wake never served (decision 4).
- The boot default failing in the smoke (decision 5).
- The pair review: its pairs, what a judgement rests on, where it is written (decisions 6 to 8).
- A pass made impossible by the table's bytes (decision 9).
- The freeze (decision 10).
- The limits the procedure states (decision 11).
- What precedes the launch, what is held still, a failed run, what is kept (decision 12).
- The documents and the memo, and how the sub-task lands (decisions 13 and 14).
- Sub-task 13.4's traces (decision 15).

Out of scope: the pre-run smoke of the frozen table and the third RQ0 gate spec's final pin (sub-task 13.7); the third RQ0 gate run and its blind reading (sub-task 13.8); the docs sweep (sub-task 13.9).

## Locked decisions

### 1. The procedure is a file of its own

The tuning run executes `harness/experiments/calibrated-table-second-tuning.yaml`, its id `calibrated-table-second-tuning`, with a record folder of its own, `harness/experiments/calibrated-table-second-tuning/`. `harness/experiments/calibrated-table-tuning.yaml` and its folder stay untouched as the second RQ0 gate's record. The table keeps its name, the calibrated table, and its path, `daemon/driver-table/calibrated.yaml`.

### 2. What the new file carries

The `grid`, `reading`, `pick`, `identical_pair` and `table` blocks are carried byte for byte and shown identical to the old file's by a check. The out-of-pick rule's scope — a failed guard or a wait over 30 s on any scored tuning file takes a point out of every row's pick — is written as the rule itself, not as a change after a freeze. The file pins the rebuilt tuning set's manifest, the scoring spec and guard spec 1.5 the third RQ0 gate spec pins, `simulator@1507d5c64b93`, `daemon@5db07b22fe7e`, and the third RQ0 gate spec at its first pin. An assertion the old file makes of the old build is re-established on the corrected build or not made.

### 3. The wall time

The upper wall projection is taken from the smoke (decision 12). At or under 80 hours the run launches with no further decision. Over it, only how the run is executed changes — the worker counts, the heavy threshold — inside the memory the smoke measures. Still over, the run does not launch and the projection goes to 인지오. The grid, the tuning set and the objective are never thinned on cost.

*Amended 2026-12-11: the smoke projected 137 hours at 4 light and 3 heavy workers, heavy at 50 MB, and 106 hours at best within the machine's 16 GB; 인지오 accepted the longer wall for this run, executed at 3 light and 2 heavy workers, heavy at 150 MB.*

### 4. The objective, and a wake never served

The objective is carried unchanged: a scored wake never served enters its latency term as the scorer writes it, at the serving thread's end minus the wake time, a lower bound. The tuning record prints, per picked row and tuning file, each latency term's row count and censored count under the boot default and under the picked point. No rule hangs on the counts. The record's new lines are entered as the new file's deviation, before any tuning run.

### 5. The boot default failing in the smoke

A failed guard of the pinned guard spec, or a wait over 30 s by any of the four readings of `simulator/tools/wait_check.py`, under the boot default on any scored tuning file in the smoke stops the sub-task before the new procedure file is committed, and the reading goes to a decision session. A boot-default wait between 15 s and 30 s stops nothing: it is listed in the smoke's record and goes to 인경민 in the memo of decision 13.

### 6. The pair review's pairs

One judgement per same-mode pair, all 16 — a mode's `background_wanted: true` row against its `false` row — each read on the files that exercise it: its C1 base, its C7 counterpart, and the C2 pair files for `ml-train`, `gaming` and `render`. The cross-mode C2 row-pairs are not judged. A judgement is the sentence test of `_dev/docs/spec/jioh/task-12.5-the-tuning-run-and-the-freeze.md`, decision 9: a pair that fails it is a finding and the row is left as tuned. The review prints, per judging file, whether its own row and its attribute-flipped row compose byte-identical default configurations, and the count, computed by the third RQ0 gate spec's own reader of the table's bytes.

### 7. What a judgement rests on

The new table and the new tuning record; the corrected build's compiled files and the scoring spec; the executor's rules at `simulator@1507d5c64b93`; the references; the audit record of sub-task 13.4 (`_dev/docs/audit/jioh/2026-12-10-rule-b1-judged-again.md`). The prior findings are re-read one by one: a finding that rests on the executor's rules or on a design fact true of the corrected build is cited with what it says; a finding that rests on a measurement of the merged foreground is named as not asserted of the corrected model and carries no judgement. Excluded: the configuration search's points and report; the first and the second RQ0 gates' reports and the second gate's finding after the opening; the old tuning record's quantities.

### 8. Where the review is written

A dated section appended to `docs/daemon/calibrated-table-pair-review.md`, opening with the new table's SHA-256, the rules at `simulator@1507d5c64b93` and the sources of decision 7.

### 9. A pass made impossible by the table's bytes

The table is frozen as the tool wrote it whatever the count of decision 6. If fewer than 10 of the 19 judging files have differing rows, the review says in plain words that a pass is impossible on this table, the memo of decision 13 carries it, and the third RQ0 gate runs its full matrix as pinned.

### 10. The freeze

Two steps. When the run ends, the table is committed at its path as the tool wrote it, with the record and its files; the harness changelog entry states that the table is not yet frozen. The freeze is a second harness changelog entry, after the pair review's section is written: it records the table's SHA-256 and states that from then the table changes only by the route the third RQ0 gate spec's statement `invalid-verdict` names — the 12.6 spec's rule for a row a guard failure forces to change, the same tool re-reading the whole table from the new procedure file's committed record. The freeze waits on the pair review alone. At both steps the re-read from the committed files is shown to reproduce the table's bytes, and the daemon's lint to pass the table.

### 11. The limits the procedure states

Carried as written:

- The tuning set is a second sample of the same 32 designs.
- A row cannot combine a moved queue count or slice growth with a moved slice or boost interval.
- The spacing rule and the schema's ranges are design; no source grounds them.
- A non-default entry can be one that failed a guard on its own row's tuning files; it is left to the RQ3 experiment spec's session, where `llm_algo` first runs.

Restated: each row is tuned alone on its own cell's five files; the objective does not read the third RQ0 gate's gap between `oracle` and `oracle_attribute_flipped`, and no point is scored on the files of the other cell of its mode, where the gate applies it as the flipped row.

In place of the sentence on `random`'s mean: no rule reads the other row of a mode, and among tied points the pick takes the one that moves the fewest values from the boot default, so a mode's two rows can compose one configuration; the third RQ0 gate counts a judging file on such a pair as not meeting g, with K unchanged.

Added: a scored wake never served enters its latency term at the serving thread's end minus the wake time, a lower bound; the value every point is divided by rests on such rows wherever the boot default leaves wakes unserved, and the record prints the counts.

### 12. The launch discipline

Carried whole from the 12.4 spec and the 12.5 spec:

- The smoke, before the procedure's commit: the 160 files once under the boot default through the tool's full pipeline, read for guards, waits and cost alone, their scores unopened (12.4 spec, decision 21). Decision 5's stop and decision 3's projection are read here.
- The procedure's commit: the new file with its SHA-256 in the harness changelog and decision 4's deviation, before any tuning run.
- The rehearsal: the tool end to end on the real simulator and daemon over a scratch copy of the procedure with a few cells and a reduced grid, read for its exit code and for its files existing and validating, no quantity opened, its output discarded; nothing in the procedure changes after it (12.5 spec, decision 6). It also exercises decision 4's record lines.
- The launch from a clean `main`, at a commit the harness changelog names. Until the tool writes the table, nothing the restart stamp covers changes: the harness package, the simulator, the daemon, the tuning set's build, the procedure, the boot default, the machine configuration. Docs and `_dev/` work continue on `main` (12.5 spec, decision 1).
- A failed run: a machine cause leads to a restart that reuses every finished run; anything else on a legal grid point is a program defect — the fix, the moved version string, the moved pin, and the redo of every run the fixed program executes (12.5 spec, decision 2; 12.4 spec, decision 22).
- The traces and records are deleted as the run goes; the record, the points file and the waits file are committed gzipped beside the procedure, with the per-run trace hash list (12.4 spec, decision 24; 12.5 spec, decision 5).

### 13. The documents and the memo

- `harness/CHANGELOG.md`, three entries: the procedure's commit — its SHA-256, the smoke's reading and projection, the deviation, the rehearsal; the run's end — the launch commit, the wall time, restarts, defects, the hashes, the table committed and not yet frozen; the freeze.
- `docs/daemon/calibrated-table-pair-review.md`: decision 8's section.
- `docs/rq0-run-record.md`: one dated entry at the freeze — the procedure's and the table's SHA-256, the run's account, the judging files' count, and that the tuning record names the third RQ0 gate spec's first pin and its SHA-256 (13.5 spec, decision 15).
- `docs/data-contracts.md`: only where §10, §12 or the contract index name the procedure file or the table's SHA-256, by a §14 changelog entry.
- The READMEs under `harness/` and `docs/README.md`, where they list the procedure files and the memo.
- `harness/experiments/rq0-third-gate.yaml` is not touched.
- One final closed memo under `docs/memos/`, in Korean, to 인경민 and 박이안, at the freeze: the table frozen and its hash; the identical pairs and the judging files' count, with decision 9's plain statement if it applies; the pair review's findings; to 인경민 — any picked row whose tuning file holds a wait over 15 s, and decision 5's list; to 박이안 — any entry standing at its schema default because every point of that algorithm failed on the tuning set.

### 14. How the sub-task lands

The code — the procedure schema and the tool accepting the new file's pin on the third RQ0 gate spec while the old file still validates, the tests reading each procedure file against its own gate spec, decision 4's record lines, decision 2's check, and a command for the third RQ0 gate spec's reader of a judging file's two rows — lands in a worktree branch, tested on the harness's hand fixtures only, and is merged to `main`. Nothing on the branch runs a tuning file. On `main` after the merge, in decision 12's order: the smoke, the procedure's commit, the rehearsal, the launch. After the run, separate commits on `main`: the table with its record, not yet frozen; the review's section; the freeze entry with the run record's entry, the documents and the memo. The run's working files — the launch script, the start and stop logs, the smoke's figures — go to a research folder for task 13.6 under `_dev/research/jioh/`.

### 15. Sub-task 13.4's traces

The two readings' traces and caches of sub-task 13.4 were deleted on 인지오's word on 2026-12-10, after that sub-task closed. Its audit record (`_dev/docs/audit/jioh/2026-12-10-rule-b1-judged-again.md`) gains a dated line saying so, and its research folder's README is brought in line, as a docs commit of its own.

## Invariants

- The table is the tool's output, byte for byte; nothing in it is edited by hand.
- The table is tuned once.
- No judging-file score is read.
- Each deletion waits on 인지오's word; the run's kept outcomes under `runs/` stay on disk after the freeze until it is given.
