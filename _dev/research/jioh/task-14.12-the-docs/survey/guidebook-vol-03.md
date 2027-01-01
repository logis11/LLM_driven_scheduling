# Survey — guidebook volume 3, `docs/guidebook/vol-03-the-research.md`

For sub-task 14.12's work list (`_dev/docs/spec/jioh/task-14.12-the-docs.md`, decision 21), judged under its decision 12. Surveyed 2027-01-01 at `be619052`. The volume was read whole, 3,896 lines. `vol-03:N` below is a line of it.

Read against: the code and data on `main` (`dataset/lists.yaml`, `dataset/shapes.yaml`, `dataset/build.index.json`, `daemon/tools/conditions/`, `harness/tools/harness/`), `docs/harness/metrics.md`, `docs/daemon/combined-rule.md`, `docs/daemon/llm-conditions.md`, `docs/workload/ground-truth-criteria.md`, `docs/data-contracts.md` §4, §5, §7 to §9, §11, and the Phase 14 spec (`_dev/docs/spec/jioh/phase-14-the-pivot.md`) with its amendments. "The catalogue" is the CachyOS catalogue, run by `daemon/tools/conditions/catalogue.py`.

## 1. Judgement

**The volume's subject is gone.**

- The volume explains the earlier direction itself: its subtitle is "무엇이 gap이고, recognition layer는 어떤 architecture이며, 무엇이 이 주장을 무너뜨리나" (`vol-03:3`). Seven of its ten subject chapters explain a thing that was removed: the recognition layer, the shared vocabulary, the validator and its four prohibitions, the seven-link claim, RQ0 to RQ5, the falsification of each link. The Phase 14 spec's decision 1 removes the modes, the vocabulary and the grading of the mode; decision 11 removes the gate and its pass line.
- No chapter can be corrected passage by passage into the new direction's account of itself. The claim, the questions, what the LLM sees, what it answers, the conditions, the measures and the scheduler are all different, and the chapters' worked examples (the game and Steam, `c2-p1a` and `c2-p1b`, the 32-row table, the 19 judging files) are all out of the repository.

**The volume divides, but not evenly.**

| Side | Chapters | Lines |
|---|---|---|
| gone | 2, 3, 4, 5, 6, 7, 8, and the glossary, 11 | about 2,800 |
| stands | 1 (the gap), 9 (the weaknesses), 10 (what the claim does not reach) | about 1,030 |

I put the volume on the **gone** side. In the three chapters that stand, most of the text is of the earlier direction as well: chapter 1 from §1.5 on argues the earlier headline claim, and chapters 9 and 10 state their weaknesses of the driver table, of `oracle` against `random`, and of RQ2 and RQ4. Kept alone they would not make a volume that explains the research. What in them is still needed is short and is listed in §4.

Two facts that bear on the decision:

- The one part of chapter 1 that does not rest on the recognition layer, §1.2 to §1.4, is in volume 1 as well, at greater length: `docs/guidebook/vol-01-systems-and-scheduling.md`, chapters 13 and 14 (lines 3159 to 3608).
- Volumes 4 and 5 lean on this one by "앞 권에서" throughout, for example `vol-04-experiment-design.md:7`, `:221`, `:490`, `:901` and `vol-05-shared-vocabulary.md:7`, `:276`, `:1708`. Volume 2 ends by announcing it. The links by file name are `docs/README.md:15` and `:150`, and `docs/guidebook/README.md:15`.

## 2. The chapters

"Of the earlier direction" is how much of the chapter is.

