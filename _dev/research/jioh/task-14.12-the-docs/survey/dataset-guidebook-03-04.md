# Survey for sub-task 14.12: the dataset guidebook's volumes 3 and 4

Surveyed 2027-01-01 on `main` at `be619052`. Read whole: `docs/guidebook/dataset/03-timeline-to-canonical-workload.md` (2,363 lines) and `docs/guidebook/dataset/04-the-coreset.md` (2,179 lines). Judged under decision 12 of the 14.12 spec: a volume whose subject is gone leaves `docs/`; a volume whose subject stands stays and its passages of the earlier direction are corrected.

Checked against: `dataset/` (data, schema, tools, tests, manifest, index, `dataset/README.md`), `.github/workflows/dataset.yml`, `docs/harness/metrics.md`, `docs/data-contracts.md` §4 (the workload file and its process table) and §5 (the process list the LLM and the rules are shown). Ten files already under `dataset/build/shapes-single/` were hashed and read; all ten equal the manifest's hashes. None was built.

Paths to code below are relative to the repository root. `wlc/` stands for `dataset/tools/wlc/`.

## The judgements

| Volume | Judgement | To correct |
|---|---|---|
| 3, from timeline to canonical workload | stands, and divides | 90 groups of passages: 75 with a subject that stands, 15 with a subject that is gone |
| 4, the core set | subject gone, whole | none; it leaves |

---

# Volume 3: from timeline to canonical workload

## 1. Judgement

**It stands.** Its subject is the timeline format, the canonical workload format and the compiler between them. All three exist: `wlc/timeline.py`, `dataset/schema/workload.schema.json` and `wlc/compiler.py` make every file of the dataset, and the simulator, the daemon and the harness read what they make.

**It divides.** Gone: chapter 5 (the variant recipe and the deriver), chapter 6 (two core files read line by line), chapter 16 (a list of stale documents), and inside other chapters §2.4–2.5 (segments and their labels), §3.7 (`declared_class`), §4.3 (`slice_of`), §11.9 (the game chain and lane scaling), §12.2–12.4 (utilization per segment, the demand window, the job that outlives its file). Every other chapter's subject stands. The volume goes on the side of what stands.

**Two facts to weigh with that judgement.**

- The correction is close to a rewrite. The ranges listed in section 3 cover 86 % of the volume's non-blank lines. Chapter 10 (seed and determinism) and chapter 17 (terms) are the only ones where about half or more stays.
- What makes most of a file today is not in the volume: the rule that composes the timelines (`wlc/compose.py`, `dataset/shapes.yaml`, `dataset/lists.yaml`), the replay of an application as its recorded threads (`wlc/threads.py`, 1,038 lines; a search of the volume finds only mentions of it, at 1291 and 1838), and the process table with its labels (`wlc/process_table.py`). Deleting and amending sentences leaves the volume without them.

## 2. Chapters

| Chapter | Lines | Subject | Stands or gone | Stale |
|---|---|---|---|---|
| Header, introduction, contents | 1-36 | what the volume is | stands | most |
| 1. What this volume covers | 39-163 | the two formats, the timing principle, the pipeline, terms, the decision records | stands | most; the timing principle (§1.2) and most terms (§1.5) hold |
| 2. `meta` and `segments` | 166-316 | the timeline's skeleton | `meta` and the time notation stand; segments gone | most; the time notation (226-246) holds |
| 3. `tasks` | 319-492 | a task's fields, lifetime, bindings, count, source, names, class | stands, but §3.7 gone | most |
| 4. `input`, `focus`, `operations` | 495-654 | the user's tracks | stands, but §4.3 gone | most |
| 5. Variant recipe and deriver | 657-822 | derived timelines | gone | all |
| 6. Two timelines line by line | 825-1060 | `c1-office`, `c2-p1a` with `c2-p1b`, `c1-gaming`, `c3-workday`, `c6-dual` | the files are gone; reading a file line by line stands as a purpose | all |
| 7. The canonical format | 1063-1248 | the schema, events, program, channels, spawn table | stands | most; §7.9 and §7.10 hold |
| 8. Who reads which key | 1251-1335 | what each consumer may see | stands, with other readers | most |
| 9. The compiler's flow | 1338-1442 | modules, `compile.py`, `compile_timeline`, choice of path | stands | most |
| 10. Seed and determinism | 1445-1554 | keyed draws, distributions, keys | stands, but §10.5 gone | some |
| 11. Unrolling per archetype | 1557-1726 | the compile paths | stands, but §11.9 gone | most |
| 12. Demand and the report | 1729-1877 | demand, its history, the report, the manifest's record | stands, shrunk to §12.1, §12.5 and §12.6 | most |
| 13. Canonical lint and manifest | 1880-1982 | checks inside the build, the manifest, workers, `--check` | stands | most |
| 14. Lint before the build | 1985-2066 | repository, timeline and source lint | stands | most |
| 15. How the format got its shape | 2069-2187 | dated history to 2026-10-17 | a record of what was true; stops before the per-thread replay, the process table and the eleven shapes | most |
| 16. Stale documents and open places | 2190-2229 | a list of 2026-10 | gone | all |
| 17. Terms | 2232-2363 | glossary | stands | some: about half the rows |

