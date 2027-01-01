# K12 — review of `docs/guidebook/dataset/06-grounding-measurement-verification.md`

2027-01-01. The volume was read whole as it stands, and its removed lines against the tag `docs-before-14.12`. Line numbers are the volume's of today. No tool under `dataset/tools/meas/` was run, no build and no test.

## Wrong against the code or a source

1. **Lines 831, 1330 and 1655: the session's 103 processes have no thread and do no work in any file.** Two of them do: Tracker's miner in a file with the index, `snapd` in a file with the snap refresh. In `dataset/build/shapes-single/none--index--alone.workload.json` the miner, pid 2200 of the session, has one thread; in `none--snap-refresh--train-terminal--alone.workload.json` `snapd`, pid 644, has 112. 984 of the 5,618 files hold one of the two jobs (`dataset/build.index.json`). The owning document states the exception: `docs/data-contracts.md` §4, the process table, "None of the session's 103 processes has a thread in any file, but one that is a job's first process". That the four session entries do no work (line 831, its sentence before) is right.

2. **Lines 1049 and 1648: what the replay of recorded threads does not keep.** Line 1049 says two limits remain, and names as the second only wakes from outside the program. By the code more keeps its recorded time: in an application, every wake between two of its own threads that is not on the path of a keystroke or of a pointer's or driver's event (`dataset/tools/wlc/threads.py:21-23`; the 13.3 changelog's D10, "off a keystroke's chain a delay no longer propagates from one thread to the next"; `docs/workload/measurement-overview.md` §5, "keeps its recorded time, whoever made it"). And for the replayed jobs the sentence does not hold as written: a block ended from outside is a sleep of its recorded length, in six of the eight job entries (`threads.py:946-950`; `docs/workload/building-plan.md` §6.2). The limit in chapter 14, line 1648, repeats the same for every replayed entry.

3. **Line 1644: the stated 95 % covers "about 91–94 %".** The library's scopes give 91–93 % (`office-writer`), about 92 % (`audio-player`), about 94 % (`mail-client`) and about 94–95 % (`image-editor`); `docs/workload/measurement-overview.md` §6 gives 91–95 %. The figure is the earlier text's, kept in a list the log says was read again line by line.

4. **Line 1104: of the ten launch phases, "the streams now used are in `dataset/launch/`".** No file uses any: the volume says so itself at line 858, and `dataset/tools/wlc/compiler.py`, `_launch_stream`, returns nothing for a task that arrives at 0 s, as every application does (`compose.py`, `document`). Two of the nine streams there are also of other releases, `video-editor`'s and `renderer-hidden`'s, as lines 1106 and 1107 say.

5. **Lines 1166 and 1167 are the same line**, the test that regenerates the nine entries of 9.5. It stood once before the chunk (line 1145 at the tag).

## The log

6. **"The comparison of two Chrome builds … The volume had said all agreed."** It had not. The volume at the tag said 59 of 60 values agreed within 1.80 standard deviations and one, `gpu/VizCompositorTh`'s run mean, differed by −16.0 %: the reading of 2026-09-28 (9.5 D93, `web-browser`'s one value that differs between its builds). What the chunk wrote is the library's present scope, read after the wakes were split by origin. So it is an update, and not the correction of an error.

The other corrected error holds: without the Steam client the widest resolved wake ratio is 1.037, `web-browser`'s `Chrome_IOThread`, and the 1.08 was the Steam client's `ThreadPoolForeg`, 1.076 (`measurement-campaign-record.md`, the three sections on the untraced control).

## Against the brief

None beyond the above. No section was written for what the survey says the volume lacks: the desktop record, the recorded threads and the references for a file's contents appear only inside corrected passages, and line 15 says they have no chapter. Nothing is said of 박이안, and the copyright holders are not named. The status header is kept and dated.

## Smaller

7. Line 1059 gives the count of 102 values as what 9.5 D93 found. D93's own count is 60; the 102 is the scope's, after 2026-10-31. The scope names D93 as well, so the numbers are right and the attribution loose.
8. Lines 471 and 545 send the reader to section 2.4 for the ids that left `docs/references.md` and for `chang-chi21`. Section 2.4 no longer names any of them.
9. Line 1017 speaks of four typing entries that replay SWELL-KW; lines 180, 810 and 858 have five. The fifth, `code-editor-build-output`, was not in the sensitivity check, which `measurement-overview.md` §8 says and the volume does not.
10. Line 929, the values whose spread follows the machine: `video-editor`'s driven `kdenlive` run mean, ±5.4 %, is missing. The table lists `python3`'s block per run, ±2.15 %, which the library carries under the class but which meets the tolerance and is not among the ledger's ten (line 939). The listed values come to ten by chance.
11. Line 196 says `ocallahan-atc17` grounds no value. Its entry in `docs/references.md`, as K01 left it, says the cap of 8 on a build's jobs rests on it as a convention.
12. Chapter 14's lines 12 and 18 state one limit twice, how often a combination occurs. `docs/workload/building-plan.md` §9.1 states the two as one.
13. Lines 1508 and 1619 quote or rest on the Backlog of `_dev/TODO.md`, which the main session writes again (decision 19 of the spec). They are to be compared when it is.

## Checked and found right

- **Sources and tags.** 552 tagged objects in the library, 547 `meas-ci` and 5 `swell-icmi14`; the counts in the lists and the rule (25, 5 `convention`, 2, 1; 1 each in the rule); 35 ids by type and by use, 8 + 12 + 15; their dates of entry; 238 entries of `docs/references.md` by section, 235 `verified`, 4 of them in vetting.
- **Campaigns and releases.** 27 campaigns, 26 releases, 776 asset entries, 775 distinct; 65 releases on GitHub, 39 + 1 + 22 + 3; the 40 rows of the table against the list, none missing and none extra; 18 registered streams and the four releases nothing reads; 18 tags in the campaign record's table.
- **Repeats and the stability rule.** 640 values, 544 met, 41, 36, 10, 6 and 3, against `measurement-overview.md` §7 and the ledger's rules as read; 78 values of the typed build, 40 met, recounted in the pooled record; the half-widths in the table of exceptions against the scopes; the machine draws; the five jobs of 14.8 and their two comparisons; the worked value's three rows against its pooled record.
- **The dataset.** 5,618 files, 1.86 TB, 74 s to 22,840 s, median 2,237 s; 896 files with `upgrade`; 151 processes and 303 threads in `code--open`; which entries replay and which compile from tables, 32 in all; the gate, CI's 12 files, the lints and each `--check`.
- **The limits of chapter 14** but for the two above: each against its scope or its owning document.
- **Quotations.** Every English quotation in a changed line was searched by script in the repository's documents, and found. Those of `docs/references.md`, `measurement-overview.md`, `grounding-sources.md`, `dataset/README.md` and `docs/research-claims.md` agree with those documents as they stand now.
- **Pointers.** No document under `docs/`, no README and no code points into the volume by a section number. No pointer to the dataset guidebook's volumes 1, 3, 4, 7 or 8 or to the research guidebook's volumes 3 to 6 is left, in Korean or in English. Every section number the volume names exists; the contents' anchors resolve; the tables' columns are even.
- **Files touched.** Of the changed files in the tree, the volume and the log alone are K12's.

## Not checked

The raw releases were not opened, and the history the chunk left unchanged (chapters 4, 5, 12 and 13) was not read again against its records.

Not yet: 6 findings to mend before the commit — 1 to 5 in the volume, 6 in the log.
