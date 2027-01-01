# Review of chunk K10 — `docs/guidebook/vol-02-related-work.md`

2027-01-01. The diff against `docs-before-14.12` was read whole (378 lines added, 642 removed). Of the lines not changed, those that name this research, its parts or volume 1 were read, and sections 4.5, 5.5, 6.2, 6.4, 6.5, 7.5, 8.5 and chapter 9 as they stand. Lines are of the volume as it stands, 3,700 lines. "Vol." is the volume. Nothing was built or run. Two sources were opened: LAPS, arXiv:2511.11628, both versions in arXiv's HTML, fetched today, their SHA-256 equal to the entry's; and SchedCP, arXiv:2509.01245, the PDFs kept by sub-task 9.12, v4's SHA-256 equal to the entry's.

## Must be mended

### Wrong against a source

1. **Vol. 2617, and the log's line 51: that the three iterations are schbench's and not the kernel build's.** This fault, one of the four the log says it found beside the survey, was none. SchedCP's v4 gives both as three: Figure 2a (p. 4), the kernel build, has the bar "Iter 3 times", 7.60 s, 1.79×, and Figure 2b, schbench, has "Iter 3 times", 19.1 ms, 2.11×. Its v2 says it in the text of §6.2: "After 3 iterations of observe-optimization process, the sched-agent selects the scx_layered scheduler". The summary line now gives three iterations to schbench alone and sets the build apart ("반복을 거친 뒤"), where the earlier line was right. The survey (its section on chapter 6) has the same mistake; the entry `schedcp-mlsys25` says "after iterative refinement" and gives no count.

2. **Vol. 1935, the table of LAPS's two versions: the second version states nothing of the top three schedulers ("적혀 있지 않음").** The share of scenarios is not in v2, as the entry says. But v2 §V-D gives a figure of the same thing by another measure: "instances where LAPS selected a significantly suboptimal policy (outside the Top-3) accounted for only 0.29% of the total runtime". A reader who opens v2 finds the top three there.

3. **Vol. 2156 and 2613: the adjacent works of other groups are six "in the range searched" ("찾아본 범위에서 여섯").** The search of 2027-01-01 found more. zapOS, in which agents write kernel policies, and scx_llm, a language model in the path of every scheduling decision, are in the table of `search/candidates.md` and in `docs/related-work.md` §8. TideSand and others are in that file's list of what was seen and not read. The volume's own section 6.4 treats two more by other groups, TuneAgent and the HPC scheduler. Six is the count of those the passage names.

### Wrong against this project's code and documents

4. **Vol. 2423: under the second LLM condition only the names of the processes that can give way are received ("process의 이름만 받습니다").** The answer holds no name. `RESPONSE_SCHEMA` in `daemon/tools/conditions/llm.py:71-76` has `can_give_way` as a list of integers, the `pid`s, and the prompt says "Name a process by a pid of the list". In a volume whose argument turns on what a name carries, the sentence says the opposite of what is received: two processes of one name are told apart.

5. **Vol. 1866, 1872, 2423, 3079, and with them 2165, 2597, 2601, 2620 and 3448: the LLM gives a nice value for every process ("process마다").** It gives one to the processes it moves, and a process an answer does not name is at its default (`docs/daemon/llm-conditions.md` §3; `docs/research-claims.md` §1, "gives the processes it moves a nice value"). Line 1866 is the plainest: the answer is "process마다 -20에서 19 사이의 정수 하나". The volume says nowhere that an unnamed process stays at its default. It is finding 16 of `related-work-check.md` again. Line 3079 says the same of the name table, which writes only a process a rule matches (`docs/daemon/catalogue-and-ground-truth-conditions.md` §3).

6. **Vol. 2521: what counts against the reading.** The passage sets an answer that leaves a job that can be put off where it is against one that lowers a waited-for work, calls their weight different, and says that "so" the second was fixed beforehand as the one that counts against. Two things were fixed (`docs/research-claims.md` §4, the question on the reading): "an answer that lowers a work that is waited for, whole or in part; and, where work of both kinds is present, an answer in which the order does not hold." An answer that leaves the job where it is and raises nothing fails the second. The volume's own line 2046 has both.

7. **Vol. 3085, and 3447: that a rule equal to the LLM or better counts against the claim in any shape ("어느 상황 모양에서").** It counts in the shapes that hold work that is waited for and a job that can be put off, 1,321 of the 2,809 situations. Of the other two groups "no result of it is named beforehand as counting against anything" (`docs/research-claims.md` §1, §2). The volume says more than the claim fixes.

## Smaller