## 3. Passages to correct

"C" marks a passage whose subject stands. "G" marks one whose subject is gone.

### Front matter and chapter 1

| # | | Lines | States | Now, and where read |
|---|---|---|---|---|
| 1 | C | 5, 9 | a timeline is a file a person wrote; 29 archetypes, 28 measured and one a game | no timeline is written by hand: one rule composes them (`wlc/compose.py:294-312`); 32 archetypes, all measured (`dataset/archetypes.yaml`) |
| 2 | C | 11, 20, 23-24, 30, 33-34 | the volume's scope and contents name segments, recipes and core files | follow from the chapters above |
| 3 | C | 13 | `package.json` against `package-lock.json`; the person's side is hand-written | the comparison holds for the two formats; the hand-written half does not (as 1) |
| 4 | C | 45, 51 | the timeline is written and read by people; `c1-dev` has 13,284 instructions | as 1; `c1-dev` is not in the tree |
| 5 | C | 47, 2244 | a task stands for a process, or a whole process tree | in a replayed application a task is one recorded thread, and a process has its own record (`wlc/threads.py`, `wlc/process_table.py:106`; `docs/data-contracts.md` §4) |
| 6 | C | 64, 69 | segment boundaries are among the pinned times; the oracle and the recognizers are the conditions compared | no segments (`wlc/timeline.py:62-63`); the conditions are those of `docs/daemon/llm-conditions.md` and `daemon/daemon.py:62-64` |
| 7 | C | 53 | the split of the formats, with the recognizer as the reason | the split stands; the daemon is shown the process list (`docs/data-contracts.md` §5) |
| 8 | G | 75 | RQ0, the first gate question, oracle against random guess | the gate is out of the repository's code (`harness/experiments` is absent) |
| 9 | C | 77-104 | pipeline drawing: `*.variant.yaml`, `derive.py`, `estimate.py`, 23 written and 28 derived files, oracle and grader | compose, compile, manifest (`dataset/tools/compile.py:98-199`); none of `derive.py`, `wlc/deriver.py`, `wlc/estimate.py`, `dataset/timelines/` exists |
| 10 | C | 106-119 | the example files, all core files | none in the tree; they are at the tag `dataset-before-14.9` (`dataset/README.md`, "The files") |
| 11 | C | 129, 132 | a game's 16.667 ms frame as the example of a period; scheduling class `normal` or `idle` only, nice not carried | no game entry; a process carries `nice` and `policy` where they differ from its parent's (`dataset/schema/workload.schema.json:119-180`) |
| 12 | C | 134-162 | the decision records the volume cites | lacks those of the per-thread replay (13.3), the process table (14.5 to 14.8) and the eleven shapes (14.9) |

### Chapter 2

