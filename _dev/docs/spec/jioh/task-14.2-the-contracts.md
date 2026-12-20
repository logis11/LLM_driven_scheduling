# 14.2 — The contracts

Sub-task 14.2 of 인지오's Phase 14 (`_dev/docs/spec/jioh/phase-14-the-pivot.md`, decisions 4 and 6), decided on 2026-12-18 and 2026-12-19: what the LLM is shown, what the daemon hands the simulator, and what the simulator does with it, settled before the dataset and 인경민's EEVDF are built against them. It moves the Phase 14 spec's decisions 4, 6 and 10, amended there on 2026-12-19.

Sources read for these decisions, each entered in `docs/references.md` with the contracts' text (decision 20): `getpriority(2)` (Linux man-pages 6.20, 2026-01-23) and `sched(7)` (Linux man-pages 6.20, 2026-02-08), read on 2026-12-18; Linux v7.0's `kernel/sched/core.c`, `sched.h` and `fair.c`, read on 2026-12-19 — v7.0 the kernel of the desktop the dataset depicts (`docs/references.md`, `linux-sched-fair`), v6.8 read beside it and the same on each point.

## Scope

- What the LLM is shown: which processes, what of each, when the list is made again (decisions 1 to 7).
- What the daemon hands the simulator: the unit a value belongs to, the value's form, what a line means, a malformed schedule (decisions 8 to 13).
- What the simulator models: the machine, inheritance, a child started mid-run, `SCHED_IDLE`, the starting values (decisions 14 to 18).
- What 14.2 fixes, what it hands on, and where the contracts are written (decisions 19 and 20).
- The run's settings, the record's line for an applied entry, and the kernel the simulator follows (decisions 21 to 23).

Out of scope: the values the process table holds (sub-tasks 14.5 to 14.7); the wording of what the LLM is sent, the form of its answer and the daemon's record (sub-task 14.10); the runner (sub-task 14.11); the limits' wording in the paper's documents (sub-task 14.12); which of the kernel's EEVDF mechanisms the simulator models (인경민).

## Locked decisions

### 1. A child started mid-run is not shown

A process whose start is an outcome of scheduling — a spawn table's child, a child process the program's progress starts — is not in what the LLM is shown. The LLM sees the process that starts it, with its name, command line and parent.

### 2. The ancestors are processes of their own

The shell, the terminal, the service manager and every other ancestor are listed as processes, each with its own line. Every listed process's parent is itself listed, up to the root.

### 3. One integer id per process

The workload file carries an integer id for each listed process, unique within the file. What the LLM is shown, the schedule and the simulator use that one id, and a parent is named by it. A child started mid-run has no id. The focus is shown as the id of the process holding it, or as none. The list has one line per process; processes of one name are not folded into a count. The existing string ids stay in the workload file as the names of threads.

### 4. A program's own nice value and policy are shown

Beside its name, command line and parent, each process is shown with the nice value and the policy its program sets on itself. The values the daemon has set are not shown. This is a design choice: no source says an answer should or should not be given the earlier answers' values.

### 5. A process that has ended is not listed

A listed process that has ended — closed by the user or ended on its own — is not in the list. For a question at a given time, the simulator is run to that time under the schedule written so far and the processes that have ended are read from its record; the daemon and the runner work as a loop of asking, running and reading. The simulator and the schedule's form are not changed by this.

### 6. A process has ended when it and the children it started mid-run have ended

While any child a listed process started mid-run still runs, the process stays listed.

### 7. The LLM is asked when the list or the focus changes

A question is asked whenever a listed process starts, a listed process ends — closed by the user or ended on its own, alike — or the focus moves. Everything that happens at one instant makes one question. Nothing else makes one.

### 8. A value belongs to a process

The LLM gives a value per process, the schedule names processes, and the simulator applies a process's value to every thread of it. ananicy-cpp, which CachyOS ships, sets a rule's nice value on every thread of the process (`docs/references.md`, `ananicy`). An application of one process cannot be divided inside; this is stated as a limit.

