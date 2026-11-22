# 12.5 — The tuning run and the freeze

Sub-task 12.5 of 인지오's Phase 12 (`_dev/docs/spec/jioh/phase-12-the-calibrated-table-and-the-second-rq0-gate.md`, decisions 7 and 8), decided on 2026-11-22: the tuning run of the committed tuning procedure (`harness/experiments/calibrated-table-tuning.yaml`; `_dev/docs/spec/jioh/task-12.4-the-tuning-set-and-the-tuning-procedure.md`), the calibrated table (`docs/data-contracts.md` §10) committed as the tuning tool wrote it, its pair review, and its freeze after 인경민's and 박이안's agreement to the identical-pair contract change.

## Scope

- The run: what it launches from, what is held still while it runs, what a failed run leads to (decisions 1 and 2).
- The one stop at the reading no rule covered, and the identical-pair case restated (decisions 3 and 4).
- What of the run is committed (decision 5).
- What precedes the launch: the rehearsal, the pre-launch commit and its deviations (decisions 6 and 7).
- The pair review: its document, what a judgement is, what it rests on, the judging files' count (decisions 8 to 11).
- The freeze, the agreement and an objection (decisions 12 to 14).
- What is written for people (decision 15).

Out of scope: the smoke of the frozen table and the cost response (sub-task 12.6); the second RQ0 gate run and where its record lives (sub-task 12.7); the second RQ0 gate spec's final pin (sub-task 12.3).

## Locked decisions

### 1. What the run launches from, and what is held still

The tuning run launches from a clean `main`, at a commit the harness changelog names. From the launch until the tuning tool writes the table, nothing the restart stamp covers changes: the harness package, the simulator, the daemon, the tuning set's build, the procedure, the boot default, the machine configuration. Docs and `_dev/` work continue on `main`.

### 2. A failed run

A failed run's cause is placed first, and there are two classes only. A machine cause — a killed process, a full disk, a restart of the machine — leads to a restart of the tool, which reuses every finished run and reruns the rest. Anything else on a legal grid point is a program defect under the 12.4 spec's decision 22: the fix, the moved version string, the moved pin, and the redo of every run the fixed program executes. A run that never ends is stopped by hand and placed the same way.

### 3. The stop at the reading ruled before the launch

The tool stops at the reading, writing no table, on a mode whose two rows compose byte-identical default configurations in none of the three identical-pair cases (12.4 spec, decision 18, as 인지오 read it in that session). It is the one stop at the reading this tuning set can reach that no rule covers: a failed `determinism` or `utilisation_sanity` guard is a program defect (12.4 spec, decision 22); a row with every point out of the pick cannot occur, the boot default having passed the smoke on all 160 files; a point improving a term whose value under `fixed` is 0 cannot occur, every scored term being lower-is-better. Its rule is fixed here, before the launch, and entered in the procedure as a deviation before any tuning run, its evidence a reading of the tool's code, which reads no quantity.

### 4. `no-gain-past-the-floor`, restated

The case `no-gain-past-the-floor` means: on neither row does the best point beat the boot default by the floor. The three case ids stay; with `no-scored-term` and `the-same-tuned-point` they cover every identical pair, and the stop of decision 3 cannot be reached. The restatement changes the case's sentence in the procedure, the tool's rule with its test, the wording of `docs/data-contracts.md` §10 and its proposed §14 entry, and the memo `docs/memos/2026-11-22-the-identical-pair-statement.md`, which gains a dated correction before the launch.

### 5. What of the run is committed

Committed beside the procedure: the tuning record, the points file and the waits file, gzipped, each hash stated over the uncompressed bytes, and a per-run trace hash list, as the configuration search's and the first gate's `runs.sha256.csv`. The tool gains the step that gathers the hashes before the launch.

### 6. The rehearsal

After the pre-launch changes are committed and before the launch, the tool runs end to end on the real simulator and daemon over a small stand-in: a scratch copy of the procedure with a few cells and a reduced grid. It is read for its exit code and for its files existing and validating; no quantity is opened, and its output is discarded. It is a tuning run by the 12.4 spec's decision 21, so it comes after the deviation's commit, and nothing in the procedure changes after it.

### 7. The pre-launch commit and its deviations