| # | | Lines | States | Now, and where read |
|---|---|---|---|---|
| 13 | C | 166-187 | six top-level keys, `segments` among them; load order | `segments` refused (`wlc/timeline.py:62-63`); order meta, tasks, input, focus, operations |
| 14 | C | 189-202 | `meta` has `id`, `seed`, `demand`; example `c1-office` | `duration` is required too (`wlc/timeline.py:57-59`) |
| 15 | C | 204-216 | seeds fixed by hand per group C1 to C7, inherited by derived files | the first four bytes of the SHA-256 of the situation's id (`wlc/compose.py:136-137`) |
| 16 | C | 218-224 | 11 oversubscribed, 40 calibration; the class as a statement of design | 5,602 and 16 (`dataset/build.manifest.json`, `demand`); oversubscribed for a file with a job, calibration for one with none (`docs/data-contracts.md` §3) |
| 17 | C | 228 | all times are strings a person writes | the composer writes them; `parse_us` unchanged (`wlc/units.py`) |
| 18 | G | 248-307 | segments, mode labels, `background_wanted`, `ambiguous`, familiarity tier | no segments; a label is written per job, `waited for` or `can be put off` (`wlc/process_table.py:48`) |
| 19 | C | 309-315 | the file's length is the latest segment end or depart; `c2-p1a`'s 99.435 s | `meta.duration` (`wlc/timeline.py:66`, `251-253`), computed from the bound on the last job's end (`wlc/compose.py:283-312`) |

### Chapter 3

| # | | Lines | States | Now, and where read |
|---|---|---|---|---|
| 20 | C | 321-348 | a task's eight fields, example from `c1-office` | also `entry`, `process_names`, `after`, `prints` (`wlc/timeline.py:127-140`) |
| 21 | C | 350-361 | the loader's rules for a task | the rules for the four fields above are missing |
| 22 | C | 367-373 | lifetimes: 17 segment-bound, 10 finite, 2 spawned, of 29 | 16, 13 and 3, of 32 (`dataset/archetypes.yaml`) |
| 23 | C | 383-409 | bindings per archetype with core-file values; `spoof`, `lane_share`, `member_names` | 13 entries with bindings: none of those three; `cpu-batch`'s programs are `python3` and `kdenlive_render`; the values are `bind` in `dataset/lists.yaml` |
| 24 | C | 415-421 | where `count` is used: named core files; count against focus | the four hidden-tab renderers wherever Chrome is open, from `dataset/shapes.yaml:12-27` |
| 25 | C | 431-461 | the source map on `c2-p1a`'s batch job; counts of sourced tasks; the review document of bound values | values and sources are in `dataset/lists.yaml` (`bind_source`) and `dataset/shapes.yaml` (`count_source`), checked by `wlc/linter.py:203-252` |
| 26 | C | 465-473 | names are for a recognizer: "names only, no paths"; renaming for C6 | the process table carries command lines, from the desktop record (`docs/data-contracts.md` §4). The rule that a name is the kernel's `comm`, at most 15 characters, holds (`wlc/linter.py:27`) |
| 27 | G | 475-491 | `declared_class` and its three routes | the field is refused in the library and absent from the schema (`wlc/linter.py:23-25`; `dataset/schema/workload.schema.json:207-258`); the process table's `nice` and `policy` stand in its place |

### Chapter 4

| # | | Lines | States | Now, and where read |
|---|---|---|---|---|
| 28 | C | 497-507 | the tracks beside segments; the focus track added for the telemetry snapshot | the focus is shown as a `pid` in the process list (`docs/data-contracts.md` §5, its third rule) |
| 29 | C | 511-545 | an input window is typed by hand inside a 2 s margin; five input archetypes; keystrokes cut from a recording at an offset | the whole focus intervals of the application in front (`wlc/compose.py:253-258`); also GIMP's and Kdenlive's pointer loop; in the files the keystrokes are those of the recorded slice replayed (`wlc/threads.py`) |
| 30 | G | 547-570 | `slice_of` | not a field (`wlc/timeline.py:155-181`) |
| 31 | C | 572-603 | a focus interval names a task; table of focus by group; `c6-dual` | names `task` or `window_of`, the window a job was started in (`wlc/timeline.py:183-226`); the focus stays 9.1 s there (`dataset/shapes.yaml:61`, `wlc/compose.py:196-223`) |
| 32 | C | 605-617 | the snapshot is a multiset of names with one focus name; query points; what is graded | one line per listed process, with pid, parent, command line; a question when the list or the focus changes (`docs/data-contracts.md` §5) |
| 33 | C | 619-640 | operations placed by the author; the 28 s rule; held by `test_coreset.py` | placed at a rate per hour of use (`dataset/shapes.yaml:68`, `wlc/compose.py:225-237`); Kdenlive's `preview-render` in no file; that test file does not exist |
| 34 | C | 642-653 | the three tracks' rules side by side | follows 29, 31 and 33 |