### 9. The schedule carries nice values

A value is a nice value, an integer from -20 to 19. The simulator turns it into a weight by the kernel's table, `sched_prio_to_weight` (Linux v7.0, `kernel/sched/core.c`). The daemon does not convert.

### 10. The nice value and the policy are separate

A process has a nice value and a policy, normal or `SCHED_IDLE`. A line of the schedule sets a process's nice value, its policy, or both. Setting the nice value leaves the policy as it is, and under `SCHED_IDLE` the nice value has no effect (`sched(7)`). The schedule may return a process that put itself in `SCHED_IDLE` to the normal policy.

### 11. A line changes only the processes it names

A process a line does not name keeps its values. A line naming a process that has ended is ignored for that process. Lines of one time apply in the order written, the later standing where they overlap.

### 12. A line's time is when its values take effect

Which answer the daemon applies when a newer question went out before an older answer arrived is not decided here (decision 19).

### 13. A malformed schedule is refused

A line naming a process that has ended is the one case ignored (decision 11). A schedule naming an id the workload file does not have, naming a process that has not started, carrying a nice value outside -20 to 19, or wrong in form is refused whole by the simulator. Bringing an answer's value into range, and recording that it was done, is the daemon's.

### 14. The simulator models Linux without grouping

Every thread competes directly, each with its own weight. The machine modelled has autogrouping off and no CPU divided by cgroup, a setting Linux has (`sched(7)`: `/proc/sys/kernel/sched_autogroup_enabled`, the `noautogroup` boot parameter). The Linux default condition is Linux without grouping, and is named so. That results may differ on a machine with autogrouping on is stated as a limit in the paper. Decided by 인지오 and 인경민 (2026-12-19, verbally).

### 15. The simulator gives a new process its parent's values

A listed process takes its parent's nice value and policy at the instant it starts (`getpriority(2)`: "A child created by fork(2) inherits its parent's nice value"; `sched(7)`: "Child processes inherit the scheduling policy and parameters across a fork(2)"). The simulator does this from the workload file's process table, and holds the ancestors that do no work for it. The schedule carries only what a condition decided.

### 16. A child started mid-run follows its nearest listed ancestor

At its start and afterwards, a child started mid-run has the nice value and policy of its nearest listed ancestor: a line that changes the ancestor reaches the children already running. This is a design choice, not what Linux does of itself, and is written as one: the daemon of a real machine can see such children and set each.

### 17. `SCHED_IDLE` as Linux has it

A `SCHED_IDLE` thread has the weight 3 in the same queue as the others, is preempted when a thread of the normal policy wakes, and does not preempt one when it wakes (Linux v7.0: `WEIGHT_IDLEPRIO`, `kernel/sched/sched.h`; `set_load_weight`, `kernel/sched/core.c`; `wakeup_preempt_fair`, `kernel/sched/fair.c`). The strict band the simulator has today is replaced.

### 18. A process starts with the values its program sets on itself

The workload file carries, per process, the nice value and policy its program sets on itself, as the measurement recorded them; a process whose program sets none starts with its parent's (decision 15). The Linux default condition runs on these values, and its schedule has no line that sets a value. No schedule opens with a line of starting values.

### 19. What 14.2 fixes and what it hands on

14.2 fixes three contracts: the workload file's process table — per process its id, parent, name, command line, own nice value and policy, its start and the time the user closes it, and per thread the process it belongs to; what the LLM is shown; the schedule and what the simulator does with it.

Handed on, each entered in `_dev/TODO.md` under the sub-task named:

- Sub-tasks 14.5 to 14.7: the process table's values.
- Sub-task 14.10: the wording of what the LLM is sent and the form of its answer; which answer is applied when a newer question went out before an older answer arrived; the loop's implementation; the check on an answer and its record; which conditions return a process to the normal policy; the daemon's record.
- Sub-task 14.11: the runner that drives the loop; that a condition's questions can fall at other times and in another number than another's.
- Sub-task 14.12: the wording of the two limits (decisions 8 and 14).
- Sub-task 14.14: the real machine set as decision 14 states.
- 인경민: EEVDF's parameters and the context-switch cost, carried in the schedule apart from the lines that set values; the form of the simulator's record.

