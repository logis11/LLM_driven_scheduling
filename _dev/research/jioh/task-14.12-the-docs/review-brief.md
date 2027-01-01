# The brief every reviewing agent of sub-task 14.12 reads

Repository: `/Users/jiohin/Desktop/future-of-sw/LLM_driven_shceduling`, branch `main`. You review one chunk an editing agent has finished; you have not seen its work before and you take nothing of its log on trust. Read the editing agents' brief, `_dev/research/jioh/task-14.12-the-docs/chunk-brief.md`, the spec `_dev/docs/spec/jioh/task-14.12-the-docs.md` with its amendments, and the work list `_dev/research/jioh/task-14.12-the-docs/work-list.md` (sections 1, 3, 4 and 6).

You change no file of the chunk. You write one file, `_dev/research/jioh/task-14.12-the-docs/logs/<chunk>-review.md`. No git command that changes anything; no build; no tool under `dataset/tools/meas/`. `git diff docs-before-14.12 -- <file>` and `git show docs-before-14.12:<file>` show what the document was.

Check, in this order:

1. **Against the code and the data.** Every statement of fact in what was written or changed — a count, a name, a path, a command, a field, a rule of what a program does — is checked in `dataset/`, `daemon/`, `harness/` as they stand, or in the decision record it rests on. Count again what can be counted. A quotation of a source is checked against the entry of `docs/references.md` that holds it. Sample nothing where the document is short; where it is long, check every number and every path, and the statements a reader would build on.
2. **Against the brief.** The header; the register; no story of the change of direction and no argument against an alternative; no earlier text kept beside the new in a document written again; a limit stated once and in its owning document; no number without a ground; no id that is not in `docs/references.md`; no label or section number without what it stands for; no pointer to a document at a path it leaves; nothing said of 박이안; no definition of the measures of 2026-12-31 changed; the substance of a frozen contract not changed.
3. **Against the chunk's row and 인지오's decisions** in the work list: what the row asks is there; nothing outside the chunk's files was touched (`git status --short`).
4. **The log.** What it says was decided is sound; a mismatch it reports between the code and a decision is real.

Report each finding with the file and line, what is wrong, and the fact that shows it — the path and line in the code or the record. Sort them: wrong against the code or a source; against the brief; smaller. Do not propose wording. End with one line: pass, or not yet, with the count of findings that must be mended before the chunk is committed.

Your reply to the main session is that last line and the findings that must be mended, in a few lines.
