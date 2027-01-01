# K04 review — `docs/workload/building-plan.md`

Reviewed 2027-01-01 against `dataset/` as it stands. Line numbers are of the document in the working tree. Nothing was built and no file of the chunk was changed.

## Findings

### Wrong against the code or a source — to be mended

1. **Line 80, the first row of the pairs left out: the words do not give the 42.** The row names "a typed job with itself or with its other start, a mechanism's job with itself". Asked of the composer, those are 40 pairs: 32 of the typed starts, 8 of the mechanisms' starts. The other two are the export with itself and "Back Up Now" with itself, which are started by a button (`dataset/lists.yaml`, `export`, `backup-now`) and are neither. The count is right, and the total 313 with it.

2. **Line 178, "VS Code replays one recording of itself with a build printing there".** The code draws one repeat for each of two phases, typed into and not typed into, and changes from one to the other where the user's typing stops or goes on (`dataset/tools/wlc/threads.py`, `_print_slices`; the same in `dataset/archetypes.yaml`, `code-editor-build-output`: "Where the focus leaves and returns, the other recording is entered at the time passed since the build's start"). It happens in 7 situations: VS Code in front, the build typed in it first, and a second start of the user's in another window. In `code--build-editor--train-terminal` the second start is at 720 s, and the recordings last 1,391 to 1,620 s from one second before the build.

### Against the brief — to be mended

3. **Numbers with no word of where they are read.** Each is right, but the document names no file or source for it:
   - lines 246 and 247, 0.18 to 1.27 %, 0.9 %, 0.7 % and none: `_dev/research/jioh/task-14.5-to-14.8-the-datasets-material/README.md` lines 170 to 176;
   - line 278, the training's and the package lists' ranges, ±0.28 % and ±4.04 %: `dataset/archetypes.yaml` lines 1482, 1702 and 2364;
   - line 301, 2.67 %: not in the library at all; `_dev/docs/spec/jioh/task-14.5-to-14.8-the-datasets-material.md` line 190, and sub-task 9.11's changelog, D20, read over repeats 1 to 9.

### Smaller

4. Line 278: the training's range is of the six repeats the carried total comes from. The library holds the same total over 107 later repeats, 1,344.8 to 1,487.6 s, mean 1,413.843 s ±0.34 % (`dataset/archetypes.yaml`, `cpu-batch`, `stats`). "How far one run of a job lies from another is known" leaves the larger sample and the higher maximum out.
5. Line 64: `table_carries` is said of a job's entry. No job's entry has it; the four that do are applications (`dataset/lists.yaml` lines 54, 62, 85, 93), and every job's `compared` is `confirmed`. Section 2.1, on the applications, does not say that they carry the comparison.
6. Line 86: "Each mechanism's lines in its source are in `dataset/shapes.yaml`, under `apart`". Not so for the row above it, the index as the second job: it is under `first_only`, with no lines. Its lines are in `docs/references.md`, `tracker-miners`.
7. Lines 80 and 84: a pair kept out on two grounds is counted once, in the first row, and the table does not say so. The index with itself is among the 42, so "the index as the second job" is 20 pairs and the row says 19; 22 of the 42 are kept out by a lock or by Déjà Dup's one process as well.
8. Line 163, "Every other start: nothing but the session": for the export, Kdenlive is open from 0 s, as line 75 says.

## The three things asked

- **The counts of situations.** All counted again from `dataset/build.index.json`, and all right: 2,809 and 5,618; the eleven shapes; 1,321; 334 (157) for each application in front; 1,462 (504); 1,152 (360), VS Code in front 144 (45); 288 (88), in front 36 (11); 2,801; 2,628 (1,273); 173 (167); 8; 2,362 (989); 34 (34); 366 (363), by shape 320, 19, 16, 8, and 96 with one of the two; 310 (81); 328 (318); 448 (436); 25 with no process in focus. From the composer: 20 starts, 14 and 6; 7 inside an application; 313 of 400 pairs.
- **±0.28 % and ±4.04 %.** The document is right and the 14.9 spec's decision 14 is not. The library writes them as "39.435 s (+-0.28 %), 39.10-40.07 s over the repeats" and "1,389.885 s +-4.04 % over 6 repeats (1,293.8-1,455.8 s)". Computed again from the six totals in `_dev/research/jioh/task-9.10-scenarios-timelines/campaign/mnist/results/results.md` line 18: mean 1,389.885 s, the half-width of the 95 % t interval 4.04 %. They are also the least and the greatest among the five totals a file binds: the others are ±1.86, ±3.78 and ±3.79 %. The package lists' 7.73 to 10.68 s is found in the 24 totals of `campaign/apt-daily/results/results.md`.
- **`snapd`.** The document is right. `dataset/desktop.yaml` has `snapd` as process 644 of the session with nothing opened, and `snap-refresh`'s first process as that one; `dataset/tools/wlc/process_table.py` sets its start to the job's (`first.t_arrive = task["arrive"]`). In `rule-vs-labels/`, `none--snap-refresh--alone` has 102 processes at 0 s and 103 at 60 s, with a question at 60 s. That a refresh snapd starts by itself adds no listed process rests on a record of one (`records/job-snap-refresh-poll`): its children are `apparmor_parser` and `systemctl`, which a file does not list.

## Checked and right

The lengths, the median and the 1.86 TB, from `dataset/build.manifest.json`; the seed and the worked draw, 1452593290, `2d4b29e8d7b31ea1`, 0.1769, the eighth of 43; that no two situations share a seed; the 103 processes of the session; the eight replayed job entries; the periods and the first operations at 340 s and 486 s; the file's end and its bound; the focus in its four cases; the keys of the JSON and the two hashes; the checks in both the loader and the linter; 40 of 78 values; every source id, each in `docs/references.md`; the sections of other documents it points to.

Not checked: that the nice-19 share "was not read" for the typed upgrade and the package lists' refresh. No reading of it was found in the README of sub-tasks 14.5 to 14.8; the raw records were not opened.

## Against the brief, the row and the log

- The header, the creation date, the register and the sentence on the tag are as asked. Nothing of the earlier text is kept beside the new. No story of the change of direction, nothing of 박이안, no measure changed.
- Every limit the work list's section 3 gives this document is in it, but N-2, whether the files were compiled whole on Linux, left out because no record was found, as the log says.
- `docs/workload/scenario-catalog.md`, in the chunk's row, is still there. The log leaves it to K08 or the main session; its note on names is carried in section 8. The chunk changed no other file that could be told from the other chunks' work.
- The log's two mismatches are real. The first is mended in `docs/research-claims.md` since (`e182b599`). Of the second, the log says that no document states it as a limit; `docs/data-contracts.md` §4, the process table, now states it as a rule.
- The log does not report finding 2.

Not yet: 3 findings to be mended before the chunk is committed.
