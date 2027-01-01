# Survey — guidebook volumes 4 and 5

Read 2027-01-01 for the work list of sub-task 14.12 (the spec's decision 21), judged under its decision 12: a volume whose subject is gone leaves `docs/`; a volume whose subject stands stays and the passages of the earlier direction in it are corrected; no new volume is written in 14.12.

Both volumes were read whole. `V4` is `docs/guidebook/vol-04-experiment-design.md` (1,899 lines), `V5` is `docs/guidebook/vol-05-shared-vocabulary.md` (2,738 lines). Other paths are from the repository's root.

How a chapter is marked:

- **stands** — what the chapter explains exists today in the code or in a Phase 14 document, in the form taught, apart from its examples and names.
- **gone** — what the chapter explains does not exist today. That another thing now answers the same question does not make a chapter stand.
- **divides** — sections fall on both sides; they are named.

---

## Volume 4 — 실험의 뼈대 (the skeleton of the experiment)

### 1. Judgement

**The subject is gone; the volume leaves. It divides, and this is the side I would put it on.**

- In one sentence of its own (V4:3, V4:9) the subject is how the claim is turned into something measured, and that question stands. What the volume teaches as the answer is the earlier experiment: a scale from `fixed` to `oracle`, eight conditions around a driver table, the Layer 1 grader, the scoring spec, the guard spec, the five workload Families, the RQ0 gate spec. None of these is on `main` (`harness/scoring/`, `harness/experiments/`, `daemon/driver-table/` and `dataset/timelines/` do not exist), and `docs/harness/metrics.md` was written again with none of the earlier document kept.
- Stands: chapter 2 (hold everything but one thing fixed; inference as delay), chapter 9 (no randomness at run time), chapter 10 in its argument (fix before seeing), 463 lines. Divides: chapters 4, 7 and 8, 508 lines, of which the standing sections are about 150. Gone: chapters 1, 3, 5 and 6, 779 lines, and most of the glossary (chapter 11).
- Keeping the volume would mean writing chapters 1, 3, 5 and 6 anew, for the harm, the share, the seven conditions, the five kinds of measure and the report. That is a new volume, which decision 12 hands to the Backlog, and not a correction of passages.

The other side, for 인지오's reading: if the question of V4:3 is taken as the subject, the volume stays, and the cost is the rewriting just named. A third course, keeping only chapters 2, 9 and 10, is a volume of another scope and is not one of decision 12's two outcomes.

If it leaves, §4 below lists what it holds that should not be lost with it.

### 2. Chapters

| Chapter | Lines | Subject | Stands or gone | Of the earlier direction |
|---|---|---|---|---|
| opening and contents | 1–31 | the claim as a chain of links 1 to 7; the contents | gone | most |
| 1장 · 무엇을 측정 가능하게 만들어야 하는가 | 33–254 | the scale from `fixed` to `oracle`, the share, the floors | gone. §1.2's problem (files measured in different units) and §1.6's rule (a share is never cut) have successors in `docs/harness/metrics.md` §3 and §7.1 | most |
| 2장 · 하나만 바꾼다 | 256–437 | one variable; the same workload under every condition; inference as delay | stands | some |
| 3장 · 조건 여덟 개 | 439–619 | the eight conditions as a ladder | gone: there are seven, others (`docs/data-contracts.md` §11, lines 661–670) | all |
| 4장 · 두 층으로 잰다 | 621–815 | Layer 1 (recognition accuracy) and Layer 2 (system result) | divides. §4.1, §4.2 and §4.6 stand in their argument: the reading is measured apart from the effect (`docs/harness/metrics.md` §8). §4.3 to §4.5 gone, except the passage on the model's stated reason (712–722) | most |
| 5장 · 무엇을 숫자로 삼는가 | 817–988 | the metrics in four groups; the four that are scored | gone. §5.1, definitions agreed before any run, stands | most |
| 6장 · 점수를 어떻게 만드는가 | 990–1193 | the scoring spec: terms, weights, windows | gone | all |
| 7장 · 점수와 별개로 항상 보는 것 | 1195–1337 | the eight guards | divides. §7.1, §7.2, §7.6 and §7.8 stand as subjects; §7.3 to §7.5 and §7.7 gone | most |
| 8장 · 어떤 workload가 필요한가 | 1339–1508 | information asymmetry; the five Families; balance | divides. §8.2 stands, with its table changed; the rest gone | most |
| 9장 · 두 번 돌려서 같은 결과가 나오게 하기 | 1510–1631 | no randomness at run time; what randomness is left; reuse of runs | stands | some |
| 10장 · 결과를 보기 전에 못 박기 | 1633–1791 | why and how the rules are fixed before a result | stands in §10.1 to §10.3 and §10.7; §10.4 to §10.6 (the RQ0 gate spec, the sensitivity sweep, the order on failure) gone | some |
| 11장 · 용어 정리 | 1793–1867 | glossary, 40 terms | most of its terms gone | most |
| closing check list | 1869–1899 | what a reader should be able to do | follows the chapters | most |

### 3. In what stands: the passages of the earlier direction, or stale

29 rows in all. They are needed only if the volume, or a part of it, is kept.

**Chapter 2 (10 rows)**

| Lines | States | Now, and where it is read |
|---|---|---|
| 270–303, 429 | a consumer divides into recognizer and executor; the figure shows `fixed`, `random`, `shipped_catalogue`, `strongest_name_table`, three LLM variants and `oracle` over one executor with the same algorithm, parameters and cap | the daemon writes a schedule of nice values and policies, and the simulator applies it without knowing who produced it (`docs/data-contracts.md` §7, lines 417–436). Seven conditions (§11, lines 661–670; `daemon/README.md`, lines 25–35). What is held fixed is the simulated machine and the run's two settings, `base_slice_us` and `context_switch_us` (§7, line 442) |
| 303, 423, 435 | any difference is due to recognition | the difference is due to the values set and to when they take effect; five of the seven conditions have no LLM (§11) |
| 305–309, 430 | every condition implements one interface, and no condition can receive more than another | the snapshot is the same for every condition that decides (§5, line 367). Two differences now exist by contract: the ground-truth condition alone reads the labels (§4, line 345), and the LLM conditions alone are a loop that reads the trace for who has ended (§5, rule 7, line 381) |
| 313–321, 431 | every condition meets the same workload | still so (`dataset/README.md`, line 3). Not said here: the snapshots and the query points of one file can differ between conditions, a job ending sooner under one schedule than another (§5, rule 7, line 381) |
| 335 | the conditions without load: the one that reads the answer, the two name tables, the one that does nothing | the Linux default, the whole-app focus rule, the CachyOS catalogue, the combined rule, the ground truth (§11) |
| 343–361, 433 | the result is stamped late by the measured time | still so for the LLM conditions (§7, **Time**, line 456). Added since: each LLM run is made a second time with every answer applied at once, and the difference is the cost of the seconds (`docs/harness/metrics.md` §6, line 133) |
| 350, 386, 391, 397 | the question is asked when the set of processes changes | asked when a listed process starts, a listed process ends, or the focus moves (§5, rule 6, line 379) |
| 367, 434 | the simulator's document states the decision, its reason, and the sentence not to model the daemon as a task | true today of `docs/simulator/simulator-guide.md` §11 (lines 331–335), which decision 15 writes again: see §4, item 1 |
| 375–415 | the worked example: a game, a Steam download at 60 s, under `fixed`, `oracle` and `llm_vocab`, with 1.4 s of inference | the game and Steam are in no list (`dataset/lists.yaml`; the Phase 14 spec, decision 7 as amended 2026-12-20). No such conditions. Answers seen took 1.9 to 9.1 s (`docs/daemon/llm-conditions.md` §8, line 139) |
| 409–413 | `fixed` less `oracle` is all that can be gained; `oracle` less `llm_vocab` divides into wrong answers and delay, told apart by grading the recognition | the harm is the Linux default less the solo run (`docs/harness/metrics.md` §7.1). The ground-truth condition raises nothing and is no upper bound (the 14.12 spec, decision 5). The delay is told apart by the run at zero delay (§6) |

**Chapter 4, the standing sections: 621–658, 712–722, 790–798 (4 rows)**

| Lines | States | Now, and where it is read |
|---|---|---|
| 641–652 | Layer 1 compares an answer with the segment's label; Layer 2 is the ladder | the reading sets each answer against each labelled work: lowered, left, raised, lowered in part, and whether the order holds (`docs/harness/metrics.md` §8, lines 175–181). It is counts, not one accuracy (line 181). The names Layer 1 and Layer 2 are in no Phase 14 document |
| 647–656 | the table of high or low recognition against good or flat result, and the sentence that the behaviour-based heuristic was already enough | no cut makes a reading high or a result good (the Phase 14 spec, decision 11). The heuristic meant is MLFQ's; the simulator is to model EEVDF alone (the Phase 14 spec, decision 5) |
| 712–722 | the model's reason is not graded and is read when an answer is wrong, to tell a program not known from a wrong conclusion | the one-sentence reading of an answer is kept and read by a person when an answer is wrong (`docs/daemon/llm-conditions.md` §3, line 43; `docs/harness/metrics.md` §8, line 173). The remedies named, the prompt and the table, no longer hold: the wording is fixed (`llm-conditions.md` §8, line 83) and there is no table |
| 792–798 | the nearest prior work measures only the final performance | not checked here; `docs/related-work.md` is placed again under decision 16 |

**Chapter 7, the standing sections: 1195–1225, 1274–1282, 1308–1320 (5 rows)**

| Lines | States | Now, and where it is read |
|---|---|---|
| 1201–1211 | four examples of a good score that is void: time spent on the fallback, a rerun that differs, a task waiting over 30 s, a pair given one configuration | the second alone is a guard now. The seven are determinism, the stimulus, a job's end, the simulator, the work, the loop, the observations (`docs/harness/metrics.md` §9, lines 189–197). No starvation bound stands (`docs/data-contracts.md` §9, line 593) |
| 1213, 1318–1320 | the guards and their thresholds are in a data file, the guard spec, with a version the RQ0 gate spec pins | no such file. The guards are stated in `docs/harness/metrics.md` §9 and written in `harness/tools/harness/primitives.py` and `runner.py`; none has a threshold |
| 1223 | when one guard fails, the run's score is not read | a guard refuses the run and its values are not kept (§9, line 187) |
| 1276–1280 | the same input twice gives the same record; with the same configuration and seed the number comes again | every program is started twice, the daemon as well as the simulator, and the bytes compared (`harness/tools/harness/runner.py`, lines 78, 201–204, 242, 258). A run is made again from the workload file, the setting and, for an LLM condition, the store of answers (`docs/data-contracts.md` §11, line 676), not from a seed |
| 1284–1306 | the guard on the intent pairs, and its two corrections | gone with the C2 pairs. Its lesson, that a check can be void and pass, is history |

**Chapter 8, §8.2: 1353–1389 (3 rows)**

| Lines | States | Now, and where it is read |
|---|---|---|
| 1359–1369, 1387 | the recognizer sees names, counts and the focus holder's name; no path, no command line | each process's `pid`, parent, name, command line, the nice value and policy its program sets on itself, and the focus; names are not folded into counts (`docs/data-contracts.md` §5, rules 1 to 3, lines 369–373). The rules see the same (line 367) |
| 1363, 1375 | the label is for `oracle` and the recognition grader | for the ground-truth condition and the harness (§4, lines 220 and 345). The harness reads it for the scored works, the harm and the reading (`docs/harness/metrics.md` §1, §8) |
| 1371–1373, 1383 | the model never sees behaviour, or the claim (names tell what behaviour cannot) cannot be tested | CPU usage and run time are still not shown (§5, rule 4, line 375). The ground given is the earlier claim's: see §4, item 5 |

**Chapter 9 (3 rows)**

| Lines | States | Now, and where it is read |
|---|---|---|
| 1516, 1526, 1538–1563, 1575 | "recognizer만", the seed of a result, two quotations of the proposal | the facts stand (`docs/simulator/interpretation-contract.md` §1 and §2, lines 12 and 16; `dataset/README.md`, lines 3 and 48; `dataset/tools/wlc/sampling.py`). The quoted text is `docs/research-proposal.md` line 716, which is written again. The seed is read from the situation's id, so the two files of a situation draw alike (`dataset/README.md`, line 114) |
| 1581–1603 | two kinds of randomness are left: the `random` condition, over 100 seeds, and the LLM's answers, measured as consistency | there is no `random` condition. The LLM's answers are kept in a store under what was asked and the number of the asking (`docs/data-contracts.md` §11, line 674); each asking is a run, and the least, median, greatest and mean are reported (`docs/harness/metrics.md` §7.5). Hosted models differ between runs even when configured to be deterministic (`docs/references.md`, lines 1248–1249) |
| 1605–1617 | 51 files by eight conditions; a change of the grading code does not run the simulation again; the program's version is in the key | 5,618 files; the runs of each are `docs/harness/metrics.md` §6. The key holds the file, its artifact hash, the versions of the daemon, the simulator and the harness, and the plan (`harness/tools/harness/runner.py`, lines 383–386). The trace is deleted once its values are taken, so a change to a module that measures (`index`, `primitives`, `reader`, `reading`, `runner`; lines 42–44) runs the file again; only the scorer and the report work from kept values. Two runs whose schedules hold the same entries are one run of the simulator (§6, line 135) |

**Chapter 10 (4 rows)**

| Lines | States | Now, and where it is read |
|---|---|---|
| 1637, 1643–1651 | the examples: 51 files, twelve won, a pass line of a half, the 99th percentile | no pass line (the Phase 14 spec, decision 11); a run's number is a sum, and percentiles are reported and not scored (`docs/harness/metrics.md` §4.5, §4.6) |
| 1683–1711 | the RQ0 gate spec fixes the judging files, the pass line, the gap, the seeds; an evaluator reads that file alone | no gate, no evaluator. What is fixed, and where: the ground-truth criteria (`docs/workload/ground-truth-criteria.md`, line 4), the two rules (`docs/daemon/combined-rule.md` §10), the LLM's wording (`docs/daemon/llm-conditions.md` §8), the measures (`docs/harness/metrics.md` §11), and the claim with what counts against it (the 14.12 spec, decisions 1 and 8) |
| 1713–1743 | the sensitivity sweep over the boot default, the gap, the floors and the table's cap, reported as a range | none of the four values exists. What is varied is each rule's settings, each work taking its most favourable (`docs/harness/metrics.md` §7.2), and the LLM's two delays (§6) |
| 1745–1757 | on failure, suspect the table first and the workload last | no gate to fail, no table. What may be corrected after the fixing, and how, is `docs/harness/metrics.md` §11 and §13, `combined-rule.md` §10 and §12, `llm-conditions.md` §8 and §9 |

**Chapter 11.** Terms that stand, or need only their text changed: `censored`, `guard`, 정보 비대칭, `byte-identical demand`, `pre-registration`, `execution cache`, `run-to-run consistency`, and `share` with another definition. The other 32 rows are of the earlier direction.

### 4. What the volume holds that the new direction still needs

Set against `docs/harness/metrics.md` and then the rest of `docs/`. None of these is a ground that `docs/harness/metrics.md` states.

| # | What | V4 | Where else it is stated |
|---|---|---|---|
| 1 | **Why the LLM's inference is a delay and not a task in the simulator.** As a task it would load the LLM conditions alone, and a difference would mix the gain of the reading with a load of its own making. The price paid: the CPU an inference uses is not measured | 323–373, 415, 432–434 | In full only in `docs/simulator/simulator-guide.md` §11 (lines 331–335), which decision 15 writes again. `docs/data-contracts.md` §7 (line 456) and `docs/harness/metrics.md` §6 state the stamping without the reason. No Phase 14 document states the unmeasured CPU cost as a limit. **The most exposed item** |
| 2 | **Why the simulator draws nothing at run time.** A draw made during the run would come in another order under another schedule, so the conditions would meet different workloads | 1524–1565 | The rule is in `docs/simulator/interpretation-contract.md` §1 and §2, `dataset/README.md` line 3 and `docs/background-guide.md` lines 118 and 185. The argument from the order of draws is in `docs/research-proposal.md` line 716 alone, which is written again. `docs/guidebook/dataset/07-build-gate-manifests-ci-tests.md` line 49 says why the files must be equal, not how a draw would break it. `docs/harness/metrics.md` has the consequence (§4.5) and the guard (§9) |
| 3 | **Why what is measured is fixed before a result is seen.** With the rules chosen after, any result can be given a story; written in a committed file, a later change leaves a trace | 1635–1681 | `docs/harness/metrics.md` §11 states what is fixed and what fixing means, not why. `docs/research-proposal.md` line 683 has one sentence on agreeing definitions first, and `docs/guidebook/vol-03-the-research.md` lines 1851 and 2974 a shorter form of the argument |
| 4 | **What fixing beforehand does not protect against.** A loose criterion, a thing left out of the list, the reading of the numbers | 1759–1769 | Not found elsewhere in `docs/` (searched by 사전 등록, "pre-regist", "before any run" and the like) |
| 5 | **Why the LLM is not shown CPU usage or run time.** | 1371–1385 | `docs/data-contracts.md` §5, rule 4, and the Phase 14 spec's decision 4 state that it is not shown, without a reason. The reason here and in `docs/research-proposal.md` lines 612–618 rests on the earlier claim; whether it holds for the new one is to be decided, not carried over |
| 6 | **Why the reading is measured apart from the effect.** One number cannot say whether the LLM misread or read rightly to no gain | 623–658 | `docs/harness/metrics.md` §8 defines the reading and keeps it out of the share; it does not say why, nor how the two are read together |
| 7 | **Why a guard is no part of a score.** In a sum, a good result could cover a void run; and a guard that fails is mostly a fault of the tools | 1308–1316 | `docs/harness/metrics.md` §9 states that a guard refuses a run, without the reason |
| 8 | **Why a share is not cut at 0 or 1.** Cutting loses what was measured | 160–168 | `docs/harness/metrics.md` §7.1 states the rule without the reason. The second reason here (170), a sign of a badly filled table, is gone |
| 9 | **That the side arguing for the LLM writes the opponents.** | 510–520 | `docs/daemon/combined-rule.md` §1 says the rule is the strongest a person can write, not who writes it. 인지오 makes the rules and the LLM conditions both (the 14.12 spec, decision 13), so the fact still holds |
| 10 | **That a part which answers differently on one input is a question of fitness, not of performance.** | 692–700 | `docs/research-claims.md` line 204, which is written again. `docs/harness/metrics.md` §7.5 reports the askings without this reading |

One thing it states that now runs against the measures: the tail is scored and not the mean (V4:859–869). `docs/harness/metrics.md` §4.5 scores the sum and gives its reason (line 98). Nothing is to be carried over.

---

## Volume 5 — 공유 어휘 (the shared vocabulary)

### 1. Judgement

**The subject is gone; the volume leaves.** It does not divide: no chapter stands.

- Its question is why the sixteen modes and the one attribute are this list (V5:3, V5:11). The Phase 14 spec's decision 1 removes the modes, the vocabulary, the research question that evaluated it and the grading of the mode; its amendment of 2026-12-20 removes the labels from the files too. A workload file carries no segment of mode or attributes (`docs/data-contracts.md` §4, line 220).
- The document it teaches, `docs/recognition-vocabulary.md` (V5:132, V5:611), is removed by the 14.12 spec's decision 10.
- Of the four readers of the list (V5:38–57), none reads it: the LLM answers nice values or names processes (`docs/daemon/llm-conditions.md` §3), the files carry a label per job, the grader and the driver table are not on `main`.

### 2. Chapters

| Chapter | Lines | Subject | Stands or gone | Of the earlier direction |
|---|---|---|---|---|
| opening and contents | 1–30 | the question and what is left out | gone | all |
| 1장 · 어휘가 왜 계약인가 | 32–196 | one list read in four places; what a contract is; what a change costs | gone. §1.4 (120–128), what a contract is, holds in general | most |
| 2장 · 답 하나의 모양 | 198–431 | the proposal: `reasoning`, `situation`, `system`, `subsystems`, and its checks | gone | all |
| 3장 · 열여섯 개의 이름 | 433–782 | the sixteen modes and where each comes from | gone | all |
| 4장 · 경계에 있는 것들 | 784–1057 | the borders between modes | gone | all |
| 5장 · 하나뿐인 attribute | 1059–1368 | `background_wanted` | gone | all |
| 6장 · 인식기가 볼 수 없는 라벨들 | 1370–1696 | `ambiguous`, `initiated`, `spoof`, `pre_committed_miss`, `familiarity` and the rest | gone: none is in `dataset/schema/workload.schema.json` | all |
| 7장 · 새 이름을 넣으려면 | 1698–2006 | the admission test for a word of the vocabulary | gone | all |
| 8장 · 손으로 따라가기: 상황 넷에 라벨 붙이기 | 2008–2359 | four situations labelled by hand | gone | all |
| 9장 · 어휘를 얼린다는 것 | 2361–2600 | what freezing means; the vocabulary's six changes | gone. §9.1 (2363–2384) holds in general | most |
| 10장 · 용어 정리 | 2602–2683 | glossary, and notes on spelling | gone, except `contract`, `frozen`, `changelog`, `query point`, `ground truth`, each with another text in `docs/data-contracts.md` §12 or §4 | most |
| closing check list | 2685–2738 | what a reader should be able to do | gone | all |

### 3. Passages to correct

None: no chapter's subject stands.

One point for whoever writes the new volumes, because a reader of this one would carry it over wrongly: V5:1224–1271 teaches that who started a job (`initiated`) does not decide whether the user wants it, with a weekly backup labelled as wanted. The ground-truth criteria decide by exactly that fact (`docs/workload/ground-truth-criteria.md` §3, lines 34–35), and the weekly backup Déjà Dup's monitor starts is a job that can be put off (`dataset/lists.yaml`, the entry `backup`, started by a mechanism).

### 4. What the volume holds that the new direction still needs

Little, and nothing that must be saved before it leaves.

| # | What | V5 | Where else it is stated |
|---|---|---|---|
| 1 | The circle to avoid: when the researchers make both the labels and the files that test them, a high score shows nothing, so the labels must come from outside | 526–528, 663 | `docs/workload/ground-truth-criteria.md` applies it, one cited source (§2) and no person asked to label (line 4), without stating this reason. V4 does not have it |
| 2 | The adjustment that fixing prevents, by example: after the results, two labels often confused are merged and the accuracy rises | 2563–2579 | The same argument as V4's item 3, with another example |
| 3 | The process list does not show what happens inside a browser: a video call opened in Chrome adds one more `chrome` | 2244–2284 | `docs/research-proposal.md` line 669, which is written again. The nearest in a Phase 14 document is another limit, that an application of one process cannot be divided inside (`docs/data-contracts.md` §7, line 444). Chrome's video call is in the dataset (`dataset/lists.yaml`, `chrome-call`). Whether the command lines now shown tell the call apart was not checked; until it is, this is a candidate limit and no more |
| 4 | That a count of the catalogue's entries supports a claim of existence and number, not of effect, and how the count once went wrong | 1893–1895 | The counts are in `docs/references.md` line 285 and the way of counting in line 287; the counts are also in volumes 1 and 2. Nothing is lost |

---

## If the volumes leave: what points to them

- `docs/guidebook/README.md` lines 16 and 17, the volume list. Its devices (lines 27–46) name neither volume; line 42 speaks of plans beyond RQ0.
- `docs/README.md` lines 16, 17, 151 and 152.
- `docs/guidebook/vol-03-the-research.md` line 3894 announces volume 4 as the next.
- `docs/guidebook/vol-06-archetypes-and-grounding.md` refers to volume 4 at lines 117, 181, 2302, 3842 and 3978, and to volume 5 at lines 146, 1895, 1897, 2181, 2484, 2506, 2548, 2820 and 3887: 14 places.

The references were found by the file names and by "4권" and "5권"; a reference in other words ("앞 권") was not searched for. The dataset guidebook's own volumes 4 and 5 are other files and are not meant here.

## What was not checked

- Whether each external fact in volume 4's examples is right (Steam's download queue, 379; audio deadlines and the catalogue's audio entries, 1423–1429; the sched_ext watchdog, 1268). They fall with their sections.
- The simulator's source against "models EEVDF": the contract and the Phase 14 spec say EEVDF, and the source on `main` is from before 인경민's EEVDF work (`simulator/src/sim.cpp` line 447 describes CFS).