*Amended 2026-12-19: the last item is decided by 인지오 instead (decisions 21 to 23) — the daemon writes the schedule and the harness reads the record, both 인지오's trees, and the kernel followed is a matter of which machine the paper models. Left to 인경민: which of v7.0's EEVDF mechanisms the simulator models.*

### 20. The contracts are written in `docs/data-contracts.md`

The three contracts are written in `docs/data-contracts.md`, in its sections on the workload file, on what the recognizer is shown and on the schedule, with a note at the document's head naming the sections that are on the new direction. The document's other sections are rewritten in sub-task 14.12. 인경민 builds against this document.

*Amended 2026-12-19: 인지오 froze the three contracts on 2026-12-19, by 인지오's own decision; 인경민 is told what changed and what was decided by the memo `docs/memos/2026-12-19-the-pivots-contracts.md`.*

### 21. The run's settings

The schedule carries two settings at the top of the file, `base_slice_us` and `context_switch_us`, both required and neither given a default; a schedule without either is refused. `base_slice_us` is 700: Linux v7.0's base slice, 0.70 ms, at one CPU (`docs/references.md`, `linux-sched-fair`). `context_switch_us` is 2: the 2.41 µs measured on the dataset's machine (`meas-ci:costs:2026-10-08` — 2.414 µs by the direct estimate, 2.38 to 2.44 µs by lmbench's `lat_ctx`, 19 repeats on an AMD EPYC 7763 under kernel `6.17.0-1022-azure`), rounded to the simulator's whole microsecond, in place of the 5 µs assumed on branch `exp/cfs-weights`. It is the cost of the switch itself; the cache state a switch disturbs is not modelled.

### 22. The record's line for an applied entry

When the simulator applies an entry it writes a `config_applied` line with the instant the entry took effect, the entry's place in the schedule, and `ignored`, the `pid` of each element left out because its process had ended. The line carries no algorithm and no provenance. The record's first line carries the two settings.

### 23. The simulator follows mainline Linux v7.0

The kernel followed is the mainline tag v7.0, the kernel line of the desktop the dataset depicts. Ubuntu's 7.0 kernel changes the wake-up pick (`docs/references.md`, `linux-sched-fair`); those changes are read when the simulator is compared with real Linux (sub-task 14.14). 인경민 states which of v7.0's EEVDF mechanisms the simulator models, and one it does not model is stated as a limit.

## Open items

- Which of v7.0's EEVDF mechanisms the simulator models is not yet stated by 인경민 (decision 23).
- Whether any program's threads carry different nice values or policies is not known: the recorded tables (`classes.tsv`, written by `dataset/tools/meas/sched/classes.py`) are not read. If one does, decision 18's value per process is decided again. *Closed 2026-12-20 (`_dev/docs/spec/jioh/task-14.5-to-14.8-the-datasets-material.md`, decisions 19 and 20): some do, none holding more than 0.27 % of its process's CPU in the compiled files once Steam is out of the lists; the value per process stands, a process carrying its main thread's.*
- Whether any file has a process that ends while children it started mid-run still run (decision 6) is not known; it is checked as the process table is filled in sub-task 14.7. *Closed 2026-12-20 (the same spec, decision 20): none does — the five top-level tasks with a spawn table each wait for their children before they end.*
- Whether any child started mid-run sets a nice value or a policy on itself is not known; decision 16 gives it none of its own. Found as the contracts were written (2026-12-19); checked with the two above in sub-task 14.7. *Closed 2026-12-20 (the same spec, decision 20): none in the compiled files; in the measured package upgrade `dpkg` and `apt-check` run at nice 19, 2.67 % of the upgrade's CPU, which the upgrade's one pooled task does not tell apart.*
