# Survey — the decision chronicle (dataset guidebook, volume 8) and the harness and records guide

For the work list of sub-task 14.12 (`_dev/docs/spec/jioh/task-14.12-the-docs.md`, decision 21), judged under its decision 12: a volume whose subject is gone leaves `docs/`; a volume whose subject stands stays with its passages of the earlier direction corrected; no new volume is written in 14.12.

Read on 2027-01-01, each whole: `docs/guidebook/dataset/08-decision-chronicle.md` (2,068 lines), `docs/harness/harness-and-records-guide.md` (1,558 lines). Read against: `dataset/` (README, `archetypes.yaml`, `lists.yaml`, `shapes.yaml`, `build.manifest.json`, `build.index.json`, the schema, `tools/wlc/`), the eight modules of `harness/tools/harness/`, `harness/README.md` and the harness's other READMEs, `docs/harness/metrics.md`, `docs/data-contracts.md`, and the specs of Phase 14 and of sub-tasks 14.5 to 14.8, 14.9, 14.11 and 14.12. No document under `docs/` other than those the task names as written in Phase 14 was taken as an authority.

How much is stale is graded against the tree: **none**, **some** (under about a third of the chapter), **most**, **all**.

| Document | Judgement | Side if divided |
|---|---|---|
| `docs/guidebook/dataset/08-decision-chronicle.md` | **gone** | divides; about a quarter of it, by estimate, records decisions that still bind the library |
| `docs/harness/harness-and-records-guide.md` | **gone** | divides; eight of 22 chapters, and two sections of chapter 7, have a subject that exists, most of them in another form |

---

# A. `docs/guidebook/dataset/08-decision-chronicle.md`

## A1. Judgement: gone

Its stated question is which decisions gave *this dataset's shape*, when, why, in place of what, and what is still open (`:5`), and "this dataset" is the 51-file core set with its 29 archetypes (`:9`). That set does not exist: no core file stays (`_dev/docs/spec/jioh/phase-14-the-pivot.md`, decision 7 as amended 2026-12-27), the 5,618 files are composed by one rule (`dataset/shapes.yaml`, `dataset/README.md`), and the game, the variants, the generated layer, the tuning set, the coverage grid, the modes and the RQ0 gate are removed (`docs/data-contracts.md` §14, 2026-12-20 and 2026-12-27).

The chronicle divides. What still binds `main` is the measured library and how it was measured: chapter 7 in large part, chapter 6's standards, part of chapters 2, 10 and 11, and §12.5. What is gone is the core set's composition and its consumers: chapters 3, 4, 5, 8, 9, most of 10, 12 and 13. I put it on the gone side, on four grounds:

1. **It stops before the decisions that made the present dataset.** Its last entry is 2026-11-21 (`:1921`). The correction that made 18 entries replay their recorded threads (library v0.3, 2026-12-07), and everything of sub-tasks 14.5 to 14.9, are absent. A chronicle of the dataset on `main` needs both, and that is a new volume, which decision 12 excludes from 14.12.
2. **Correcting it is not possible in its own form.** A chronicle's sentences are true of their dates. What is wrong is what it treats as the present ("지금"), which is in every chapter, and its frame.
3. **Every binding decision is recorded elsewhere,** in the slices' changelogs under `_dev/research/jioh/`, in `_dev/archive/`, and for most of them in a live document (A4).
4. **The repository places decision history in `_dev/archive/`, not in `docs/`** (`CLAUDE.md`, Docs, Placement).

On decision 9: its sentence is "The documents tell no story of the pivot". It is of the pivot, and does not by itself forbid a history of the measurement decisions. The judgement does not rest on it.

**If 인지오 puts it on the standing side**, what could stay is chapters 6 and 7 with §11.1, §11.5, §11.6 and §12.5, about 530 of the 2,068 lines, with A3's corrections.

## A2. Chapters

