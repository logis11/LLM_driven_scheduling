# Research proposal — a language model tells Linux who the user is waiting for

> Status: draft · Created 2026-08-15 · Updated 2027-01-01

What the research asks, why the question is open, how the experiment is built and why it is built that way, what the work adds to what exists, and what remains before a result. By 인지오 and 인경민. It was written again on 2027-01-01 for the direction decided on 2026-12-17 (`_dev/docs/spec/jioh/phase-14-the-pivot.md`, `_dev/docs/spec/jioh/task-14.12-the-docs.md`), none of the earlier proposal kept beside it; that proposal is at the tag `docs-before-14.12`.

What is claimed and what counts against it is fixed in `research-claims.md`, and every measure in `harness/metrics.md`. Where this document and either of them differ, that document is right. A name in backquotes inside a sentence on a source is an id of `references.md`.

---

## In one paragraph

A desktop has more work than one CPU can do at once: an editor the user types into, a build the user typed a minute ago and waits for, an upgrade a timer started that no one waits for. Linux divides the CPU among them by weight, and a program that set nothing for itself has the default weight. The levers that would divide it better are in every kernel — a nice value and a scheduling policy for each process — and what is missing is the knowledge of which way to pull them. The rules desktops ship pull them by a program's name, by what started it and by which window has the focus. This research asks whether a language model that is shown the desktop's process tree, its command lines and the focus reads who the user is waiting for, and what Linux does with that reading when the model sets the nice values. It is built to measure the answer on 2,809 situations, composed from measurements of real programs and the record of one desktop and played on a simulated CPU under Linux's scheduler, beside a focus rule and a catalogue by name of the kinds desktops ship, one rule written for the purpose, and the labels themselves.

## 1. The problem

**On real Linux the harm is large, and which job is lowered decides what is left of it.** Two measurements of the project's probe, on one CPU (`_dev/research/jioh/linux-headroom-probe/README.md`):

- With `make -j8` running beside VS Code, 99.3 % of the keys typed took over 100 ms under the default; with the build at nice 19, 4.1 %; with it in `SCHED_IDLE`, 2.8 %.
- With a build the user waits for beside a video transcode, the build took 38.9 s alone and 50.3 s under the default; 49.3 s with both at nice 19; and 39.7 s with the transcode in `SCHED_IDLE` (medians of five).

A build is the job to lower in the first and the job to spare in the second. The value that helps depends on who is waiting for what. The probe ran in virtual machines, on these two situations, five times each, and was made to choose the direction: it is no result of the paper.

**What the kernel is given says nothing of that.** To the scheduler the editor, the build and the upgrade are threads that want the CPU, and what it has of a thread by itself is what the thread has done on the CPU and what was set for it (`related-work.md` §5). The same kind of work is run both ways — the dataset holds a package upgrade the user types and the one a timer starts — and so is the same program: Déjà Dup's backup started from its button and on its schedule, and the module build after an upgrade the user typed and after a timer's (`dataset/lists.yaml`).

## 2. What exists

**The levers ship, and each waits for someone to pull it.**

| System | Lever | What sets it |
|---|---|---|
| Linux | a scheduling policy and a nice value for each thread (`man-sched`) | the program on itself, its unit, or a wrapper such as `chrt` |
| Linux | a CPU weight on an application's systemd unit (`uresourced`) | on Fedora Workstation, uresourced by the focus |
| Linux | `sched_ext`, a scheduler loaded as a BPF program (`schedext-docs`) | whoever loads one |
| macOS | a quality-of-service class on an item of work (`apple-qos`) | the developer, in code |
| macOS | Game Mode (`apple-gamemode`) | a game entering full screen |
| Windows | Game Mode, its APIs deprecated in Windows 10, version 1809 and later (`gamemode-docs`) | a game in the foreground with focus; how a game is recognised is not documented |
| Linux | Feral GameMode (`feral-gamemode`) | the game's own request, or its launcher |

