# Background guide — what to know before reading anything else

> Status: normative · Created 2026-08-28 · Updated 2027-01-01

The onboarding of any reader: what the project asks, what Linux does today, how the experiment is put together and where each part is fixed. It needs general computing knowledge and no operating-systems background, and it can be read top to bottom without opening another document. It was written again on 2027-01-01 for the direction of Phase 14 (`_dev/docs/spec/jioh/task-14.12-the-docs.md`); the earlier guide is at the tag `docs-before-14.12`.

Every statement here is fixed somewhere else, and the section's last line says where. Where this guide and that document differ, that document is right.

---

## 1. The problem, in one story

A developer is typing in an editor. Behind the editor two heavy jobs are running.

- The first is a build. They typed `make -j8` in a terminal a minute ago and are waiting for it: when it finishes they will run what it built.
- The second is a package upgrade. A timer of the system started it. Nobody asked for it just now, and nobody will notice whether it finishes in five minutes or in fifty.

There is one CPU to share among the editor, the build and the upgrade. A person looking over the developer's shoulder knows at once how it should be shared: the editor must answer every keystroke, the build should get what is left, and the upgrade can take what nobody else wants.

Linux does not know this. To the kernel the three are threads that want the CPU, and by default it treats them alike. The editor's keystrokes then wait behind compilers and package scripts, and the build the user is waiting for runs no faster than the upgrade nobody is waiting for.

The project's word for the editor is **the application in front**. The build is a job that is **waited for**; the upgrade is a job that **can be put off**.

*Fixed in: `workload/ground-truth-criteria.md` (what makes a job waited for or one that can be put off); `terminology.md`.*

## 2. What Linux can do, if someone tells it

Linux has the levers. What it lacks is the knowledge of which way to pull them.

- **The nice value.** Every process has one, an integer from −20 to 19. It is not an order of who goes first: it is a weight. Two processes that both want the CPU share it in proportion to their weights, and one step of nice is a factor of about 1.25 in weight, so a process five steps better gets about three times the CPU of its neighbour while both want it.
- **`SCHED_IDLE`.** A policy a process can be put in, lighter than any nice value: it still stands in the same queue, with a very small weight, and gives way when a normal thread wakes.
- **The scheduler itself.** The part of the kernel that picks who runs next, many times a second, is called EEVDF in current Linux. It takes the weights as given. Nothing in this project changes it.

So the whole question is who sets the nice values, and from what knowledge.

*Fixed in: `data-contracts.md` §7 (the values, the weights, the policy, the machine).*

## 3. What ships today

Three kinds of answer are in use on Linux desktops, and the experiment runs one condition for each.

- **Nothing.** Most distributions set no values. A program may set its own: a file indexer and a scheduled backup in the dataset put themselves in `SCHED_IDLE`. This is the condition called **the Linux default**.
- **Raise what the user is looking at.** Pop!_OS ships a daemon, system76-scheduler, that sets the process holding the window focus and everything descended from it above the rest — the focus was seen to move values on Pop!_OS 22.04, and not on 24.04; Fedora Workstation ships one, uresourced, that gives the focused application a larger CPU weight. In the story this helps the editor. It cannot tell the build from the upgrade: neither holds the focus. This is **the whole-app focus rule**.
- **A list by program name.** CachyOS installs a daemon with a catalogue of many thousand program names, each given a priority. A list gives every run of a program the same value, whoever started it and whether or not anyone is waiting for it. This is **the CachyOS catalogue**.

*Fixed in: `daemon/combined-rule.md` (the whole-app focus rule and what it rests on); `daemon/catalogue-and-ground-truth-conditions.md` (the Linux default and the catalogue); `related-work.md`.*

## 4. The idea

A language model has read what `make` is, what `unattended-upgrade` is, what a shell is, and what it means that one process is the child of another. The idea is to show it what a person looking at the machine would see and let it set the values.

**What it is shown.** The list of running processes — each with its id, its parent, its name and its command line — and which process holds the window focus. From the tree it can see that `make` descends from a shell in a terminal and that the upgrade descends from the system's service manager. It is not shown how much CPU anything uses, and it is not shown the values it set before.

**What it gives.** For the processes it wants to move, a nice value. In a second variant it is asked less: only to name the processes that can give way, which are then put in `SCHED_IDLE`. Comparing the two says how much of the decision is worth handing over.

**When it is asked.** Whenever the picture changes: a process starts, a process ends, or the focus moves to another window. Nothing is asked on a timer.

**It is slow, and that is part of the question.** An answer takes seconds — between 2 and 9 in the one timing on record — and the scheduler decides thousands of times in a second. So the model never schedules. It sets values now and then, the kernel goes on scheduling under whatever values are in force, and until an answer arrives the earlier values stay. What those seconds cost is one of the things measured.

*Fixed in: `data-contracts.md` §5 (what is shown, and when a question is asked); `daemon/llm-conditions.md` (what the model is told, the form of its answer, the timing).*

## 5. The experiment

