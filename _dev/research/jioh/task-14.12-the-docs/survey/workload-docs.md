# Survey — the workload documents, the interpretation contract and `dataset/README.md`

For the work list of sub-task 14.12 (`_dev/docs/spec/jioh/task-14.12-the-docs.md`, decision 21; decisions 10, 12, 15 and 20 bear on these files). Read on 2027-01-01 at commit `be619052`, each of the ten documents whole. Nothing was edited, built or compiled. Run read-only: the stability ledger's script, a script that lists which compile path each entry takes, and a count of the instructions and channels in the 30 compiled files kept in `dataset/build/shapes-single/` (of the 5,618).

Short names used below:

| Short name | Path |
|---|---|
| library | `dataset/archetypes.yaml` |
| lists | `dataset/lists.yaml` |
| rule | `dataset/shapes.yaml` |
| index | `dataset/build.index.json` |
| compiler | `dataset/tools/wlc/compiler.py` |
| threads | `dataset/tools/wlc/threads.py` |
| compose | `dataset/tools/wlc/compose.py` |
| process table module | `dataset/tools/wlc/process_table.py` |
| linter | `dataset/tools/wlc/linter.py` |
| schema | `dataset/schema/workload.schema.json` |
| contracts | `docs/data-contracts.md` |
| metrics | `docs/harness/metrics.md` |
| 14.9 spec | `_dev/docs/spec/jioh/task-14.9-the-eleven-shapes.md` |
| material spec | `_dev/docs/spec/jioh/task-14.5-to-14.8-the-datasets-material.md` |

A row with an id (A1, B1, …) is one stale passage; repeats of one fact in one document are grouped in one row with their lines. "Stale" counts are of these rows, not of lines.

## Summary

| Document | Lines | Status header | Fit | Stale passages in standing sections |
|---|---|---|---|---|
| `docs/workload/archetype-plan.md` | 127 | normative | subject stands, most of the text stale: written again | 26 |
| `docs/workload/building-plan.md` | 250 | normative | subject stands in another form, most of the text stale: written again (the alternative is stated in §2.1) | 22 |
| `docs/workload/measurement-overview.md` | 228 | draft | subject stands: a pass against the code | 24 |
| `docs/workload/scenario-catalog.md` | 36 | normative | subject gone | 3, in the one note that stands |
| `docs/workload/grounding-sources.md` | 90 | normative | subject stands, most of the text stale: written again | 15 |
| `docs/workload/source-vetting.md` | 198 | record | a record of the earlier direction | not counted, a record |
| `docs/workload/coreset-guide.md` | 1,261 | draft | subject gone | 13, in the sections whose mechanism survives |
| `docs/workload/ground-truth-criteria.md` | 85 | normative | no disagreement with the lists | 0 |
| `docs/simulator/interpretation-contract.md` | 79 | normative | subject stands: a full pass; §6, §7 and most of §4 are replaced, not corrected | 27 |
| `dataset/README.md` | 194 | none | subject stands: a pass against the code | 14 |

## 0. Facts of the code that several documents miss

Each is used below by its letter.

- **(a) Most entries are not compiled from their tables.** 18 of the library's 32 entries carry `params.threads`, and a file compiles such an entry to one task per recorded thread (compiler 224–225, 295–306; threads 1–48; contracts line 80). The 18: the ten applications `office-writer`, `code-editor`, `mail-client`, `web-browser`, `image-editor`, `video-editor`, `video-player`, `audio-player`, `video-call`, `chat-client`; `code-editor-build-output`; `compositor-shell`; and the jobs `cpu-batch` (its `kdenlive_render` binding alone), `file-archiver`, `video-transcoder`, `incremental-backup`, `incremental-backup-button`, `snap-refresh`. Compiled from tables in the files the rule gives: `renderer-hidden`, the two builds, the training run, the upgrades, the package lists' refresh, the module builds, and the index.
- **(b) No file the rule gives holds a TIMER or a LOOP.** TIMER is written by one function, for an entry with `cycle_run` and no replay (compiler 430–454, reached at 465–467); the three entries with `cycle_run` all replay. No compile path writes LOOP. In the 30 kept files the instructions are RUN, SLEEP, WAIT, WAIT_UNTIL, WAKE, FORK and EXIT, WAIT_UNTIL the commonest wait. The schema and the linter still admit TIMER and LOOP (schema 351–368, 451–483; linter 371–378).
- **(c) The channels.** In the 30 kept files: `input:`, `input:…@<waker>`, `app:`, `app:…@<waker or in>`, `cycle:`, `event:` and `event:…@<waker>`, `timer:`, `job:`, `children:`. `timer:` is the hidden renderers' alone.
- **(d) `dataset/stimulus/` is read by no compile path the rule reaches.** The compiler reads a stimulus stream in `_measured_unroll` alone (compiler 381–389, 511–529), and the five entries that name one all replay their recorded threads, whose keystrokes are the recording's own (threads 400–431). The linter checks that the files exist (linter 117–125) and the manifest pins them as inputs (`dataset/tools/compile.py`, `input_files`).
- **(e) No file the rule gives replays a launch.** Every application arrives at 0 s (compose 246) and a launch is replayed only after 0 s (compiler 569; threads 169). `dataset/launch/` holds nine files and the thread streams hold a `launch` phase for eight entries; neither is reached.
- **(f) No entry and no task carries a scheduling class.** The linter refuses `declared_class` (linter 55–56) and the schema has no such field (schema 207–258, 285–306). Nice and policy are the process table's (schema 157–170; process table module 285–291).
- **(g) No lane scaling.** Every entry's `scalable` is an empty list, and no code in `dataset/tools/wlc/` reads the field but the required-field check (linter 23–25). `single` is left as the mode's name (compiler 40).
- **(h) Removed from the library with the lists:** `game-task-chain`, `game-client`, `game-download`, `game-download-idle` and `cpu-batch`'s `spoof` (contracts line 720; lists 33–37). **Added since the documents were last written:** `code-editor-build-output`, `package-upgrade-typed`, `package-lists-update`, `module-build-orchestrator-typed`, `module-compiler-child-typed`, `incremental-backup-button`, `snap-refresh`. 29 − 4 + 7 = 32.
- **(i) Gone from the tree:** `dataset/timelines/`, `dataset/tools/derive.py`, `dataset/tools/generate.py`, `wlc/deriver.py`, `wlc/estimate.py`, `tools/tests/test_coreset.py`, `dataset/grids.yaml`, `dataset/variants.yaml`, `dataset/tuning-set.yaml`, `harness/experiments/rq0-gate.yaml`, `harness/tools/harness/grader.py`, `daemon/driver-table/`.

---

## 1. `docs/workload/archetype-plan.md`

### 1.1 Subject and fit

It describes `dataset/archetypes.yaml` and the lint over it; both are there. **Its subject stands and most of the text is stale: written again.** The ground: the definition of an entry (one task, a merged event stream) is no longer how 18 of 32 entries compile (fact a); the inventory lists four entries that are gone and lacks seven (fact h); the frame chain, the spanning check over S1–S18 and the lane scaling are gone; `declared_class` is required in the text and refused by the lint (fact f).

What still holds, checked against the library: every numeric a distribution object with `source` and `sampling`; the quantile table's form; lifetimes; `binding_params` names only; the multiplicity rule's emergent and static kinds; `validation_stats` and `modeling_notes` required; `meas-pending` rejected; each campaign tag mapped to a release.

`dataset/archetypes.yaml` lines 4–34 name this document as its "normative writing plan" and cite its §2, §3 and §5 and its OQ-5. That file is pinned by the manifest (decision 20), so section numbers that move leave those pointers behind.

### 1.2 Sections

