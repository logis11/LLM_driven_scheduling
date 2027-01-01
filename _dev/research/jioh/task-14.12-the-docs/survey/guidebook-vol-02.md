# Survey — docs/guidebook/vol-02-related-work.md

Sub-task 14.12, the docs: the survey its spec's decision 12 asks for (which guidebook volume stays), feeding the work list of its decision 21. Read on 2027-01-01 at `be619052`: the volume whole, lines 1 to 3964; `docs/guidebook/README.md`; `docs/related-work.md`. The case now is read from the code and the Phase 14 documents. No edit was made to any of them.

In this file "the volume" is `docs/guidebook/vol-02-related-work.md`; a bare line number is a line of it. "The 14.12 spec" is `_dev/docs/spec/jioh/task-14.12-the-docs.md`; "the Phase 14 spec" is `_dev/docs/spec/jioh/phase-14-the-pivot.md`.

## 1. Judgement under decision 12

**The volume's subject stands.** Its subject is what other people built and published: how to read a systems paper, the classics behind the schedulers, and the four lines of prior work with the shipped name tables and the benchmarks. None of that was made by the change of direction, and most of its lines report a source, not this project. The earlier direction is in the places where the volume turns to "this research": the `이 연구에서는` and `논문으로` blocks (30 and 27 of them), five sections or so of body text, and the chapter summaries that repeat them.

The volume divides at one chapter and two sections:

| Side | What |
|---|---|
| stands | chapters 1 to 8, 10 and 11 |
| gone | chapter 9, the two-axis map and its empty cell (3535–3683); within chapters that stand, §7.5, the wanted-or-not axis resting on Steam's setting (3142–3160), and the two subsections of §2.7 on the boot default taken from OSTEP (739–766, 782–792) |

Chapter 9 is counted as gone because the map is the earlier claim drawn: its second axis is "generates a policy" against "makes a signal that selects a policy", and the cell it leaves for this work is the signal made from names alone. The LLM now makes neither a policy nor a signal; it gives each process a nice value (`docs/daemon/llm-conditions.md` §3; the Phase 14 spec, decision 2). What survives of the chapter is §9.2 and §9.6's general point, that choosing an axis is itself a claim.

I would put the volume on the side that stands. Chapter 9 is 149 of 3,964 lines.

## 2. The chapters

"Of the earlier direction" is a reading of how much of the chapter's text states or rests on the earlier claim, not a count of words.

| Chapter | Lines | Subject | Stands or gone | Of the earlier direction |
|---|---|---|---|---|
| front matter: title, contents, notation | 1–51 | what the volume is for; its marks | stands | some (11, 13) |
| 1장 · 이 장르의 논문을 읽는 법 | 55–263 | reading a systems paper, venues, doubting an evaluation, the four kinds of citation | stands | some: one block (177) |
| 2장 · 고전: 지금 쓰는 것들이 어디서 왔나 | 267–826 | CTSS, Liu and Layland, lottery, EEVDF, the 0.1 s literature, OSTEP, real slice values | stands | some: the project blocks, and most of §2.7 |
| 3장 · mechanism | 830–1300 | ghOSt, sched_ext, scx and its reported deployment | stands | some: §3.5 (1257–1283) alone |
| 4장 · behavior를 읽는 계열 | 1304–1469 | MLFQ and fair share as behaviour readers, scx_lavd, the line's limit | stands | some: §4.1 to §4.4 report sources; §4.5 and §4.6 (1399–1456) are mostly the earlier argument |
| 5장 · 학습된 scheduler | 1473–2197 | Decima, FIRM, Park, ASA | stands | some: the Park mapping (1927–1935) and the ASA comparison (2060–2062, 2104–2118, 2170–2172) |
| 6장 · LLM을 kernel policy에 쓰는 시도들 | 2201–2705 | SchedCP, Kgent, TuneAgent, the HPC scheduler; TuxBot and Vulcan in short | stands | some: §6.2's last subsection (2487–2523), §6.5 |
| 7장 · 이미 배포되어 있는 semantic recognition | 2709–3214 | Windows' and macOS's Game Mode, Ananicy and ananicy-cpp, the CachyOS catalogue counted | stands; §7.5 gone | some: §7.5 and §7.6, and seven passages in §7.1 to §7.4 |
| 8장 · 평가는 무엇으로 하나 | 3218–3531 | hackbench, schbench, interbench, rt-app, PCMark 10, SYSmark 30, Procyon; why none served | stands | some: the project blocks; §8.5's reason in part |
| 9장 · 지형도: 두 축과 빈칸 | 3535–3683 | the two-axis map, the empty cell | gone | most |
| 10장 · related work 절은 어떻게 쓰는가 | 3687–3849 | paragraphs as answers to objections; order; citation discipline | stands | some: §10.2, §10.3 and §10.7 are the earlier draft's plan; §10.6 is free of it but for one count |
| 11장 · 용어 정리, and the closing checklist | 3853–3964 | glossary; what a reader can now do | stands | some: two entries, two checklist lines, the pointer to the next volume |