| Chapter | Lines | Subject | Stands or gone | Stale |
|---|---|---|---|---|
| front matter, contents | 1–36 | what the volume is | gone | most |
| 1 · how to read this volume | 38–126 | kinds of record, decision numbers, first terms, five periods | gone | most (§1.2, §1.3 little; §1.4 nearly all) |
| 2 · before the dataset: 2026-08-23 and 2026-08-26 | 128–307 | the eight design questions; grill decisions D1–D22 | divides: §2.2, §2.5.1–§2.5.3, §2.6 stand; §2.3, §2.4, §2.5.4, §2.5.5 gone | some |
| 3 · Phases 1 and 2 | 309–479 | the first compiler, 24 files, the first campaign, the first freeze | gone; §3.3's keyed substreams and lockfile pattern stand | most |
| 4 · Phases 3 to 6 | 481–568 | judging set, protocol freeze, `c6-dual` | gone | all |
| 5 · Phase 7 | 570–718 | the 32 cells filled, C7, the judging set of 27 | gone | all |
| 6 · the critical findings and the Phase 9 spec | 720–893 | 13 findings; the verification standard, one observation per archetype | stands | some |
| 7 · records, tools, nine research slices | 895–1192 | how each library entry was measured | stands | some |
| 8 · one rebuild and one consumer rework | 1194–1313 | 9.13, 9.14: bless, judging 19, variants | gone; the demand decision (`:1278–1284`) and the TIMER-first lint (`:1215`) stand | most |
| 9 · the audit of 2026-10-10/11 | 1315–1437 | the audit's findings and the turn to grids | gone | most |
| 10 · focus, build gate, build time | 1439–1552 | 9.17, 9.18, 9.20 to 9.23 | divides: §10.2(b), (c), §10.3 and D14, D16 of §10.6 stand in changed form; §10.1's two shapes, §10.4, §10.5, §10.7 gone | most |
| 11 · decisions reversed | 1554–1672 | before/after tables by subject | divides: §11.1, §11.5, §11.6 stand; §11.3, §11.7 gone; §11.2, §11.4 mixed | some |
| 12 · what is open now | 1674–1865 | 9.15, 9.16, Phase 10, Phase 11, Backlog, executor questions, mismatches | gone; §12.5 (the re-measurement) stands | most |
| 13 · one-page timeline | 1867–1921 | dated table | gone | some (true of its dates, ends 2026-11-21) |
| 14 · glossary | 1923–2068 | about 130 terms | divides: §14.3 and §14.5 stand; §14.2, §14.4 mostly gone | most |

## A3. Passages to correct, for the chapters and sections whose subject stands

Repeated cases are grouped first, then single passages by chapter.

### Repeated through the volume

| Case | Count | Where | The case now |
|---|---|---|---|
| The core set of 50 or 51 files as the present dataset | throughout | `:9`, `:97`, `:1061`, `:1441`, `:1546–1552` and more | 2,809 situations, 5,618 files, none committed (`dataset/README.md`, The files; `dataset/build.index.json`) |
| The library as 29 entries | 4 lines | `:9`, `:897`, `:1177`, `:1857` | 32 entries, all measured (`dataset/archetypes.yaml`) |
| RQ0, its gate, judging set, K, g | 90 lines name RQ0 | every chapter | removed; the measures are `docs/harness/metrics.md` |
| The recognizer, the mode, the driver table | 25, 73 and 23 lines | every chapter | the LLM gives nice values (`docs/data-contracts.md` §5, §7); no mode, no table |
| `declared_class` | 13 lines | `:683`, `:695`, `:785`, `:907`, `:1207`, `:1340`, `:1378`, `:1579`, `:1627`, `:1704`, `:1715`, `:1751`, `:2034` | gone; `nice` and `policy` in the process table (`docs/data-contracts.md` §4; `dataset/README.md:173`) |
| 박이안 named as the daemon's owner or as a party | 12 lines | `:56`, `:96`, `:781`, `:843`, `:1205`, `:1680`, `:1704`, `:1780`, `:1838`, `:1846`, `:1918`, `:2003` | decision 13 of the 14.12 spec: the daemon is 인지오's |
| Backticked repository paths that no longer exist | 25 mentions of 14 paths (two of them, on `:134`, are given as former paths) | `harness/experiments/rq0-gate.yaml` ×8 (`:91`, `:701`, `:1274`, `:1716`, `:1784`, `:1863`, `:1882`, `:2011`), `daemon/driver-table/*` (`:566`, `:1790`), `dataset/coverage-grid.json` (`:392`, `:1251`), `dataset/timelines/coreset` (`:1264`, `:1864`), `dataset/tools/wlc/estimate.py` (`:1859`), `grid.py` (`:587`), `dataset/variants.yaml` (`:1294`, `:1800`), `harness/scoring/scoring-spec.yaml` (`:568`), `harness/experiments/rq0-config-search.yaml` (`:1716`), `harness/tools/smoke.py` (`:1762`), `.github/workflows/meas-gui.yml` (`:1845`) | the tags `harness-before-14.11`, `dataset-before-14.7`, `dataset-before-14.9`, `daemon-before-14.10` |

### Chapter 2, the sections that stand