### Chapters 5 and 6

| # | | Lines | States | Now, and where read |
|---|---|---|---|---|
| 35 | G | 657-822 | recipes, their operations, the deriver, 28 derived files | no recipe and no deriver in the tree |
| 36 | C | 825-996 | `c1-office`, and `c2-p1a` with `c2-p1b`, read line by line to their canonical form | files gone; none of their numbers can be read from the tree. `docs/data-contracts.md` §3 already walks the composed timeline of `code--train-editor--alone` |
| 37 | G | 998-1053 | `c1-gaming` and its chain | no game |
| 38 | C | 1055-1059 | `c3-workday` and `c6-dual` as the larger files | gone; the largest file now is 3.33 GB and the longest 22,840 s (`_dev/research/jioh/task-14.9-the-eleven-shapes/README.md`, "The build") |

### Chapter 7

| # | | Lines | States | Now, and where read |
|---|---|---|---|---|
| 39 | C | 1065-1080 | four top-level keys; a 255-line schema; first bytes show `declared_class` | five, with `processes`; 492 lines; the byte form (sorted keys, no spaces) holds (`wlc/compiler.py:168-205`) |
| 40 | C | 1082-1101 | `meta` of `c2-p1a`; optional `expectations` | `duration_us` is required, `expectations` absent (`wlc/compiler.py:122-130`; the schema) |
| 41 | C | 1103-1114 | ground truth is mode and attributes per interval | `{pid, entry, label}` per job (`dataset/schema/workload.schema.json:63-93`) |
| 42 | C | 1116-1124 | focus names a task, `game.chain.1` | names a `pid` (`dataset/schema/workload.schema.json:94-118`) |
| 43 | C | 1130-1142, 1153, 1157 | the arrive event's fields, `declared_class` required; `c1-dev`'s first wake | `process` required, no class (`dataset/schema/workload.schema.json:207-258`) |
| 44 | C | 1161-1185 | the instruction table; which archetypes emit `TIMER` and `LOOP` | `WAIT_UNTIL` and `WAKE` with a channel are missing (`dataset/schema/workload.schema.json:387-424`); the ten files read hold no `TIMER` and no `LOOP` |
| 45 | C | 1189-1193 | the late-tick rule, EDF, the harness's `job` measure | the rule is the grammar's, but no file read has a `TIMER`; a late cycle is one not done by the next cycle's start (`docs/harness/metrics.md` §4.3) |
| 46 | C | 1195-1212 | channel names, `chain:` among them, with core-file counts | no `chain:`; `app:` and `cycle:` missing (`wlc/threads.py:23-38`) |
| 47 | C | 1216-1235 | the spawn table on `c1-compile`, entries with a class | entries need `id`, `name`, `program` only. Six processes a job and `fork_cap` 48 hold (`wlc/compiler.py:624-686`) |

### Chapters 8 and 9

| # | | Lines | States | Now, and where read |
|---|---|---|---|---|
| 48 | C | 1253-1261 | the recognizer may see names, the grader the answer | the daemon reads the process table and the focus; only the ground-truth condition and the harness read the labels (`docs/data-contracts.md:345-349`; `daemon/daemon.py:111-112`) |
| 49 | C | 1263-1334 | the run file is `workload_id` and `events`; the visible projection; oracle, grader; the table of three sides | the run file also carries `duration_us` and `processes` (`docs/data-contracts.md:309-347`); the projection is replaced by the process table with the focus |
| 50 | C | 1344-1361 | the modules with line counts | `deriver.py`, `estimate.py` gone; `compose.py`, `threads.py`, `process_table.py`, `packed.py`, `program.py` missing; counts changed |
| 51 | C | 1363-1395 | `make dataset`: derive, compile all, write all or nothing | compose and compile 5,618 files, keep none, write the manifest (`dataset/tools/compile.py:98-206`; `dataset/Makefile:5`) |
| 52 | C | 1397-1399 | `single` means the lane-scaled compile | the one mode remains (`wlc/compiler.py:40`); nothing is scaled |
| 53 | C | 1401-1415 | `compile_timeline` in five steps, with the chain's head as focus owner and a per-segment report | adds the process table, the join of a start's two parts, labels, `duration_us` (`wlc/compiler.py:57-165`) |
| 54 | C | 1417-1441 | path choice, chain first; table of paths | replayed entry first, then module build, measured, fork loop, batch loop, else refused (`wlc/compiler.py:220-252`) |