8. **Vol. 1391 and 1406: what changes is the size of the share.** A policy changes more: a thread in `SCHED_IDLE` is preempted by a waking normal thread and preempts none (`docs/data-contracts.md` §7).
9. **Vol. 1880: the first common limit is one "the three papers each state".** Decima and FIRM state it (§7.4; pp. 3, 10, 13). What is given of Park, its §3.3, is the gap between a simulation and the real system, slow interaction and the harm of learning live, and not that a model must be trained again elsewhere.
10. **Vol. 3004: the pointer for how an entry of an undefined type is read.** The document pointed to states the cut from `{` to `}` and not this. The code bears it (`daemon/tools/conditions/catalogue.py`, `_resolved`).
11. **Vol. 3045: the catalogue is applied "as ananicy-cpp does".** The condition writes a rule's nice value and policy alone, once, at the process's start (`docs/daemon/catalogue-and-ground-truth-conditions.md` §3, its limits). Volume 1 has the same (K09's review, finding 8).
12. **Vol. 3469: `docs/related-work.md` says which library could not be opened ("열지 못했고").** Its §8 says the ACM and IEEE libraries were not looked in by their own search.
13. **Vol. 2838: ananicy-cpp looks a rule up by one name alone.** That holds wherever the command line is not empty; failing that it takes the executable's name, then the kernel's (`ananicy`).

## What was checked and holds

**LAPS, section 5.6.**

- Each English quotation was compared by script with the two texts, letters and digits in order. All are in v2 but one, "a pre-configured, machine-specific mapping table", which is v1's and marked so.
- The figures of both versions; the metrics of §III-A, item by item; the 150-dimensional vector; the window of 6 s; the seven schedulers and EEVDF; the 4 by 7 scenarios with their names; the ten virtual machines and one physical; the four calibrated on and the seven not; 2 to 20 threads; the three stages.
- The journal, its volume, pages and DOI, and the two dates, as the entry has them. 96.83 % and 99.19 % stand as v1's.

**The other three faults the log found beside the survey are real.** The 33 minutes and $6 are of an agent asked for a FIFO scheduler from an empty folder (v4, p. 2). "Hours 7–9" is the entry's wording and no time of day. Of the common limits, SchedCP's v4 §2 states both, and FIRM's training on Train-Ticket and evaluation on DeathStarBench is in 9.12's record (S1-07, p. 13).

**What may not be written.** None of the sentences the entries `brainkernel`, `smartos-apsys21`, `savarimalai-jcce26`, `schedcp-mlsys25` and `asa-arxiv25` forbid stands. No number of ACARS is given.

**The other sources,** each against its entry: BrainKernel, SmartOS, ACARS, AgentCgroup, TuxBot, LumOS, Polymorph, Vulcan, AKTS, MorphSched, Kgent, TuneAgent, the HPC scheduler, system76-scheduler with the two releases told apart, uresourced, the catalogue's counts, CTSS, Liu and Layland, lottery scheduling, the textbook, Miller, Nielsen, Shneiderman, Deber et al., Min's talk, interbench, rt-app, PCMark 10, SYSmark 30, Procyon. Every other English quotation stood in the volume before or is in `docs/references.md`.

**The groups,** member by member, but for findings 3 and 9: the learned policies with their two exceptions; the four works of the table in 6.5, and the three that state the model out of the path; the benchmarks of chapter 8.

**Where this research stands.** But for findings 4 to 7 it says no more than `docs/related-work.md` §7 and `docs/research-claims.md`. Nothing rests on a recognition layer, a vocabulary, a mode, the two axes or an empty quadrant.

**This project's facts.** The snapshot's fields and what is left out; the query points; the check of an answer; 1.9 to 9.1 s; the base slice of 0.70 ms; §4.3, §4.6 and §8 of the measures; the training's 55.27 s; the index as a user service at nice 19 in `SCHED_IDLE`; the typed `7z` lowered and the timer's module build raised; the combined rule on the twenty job entries; no game and no local-AI job.

**The removals and the numbers.** Every entry of the contents meets its heading and every relative link its file, by script. The chapters run 1 to 10 and section 7.5 is the former 7.6. The summaries, the glossary and the closing list follow. `docs/references.md` cites 3.2, 6.2 and 8.3, and each is there under its subject; no other document under `docs/` cites a section by number. No pointer to a removed volume or document.

**Volume 1 as recalled here:** the typed and the timed upgrade with `dpkg` in both, the training beside the index, 0.1 s as a guideline's value, declarations mostly fixed beforehand, the mechanism and the lists, the model kept outside, the six lines of MLFQ, the response time of a woken task.

**Decision 12.** No chapter or section was written for the focus rules or for the models that set a priority: a paragraph in 7.1, two in 5.5, one in 6.5.

**The files.** The chunk touched its volume and its log alone; `docs/README.md` and the K14 logs in the tree are another chunk's.

**The log.** Sound but for its line 51 (finding 1). That no mismatch between the code and a decision was found agrees with what was read here.

**Not checked:** the quotations of chapters 1 to 4, 7 and 8 that the chunk left as they were, against copies of their sources.

**Not yet: 7 findings must be mended before the chunk is committed.**
