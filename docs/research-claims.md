# Research claims and questions

> Status: normative · Created 2026-08-23 · Updated 2027-01-01

What the project claims, what counts against the claim, the five questions the experiment answers, what was seen before any of it was fixed, and what is not claimed. It was written again on 2027-01-01 for the direction of Phase 14 (`_dev/docs/spec/jioh/task-14.12-the-docs.md`), none of the earlier document kept beside it; that document is at the tag `docs-before-14.12`. The claim and what counts against it were **fixed on 2027-01-01**, before any condition was run through the simulator on the dataset.

The words used here — a situation, a shape, a level, a work, a label, a condition, a setting, an asking — are those of `harness/metrics.md` §1.

---

## 1. The claim

The claim, as the direction of 2026-12-17 has it:

> A language model that is shown a desktop's process tree, its command lines and the focus tells which work the user is waiting for, and with that Linux divides the CPU better.

The claim, in the form the experiment puts at risk:

> In the shapes that hold work that is waited for and a job that can be put off, the nice values the LLM gives — `llm_nice`, each answer applied after the time it took — remove more of the harm than the whole-app focus rule does, and more than the CachyOS catalogue does.
>
> What counts against it: a shape, at a level and in a kind of measure, in which the rule's number is equal to the LLM's or better. It counts against the claim for that shape and that rule. No size decides.

The first form is what the work is about and no experiment proves it. The second is the part of it a result can go against, and it is the one the paper reports on.

What the second form's words stand for:

- **The harm** a work suffers is its number under the Linux default less its number in a run of that work alone, and a condition's **amount removed** is the Linux default's number less its own (`harness/metrics.md` §7.1). A shape's number is the sum of the amounts removed over the sum of the harms, within one kind of measure and one level (§10 there).
- **The LLM of the claim** is the condition `llm_nice`, which gives the processes it moves a nice value, run with each answer applied after the time the answer took (`daemon/llm-conditions.md`; `harness/metrics.md` §6).
- **The whole-app focus rule** raises the process holding the focus and all its descendants (`daemon/combined-rule.md` §9). **The CachyOS catalogue** is what ananicy-cpp gives with the catalogue CachyOS ships (`daemon/catalogue-and-ground-truth-conditions.md`). A rule with settings has, for each work, the value of the setting at which that work did best (`harness/metrics.md` §7.2).
- **No size decides**: no pass line is set and no threshold makes a result (`_dev/docs/spec/jioh/phase-14-the-pivot.md`, decision 11). What is stated beforehand is a direction alone.

## 2. The shapes the claim is of

A shape is whether an application is in front and the labels of the jobs behind it; the dataset holds eleven, in 2,809 situations (`workload/building-plan.md`; counted from `dataset/build.index.json`). By what the labels say, the eleven are three groups:

| Group | Shapes | Situations | What the labels give |
|---|---|---|---|
| an order | an application with one job that can be put off; an application with one waited for and one that can be put off; an application with two that can be put off; no application, one waited for and one that can be put off | 48 + 1,056 + 152 + 65 = 1,321 | work that is waited for before a job that can be put off |
| competing, no order | an application with one waited-for job; an application with two waited for; no application, two waited for | 112 + 1,296 + 40 = 1,448 | nothing: all of it is waited for |
| nothing competing, or no scored work | an application alone; no application and one waited-for job; no application and one job that can be put off; no application and two that can be put off | 8 + 7 + 6 + 19 = 40 | nothing |

Work that is waited for is the application in front or a waited-for job, as `harness/metrics.md` §8 has it.

- **The claim with a direction is of the first group alone.**
- **In the second and third groups the effect is reported** as `harness/metrics.md` fixes it — each work's numbers, the sums per kind of measure, the counts of better, equal and worse — and no result of it is named beforehand as counting against anything. What is named beforehand there is in the reading (§4): an answer of the LLM that lowers a work that is waited for.

## 3. The rules the LLM is set beside

The experiment runs seven conditions (`data-contracts.md` §11). The claim's direction is against two of them, the whole-app focus rule and the CachyOS catalogue.

**The combined rule is a reference and not a condition the claim is against.** It is written with the ground-truth criteria known (`daemon/combined-rule.md` §1), and on the dataset's twenty job entries it puts none on the side against its label (§5, the run of 2026-12-31). Against it no direction is stated. What is reported is how near the LLM, given neither the criteria nor a rule, comes to a rule written with the criteria known: the counts of better, equal and worse, and the amounts.