### Chapters 10 and 11

| # | | Lines | States | Now, and where read |
|---|---|---|---|---|
| 55 | C | 1451-1457 | why determinism: recognizer conditions; 678 MB of files; a claim on recognition | the conditions are the seven of the daemon; 1.86 TB, 5,618 files (`dataset/build.manifest.json`, `demand`) |
| 56 | C | 1473 | a draw worked by hand for `c1-office`, seed 101 | the file is gone; `uniform` is unchanged (`wlc/sampling.py:17-22`) |
| 57 | C | 1493-1495 | 292 quantile tables; the game's anchored lognormal | 515 `quantiles`, 5 `constant`, no lognormal (`dataset/archetypes.yaml`) |
| 58 | C | 1515-1533 | the table of keys, with chain and outer-window rows | the replay's keys missing: `(seed, iid, "threads", …, "repeat")` and `"offset"` (`wlc/threads.py:149-222`) |
| 59 | G | 1535-1545 | `c7-dev` against `c1-dev` as the demonstration | both gone; the two files of a situation now share a seed (`docs/data-contracts.md` §3) |
| 60 | C | 1547-1553 | five core files compiled again; the CI run | the check is now `make check-files`, a drawn sample (`dataset/Makefile:25`; `.github/workflows/dataset.yml:27`) |
| 61 | C | 1559-1577 | a measured application is one task of components scattered over time, `code-editor` among them | true in the files only of the hidden-tab renderers; the applications are recorded threads (`dataset/thread-streams.yaml`, 18 entries) |
| 62 | C | 1579-1589 | `focus_components`, heavy events, operations of GIMP, Kdenlive, Chrome | those applications are replayed, so the path is not reached for them (`wlc/compiler.py:224-225`) |
| 63 | C | 1591-1605 | an application started mid-file replays its launch | no application starts mid-file (`wlc/compose.py:246`) |
| 64 | C | 1607-1618 | keystrokes cut from `dataset/stimulus/` at a drawn offset | as 29 |
| 65 | G | 1620-1643 | `slice_of`'s offset on `c7-dev` and others | not a field |
| 66 | C | 1645-1655 | players and the call as a `TIMER` grid, `c1-media` | recorded threads whose cycles wait on `cycle:` (`wlc/threads.py:38`); `_periodic_unroll` is reached by no file |
| 67 | C | 1657-1672 | every batch entry drawn from its tables; the spoofed `chrome` | so for `cpu-batch` with `python3`, the two upgrades, the package lists and the index; the archiver, the transcoder, the two backups, the snap refresh and Kdenlive's render replay a recorded repeat (`wlc/threads.py`, `unroll_batch`) |
| 68 | C | 1683, 1689, 1699 | build and module build as they stand in `c1-compile` and `c7-compile` | files gone; 2,908 object jobs and the module build's 9,980 spawned processes hold; the typed module build and its joining to the upgrade are missing (`wlc/compiler.py:148-165`) |
| 69 | G | 1701-1725 | the game chain and lane scaling | neither is in the compiler |

### Chapters 12 to 14