## 3. The passages

The case now, stated once and referred to below by letter:

- **A. The output.** The LLM gives each process a nice value (`llm_nice`), or names the processes that can give way (`llm_two_answers`). No mode, no vocabulary, no driver table, no algorithm picked, no signal handed to a fixed policy. The Phase 14 spec, decisions 1 and 2; `docs/daemon/llm-conditions.md` §3, §4; `daemon/README.md:25-35`.
- **B. The input.** Every condition that decides sees one snapshot: each listed process's id, parent, name and command line, the nice value and policy its program sets on itself, and the focus. Names are not folded into counts. `docs/data-contracts.md:347-383` (§5, rules 1 to 4); `docs/daemon/llm-conditions.md` §2.
- **C. The claim.** In the shapes that hold work that is waited for and a job that can be put off, `llm_nice` with its real delay removes more of the harm than the whole-app focus rule and than the CachyOS catalogue. The combined rule is a reference, no direction stated against it. The 14.12 spec, decisions 2, 4, 7 and 8.
- **D. The questions.** Harm, reading, effect, delegation, time; named by a word, none numbered. The reading is the side each work is put on and whether the order holds, joined into no accuracy. The 14.12 spec, decision 8; `docs/harness/metrics.md` §8.
- **E. The label.** Waited for, or can be put off, from how the run was started, by `systemd.special(7)`. A label belongs to one run, not to the program: a typed upgrade and the same upgrade a timer starts carry different labels. `docs/workload/ground-truth-criteria.md` §1 (line 17), §2, §3.
- **F. The scheduler.** EEVDF is the one scheduler the contracts model: Linux v7.0, one CPU, `base_slice_us` 700, no grouping. `docs/data-contracts.md:415-480` (§7); the Phase 14 spec, decision 5. The simulator's code on `main` is not there yet: it registers MLFQ, FIFO, EDF and CFS (`simulator/src/sim.cpp:1611-1613` and its stage list), LOTTERY and the behavioural batch class having been removed with the merge of `exp/cfs-weights` (`sim.cpp:16`, `:40` and the stage line `CW`).
- **G. The dataset.** 2,809 situations in 5,618 files, from the lists of applications and jobs; no game and no Steam (`dataset/lists.yaml:33`; `dataset/build.index.json`; the Phase 14 spec, decisions 7 and 11 as amended 2026-12-20).

Passages are numbered P1 to P63. "Positioning" marks a place where the volume sets "our work" against a line of prior work; each is of the earlier claim, and the new claim is C.

### Front matter and chapter 1

| | Lines | What it states | What is the case now |
|---|---|---|---|
| P1, positioning | 11–13 | the volume's four lines show which empty cell this work stands in, and can be drawn as the figure | the cell is chapter 9's; A, C |
| P2, positioning | 177 | the comparison is with a faithfully reconstructed hand-written name list, "the strongest non-LLM implementation" of reading names | the seven conditions of `daemon/README.md:25-35`: the whole-app focus rule, the CachyOS catalogue as shipped, the combined rule. The strongest hand-written rule is the combined rule (`docs/daemon/combined-rule.md` §1), which reads start, name and focus; C. That a loss is reported as a loss still holds |

### Chapter 2