## 4. The five questions

The questions are named by a word and carry no number.

> **Harm.** In each shape, how much harm does sharing the CPU do to the work that is waited for, and how much of it is removed when the jobs labelled as ones that can be put off are lowered?

Answered per shape by the Linux default's run, the solo runs and the ground-truth condition, which puts each job labelled as one that can be put off in `SCHED_IDLE`. It carries no pass line and is no gate. The ground-truth condition raises nothing and is no upper bound: the question is what lowering by the labels alone gives.

> **Reading.** Does the LLM read who is waited for: does it place every job that can be put off below the work that is waited for, and lower no work that is waited for?
> What counts against it: an answer that lowers a work that is waited for, whole or in part; and, where work of both kinds is present, an answer in which the order does not hold.

Answered by the measure of the reading, which sets an answer against the labels and enters no harm and no share (`harness/metrics.md` §8). The same sides and the same order are read from the schedules of the three rule conditions, an addition to the measures marked exploratory there.

> **Effect.** The claim above. Beside it, reported with no direction stated: how near the LLM comes to the combined rule, a rule written with the criteria known; and what its values cost where the labels give no order and where nothing competes.

> **Delegation.** Does handing the LLM the nice value do better than asking it only which processes can give way? No direction is stated.

Answered by the two LLM conditions' numbers side by side per shape: `llm_nice`, and `llm_two_answers`, in which the processes the LLM names are put in `SCHED_IDLE` and the rest left. No result is named beforehand as counting against either.

> **Time.** What do the seconds an answer takes cost: the difference between the run with each answer applied after the time it took and the run with every answer applied at once?

Answered by the difference of the two delays an LLM condition is run with (`harness/metrics.md` §6). No direction is stated, and no result is named beforehand.

## 5. What was seen before the fixing

What had been observed when the criteria (2026-12-19), the rules (2026-12-19), the wording of the LLM conditions (2026-12-29), the measures (2026-12-31) and the claim (2027-01-01) were fixed, each with where its record is. No condition had been run through the simulator on the dataset.

| When | What | What it showed | Record |
|---|---|---|---|
| 2026-11-18 to 2026-11-21 | the first gate of the project's first direction, in which an LLM's reading of the situation chose a scheduler's configuration: whether the configuration mattered on 19 judging files | fail, final: 5 of the 19 files met the criterion, against the 10 required | `_dev/archive/rq0-run-record.md`; the report at the tag `harness-before-14.11` |
| 2026-11-29 | the same gate a second time, on a table of configurations tuned once | fail, final: 9 of 19 against 10 | the same record, its section of 2026-11-29 |
| 2026-12-15 | a probe on real Linux with no LLM: typing into VS Code beside `make -j8` on one CPU | 99.3 % of the keys took over 100 ms under the Linux default, 4.1 % with the build at nice 19 and 2.8 % with it in `SCHED_IDLE`; while the build is what is waited for, not lowering its compiler was the better in 5 of 5 | `_dev/research/jioh/linux-headroom-probe/README.md` |
| 2026-12-15 | a check on the branch `exp/cfs-weights`, on 44 of the earlier core files: weights an LLM gives by process name, in a simulator of CFS | against every task at one weight, the delay of the work in front was better in 24 files and worse in 2 with Claude Haiku 5.5's weights, and in 22 and 3 with a rule that raises the focused task | `_dev/archive/2026-12-15-cfs-weights-branch.md`; `bench/results/2026-12-15/` |
| 2026-12-16 | whether an LLM tells which of two heavy jobs behind a browser is waited for, 270 answers, no speed measured | with process names alone no model was reliable; with the process tree and command lines Claude Opus 5.5 had 8 of 9 situations right in all five tries, Sonnet 5.5 had 6, Haiku 5.5 had 4, and two simple rules 4 each | `_dev/research/jioh/llm-priority-tests/README.md` |
| 2026-12-17 | four open decision models on the same nine situations | none solved the task: 0 or 1 of 9 | `_dev/research/jioh/decision-model-tests/README.md` |
| 2026-12-17 | on real Linux, one CPU: an LLM's CPU weights, applied as the programs started, against the whole-app focus rule and the CachyOS catalogue, in three situations chosen where a simple rule should fail | the share of the harm removed, medians of five: in the first situation the LLM 75 %, the whole-app focus rule −11 %, the catalogue 0 %; in the third 78 %, −1 % and 56 %, and a rule on how a job was started 101 %; the second had no verdict | `_dev/research/jioh/llm-priority-speed/README.md` |
| 2026-12-29 | the wording of the two LLM conditions, tried in two rounds on nine situations outside the dataset | right answers of 36, first wording to second: Claude Haiku 5.5 24 to 24, Sonnet 5.6 32 to 34, Opus 5.6 31 to 31; the second was taken, by a way of counting chosen after the results were seen | `daemon/llm-conditions.md` §8 |
| 2026-12-31 | the three rule conditions run by the daemon on 54 files that hold the dataset's twenty job entries, each job's processes read from the schedule against its label; no simulator | the combined rule puts no entry on the side against its label; the CachyOS catalogue lowers a `7z` archive the user typed and raises the module build a timer's upgrade starts, and gives a shell nice −4, so that every other job typed in one starts at −4; the whole-app focus rule lowers no job that can be put off | `_dev/research/jioh/task-14.12-the-docs/rule-vs-labels/README.md` |