| Chapter | Lines | Subject | Stands or gone | Of the earlier direction |
|---|---|---|---|---|
| Front matter and contents | 1–29 | what the volume answers | gone | most |
| 1장 · 문제를 한 문장으로 | 31–325 | the gap: the mechanism exists, what is missing is knowing when to use it, and hand-written tables stand in for that | stands | most: §1.1 to §1.4 (33–129) some; §1.5 to §1.9 and the summary (131–323) most |
| 2장 · 제안: recognition layer | 327–786 | the architecture: LLM, shared signal, driver, config | gone | most; the time scales (§2.2), the two loops (§2.3) and asking on a change (§2.4) carry over as ideas |
| 3장 · 왜 층을 하나 더 두는가 | 788–1031 | why a shared vocabulary stands between the LLM and the settings; the admission test | gone | all |
| 4장 · 모델이 절대 해서는 안 되는 것 | 1033–1348 | the four prohibitions, the validator's five rules, provenance | gone | all; one prohibition, naming a PID (1071–1090), is now the reverse of what is done |
| 5장 · 주장의 형태 | 1350–1658 | the headline claim and the form at risk; combination and world knowledge; the load-bearing pair | gone | all |
| 6장 · 주장을 이루는 link 1부터 link 7까지 | 1660–2181 | the claim as seven links, how each is tested and how each breaks | gone | all |
| 7장 · 연구 질문들 | 2183–2702 | RQ0 to RQ5, the gate, the two driver tables | gone | all |
| 8장 · 무엇이 이 주장을 무너뜨리는가 | 2704–3000 | a falsifier for each link, failures that invalidate and failures that inform, the non-claims | gone | most; two of the six non-claims stand (2928–2938) |
| 9장 · 정직한 약점 | 3002–3382 | the weaknesses: one driver, a simulator of one core, proxy measures, one person making and measuring | stands | most |
| 10장 · RQ0 너머 | 3384–3736 | what "worth deploying" would need: frequency, transfer, cost | stands | most |
| 11장 · 용어 정리 | 3738–3842 | the glossary of the volume | gone | most |
| 이 권을 다 읽었으면 | 3844–3896 | the reader's checklist | gone | all |

## 3. The passages of the earlier direction in the chapters that stand

### Chapter 1 — the gap (31–325)

| Lines | What it states | What is the case now, and where |
|---|---|---|
| 43, 68–99, 316 | What is missing is knowing *when* to switch a mechanism on; the research replaces the table | What is missing is *who matters now*: the LLM gives each process a nice value, and Linux divides the CPU (the Phase 14 spec, its first paragraph and decision 2; `docs/daemon/llm-conditions.md` §3). The shipped table is an opponent the claim is against (the 14.12 spec, decision 4) |
| 58, 64 | `sched_ext` is the path by which what the research makes would reach a real system | The daemon writes a nice value and a policy, `normal` or `idle`, both of which Linux has (`docs/data-contracts.md:444`, `:450`). No path through `sched_ext` is in any Phase 14 document |
| 64 | The experiment is on a simulator | Still so for the main experiment, with a comparison against real Linux (sub-task 14.14) and a multi-core result on real Linux at the paper's completion (the Phase 14 spec, its first paragraph) |
| 66, 129, 239, 301 | Boxes that say where the text stands in the proposal and the paper | The proposal is written again whole (the 14.12 spec, decision 10). 4 cases |
| 95 | MLFQ's demotion, the priority queues and the timer interrupt are left as they are | The one scheduler is EEVDF (the Phase 14 spec, decision 5; `docs/data-contracts.md:440`) |
| 99, 117 | A table here means rules keyed by a process name | True of ananicy-cpp, which looks a rule up by the basename of the first word of the command line (`daemon/tools/conditions/catalogue.py`, `rule_for`). Not of every shipped table: system76-scheduler also reads a parent, an ancestor and the cgroup, and upstream Ananicy words of the command line (`docs/daemon/combined-rule.md:83`, `:85`, `:88`, `:92`, `:116`) |
| 121–127, 317 | "눈금이 둘뿐입니다"; one table expresses one distinction | True of Game Mode. The catalogue has 15 types, its nice values from -12 to 16 and some with `SCHED_IDLE` (`daemon/catalogue/ananicy-rules/00-types.types`); system76-scheduler ships profiles from nice -15 to 19 (`docs/daemon/combined-rule.md` §5) |
| 139–159, 318–319 | The table of six process sets; the download against the unattended upgrade beside a game, "이 쌍은 이 연구의 데이터셋에 실제로 들어 있습니다" (150); the batch class's cap and the 30 s starvation guard (143, 156) | The game and Steam are not in the lists (`dataset/lists.yaml:33`), so no such pair is in the dataset. There is no batch class, no cap and no starvation guard: `docs/harness/metrics.md` §9 lists the guards. "평범한 MLFQ" (142) is EEVDF |
| 135, 159, 319 | No process alone shows the situation; what carries the intent is the name, read with what is known of the software | The label comes from how a run was started (`docs/workload/ground-truth-criteria.md` §3), and the LLM is shown each process's parent and command line beside its name (`docs/data-contracts.md:371`) |
| 161–217 | The list tried by hand: two situations whose process names are the same cannot be told apart | It holds for a table of names alone. It does not hold for what is now shown, where a typed run has an interactive shell above it and a timer's run the system's service manager (`docs/daemon/combined-rule.md` §4). The Steam pair itself is out of the dataset |
| 219–239, 320 | The combinations cannot be enumerated, 2^n, so "make a better list" is closed by logic | It is not closed. The combined rule reads no other process's presence (`docs/daemon/combined-rule.md` §1, §11) and puts no job entry of the dataset on the side against its label (the 14.12 spec, decision 4) |
| 241–279, 321 | Only world knowledge reads a combination; game, streaming and Steam examples | The ability the new claim names is telling which work the user is waiting for from the tree, the command lines and the focus (the 14.12 spec, decision 8). Streaming, Steam, `cargo` and `updatedb` are not in the lists |
| 281–301, 322–323 | The central claim: the meaning is in the combination, cannot be tabulated, and the LLM has the knowledge | The claim's two forms are the 14.12 spec's decision 8 |
| 303–309 | Nothing is proven yet, and the rest of the volume says how it is checked | No condition has been run on the dataset (`docs/harness/metrics.md` §11). What checks it is no longer what the volume says |

