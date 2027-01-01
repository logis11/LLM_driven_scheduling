# Phase 14 — The pivot

Phase 14 of 인지오's section of `_dev/TODO.md`, decided on 2026-12-17 and 2026-12-18: the code, the dataset and the docs changed to the new direction, so that research resumes on it when the phase ends. The direction, decided by 인지오 and agreed with 인경민 (2026-12-17): the LLM tells who matters now, so Linux divides the CPU better; the LLM no longer picks a scheduling algorithm; the LLM must beat the whole-app focus rule, which raises every process of the application holding the focus; a single core is the main experiment, and a multi-core result on real Linux is added at the paper's completion.

## Scope

- 인경민's branch `exp/cfs-weights` merged into `main`, and the tests the merge breaks repaired.
- The ground-truth criteria, written before the dataset is built.
- The combined rule, written and fixed before the dataset is built.
- The dataset: command lines and parents in what the LLM is shown, the eleven shapes, the jobs the dataset does not have measured.
- The daemon: the new input, the nice values as output, the seven conditions.
- The harness: the new measures, the report per shape, the old judging apparatus removed.
- The docs: the proposal, the contracts, the claims, the guides.
- The end check: a few situations of each of the eleven shapes run end to end under all seven conditions.
- The simulator compared with real Linux on the same situations.

Out of scope: the main experiment; the choice of the model or models the main result is reported on; the multi-core measurement on real Linux.

*Renumbered 2026-12-20 (sub-tasks 14.5 to 14.8, `_dev/docs/spec/jioh/task-14.5-to-14.8-the-datasets-material.md`, decision 1): the sub-task of the dataset's material, 14.5, is four — 14.5 the desktop record, 14.6 the lists, 14.7 the compiler, 14.8 the new measurements — and the sub-tasks after it move: the eleven shapes 14.9, the daemon 14.10, the harness 14.11, the docs 14.12, the end check 14.13, the simulator compared with real Linux 14.14. Commit messages before that date carry the old numbers, 14.6 to 14.11.*

*Renumbered 2027-01-01 (sub-task 14.13, `_dev/docs/spec/jioh/task-14.13-the-end-check-on-the-mock-simulator.md`, decisions 1 and 2): the end check is two sub-tasks — 14.13 the end check on the mock simulator, what does not rest on the simulator's values, and 14.14 the end check on the EEVDF simulator — and the simulator compared with real Linux is 14.15. Commit messages and the specs of the sub-tasks before that date carry the old numbers, 14.13 and 14.14.*

## Locked decisions

### 1. The paper is about dividing the CPU

The research is about scheduling alone. The sixteen modes and the shared vocabulary are removed, with the research question that evaluated the vocabulary and the grading of the mode. The LLM's one-line reading of the situation is kept, read when an answer is wrong and by no setting. The existing files' mode labels stay as descriptive tags and are not graded.

*Amended 2026-12-20 (sub-tasks 14.5 to 14.8, `_dev/docs/spec/jioh/task-14.5-to-14.8-the-datasets-material.md`, decision 17): the mode labels do not stay. The segments of `mode` and attributes are removed from the timelines and the workload files; a file carries each job's label, written by the compiler from the job's entry in the lists.*

The research questions become, their wording settled when the docs are rewritten: reading, whether the LLM reads who is waited for; effect, whether that reading divides the CPU better than the rules and does no harm where nothing competes; delegation, whether handing the LLM the number is better than asking it only whether a process can give way; time, what the seconds an answer takes cost.

*Amended 2027-01-01 (sub-task 14.12, `_dev/docs/spec/jioh/task-14.12-the-docs.md`, decisions 5, 7 and 8): the questions are five, named by a word and not numbered. A question on the harm stands before the four: in each shape, how much harm sharing the CPU does to the work that is waited for, and how much of it is removed when the jobs labelled as ones that can be put off are lowered. The claim and the five questions are worded in that spec's decision 8. The reading and the effect name beforehand what counts against them; delegation and time state no direction.*

### 2. The LLM answers a nice value per process

The main experiment: the LLM gives each process a nice value. A second condition asks it only whether a process can give way now or cannot, a process that can give way set to `SCHED_IDLE` and the rest left at the default.

### 3. The main experiment uses a general LLM

The open decision models tested on 2026-12-17 did not solve the task (`_dev/research/jioh/decision-model-tests/README.md`). A decision model fine-tuned on our own data is follow-up research.

### 4. The LLM is shown the process tree, the command lines and the focus

Each process's name, command line and parent, and the process holding the focus. The comparison rules see the same. No condition shows names alone. CPU usage and run time are not shown.

*Amended 2026-12-19 (sub-task 14.2, `_dev/docs/spec/jioh/task-14.2-the-contracts.md`, decisions 1 to 4): each process is also shown with the nice value and the policy its program sets on itself; the values the daemon has set are not shown. The ancestors are listed as processes of their own, a child started mid-run is not shown, and a process is named by an integer id.*