| # | | Lines | States | Now, and where read |
|---|---|---|---|---|
| 70 | C | 1731, 1739-1748 | demand per path, chain row included | chain row gone; a replayed thread's demand is its recorded runs |
| 71 | G | 1750-1762 | utilization per segment, `estimate.py` | one ratio per file (`wlc/compiler.py:133-141`) |
| 72 | G | 1764-1795 | the 100 to 150 % demand window: gate, then record | no window in the code |
| 73 | G | 1797-1805 | jobs that outlive the file, 14.505 for `c2-p1a` | a file lasts until its last job has ended (`wlc/compose.py:283-324`); the highest utilization is 0.9872 |
| 74 | C | 1807-1842 | the report, with `per_segment`, on `c1-office` | `duration_us`, `demand_us`, `utilization`, `per_task`, `operations`, `demand_class`, `replay` (`wlc/compiler.py:133-144`) |
| 75 | C | 1844-1876 | the manifest's demand row, with segments; the core set's extremes | `bytes`, `demand_class`, `duration_us`, `utilization`; from 0.0069 to 0.9872 |
| 76 | C | 1882, 1886 | the chapter's opening places timeline lint before the build | a timeline exists only inside the build, where the loader checks it |
| 77 | C | 1892-1918 | the canonical lint's checks; the chain as the example | missing: the process table, the labels' and focus's `pid`, `WAIT_UNTIL`'s order, `WAKE` with a channel (`wlc/linter.py:344-518`) |
| 78 | C | 1926-1929 | what the lint does not see; `report` and `mode` unused | still unused (`wlc/linter.py:344`); the demand sentence belongs with 72 |
| 79 | C | 1939-1958 | the manifest's sections and counts, 33 inputs; a pin for RQ0 | 31 inputs; 5,618 artifacts, bodies, reports and demand rows; 5,579 draws (`dataset/build.manifest.json`; `dataset/tools/compile.py:42`) |
| 80 | C | 1960-1977 | one worker a file, as many as there are CPUs; times of the core set | 5 workers (`dataset/tools/compile.py:40`), grouped by `groups` (140); 1 h 41 min for the whole |
| 81 | C | 1979-1981 | `--check` compiles all again, and derived timelines are compared | `make check` compares inputs and kept files; `make check-files` compiles a sample (`dataset/Makefile:20-25`) |
| 82 | C | 1987-2001 | `lint.py` in four steps over 51 timelines | repository, bound values, the rule's references and sources, the composer, the release map (`dataset/tools/lint.py:25-44`) |
| 83 | C | 2007-2009 | 19 sources; nine required fields with `declared_class` | 35 (`dataset/sources.yaml`); eight (`wlc/linter.py:23-25`) |
| 84 | C | 2023-2036 | timeline lint and its table | `lint.py` calls no timeline lint; the loader runs in the build |
| 85 | C | 2038-2053 | source lint reads a timeline file; two tests over the real timelines | reads the lists and the rule (`wlc/linter.py:203-252`); `test_real_timelines_bound_values_are_sourced` and `test_real_timelines_are_freeze_clean` do not exist |
| 86 | C | 2055-2065 | what other steps check: `derive.py --check`, CI's order | no `derive.py`; CI runs lint, test, check, check-files (`.github/workflows/dataset.yml:23-27`) |

### Chapters 15 to 17

| # | | Lines | States | Now, and where read |
|---|---|---|---|---|
| 87 | G | 2069-2186 | the format's history to 2026-10-17, removed parts spoken of as present | the format's log goes on in `docs/data-contracts.md` §14 |
| 88 | G | 2190-2228 | documents that disagreed with the tree in 2026-10; open places | concerns files and questions of the earlier direction |
| 89 | C | 2241-2242, 2246-2247, 2249, 2259, 2261-2262, 2276, 2282, 2286-2287, 2290-2291, 2301, 2304-2305, 2313-2315, 2318-2320, 2347, 2352, 2355-2357 | glossary rows of things that stand, with old content | follow from the rows above |
| 90 | G | 2253-2256, 2268-2275, 2285, 2289, 2292-2293, 2306-2309, 2311-2312, 2327-2333, 2335-2338, 2358-2359 | glossary rows of recipes, segments, modes, `declared_class`, `slice_of`, groups C1 to C7, chain, lane scaling, recognizer, oracle, grader, RQ0 | nothing in the tree carries them |

### How often the same cases recur

Lines of the volume that hold each case, by pattern search; one line can count in several rows.

| Case | Lines |
|---|---|
| A core file's id (`c1-` to `c7-`) | 169 |
| Segments (not counting `segment-bound`) | 95 |
| Recipe, deriver, variant | 86 |
| The chain or a game entry | 76 |
| A mode | 41 |
| The recognizer | 40 |
| Telemetry or projection | 33 |
| `declared_class` | 28 |
| `background_wanted` | 24 |
| `slice_of` | 22 |
| A `coreset` path | 22 |
| RQ0 | 17 |
| "51" files | 16 |
| The oracle | 14 |
| Familiarity | 14 |
| The driver table | 10 |

### Share of the volume