| Section | Lines | Stands or gone | Stale |
|---|---|---|---|
| Header and introduction | 1–4 | stands | some |
| 1. What an archetype is | 6–31 | stands | most |
| 2. Two-tier grounding | 33–39 | Tier 1 stands; Tier 2 gone | most |
| 3. Multiplicity | 41–48 | stands | most |
| 4. The inventory: opening | 50–52 | stands | all |
| 4, applications and session processes | 54–75 | stands | most of the opening, some of the table |
| 4, batch jobs | 77–90 | stands | some |
| 4, builds | 92–99 | stands | some, by omission |
| 4, the frame chain | 101–103 | gone | all |
| 4, spanning check | 105–107 | gone | all |
| 5. Schema fields and linter rules | 109–118 | stands | some |
| 6. Open questions | 120–127 | stands as closed answers | some |

### 1.3 Stale passages

| Id | Lines | States | The code |
|---|---|---|---|
| A1 | 4 | the document expands §2 of `building-plan.md` | that document's own fit is in §2 below; the rule and the lists are the layer above the library now (rule 1–3) |
| A2 | 8 | for most entries one task, a measured application's whole process tree merged into it; `game-task-chain`'s members | facts a and h |
| A3 | 12–22 | six primitives, WAIT on a timer or event channel, input, chain, job or children | WAIT_UNTIL is an instruction of its own (schema 387–403); `app:` and `cycle:` channels (fact c); no chain |
| A4 | 24 | TIMER is the playback and call entries' and the chain head's; every wake of an application a WAIT at a time sampled from its gaps | fact b; a replayed wake stands at its recorded time (threads 21–43); a cycle start waits on `cycle:` (threads 37–39, 573–582) |
| A5 | 27–28 | `audio-player` becomes a TIMER/RUN loop; a lognormal for the game chain's run | as A4; no entry carries a lognormal |
| A6 | 29 | `game-task-chain` has no referee; every measured entry compiles at the wake rate it carries, by the fidelity test | all 32 entries have `referee: meas-ci`; the tests build the table path by taking `threads` out of the library (`dataset/tools/tests/conftest.py` 26–40), which 18 entries do not take in a file |
| A7 | 31 | names bound in the timelines; meaning a segment-label concern | a process's name is the desktop record's (process table module 13–16, 94–103); no segments (`dataset/tools/wlc/timeline.py` 62–63) |
| A8 | 35 | 28 of 29 entries measured, one from the LAVD talk | 32 of 32 `category_source: meas` |
| A9 | 37 | the inventory spans S1–S18 | no file, list or tool names a scenario; coverage is now the lists' (lists 39–377) |
| A10 | 39 | two observation venues | one: every entry is a campaign on the same CPU model |
| A11 | 43 | a count is bound in the timeline; `c1-browsing`'s four renderers; `chain_length` | the count is the rule's (rule 18–19), a job's bindings the lists' (`bind`, `bind_source`) |
| A12 | 45 | the recognizer sees the spawn table's names and counts | a child started mid-run is in nothing the LLM or the rules are shown (contracts 300, 375) |
| A13 | 46 | `c1-browsing`; every value a timeline binds | as A11; `count: 4` and its two sources hold |
| A14 | 48 | the recognizer sees each name with its count, and a count change fires a query | no count and no folding by name (contracts 369, 379) |
| A15 | 50, 52 | 29 entries, v0.2, grouped by compile path; "shown as" the name the core files bind | 32 entries, v0.3 (library line 1); fact a |
| A16 | 56 | the merged stream, its operations, heavy runs and launch phases; one periodic job per cycle | true of the tables, which the file does not use for the replayed entries; ten launches there, nine now, none reached (fact e) |
| A17 | 71 | `game-client` | gone; `code-editor-build-output` is missing from the table |
| A18 | 83 | `cpu-batch`'s `spoof` and `c6-spoof` | gone |
| A19 | 85, 86, 88, 90 | `game-download`, `game-download-idle`; `file-indexer` and `incremental-backup` "declared `idle`" | the two are gone; the values are the processes' own, in the process table: nice 19 and `idle` on the miner, `idle` on `deja-dup --backup --auto` (`dataset/desktop.yaml`, `jobs`) |
| A20 | 81–90, 94–99 | eight batch entries, four build entries | four batch entries missing (`package-upgrade-typed`, `package-lists-update`, `incremental-backup-button`, `snap-refresh`) and two build entries (the `-typed` module pair) |
| A21 | 111 | `declared_class`; constructors `chain`, `batch-loop`, `module-build`; `scalable` as what the lane-scaling pass may transform; the list of stream params | facts f and g; `chain` gone; `threads`, with its `deliver`, `serve`, `cycle`, `program` and `blocks`, is not in the list (contracts 80) |
| A22 | 114 | `wineserver` a member of the chain | gone |
| A23 | 115, 116 | the index bound in `c1-indexing`, `c2-p1b`, `c7-indexing`; the `steam` download | the files and the entry are gone; that `program` chooses the tables holds (compiler 583–599) |
| A24 | 118 | the lint rejects an entry missing `declared_class` or with one outside its set | the lint rejects an entry that has one (linter 55–56); the other rules listed hold (linter 38–177, 284–315) |
| A25 | 123, 124 | the call is one periodic job per audio cycle; `chat-client` and `game-client` their own entries | the call is its recorded threads, its cycle a `cycle:` wait; `game-client` gone |
| A26 | 126, 127 | the lognormal convention for the chain; TIMER closes the grammar's gap | as A5 and A4 |

---

## 2. `docs/workload/building-plan.md`

### 2.1 Subject and fit

It describes how the dataset's pieces compose and in what order it is built. That subject exists: the composition is `dataset/shapes.yaml` with `dataset/lists.yaml`, read by compose. What the document states as the composition — an authored core set of 51 files in C1–C7, a scenario catalogue, recipes that derive files, a naturalistic set, a build order that leads to the RQ0 gate — is gone (facts h, i). **Written again.**

The alternative, for the work list: each part that stands is also owned by another document. §2's inventory by `archetype-plan.md` §4; §6 by `archetype-plan.md` §5 and `dataset/README.md` lines 169 and 172; §7 by `measurement-overview.md`. If the rule of composition is given a document of its own, nothing is left here that no other document holds, and the fit becomes "subject gone". The composition is described today only in `dataset/README.md` and the 14.9 spec (§11 below).

Pinned files cite it: library line 6 (§1–§2) and linter line 1 (§6).

### 2.2 Sections

| Section | Lines | Stands or gone | Stale |
|---|---|---|---|
| Header and introduction | 1–4 | stands | most |
| 0. Design tension and the two sets | 6–28 | gone | all |
| 1. Three-layer architecture | 30–46 | the library and the compile stand; the catalogue and the authored timelines are gone | most |
| 2. The archetype library: opening | 48–52 | stands | none |
| 2.1 Inventory | 54–103 | stands | most |
| 2.2 Rules | 105–110 | stands | most |
| 3. The core set, C1–C7, counts, balance, mixtures | 112–174 | gone | all |
| 4. The naturalistic set | 176–187 | gone as written: the Backlog item stays for another use, how often a shape occurs (14.12 spec, decision 19) | most |
| 5. Build order | 189–208 | gone | all |
| 5a. Lane scaling and the demand budget | 210–215 | lane scaling gone; demand reported and not held stands | most |
| 6. Provenance manifest and linter | 217–224 | stands | some |
| 7. Measurement campaign | 226–234 | stands | some |
| 8. Standing rules | 236–242 | stands in part | some |
| 9. Remaining open before schema freeze | 244–250 | gone: items 1, 2 and 3 closed or of the earlier direction, 5 answered by contracts §5 rule 7; item 4, the submission-time pins, stays true of `docs/references.md` | most |

One fact inside the gone §3 still grounds the dataset and would be lost with it: lines 116, the browser's window of five tabs from `glam` and one renderer a tab from `meas-ci:desktop:2026-10-04`, the count a floor. The rule cites both (rule 16–19) and contracts line 184 states it.

### 2.3 Stale passages in the sections that stand