### 5. The simulator models EEVDF

EEVDF is the one scheduler the simulator models. 인경민's branch `exp/cfs-weights` is merged into `main` first; 인지오 then works on `main` and 인경민 on a branch of their own, where 인경민 implements EEVDF.

### 6. A nice value belongs to a process, and a child inherits it

A nice value is set on one process, named by its id, not by its name. A child starts with its parent's value. The LLM is asked again when a program starts, when the user closes one, and when the focus moves; until its answer arrives the earlier values stay in force.

*Amended 2026-12-19 (sub-task 14.2, `_dev/docs/spec/jioh/task-14.2-the-contracts.md`, decisions 5 to 7, 15, 16 and 18): the LLM is asked whenever the list or the focus changes — a listed process starts, a listed process ends, closed by the user or ended on its own alike, or the focus moves. A process that has ended is not listed. A process whose program sets a nice value or a policy on itself starts with those; a child started mid-run follows its nearest listed ancestor at its start and afterwards.*

### 7. The dataset holds all eleven shapes

A shape is whether an application is in use in front (앞에서 쓰는 앱), and which heavy jobs run behind it: none, one or two, each a job the user is waiting for (기다리는 작업) or one that can be put off (미뤄도 되는 작업). Leaving out the shape with nothing at all, eleven:

| Jobs behind | With an application in front | Without |
|---|---|---|
| none | one shape | none |
| one waited for | one | one |
| one that can be put off | one | one |
| one waited for and one that can be put off | one | one |
| two waited for | one | one |
| two that can be put off | one | one |

Every shape is built from the same lists of applications and jobs, the lists chosen in the dataset's own task. The existing 51 core files stay, each in the shape it falls in, and only the empty shapes are built new.

*Amended 2026-12-20 (sub-tasks 14.5 to 14.8, `_dev/docs/spec/jioh/task-14.5-to-14.8-the-datasets-material.md`, decisions 12, 13, 15 and 16): the existing 51 core files do not all stay. A core file stays only if every program in it is in the lists, and the game and Steam are not in the lists. The dataset's composition comes anew from the lists and the shapes, the measured library reused, and the number of core files is not set beforehand. The sensitivity variants, the generated grids and the tuning set are removed.*

*Amended 2026-12-27 (sub-task 14.9, `_dev/docs/spec/jioh/task-14.9-the-eleven-shapes.md`, decisions 1 to 7 and 15): no existing core file stays. All eleven shapes are composed anew by one rule: a situation is the application in front, or none, and the jobs taken from the lists; the starts of the applications and jobs decide what may be in one file, and every combination is a file, each built once with nothing else open and once with the lists' other applications open behind. A shape belongs to a file, and one start is one job.*

### 8. Results are reported per shape, with no overall average

How often each shape occurs on a real desktop is not known, so no average over shapes is given. The centre of the report is the effect where a waited-for job and a job that can be put off compete; the other shapes are measured as well. The claim is limited to what the shapes show: where what matters is contested the LLM is compared with the rules, and elsewhere with the Linux default.

*Amended 2027-01-01 (sub-task 14.12, `_dev/docs/spec/jioh/task-14.12-the-docs.md`, decisions 1 to 3): the claim has a direction, and what counts against it is stated beforehand, with no size deciding. It is of the four shapes that hold work that is waited for — the application in front or a waited-for job — and a job that can be put off, 1,321 of the 2,809 situations. In the other seven shapes the effect is reported and no result of it is named beforehand; what is named there is in the reading, an answer that lowers a work that is waited for.*

### 9. The ground truth comes from criteria fixed before the dataset is built

The criteria cite Apple's quality-of-service classes and Android's background work guidance, and every label is given by them alone. No person outside or inside the team is asked to label.

| Who started it | How long it takes | Label |
|---|---|---|
| the user | short, within minutes | waited for |
| the user | long, hours | can be put off |
| not the user | any | can be put off |
| the user | real time, as a recording | waited for |

Jobs in between are left out of the lists. What the two sources do not state is labelled design in the paper.

*Amended 2026-12-19 (sub-task 14.3, `_dev/docs/spec/jioh/task-14.3-the-ground-truth-criteria.md`, decisions 3 to 10): the table above no longer holds. The rule comes from `systemd.special(7)` alone, applied to how a run was started: a run the user's action asks for is waited for, and a non-interactive task that a service, a timer or a program's automatic feature runs can be put off. How long a job takes has no part in its label, and a recording has no rule of its own. Apple's quality-of-service classes and Android's guidance are cited as agreeing with the division, not as its source. A job is left out of the lists only when how its run starts cannot be established. The 14.3 spec's decisions 3 and 4 were amended the same day: the work a daemon carries out on the user's request rests on PackageKit and GNOME Software, and two parts of the rule — its use on a system service, and a task a program runs on its own with no service — are design as general clauses, each job under them established by its own mechanism.*