| Lines | States | Now |
|---|---|---|
| 155, 258 | single core argued partly from EDF's optimality and the Dhall effect | the simulator models EEVDF alone (Phase 14 spec, decision 5); the argument from contention (`:142–153`) is untouched |
| 157, 161 | the single core framed as "N cores with 3N of work", held by the demand window | no window; contention comes from the jobs the rule places (`dataset/README.md:171`) |
| 236 | measured absolute values became the library's, on one CPU model | still so (`dataset/README.md`, layout; `docs/workload/measurement-overview.md` §6) |
| 242 | a person writes the timeline | the rule writes every timeline (`docs/data-contracts.md` §3) |
| 246, 249 | six primitives | `WAIT_UNTIL` is a program step as well (`dataset/schema/workload.schema.json:397`; `docs/data-contracts.md` §14, 2026-11-30) |
| 261, 283, 304–305 | the game chain and where wineserver and Tracker went | the game is out of the library; Tracker's `file-indexer` stays |
| 268, 302 | `coreset-single` the one artifact; the generalset pending | `shapes-single`; the generalset "Not built, and not scheduled" (`dataset/README.md:120–122`) |

### Chapter 6

| Lines | States | Now |
|---|---|---|
| 722, 800, 847–849 | Phase 9's purpose is to return to the RQ0 gate spec ready to run; the exit condition names it and the generated layer | both gone |
| 762, 806 | the label "placeholder" in the quoted decision 1 | already corrected in the text at `:762`; no such label |
| 764–775 | harness and judging findings (`tick_count`, `c2-p2a`, censored turnaround) | the guard, the files and the measure are gone; a job's time is its `process_end` (`docs/harness/metrics.md` §4.4) |
| 785, 796 | what stayed stable: config schedule, recognition log, telemetry | all three replaced (`docs/data-contracts.md` §5, §7, §8) |
| 787–794 | three executor questions on LOTTERY, EDF and a keystroke during a RUN | the first two have no object; the third stands as the zero-wait `ready` line (`docs/harness/metrics.md` §12, item 1) |
| 833–835 | our own measurement runs on CI runners only | holds for the CPU values. The process tree, the command lines, the nice values and the policies come from a record made on an installed arm64 desktop in a virtual machine (spec of 14.5 to 14.8, decisions 3 to 7; `dataset/desktop.yaml`) |
| 841, 851–855 | grids, the generator, focus beside a name → count multiset | grids removed; the snapshot is the process list with `pid`, parent, command line and focus (`docs/data-contracts.md` §5) |

### Chapter 7

| Lines | States | Now |
|---|---|---|
| 921–937 | §7.4, `game-task-chain` and its variants | the entry is removed (`docs/data-contracts.md` §14, 2026-12-20). `dataset/sources.yaml` still holds `lavd-ossna24` and `steamos-refresh`, which no entry, list or rule names |
| 947 | the keystroke stream played into Writer and VS Code | still so (`dataset/README.md:90`) |
| 961 | three operations, Kdenlive's preview render among them | the preview render is not in the dataset (14.9 spec, decision 16); Chrome's page load, Thunderbird's send and GIMP's filter are |
| 963, 969 | the venues' scales are not calibrated to each other, a limit of every mixed file | with the game chain gone every entry is measured on the one runner CPU model; the limit as worded has no case left |
| 964 | the native set dropped | still so |
| 980, 1038 | measured wakes compiled as waits on a per-task timer channel; a measured entry compiled as the sum of its components | true of entries compiled from tables (`renderer-hidden`). The 18 entries with `params.threads` compile to one task per recorded thread; their components "stay as stated statistics … and are not compiled" (`docs/data-contracts.md` §14, 2026-12-07) |
| 986 | the contingency of 9.14 for values carried by exception | ran as 11.3 (§12.5) |
| 1004 | the simulator's loader and five core files | closed in the text; the files are gone |
| 1018, 1022, 1024 | SteamCMD, `game-download`, `file-backup` | `game-download` removed; `file-archiver` stays |
| 1032, 1034, 1036 | `game-client`, and its HTTP burst | removed; `chat-client` and `renderer-hidden` stay |
| 1046–1054 | four session entries measured in an idle session | the entries stay in the library; in every file the session's processes are listed with no thread (`dataset/README.md:116`) |
| 1061, 1066–1068 | this slice made the 51 timelines; the task sets are design | the timelines are gone; that a composition is design holds of the rule's files (`docs/harness/metrics.md` §10, last paragraph) |
| 1070–1093 | the stand-in jobs replaced by observed ones, for C7 and C2 files | the measured jobs stand as entries of `dataset/lists.yaml` (unattended upgrade, DKMS build, Tracker's index, Déjà Dup, Kdenlive's export, HandBrake, the MNIST training, 7-Zip); the files and "wanted / unwanted" do not. A label comes from how the run starts (`docs/workload/ground-truth-criteria.md` §3) |
| 1095–1105 | each job bound whole, the file following its length; lengths of `c1-compile`, `c3-workday`, `c6-dual` | the first stands (`dataset/README.md:171`); a file's length is now a bound the compiler reads off each file (14.9 spec, decision 9) |
| 1107–1109 | the counterparts' length and proportional timing | gone |
| 1113–1117 | five tabs, four hidden renderers, one window | stands (`dataset/shapes.yaml:16–19`) |
| 1119, 1121 | the gaming files' composition; names are `comm` | the first gone; a process's name **and command line** are the desktop record's (`dataset/README.md:170`) |
| 1123 | launch phases replayed in six core files, ten entries | nine launch streams remain as inputs (`dataset/README.md:18`); the files are gone |
| 1125 | span probes for `c3-creation` | the probes' readings stand in the entries' scopes; the span they answer does not |
| 1129–1131 | `source` beside a timeline's bound values | stands as `bind_source` in `lists.yaml` and `count_source` in `shapes.yaml` (`dataset/README.md:169`) |
| 1137 | the reference simulator still runs the backlog rule "as of 2026-10-17" | it has run the skip rule since 2026-10-23, as `:1782` of the same volume says |
| 1141–1154 | `declared_class`, the starvation floor, the C2 guard, `c2-p2a-idle` | all gone |
| 1160 | the two name-table conditions | one catalogue condition (`docs/data-contracts.md` §11) |
| 1162 | `lavd-ossna24`'s type in the registry | still in the registry, used by nothing in `dataset/` |
| 1169 | the review's "recognizer reads identity, not timing" | of the earlier claim |
| 1171 | compiled streams keep neither the order of gaps nor coinciding wakes | no longer true of the 18 entries that replay recorded threads; true of those compiled from tables |
| 1175–1192 | the table of 29 entries by slice | 32: out are `game-task-chain`, `game-client`, `game-download`, `game-download-idle`; in are `code-editor-build-output`, `package-upgrade-typed`, `package-lists-update`, `module-build-orchestrator-typed`, `module-compiler-child-typed`, `incremental-backup-button`, `snap-refresh` |