| | Lines | What it states | What is the case now |
|---|---|---|---|
| P3 | 419–421 | the language model does not read a program's own declaration; knowledge takes the place of watching behaviour | B: the snapshot carries the nice value and the policy a program sets on itself (`docs/data-contracts.md` §5, rule 2; `docs/daemon/llm-conditions.md` §2's example line) |
| P4, positioning | 423, 819 | the gap this work names: automatic classification could read only behaviour and size | the gap the new claim speaks of is which work the user is waiting for; C |
| P5 | 427 (last clause), 739–766 | the experiment's default MLFQ settings are taken from OSTEP chapter 8, and why from one chapter | F. The boot defaults are read by the simulator's own tests alone since 2026-12-31 (`harness/boot-defaults/README.md:3`). The Linux default condition is EEVDF with nothing set (`docs/data-contracts.md` §7) |
| P6 | 447 | the simulator's EDF takes the next period as the deadline; a configuration cannot carry one | F: no EDF in the contracts; no periodic job or deadline is a measure (`docs/harness/metrics.md` §4.3: a cycle is late against the next recorded cycle) |
| P7 | 509–515 | the simulator supports lottery between two classes; the ratio is marked an assumption in the configuration schema document | LOTTERY is out of the code (`simulator/src/sim.cpp:16`, `:40`) and of the contracts (F). The schema document is `docs/recognition-vocabulary.md`, which the 14.12 spec's decision 10 removes |
| P8 | 657–659 | EEVDF's concepts are not used directly in this work; the simulator runs four algorithms, MLFQ, EDF, LOTTERY and FIFO | inverted: F. This is the largest single reversal in the chapter: §2.5 becomes the section on the one scheduler the experiment runs on |
| P9 | 667, 721–723 | 0.1 s is a measurement constant of this work; the share of wake-ups over it is counted | no time after which a response counts as slow is set, and no share over one is reported (`docs/harness/metrics.md` §4.6; the Phase 14 spec's first open item, closed 2026-12-31). The literature in 669–719 is unaffected |
| P10 | 776–780 | the top slice is swept over ten values and the conclusion reported as a range if it turns | the sweep is gone; the ten files are left for the simulator's tests (`harness/boot-defaults/README.md:3`). The run's slice is 700 µs (`docs/data-contracts.md` §7) |
| P11 | 784–792 | where the simulator's allotment differs from OSTEP's example | F |
| P12 | 806 | the list of real systems' slice values is used in the paper to answer why a textbook example was the baseline | no textbook baseline; the values themselves (798–804) are sourced and stand, and 0.70 ms is the one now used |

Summary lines that repeat these: 819, 824, 825, 826. Four.

### Chapter 3

| | Lines | What it states | What is the case now |
|---|---|---|---|
| P13, positioning | 1259–1271 | this line built the actuator and this work builds the sensor; sched_ext is how a chosen policy is run | A: nothing is switched. What the LLM gives is set by a nice value or `SCHED_IDLE` on Linux's own scheduler, as ananicy-cpp sets one (`docs/data-contracts.md` §7, "Values"). sched_ext is no part of the path |
| P14, positioning | 1273–1283 | a simulator loses little because the execution layer is proven; a real kernel implementation is future work | the simulator is compared with real Linux on the same situations (sub-task 14.14), and a multi-core result on real Linux is added at the paper's completion (the Phase 14 spec, opening paragraph and Scope) |

Summary line: 1300. One. Lines 1216 and 1298, that scx_rusty's split of fast decisions inside and slow ones outside is the same idea as this work's, still hold: an LLM answers outside the scheduler, in seconds.

### Chapter 4

| | Lines | What it states | What is the case now |
|---|---|---|---|
| P15, positioning | 1316 | this line is this work's most direct opposite; if it succeeds this work is not needed | the opponents are rules a person writes; no behaviour-reading scheduler is a condition beyond the Linux default; C |
| P16 | 1371, 1381–1383 | the dataset's game, its 16.7 ms frame and its chain of 16 rest on this talk | G: no game. The talk's figures (1360–1379) stand as a report; the source entry is still in `dataset/sources.yaml:82` |
| P17, positioning | 1405–1417 | first limit: a task's property is not the machine's situation, and knowing the situation lets one change the algorithm | A: the LLM's answer is itself a value per process, and no algorithm is changed. The limit as argued does not carry over |
| P18, positioning | 1419–1436 | second limit: behaviour does not say who wanted the work; the name carries it. Shown on a typed MNIST training run against Tracker's first index | the limit stands and is the one the new claim needs. Two things in it do not: what carries the answer is how the run was started — its parents and command line — and not the name (E; the upgrade that carries both labels is the case a name cannot settle); and the treatment is "waited for" or "can be put off". Both jobs are in the lists still, as `train-terminal`, `train-editor` and `index` |
| P19 | 1438–1442 | the argument is built into the dataset as a pair; the first gate, RQ0, is judged on the training side alone because the indexer's headroom is zero under a strict idle rule | no gate (the 14.12 spec, decision 5). `idle` is a weight of 3 in the same queue, not a strict band (`docs/data-contracts.md` §7, "Weights"). The form of the argument in 1438–1440, that the input lacks the fact, stands |
| P20 | 1444–1456 | behaviour reading is kept: MLFQ demotion, a batch class read from behaviour and fixed in all four algorithms; the situation reading changes the scheduler's settings | A, F; the batch class is out of the code (`simulator/src/sim.cpp`, stage `CW`) |

Summary lines: 1462, 1465, 1467, 1469. Four.

### Chapter 5

| | Lines | What it states | What is the case now |
|---|---|---|---|
| P21 | 1927–1935 | Park's four difficulties mapped on this work: a small fixed vocabulary and a written table; output graded against labels; a validator that falls back to the default | A. Line 1931's point holds in part: no reward function, and answers are set against labels (D). Line 1933 holds, and the comparison with real Linux is now a sub-task. The check on an answer brings a nice value into range or leaves an element out; an answer that cannot be read leaves the earlier values in force and restores no default (`docs/daemon/llm-conditions.md` §6) |
| P22, positioning | 1969, 1993 | ASA is the nearest in this line; the same skeleton, recognise and then choose | A: nothing is chosen from a portfolio |
| P23 | 2011 | ASA takes 6 s to judge a change; a later chapter compares this with this work's period of judging | no later chapter of the volume does. Now: a question at every change of the list or the focus (`docs/data-contracts.md` §5, rule 6), and answers of 1.9 to 9.1 s in the trial of the wording (`docs/daemon/llm-conditions.md` §8) |
| P24, positioning | 2060–2062 | ASA's 28 pairings are close to this dataset, one interactive work and one load; theirs carry no wanted-or-not label | G and E: no application or one in front, and none, one or two jobs; the label is by how the run was started. The contrast with ASA holds and is now exact: 2062's own example, a build waited for or scheduled, is E |
| P25, positioning | 2104–2108 | no prior work measures an LLM's accuracy at reading a desktop situation from process names, in the literature to 2026-10-08; this work's ground truth is each item of the vocabulary, with consistency and distractors | B, D. The dated statement is of names and situations; the search of the 14.12 spec's decision 16 is what a new one would rest on. The facts about SchedCP and AKTS in it stand |
| P26, positioning | 2110–2118 | the one difference from ASA is the channel: numbers against names | the channel difference stands, widened by B; the output differs as well (A), so it is no longer the only one |
| P27, positioning | 2170–2172 | the one difference this work may put forward is the channel; the related-work draft says how to treat ASA | as P26; the draft is placed again (the 14.12 spec, decision 16). `docs/references.md`'s entry `asa-arxiv25` says "The channel is the only difference we may claim" and is stale with it |

Summary lines: 2192, 2194, 2195, 2196. Four.

Checked and standing: 1677 and 1937 (why no learned policy; a decision model tuned on our own data is named as follow-up research, the Phase 14 spec's decision 3), 1963–1965 and 2034–2036 (the observed counters hold no entry for who wanted the work).

### Chapter 6

| | Lines | What it states | What is the case now |
|---|---|---|---|
| P28 | 2211 | the last two works exist only as arXiv manuscripts | TuneAgent is KDD '26, as the volume's own 2613 and 2633 say (`docs/references.md`, `tuneagent-kdd26`) |
| P29 | 2233–2243, 2249 | the successor check of 2026-09-12; adjacent work by others is two, TuxBot and Vulcan | AKTS and LumOS entered with sub-task 9.12's search (`docs/references.md`, `akts-arxiv26`, `lumos-mlsys25`); `docs/related-work.md:68` dates the SchedCP check to 2026-10-08. LumOS, the one that tunes the CPU scheduler's own parameters, is nowhere in the volume; AKTS is only at 2104, 3570, 3606 and 3679 |
| P30, positioning | 2245 | Vulcan narrows what an LLM's output can reach, and this work narrows it further, to one item of a fixed vocabulary | A. The output is narrow in another way: a nice value from -20 to 19, or `SCHED_IDLE` |
| P31 | 2287 | the LLM is kept outside and only the settings are changed | outside still; what changes is processes' nice values (A) |
| P32, positioning | 2457, 2491–2497 | first difference from SchedCP: it makes a policy, this work a signal from a small vocabulary, translated by a reviewed table | A. Still true that no generated code runs |
| P33, positioning | 2499–2505 | second difference: one given workload against a stream of desktop situations, the same machine a game box at eight and a build server at nine | the setting difference stands; the game does not (G). Each question is one snapshot, asked at a change of the list or the focus |
| P34, positioning | 2507–2517 | third and most substantial difference: recognition measured by itself — accuracy, consistency, robustness to distractors | D. The reading is measured by side and by order and is not joined into an accuracy; it is one of five questions, and the claim is of the effect |
| P35, positioning | 2519–2523 | the defence against "SchedCP for desktops" is the output contract and the measurement layer | C; the objection stands, its answer does not. The caution in 2523 on the commented-out question stands |
| P36 | 2603 | recognition's accuracy is not enough; the kind of error must be seen | D: an answer that lowers a waited-for work is the error named beforehand |
| P37 | 2605–2607 | this work also has a validator, over an allowed vocabulary and ranges | the check of `docs/daemon/llm-conditions.md` §6: the range of a nice value, an integer, a `pid` in the snapshot |
| P38, positioning | 2667 | the HPC work lets the LLM make every decision; this work has it give a situation judgement at a slow period | A; it decides values, at each change of the list or the focus |
| P39, positioning | 2669–2683 | the table of four works and this one, whose output is "a situation signal", neither code nor a setting | A: the output is a value the kernel reads. Four works of the line in `docs/related-work.md:32` are not in the table — TuxBot, Vulcan, LumOS and AKTS — so its counts, "four" and "three of the four", are of an older set |

Summary lines: 2691, 2698, 2701. Three.

A slip of the volume's own, not of the direction: 2695 says the kernel build reached 1.79× "after three iterations"; the three iterations are schbench's (2375), and the build's count is not stated (2355). Lines 2437–2439 lost their quote mark on the first line of a block.

### Chapter 7

| | Lines | What it states | What is the case now |
|---|---|---|---|
| P40, positioning | 2717–2721 | the name-list daemon does the same kind of thing as this work; what this chapter holds is the real opponent | C. The catalogue is one of two opponents; the other, the whole-app focus rule, and the shipped tools it rests on are not in the chapter (§4 below) |
| P41 | 2767, 2869–2873 | Game Mode cannot be reconstructed, so the open software is the one reconstructed as a condition | no Game Mode condition is needed: no game (G). The fact in 2759–2763, that no Microsoft page says how a game is recognised, stands (`docs/references.md`, `gamemode-docs`) |
| P42 | 2905–2915, 3184 (first half) | the deployed table can also read command-line arguments | true of upstream Ananicy alone. ananicy-cpp, which CachyOS ships, matches by the basename of `argv[0]` and has no `cmdlines` (`docs/references.md`, `ananicy`; `daemon/tools/conditions/catalogue.py:1-19`). Stale before the change of direction as well |
| P43 | 2917–2919, 3184 (second half) | the LLM is shown less than the table: names, their count and the focus, no path and no command line; a handicap taken on purpose | reversed: B. The LLM sees command lines, parents and the focus, and ananicy-cpp reads less than it. Rules and the LLM see the same snapshot |
| P44 | 2962, 3126 | the catalogue is what this work reconstructs | the condition runs the catalogue itself, fetched at the pinned commit (`make catalogue`, `daemon/README.md:21`; `daemon/tools/conditions/catalogue.py`) |
| P45 | 3083–3085 | when building the condition the catalogue's residue is cleaned up, and that choice is documented | nothing is cleaned: lines are read as ananicy-cpp reads them, cut from the first `{` to the last `}` (`catalogue.py:7-8`), so the line with the stray `+` is a rule |
| P46 | 3128 | the catalogue shows that a wanted-or-not axis exists in practice, and grounds the dataset | E is the ground. `docs/references.md`, `ananicy-rules`: "not a wanted/unwanted judgement by any of its maintainers" |
| P47 | 3142–3160 | §7.5 whole: Steam's download setting grounds the vocabulary's `background_wanted` | E, G: no such attribute, no Steam. 3146 holds one point that carries over, that a name alone does not say whether the user asked |
| P48, positioning | 3164–3176 | the chapter's software proves the premise, that names carry scheduling information; its two limits are enumeration and staleness | the limits are still the catalogue's (`docs/references.md`, `ananicy-rules`, its enumeration-cost line). What the catalogue does against the labels on the dataset is now known: it lowers a typed `7z` archive and raises a module build a timer starts (the 14.12 spec, decision 4) |
| P49, positioning | 3178–3194 | the claim in one line: same input, same kind of output, the table replaced by knowledge; the headline cases are those a name table cannot follow | A, B, C. The input is not the same as the catalogue's. That the dataset holds no job where the combined rule parts from the label is stated as a limit, so "what a rule cannot follow" is not tested against it. 3190's "beating the default is not hard" has no source |

Summary lines: 3202 (last clause), 3206 (last sentence), 3210, 3212, 3213, 3214. Six.

### Chapter 8

| | Lines | What it states | What is the case now |
|---|---|---|---|
| P50 | 3226 | three later volumes treat the dataset | `docs/guidebook/README.md:18-20` sends volumes 7 and 8 to the dataset guidebook; what it says will depend on that guidebook's own judgement |
| P51 | 3284 | wake-up latency is the most important number of this work | a run's number is the sum of its responses to keystrokes or outside events, its count of late cycles, or a job's time to finish (`docs/harness/metrics.md` §3, §4.5) |
| P52 | 3288 | schbench is the precedent for reporting latency by percentile | percentiles are reported and not scored (`docs/harness/metrics.md` §4.6); the precedent holds for that table alone |
| P53 | 3322–3324 | interbench's work models are one ground of the dataset | no dataset value derives from it (`docs/references.md`, `interbench`). Stale before the change of direction as well |
| P54 | 3352–3356 | rt-app is the format's precedent; the format's operations are run, sleep, timer, wait, wake, spawn and exit | the precedent is still cited (`docs/workload/archetype-plan.md:10`); the list lacks `WAIT_UNTIL`, by which a recorded thread is replayed (`docs/simulator/interpretation-contract.md:33`) |
| P55 | 3379 | PCMark's groups overlap with items of this work's vocabulary | no vocabulary (A) |
| P56 | 3442 | SYSmark's mixed scenario carries no label telling the system what the situation is | the label wanted is a job's, waited for or can be put off, and it is never shown to the LLM (E; `docs/data-contracts.md` §5, rule 4) |
| P57 | 3472–3474 | the Procyon page can be cited for putting a local AI work in the dataset | no such application or job in `dataset/lists.yaml` or `dataset/archetypes.yaml`. The existence fact stands |
| P58 | 3492–3512 | why no benchmark served: no label of intent; a pair of works with opposite correct settings; labels to grade recognition | the first reason stands in the form of E: none says how a run was started. "Opposite correct settings" and "the name carries it" are the earlier claim (P18); the labels serve the reading and the ground-truth condition (D; `daemon/README.md:33`) |

Summary lines: 3528 (last sentence), 3531. Two.

### Chapter 9 — gone, listed for the work list

| | Lines | What it states | What is the case now |
|---|---|---|---|
| P59, positioning | 3539–3628, 3636–3646, 3668–3670 | the two axes, the figure, the cells, and that this work fills the dynamic place of the cell that reads names and makes a signal; the figure is a candidate for the paper | A, B, C. Beside the change of claim one statement is now false as a fact, in four places (3575–3579, 3622, 3644, 3681) and in `docs/related-work.md:48`: that the one documented recogniser deployed in this cell is the static name table of ananicy-cpp. system76-scheduler sets priority from a process's name, its ancestors' names, its cgroup and the focus, and ships enabled on Pop!_OS (`docs/references.md`, `system76-scheduler`, verified 2026-12-19) |

Summary lines: 3676–3683. One block. What is source-reporting in the chapter repeats chapters 3 to 7. Grouped as one passage because the chapter's verdict is one; by section it is seven.

### Chapter 10

| | Lines | What it states | What is the case now |
|---|---|---|---|
| P60, positioning | 3701–3715 | the five objections and their answers, copied from the related-work draft: actuator and not sensor; a task's property and not the machine's; the channel and not the skeleton; output contract and measurement layer; the name table in two conditions, as shipped and at its strongest | the answers fall with A to D. The fifth names `strongest_name_table`, which is no condition (`daemon/README.md:25-35`). The draft is placed again (the 14.12 spec, decision 16) |
| P61, positioning | 3721–3743 | why the draft's sections stand in their order, the execution layer first and the name table last as the thing to be replaced; why scx_lavd is treated generously, as the strongest form of the position this work opposes | the order is the earlier draft's. The claim's opponents now are two rules, the whole-app focus rule and the catalogue (C); the draft has the catalogue alone. The general advice, state the other side at its strongest, stands and is what the combined rule does |
| P62 | 3773 | two adjacent works had appeared | as P29. The advice stands |
| P63, positioning | 3817–3834 | which chapter becomes which part of the paper; the volume converges on one sentence, inference put where a hand-written table is | C; the rows for the classics ("ground of the settings"), the mechanism line ("justifies the simulator") and the map fall with P5, P14 and P59 |

Summary lines: 3841, 3842, 3846. Three. Checked and standing: §10.5 (3745–3753), and §10.6 but for 3773.

### Chapter 11 and the closing checklist

Four small places, all echoes of the above: 3909 (ASA, "the same skeleton as this work"), 3910 (the expert portfolio, "the common skeleton of ASA and this work"), 3944 (the reader can draw the two axes), 3955 (the reader can state the three differences from the nearest prior work). Line 3964 points to the next volume, which waits on that volume's own judgement.

### The count

| | Count |
|---|---|
| passages in the body, P1 to P63 | 63 |
| of them positioning | 27 |
| summary lines that repeat them | 28, the chapter 9 summary counted once |
| glossary and checklist echoes | 4, and the pointer at 3964 |

If chapter 9 leaves, 62 passages are left to correct in the chapters that stay. Three of the 63 were stale before 2026-12-17 for another reason: P28, P42 and P53.

## 4. The shipped name tables and the LLM agents, for decision 16

The volume gives an id of `docs/references.md` once, `ananicy-rules` at 3208. The ids below were matched here from the titles, links and commits it does give.

### Shipped tables, categories and declarations

| Source | Where in the volume | What it holds |
|---|---|---|
| `ananicy` | 2875–2958, 3130–3140 | upstream's self-description, the rule's form, the `cmdlines` field (upstream alone, P42), the settings of the C++ version, types; that the two lineages no longer share type names |
| `ananicy-rules` | 2960–3128, 3208–3211 | the catalogue at `03ef03fb`: the type definitions in full with their nice values, 361 files, 15,813 entries, 13,528 of them games, the residue, how an entry is added, one game under two types. Agrees with the entry in `docs/references.md` |
| `cachyos-settings` | 2715, 3200 | that CachyOS installs and enables it by default; no source named at either place |
| `gamemode-docs` | 2723–2803, 2817–2845, 2857–2873 | resource model, foreground and focus as the condition, revocation, opt-out, deprecation; that recognition is documented nowhere |
| `xbox-gamemode` | 2805–2815 | driver installs and restart notices held back during play |
| `apple-gamemode`, `apple-lssupportsgamemode` | 2847–2855 | on at full screen; the declaration key |
| `feral-gamemode` | 3584–3585, 3626 | named as a declaration, two mentions |
| `steam-downloads`, `steam-for-linux-8821` | 3142–3160 | the download setting; an install started in play |

Not in the volume, and verified in `docs/references.md` by sub-tasks 14.3 and 14.4 for the new direction:

- `system76-scheduler` — name, ancestors, cgroup and focus; lowers `make`, `gcc`, `cargo` and `tar` by name whoever started them; the base of the combined rule.
- `uresourced` — a focused application's CPU weight 300 against 100; enabled on Fedora Workstation.
- `win-qos` — Windows' level by window and focus, descendants included; what the whole-app focus rule rests on. `win-priority-boosts`, the foreground boost, is in `docs/related-work.md:16` and only alluded to at 2861.
- `systemd-special`, `systemd-desktop-environments` — a division by how a run was started, by slice.
- `packagekit`, `gnome-software` — background and interactive requests inside one daemon.

The search records are `_dev/research/jioh/task-14.4-the-combined-rule/search/shipped-rules.md` (its §E is a table by tool, its §F what was not read) and `_dev/research/jioh/task-14.3-ground-truth-criteria/search/`.

So chapter 7 covers the CachyOS opponent well and the focus-rule opponent not at all. Handed to whoever corrects it: whether that is closed in this volume or left to the Backlog's new volumes is decision 12's ("no new volume is written in 14.12") and is not judged here.

### LLM agents for kernel policy

| Source | Where in the volume | How fully |
|---|---|---|
| `schedcp-mlsys25` | 2213–2523 | in full: versions, structure, results, cost, the failed attempts, the four questions |
| `kgent-ebpf24` | 2525–2607 | in full, with the ablation table |
| `tuneagent-kdd26` | 2611–2637 | problem, result, the change of name, author and venue |
| `jadhav-arxiv25` | 2639–2667 | setup, scope, the trade-off against real-time use |
| `tuxbot-arxiv26` | 2241, 2247 | one paragraph |
| `vulcan-arxiv25` | 2243–2247 | one paragraph |
| `akts-arxiv26` | 2104, 3570, 3606, 3679 | its measurement and its place on the map; no section |
| `lumos-mlsys25` | nowhere | — |
| `asa-arxiv25` (learned, not an LLM) | 1967–2172 | in full |

None of these sets the priority of a desktop's processes, by what the volume and `docs/references.md` say of them: SchedCP configures or writes a whole scheduler, LumOS sets two global CFS parameters, TuxBot leaves the CPU scheduler's fast path out, AKTS switches policies. Whether anyone does is the question of the search in decision 16.

## 5. What is stated nowhere else in docs/ and the new direction still needs

Checked by searching the other files under `docs/` for the volume's quotations and figures. `docs/references.md` holds the key figures of most sources in its `role` lines, in English and compressed; the following are only here, or only here as an explanation.

1. **EEVDF explained from the paper** (517–663): virtual time, eligible time, virtual deadline and lag in prose, the bound and its steady condition, and the line that the guarantee is of shares and not of responsiveness (661). `docs/references.md`'s `eevdf-tr95` has the definitions; other documents mention them in a clause and none was found to explain them at this length. The experiment now runs on this scheduler alone.
2. **The rules of citation as a lesson** (203–250, 3755–3815): what each kind of source may support, that "looked and not there" is a finding, versions, abstract against body. The rule itself is in `docs/references.md`; the reasons and the cases are only here.
3. **The catalogue's type file quoted whole with its comments** (2974–3021), and what the numbers say of it. The catalogue is an opponent the claim names; `docs/references.md` has the values without the comments; `docs/guidebook/vol-06-archetypes-and-grounding.md` (about 1620–1640 and 1990–2021) quotes some of the types with theirs.
4. **SchedCP read through** (2213–2485): the three services, the four agents, the 13.57 s build against 33 minutes and $6 to make the first scheduler. The build time is in no other document. It is the nearest prior work still.
5. **Jadhav et al. as the reason the LLM is kept out of the decision path** (2645–2667). The time question is about what an answer's seconds cost.
6. **ASA's table of what it reads** (2017–2036), item by item, with the observation that no column could hold who wanted the work. The entry in `docs/references.md` lists the groups alone.
7. **Why a behaviour reader lacks the fact** as a form of argument (1438–1440): "the input does not hold it" against "it performs worse". `docs/research-claims.md:23-25` and `:40` make the same argument, and that document is written again whole.
8. **The ghOSt paper's detail** (852–1093), its overhead table among it. Only here, and not needed by the new direction beyond one sentence; listed so that its loss, were the volume to leave, is known.

## 6. Other files that name this volume's sections

A renumbering or a removal of a chapter touches these:

- `docs/references.md:241` (ch. 8.3, `interbench`), `:245` (ch. 8.3, `rt-app`), `:257` (rt-tests' commit, `hackbench`), `:1103` (§3.2, `ghost-userspace`), `:1134` (§6.2, `schedcp-mlsys25`).
- `docs/README.md:14` and `:149`, which describe the volume by "the two-axis map" and "the empty quadrant".
- `docs/guidebook/README.md:14`; its list of marks at 29–40 fits the volume, which uses `이 연구에서는`, `논문으로` and `확인한 방식`, and defines `코드로` (43) without using it.

None names chapter 9 by number.

The other volumes refer back to this one in prose as "2권"; `docs/guidebook/vol-06-archetypes-and-grounding.md` does so at 1623 and 1995 for the catalogue's type file. In the dataset guidebook "2권" can also mean that series' own second volume.
