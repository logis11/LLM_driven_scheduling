# Survey — guidebook volume 1, `docs/guidebook/vol-01-systems-and-scheduling.md`

Read whole, 3,780 lines, on 2027-01-01, with `docs/guidebook/README.md`. Judged under decision 12 of `_dev/docs/spec/jioh/task-14.12-the-docs.md`. Nothing was edited and no simulator or daemon was run.

Short names used below for where the present case is read:

| Short name | Path |
|---|---|
| pivot spec | `_dev/docs/spec/jioh/phase-14-the-pivot.md` |
| contracts | `docs/data-contracts.md` |
| metrics | `docs/harness/metrics.md` |
| combined rule | `docs/daemon/combined-rule.md` |
| LLM conditions | `docs/daemon/llm-conditions.md` |
| criteria | `docs/workload/ground-truth-criteria.md` |
| lists | `dataset/lists.yaml` |
| references | `docs/references.md` |

## 1. Judgement

**The volume stands.** Its subject is what a CPU scheduler is, what it can and cannot see, and what shipped systems do about it. That subject is the one the new direction rests on: dividing one CPU among processes. Processes and threads, the ready and blocked states, wakes, preemption, time slices, context switches, metrics, priority, proportional share and what Linux ships are all still needed, and the text that teaches them does not rest on the modes, the vocabulary or the driver table.

It divides, unevenly:

- **On the standing side:** chapters 1 to 13 and 15, and chapter 14 as far as line 3489. In these the earlier direction sits in separable places: the sixteen `이 연구에서는` boxes, all sixteen of them stale, and the closing sections that lead into the research (5.8, 6.6 to 6.8, 10.12, 11.5, 12.7).
- **On the gone side:** chapter 14 from line 3491 (limit 3, the combination argument, what is needed, the research proposed). It argues the earlier claim: that a list cannot hold a combination of names, and that a language model reading names can say what the computer is being used for.
- **Weakest of the standing chapters:** chapter 10, MLFQ. The algorithm is still true textbook material and Windows ships a form of it, but the reason the chapter gives for its length is that MLFQ is this research's baseline, and it no longer is.

Two things the judgement does not hide. The volume teaches the scheduler the research now runs on, EEVDF, in seven lines (2714–2720) and says its details are outside the book, while MLFQ has 415 lines. And some of what it says of Linux, `SCHED_IDLE` above all, is wrong against contracts §7. Correcting passages mends the second and not the first. The first is a gap, and decision 12 hands new volumes to the Backlog; whether filling it counts as correcting is for 인지오.

## 2. The chapters

"Earlier direction" is how much of the chapter's text is of it.

| Chapter | Lines | Subject | Stands or gone | Earlier direction |
|---|---|---|---|---|
| Front matter | 1–31 | the series' question, the contents | stands | some (line 7) |
| 1 | 33–238 | timesharing; program, process, thread; kernel; one core and many | stands | some (one section, 220–226) |
| 2 | 242–513 | the four states, wakes, bursts, the run queue | stands | some (a few sentences) |
| 3 | 517–681 | when the scheduler is called, interrupts, its time budget | stands | some (621–635) |
| 4 | 685–899 | the cost of a context switch, the slice's two pressures | stands | some (three boxes, 4.10) |
| 5 | 903–1169 | the metrics, and why averages mislead | stands | some (two boxes, 5.8) |
| 6 | 1173–1399 | interactive and batch; where guessing from behaviour fails | stands | some, near half (6.6 to 6.8) |
| 7 | 1403–1701 | FIFO, SJF, STCF, worked by hand | stands | some (one box) |
| 8 | 1705–1945 | Round Robin, worked by hand | stands | none |
| 9 | 1949–2150 | priority, starvation, inversion, who sets the priority (`nice` first appears here) | stands | some (2106, 2110–2112) |
| 10 | 2154–2568 | MLFQ | stands, its stated place in the research gone | some (four boxes, 10.1, 10.12) |
| 11 | 2572–2877 | proportional share, fair share (CFS, EEVDF), EDF | stands | some (three boxes, 2588, 2853–2855) |
| 12 | 2881–3155 | periodic work, frames, chains, falling behind | stands | some (two boxes, 12.7) |
| 13 | 3159–3365 | what Linux, Windows and macOS ship | stands | some (two boxes, 3313–3321) |
| 14, first part | 3369–3489 | the hand-written lists in shipped systems; limits 1 and 2 | stands | some (3453) |
| 14, second part | 3491–3606 | limit 3, what is needed, the research proposed, the summary | gone | most |
| 15 and the closing checklist | 3610–3780 | glossary; what the reader should be able to do | stands | none in the glossary but its `batch` entry; some in the checklist |