**Who declares.** Of the 1,438 source packages of Debian unstable that install a systemd service unit, 56 (3.9 %) set `Nice=`, `IOSchedulingClass=` or `CPUSchedulingPolicy=` in an installed unit, 40 only lowering their priority and 16 only raising it, as counted on 2026-10-08 — a floor, since a value a program sets on itself or through a wrapper is not counted (`debian-sid-indexes`, `debian-code-search`). Among the dataset's jobs two put themselves in `SCHED_IDLE`: Tracker's miner sets idle scheduling on itself (`tracker-miners`), and Déjà Dup's monitor starts the scheduled backup under `chrt --idle 0`, while the backup started from its button runs without it (`deja-dup`). A declaration is the program's own or its packager's, made beforehand.

**Three daemons that set priorities for programs that declared nothing ship on Linux desktops** (`related-work.md` §2):

- system76-scheduler, by the name of a process's executable, by its ancestors and its cgroup, and by the focus (`system76-scheduler`);
- uresourced, by the focus, with more weight for an application playing audio or registered as a game (`uresourced`);
- ananicy-cpp with CachyOS's catalogue by name, 15,813 rules at its commit `03ef03fb` (`ananicy`, `ananicy-rules`, `cachyos-settings`).

**What each kind of rule says.** A name gives every run of a program one value: system76-scheduler's list puts `make`, `gcc`, `cargo`, `rustc`, `tar` and `7z` at nice 19 in `SCHED_IDLE` whoever started them (`system76-scheduler`), and the CachyOS catalogue lowers a `7z` archive the user typed (`daemon/catalogue-and-ground-truth-conditions.md`). The focus raises what the user looks at, and of two jobs that are both behind the focused window it says nothing. system76-scheduler's condition on the cgroup sets a system service's process below a process of the session, for a name its list does not hold (`system76-scheduler`).

So the levers exist, the wish to pull them for the user's sake exists and ships, and the knowledge of which process matters now is written by hand, a name and a condition at a time.

## 3. The idea

The premise is that a language model knows what `make` is, what `unattended-upgrade` is, what a shell is, and what it means that one process is another's child, and can conclude from a desktop's process list who the user is waiting for. Whether it does is what the experiment measures. The model is shown the list and sets the values.

**What it is shown.** Every listed process of the desktop with its id, its parent, its name, its command line and the nice value and policy its program set on itself, and which process holds the focus (`data-contracts.md` §5). From the tree a reader can see that `make` descends from a shell in a terminal and that a timer's upgrade descends from the system's service manager. A child a program starts in the middle of its run — a compiler `make` starts — is in no list.

**What it gives.** A nice value for each process it wants moved. A process that starts later starts with its parent's value (`data-contracts.md` §7). In a second condition it is asked less — only to name the processes that can give way, which are then put in `SCHED_IDLE` (`daemon/llm-conditions.md`).

**When it is asked.** Whenever the list or the focus changes: a listed process starts, one ends, or the focus moves. Nothing is asked on a timer (`data-contracts.md` §5).

**It never schedules.** An answer took 1.9 to 9.1 s in the two rounds in which the wording was tried (`daemon/llm-conditions.md` §8), and the base slice of EEVDF, Linux's scheduler, is 0.70 ms (`data-contracts.md` §7). The model sets values now and then; the kernel goes on scheduling under the values in force; until an answer arrives the earlier values stay.

**Why a nice value.** It is the lever Linux already has for the question asked — how the CPU is divided between processes that both want it — and it needs no new kernel mechanism, no scheduler loaded and no program's cooperation. The prior work that gives a language model the kernel's policy has it write a scheduler or a policy for a workload that is given, tune parameters, or choose among policies (`related-work.md` §3); here the scheduler is left as it is.

## 4. The experiment

The experiment plays composed situations on a simulated machine. Its parts, and where each is fixed:

**The dataset** (`workload/building-plan.md`; `dataset/README.md`). One rule composes every file from two lists: the applications, and the jobs, each job with how its run starts. A situation is an application in front, or none, with no job, one or two behind; every combination the rule admits is a file, built once with nothing else open and once with the other applications open behind — 2,809 situations, 5,618 files, in eleven shapes by whether an application is in front and how the jobs are labelled. Every program was measured running: the applications, Chrome's hidden tabs apart, and eight of the twenty job entries replay a recording of the program thread by thread, and the hidden tabs and the other twelve entries are drawn from tables of the measured distributions (`workload/building-plan.md` §6). The session's processes, and the names, command lines and parents, come from the record of one installed desktop, joined to the measurements as `workload/building-plan.md` §5 states.

**The labels** (`workload/ground-truth-criteria.md`). A run the user's action asks for is **waited for**; a non-interactive task that a service, a timer or a program's own automatic feature runs **can be put off**. The rule rests on `systemd.special(7)` and was fixed on 2026-12-19, before the dataset was built. No person labels anything.

**The conditions** (`data-contracts.md` §11). Seven ways of setting the values, each producing a schedule of "at this time, these processes' values become these":

| Condition | What sets the values | Why it is there |
|---|---|---|
| the Linux default | nothing but what programs set on themselves | the harm is measured from it |
| the whole-app focus rule | the focused process and its descendants are raised | a rule of the kind two desktops ship; the claim is stated against it |
| the CachyOS catalogue | the shipped catalogue, by name | a rule that ships; the claim is stated against it |
| the combined rule | a rule written for the purpose, by start, by name and by focus | a reference: how near the model comes to a rule written with the criteria known |
| the ground truth | each job labelled as one that can be put off is put in `SCHED_IDLE` | what lowering by the labels alone gives |
| the LLM, two answers | the model names the processes that can give way | what handing over less is worth |
| the LLM, nice values | the model gives nice values | the condition of the claim |

**The simulator** (`simulator/simulator-guide.md`; `data-contracts.md` §7), 인경민's. It is to play a file on one simulated CPU under EEVDF, following Linux v7.0, on a machine that does not group, and it takes a schedule without knowing what produced it. Which of v7.0's EEVDF mechanisms it models is 인경민's to state and is open.

**The measures** (`harness/metrics.md`). For an application, the wait from an input to the start of its service; for a video or a call, the count of late cycles; for a waited-for job, its time to finish. Each is compared with the same work under the Linux default and with the same work running alone: the difference of those two is the **harm**, and a condition is reported by the amount of it removed. Beside that, each answer of the model is set against the labels: **the reading**. The report is per situation and per shape, and no number is formed over shapes.

**The claim and the questions** (`research-claims.md`). In the four shapes that hold work that is waited for and a job that can be put off — 1,321 situations — the model's nice values, each answer applied after the time it took, remove more of the harm than the whole-app focus rule does and more than the CachyOS catalogue does. What counts against it is stated beforehand and no size decides. Five questions are answered: the harm, the reading, the effect, delegation and time.

## 5. Why the experiment is built this way

### 5.1 One CPU

The simulator models one CPU. A single core is the main experiment by the direction of 2026-12-17, and a result on several cores, on real Linux, is added at the paper's completion (`_dev/docs/spec/jioh/phase-14-the-pivot.md`). It is a limit and is stated as one (`research-claims.md` §6).

The harm is not of one CPU alone. In the probe of section 1, on four CPUs, 13.7 % of the keys typed beside `make -j8` took over 100 ms against 0.0 % with VS Code alone, and the build waited for beside a transcode took 30.9 s against 14.9 s alone, and 15.9 s with the transcode in `SCHED_IDLE` (`_dev/research/jioh/linux-headroom-probe/README.md`). How an effect measured here carries to several cores is not argued from the simulator. It is to be measured on real Linux.

### 5.2 An inference is a delay

The model's answer reaches the simulator after the time the answer took, and the model itself is no task of the simulated machine (`data-contracts.md` §7). Were the inference a task, the two LLM conditions alone would carry a load no other condition carries, and a difference between conditions would be two things at once — what the reading gained and what the model's own work cost — with no way to part them.

The delay is charged in full: under the values in force before an answer arrives the harm goes on, and it is in the numbers. What is not charged is the CPU the model consumes, which is stated as not measured (`research-claims.md` §6), together with what the model costs in money and in sending a machine's process tree to a remote API.