### 10. Seven conditions, the combined rule the strongest opponent

| Condition | What it does |
|---|---|
| the Linux default | nothing |
| the whole-app focus rule | raises every process of the application holding the focus |
| the CachyOS catalogue | gives the nice values the shipped catalogue gives |
| the combined rule (종합 규칙) | below |
| the LLM, two answers | can give way or cannot (decision 2) |
| the LLM, nice values | the main experiment |
| the ground truth | lowers the jobs the criteria label as ones that can be put off |

The combined rule sees what the LLM sees and joins the rules a person can write: the application holding the focus raised; a job started from a terminal raised and one started by a system service lowered; well-known programs judged by name, some by words of their command line. It is written and fixed before the dataset is built. The nice values a rule uses are tried at several settings, and the LLM is compared with the setting most favourable to the rule.

*Amended 2026-12-19 (sub-task 14.2, `_dev/docs/spec/jioh/task-14.2-the-contracts.md`, decisions 14 and 18): the Linux default is Linux without grouping — autogrouping off and no CPU divided by cgroup — and runs on the nice values and policies the programs set on themselves.*

*Amended 2026-12-19 (sub-task 14.4, `_dev/docs/spec/jioh/task-14.4-the-combined-rule.md`, decisions 1 to 21): the combined rule is fixed in `docs/daemon/combined-rule.md`. A process's value is decided from its own line, its ancestors and the focus, the first clause that applies deciding: a process that set its own values is not touched; a process with an interactive shell among its ancestors is raised and one under the system's service manager lowered; a name, or a name with words of its command line, is judged by system76-scheduler's shipped list with three additions; the application holding the focus, the focused process and all its descendants, is raised. The rule has three knobs — front, raised, lowered — over 150 settings, and the LLM is compared with the most favourable setting per situation. The whole-app focus rule takes the same definition of the application and the same values. A rule's answer takes effect at the query point. The conditions stay seven.*

*Amended 2027-01-01 (sub-task 14.12, `_dev/docs/spec/jioh/task-14.12-the-docs.md`, decisions 4, 6 and 7): the claim's direction is against the whole-app focus rule and the CachyOS catalogue. The combined rule is a reference and not an opponent the claim is against: it puts no job entry of the dataset on the side against its label, and what is reported is how near the LLM comes to it. That the dataset holds no job at which the combined rule's reading parts from the label is stated as a limit. The LLM of the claim is `llm_nice` with each answer applied after the time it took. The reading is read of the three rule conditions' schedules as well, an addition to the measures marked exploratory.*

### 11. The measures are fixed beforehand, and no pass line is set

| Work | Measure |
|---|---|
| the application in front | the time to respond to an input; for a game or a video, the share of late frames |
| a waited-for job | the time to finish; for a recording, the share of frames missed |
| a job that can be put off | when it finishes, reported and not scored |

A condition's score is the share of the harm it removes, the harm being the Linux default's measure less the measure of the work running alone. What is measured, how it is computed, what it is compared with and how it is reported are fixed before any run. No threshold decides a result: the measured values are reported as they are, per situation and per shape. The old judging apparatus is removed.

A late frame is one that takes longer than one period of the display.

*Amended 2026-12-20 (sub-tasks 14.5 to 14.8, `_dev/docs/spec/jioh/task-14.5-to-14.8-the-datasets-material.md`, decision 12): the game is not in the lists, so no measure is taken of one. The paper states the game as work for real Linux.*

*Amended 2026-12-31 (sub-task 14.11, `_dev/docs/spec/jioh/task-14.11-the-harness.md`, decisions 1 to 7, 9, 15 and 16): the measures are fixed in `docs/harness/metrics.md`. A late frame is not one that takes longer than one period of the display: the recordings were made with no display refresh, and a cycle is late when it has not completed by the start of the next cycle. For a video playing a cycle is a frame; for the video call it is a cycle of its audio service, and its measure is the share of late audio cycles. The measure of a work running alone is taken from a run of the same file with that work alone. No floor is set under the harm, and where it is exactly zero no share is formed. A measure is added to the three: the reading, the LLM's answer set against the labels, reported and in no share of the harm removed.*

### 12. The phase ends when the experiment can start

The phase holds the items of Scope. It ends at the end check and the comparison of the simulator with real Linux.

## Open items

- The source for the time after which a response to an input counts as slow. If none is found, the distribution of response times is reported with no cut. *Closed 2026-12-31 (sub-task 14.11, decision 5): none is set. What is measured is the wait from an input to the start of its service, a part of what the user sees, and a threshold of perception is of the whole; the distribution is reported with no cut.*
- Android's background work guidance is not yet in `docs/references.md`; it is verified against the primary text and added when the criteria are written.