## 3. Passages to correct

One row is one passage. A passage that could fall in two groups is counted in one.

### A. What the research asks, and what the LLM is given and gives

**The case now.** The LLM tells who matters now, and Linux divides the CPU by it; it picks no algorithm (pivot spec, line 3 and decision 2). It is shown the process tree: each process's name, command line and parent, the nice value and policy its program set on itself, and the process holding the focus; no condition shows names alone (pivot spec decision 4; contracts §5 rules 1 to 3, lines 369–373; LLM conditions §2). It gives a nice value per process, or names the processes that can give way (LLM conditions §3). Its one-sentence reading of the situation is kept and read by no setting (LLM conditions line 43). It is asked when the list or the focus changes, by no timer (contracts §5 rule 6, line 379).

| # | Lines | What it states |
|---|---|---|
| A1 | 7 | the research asks whether the OS can find out what this computer is being used for |
| A2 | 625 | the LLM is to read what the computer is being used for; a call takes "hundreds of milliseconds, usually seconds" (1.9 to 9.1 s measured, LLM conditions line 139) |
| A3 | 631–633 | the LLM runs on a slow period and its judgement changes the scheduler's config. The argument that it cannot sit inside the scheduler still holds |
| A4 | 679 | the same, in the summary |
| A5 | 1125–1135 | the real question is which metric matters on this computer now; a whole-machine question, where the new one is per process |
| A6 | 1137–1157 | section 5.8: the OS must know what is being done; the LLM is shown the programs' names |
| A7 | 1169 | the same, as the starting point of the series |
| A8 | 1373–1385 | section 6.8: the names are shown and the use of the computer is read from them |
| A9 | 2106 | no program can say "this whole computer is gaming" |
| A10 | 2333 | the research reads the situation and changes the config, the boost interval among it |
| A11 | 2540–2554 | the difference is carried by the program's name; the names of what is running are listed and read |
| A12 | 3313–3321 | the research names what is happening and several subsystems each interpret the name: the shared vocabulary, removed (pivot spec decision 1) |
| A13 | 3347 | what the three systems have in common is that none knows what the computer is used for |
| A14 | 3362 | macOS's idea is close to this research's |
| A15 | 3365 | 3347 again, in the summary |
| A16 | 3379–3381 | a good decision needs to know what the computer is used for |
| A17 | 3533–3563 | section 14.6: two lists of bare names, one of them a game with Steam, read as a situation |
| A18 | 3565–3573 | section 14.7: names in, a reading out, translated to a config, on a slow period |
| A19 | 3583 | scheduling is only the test case; power and network management could read the same judgement. Against pivot spec decision 1: the research is about scheduling alone |
| A20 | 3599 | 3379–3381 again, in the summary |
| A21 | 3605–3606 | the situation is read from a list of names; that knowledge joined to the OS is the proposal |

### B. Algorithms as the thing chosen, MLFQ as the baseline

**The case now.** EEVDF is the one scheduler the simulator models (pivot spec decision 5; contracts §7, lines 438–440). The schedule carries nice values and policies and no algorithm or parameter (contracts lines 419–434). The baseline is the Linux default: the same machine with nothing set (contracts line 438). The run's settings are two, a base slice of 700 µs and a switch cost of 2 µs (contracts line 442). There is no behavioural batch class and no cap.