Each LLM condition is also run with every answer applied at once, which is the rules' own condition, and the difference of the two runs is the answer to the question on time (`harness/metrics.md` §6).

### 5.3 Nothing is drawn at run time

Every length and every gap of a file is a number, drawn when the file is compiled from a recorded seed (`simulator/interpretation-contract.md`). Were a length drawn during the run, the draws would come in the order the threads happen to run in; another schedule gives another order, the same thread another length, and two conditions would be given different work under one file's name. With nothing drawn, every condition meets the same work, and the same workload and the same schedule give the same trace to the byte (`data-contracts.md` §9).

### 5.4 The model and the rules read the same list, and no usage

The two rules of this project and the model read the same list (`data-contracts.md` §5): what the model has over a rule is what it knows, not what it sees. The CachyOS catalogue is looked up as ananicy-cpp looks a rule up, by the first word of a command line; where the condition differs from ananicy-cpp on a running machine is stated as its limits (`daemon/catalogue-and-ground-truth-conditions.md` §3).

None of them is shown a process's CPU usage or run time. The claim is of what the tree, the command lines and the focus tell, and the labels turn on how a run was started. Whether usage would help a model or a rule is not tested, and that nothing of it is shown is stated as a limit (`research-claims.md` §6).

The labels are in the file for the ground-truth condition, which alone reads them, and for scoring; tests hold the other six conditions off them (`daemon/catalogue-and-ground-truth-conditions.md` §4).

### 5.5 The reading is measured apart from the effect

A condition's number on the harm cannot say why it is what it is. A model may read the situation rightly and remove no harm; or read it wrongly and cost none, because nothing competed. So each answer is set against the labels by itself: whether it lowers a work that is waited for, and whether it places every job that can be put off below the work that is waited for (`harness/metrics.md` §8). A right reading that removes no harm and a wrong reading that costs none are different findings, and the number on the harm alone does not part them. What a flat effect beside a right reading is owed to — the delay of the answer, values too near one another, a job that gives way of its own already, or nothing competing — is told from the answers themselves, the other runs and the report, and not from this measure.

That a recognition is reported apart from the performance is not new: LAPS reports its classifier's accuracy so (`asa-arxiv25`). What is set against the labels here is who is waited for.

The same sides and the same order are read from the schedules of the three rule conditions, so that a rule's reading stands beside the model's (`harness/metrics.md` §8, an addition of 2027-01-01, marked exploratory).

### 5.6 A share as computed, and a guard outside every number

A share of the harm removed is reported as computed: below zero where a condition did worse than the Linux default, above one where it did better than the work alone, never cut, and always beside the values it is formed from (`harness/metrics.md` §7.1). A cut would make two different results one. Where the harm is exactly zero no share is formed.

A guard refuses a run whose record cannot be read as a measurement, and enters no number (`harness/metrics.md` §9). What a guard asks is whether the run's numbers may be read at all; weighed into a number, a good result on one work would cover a run that should not be read.

### 5.7 Fixed before a result is seen

The criteria and the two rules were fixed before the dataset was built (2026-12-19), the wording of the LLM conditions before any run (2026-12-29), the measures on 2026-12-31 and the claim on 2027-01-01, each in a committed document; no condition had been run through the simulator on the dataset (`research-claims.md` §5). A definition chosen after the numbers are seen can be made to fit any numbers: which shapes to speak of, which kind of measure, which line to pass. Written in a committed file beforehand, a later change leaves a trace with its date, and what is added afterwards is marked exploratory (`harness/metrics.md` §11).

Fixing does not make a measure a good one, does not catch what was left off the list, and leaves the telling of a result free. It holds only how the numbers are made. What had been seen when each thing was fixed is therefore stated with it (`research-claims.md` §5): among it, that the direction of the claim was worded after a measurement on real Linux and after the rules had been run on the dataset's jobs with no simulator, and that the wording of the LLM conditions was taken on a way of counting chosen after its results were seen.

### 5.8 A rule answers at once, and a rule with settings is taken at its best