The experiment does not run a desktop. It replays recorded ones.

**A file** is one situation written out in full: every process of a desktop session, the threads of the application in front and of each job as they were recorded running, the keystrokes, and which window has the focus when — every time a concrete number. Nothing in a file is random when it runs, so two conditions face exactly the same work.

**The simulator** plays a file out on one simulated CPU under Linux's EEVDF and writes down what happened: who ran when, when each keystroke was served, when each job ended. It takes a **schedule** — a list of "at this time, these processes' values become these" — and neither knows nor cares what produced it.

**The daemon** produces the schedule, by one of **seven conditions**:

| Condition | What sets the values |
|---|---|
| the Linux default | nothing |
| the whole-app focus rule | a rule: the application holding the focus is raised |
| the CachyOS catalogue | a shipped list by program name |
| the combined rule | a rule a person wrote knowing how the jobs are labelled: where a process was started from, its name, the focus |
| the ground truth | the labels themselves: each job that can be put off is put in `SCHED_IDLE` |
| the LLM, two answers | the model names the processes that can give way |
| the LLM, nice values | the model gives nice values |

Because a job ends sooner under one schedule than under another, and a process ending is a moment at which the model is asked again, the daemon and the simulator take turns under the two LLM conditions: ask, run, see who has ended, ask again.

**The harness** runs every file under every condition and measures each piece of work from the simulator's record:

- for an application typed into, the wait from a keystroke to the start of its service;
- for a video or a call, how many of its cycles were late;
- for a job, the time it took to finish.

Each is compared with two other runs of the same file: the Linux default, and the work running **alone** with nothing beside it. The difference of those two is the **harm** that sharing the CPU did. A condition is reported by how much of the harm it removes.

Beside that, each answer of the model is set against the labels, whatever came of it: did it lower something the user is waiting for, and did it put every job that can be put off below the work that is waited for. That is **the reading**.

*Fixed in: `harness/metrics.md` (every measure, the harm, the reading, the report); `data-contracts.md` (every format); `simulator/simulator-guide.md` (what the simulator must do).*

## 6. The dataset

The files are not written by hand. One rule composes them from two lists.

- **The lists.** Applications — a word processor, an editor, a mail client, a browser, an image editor, a video editor, a video player, a video call — and jobs: a build, a training run, an archive, a transcode, an export, a backup, an upgrade, an index and others, each with how its run starts. The same program can be two jobs: an upgrade the user typed is waited for, and the upgrade a timer started can be put off.
- **The rule.** A situation is an application in front, or none, and one or two jobs behind. Every combination the rule admits is a file, once with nothing else open and once with the other applications open behind: 2,809 situations, 5,618 files.
- **The shapes.** Situations are sorted by what they hold — an application or not, and the labels of the jobs — into eleven shapes. Results are reported per shape and never averaged over them: nobody knows how often each occurs on a real desktop.
- **The programs are measured, not invented.** Each application and job was run on real machines and its threads recorded; a file replays those recordings. The process names, command lines and parents come from a recording of one installed desktop.
- **The labels come from a rule fixed beforehand.** A run is waited for when the user's action asks for it, and can be put off when a service, a timer or a program's own automatic feature runs it. No person was asked to label anything.

*Fixed in: `workload/building-plan.md` (how a file is composed, and the limits of that); `workload/ground-truth-criteria.md` (the labels); `workload/archetype-plan.md` and `workload/measurement-overview.md` (the measured programs); `dataset/README.md` (the tree and its commands).*

## 7. What is claimed

In the shapes where work that is waited for runs beside a job that can be put off, the model's nice values remove more of the harm than the whole-app focus rule does and more than the CachyOS catalogue does. What result would count against that was written down before any run, and no pass line is set: the numbers are reported as they are.

The combined rule is not a condition the claim is against. It was written by someone who knew how the jobs would be labelled, and the question asked of it is how near the model comes to it with neither the labels' criteria nor a rule.

What is not claimed is as long as what is: one CPU, a simulated machine, these applications and these jobs, labels from one source, one person building the dataset and the measures. Each is stated.

*Fixed in: `research-claims.md`.*

## 8. Who builds what, and what to read next

| Part | Whose | Read |
|---|---|---|
| the dataset | 인지오 | `dataset/README.md`, then `workload/building-plan.md` |
| the daemon | 인지오 | `daemon/README.md`, then `daemon/combined-rule.md`, `daemon/llm-conditions.md` and `daemon/catalogue-and-ground-truth-conditions.md` |
| the harness | 인지오 | `harness/README.md`, then `harness/metrics.md` |
| the formats between them | 인지오 | `data-contracts.md` |
| the simulator | 인경민 | `simulator/simulator-guide.md`, then `data-contracts.md` §4, §7 and §9 and `simulator/interpretation-contract.md` |

For the research itself: `research-proposal.md`, then `research-claims.md`, with `terminology.md` beside them. For the scheduling a reader has never met, the study guidebook's first volume, `guidebook/vol-01-systems-and-scheduling.md`, in Korean.