| Id | Lines | States | The code |
|---|---|---|---|
| B1 | 4 | consolidates Q7, the vetting, the scenario catalogue | the composition rests on the 14.9 spec and the material spec |
| B2 | 32–42 | three layers: library, scenario catalogue, timelines at `dataset/timelines/coreset/` | library, lists, rule; a timeline is written per file by compose (compose 239–260) and kept nowhere |
| B3 | 44 | timelines authored by hand with segments and labels, recipes with nine ops, `make dataset` derives and compiles, `c2-p1` invariants | no segments (`timeline.py` 62–63); no deriver; `make dataset` composes, compiles, lints and hashes (Makefile 5–6). Byte-identity and the manifest's pins hold |
| B4 | 46 | timelines reference scenarios and archetypes by id; C5 by "same archetype, different name" | a task names its entry of the lists (`timeline.py` 109–111; process table module 69–86); a name is the record's. That behaviour values live in the library holds |
| B5 | 54, 56 | 29 entries, one grounded on LAVD, three of class `idle` | facts f and h |
| B6 | 58–73 | the table of 16, with a scenario column and `game-client` | `code-editor-build-output` missing; no scenarios |
| B7 | 75–85 | the table of 8, with `spoof` and the downloads | as A18, A19, A20 |
| B8 | 87–93 | the table of 4 | the `-typed` module pair missing |
| B9 | 95–101 | the frame chain, and the chain's wiring at the end of 101 | gone. The compile family's grounding in 101 stands |
| B10 | 103 | `meas-pending` rejected in the timelines' bound values | checked in the lists' and the rule's bound values (`dataset/tools/lint.py` 31; linter 203–209) |
| B11 | 107–110 | the scenario catalogue names archetypes; C5 and C6; 29 entries against 18 scenarios | as B2; 32 entries against 10 applications and 20 jobs |
| B12 | 214 | one entry is lane-scaled, with a CI test for it | fact g; that test is gone. `test_single_is_the_only_mode` is there (`test_invariants.py` 89) |
| B13 | 215 | utilization per file and per ground-truth segment, `wlc/estimate.py`, the C1–C7 classes and figures, the gate's g | one figure per file, the tasks' CPU over the file's length (compiler 133–141); `demand` per file in the manifest holds `bytes`, `demand_class`, `duration_us`, `utilization`; class `oversubscribed` with a job, `calibration` without (compose 255–256) |
| B14 | 220 | the lint reads each task's bound values in the timelines; `c1-compile`'s `parallelism_cap` 8 is `design` | the lint reads the lists and the rule (linter 203–209); `parallelism_cap` is `convention` (lists 125, 137, 235, 261, 345). The same document has `convention` at line 101 |
| B15 | 222 | campaign tags the data carries | holds; the files read are the library, the lists and the rule (`dataset/tools/lint.py`) |
| B16 | 223, 224 | the freeze and the payoff are of the timelines' bound values | as B10 |
| B17 | 230 | which workflow grounds which entry: `game-download`, `game-client`, nine applications | 27 campaigns are mapped; `background:2026-12-27` (five jobs), `interactive:2026-12-27` and `:2026-12-27b` are not named. The pinning, the trace and the taskstats listener hold |
| B18 | 230 | the game chain's thread names, the tier-4 and tier-5 substitutes, the spoofs | gone |
| B19 | 234 | the core set's segment durations; `c6-dual`'s 688 s; gaming validation against LAVD | gone. In their place, user behaviour taken from studies: the 9.1 s stay (rule 61), the three operations' rates (rule 68–74) from `swell-icmi14`, `karagiannis-www09`, `mark-chi16`, `lafreniere-uwtr09` |
| B20 | 238 | names only in the workload schema, no executable paths | every listed process carries `cmdline`, required (schema 123–130, 153–156) |
| B21 | 241 | record and replay cache, deployment cache, Layer 1 | of the earlier daemon |
| B22 | 242 | canonicalization, query points and the cache key | a query point is contracts §5, rule 6 |

---

## 3. `docs/workload/measurement-overview.md`

### 3.1 Subject and fit

It describes how the library's values were measured: the campaigns, `dataset/tools/meas/`, the stability rule, the releases. All are there. **Its subject stands and a pass against the code corrects it**, the largest of the passes: three sections need new content and not only corrections — §3 and §5 for the per-thread streams, §9 for seven entries and their campaigns.

The method sections (the job, the repeat, the stability rule, the validity checks, the literature) agree with `dataset/tools/meas/`.

### 3.2 Sections

| Section | Lines | Stands or gone | Stale |
|---|---|---|---|
| Header and introduction | 1–4 | stands | some |
| 1. Principles | 6–10 | stands | none |
| 2. The measured archetypes | 12–26 | stands | some |
| 3. From a run to a value | 28–43 | stands | some |
| 4. How a job resembles real use | 45–54 | stands | some |
| 5. What a run is turned into | 56–66 | stands | some, and the per-thread streams absent |
| 6. The stability rule | 68–80 | stands | none found |
| 7. The exceptions | 82–96 | stands | some; the ledger all |
| 8. Checks and controls | 98–107 | stands | some |
| 9. Campaigns at a glance | 109–166 | stands | some, mostly omission |
| 10. Literature | 168–204 | stands | some |
| 11. What the values claim | 206–216 | stands | half |
| Where to go deeper | 218–228 | stands | none |

### 3.3 Stale passages

| Id | Lines | States | The code |
|---|---|---|---|
| M1 | 4 | 28 measured entries, all but the game chain | 32, all |
| M2 | 20, 21 | `game-download`, `game-download-idle`, `game-client`, the Steam subjects | fact h; the seven added entries are absent from the table |
| M3 | 24 | the compiler turns the components and tables into one explicit event stream per task | fact a; true of `renderer-hidden` alone among the applications |
| M4 | 26 | three entries carry the class `idle`, every other `normal` | fact f |
| M5 | 30–38 | the fold-in writes the library; wlc draws each task's stream | a second fold-in writes the per-thread streams (`dataset/tools/meas/thread_fold_in.py`), registered in `dataset/thread-streams.yaml` and replayed (threads 1–43) |
| M6 | 43 | where a fold-in writes | as M5 |
| M7 | 50 | an operation is carried as the mean over its run; Kdenlive's preview render among the operations | a file replays one recorded operation (threads 179–202); the preview render is in no file (rule 68–74; 14.9 spec, decision 16) |
| M8 | 51 | the Steam client measured with its window shown, and a game covering the window | gone from the library |
| M9 | 52 | SteamCMD's depot over a link shaped to 121.0 Mbps | that job is gone; the same shaped link serves `package-lists-update` and `snap-refresh` (their scopes) |
| M10 | 53 | the launch measured for ten entries and replayed by a task a file starts mid-file; the game chain always steady | nine entries; fact e |
| M11 | 61 | component identity of `chat-client` and `game-client` | `game-client` gone |
| M12 | 64–66 | two directories of streams the compiler replays, 13 files, all inputs of the core manifest; ten launch phases | three SWELL-KW files and nine launch files pinned; facts d and e. What a file replays is a third set, the per-thread streams, 18 entries, not named here |
| M13 | 86–92 | the exceptions by class: `game-client` in two rows; `cpu-batch`'s earlier ±27.3 %; `code-editor` by one component | missing: `package-lists-update` (block per run ±9.43 %) and `snap-refresh` (±16.65 %, ±23.82 %), whose spread is the network's and the server's; `code-editor-build-output` typed into, where the recorded input runs out (40 of 78 values hold the tolerance, its scope). `code-editor` has 15 values under "between sessions" in the ledger |
| M14 | 94 | the values that pass by the 1 µs floor: `game-download`, two Steam threads | the ledger now lists `incremental-backup-button` and `package-upgrade-typed` with the rest |
| M15 | 96 | the ledger read 2026-10-17: 406 values, 369 met, 37 under a class, 2 rare events, no value failing without a class | the script run on 2027-01-01: 640 values over 32 entries; 544 met, 9 by the floor; 6 sparse, 36 between sessions, 41 recording runs out, 10 machine; 1 rare event; **3 unresolved, a failing value with no class, all three `image-editor`'s** (its event part of `gimp` in the operation, run mean ±15.95 %). The widest carried is still ±61.28 %. The script reads the first campaign of `code-editor-build-output` and not the typed-into one (`campaign/editor-typed-build/`) |
| M16 | 102 | the untraced control covers all but three later sets of phases | the phases of `interactive:2026-12-27` and `:2026-12-27b` are later too; `game-client` among its subjects |
| M17 | 106 | the spans read against core files `c3-workday`, `c3-creation`, `c1-transcode`, `c6-dual` | files gone; the rule's files last 74 s to 22,840 s (manifest, `demand`), a lifetime covered by slices drawn one after another from the repeats (threads 144–162) |
| M18 | 107 | the compiled stream does not keep the order of a component's gaps or components waking together; the dispersion figures | true of a table-compiled entry. A replayed entry keeps each repeat's own times; the figures are of the earlier compile. The four hidden renderers drawn apart holds |
| M19 | 113–136 | the table of repeats: `game-download` and `game-client` rows | the two gone; seven missing: `code-editor-build-output` 30 and 30, `package-upgrade-typed` 11, the `-typed` module pair 21, `incremental-backup-button` 12, `package-lists-update` 24, `snap-refresh` 9 (each `validation_stats.run`) |
| M20 | 138, 140–164 | the releases of the campaigns the library and the timelines carry | `dataset/meas-releases.yaml` also maps `meas-ci-background-2026-12-27`, `meas-ci-interactive-2026-12-27`, `meas-ci-interactive-2026-12-27b` and `meas-ci-interactive-2026-10-31`; the 18 `threads-*` releases of `dataset/thread-streams.yaml` are in no table; rows 148 and 149 name removed entries |
| M21 | 166 | the class census grounds the entries' declared class | the values are the desktop record's (material spec, decision 19); the census names a process with no counterpart there (`dataset/desktop-map.yaml` 15–16) |
| M22 | 199, 204 | the download's link rate; Steam's content system | as M9 |
| M23 | 210, 216 | no core file carries the desktop session beside an application; the core set's compositions are design | every file lists the session's 103 processes, with no thread but where a job is one of them; every combination the starts admit is a file, none chosen (14.9 spec, decisions 4 and 5) |
| M24 | 214, 215 | nice is not carried and the class is; `c2-p2a` and its pair; the strict idle class, `background.slice` and the headroom | nice and policy are in the process table; an `idle` thread has the weight 3 and no strict band (contracts 471); no CPU is divided by cgroup (contracts 438). What stays a limit: one value per process, a thread of another value not told apart (material spec, decisions 19 and 20) |