One commit and one harness changelog entry precede the launch. The procedure's `changes.deviations` lists both changes — the restated case (decision 4) and the hash list with the committed copies (decision 5) — each with its cause and its evidence. The entry records the procedure's new SHA-256 and that the rehearsal ran clean. The 160-file smoke is not repeated: the tuning run's first step is the boot default on all 160 files, and a failure there stops the tool before any other point.

### 8. The pair review's document

The pair review is `docs/daemon/calibrated-table-pair-review.md`, status record, the docs index updated in the same commit. It covers the rows' default configurations; the three other entries of a row are not reviewed.

### 9. A judgement

A judgement is the prior table's pair review's sentence test, re-aimed at tuned rows. Per pair: the knobs that differ between the two rows' default configurations, the scored term of each exercising core file those knobs can reach by the executor's rules, and whether the difference runs the way the scoring weights say. A pair that fails it is a finding. The review is a prediction about the core files, written before any of them runs on this table.

### 10. What a judgement rests on

The table, the tuning record, the dataset's designs, the executor's rules, the references, and the prior table's pair review's findings, each cited by number with what it says. The configuration search's points and report (sub-task 11.4) and the first gate's reports are excluded.

### 11. The judging files' count

The review prints, per judging file, whether the two rows of its label pair compose byte-identical default configurations, and the count of such files, computed by the second RQ0 gate spec's own reader of the table's bytes (`harness/experiments/rq0-second-gate.yaml`, statement `judging-set`, the criterion's `label_pairs`). If fewer than 10 of the 19 files can still meet g, the review says in plain words that a pass is impossible on this table. The freeze does not depend on the count.

### 12. The freeze, in two steps

When the run ends, the table is committed at its path, `daemon/driver-table/calibrated.yaml`, as the tool wrote it, with the record and its files; the harness changelog entry states that the table is not yet frozen. The freeze is a second harness changelog entry, after the pair review is written and the agreement is given: it records the table's SHA-256 and states that from then the table changes only by sub-task 12.6's rule for a change a guard failure forces. At both steps the re-read from the committed files is shown to reproduce the table's bytes, and the daemon's lint to pass the table.

### 13. The agreement

The agreement is a yes from each of 인경민 and 박이안, in any channel, verbal included, to the proposal as corrected by decision 4. 인지오 contacts the two directly and states each yes in the working session; it is then recorded in the §14 entry of `docs/data-contracts.md` with each person's name, the date and the channel, and the entry is turned to in force. A yes given before the correction is confirmed against the corrected text. With no answer the freeze waits, with no default and no deadline; the pair review and sub-task 12.6's spec session proceed meanwhile.

### 14. An objection to the field

If either of the two objects to the field, the fallback of the 12.4 spec's decision 20 applies: the tool rewrites the table with the sentence alone, and the history between the two steps of decision 12 shows that difference.

### 15. What is written for people

The harness changelog's two entries carry the run's account: the launch commit, the wall time, restarts, defects, deviations and hashes. One closed memo under `docs/memos/`, in Korean, goes to 인경민 and 박이안 at the freeze: the table frozen and its hash, the identical pairs, the count of decision 11, the pair review's findings; to 인경민 — any picked row whose tuning file holds a wait over 15 s, marked in the tuning record against the second RQ0 gate spec's reopen condition (12.4 spec, decision 25); to 박이안 — the table at its path with four entries per row, and any non-default entry standing at its schema default because every point of that algorithm failed on the tuning set (12.4 spec, decision 16). `docs/rq0-run-record.md` gets no entry.

## Invariants

- The tuning set, the grid, the objective and the pick rules never change once a quantity has been read (12.4 spec, decision 22); the deviation of decisions 3, 4 and 7 precedes every tuning run, the rehearsal included.
- Nothing in the table is edited by hand; a row the pair review judges wrong is a finding and is left as tuned (12.4 spec, decision 23).
- The table is tuned once (Phase 12 spec, decision 10).
- The tuning run does not wait for the agreement; the freeze does.

## Open items

- A pass made impossible by the frozen table's bytes (decision 11): whether the second RQ0 gate's full matrix still runs is decided in sub-task 12.6's and 12.7's sessions, if the case occurs.