The direction of the claim was worded after the measurement of 2026-12-17 and the run of 2026-12-31 were seen. That the combined rule is a reference and not a condition the claim is against was decided on the run of 2026-12-31.

## 6. What is not claimed

Each limit below bounds the claim or one of the five questions. It is stated in full in the document named, and only named here.

### The machine

- **One CPU.** The simulator models one CPU of a Linux machine; a result on several cores is not claimed from it (`data-contracts.md` §7).
- **Linux without grouping.** The simulated machine has autogrouping off and divides no CPU by cgroup, and the Linux default is that machine with nothing set. On a desktop with autogrouping on, a nice value acts inside a session only, and the harm and every condition's effect may differ (`data-contracts.md` §7).
- **The EEVDF the simulator models.** Which of the mechanisms of Linux v7.0's EEVDF the simulator leaves out is 인경민's to state and is open; each one left out bounds every number of a run (`data-contracts.md` §7; `simulator/simulator-guide.md`).
- **A nice value belongs to a process.** An application of one process is not divided inside, by any condition (`data-contracts.md` §7).
- **What the LLM consumes is not measured.** An answer is a delay and takes no CPU of the simulated machine (`data-contracts.md` §7).

### What is shown

- **One recorded desktop, joined to measurements of another machine.** The names, command lines and parents are those of a desktop recorded on arm64, and the threads those of measurements on x86-64 (`data-contracts.md` §4).
- **What the snapshot does not carry.** Neither the LLM nor a rule is shown a process's controlling terminal, its cgroup, the path of its executable, its CPU usage or the values the daemon set earlier (`data-contracts.md` §5).
- **A start the snapshot shows and the desktop does not have.** On the recorded desktop `snapd` runs with nothing opened; in a file with a snap's refresh it is not listed until the refresh starts, and its start makes a question. 328 situations hold this job, 318 of them among the 1,321 (`workload/building-plan.md`).
- **A start the snapshot does not show.** A backup the user starts from Déjà Dup's window already open starts with no listed process: the list before the button is pressed and after it is the same, and the focus alone differs. 310 situations hold this job, 81 of them among the 1,321 (`workload/building-plan.md`).

### The labels

- **Two sentences of one source, and two design clauses.** The labels rest on `systemd.special(7)`; its use on a system service and on a task a program runs on its own with no service are design, and that a run whose start may be delayed may also be slowed is an inference (`workload/ground-truth-criteria.md` §6).

### The dataset

- **How often a situation occurs is not stated.** Every combination the rule admits is a file once; no number is formed over shapes, and none stands for a desktop's day (`workload/building-plan.md`; `harness/metrics.md` §10).
- **These applications and these jobs.** No interval, test or p-value is formed over situations, and a shape's number does not speak for an application or a job outside the set (`harness/metrics.md` §10).
- **No game.** The game and Steam are not in the lists; they are work for real Linux (`workload/building-plan.md`).
- **Work that is not in the files.** The session's processes do no work but the one that is a job's first process, and the drawing of a terminal and of VS Code's built-in terminal, for a job other than the build, is left out (`workload/building-plan.md`; `data-contracts.md` §4).
- **Two jobs that give way already.** The index and the scheduled backup run in `SCHED_IDLE` of their own under the Linux default. In 363 of the 1,321 situations every job that can be put off is one of the two — 320 of the 1,056 with an application, one waited-for job and one that can be put off; 19 of the 65 with no application; 16 of the 48 with an application and one job that can be put off; 8 of the 152 with an application and two — and in those no condition can lower the job further (`workload/building-plan.md`).
- **One file, one seed.** A situation is drawn once, and the repeats of a job's measurement lie apart from one another: "equal or better" is read of one draw, and how far the repeats lie apart is stated with the dataset (`workload/building-plan.md`).
- **The 9.1 s of focus.** How long the focus stays on the window a job is started in, which the whole-app focus rule follows, is a median observed of office work on Windows in a laboratory (`workload/building-plan.md`).