### Chapter 10, the sections that stand

| Lines | States | Now |
|---|---|---|
| 1447–1451 | a `focus` track beside `input`; focus named by task | both tracks stand (`docs/data-contracts.md` §3); in the canonical file the focus is a `pid` |
| 1457–1461 | two telemetry shapes; 147 query points | one snapshot form, no second shape; query points by `docs/data-contracts.md` §5, rule 6 |
| 1469 | `slice_of` | removed (`docs/data-contracts.md` §14, 2026-12-27) |
| 1471 | the `source` map | as above, `bind_source` |
| 1473 | `make check` holds `build/` to the manifest and fails where it is missing | the build keeps no file; `check` holds the kept ones, `check-files` compiles a sample again (`dataset/README.md:135–136`) |
| 1481–1504 | build in 52 s, check in 1.7 s, files built in parallel | `make dataset` takes 1 h 41 min over 5,618 files (`dataset/README.md:130`); validation by `jsonschema-rs` stands |
| 1540 | the canonical lints: names within 15 characters, no program runs out | stand (`dataset/tools/wlc/linter.py:450–465`) |

### Chapter 11, §11.1, §11.2, §11.5, §11.6

Dated before/after rows, true of their dates. Stale as a statement of the present: `:1566` (frame period), `:1575` (`coreset-single`), `:1579` (`declared_class`), `:1581` (`slice_of`), `:1584` (`familiarity`), `:1623–1624` (`game-download`, `game-client`), `:1627–1629` (library v0.2; it is v0.3), `:1640–1641` (the download, the Steam client). Nine rows or passages.

### §12.5 (`:1796–1808`)

The re-measurement of the training run's two values at 107 repeats, and their half-widths ±5.89 % and ±2.15 %, stand (`dataset/archetypes.yaml:1483`). What the section does with them — the RQ0 verdict, the second bless, the three judging files — is gone.

## A4. What it holds that no other live document states

Most of what binds is in a live document already: the one-pinned-CPU observation, the machine gate, the stability rule, the wake's definition, the exceptions, the untraced control and the choice of SWELL-KW in `docs/workload/measurement-overview.md` §1 and §3 to §8 and §11; the governing principle and the reason a job's end is not pinned in `docs/simulator/interpretation-contract.md` §2; why TIMER and not SLEEP in its §3; why demand is not held in its §7; the sysstat reversal in `docs/references.md:694–698`; why no public trace serves in `docs/workload/grounding-sources.md`, "The negative result". Those documents have stale passages of their own and are others' to survey.

No binding statement was found in this volume alone. Two reasons are found here and otherwise only in guidebook volumes that are under the same judgement, so they leave `docs/` if all of those leave:

1. **Why a single core** (`:140–161`): more cores take away the need to choose, so the effect is most visible on one; the reviewer's objection that real machines have eight or more; the three options weighed. `docs/simulator/interpretation-contract.md` §1 says the choice is ratified and points to the archive without the reason; `docs/research-proposal.md:742` and `docs/background-guide.md` state the limit only. `docs/guidebook/vol-03-the-research.md` §9.7 (`:3251–3312`) and its chapter summary (`:3371`, `:3378`) argue the point, as a weakness to be measured by adding lanes at a fixed demand per lane. The new direction keeps a single core as the main experiment (Phase 14 spec, opening paragraph), so the proposal needs this reason. Primary record: `_dev/archive/2026-08-23-design-meeting-open-questions.md`, Q1.
2. **Why a job runs its measured whole** (`:1097–1101`): a part of a job has no source for its size, and cutting the input would turn a grounded input into design. `dataset/README.md:171` states the rule without the reason; other volumes of this guidebook carry it (`02-the-archetype-library.md:1075`, `04-the-coreset.md:396`), so it is lost from `docs/` only if they leave as well. Primary record: 9.10 D17, `_dev/research/jioh/task-9.10-scenarios-timelines/changelog.md`.

Neither is a reason to keep the volume. Item 1 is a candidate row for the proposal. The search was by words, in English and Korean, over `docs/` and the READMEs; a reason worded otherwise could have been missed.

**Who points to it**, to be mended if it leaves: `docs/README.md:30` and `:184`; `docs/guidebook/dataset/README.md:5`, `:19` and `:23`; `docs/guidebook/dataset/01-the-big-picture.md:28`, `:1307`, `:1351`, `:1363`, `:1366`, `:1367`.

**Bears on decision 19 (the Backlog).** §12.6 (`:1810–1822`) describes four Backlog items as standing. Under decision 19 the hold-time and held-out-rows items are removed, and the naturalistic set and the unwanted jobs stay, written again.

---

# B. `docs/harness/harness-and-records-guide.md`

## B1. Judgement: gone

Its subject is the harness that turned a trace into `records`, and records into normalised scores, guards, grades and the RQ0 verdict (`:5`, `:70–72`). That harness was removed in sub-task 14.11 (its spec, decision 21) and is at the tag `harness-before-14.11`. The docs index already describes the guide so: "the harness before sub-task 14.11" (`docs/README.md:156`). It calls `docs/harness/metrics.md` its norm and says that document wins where they differ (`:5`); since 2026-12-31 that document defines none of the 12 primitives, the aggregates, the floor or the scores the guide explains.

A harness does exist, so the document divides:

- **Code that still exists**, in another form: the trace and its reader (chapter 3), what is read of the workload file (4), two of chapter 7's measures (§7.11, §7.12), the end of the window (9), the assumptions about the simulator (13), the mock simulator and the invocation (18), the runner (20). Chapter 2 is scheduling basics and describes no code.
- **Code removed in 14.11**: records (5, 6), the other ten primitives (§7.1 to §7.10), recognition rows (8), the hand fixtures (10 to 12), aggregates and scores (14), the scoring spec (15), the guard spec (16, all but two checks), the grader (17), the experiment spec and evaluator (19), the tree (21).

I put it on the gone side. The chapters and sections whose subject exists are about a fifth of the lines (333 of 1,558), and only chapters 2 and 3 and §7.11 survive with local corrections; the rest would be written anew. Nothing in it describes what the harness now does: the solo run, the harm and the share removed, a rule's best setting, the LLM's loop, the reading, the report per shape. A guide with those is a new volume, which decision 12 hands to the Backlog.

### Which module each chapter describes

| Module on `main` | What it does | Chapter that touches it |
|---|---|---|
| `reader.py` | streams the workload file, writes the solo views, reads the trace | 3, 4 (in part) |
| `primitives.py` | `input_latency`, `app_latency`, cycles, a job's time; stimulus guards | §7.11, §7.12, 9, the stimulus half of 16's `tick_count` row |
| `runner.py` | machine configuration, the runs of a file, the loop, solo runs, determinism | 18 (invocation), 20, 16's determinism row |
| `index.py` | what a file holds, from `dataset/build.index.json` | none |
| `reading.py` | answers against labels | none (8 and 17 describe the removed grading) |
| `scorer.py` | harm, removed, share, comparisons | none (14 describes the removed score under the same file name) |
| `report.py` | the tables | none (§19.5 describes the removed report) |
| `outputs.py` | CSV | none |

## B2. Chapters