| # | Lines | What it states |
|---|---|---|
| B1 | 834 | the experiment's default top slice is 10 ms, from OSTEP chapter 8, with a ten-point sensitivity sweep |
| B2 | 1510 | FIFO is one of the simulator's four algorithms |
| B3 | 2164–2166 | MLFQ is the experiment's baseline and the gap the research works in |
| B4 | 2335–2339 | where the baseline's four MLFQ values come from, and the sweep |
| B5 | 2357 | how the simulator counts the allotment |
| B6 | 2416–2418 | the four MLFQ values are the config the LLM's judgement moves, in fixed ranges |
| B7 | 2588 | the research holds these algorithms as choices and swaps them by situation |
| B8 | 2678–2680 | LOTTERY in the simulator, two classes and a batch share |
| B9 | 2832–2838 | EDF in the simulator, its deadline class and residual slice |
| B10 | 2853–2855 | a game suits EDF, batch jobs suit proportional share, ordinary use suits MLFQ |
| B11 | 2857–2859 | the simulator supports four algorithms and switches between them in a run |
| B12 | 2861–2865 | the batch bandwidth cap, and the batch class inferred from behaviour and kept from reading names |
| B13 | 3121–3141 | section 12.7: different algorithms are right in different situations, which is why the research can change the algorithm |
| B14 | 3155 | the same, in the summary |
| B15 | 3228 | the cap compared with cgroup bandwidth control |
| B16 | 3240–3244 | sched_ext is the premise of the research, since a policy can be swapped. A nice value is set by `setpriority` and needs no sched_ext (references, `man-getpriority`). "Not run on a real kernel" also changes: a comparison with real Linux is in the phase (pivot spec, line 15; sub-task 14.14) |
| B17 | 3343 | its last sentence: why MLFQ was chosen as the baseline. The rest of the paragraph is right |
| B18 | 3360 | sched_ext as the premise, in the summary |
| B19 | 3364 | MLFQ as the baseline, in the summary |

### C. What is measured

**The case now** (metrics, fixed 2026-12-31). Five kinds of measure, never joined: the response to a keystroke, from the keystroke to the start of its service, every hop between threads inside the value (§4.1, lines 60–62); the response of an application driven by the pointer (§4.2); late video frames and late audio cycles, due at the next recorded cycle's start (§4.3, lines 80–82); a job's time to finish (§4.4). A run's number is a sum or a count; percentiles are reported and not scored (lines 98–102). No time counts as slow (line 104). The result is the share of the harm removed (§7).

| # | Lines | What it states |
|---|---|---|
| C1 | 341 | the time from a wake to running is a very important number in this research. Close, but what is measured starts at the keystroke and may hold several wakes |
| C2 | 497 | the key metric is a task's time from ready to running |
| C3 | 820 | 0.1 s is a constant of the research, and the share of inputs over it is a metric |
| C4 | 860 | preemptions are counted per task. No such measure is in metrics §3 or §10 |
| C5 | 884–886 | context switches are counted and reported in place of the cache cost. No such measure is in metrics §3 or §10 |
| C6 | 941 | ready to running is the most important number, with its cause recorded |
| C7 | 1095 | mean, P50, P95, P99 and maximum are computed and a different one judges each situation, P99 for a game; fixed in a file beforehand |
| C8 | 3035–3039 | the game files hold a 16-stage chain, and a whole turn of it is one number. No game is in the dataset (lists, line 33) |
| C9 | 3075–3085 | the skip rule for TIMER, its grounds, the simulator and the harness reading by it, and a worked example. `docs/simulator/interpretation-contract.md` line 31 still has the rule. But the three entries whose pattern holds a TIMER (`video-player`, `audio-player`, `video-call`) replay recorded threads, so as the compiler reads (`dataset/tools/wlc/compiler.py`, lines 224 and 431–454) their cycles are `cycle:` wakes at recorded times and not TIMER ticks; no compiled file was opened to confirm it. Lateness is metrics §4.3's |

### D. The simulated machine

| # | Lines | What it states | The case now |
|---|---|---|---|
| D1 | 220–226 | the experiment has one core, so that one variable, the policy, changes | still one core, and the reason holds. What changes is the nice values and not a policy; a multi-core result on real Linux is added at the paper's completion (pivot spec, line 3) |
| D2 | 874–882 | section 4.10, by its title: the switch cost is not modelled | the switch itself is charged, 2 µs of lane time, measured at 2.41; only the cache state is not modelled (contracts §7, line 442). The reasoning on the cache still holds |

### E. The game and Steam example, and its companion

**The case now.** The game and Steam are not in the dataset (lists, line 33; pivot spec decision 11, as amended 2026-12-20). The upgrade and the index are, as jobs a mechanism starts; the training run is, as a typed job.