Of 1,580 non-blank lines, the ranges above hold 1,356, or 86 %: 431 (27 %) with a subject that is gone and 925 (59 %) with one that stands. 224 lines (14 %) are in no range. The 59 % is an upper bound on what an edit touches, since a range can hold sentences that are still right.

| Chapter | In a range | Chapter | In a range |
|---|---|---|---|
| Front | 42 % | 9 | 96 % |
| 1 | 77 % | 10 | 47 % |
| 2 | 85 % | 11 | 85 % |
| 3 | 86 % | 12 | 96 % |
| 4 | 98 % | 13 | 81 % |
| 5 | 100 % | 14 | 81 % |
| 6 | 100 % | 15 | 100 % |
| 7 | 84 % | 16 | 100 % |
| 8 | 98 % | 17 | 53 % |

## 4. Held nowhere else in `docs/`, and still needed

Searched by keyword over `docs/` and `dataset/README.md`, `docs/references.md` left out; a passage worded differently elsewhere could have been missed. Each item is true of the code as it stands.

**In this volume alone**

- Why sorted keys: the byte form of a canonical file and the reason for it (1080).
- How a keyed draw is computed, step by step, and that the arithmetic is pure Python so machines agree (1459-1479). The principle alone is also in the dataset guidebook's volumes 1, 4, 7 and 8.
- Why the canonical lint repeats checks the loader made: the loader checks the input, the lint the compiler's output (1914).
- The explanation of the length-biased first gap (1573). Volume 2 has the rule at its line 299, without the explanation. It still applies to the hidden-tab renderers (`wlc/compiler.py:415-421`).

**In this volume and other guidebook volumes only**, so lost to `docs/` if those leave too

- An object job flattened into six spawned processes, because only a top-level task can create tasks, and what that keeps exact and what it does not (1237; volume 8 in part).
- The module build's job order in run-length form and the unrolling of its trees (1687-1697; volume 2, line 396).
- The curve inside a quantile interval that keeps the measured mean (1507-1509; volume 2, line 244; `docs/workload/archetype-plan.md` mentions the interval means).

---

# Volume 4: the core set

## 1. Judgement

**Its subject is gone.** The volume reads, file by file, the 51 files of the core set: the mode label each carries, the cell of the 32-cell driver table it fills, the group C1 to C7 it belongs to, how it was graded and what it did in the RQ0 gate.

- No file of it is in the tree. Sub-task 14.9's fourth decision replaced the existing core files by the files one rule gives; `dataset/timelines/` does not exist. They are at the tag `dataset-before-14.9` (`dataset/README.md`, "The files").
- What the files were for is gone: modes and `background_wanted`, the driver table, the grader and the gate have no code in the repository. A file now carries one label per job (`wlc/process_table.py:48`).
- What took the set's place is described elsewhere: the 2,809 situations and eleven shapes in `dataset/README.md`, "The files", and in `_dev/docs/spec/jioh/task-14.9-the-eleven-shapes.md`.

**It does not divide.** No chapter has a subject that stands. Chapter 2 reads timelines of the old format. Parts of chapter 12 (the archetype names and the operating-system terms) are right, but as a glossary to the other eleven chapters.

## 2. Chapters

| Chapter | Lines | Subject | Stands or gone | Stale |
|---|---|---|---|---|
| Header, introduction, contents | 1-33 | what the volume is | gone | all |
| 1. Why a core set | 36-244 | 16 modes, the attribute, 32 cells, the deliberate miss, familiarity, the judging set | gone | all |
| 2. Reading one timeline | 247-420 | `c1-dev`, `c7-dev`, field rules, the length rule, names and seeds | gone | most; the arithmetic of a job's latest end (§2.6) lives on in `wlc/compose.py:283-292` |
| 3. The seven groups | 423-515 | groups, derivation, scoring terms | gone | all |
| 4. C1 | 518-927 | sixteen single-situation files | gone | all as files; the reasons for the measured jobs hold (section 4) |
| 5. C2 | 930-1160 | intent pairs and the 51st file | gone | all |
| 6. C3 | 1163-1293 | three transition arcs, launch phases | gone | all |
| 7. C4 | 1296-1384 | three injected distractors | gone | all |
| 8. C5 | 1387-1441 | two invented-name files | gone | all |
| 9. C6 | 1444-1573 | four resolution limits | gone | all |
| 10. C7 | 1576-1862 | sixteen counterparts, recipe grammar | gone | all as files; the reasons for the module build hold (section 4) |
| 11. From 24 to 51 files | 1865-1979 | the set's history | gone | all; true as history of the removed set |
| 12. Terms | 1982-2179 | glossary | gone | most |