A rule's value takes effect at the instant of the question, with no delay. A rule with settings — the whole-app focus rule, the combined rule — has, for each work, the value of the setting at which that work did best, an upper bound no one setting need reach (`harness/metrics.md` §7.2). The model is compared with that. The CachyOS catalogue has no setting and is run once, as the condition states it.

The combined rule, the whole-app focus rule's values and the criteria are written by the person who also writes the LLM conditions. The defence is the order of fixing and not a second person. Of the rules the model is set beside, the catalogue alone is written outside the work, and no label written outside the work is compared (`research-claims.md` §6).

## 6. What the work adds

The mechanism is not new (`related-work.md` §1, §7): a language model's answer has been turned into a nice value in a public project, whose prompt tells the model whether a shell is the process's parent; a learned policy has set nice values by what it takes the user to find important; and rules by name, ancestor, cgroup and focus ship.

To our knowledge, in the literature and the public repositories searched through 2027-01-01, what was not found is a measurement of what a language model's priorities do to the work a user waits for (`related-work.md` §7, §8).

What the experiment is built to give, and does not yet hold, the main experiment not having been run:

1. **The question measured.** Whether a language model shown a desktop's listed processes, their command lines and the focus reads who the user is waiting for, and what that reading does to the work the user waits for under Linux's scheduler — with the seconds an answer takes charged.
2. **The comparison with what ships.** The model's values set beside a focus rule of the kind two desktops ship, the catalogue CachyOS ships and a rule written for the purpose, on the same situations.

What the work holds today:

3. **A labelled set of desktop situations.** 2,809 situations of measured applications and jobs, each job labelled as waited for or able to be put off by criteria fixed before the set was built, each job's start established by references (`dataset/lists.yaml`).
4. **What was seen on the way**, stated in `research-claims.md` §5 in full: among it, that the project's first direction failed its gate twice; that with process names alone no model read the situations reliably; that four open models made for decisions did not solve the task; and that a rule written with the criteria known puts no job of the dataset against its label.

## 7. What is not claimed

The limits are stated in `research-claims.md` §6, each with the document that owns it. The widest: one simulated CPU on a machine that does not group; one recorded desktop; these applications and these jobs, each situation once, with no statement of how often it occurs; labels from two sentences of one source; a catalogue condition that is not ananicy-cpp on a machine it has run on since the start; one person making the dataset, the rules and the measures; and nothing on whether the result is worth deploying.

## 8. What remains

| Step | What |
|---|---|
| the end check on the mock simulator (sub-task 14.13) | three situations of each shape, drawn once by a seed before any condition is run, both files of each, run end to end under all seven conditions on the harness's mock simulator, no value of which is a result: what of the end check does not rest on the simulator's values |
| the end check on the EEVDF simulator (sub-task 14.14) | the same files on 인경민's simulator; how many times the model is asked in the main experiment fixed there; whether all 5,618 files can be run, and if not, the part that is run drawn by seed before any condition is run; whether the combined rule's 150 settings can be run, and if not, the 27 named beforehand (`daemon/combined-rule.md` §7) |
| the simulator beside real Linux (sub-task 14.15) | the same situations on a real machine set as the simulator assumes; the EEVDF mechanisms the simulator does not model stated; the game and Steam, which are not in the lists |
| the main experiment | the files under every condition; which model or models the result is reported on is not yet chosen |
| at the paper's completion | a result on several cores, on real Linux |

Follow-up research: a model made for decisions and trained on the project's own data, the open ones tried not having solved the task (`_dev/research/jioh/decision-model-tests/README.md`; `_dev/docs/spec/jioh/phase-14-the-pivot.md`, decision 3).

## 9. Who does what

| Part | Whose |
|---|---|
| the dataset, the ground-truth criteria, the daemon and its conditions, the harness and the measures, the contracts | 인지오 |
| the simulator | 인경민 |

A change to a frozen contract is decided by 인지오, entered in the contracts' changelog with its date and its spec, and 인경민 told by a memo; what the simulator models inside is 인경민's to state (`data-contracts.md` §13).