| # | Lines | What it states |
|---|---|---|
| E1 | 1316–1336 | "a pair really in this research's dataset": a Steam install against an unattended upgrade beside a game, with run lengths, CPU totals and nice shares. The upgrade's own figures still match `dataset/archetypes.yaml` (`package-upgrade`: 916 processes, mean run 1.798 ms, 26.385 s) |
| E2 | 1338–1351 | training against Tracker's index beside an editor. Still in the dataset (`code--train-editor`, `code--index`), and the figures still match (`cpu-batch`'s `python3` 55.27 s between blocks; `file-indexer` 1.876 ms, five processes). Three things are stale: what the pair is said to ask, "what situation awareness adds over a baseline that honours declarations"; the ground given for the two treatments, which is now how each run started (criteria §3); and the consequence, unstated, that the index is already in `SCHED_IDLE` under the Linux default (contracts §7, **Start**, line 446; lists, line 311) |
| E3 | 1371 | the download example again, as the proof that a table cannot hold a combination |
| E4 | 1398 | the same, in the summary |
| E5 | 2523–2538 | the same, as what MLFQ cannot tell apart |
| E6 | 3495–3509 | the same, as limit 3's example |

### F. "Whether the user wants it", carried by the name

**The case now.** The two labels are waited for and can be put off, and they answer whether delaying the job now harms the user (criteria §1, lines 12–13). A label comes from how the run was started and belongs to the run and not to the program (criteria lines 17, 34–35). What shows it is the parents and the command line as much as the name. The volume's point that behaviour does not show it is unchanged.

| # | Lines |
|---|---|
| F1 | 448 |
| F2 | 1310–1314 |
| F3 | 1397 |
| F4 | 2567–2568 |
| F5 | 3777 |

### G. Batch taken as work nobody waits for

**The case now.** A build, an archive, a transcode or a training run typed in a terminal is waited for, however long it runs (criteria lines 34 and 52; lists, entries `build-terminal` to `transcode-editor`). Of the 2,809 situations, those with a waited-for job are the larger part (`dataset/README.md`, "The files"). The volume makes two divisions one: how a program uses the CPU, and whether anyone waits. This is the correction that reaches furthest into the standing chapters, because the new direction is about the case the volume's definition excludes.

| # | Lines | What it states |
|---|---|---|
| G1 | 201 | a background compression job does not care when it runs |
| G2 | 427 | the same of a compression job, only the total time mattering |
| G3 | 1179–1181 | work a person waits for against work nobody waits for, equated with interactive and batch |
| G4 | 1206–1227 | batch defined as work nobody waits for, compiling, encoding and training the examples |
| G5 | 1229–1255 | what the two kinds want: low priority is all right for batch |
| G6 | 1393–1395 | the same, in the summary |
| G7 | 1928 | the compression job may be pushed back |
| G8 | 3700 | the glossary's `batch`: work nobody waits for |

### H. "Nearly every scheduler classifies by behaviour"

**The case now.** Linux's default does not: EEVDF counts each task's share and sorts no task into a kind (references, `linux-sched-eevdf`), and CFS before it "has no heuristics whatsoever" (references, `linux-sched-cfs`). The volume says so itself at 2122, 2162, 2560 and 3343, so these rows also contradict the volume.

| # | Lines | What it states |
|---|---|---|
| H1 | 446 | guessing from observation is what nearly every scheduler does today |
| H2 | 1273 | nearly every real scheduler uses how the CPU was given up |
| H3 | 1300 | most schedulers hold a device that restores everything periodically |
| H4 | 2149 | modern OSes set the priority by observing behaviour |
| H5 | 2403 | MLFQ's six lines are the skeleton of modern OS schedulers |

### I. Linux: nice, `SCHED_IDLE`, CFS, EEVDF, autogroup, cgroup

Whether the volume covers each, and whether it agrees with contracts §7:

| Subject | Covered | Agrees with contracts §7 |
|---|---|---|
| nice values | yes: 2078–2088 (range, direction, the command), 2094, 2710 (becomes a weight), 3722 | the range and direction agree. Missing: the weight table, the factor of 1.25 a step, that a nice value sets a share and not an order, inheritance by a child, that Linux keeps it per thread |
| `SCHED_IDLE` | named once (1349); the "idle class" at 3179–3180, 3204, 3357 | **no.** The volume has a class that runs only when nobody else uses the CPU. §7 (line 471) has weight 3 in the same queue as the rest, preempted by a waking `normal` thread. §7 says it replaces exactly the strict band the volume describes |
| CFS | yes: 2692–2712, 3214 | §7 models no CFS. As history it agrees with references, `linux-sched-cfs`, but for 2712 |
| EEVDF | yes, in outline: 2714–2720, 3216, 3732 | incomplete: eligibility is left out. Missing: lag, the base slice, the kernel followed (v7.0) |
| autogroup | **no**, nowhere | §7 (line 438) rests on it being off, and states as a limit that with it on, a nice value acts only inside a session |
| cgroup CPU division | one short section, 3222–3226 (shares and ceilings, by way of containers) | no conflict. Missing: that §7's machine divides no CPU by cgroup, and what grouping does to a nice value |