### The conditions the LLM is set beside

- **The catalogue's nice value and policy alone.** Of a rule of the CachyOS catalogue the schedule carries those two; its I/O class, its I/O priority and its score for the out-of-memory killer have no part in a run. The condition applies a rule at once, where ananicy-cpp applies it some time after the process starts; how long is not established (`daemon/catalogue-and-ground-truth-conditions.md`).
- **The catalogue applied to a file, not ananicy-cpp on a machine it has run on since the start.** At a file's start the condition applies the catalogue to each listed process alone. On a machine where ananicy-cpp starts with the system, an application whose first process has no rule would by inference start at the value of `gnome-shell`, its parent, which the catalogue puts at nice -12, and here it starts at 0: Thunderbird, GIMP, Kdenlive and Chrome's video call, one of which is in front in 1,336 of the 2,809 situations, 628 of them among the 1,321. The call's audio service, by which the call is measured, is at -4 under the condition, and would there by inference take the value of the call's first process. Neither was run on such a machine (`daemon/catalogue-and-ground-truth-conditions.md`).
- **A rule answers with no delay, and is taken at its best.** A rule's value takes effect at the instant of the question, where the LLM of the claim is applied after the time its answer took; and the whole-app focus rule's value is, work by work, that of the best of its four settings, an upper bound no one setting need reach (`daemon/combined-rule.md` §1; `harness/metrics.md` §7.2).
- **The combined rule is a reference.** It reads one process, its ancestors and the focus; no clause pairs two programs, and which run of a daemon the user asked for is not read. The dataset holds no job at which its reading parts from the label, so that a language model reads what a rule a person wrote does not is not tested here (`daemon/combined-rule.md` §11).
- **The ground-truth condition is no upper bound.** It lowers the jobs labelled as ones that can be put off and raises nothing, so it sets no order between two works that are both waited for, and a condition that raises one of them can have the better number on it (`daemon/catalogue-and-ground-truth-conditions.md`).

### The LLM conditions

- **The wording was taken on a count chosen afterwards.** The second wording was accepted by a way of counting chosen after its results were seen, on nine situations whose key parts from the criteria in three (`daemon/llm-conditions.md` §8).
- **The time of an answer.** The time an answer took is one measurement, of one day's route to the API (`daemon/llm-conditions.md`).
- **The askings.** The same snapshot met again is the same question with the same answer; the askings are given by their least, median and greatest, with no interval (`daemon/llm-conditions.md` §7; `harness/metrics.md` §7.5).

### The measures

- **What is measured of a work.** The response of an application is the wait from an input to the start of its service, not what the user sees; a pointer-driven application's values hold its own redraws; a late frame of mpv is replayed where the real player would drop it; the video call is measured by its audio cycle; and a late cycle is not by itself a gap heard or a frame dropped (`harness/metrics.md` §4).
- **The solo run is design.** The run a work is compared with is derived from the same file (`harness/metrics.md` §5).

### The work

- **One person makes and measures.** The dataset, the ground-truth criteria, the two rules, the wording of the LLM conditions and the measures are 인지오's. The defence is the order of fixing: the criteria and the rules before the dataset was built (`workload/ground-truth-criteria.md`; `daemon/combined-rule.md` §10), the wording and the measures before any run (`daemon/llm-conditions.md` §8; `harness/metrics.md` §11). Of the rules the LLM is set beside, the CachyOS catalogue alone is written outside the work, and no label written by a person outside the work was compared.
- **That the result is worth deploying.** How often the shapes occur on a real desktop, whether a result carries to another machine, and what the LLM costs — its price, its CPU, and sending a machine's process tree with every command line to a remote API — are three claims the experiment supports none of (`daemon/llm-conditions.md`).
