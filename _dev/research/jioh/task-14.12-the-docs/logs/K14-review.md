# K14 — review

2027-01-01. `docs/README.md` in the working tree, read whole at `77c3b5d8`, against every document it lists. `docs/guidebook/vol-02-related-work.md` was read as the working tree has it.

## Must be mended

1. **Line 64, the memo of 2026-12-20.** "The memo of 2026-12-20 has no such line, and the memo of 2027-01-01 counts it among the open ones." It has the line since `77c3b5d8`, committed after the chunk was written: `docs/memos/2026-12-20-the-process-table-filled.md` line 4, "열림 — 경민이 알려 줄 것 하나: simulator가 process table의 이 form을 읽게 되면 알려 줘요(TL;DR). 담당 인경민." All five memos now say on that line that they are open.
2. **Line 60, `harness/metrics.md`.** "Every number the project reports, fixed on 2026-12-31", with the reading in the list. One reported measure was not fixed then: the reading of the three rule conditions, "added 2027-01-01, exploratory" (`docs/harness/metrics.md` §8, last paragraph; §11, what fixing means; §14, the changelog). `docs/research-claims.md` §4, the five questions, marks it so as well. The index gives an exploratory measure the date of the fixed ones.
3. **Line 18, the path of the writer of the paper.** Its first document is `docs/research-claims.md`, whose line 7 says that its words — a situation, a shape, a level, a work, a label, a condition, a setting, an asking — are those of `harness/metrics.md` §1, the vocabulary. The path puts that document fourth and names neither `terminology.md` nor `background-guide.md`. "A level" and "a kind of measure" stand in the sentence on what counts against the claim (line 21) and are not explained in the document. So the first document is not readable with nothing read before it. The order also parts from `docs/background-guide.md` §8, who builds what and what to read next, which has for the research the proposal, then the claims, with the terminology beside them. The log says the paths follow that section and does not name this difference.

## Smaller

1. Line 27, `related-work.md`: "three older lines". The document does not call them older, and its section 6, learned schedulers, holds LAPS, published in 2026, as the nearest work in form (`asa-arxiv25` in `docs/references.md`).
2. Line 16, the daemon's path: the sections of the data contracts given are §5, §7 and §8. `daemon/README.md` line 3 names six, among them §4, the process table, §9, the trace's `process_end` line, and §11, the invocation, which are the daemon's input and its command line. The harness's path does give §11.
3. Line 14 has the simulator's guide gather "the open memos' asks"; line 64 has it gather those of the first four. The guide's §8.2 is of the four. The fifth memo's ask, the context switch, stands in its §8.3, what the contracts do not decide, and is not given there as a memo's ask.
4. Line 64, "the earlier memos, dated through 2026-12-15, are in `_dev/archive/`": true of the 32 moved. The team memo of 2026-08-26 was deleted on 2026-08-28 (`6cc26125`) and is not there.

## The log

- Three entries no longer hold since `77c3b5d8`: under "Decided", that no line of the 2026-12-20 memo says open; under "Headers not of the form", the same; under "Seen beside", `docs/harness/.gitkeep`, which is removed.
- That the index does not call the archived memos closed is sound, and for more than the one file the log gives: the archived memos of 2026-09-07 (the repeat samples), 2026-09-08, 2026-09-09 and 2026-10-17 still say open on their status lines. Their text is no matter of this chunk.
- The question for 인지오 is real: `CLAUDE.md`, "Docs", asks a status header of every document under `docs/`, and the sub-task's brief says a study volume carries none.

## Checked and found right

- **Completeness, by script.** `git ls-files docs` gives 29 documents beside the index. Each is once in the list and once in the table, in the same order, and nothing else is in either. Every link resolves from `docs/`, and every label in the table equals its target.
- **The status column.** The same as the document's own header for the 26 that carry one; "open" is the memos' own line. The research guidebook's README and two volumes carry none, and 완성 is what that README lists for both.
- **The other lines,** against each document's head and headings. The counts: 32 entries in `dataset/archetypes.yaml`; 25 described and seven named at the head of the dataset guidebook's volume 2; 150 settings in `docs/daemon/combined-rule.md` §7, the knobs and the settings; seven conditions over the three documents of `daemon/`; the 432 files and the 103 processes of the memos. The line on the research guidebook's volume 2 fits its ten chapters as they stand, with nothing of the two-axis map. The licences, `dataset/sources.yaml` and `dataset/meas-releases.yaml` are what the index says.
- **The other five paths.** Each starts at `docs/background-guide.md`, which says it can be read without opening another document and bears that out. Each agrees with that guide's §8. 인경민's is the order of the memo of 2027-01-01 §5, the documents moved and removed. Each section number is given with what it holds, and is right. The contributor recipe is in `docs/references.md`, line 17. No reading time is given.
- **The memos.** What each asks is what its status line and its text ask. Sixteen memos dated 2026-11-13 to 2026-12-15 were moved in `0995846c`, and sixteen dated 2026-09-07 to 2026-10-30 in `91dca994`, all under their names.
- **Earlier documents.** The tag exists. The four records are at the paths given, moved with their text unchanged, and are what the sentence says.
- **Scope and register.** Nothing of 박이안; no story of the direction beyond the sentence that says what the archived records are. Of the chunk's files only `docs/README.md` and the log are changed; `vol-02-related-work.md` and `K10.md` are chunk K10's.

Not yet — three findings must be mended before the chunk is committed.