## 3. Passages to correct

None. No volume or chapter here stands.

What points at the volume and would be left without a target:

- `docs/README.md:27`, `docs/README.md:181`
- `docs/guidebook/README.md:20`
- `docs/guidebook/dataset/README.md:16`, and its lines 5 and 23, which give the 51 files and place the volume in the reading order

## 4. Held nowhere else in `docs/`, and still needed

The jobs measured for the core set are the jobs of `dataset/lists.yaml` today, so the reasons each was chosen still bear on the paper.

**In this volume alone** (same search, same limit as above)

- Why the observed launches are of a second start, not a first: a first Chrome start took 1.1 to 43.7 s to show its window against about 0.55 s for the second (1182). `docs/workload/measurement-overview.md:53` says only that launches are measured apart. No file uses a launch now, so the need is low.

**In this volume and other guidebook volumes only**, so lost to `docs/` if those leave too. The facts of every row were also found by search in the change log of sub-task 9.10, `_dev/research/jioh/task-9.10-scenarios-timelines/changelog.md`, so they stay in the repository either way.

| Lines | What it holds | Also in |
|---|---|---|
| 1071 | the unattended upgrade replaced the virus scan: no ClamAV package ships a scheduled scan; the upgrade is on by default in Ubuntu 24.04 | volumes 2, 6, 8 |
| 1762-1763 | why NVIDIA's open module: DKMS on 14.70 % of Debian's surveyed machines, 87.0 % of NVIDIA's share in Steam's survey supported by the open module | volume 2 |
| 870 | Tracker schedules no rescan by default, so the index is a first index | volumes 1, 2, 8 |
| 579 | five tabs: the 4.67 median in Firefox's Linux telemetry | volumes 1, 2, 6, 8 |
| 841 | the transcode's codec is H.264 by the benchmark's code, where its paper prints "H.256" | volumes 2, 8 |

**Held elsewhere in `docs/`, so nothing is lost**

- The training run is not a claim about what desktop users do: `docs/workload/measurement-overview.md:213`.
- The index's 875 files and their source: `docs/references.md:522`.
- The backup's input and change rates, and the module build's source: `docs/workload/measurement-overview.md:52`.
- Four renderers as a floor: `docs/data-contracts.md` §3.
- The session's processes carry no threads, and why: `dataset/README.md`, "The files".
- The bound on a job's end: `dataset/README.md`, "Timing", and `wlc/compose.py:283-292`. The volume's worked form of it (390-413) is the fullest explanation.

---

# Seen on the way

Outside the two volumes. Nothing was changed.

- **Pointers to volume 3**, which stay good if it stays: `docs/README.md:26` and `180`, `docs/guidebook/README.md:19`, `docs/guidebook/dataset/README.md:15`, `docs/guidebook/vol-06-archetypes-and-grounding.md:4209`.
- **`docs/guidebook/dataset/README.md`** is stale at 5 and 16 (51 files), 14 (29 archetypes), 15 (a timeline a person wrote) and 23 (reading order).
- **`dataset/README.md`** agrees with the tree, with one gap: it describes a program by the six primitives and does not name `WAIT_UNTIL`, which every replayed thread uses.
- **`docs/data-contracts.md:322-343`** still describes the visible projection with `declared_class`. Lines 345-349, of later date, give the daemon's view as the process table with the focus.
- **`docs/simulator/interpretation-contract.md`**, the authority the volume cites for the format, is itself stale in §4 (ground truth as intervals, `declared_class`), §6 (the chain) and §7 (lane scaling).
- **Comments in code and data** that name removed things: `wlc/timeline.py:118` (the familiarity ladder) and `233` (`tests/test_coreset.py`), `wlc/compiler.py:284`, `wlc/sampling.py:32` (the game), `wlc/threads.py:27` and `33` (`docs/harness/metrics.md` §6.12 and §6.13, which that document no longer has), `dataset/schema/workload.schema.json:203` (the recognizer, C6).
