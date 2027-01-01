# Survey — guidebook volume 6, `docs/guidebook/vol-06-archetypes-and-grounding.md`

Sub-task 14.12, decision 21's survey, judged under decision 12. The volume is 4,209 lines and was read whole; its bare line numbers below are its own. Read against the tree at `be619052`. "The library" is `dataset/archetypes.yaml`. Counts of the library were taken by loading it; the claim that no file compiles a TIMER was read from the compiler and checked on twenty of the files present in `dataset/build/shapes-single/`, not on all 5,618.

## 1. Judgement: the volume's subject is gone

**The side: gone — the volume leaves `docs/`.** It divides, and the larger side decides.

The title question, where the archetype numbers come from, is still a question of the dataset. The volume answers it for the library of 2026-09-13: twelve entries, nine of them harvested from literature, their numbers from interbench, two typing papers, the LAVD talk and one measurement campaign of August 2026. Of those twelve, nine are in the library no more, `game-task-chain` among them. Three keep their names alone — `cpu-batch`, `compiler-child`, `build-orchestrator` — with another program and other values. None of the volume's worked numbers is a value of the dataset today. The library has 32 entries, every one `category_source: meas`, and 18 of them compile from recorded per-thread streams, which the volume does not teach at all. To correct it is to replace its examples, its inventory, its grounding method and its measurement chapter, which is a new volume, and decision 12 writes none in 14.12.

**How it divides.**