| Chapter | Lines | Subject | Stands or gone | Stale |
|---|---|---|---|---|
| front matter, contents | 1–38 | what the guide is for | gone | most |
| 1 · the big picture | 40–72 | where the harness sits in the pipeline | stands | most |
| 2 · ground knowledge | 76–109 | CPU, running/ready/blocked, virtual time, programs | stands | some |
| 3 · the trace | 113–232 | event lines and how to read them | stands | some |
| 4 · the run file | 236–271 | what the harness reads beside the trace | stands | most |
| 5 · `(run file, trace) → records` | 275–294 | the Phase 5 function | gone | all |
| 6 · the shape of records | 298–414 | long format, 26 columns, `entity` | gone | all |
| 7 · the primitives | 418–729 | twelve metrics by example | gone, but §7.11 (667–697) and §7.12 (699–710) | most |
| 8 · recognition primitives | 733–788 | the recognizer's answer graded | gone | all |
| 9 · the observation window | 792–803 | `T_end` | stands, as the file's end | most |
| 10 · first mock by hand | 807–996 | `mock-p1a` from run file to CSV | gone (fixture removed) | most |
| 11 · second mock | 1000–1094 | late frames and skipped ticks | gone (fixture removed) | all |
| 12 · third mock | 1098–1156 | the three-stage chain | gone (fixture removed, no chain in the dataset) | all |
| 13 · assumptions about the simulator | 1160–1176 | seven assumptions | stands | most (rows 1 and 2 hold) |
| 14 · aggregate, normalisation, score | 1180–1252 | the score | gone | all |
| 15 · which score, file by file | 1256–1340 | the scoring spec | gone | all |
| 16 · guards | 1344–1359 | eight guards | gone, but determinism and the stimulus checks | most |
| 17 · the Layer 1 grader | 1363–1395 | grading the recognition log | gone | all |
| 18 · mock daemon and mock simulator | 1399–1417 | the invocation contract and two stand-ins | stands | most |
| 19 · experiment spec and RQ0 evaluator | 1421–1473 | the verdict as data | gone | all |
| 20 · runner and cache | 1477–1495 | running 19,425 runs | stands | most |
| 21 · the tree | 1499–1513 | folders | gone as written (7 of its folders are removed) | all |
| 22 · glossary; closing | 1517–1558 | 31 terms; what to read next | divides | most |

## B3. Passages to correct, for the chapters and sections whose subject stands

### Repeated through the document

| Case | Count | The case now |
|---|---|---|
| Backticked paths that no longer exist | 33 mentions of 29 paths (`:294`, `:331`, `:665`, `:671`, `:1002`, `:1182`, `:1238`, `:1258`, `:1262`, `:1331`, `:1340`, `:1346`, `:1365`, `:1369`, `:1395`, `:1417`, `:1423`, `:1473`, `:1505–1510`) | at the tag `harness-before-14.11` |
| RQ0 | 25 lines | removed |
| The recognizer and the mode | 33 and 24 lines | the LLM's nice values (`docs/data-contracts.md` §5, §7) |
| Core files as examples (`c2-p1a`, `c1-media`, `c1-gaming`, …) | throughout | ids are `<application>--<jobs>--<level>` (`dataset/README.md`, The files) |
| The game's frame chain | 21 lines name the game | not in the dataset |
| 박이안 | 2 lines (`:788`, `:1428`) | decision 13 of the 14.12 spec |

### Chapter 1

| Lines | States | Now |
|---|---|---|
| 42–55 | one pass: 51 files → recognizer and validator → config schedule and log → simulator → records → scores → report | index and file → daemon (schedule, record) → simulator (trace) → measures → report; under an LLM condition the daemon and the simulator take turns (`harness/README.md:5–9`; `docs/data-contracts.md` §5, rule 7) |
| 59 | the recognizer sees names, counts and the focus | one line a process with `pid`, parent, name, command line, its own nice and policy, and the focus (`docs/data-contracts.md` §5) |
| 60 | the simulator sees only programs | it also reads the process table's `pid`, `ppid`, `nice`, `policy` and times (`docs/data-contracts.md` §4, run file) |
| 61 | the harness reads the true mode | it reads each job's label, and what a file holds from `dataset/build.index.json` (`harness/tools/harness/index.py`) |
| 65–72 | recognition graded (Layer 1), performance measured (Layer 2), into one `records` file, then gate | the measures, the harm and share, and the reading, which enters neither (`docs/harness/metrics.md` §4, §7, §8) |

### Chapter 2

| Lines | States | Now |
|---|---|---|
| 80 | a program is a task | a task is one thread; a process has many (`dataset/README.md:87`) |
| 90 | the algorithm is one of MLFQ, EDF, LOTTERY, FIFO and the config its knobs | one scheduler, EEVDF; the knobs are each process's nice value and policy (`docs/data-contracts.md` §7) |
| 94–103 | six commands | `WAIT_UNTIL` as well (`dataset/schema/workload.schema.json:397`) |
| 105, 107 | a player as `LOOP { TIMER → RUN }`; `c1-media`, `c2-p1a` examples; `timer:` and `event:` channels for an application's own wakes | the applications replay recorded threads, on `input:`, `app:`, `event:` and `cycle:` channels; mpv's frames start at `cycle:` wakes (`docs/harness/metrics.md` §4.3; `reader.py:203`) |