Not checked: the share of jobs that drew the accepted CPU (72) and the coverage simulation (76), which would need the campaigns of 2026-12-27 added to be of "the campaigns behind the dataset's values".

---

## 4. `docs/workload/scenario-catalog.md`

### 4.1 Subject and fit

It lists the scenarios S1–S18 and the process names the 51 core files bind, each with a source for its existence. **Its subject is gone.** No file, list, rule or tool on `main` names a scenario; a workload file carries no segment, mode or scenario tag (`timeline.py` 62–63; schema 63–93); the test that held the rule (`test_coreset.py`) is gone. What stands in its place is `dataset/lists.yaml`, ten applications and twenty jobs, each grounded by its measurement, its start and a desktop record, and a process's name by `dataset/desktop.yaml`.

Still pointed to from outside: `.github/workflows/meas-names.yml` line 3 and `dataset/tools/meas/verify_names.py` line 2.

### 4.2 Sections

| Section | Lines | Stands or gone | Stale |
|---|---|---|---|
| Header, schema decision, scenario and segment | 1–8 | gone: names only, no paths, is reversed by the process table's `cmdline` | all |
| The table S1–S18 | 10–29 | gone | all as scenarios. Each row's program, version and campaign are facts of the library's scopes |
| Notes 1–3 | 33–35 | gone | all |
| Note 4, names are kernel `comm`s | 36 | the naming rule stands | most |

### 4.3 Stale in note 4