Counts: the game, Steam or Discord is on 45 lines of the chapter. What is right as it stands: the table of mechanisms (51–58) and the definitions after it (60), the facts of Game Mode (72–74), the figures on declarations (109–113), and that the catalogue covers only what someone wrote (115–119).

### Chapter 9 — the weaknesses (3002–3382)

| Lines | What it states | What is the case now, and where |
|---|---|---|
| 3012, 3016–3055, 3367–3369 | The greatest weakness: one driver is built, so the vocabulary's use to other consumers is argued and not shown; the admission test is the only mitigation | No vocabulary, no driver and no claim about other consumers (the Phase 14 spec, decision 1). The weakness is gone with its subject |
| 3061–3083, 3370 | A simulator; no cache effect; for that reason no row of the prior table takes FIFO as its default | The simulator stands, and the cache is still not modelled (`docs/data-contracts.md:442`). A context switch is charged, 2 µs (same line), so "전환 비용도 … 모델링하지 않으므로" (3079) is wrong. FIFO and the prior table are gone |
| 3085–3105, 3371 | One core, chosen in part because the gap between `random` and perfect recognition narrows with more cores | One core is the main experiment, with a multi-core result on real Linux added at completion (the Phase 14 spec, its first paragraph). The gap as a quantity is gone; the same charge can be made of the harm |
| 3107–3117 | The study answers whether the semantic signal carries information, not how much a real kernel gains | The claim is that Linux divides the CPU better (the 14.12 spec, decision 8), and the simulator is compared with real Linux (sub-task 14.14) |
| 3119–3138, 3372 | Proxy measures: the late-frame share, a percentile of the response, the build's time, the background's progress | The measures are the wait from an input to the start of its service, summed; the count of late cycles; a job's time to finish (`docs/harness/metrics.md` §3, §4). No percentile is scored (§4.5, §4.6). The point stands in another form: what is measured is not what the user sees (§4.6) |
| 3136, 3144 | A frame's deadline is 16.7 ms, tied to perception | A cycle is late when it has not completed by the next one's recorded start; "no period of a display enters it" (`docs/harness/metrics.md` §4.3) |
| 3140–3163 | Proposal: report the share of inputs over 0.1 s, a share the harness already computes | Decided against: "No time after which a response counts as slow is set, and no share of inputs over one is reported" (`docs/harness/metrics.md` §4.6) |
| 3165–3204, 3373 | The maker of the dataset also wrote the table; answered by tuning the calibrated table on a separate set | No table is tuned and there is no tuning set (the Phase 14 spec, decision 7's amendment of 2026-12-20). The point itself stands (§4 below, item 3) |
| 3206–3229, 3374–3375 | The dataset is built to separate competing hypotheses and says only that a situation exists; only the combinations are chosen | No situation is chosen: every combination the starts allow is a file (`dataset/shapes.yaml`; `_dev/docs/spec/jioh/task-14.9-the-eleven-shapes.md`, decisions 4 and 5). That nothing is said of frequency stands (`docs/harness/metrics.md` §10) |
| 3235 | The window in which recognition matters may be only the transitions | The effect is measured over the whole file (`docs/harness/metrics.md` §4.5) |
| 3237–3241 | The name list may win on common software; a situation may not change the configuration; names can be spoofed (`c6-spoof`) | No split by familiarity and no configuration. The spoof is not in the lists (`dataset/lists.yaml:33-34`). 3 cases |
| 3243 | The same input may get different answers; whether a hold time is needed is open | Each question is asked several times under its own number, and every run is reported (`docs/harness/metrics.md` §6, §7.5). Which answer applies is fixed, and there is no hold time (`docs/daemon/llm-conditions.md` §5). The store of answers stands (§7) |
| 3245 | Reasoning lengthens the answer, so RQ4 must count it | The time is measured at the call and applied (`docs/daemon/llm-conditions.md` §5); the cost of the seconds is the difference of the two delays (`docs/harness/metrics.md` §6) |
| 3247–3249, 3376–3377 | The search for the perfect configuration grows by multiplication; conditional validation is the largest cost | Neither exists. What grows now is the combined rule's 150 settings (`docs/daemon/combined-rule.md` §7). 2 cases |
| 3251–3333, 3378–3379 | The lane sweep worked by hand, on `c2-p2b` and `random` against perfect recognition | The files and both conditions are gone. The argument it rests on stands (§4 below, item 1) |
| 3335–3361, 3380 | Why weaknesses are written down | Not tied to the direction; its example (3349–3357) names the lane sweep |

Counts: a term of the earlier direction (the table, the vocabulary, the modes, the algorithms, `random`, perfect recognition) is on 32 lines, an RQ number on 4.

### Chapter 10 — what the claim does not reach (3384–3736)

| Lines | What it states | What is the case now, and where |
|---|---|---|
| 3384–3398 | Past the gate: the gate passed, the model read, the name list beaten | No gate (the Phase 14 spec, decision 11) |
| 3404–3412 | Three sub-claims, and "현재 계획 중 어느 것도 셋 중 아무것도 겨냥하지 않습니다" | Transfer is now aimed at, in part: sub-task 14.14 compares the simulator with real Linux, and a multi-core result is added at completion. Frequency and cost are still not |
| 3414–3469, 3723–3724 | The sweep over 1, 2, 4 and 8 lanes on the six C2 files; the prior table's rows checked; the EDF question on several cores | The C2 files, both tables, EDF and the two conditions are gone. 8 table rows (3452–3459) |
| 3475–3483 | Without how long a situation lasts, RQ4's sentence on N times the round trip says nothing | No such sentence is made; the time question is the difference of two runs (the 14.12 spec, decision 8) |
| 3485–3487 | No collection tool, and validation on a real desktop is deferred | Still so (`docs/workload/measurement-overview.md` §11) |
| 3491–3544, 3726–3727 | The least form of the collection: the share of sets with a mode, the share where `background_wanted` is not settled by behaviour; who labels | No modes and no attribute. Labels come from the criteria alone and "no person, outside or inside the team, is asked to label a job" (`docs/workload/ground-truth-criteria.md:4`), so the two conditions and the three options on the labeller fall |
| 3546–3604, 3728–3729 | The model runs on the machine it improves, and only its latency is measured | The LLM conditions call Anthropic's API (`daemon/tools/conditions/llm.py:139`), so the experiment's LLM does not run on that machine. That its CPU use is not counted stands for any local model (§4 below, item 2) |
| 3606–3662, 3730–3731 | The sentences that can and cannot be said | Written for the earlier claim |
| 3664–3703, 3732–3733 | The case for not raising the claim; the priority list | The list's first item is the sweep above and its fourth the perceptual threshold, which was decided against. "자동 검사로 강제되는 최소 차이 쌍" (3674) and the coverage grid (3675) are no longer in the dataset |
| 3705–3715, 3734 | A kernel implementation through `sched_ext` is a second paper | The daemon's output needs no new kernel code; the multi-core result on real Linux is part of this paper |

Counts: a term of the earlier direction is on 28 lines, an RQ number on 5.

## 4. What the volume holds that the new direction still needs

### Stated nowhere else in `docs/`

Searched by grep over `docs/` outside this volume.

1. **When cores are added, the demand per core has to be held fixed** (3257–3291, and 3444). Adding CPUs under the same files removes the contention, so an effect that then vanishes shows nothing about parallelism; either outcome of the right sweep is a result (3293–3309). It bears on the multi-core result on real Linux the Phase 14 spec adds at the paper's completion. `docs/guidebook/dataset/08-decision-chronicle.md:153` states only that more cores remove the need to choose.
2. **"Worth deploying" is three claims, each of which can fail alone: frequency, transfer, cost** (3400–3412), and the new claim supports none of them by itself. On cost, that what the LLM consumes on the machine is set against nothing (3550–3562). `docs/simulator/simulator-guide.md:333` explains why inference takes no simulated CPU and sends the cost to "the paper's deployment cost accounting", which no document holds; that guide is to be written again.
3. **One person makes and measures** (3165–3182). It holds in the new direction: the dataset, the criteria, the combined rule, the LLM conditions' wording and the harness are 인지오's (the 14.12 spec, decision 13). The defences now are the dates of fixing — the criteria and the rule before the dataset was built, the wording and the measures before any run (`docs/workload/ground-truth-criteria.md:4`, `docs/daemon/combined-rule.md` §10, `docs/daemon/llm-conditions.md` §8, `docs/harness/metrics.md` §11) — and no document states the weakness they answer.
4. **The least observation that would say how often a situation occurs** (3491–3501 and 3518–3532, without the labelling): a few machines over some days, how often the set of processes changes, the sample stated as a convenience sample. The Backlog's item on a source for how often a shape occurs (the 14.12 spec, decision 19) is the same need.

### Stated elsewhere, but only in a document that 14.12 writes again or may remove

- **The table of mechanisms that ship and what switches each on** (51–58), and the figures on declarations: 56 of 1,438 Debian source packages, 3.9 % (109). Also in `docs/research-proposal.md` §2.1 and §2.2, `docs/background-guide.md` and volume 1, chapters 13 and 14. The sources are verified in `docs/references.md` (`gamemode-docs`, `xbox-gamemode`, `apple-gamemode`, `debian-sid-indexes`, `debian-code-search`), so nothing is lost if the volume goes; the new proposal needs them for the same objection, that "existing schedulers are static" is false.
- **A claim in two forms, and why both are needed**: the general one no experiment proves, and the one the experiment puts at risk (1366–1404). The 14.12 spec's decision 8 keeps the two forms; `docs/research-claims.md` states them without the explanation.
- **An average says who won and a split says why** (1510–1521). The new report keeps the split, by shape, by application and by job (`docs/harness/metrics.md` §10), on other grounds.

### What the hand-written tables can and cannot express

The volume's argument is not needed as it stands. Of its three limits (§1.4), cooperation and enumeration do not rest on the recognition layer, but both are in volume 1 (declaration in 13.4, the list in 14.5) and in `docs/research-proposal.md` §2.2. The third, one distinction per table, is wrong of the shipped tables (§3 above). The further limit, that a table cannot express a combination (§1.5, §1.6), is the earlier claim.

What the new direction needs in its place is narrower. **A table keyed by the program's name alone gives every run of one program the same value, whoever started it.** The parts are in `docs/`: "One program carries different labels in different situations" (`docs/workload/ground-truth-criteria.md:17`), and the combined rule's clauses on ancestors and on words of the command line, which a shipped tool can also carry (`docs/daemon/combined-rule.md` §3 to §5). No document of `docs/` puts them together and says it of the catalogue. The evidence is in the 14.12 spec's decision 4 — the catalogue lowers a typed `7z` and raises a module build a timer starts — and in the rules themselves: of the programs the twenty job entries of `dataset/lists.yaml` name, looked up in the catalogue, only `7z` has a rule, and it lowers the program in every run (`daemon/catalogue/ananicy-rules`, read through `daemon/tools/conditions/catalogue.py`). The module build is a second fault of the key: `dkms` is a script, its command line begins `/bin/bash /usr/sbin/dkms` (`dataset/desktop.yaml:1432`), and the catalogue's rule for `bash`, nice -4, is the one that matches, whoever started the build.