### Chapter 3

| Lines | States | Now |
|---|---|---|
| 121–126 | the header's four fields, condition `fixed` | `base_slice_us` and `context_switch_us` are required as well (`reader.py:44`) |
| 128 | eight event types | nine, `process_end` the one missing here (`reader.py:26–36`; `docs/data-contracts.md` §9) |
| 158 | the keystroke's service read from two times | holds |
| 184–188 | the harness cross-checks `deadline` lines | the line is still read for form; no measure uses it (`primitives.py`, `_follow`) |
| 190–205, 219 | `config_applied` carries `algorithm` and `provenance`; the four provenances | it carries `t`, `index`, `ignored`; an entry has no provenance (`reader.py:34`; `docs/data-contracts.md` §7) |
| 207–213 | the timer channel holds one wake, `wake_drop` names a dropped one | holds (`primitives.py:63`); for a replayed application a timer-started run of its input-serving thread comes on `app:`, with depth (`docs/data-contracts.md` §14, 2026-11-30) |
| 232 | `ready_wait` introduced | no such measure |

### Chapter 4

| Lines | States | Now |
|---|---|---|
| 238 | the run file has no ground truth; four things are read from it | the harness streams the whole workload file: length, process table, labels, focus, the wakes and WAITs of the threads it follows (`reader.py:328–453`) |
| 242–251 | `T_end`, the latest pinned time | `meta.duration_us` (`reader.py:451`; `docs/data-contracts.md` §4, the file's end) |
| 253–259 | chain topology; demand | neither is read |
| 263 | six channel kinds, and the stimulus check | kinds are `input`, `hop`, `edge`, `app`, `apphop`, `cycle`, `timer` and the rest by name (`reader.py:203–212`); the check is `primitives.py:182` and `:281` |
| 267–271 | the config schedule as a third input, for `switch_window` | the measures read no schedule; the runner hashes one to skip a repeated run (`reader.py:470`) |

### §7.11 and §7.12

| Lines | States | Now |
|---|---|---|
| 669–687 | the worked example: three keystrokes, latencies 0, 3,000 and 5,000 µs | holds under the present code where the application serves its own keystrokes; run through `primitives._follow` and `_latency` for this survey it gives the same three values, sum 8,000. The fixture it cites is removed |
| 693 | the k-th keystroke is served by the same task's k-th input line | by the **input-serving thread's** k-th line, which may be another thread than the one the keystroke wakes (`docs/harness/metrics.md` §4.1; `reader.py:422–441`) |
| 687, 697 | grounded on a threshold; aggregated at P99 | no threshold; a run's number is the sum (`docs/harness/metrics.md` §4.5, §4.6) |
| 695 | censored at the earlier of the task's end and `T_end`; figures of `c2-p1a` | the rule holds (`primitives.py:165–185`); the figures are of removed files |
| 701–708 | an application with no keystrokes measured from `timer:` and `event:` wakes, a dropped wake given a row | measured from its `app:` wakes alone, none dropped (`docs/harness/metrics.md` §4.2) |

### Chapter 9

| Lines | States | Now |
|---|---|---|
| 794–799 | `[0, T_end]`, the latest pinned time | `[0, meta.duration_us]` |
| 798 | a job still running is "not completed" | a job with no `process_end` refuses the run (`primitives.py:243–246`) |
| 801 | no document fixes where a run ends; stopping is advice | the contract fixes it (`docs/data-contracts.md` §4, §7) |
| 803 | `T_end` is the end of labelled time | labels are of jobs, not of time |

### Chapter 13

| Lines | States | Now |
|---|---|---|
| 1166, 1167 | rows 1 and 2: a zero-wait `ready` line; wakes queue with depth, one on `timer:` | hold (`docs/harness/metrics.md` §12, items 1 and 2), their examples in chapters 11 and 12 removed |
| 1168 | row 3: a deterministic order at one instant | a rule of the contract (`docs/data-contracts.md` §9), no assumption of the measures |
| 1169 | row 4: `deadline` lines | nothing rests on them |
| 1170–1172 | rows 5 to 7: the boost timer, the drain, same-algorithm entries | no object under EEVDF |
| — | absent | items 3 to 6 of `docs/harness/metrics.md` §12 |

### Chapter 18

| Lines | States | Now |
|---|---|---|
| 1401 | named flags, outputs at given paths, exit code, byte-identical twice | holds (`docs/data-contracts.md` §11, the mechanics) |
| 1403–1409 | the daemon's flags `--telemetry`, `--driver-table`, `--boot-default`, `--out-log`, `--seed` | `--condition` with its settings, `--out-schedule`, `--out-record`, and for an LLM condition the store, model, effort, sample, `--schedule-in`, `--trace` (`runner.py:143–161`, `:225–247`). The simulator's three flags are unchanged |
| 1411–1413 | a mock daemon for `fixed`, `oracle`, `random` | none; the suite runs `daemon/daemon.py`, and `scripted_daemon.py` answers in the model's place (`harness/tools/tests/mocks/README.md`) |
| 1415 | the mock simulator does not model scheduling and gives every condition one score; a replay mode | it schedules by weight, so values have an effect, and is not EEVDF; no replay mode (same README) |
| 1417 | `make smoke`, 4 h 50 min; verdict `invalid`; `harness-smoke.yml` | no such target or workflow; `make test` runs six files to the end (`harness/Makefile`) |

### Chapter 20

| Lines | States | Now |
|---|---|---|
| 1479–1483 | an experiment spec unfolded to 19,425 runs | a plan on `run.py`'s command line; the runs of a file by condition and setting (`runner.py:108–188`) |
| 1487 | every program run twice and compared | holds, while `repeat` is true (`runner.py:78`, `:242–246`, `:258–261`) |
| 1487 | the trace kept gzipped, records beside it | the trace is deleted once measured, its hash kept (`runner.py:284–287`) |
| 1491 | an execution cache and a results cache; equal schedules still run apart | a file whose key is unchanged is not run again (`runner.py:383–398`); equal schedules are one run (`:280–283`); solo runs are kept per situation (`:349–380`) |
| 1495 | `runner.yaml` uncommitted, with the programs' commands and versions | holds (`harness/runner.example.yaml`) |
| 1495 | `heavy_workers`, `run-times.csv`, the run names, `aggregates.csv` and the rest | `--workers`; `<runs_dir>/<plan>/<file>/measures.json` and the tables of `report.py` |

### Chapters 16 and 22, the parts that stand

- Chapter 16: `:1353` (determinism) stands in `runner.py:201–204`. Of `:1355` (`tick_count`) the stimulus checks stand in `primitives.py:156–159`, `:175–184`, `:281–284`; the chain and `deadline` checks are gone. The present list is `docs/harness/metrics.md` §9.
- Chapter 22: of 31 terms, lane, runnable, blocked, occupancy interval, preempt, exogenous/endogenous and query point keep a meaning (query point changed: a listed process starts or ends, or the focus moves); "job" (`:1528`) now means one start of a program and no longer a periodic cycle; "condition" (`:1548`) lists the removed eight. The rest are of removed things.

## B4. What it holds that no other live document states

Nothing the new direction needs is stated here alone: the definitions are in `docs/harness/metrics.md`, the formats in `docs/data-contracts.md`, the use in the harness's READMEs, scheduling basics in `docs/background-guide.md` and volume 1 of the research guidebook.

Three explanations are found in no live document and could serve the Backlog's guide of the new harness; each is at the tag if the document leaves:

1. the worked example of queued keystrokes (`:671–687`), which shows why the response is measured from the keystroke and not from the `ready` line. `docs/harness/metrics.md` §4.1 and `docs/data-contracts.md` §9 state the rule with no numbers;
2. the same application traced event by event in plain words (`:217–230`);
3. what goes wrong without the zero-wait `ready` line (`:1053`), told of a TIMER; the harness rests on that line for cycles and keystrokes today (`docs/harness/metrics.md` §12, item 1), where no reason is given.

**Who points to it**, to be mended if it leaves: `docs/README.md:88` and `:156`; `docs/workload/coreset-guide.md:49` and `:1260`. `harness/CHANGELOG.md:261` names it in a dated entry. The 14.11 spec (decision 24) hands the guide to 14.12 by name.

---

# C. Found beside the two documents

- `docs/guidebook/dataset/README.md` is stale with the volumes it lists: seven volumes, 51 core files, 29 entries (`:5`, `:13`, `:14`, `:16`), and a reading order that ends at volume 8 (`:23`). It follows the judgement of the other volumes.
- `dataset/sources.yaml` holds ids that nothing else under `dataset/`, `harness/` or `daemon/` names, by a word search of the tracked files: `lavd-ossna24`, `cpsmark-tbench23`, `pcmark10`, `sysmark30`, `steam-downloads`, `steamos-refresh`, `feral-gamemode`; `gonzalez-chi04` and `tuned` are named beside it only in `harness/CHANGELOG.md`. The file is not one of the manifest's 31 inputs, so an edit to it moves no hash.
- `dataset/README.md:167` and `:174` point to a freeze rule of "all three owners" and to `docs/harness/metrics.md` §11 for the TIMER-first rule; §11 of that document is now "What fixing means".