| Side | Chapters | Lines |
|---|---|---|
| Subject stands | 1 (what a process is to the scheduler), 2 (the primitives), 3 (how an entry is defined), 4 (an entry's fields), 5 (the grades of evidence), 9 (counts) | 1,696 |
| Subject gone | 6 (the twelve entries), 7 (harvesting), 8 (the set spans S1–S18), 10 (the August 2026 campaign), 11 (the old `compiler-child`), 12 (the old library's weak points) | 2,205 |
| Follows the rest | 13 (glossary and checklist) | 250 |

In the standing chapters the subject stands and most of the text does not: every worked example is of an entry or a file that is gone.

**The case for the other side**, for 인지오 to weigh: chapters 1 and 2, with the field list of 4, the citation rules of 5 and the two kinds of count of 9, could stand as a much shorter volume. That is chapters 6 to 8 and 10 to 12 cut, the 54 corrections of section 3, and a new example wherever one is gone.

### What was out of date, by cause

**Already out of date before 2026-12-17** — the larger part:

- The rebuild of September–October 2026 replaced the twelve entries by 29. The volume says so itself: 64 `재구축 이후` notes, all dated 2026-10-17.
- Sub-task 13.3 (third bless 2026-12-08, commit `eccd8326`) made the library v0.3: applications, playback, the call and several batch jobs compile to one task per recorded thread. No note of the volume was written for it, so its account of the "present" library (merged streams drawn from tables) was already behind.

**Made stale by the change of direction:**

- The framing: the recognizer, the sixteen modes, segment labels, the driver table, Layer 1 and Layer 2, RQ0 and its gate, scheduler configurations good and bad (chapters 1 and 9 mostly; scattered in 2, 4, 6, 12 and 13).
- The game and Steam left the library (commit `1cb1f015`, 2026-12-20; `dataset/lists.yaml:33`), so the one entry the notes still call literature-grounded is gone, and with it the last lognormal, the last `scalable` field and the last `referee: none`.
- The entries became 32 (commit `253a714a`, 2026-12-27), and `declared_class` left the library for the process table (`dataset/tools/wlc/linter.py:55-56`).
- The core files named in examples (`c1-compile`, `c1-browsing`, `c1-gaming`, `c2-p1a`, `c2-p1b`, `c5-t4`, `c6-spoof` and others) gave way to 5,618 files composed by rule (`dataset/README.md:96-118`).

So the `재구축 이후` notes cannot be kept as the correction: of the 23 in the front matter and the standing chapters, 17 state as current something that no longer holds (row 52).

## 2. The chapters

"Share" is how much of the chapter is of the earlier direction or out of date.

| Chapter | Lines | Subject | Stands or gone | Share |
|---|---|---|---|---|
| Front matter and contents | 1–33 | what the volume answers | follows the rest | most |
| 1장 · scheduler의 눈에 프로세스는 무엇인가 | 35–210 | a process as an event stream; what an archetype may not hold; where its numbers go | stands | most (1.1 to 1.3 some; 1.4 to 1.6 nearly all) |
| 2장 · 여섯 개의 primitive | 213–499 | the instruction set of a program; TIMER against SLEEP | stands | some |
| 3장 · archetype 하나는 어떻게 정의되는가 | 502–717 | the three steps; identity as statistics; the referee | stands | most |
| 4장 · 한 항목에 적히는 것 | 720–1169 | an entry's fields; distributions; the two kinds of note; the lint | stands | most |
| 5장 · 근거의 네 등급 | 1172–1438 | what each kind of source may support | stands | most (the rules hold, the examples do not) |
| 6장 · 열두 개의 목록 (재구축 이전) | 1441–1888 | the twelve entries one by one | gone | all |
| 7장 · 존재의 근거: 수확 | 1891–2150 | classes harvested from four sources | gone | all |
| 8장 · 충분함의 근거: 검증 | 2153–2461 | the twelve span S1–S18 | gone | all |
| 9장 · 개수도 숫자다 | 2464–2763 | emergent and static counts | stands | most |
| 10장 · 우리가 직접 잰 것 | 2766–3105 | the campaign of August 2026 | gone (that we measure stands; this campaign gives no value) | all but 10.1 |
| 11장 · 손으로 따라가기: compiler-child를 끝까지 | 3108–3537 | the old one-task `compiler-child` | gone | all |
| 12장 · 근거가 약한 자리 | 3540–3957 | the old library's weak points | gone | all |
| 13장 · 용어 정리 | 3960–4209 | glossary, sources opened, checklist | follows the rest | most |

Why three chapters are on the gone side though a part of their idea lives:

- **7.** An entry's existence is grounded by measuring a named program; no entry is harvested. `interbench` and `ananicy-rules` are not ids of `dataset/sources.yaml`, and `docs/references.md:241` says no dataset value derives from interbench.
- **8.** The claim is that the inventory spans the scenario catalogue. The files are now composed from `dataset/lists.yaml` and `dataset/shapes.yaml`, which name no scenario. `docs/workload/archetype-plan.md` §2 and §4 still state the claim, for 29 entries, and are themselves stale.
- **10.** The campaigns the library cites begin on 2026-09-18 and read the scheduler trace; `dataset/meas/summary.json`, which the chapter reads throughout, is not in the tree.

## 3. The passages to correct in the chapters whose subject stands

54 rows, a repeated case grouped in one. Chapters 6 to 8 and 10 to 12 are not itemised: all of each goes.

### Front matter

| # | Lines | What it states | What is the case now, and where |
|---|---|---|---|
| 1 | 7 | the volume before taught sixteen modes, and their labels are on segments of the workload file | no mode and no segment; a file carries one label per job, written by the compiler from how its run starts — `docs/data-contracts.md` §4, `dataset/tools/wlc/process_table.py:48` |
| 2 | 13 | the library has 29 entries, 28 measured, `game-task-chain` from the LAVD talk | 32 entries, all `meas`, no game entry — `dataset/archetypes.yaml`, `dataset/README.md:8` |

### Chapter 1

| # | Lines | What it states | What is the case now, and where |
|---|---|---|---|
| 3 | 83 | most entries merge a program's process tree into one task | 18 entries carry `threads` and compile to one task per recorded thread — `dataset/archetypes.yaml:58-68`, `dataset/tools/wlc/threads.py:1-20`; `cpu-batch` does so for its `kdenlive_render` binding alone (`compiler.py:295-307`) |
| 4 | 85 | twelve entries then, 29 now | 32 |
| 5 | 93–95 | the archetype `audio-playback` may be `spotify`, `mpv` or `zoom`; a hand-written timeline gives the name | a timeline is composed by rule (`dataset/tools/wlc/compose.py:1-22`); a process's name and command line are the desktop record's (`dataset/README.md:170`) |
| 6 | 103, 110, 205 | whether work is wanted is attached to the segment's label | the label belongs to one run of a job and follows from its start — `docs/workload/ground-truth-criteria.md` §1 and §3, `dataset/lists.yaml:14-16` |
| 7 | 117–119 | names go to the recognizer alone, behaviour to the simulator alone, labels to the oracle and the grader | the LLM and the rules are shown process, parent, command line, focus and the values a program sets on itself; the simulator reads the process table too; the ground-truth condition and the harness read the labels — `docs/data-contracts.md` §4 (the two derived views) and §5 |
| 8 | 121–132, 206 | the pair `c2-p1a` and `c2-p1b`, the RQ0 gate that judges the first, the name-substituted `c5-t4` and `c5-t5` | none of these files exists, nor the gate — `dataset/lists.yaml:33-37`, `dataset/README.md:118` |
| 9 | 134 | two files that differ by name alone show that recognition came from the name | no file is made by changing a name; what tells two runs of one program apart is how each was started, seen in its parents and command line — `dataset/lists.yaml:7-16` |
| 10 | 144–169, 207–208 | archetype numbers never reach the recognizer or the driver table; they set the cost of misrecognition in Layer 2 and leave Layer 1 untouched | no driver table and no layers. The numbers set the harm that sharing the CPU does (`docs/harness/metrics.md` §7.1). They also reach the LLM indirectly: a process that ends leaves the list and a question is asked, and when it ends follows from its demand and the schedule (`docs/data-contracts.md` §5, rules 5 to 7). The sentence quoted at 150 is still at `docs/simulator/interpretation-contract.md:77` |
| 11 | 171–183, 209 | the dataset is three layers, the middle one the scenario catalogue S1–S18 | the library, the lists and the rule give the timelines — `dataset/README.md:35-46` |
| 12 | 185–187 | timelines refer to scenarios by id and bind a lane share and member names | no entry has such a knob: `binding_params` are `total_work`, `program`, `spawn_count`, `parallelism_cap`, `child_name`; the sources of the values are `bind_source` (`dataset/lists.yaml:27-28`) and `count_source` (`dataset/shapes.yaml:19`) |
| 13 | 191 | a gain of the layers is a file with the same archetype under another name | as row 9 |

### Chapter 2

| # | Lines | What it states | What is the case now, and where |
|---|---|---|---|
| 14 | 219–229 | the library's music player is TIMER then RUN | the entry is `audio-player`. Its `pattern` is still TIMER and RUN, but it describes the pooled repeats and is not compiled — `dataset/archetypes.yaml:58-68`, `:1248` |
| 15 | 215–217, 235, 337–344, 486 | there are six instructions | the schema and the contract hold one more a program may carry, `WAIT_UNTIL`, used for every recorded wake from outside — `dataset/schema/workload.schema.json:397`, `docs/simulator/interpretation-contract.md:33`. `dataset/README.md:87` still says six |
| 16 | 265–271, 494 | TIMER with its skip rule is how this dataset's periodic work runs, and the harness counts skipped ticks by it | the rule is still the contract's (`interpretation-contract.md:31`), but no file carries a TIMER: the three periodic entries replay their threads, each cycle a wake on a `cycle:` channel at its recorded time (`threads.py`, the periodic entry's paragraph). The harness reads late cycles from those wakes (`docs/harness/metrics.md` §4.3) and no skipped tick |
| 17 | 285 | the reference simulator runs the rule since stage Y, item (b) of the RQ0 gate spec | no RQ0 gate; the simulator to be built models EEVDF (the Phase 14 spec, decision 5) |
| 18 | 295–307 | channels are `input`, `upstream`, `children`, and `disk`, `io`, `net` | `input:`, `event:`, `timer:`, `app:`, `cycle:`, `children:`, `job:` — `docs/simulator/interpretation-contract.md:32`, `compiler.py:631-690` |
| 19 | 309–313, 489 | the compiler turns `WAIT: disk` into a SLEEP by a `<channel>_wait` parameter | no such rule in `dataset/tools/wlc/compiler.py`, and no entry has such a parameter; blocks are measured tables or recorded blocks, written as SLEEP |
| 20 | 321 | only the game's entry uses WAKE | the build's job members wake one another (`compiler.py:648-690`) and a replayed application's threads do (`threads.py:18-35`); the game is gone |
| 21 | 348, 384, 406–444, 492–493 | the argument for an absolute grid is told through good and bad scheduler configurations and the second measuring layer | the argument holds; what varies is the values a condition sets under one scheduler, and what is measured is the harm removed — `docs/data-contracts.md` §7, `docs/harness/metrics.md` §7 |
| 22 | 466–478, 496 | SLEEP is used on purpose by two entries, one of them `system-daemon` | SLEEP is the block between two runs of a batch job or a build's tail — `compiler.py:598-617`, `threads.py:949` |
| 23 | 480, 498 | four measured session entries stand in for the daemon | the entries are in the library, but no file gives them a thread: the session's 103 processes are listed with none — `dataset/README.md:116` |

### Chapter 3

| # | Lines | What it states | What is the case now, and where |
|---|---|---|---|
| 24 | 506–526 | the three steps, quoted with interbench as the example | the steps stand, from a measured program's observed behaviour — `docs/workload/archetype-plan.md` §1 |
| 25 | 530–607, 621–639, 645–660, 709–712 | the worked example `audio-playback`: 50,000 µs and 2,500 µs from interbench, its referee itself | no such entry; `audio-player`'s measured cycle is 49,635 µs — `dataset/archetypes.yaml:1264` |
| 26 | 609–619, 712 | `video-playback` at 16,667 and 6,667 µs | no such entry; `video-player`'s cycle is 33,348 µs — `:1234` |
| 27 | 670–676 | the plan defines "correct" as a simulated trace matching the re-enactment | the sentence is not in the plan; its step 3 names the statistics each entry must reproduce |
| 28 | 678–698, 714–715 | three referees: `meas-ci` 7, `self-consistency` 3, `none` 2 | all 32 entries have `referee: meas-ci` |
| 29 | 700–702, 716 | nothing has been set against the measurement | `dataset/tools/tests/test_measured_fidelity.py` holds the compiled library to the measured tables' quantiles, means and wake rates. A simulated trace set against real Linux is sub-task 14.14 and is not done |

### Chapter 4

| # | Lines | What it states | What is the case now, and where |
|---|---|---|---|
| 30 | 726–744 | the field list | the eight required fields stand (`linter.py:23-25`). Missing are the parameters that carry an entry now: `components`, `focus_components`, `stimulus`, `operations`, `heavy_events`, `launch`, `threads`, and `pattern.constructor` — `dataset/archetypes.yaml:38-68` |
| 31 | 756–768 | five kinds of distribution and a family declaration | two are in the library: `quantiles` (515) and `constant` (5) |
| 32 | 770–800, 1156 | lognormal, the most used distribution, taught from nothing | no entry uses one; the compiler can still draw it (`dataset/tools/wlc/sampling.py:30-53`) |
| 33 | 802–816, 1157 | lognormal by convention, and a sensitivity analysis to come after the RQ0 gate | as observed, by tables; no such analysis, no gate; the sensitivity variants are removed (the Phase 14 spec, decision 7, amended 2026-12-20) |
| 34 | 818, 1168 | 299 distributions: 290 tables, 8 constants, 1 lognormal in `game-task-chain` | 515, 5 and 0 |
| 35 | 820–987, 1158–1160 | the keystroke gap followed through two papers, and the editor of `c1-compile` at half the CPU | no such parameter and no such file; keystrokes are replayed from SWELL-KW — `dataset/README.md:90`. The note at 824 is right |
| 36 | 989–1015, 1161–1162 | how often a value is drawn, by examples of the game and three removed entries | the three levels stand (`linter.py:28`). A replayed entry draws which recording and from where, `per-task`, not each run — `threads.py:10-20` |
| 37 | 1043–1055 | `cpu-batch` binds `total_work`, a size chosen by design | it binds `total_work` and `program`, and the total is the measured one — `dataset/lists.yaml:149-150`, `:277-278` |
| 38 | 1063 | `c6-spoof` binds a designed job of 30 s by `program: spoof` | no such file and no such program in the entry — `dataset/lists.yaml:33-34` |
| 39 | 1065–1069 | the game alone is scaled to the lane | `scalable` is empty in all 32 entries |
| 40 | 1083–1104, 1114, 1118–1122 | the two kinds of note, and the rule that a source does not justify a field's name, shown on the game's entry | both rules stand (`docs/workload/archetype-plan.md` §1 and §5). The entry is gone, with the `modeling_notes` the 2026-10-17 note quotes as present; the talk is still in `dataset/sources.yaml:82` |
| 41 | 1128–1148 | the lint's eight checks; interbench's locator as the example; twelve entries | the eight stand, with more beside them: tables, components, operations, heavy events, stream files, `declared_class` refused, campaigns mapped to releases — `linter.py:40-200`. interbench is not in the registry. That `category_source` is checked for presence alone is still so (`:48-50`) |

### Chapter 5

| # | Lines | What it states | What is the case now, and where |
|---|---|---|---|
| 42 | 1180–1189, 1358–1420, 1433 | four and then seven numbers "of the real file", graded | none is in the library. The note at 1420 says the seventh, the frame period, now rests on `steamos-refresh`: its entry is gone |
| 43 | 1201–1209, 1223–1229 | the sources that serve the archetypes | of the eleven ids, `dataset/sources.yaml` holds `ocallahan-atc17`, `coetzee-arxiv12` and `lavd-ossna24`, and none gives a value. `glam` grounds the hidden tabs' count (`dataset/shapes.yaml:16-19`) |
| 44 | 1233–1277, 1429 | a deployed tool's numbers may be parameters if the claim is "we instantiated the community's model", with the sentence the paper may write | no value comes from such a tool (`docs/references.md:241`), so the paper cannot say its periodic tasks follow interbench. The citation rule itself stands (`docs/references.md`, "Citation-tier rule") |
| 45 | 1283–1308, 1390–1400, 1430 | a measured absolute ranks one step lower, as convention informed by measurement | no such step: a measured value is this software on this machine — `docs/references.md` `meas-ci`, `dataset/sources.yaml:326`. The note at 1289 is right |
| 46 | 1316–1340, 1431–1432 | what we set ourselves: spreads, block sizes, the 90/10 split, `block_cpu: 3000` | none is in the library; what is set by us is labelled `design`, `convention` or `arithmetic` (`dataset/README.md:169`) |
| 47 | 1356 | the repository still describes the 2,430 processes otherwise than the paper | corrected: `dataset/sources.yaml:107-116`, `docs/references.md:84`, `compiler-child`'s notes |

### Chapter 9

| # | Lines | What it states | What is the case now, and where |
|---|---|---|---|
| 48 | 2480–2510, 2548, 2752, 2754 | a count is a signal to the recognizer, by order of magnitude or exactly (the note at 2494), and the churn of children is material for it | processes of one name are not folded into a count, and a child started mid-run is in nothing the LLM or the rules are shown — `docs/data-contracts.md` §5, rules 1 and 4. A count matters to the simulator alone |
| 49 | 2518–2534, 2554–2620, 2755 | emergent counts shown on `c1-compile` with 100 children, a default of 2,430, a cap between -j4 and the core count; the note lists four core files | the idea stands. The builds bind 2,908 measured jobs at `parallelism_cap` 8, a convention (`dataset/lists.yaml:124-125`, `:136-137`), six members a job, `fork_cap` 48 (`compiler.py:668`); the module builds keep the measured job order (`compiler.py:744-760`). The files are gone. 2540's good and bad configurations are row 21's case |
| 50 | 2626–2721, 2756–2759 | static counts shown on `c1-browsing`'s twelve renderers, and the tab literature | the idea stands. The count is 4, from `glam` and the desktop campaign (`dataset/shapes.yaml:16-19`); the three tab studies left the references. The notes at 2643 and 2721 have the 4 right, and speak of core files and of `chrome × 5` being shown, neither of which holds |
| 51 | 2723–2745, 2760 | the one entry with a count inside it, the game | no game entry, so no exception |

### Across the front matter and the standing chapters

| # | Lines | What it states | What is the case now, and where |
|---|---|---|---|
| 52 | 13, 83, 480, 498, 818, 1015, 1063, 1104, 1122, 1168, 1420, 2494, 2620, 2643, 2721, 2745, 2762 | 17 `재구축 이후` notes describe the library, the files or the recognizer "now", as of 2026-10-17 | each is stale in part or whole, by the rows above. Six of the 23 hold: 824, 1219, 1243, 1289, 1328, 1437 |
| 53 | 7, 117, 146, 152, 181, 311, 702, 1035, 1069, 2484, 2506, 2548, 2614, 2618 | 14 lines send the reader to volumes 4 and 5 for the modes, the layers, the information asymmetry, the driver table and the catalogue, or to volumes never written | depends on the judgement of volumes 4 and 5. References to volumes 1 and 2, for states, chains, rt-app and interbench, are not of the earlier direction |

### Chapter 13

| # | Lines | What it states | What is the case now, and where |
|---|---|---|---|
| 54 | 3974–3978, 3987–3995, 4002–4023, 4030–4037, 4049–4056, 4066, 4081–4128, 4131–4209 | the glossary's and the checklist's share of the rows above: binding, timeline, the layers, TIMER's place, channels, `category_source`, `lane_share`, `scalable`, the referees, the lognormal family, harvesting, spanning, churn, the twelve entries, the sources opened | as the rows above. The terms of the event stream, of RUN, SLEEP, WAIT, WAKE, FORK and EXIT, of `lifetime`, of `sampling` and of the two kinds of count hold |

## 4. What the volume alone holds, and the new direction needs

**Nothing the new direction must have is stated only here.** The rules that stand have another home in `docs/` or in `dataset/`:

| What | Where else |
|---|---|
| what an archetype is, the boundary rules, the three steps, the two kinds of count | `docs/workload/archetype-plan.md` §1, §3, §5 (itself stale on the entries) |
| the instructions, lifetimes, how often a value is drawn, compile time against run time | `docs/simulator/interpretation-contract.md` §2 to §5 |
| why periodic work is not a SLEEP loop | `docs/simulator/interpretation-contract.md:37`, `docs/simulator/simulator-guide.md:132` |
| what each kind of source may support | `docs/references.md`, "Citation-tier rule" |
| why no public desktop trace with names exists | `docs/workload/grounding-sources.md`, "The negative result" |
| the 2,430 processes are DynamoRio's | `docs/references.md:84`, `dataset/sources.yaml:107-116` |

Three things are stated nowhere else in `docs/` and would be of use. None is a reason to keep the volume, and each has an owner:

1. **The machine behind `make -j8` in O'Callahan et al.** Lines 3193–3217: the paper's build ran `make -j8` on a quad-core laptop with 8 hardware threads (its workloads section, quoted from the USENIX PDF read on 2026-09-13). `parallelism_cap: 8` is labelled a convention, the `nproc` rule applied to an eight-thread desktop, and it holds in every build entry of `dataset/lists.yaml`; this is a published instance of it. `docs/references.md:84` has the `-j8` and not the machine. Owner: `docs/references.md`, the quotation checked again against the paper first.
2. **The arithmetic of a load that lightens itself.** Lines 394–442: a 40 % periodic task written as a SLEEP loop falls to 30.8 % when each turn waits 5 ms, and records no failure. Elsewhere the rule is stated without numbers. It is also the reason a recorded wake is replayed at its own time. Owner, if wanted: a volume of the new direction.
3. **What a source tag covers.** Lines 1332–1340 and 1378–1384: one tag on two values may support their ratio alone, and arithmetic over two sources is no longer either source's number. The labels exist (`dataset/README.md:169`); the reasoning is only here. Owner, if wanted: `docs/workload/archetype-plan.md` §5.

The volume also holds verbatim passages found nowhere else in `docs/` — interbench's manual and source, rt-app's tutorial, Dhakal et al., Roeser et al., Dubroy and Balakrishnan, the Slate article. No value of the dataset rests on them, and they stay at the tag.

**What it does not hold:** the process table, the desktop record, the labels, the lists and the rule, the recorded threads. The volumes of the new direction handed to the Backlog start from the data for these and have nothing to take from here.

## 5. If the volume leaves

Three places in the live documents name it: `docs/README.md` (lines 11, 18 and 153), `docs/guidebook/README.md:18` (its row) and `docs/guidebook/README.md:44-46` (the `재구축 이후` device, which is this volume's alone). Both READMEs send the reader of today's library to the dataset guidebook's volume 2, which teaches 29 entries and is judged by its own survey.