The passages:

| # | Lines | What it states | The case now |
|---|---|---|---|
| I1 | 2078–2080 | nice is introduced as the number of chapter 9's strict priority order | a weight: a share of the CPU under competition (contracts lines 458–471) |
| I2 | 2710 | nice becomes a weight here; one sentence, no table, no size of a step | contracts lines 461–471 |
| I3 | 2712 | a sleeper's virtual runtime stands still, so it is picked at once on waking | too strong for either scheduler: branch `exp/cfs-weights`, after Linux's CFS, places a sleeper at min_vruntime less half the latency (`docs/memos/2026-12-15-cfs-weights-branch.md`, line 12), and under EEVDF a sleeper's lag decays (`docs/guidebook/vol-02-related-work.md`, line 659) |
| I4 | 2714–2720 | EEVDF picks the earliest virtual deadline; the details are outside this book | only among tasks whose lag is zero or more (references, `linux-sched-eevdf`). It is now the one scheduler modelled |
| I5 | 3179–3184 | the diagram: an idle class under the normal one, a strict order between classes | the order holds for real-time over normal, not for `SCHED_IDLE` (contracts line 471; references, `linux-sched-sched-h`) |
| I6 | 3202–3204 | batch and idle as scheduling classes of their own, idle running only when nobody uses the CPU | policies of the normal class (references, `man-sched`); `idle` as above |
| I7 | 3216 | EEVDF as in I4, without eligibility | as I4 |
| I8 | 3218 | the scheduler was replaced three times in twenty years | the passage itself tells of two replacements, 2007 and 2023 |
| I9 | 3222–3226 | dividing by group, by way of containers alone | the one place the volume could say what §7's machine leaves out; autogrouping is not named |
| I10 | 3339 | foreground preference: the Linux cell empty | system76-scheduler and uresourced ship one (combined rule §6 and line 158; references, `system76-scheduler`, `uresourced`) |
| I11 | 3341 | lists by name on Linux: CachyOS's alone | system76-scheduler ships one too, the base of the combined rule's name clause (combined rule §5) |
| I12 | 3357 | the idle class at the bottom, in the summary | as I5 |
| I13 | 3359 | "three times", in the summary | as I8 |
| I14 | 3722 | the glossary's nice: a value that adjusts priority | as I1 |
| I15 | 3732 | the glossary's EEVDF, without eligibility | as I4 |

### J. The lists, their limits, and the claim's links

**The case now.** The CachyOS catalogue is one of seven conditions, and the claim's direction is against it and the whole-app focus rule (14.12 spec, decision 4). The strongest rule is no list of names: the combined rule reads how a process was started, its ancestors and the focus, and names after that (combined rule §2). No clause of it reads whether another process is present (combined rule lines 10 and 189), yet it puts no job entry of the dataset on the side against its label (14.12 spec, decision 4). So combinations, limit 3, are not what the experiment tests, and that an LLM reads what a written rule does not is stated as untested. The chain of links under RQ0 is gone; the questions are five, harm, reading, effect, delegation and time (14.12 spec, decision 8).

| # | Lines | What it states |
|---|---|---|
| J1 | 1399 | combination and context cannot be held by a list |
| J2 | 2110–2112 | the list's three limits; a list is the only form of rule the OS is said to hold |
| J3 | 3453 | the research replaces the lists and not the mechanism |
| J4 | 3491–3493 | limit 3 is the research's core claim |
| J5 | 3511–3531 | combinations cannot be enumerated: 8.25 × 10^12 |
| J6 | 3577–3581 | the claim in five pieces, each failing on its own: the earlier links, names, counts and focus among them |
| J7 | 3602–3604 | the same limits, in the summary |
| J8 | 3778 | the checklist asks for the three limits and the scale of combinations |

### K. Pointers to other volumes

These depend on the judgement of volumes 2 to 5. Pointers inside boxes counted above (820, 834, 1095) go with their boxes.

| # | Lines | What it states |
|---|---|---|
| K1 | 635 | later volumes explain why this structure was taken |
| K2 | 3585–3593 | section 14.8: what volume 2 covers, and the empty place the research aims at |
| K3 | 3780 | the same, at the end |

### Count