| Id | Lines | States | The code |
|---|---|---|---|
| S1 | 36 | a task's name is its process's traced `comm`, else derived | a process's name is its desktop counterpart's (`dataset/README.md` 170); a thread's is its recorded `comm` (threads 17–18); a table-compiled task keeps its timeline name |
| S2 | 36 | the 44 names of the core files, of four kinds | the set is gone; two kinds (the chain's, the invented) have no file |
| S3 | 36 | the lint fails a name over 15 bytes | holds (linter 27, 450–455); that no file binds `firefox` holds, its pointer to `building-plan.md` §3 does not |

---

## 5. `docs/workload/grounding-sources.md`

### 5.1 Subject and fit

It states which source may justify which kind of claim about the dataset. The sources' registry, `dataset/sources.yaml`, and `docs/references.md` are there, and a dataset with sources needs the statement. **Its subject stands and most of the text is stale: written again.** The ground: Role A grounds the modes and the scenarios, gone; Role B's chief row grounds the game chain, gone; Role C grounds segments, gone. Of what grounds the dataset today, three kinds have no role here: the references that establish a job's start, the studies an operation's rate and the focus's stay come from, and the desktop record.

### 5.2 Sections

| Section | Lines | Stands or gone | Stale |
|---|---|---|---|
| Header and introduction | 1–6 | stands | some |
| Role A, scenario taxonomy | 8–18 | gone; PCMark 10's and CpsMark+'s use for the measured operations' inputs stands | most |
| Role B, behaviour parameters | 20–32 | the precedents and the kernel build stand; LAVD's row gone | some |
| Role C, segment structure | 34–45 | the segments gone; SWELL-KW stands, for more than it says | most |
| Role D, our own measurement | 47–51 | stands | some |
| The negative result | 53–64 | stands | none in the table |
| Anti-roles | 66–70 | stands | some |
| Citation tiers | 72–82 | stands | some |
| Standing verification tasks | 84–90 | a closed list | some |

### 5.3 Stale passages

| Id | Lines | States | The code |
|---|---|---|---|
| G1 | 4, 6 | companion to Q7 and to the proposal's §5.5; the campaign's home is `building-plan.md` §7 | both are written again or moved in 14.12 |
| G2 | 10 | each source grounds scenarios behind the Families and modes, cited per scenario in the catalogue | no Families, modes or scenarios |
| G3 | 15, 16 | SYSmark 30 and 25, UL Procyon | nothing in the library, the lists or the rule cites them; `sysmark25` and `procyon` are not in the registry |
| G4 | 17 | CpsMark+ for the scenarios and the transitions | what remains is the transcode's definition (`measurement-overview.md` 52) |
| G5 | 18 | the gaming category, Steam's setting, the catalogue beside them | gaming and Steam are not in the lists (lists 33–34). The catalogue is the ground of a rule condition, in `docs/daemon/`, not of the dataset |
| G6 | 22 | the library's values are ours but for the game chain's | all are ours |
| G7 | 27 | interbench a precedent for "Family 2" | no Families |
| G8 | 28 | schbench a precedent for latency metrics | the measures are `docs/harness/metrics.md`'s, fixed 2026-12-31; whether they cite it is that survey's |
| G9 | 30 | LAVD's figures ground the chain; its frame period | gone; `lavd-ossna24` and `steamos-refresh` are in the registry with no reader |
| G10 | 36, 40 | Role C grounds how long segments last and how often labels change; `c6-dual`'s 688 s | gone; `gonzalez-chi04` is in the registry with no reader |
| G11 | 43 | SWELL-KW: the replayed stimulus, and a candidate for the naturalistic generator | it also gives the focus's stay, 9.1 s, and Chrome's page loads, 163.2 an hour (rule 61, 70), which this row calls candidacy only. The replayed keystrokes reach a file through the recorded threads (fact d) |
| G12 | 37–45 | the Role C sources | missing: `karagiannis-www09`, `mark-chi16`, `lafreniere-uwtr09` (rule 72, 74) and `glam` (rule 19) |
| G13 | 49, 51 | 28 measured archetypes; the core set's segment durations; `c6-dual` | 32; gone |
| G14 | 70 | reusing SchedCP's workloads would concede the desktop framing | an argument of the earlier claim; for the proposal's survey to judge |
| G15 | 78–80, 86–90 | the lists of sources per tier, and the closed tasks | name Game Mode, SteamOS, Procyon, FOCAL; item 4 has `dataset/stimulus/` as what the entries replay (fact d) |

### 5.4 The registry itself

`dataset/sources.yaml` holds 35 ids, each with its entry in `docs/references.md`. Twelve are read by nothing in the library, the lists or the rule:

| Ids | What their note says they ground | On `main` |
|---|---|---|
| `lavd-ossna24`, `steamos-refresh`, `steam-downloads` | the game chain, its period, S10 | gone |
| `gonzalez-chi04` | segment statistics | gone |
| `cpsmark-tbench23`, `pcmark10`, `sysmark30` | scenarios S1–S16 | scenarios gone; the first two named in `measurement-overview.md` for the operations' inputs |
| `feral-gamemode`, `tuned`, `systemd-oomd` | the flap-stress set in `grids.yaml` | gone |
| `kalibera-ismm13` | `draws.count` in `tuning-set.yaml` | gone; the stability rule's source in `measurement-overview.md` §6 |
| `linux-sched-h` | `comm_limit` in `grids.yaml` | that file gone; the limit itself is linter line 27 |

The notes of `swell-icmi14`, `pytorch-examples`, `kdenlive` and `glam` also name core files. The manifest does not pin `dataset/sources.yaml`, nor `dataset/meas-releases.yaml`, whose header (lines 2–5) names the timelines, the recipes and `grids.yaml`.

---

## 6. `docs/workload/source-vetting.md`

### 6.1 Which record it is

Status record, append-only. It vets about twenty candidate sources for the synthetic dataset of August 2026 and carries a correction of 2026-10-17. **It is a record of the earlier direction**, by decision 10 one of those moved to `_dev/archive/` with its text unchanged. The ground is the check of its sources:

| Source vetted | Lines | In `dataset/sources.yaml` | Cited by the library, the lists or the rule |
|---|---|---|---|
| CpsMark+ | 24–34 | yes | no |
| PCMark 10 | 36–37 | yes | no |
| SYSmark 30 | 39–40 | yes | no |
| SYSmark 25 | 39–40 | no | no |
| UL Procyon | 42–43 | no | no |
| Windows Game Mode | 45–46 | no | no |
| ananicy, ananicy-cpp, the CachyOS catalogue | 45, 47 | no | no; the catalogue is a rule condition's, through `docs/references.md` |
| interbench | 51–52 | no | no |
| rt-app | 54–55 | no | no; `interpretation-contract.md` line 11 names it as precedent |
| schbench | 57–58 | no | no |
| hackbench | 60–61 | no | no |
| LAVD | 63–64 | yes | no |
| stress-ng | 66–67 | no | no |
| the kernel build: O'Callahan et al., Coetzee et al. | 69–70 | yes, both | in prose only: the library's notes on `compiler-child` (1629–1634), no value |
| the CNNIC log study | 74–75 | no, dropped 2026-10-01 | no |
| the Gloria Mark line | 76 | `gonzalez-chi04` alone | no; the rule's `mark-chi16` is another paper and is not vetted here |
| SWELL-KW | 80–81 | yes | **yes**: `source:` on four entries' streams in the library, and rule 61 and 70 |
| DesktopBench | 83–84 | no | no |

One of its sources gives values to the dataset, SWELL-KW, and for that one its verdict ("conditionally usable, qualitative") is reversed by its own correction (line 176). The other ids the dataset rests on — `7zip`, `apt`, `deja-dup`, `dkms`, `glam`, `gnu-make`, `handbrake`, `karagiannis-www09`, `kdenlive`, `kdenlive-manual`, `lafreniere-uwtr09`, `linux-admin-readme`, `mark-chi16`, `pytorch-examples`, `snap-docs`, `snapd`, `tracker-miners`, `unattended-upgrades` — are not in it.

Pointers that would break: `docs/references.md` line 35 and `docs/README.md` lines 44, 79 and 145, besides the two other workload documents.

### 6.2 Sections

All of it stands as a record; "of the earlier direction" says what the section serves.

| Section | Lines | Of the earlier direction |
|---|---|---|
| Header, TL;DR, key findings | 1–18 | most |
| Role A, scenario taxonomy | 22–47 | all |
| Role B, behaviour parameters | 49–70 | all as sources of values |
| Role C, segments and switching | 72–84 | all but SWELL-KW |
| Cross-cutting items 1 and 2 | 86–90 | some: how to cite and pin community tools is general |
| Recommendations, caveats | 92–105 | most |
| Summary verdict table | 107–127 | most |
| Correction (2026-10-17) | 129–198 | most; it points to `grounding-sources.md`, `scenario-catalog.md` and `building-plan.md` |

---

## 7. `docs/workload/coreset-guide.md`

### 7.1 Subject and fit

A study guide in Korean to the 51 core files, `dataset/build/coreset-single/` and the three-layer design. **Its subject is gone**: the 51 files were reduced to 39 on 2026-12-20 and replaced on 2026-12-27 (contracts 719, 720). Chapters 7 to 12, 726 of its lines, are of files, groups, the recognizer's snapshots and the gate that no longer exist. Chapters 3 to 5 explain mechanisms that partly survive, in terms of the gone files.

### 7.2 Sections

| Chapter | Lines | Stands or gone | Stale |
|---|---|---|---|
| Header, contents | 1–27 | gone | all |
| 1. The dataset's role in the experiment | 29–49 | the idea stands (a situation made so that the answer is known, randomness resolved at compile) | most |
| 2. Three layers | 53–110 | gone but for the library | most |
| 3. The primitives | 114–141 | stands | some |
| 4. The 29 archetypes: opening | 145–147 | stands | some |
| 4.1 Interactive applications | 149–168 | stands as measured | most, as compiled |
| 4.2 Playback and call | 170–182 | stands as measured | most, as compiled |
| 4.3 Hidden tab, chat, Steam | 184–196 | stands for two of three | some |
| 4.4 Batch loop | 198–223 | stands | some |
| 4.5 Builds | 225–235 | stands | some |
| 4.6 Game chain | 237–253 | gone | all |
| 4.7 Session processes | 255–264 | stands as measured | some |
| 4.8 Table | 266–305 | gone as a table of the core set; the three lifetimes stand | most |
| 5. Compile | 309–381 | 5.1, 5.3, 5.4 and 5.6 stand; 5.2 stands for `renderer-hidden` alone; 5.5 gone | most |
| 6. The workload file | 385–469 | stands in another form | most |
| 7. What the recognizer sees | 473–493 | gone | all |
| 8. Demand and utilization | 497–567 | the definition stands; the table gone | most |
| 9. The seven groups | 571–587 | gone | all |
| 10. The 51 files | 591–1136 | gone | all |
| 11. Which file derives from which | 1140–1168 | gone | all |
| 12. Oddities and open items | 1172–1198 | gone | most |
| 13. Terms | 1202–1253 | some terms stand | most |
| After reading | 1257–1261 | gone | all |

### 7.3 Stale passages in the parts whose mechanism survives

| Id | Lines | States | The code |
|---|---|---|---|
| C1 | 35–43 | three audiences: recognizer names and counts, simulator `declared_class`, harness segments | contracts 343–345, 369–375 |
| C2 | 66–75, 92 | 29 entries; the timeline gives the name | facts a, h; A7 |
| C3 | 116–131 | TIMER in the table with the skip rule, and who uses it | fact b; WAIT_UNTIL absent |
| C4 | 133–139 | six channel kinds, `chain:` among them | fact c |
| C5 | 141 | four applications' operations, drawn by length; one a window | replayed whole from a recording (threads 179–202); at their period of use (compose 225–237); no preview render |
| C6 | 147 | 28 of 29 measured; `declared_class` copied to each task | facts f, h |
| C7 | 160–168 | components, keystrokes and launches merged into one stream | facts a, d, e |
| C8 | 178–182 | one job per cycle on TIMER | A4 |
| C9 | 190, 196, 210–213, 219–223 | Steam, the spoof, the download, the idle class as a strict band, the nice-10 limit | facts f, h; contracts 471 |
| C10 | 233–235 | the builds' files and counts | the jobs and the order hold (compiler 666–684, 745–769); the `-typed` pair absent; `c7-compile` gone |
| C11 | 311–322, 331–345 | `make dataset` derives and compiles 51 files; five compile paths; where keystrokes come from | four table paths and the replay (compiler 3–22); facts d, i |
| C12 | 387–467 | four top-level keys; `ground_truth` by segment; `focus` by task; `declared_class` on every record | schema 7–13, 63–93, 94–118, 207–258 |
| C13 | 501–509 | demand by segment, `estimate.py`, class per group | B13 |

---

## 8. `docs/workload/ground-truth-criteria.md`

Checked only against `dataset/lists.yaml`. **Nothing disagrees.**

| Criterion | Lines | The lists and the compiler |
|---|---|---|
| Two labels, one per run | 10–17 | schema 84–90; process table module 48; the same program carries both (an upgrade, a backup and a module build each have a `user` and a `mechanism` entry) |
| Waited for when the user's action asks for the work; can be put off when a service, a timer or an automatic feature runs it | 34–35 | `start.by: user` on 14 entries, `by: mechanism` on 6; the label is derived and no entry states one (lists 14–16) |
| What the situation states and what is referenced | 41–46 | every one of the 20 entries has `start` and `references`; every id is in `docs/references.md` and in the registry |
| A program with no shipped mechanism is not used as one that can be put off | 46 | the six: a user unit, Déjà Dup's monitor, two apt timers, the kernel headers' hook under one of them, snapd's own refresh |
| The unattended upgrade's timer; Déjà Dup under `chrt --idle 0 ionice -c3` | 75, 76 | lists 319, 333 |
| Length has no part; a recording has no rule of its own | 52, 54 | no entry states a length as a ground; no recording is in the lists |

Two places where the criteria and the lists meet without the criteria saying so, neither a disagreement:

- `module-build-terminal` and `module-build-editor` (lists 230, 256) are labelled waited for because one start is one job (14.9 spec, decision 3). The criteria's rule is that the work is "the documented function of the command" (34); that a module build is part of `apt upgrade`'s function is carried by the entry's references to `apt` and `dkms`.
- `tracker3 reset`'s reindex can be put off (material spec, decision 14); the lists hold no such entry.

The sentence "before the dataset that carries the labels is built" (4) is true as dated.

---

## 9. `docs/simulator/interpretation-contract.md`

### 9.1 Subject and fit

It states what a workload file holds and how the simulator turns it into scheduled tasks. The compiler, the schema and contracts §4 and §7 are there. **Its subject stands; a full pass, as decision 15 has it.** §3 and the timing principle hold in the main. §6 and §7 are gone, §4 describes the file's form before 2026-12-20, and the process table, the largest part of the file's form since, is not in it at all.

Cited by: schema lines 5 and others, compiler 1, `wlc/__init__.py` 3 and library 22–24, all pinned by the manifest; metrics §12 (251); `harness/tools/tests/mocks/simulator.py` 3.

### 9.2 Sections

| Section | Lines | Stands or gone | Stale |
|---|---|---|---|
| Header and introduction | 1–6 | stands | some |
| 1. The simulated machine | 8–12 | stands | some |
| 2. The governing timing principle | 14–21 | stands | some |
| 3. Event grammar | 23–37 | stands | some |
| 4. Canonical format | 39–48 | stands | most |
| 5. Lifetime classes | 50–62 | stands | some |
| 6. The chain's topology | 64–66 | gone | all |
| 7. Lane scaling and the demand budget | 68–71 | lane scaling gone; demand reported and not held stands | most |
| 8. Boundaries | 73–79 | the first item stands | most |

### 9.3 Each rule, and who agrees with it

"Compiler" is `dataset/tools/wlc/`; "—" where the place says nothing on it.

| Rule | Lines | Compiler | Schema | Contracts §4, §7 | Verdict |
|---|---|---|---|---|---|
| The simulator reads workload files alone, never timelines or the library | 6 | — | 5 | §4, 313–320 | agrees |
| One lane, CPU only | 10 | — | 318 | §7, 438: and no grouping, no autogroup, no cgroup | agrees; less than §7 |
| Virtual time, integer µs | 11 | `units.py` | 197–201 | 220 | agrees |
| No randomness left; same file and schedule, same run; policy-internal draws seeded | 12 | agrees | 38 | §7, **Causality** | agrees; the lottery example is of a scheduler gone |
| `meta.sampled` names the seed and the library by hash | 12 | 124–125 | 37–55 | 220 | agrees |
| Times a scheduler cannot move are pinned; those it can are emergent | 16–19 | agrees | 5 | 341 | agrees; the examples stale |
| `RUN`, `SLEEP` | 29, 30 | agrees | 317–350 | — | agrees |
| `TIMER`, and the skip rule | 31 | written for no file (fact b) | 351–368 | 593 | agrees, with nothing to apply to |
| `WAIT`: depth on `input:`, `event:`, `app:`, `cycle:`; one held on `timer:`, the rest dropped with `wake_drop` | 32 | writes all five | 370 names `input:` and `event:` with depth and `timer:` with one; not `app:` or `cycle:` | §9, 574–576; §14 | agrees; the schema's text says less |
| `WAIT children:` completes when every child has ended | 32, 60 | 683, 765 | — | 261 | agrees |
| `WAIT_UNTIL`, top-level, outside a LOOP, in order | 33 | threads 640–643; `program.py` | 387–403 | — | agrees; also linted, 423–448. Metrics 255 calls it a WAIT on the thread's event channel, here it is a channel nothing else names |
| `WAKE` by target; held for a child not yet forked | 34 | 628–663, 704–734 | 404–424 | — | agrees |
| `WAKE` on a channel of a top-level target, `<kind>:<target>[@<waker>]` | 34 | threads 502–503 | 405, 419–422 | — | agrees; linted, 413–421 |
| A `WAKE` carries the waker's deadline | 34 | no task has a deadline (fact b) | 405 repeats it | §7 knows no such deadline | nothing to apply to |
| `FORK`, `EXIT` | 35 | agrees | 425–450 | 261 | agrees |
| Periodic tasks use TIMER, never SLEEP | 37 | a cycle is a `cycle:` wait at a recorded time | — | 587 | **disagrees** |
| The top-level keys: `meta`, `ground_truth`, `focus`, `events` | 43–46 | 120–132 | 7–13: five, `processes` among them | 204 | **disagrees** |
| `meta`: id, `derived_from`, `sampled`; the schema admits grading expectations | 43 | 121–127 | 16–61: and `duration_us`, required; nothing else admitted | 220 | **disagrees** |
| `ground_truth`: intervals of mode and attributes | 44 | process table module 264, 295 | 63–93 | 220 | **disagrees** |
| `focus`: `[{t_start, t_end, task}]` | 45 | 129 | 94–118, `pid` | 220 | **disagrees** |
| The run file is the `events` alone | 45 | — | — | 313–320, 343, 345: the id, `duration_us`, `processes` and `events` | **disagrees** |
| Two ops, `arrive` and `wake` | 46 | 112–114 | 181–194 | 263 | agrees |
| `arrive` carries `declared_class`; `name` is what the recognizer sees | 47 | 207–215: `process`, no class | 207–258 | 259 | **disagrees** |
| An `idle` task runs only when no other class is runnable | 47 | — | 169 | §7, 471: `SCHED_IDLE`, weight 3, same queue | **disagrees** |
| `depart` iff segment-bound; `spawn_table` and `fork_cap` on an orchestrator | 47 | 210–214; `timeline.py` 103–107 | 241–256 | 261 | agrees |
| `wake` is a keystroke on `input:` or a measured wake on `timer:` or `event:` | 48 | writes `input:`, `app:`, `cycle:`, `timer:`; an outside wake is mostly a `WAIT_UNTIL` and no event | 260: `input:`, `app:`, `timer:`, `event:`; not `cycle:` | — | **incomplete** |
| Three lifetime classes; no program runs out | 52–58 | agrees | 308 | 261 | agrees; linted, 457–466, which also admits a final `WAIT_UNTIL` |
| The fork loop, `fork_cap` the cap times six | 60 | 668, 754 | 253 | 261 | agrees |
| After its last FORK an orchestrator waits on its children and ends; nothing wakes the orchestrator | 60 | the module build runs its serial tail after the wait (765–768); as the second part of one start it waits on `event:<self>@<first>` and is woken by the upgrade, which it wakes at its end (148–165) | — | §14, line 719 | **disagrees** |
| Sampling per instance, per task, per iteration | 62 | the tables' (sampling) | 452 | — | agrees for tables; a replayed entry draws repeats and offsets |
| The chain expands at compile | 66 | no such code | — | 720 | **gone** |
| Lane scaling | 70 | fact g | — | — | **gone** |
| Demand reported per file and per segment, `estimate.py` | 71 | per file, 133–141 | — | 194 | the first half agrees |

### 9.4 Stale passages

| Id | Lines | States | What the code says |
|---|---|---|---|
| I1 | 4 | written before the simulator; Phase 0 is built to it | the simulator exists and is to model EEVDF (pivot spec, decision 5) |
| I2 | 6 | library + timeline → workload, by `building-plan.md` | the inputs are also the lists, the rule, the desktop record and the streams (`compile.py`, `input_files`) |
| I3 | 12 | lottery draws from a seeded generator | one scheduler, EEVDF |
| I4 | 18 | segment boundaries, distractor injections; a program's components at sampled times | no segments or injections; recorded times (threads 21–43). A second part's start is emergent though its arrival is pinned (compiler 148–165) |
| I5 | 19 | the divergence of good and bad configurations | of the earlier experiment |
| I6 | 25 | the executor never sees archetype names; a 7-way switch | the schema has nine instructions, LOOP and `WAIT_UNTIL` among them |
| I7 | 31 | TIMER as a working primitive | fact b |
| I8 | 32–34 | the history of each agreement and its dates inside the rule | not wrong; the changelog, contracts §14, holds the same |
| I9 | 34 | the game chain's joining member; the waker's deadline | gone; nothing carries a deadline |
| I10 | 37 | periodic tasks use TIMER | `cycle:` (threads 37–39) |
| I11 | 43 | the schema admits grading expectations | `additionalProperties: false` (schema 25) |
| I12 | 43 | `meta` without the file's length | `duration_us` (schema 57–60), the file's end for all three programs (contracts 343) |
| I13 | 44 | `ground_truth` by interval, for the oracle and the Layer-1 grader | per job: `pid`, `entry`, `label` (schema 63–93); read by the ground-truth condition and the harness |
| I14 | 45 | `focus` by task | by `pid` (schema 112–115) |
| I15 | 45 | the run file is `events` alone | contracts 313–320 |
| I16 | 47 | `declared_class` required on every task and spawn entry | fact f |
| I17 | 47 | the strict idle band | contracts 471 |
| I18 | 47 | `name` is the process name the recognizer sees | the thread's name (schema 229–233); what is shown is the process table's `name` and `cmdline` |
| I19 | 48 | the channels of a `wake` | `app:` and `cycle:` absent |
| I20 | 60 | `c1-compile`'s `make`; its cap 8 `design`; `children:build` | `build-terminal` and `build-editor`, the same 2,908 jobs, 17,448 entries and cap 48; `convention` (lists 125); `children:<entry's id>` |
| I21 | 60 | every orchestrator waits, then ends; nothing wakes it | the module build, as in 9.3 |
| I22 | 62 | sampling as the only source of a program's values | recorded repeats |
| I23 | 64–66 | the chain | gone |
| I24 | 70 | lane scaling | gone |
| I25 | 71 | per segment, `estimate.py`, the RQ0 criterion | gone; per file stands |
| I26 | 75, 77, 78 | the configuration language in `recognition-vocabulary.md`; Layer 2; the driver table, the validator, the condition ladder | gone; the second input is the schedule of contracts §7 |
| I27 | 79 | first integration test: one C1 timeline | C1 gone; the end check is sub-task 14.13's |

### 9.5 What the compiler writes and the contract does not cover

| What | Where the compiler writes it | Where it is fixed |
|---|---|---|
| `processes`: `pid`, `ppid`, `name`, `cmdline`, `t_arrive`, and `nice`, `policy`, `t_depart` where they apply | process table module 283–294 | contracts §4, 271–307; schema 119–180 |
| `process` on every `arrive`, a `pid`; none on a spawn entry | compiler 84–85, 209 | contracts 259; schema 237–240 |
| A thread of a process that starts after its task's arrival arrives with its process | compiler 86–91 | the linter, 489–494 |
| A listed process with no thread, and a child started mid-run that names its nearest listed ancestor | process table module 28–29, 276–281 | contracts 298–300 |
| `ground_truth` per job | process table module 264, 295 | contracts 220 |
| `meta.duration_us` and the file's end | compiler 126 | contracts 343 |
| One task per recorded thread; `app:`, `cycle:` and `@` channels as the ordinary form and not an addition | threads 295–303, 631–662 | contracts §14, 2026-11-29 to 2026-12-02 |
| Two parts of one start handing off on `event:` channels of theirs | compiler 148–165 | contracts §14, 2026-12-27 |
| A job whose blocks end at recorded times, `WAIT_UNTIL` from the job's arrival | threads 944–945 | contracts line 80 |
| LOOP as an instruction | written for no file | schema 451–483; here only in passing, 33 and 58 |

The six primitives as they stand: RUN, SLEEP, WAIT (and its form `WAIT_UNTIL`), WAKE, FORK with EXIT are in use. TIMER is in the grammar, the schema and the lint and in no file.

---

## 10. `dataset/README.md`

### 10.1 Subject and fit

It describes the tree, the commands and the set as they are after 14.9. **Its subject stands and a pass against the code corrects it.** It is the nearest of the ten to the code: the layout, the counts, the commands and the process table are right; what is stale is the account of where keystrokes, launches and waits come from, and a few pointers.

### 10.2 Sections

| Section | Lines | Stands or gone | Stale |
|---|---|---|---|
| Opening | 1–3 | stands | none |
| Layout | 5–31 | stands | some (two lines) |
| Pipeline | 33–48 | stands | none |
| Canonical format | 52–94 | stands | some |
| The files | 96–118 | stands | some (two sentences) |
| Generalsets | 120–122 | of the earlier direction | most |
| Commands | 124–139 | stands | none |
| Tools map | 141–163 | stands | none; one omission |
| Rules of the tree | 165–174 | stands | some |
| Licence and data availability | 176–181 | stands | none |
| Where to go deeper | 183–194 | stands | two rows wait on the documents above |

### 10.3 Statements checked

| Statement | Lines | Result |
|---|---|---|
| The layout's files and folders | 8–30 | every one is there and none at the top of the tree is missing. `dataset/tools/gen/` is an untracked folder that holds a `__pycache__` alone |
| 32 entries, v0.3, all measured, no `meas-pending` | 8, 172 | holds |
| 103 session processes | 13, 116 | holds (`dataset/desktop.yaml`, `session`) |
| Three stimulus streams, nine launch files | 17, 18 | the files are there; what is said of them, D1 and D2 |
| Streams 2.6 GB, the packed copy some 18 GB | 19 | `du`: 17 GB packed, 21 GB in all |
| What the manifest and the index hold | 23, 24 | holds: `artifacts`, `bodies`, `reports`, `demand`, `draws`, `inputs`; the index's keys as said |
| Five top-level keys | 54 | holds (schema 7–13) |
| The example file: id, seed 316230152, length 1,797 s, pids | 56–84 | the seed is the hash of the id by compose 136–137, the length the manifest's; the `pid`s, the first thread's name and the first two instructions not checked, the file is not kept |
| The counts by shape | 100–107 | each equals the index: 8; 112 and 7; 48 and 6; 1,056 and 65; 1,296 and 40; 152 and 19 |
| 2,809 situations, 5,618 files, 1.86 TB | 48, 109 | holds; the manifest's bytes sum to 1.858 TB |
| The id's form and the order of its parts | 109 | holds (compose 127–132) |
| In front: eight applications | 111 | holds, 668 files each |
| Left out | 112 | holds (rule 34–57; compose 104–113) |
| Lead-in 60 s, half of the first's CPU, the bound, 600 s | 113 | holds (rule 60–62; compose 149–164, 283–302) |
| The seed from the situation's id | 114 | holds |
| The tag `dataset-before-14.9` | 118 | there |
| The Makefile's eight targets | 129–136 | all eight are described, each as the Makefile has it |
| Python 3.12 and the four packages | 126 | holds (`.github/workflows/dataset.yml`; `tools/requirements.txt`) |
| What CI runs | 139 | holds: `lint`, `test`, `check`, `check-files` over 12 |
| The tools named | 144–162 | all there |
| The licences and the third-party data | 178–181 | hold against `dataset/LICENSE` and `dataset/meas-releases.yaml` |

### 10.4 Stale or wrong passages

| Id | Lines | States | The code |
|---|---|---|---|
| D1 | 17 | the compiler replays the SWELL-KW keystrokes of `stimulus/` into the input windows of four entries | fact d |
| D2 | 18 | a launch phase the compiler replays for a task arriving after 0 s | fact e: no file holds such a task; the replayed entries' launches are in the thread streams |
| D3 | 87 | the six primitives, RUN/SLEEP/TIMER/WAIT/WAKE/FORK+EXIT; an unbounded LOOP | `WAIT_UNTIL` absent, the commonest wait in the files; fact b |
| D4 | 87 | a segment-bound program ends on a trailing WAIT on its last wake's channel, a trailing TIMER or a LOOP | a replayed thread ends on `event:<self>` whatever its last wake (threads 688–692); the other two in no file |
| D5 | 89 | a wake the measurement recorded is an exogenous `wake` event | an application's keystrokes, `app:` events and cycle starts are; every other recorded wake is a `WAIT_UNTIL` step (threads 21–23, 640–643). The channels beyond `input:` are not named |
| D6 | 90 | keystrokes are replayed from `stimulus/streams.json` for four applications | as D1: from each recorded repeat, which was driven by a window of those streams (`dataset/meas/streams/`) |
| D7 | 94, 187 | field semantics are normative in the interpretation contract | the process table, the ground truth, the focus and the file's end are fixed in contracts §4 and are not in that document (9.5) |
| D8 | 113 | for a job the user starts, the focus is on the window for 9.1 s | where another application is in front. Where the host is in front the focus stays, and with none in front it is on the first action's window from the file's start, moving only for a second action in another window (compose 196–223) |
| D9 | 116 | the session's processes are in every file with no thread | two are a job's first process and have its threads: the miner, which then starts with the job, and snapd (`dataset/desktop.yaml`, `index` and `snap-refresh`; process table module 201–203) |
| D10 | 122 | the generalset, its generator and the full condition matrix | of the earlier direction. The Backlog keeps a source for how often a shape occurs (14.12 spec, decision 19) |
| D11 | 167 | a frozen contract changes with all three owners and an entry | the practice, and decision 18 of the 14.12 spec: decided by 인지오, entered, 인경민 told. contracts §13 still has the sentence quoted |
| D12 | 167, 189 | archetype authoring follows `archetype-plan.md` | true once that document is written again (§1) |
| D13 | 171 | the estimate spreads each task's demand over its lifetime | the tasks' CPU summed and divided by the file's length (compiler 133–137); nothing is spread, `estimate.py` is gone |
| D14 | 174 | TIMER first, with a pointer to metrics §11 | the lint holds (linter 371–378), with no file to apply to; metrics §11 is "What fixing means" and says nothing of TIMER |

### 10.5 What the tree holds and the README does not say

- `tools/index.py` is in the layout and the commands and not in the tools map.
- That 18 entries compile to their recorded threads and the rest from tables, and which is which.
- The channels a file uses, and `WAIT_UNTIL`.
- `dataset/tools/meas/thread_fold_in.py`, which makes the streams. `dataset/tools/meas/README.md` does not list it either, and lists `replay_fold_in.py` and `dataset/replay/`, which are not in the tree (its lines 10 and 30).
- The `threads-*` releases; the README's "Raw measurement records" names `meas-releases.yaml` alone.
- The seven entries bound by no file: the four session entries, which the compiler knows and compose never binds, and the three spawned children, which their orchestrators name.

---

## 11. What the dataset's subject has no document for under `docs/workload/`

| Subject | Where it is described today |
|---|---|
| The lists of applications and jobs, and what an entry holds | the header of `dataset/lists.yaml` (1–37); `dataset/README.md` line 10; the material spec, decisions 10 to 14; its record, `_dev/research/jioh/task-14.5-to-14.8-the-datasets-material/README.md`. Under `docs/`, in passing: contracts §3 and §4 |
| The rule of the shapes: a situation, a start, what may be together, the two levels, the timing, the operations' rates | the header and comments of `dataset/shapes.yaml`; compose's docstring; `dataset/README.md` 96–114; the 14.9 spec and its record. Under `docs/`, in passing: contracts §3, metrics for the eleven shapes |
| The desktop record: the machine, how it was made, what it holds, how each program compares with its measurement, where the record and the measurement differ | `_dev/research/jioh/task-14.5-to-14.8-the-datasets-material/README.md`; the material spec, decisions 3 to 9, 18 and 19; the header of `dataset/desktop-map.yaml`. Under `docs/`, contracts 302–307 gives the rules by which the table is filled and not the record itself |
| The per-thread streams: what a stream holds, how a slice is drawn, how a keystroke's chain, an outside event and a cycle are marked, how a job is replayed | threads' docstring (1–48) and `thread_fold_in.py`'s; the header of `dataset/thread-streams.yaml`; the 13.3 spec and its changelog, `_dev/research/jioh/task-13.3-the-correction/changelog.md`. Under `docs/`, contracts line 80 and its changelog entries of 2026-11-29 to 2026-12-07. Nothing under `docs/workload/`; `measurement-overview.md` does not mention them |
| The seven entries measured in 14.8 and 14.9 | their scopes in the library; the two records; contracts line 82 names them |
| The census of the desktop's mechanisms, from which the jobs that can be put off were chosen | the material spec, decision 21, and its record |
| The limits these sub-tasks handed to 14.12 | the 14.9 spec, decision 18; the material spec, decision 22. None is in a document under `docs/workload/` but those `measurement-overview.md` §11 already had |

## 12. For the list of decision 20: the earlier direction in the files the manifest pins

Found while checking the documents, not a full search of the code.

| File | Lines | What |
|---|---|---|
| `dataset/archetypes.yaml` | 4–34 | the header cites `archetype-plan.md` and `building-plan.md` by section, and `scalable` as the lane-scaling pass's |
| `dataset/archetypes.yaml` | 1626–1628 | the recognizer's view carries spawn-table names and counts |
| `dataset/schema/workload.schema.json` | 203 | the recognizer-facing names, the C6 files |
| `dataset/schema/workload.schema.json` | 260, 370 | `cycle:` absent from the wake's channels; `app:` and `cycle:` absent from the WAIT's |
| `dataset/schema/workload.schema.json` | 352, 405 | a missed job; a WAKE that carries the waker's deadline |
| `dataset/tools/wlc/linter.py` | 1 | `building-plan` §6 |
| `dataset/tools/wlc/timeline.py` | 118, 233 | the familiarity ladder; `tests/test_coreset.py`, which is gone |
| `dataset/tools/wlc/compiler.py` | 284, 298 | the familiarity tiers |
| `dataset/tools/wlc/threads.py` | 44–48, 298–313, 506–520, 592–598, 669–686 | the sensitivity variants' scaling, which no entry uses |

Not pinned, and stale in the same way: `dataset/sources.yaml` (5.4), `dataset/meas-releases.yaml` 2–5, `dataset/tools/meas/README.md` 10, 29 and 30.
