# The brief every editing agent of sub-task 14.12 reads

Repository: `/Users/jiohin/Desktop/future-of-sw/LLM_driven_shceduling`, branch `main`. Read first the spec, `_dev/docs/spec/jioh/task-14.12-the-docs.md`, with its amendments of 2027-01-01, and the work list, `_dev/research/jioh/task-14.12-the-docs/work-list.md`: its section 1 holds 인지오's decisions, section 3 the limits by owning document, section 4 the row of your chunk, section 6 the grounds to carry out of documents that leave.

## What you may change

The files of your chunk, and your log, `_dev/research/jioh/task-14.12-the-docs/logs/<chunk>.md`. Nothing else: not `docs/README.md`, not another chunk's file, no code, nothing under `simulator/`. No git command that changes anything; the main session commits. No build, no test run that writes, and no tool under `dataset/tools/meas/` (one of them rewrites `dataset/archetypes.yaml` whatever its arguments).

## Authority, highest first

1. The code and the data as they stand on `main` — `dataset/`, `daemon/`, `harness/` — for anything they express. `simulator/` is the simulator before EEVDF and is no authority for what the simulator will do; the contracts are.
2. The latest decision record on the matter: the specs `_dev/docs/spec/jioh/task-14.*.md` and `phase-14-the-pivot.md` with their dated amendments, a later one over an earlier; their records under `_dev/research/jioh/task-14.*/`.
3. The survey your row names. It says where to look, not what to write: check a row of it against the code before acting on it.
4. The documents as they stand are no authority.

Where the code contradicts its latest decision, the document describes the code and the mismatch is logged for 인지오.

## How a document is written

- The conventions of the project's `CLAUDE.md`, "Docs": the header `> Status: <status> · Created <date> · Updated 2027-01-01` after the H1, the creation date kept.
- English, in the register of `docs/harness/metrics.md` and `docs/daemon/combined-rule.md`: plain declarative sentences, what is and on what ground. A study guidebook volume is corrected in its own Korean and its own devices, and carries no status header.
- A document states what is. It tells no story of the change of direction and argues against no alternative. A document written again whole keeps none of the earlier text beside the new and says in one sentence that the earlier document is at the tag `docs-before-14.12`, as `docs/harness/metrics.md` line 5 does for its own tag.
- A limit is stated once and in full, in the document that owns its subject (the work list's section 3).
- Every number is read from the code, the data or a cited source. None is made up; where a ground is missing, say so in the log and leave the statement out.
- A source is cited by its id in `docs/references.md`. If a statement needs a source that has no entry, log it for the references chunk and do not mint an id.
- A label, a code or a section number is never written without what it stands for.
- Who does what: 인지오 the dataset, the daemon, the harness and the contracts; 인경민 the simulator. The documents state nothing of 박이안.
- The measures fixed on 2026-12-31 (`docs/harness/metrics.md`) are not changed, and no threshold decides a result.

## The claim, for a sentence that needs it

The claim and the five questions — harm, reading, effect, delegation, time — are worded in the spec's decision 8 and are being written into `docs/research-claims.md` by the main session. Use those words as they stand; point to `docs/research-claims.md` by file, not by a section number.

## Pointers to documents that move, leave or are new in 14.12

- Moved to `_dev/archive/` under the same file name, text unchanged: the memos under `docs/memos/` dated 2026-11-13 to 2026-12-15; `docs/rq0-run-record.md`; `docs/daemon/prior-table-pair-review.md` and `calibrated-table-pair-review.md`; `docs/workload/source-vetting.md`.
- Removed, and at the tag `docs-before-14.12`: `docs/recognition-vocabulary.md`; `docs/daemon/daemon-guide.md`; `docs/workload/scenario-catalog.md`; `docs/workload/coreset-guide.md`; `docs/harness/harness-and-records-guide.md`; the research guidebook's volumes 3, 4, 5 and 6 (`docs/guidebook/vol-03-…` to `vol-06-…`); the dataset guidebook's volumes 1, 3, 4, 7 and 8 (`docs/guidebook/dataset/01-…`, `03-…`, `04-…`, `07-…`, `08-…`).
- Staying: the memos of 2026-12-19, 2026-12-20, 2026-12-29 and 2026-12-31; the research guidebook's volumes 1 and 2; the dataset guidebook's volumes 2 and 6.
- New: `docs/daemon/catalogue-and-ground-truth-conditions.md`, the Linux default, the CachyOS catalogue condition and the ground-truth condition.
- Written again whole by other hands in 14.12, so cite them by file and not by section: `docs/research-claims.md`, `docs/research-proposal.md`, `docs/terminology.md`, `docs/related-work.md`, `docs/background-guide.md`, `docs/workload/building-plan.md` (how the files are composed: the lists, the rule of the shapes, the desktop record, the per-thread streams, and the limits of sub-tasks 14.5 to 14.9), `docs/workload/archetype-plan.md`, `docs/workload/grounding-sources.md`, `docs/simulator/simulator-guide.md`. `docs/data-contracts.md` keeps every section number.

## Your log

One file. Each row of your survey and of the work list that touches your files: applied; not applicable against the code, with the fact; decided otherwise, with the reason. Then: every mismatch between the code and its latest decision; every row you found for another chunk's file; anything 인지오 has to decide. Plain and short.

## Your reply

What was written, what was left and why, the mismatches — in a few lines.