| Group | Passages |
|---|---|
| A. the question, the LLM's input and output | 21 |
| B. algorithms chosen, MLFQ the baseline | 19 |
| C. the measures | 9 |
| D. the simulated machine | 2 |
| E. the game and Steam example, and its companion | 6 |
| F. wanted, carried by the name | 5 |
| G. batch as work nobody waits for | 8 |
| H. nearly every scheduler classifies by behaviour | 5 |
| I. Linux's facts | 15 |
| J. the lists and the claim's links | 8 |
| K. pointers to other volumes | 3 |
| **Total** | **101** |

Of the 101, 11 fall in the part of chapter 14 judged gone (lines 3491–3606): A17 to A21, E6, J4 to J7 and K2. If that part is removed as a whole, 90 are left to correct.

### Errors that are of neither kind

Not of the earlier direction and not counted above; found by working the volume's arithmetic again and by checking it against itself.

| # | Lines | The error |
|---|---|---|
| X1 | 1058–1071 | P99 of ninety-nine values of 1 ms and one of 400 ms is given as 400 ms. By nearest rank, the definition metrics line 102 fixes and `harness/tools/harness/primitives.py` line 48 computes, it is 1 ms; only the maximum is 400. The example carries the section's point and the summary's (1167) |
| X2 | 1087 | P50 as the mean of the two middle values, 4.5; by nearest rank it is 4 |
| X3 | 1089 | 13.7 is said to be greater than eight of the ten values; it is greater than nine |
| X4 | 2480 | the editor is said to use 6 ms and the compile 94 ms in the first 100 ms; the trace above it has the editor running four times 2 ms, so 8 and 92 |
| X5 | 416, 1204 | a delay of 50 ms is felt (416), and 5 ms and 50 ms cannot be told apart (1204) |
| X6 | 191, 2048–2052, 3407–3409 | no reference given and none found in `docs/references.md`: 100 ms as where a change of the screen looks broken; the Pathfinder account; graphics drivers' per-game lists "thousands" long |

## 4. What the volume holds that is stated nowhere else

Checked by searching `docs/` for each subject's terms outside this volume. A search by term can miss a passage that says the same in other words.

**Needed by the new direction, and taught here alone:**

- **The four states of a task and the difference between waiting blocked and waiting ready** (2.2, 2.3, 2.7), with a run traced by hand. The keystroke measure and the harm are built on the second kind of wait. Other documents use the words and do not teach them.
- **Why a switch costs more than its registers:** cache, working set, TLB (4.3, 4.4). It explains what contracts §7 leaves unmodelled. `docs/background-guide.md` line 120 states the limit without the explanation.
- **Proportional share from the ground up:** lottery, stride with a worked table, virtual runtime with a weight (11.2, 11.3). It is the only introduction to the idea a nice value rests on. Volume 2 (lines 523–661) goes further into EEVDF, lag and eligibility, and starts from what this volume taught; if volume 2 leaves, nothing in `docs/` explains EEVDF in prose but these lines.
- **Who sets a priority, in four ways** (9.5): the user, the program, a list, observation. It is the frame in which a daemon that sets nice values is a fifth answer. The Debian count in it is also in `docs/research-proposal.md` and `docs/background-guide.md`.

**Taught here alone, useful background, rested on by nothing in the new direction:** priority inversion and inheritance worked through (9.4; volume 2 has the term in a quotation only); the convoy effect; tickless kernels; FIFO, STCF, Round Robin, MLFQ and EDF worked by hand.

**Held elsewhere as well:** the comparison of Linux, Windows and macOS (13.5) is in short form in `docs/research-proposal.md` line 117 and in the references' entries; the catalogue's counts (3399) are in `docs/references.md`, `ananicy-rules`.

**Needed by the new direction and absent from this volume:** autogrouping; the weight of a nice value and the size of a step; inheritance by a child; `SCHED_IDLE` as it works; EEVDF's eligibility, lag and base slice; the process tree and the command line as something to read. Contracts §7 states all but the last and EEVDF's mechanism, for a builder and not for a learner.

## 5. Beside the volume

- `docs/guidebook/README.md` line 13 gives the volume's question as why scheduling is hard and what MLFQ looks at; lines 11–25 and 42 carry the earlier direction's volumes and RQ0.
- Of the devices that README lists, this volume uses one, `이 연구에서는`, sixteen times. It has no open marks (`확인 필요`, `제안`, `미정`, `미실행`) to close.
- `docs/README.md` lines 13 and 148 describe the volume by its chapters; they stay right if the chapters stay.
