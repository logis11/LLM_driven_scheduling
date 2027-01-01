# Simulator Guide — what the EEVDF simulator must do
> Status: normative · Created 2026-08-28 · Updated 2027-01-01

The brief for 인경민, who makes the simulator. What is fixed for it is gathered here from the contracts and from four memos, each fact with the place that fixes it. The brief restates and never decides: where it and its source differ, the source stands, and the difference is a fault of the brief to be told to 인지오. What is 인경민's to decide, and what no contract decides, is in §8 and is marked open. The document was written again on 2027-01-01; the earlier one is at the tag `docs-before-14.12`.

The sources:

| Source | What it fixes |
|---|---|
| `../data-contracts.md` — below, *the data contracts* | how the parts are connected (§1), the workload file (§4), when a process has ended (§5, rule 5) and how the daemon learns of it (§5, rule 7), the schedule and the machine (§7), the trace (§9), the command line (§11), how a contract changes (§13), every change by its date (§14) |
| `interpretation-contract.md` — below, *the interpretation contract* | what each instruction and each channel of a program means (§3), how tasks begin and end (§5) |
| `../harness/metrics.md` §12 | what the measures take as given of the trace |
| `../memos/2026-12-19-the-pivots-contracts.md` | the process table and the schedule explained, with worked examples; the run's settings; the kernel |
| `../memos/2026-12-20-the-process-table-filled.md` | the process table with its values |
| `../memos/2026-12-29-the-line-for-an-ended-process.md` | the `process_end` line, with two worked examples; a start and an entry at one instant |
| `../memos/2026-12-31-the-files-end.md` | the file's end; how the harness's mock simulator read the contracts |

A later source stands over an earlier one; §7 lists where a memo has been overtaken.

## 1. What the simulator is

It plays one workload file out on one simulated CPU under one schedule of nice values and policies, and writes down what happened. Its output depends on those two files and on nothing else. It computes no statistics, and it neither knows nor cares whether an LLM, a rule or nothing at all made the schedule: "that ignorance is what makes the conditions comparable" (the data contracts §7). The simulator and the daemon never talk to each other at run time; the harness's runner starts both (the data contracts §1).

**Why an inference takes no time on the simulated CPU.** On a user's machine an LLM that runs locally would take CPU of its own. The simulated machine holds the workload's threads and nothing of the daemon, and an answer enters a run as a delay alone: the daemon stamps the entry with the time at which the answer arrived. Every condition is compared on the same demand for the CPU. With the inference in the file, an LLM condition would carry work the others do not, and a difference between two conditions would be part the values given and part that work, with nothing to tell the two apart. The daemon is therefore never a task of the simulator. The limit this leaves is stated in the data contracts §7, **What an inference costs**.

**Why the simulator draws nothing at run time.** Every draw is made when the file is compiled, and the file holds plain numbers (the interpretation contract §1 and §2). Were a length drawn during the run, the draws would be made in the order the threads happen to run in. Another schedule gives another order, so the same thread would get another length, and two conditions would be given different work under one file's name. With nothing drawn, every condition meets the same work, and the same two inputs give the same trace to the byte (the data contracts §9).

## 2. How it is called

| Fact | Where fixed |
|---|---|
| `<simulator command> --workload <path> --schedule <path> --out-trace <path>`, absolute paths, one run each; the runner puts these flags after a configured command, whose own prefix is the simulator's business | the data contracts §11 |
| the trace is gzipped exactly when its path ends in `.gz` | the data contracts §11, **The mechanics** |
| exit code 0 means the trace was written; any other code is failure, and whatever is on disk counts as absent | the same |
| it writes the declared trace and no other file; standard output is ignored; standard error is kept in a log for people and never parsed | the same |
| the same arguments over the same input files give a byte-identical trace | the data contracts §9 and §11 |
| under the five conditions written in one step it is run once; under the two LLM conditions it is run again from the start at each step, under a schedule longer by at most one entry | the data contracts §5, rule 7, on how the daemon learns who has ended, and §11, **One step, or a loop** |
| the trace's first line names the simulator and its version in `sim`, and the harness refuses a trace whose `sim` is not the version its machine configuration names | the data contracts §9; the refusal is in `harness/tools/harness/runner.py`, `measure` |

## 3. The workload file it loads

The canonical file as the dataset writes it, one of 5,618, of the form of `dataset/schema/workload.schema.json`. The simulator has its own loader, which takes the run file's part and drops the rest as it reads.

| Fact | Where fixed |
|---|---|
| it takes the id and `duration_us` from `meta`, `processes`, and `events` | the data contracts §4, **Run file** |
| it drops `ground_truth`, `focus` and the rest of `meta` as it reads; the labels never reach it | the data contracts §1 and §4 |
| every time and every length is an integer of microseconds | the data contracts §4 |
| it reads no timeline and no library | the interpretation contract, opening |

### The process table

| Fact | Where fixed |
|---|---|
| one record per listed process, sorted by `pid`; the simulator reads `pid`, `ppid`, `nice`, `policy`, `t_arrive` and `t_depart`, and not the name or the command line | the data contracts §4, **The process table** and **Run file**; the order, the schema |
| `pid` is an integer, unique in the file; `ppid` names a listed process, and is `null` on the root alone | the data contracts §4 |
| `nice` and `policy` stand only where the process's own value differs from its parent's | the data contracts §4; the memo of 2026-12-20 §2 |
| `t_depart` stands only where the user closes the process | the data contracts §4 |
| every file lists the session's 103 processes, and those of its applications and jobs beside them | the data contracts §4, **Where the values come from** |
| a listed process may have no thread; it is held as a parent, for the values its children start with and for its own end | the data contracts §4 and §7, **Start**; the memo of 2026-12-20, TL;DR |
| no record of a task carries a scheduling value | the data contracts §4 |

### The events and the programs

| Fact | Where fixed |
|---|---|
| two kinds of event: `arrive`, a thread with its whole program, and `wake`, an outside wake at a pinned time | the data contracts §4; the interpretation contract §4 |
| an `arrive` names its process by `pid`; a thread of a child started mid-run names its nearest listed ancestor; an entry of a spawn table names none and follows the process of the task that spawns it | the data contracts §4 |
| a pinned time holds whatever the schedule does; every other time is an outcome of scheduling and is never pinned | the interpretation contract §2 |
| what `RUN`, `SLEEP`, `TIMER`, `WAIT`, `WAIT_UNTIL`, `WAKE`, `FORK`, `EXIT` and `LOOP` do | the interpretation contract §3 |
| a wake that finds its thread not waiting on the channel is held: on `input:`, `app:`, `cycle:` and `event:` every one, on `timer:` the first alone, a later one dropped with a `wake_drop` line | the interpretation contract §3, **The channels**; the data contracts §4 |
| a `WAKE` that names a channel ends a WAIT on that channel alone; a wake to a child not yet forked is held for it | the same |
| a task with a `depart` is removed at exactly that time; one without ends at its `EXIT` | the data contracts §4; the interpretation contract §5 |
| a spawn table is taken in order, at most `fork_cap` children alive at once; a `WAIT children:<id>` completes when every child has ended, at once where none is live | the same |

No file the rule gives holds a `TIMER` or a `LOOP`; both are in the schema and in the contract (the data contracts §4).

### The file's end

A run covers `[0, duration_us]`. A task with a `depart` leaves at it, nothing is written after the end, and a schedule's entry at or after the end is ignored with no line. The latest arrival, depart or wake of a file is not its end: `none--train-terminal--alone` is 1,454 s long, and its latest pinned time is 60 s, the instant its one job starts (the data contracts §4, **The file's end**; the memo of 2026-12-31 §1). Nor is a job's start always the last pinned time where no application is open: the threads of snapd's refresh and of the backup a button starts wait for recorded times after it, in `WAIT_UNTIL`s.

### Facts of the files that bear on the inside

These are read from the dataset and oblige nothing.

- A file is one line of JSON with its keys sorted, so it reads `events`, `focus`, `ground_truth`, `meta`, `processes`: the process table and the file's length come after all the events (`dataset/tools/wlc/compiler.py`, `canonical_chunks`).
- The smallest file is 13,161 bytes, `none--train-terminal--alone`; the largest 3,329,591,811, `chrome-call--transcode-terminal--archive-terminal--open`; half are over 166 MB; together they are 1.86 TB. The lengths run from 74 s to 22,840 s (`dataset/build.manifest.json`, `demand`).
- A file with the kernel build holds a spawn table of 17,448 entries under a `fork_cap` of 48.

## 4. The machine, the kernel and the two settings

| Fact | Where fixed |
|---|---|
| one CPU | the data contracts §7, **The machine**; the interpretation contract §1 |
| no grouping: autogrouping off and no CPU divided by cgroup; every thread competes directly with every other, each with its own weight | the data contracts §7, **The machine** |
| the scheduler is EEVDF, as mainline Linux v7.0 has it, the tag `v7.0`; Ubuntu's changes to the wake-up pick are not followed | the data contracts §7, **The kernel**; the memo of 2026-12-19 §7, 3) |
| a `normal` thread's weight is the kernel's `sched_prio_to_weight` for its nice value, the table as written there; nothing is converted by the daemon | the data contracts §7, **Weights**, which holds the forty values |
| an `idle` thread has the weight 3, stands in the same queue as the others, is preempted when a `normal` thread wakes and preempts none when it wakes itself | the same; the memo of 2026-12-19 §4, 6) |
| `base_slice_us`, 700, is EEVDF's base slice; `context_switch_us`, 2, is the lane time one context switch costs, the switch itself and not the cache it disturbs; both are read from the schedule, required, with no default | the data contracts §7, **The run's settings** |

## 5. The schedule, and what is done with each entry

```jsonc
{ "workload_id": "…", "condition": "…",
  "base_slice_us": 700, "context_switch_us": 2,
  "schedule": [ { "t_us": 2450000, "set": [ { "pid": 3100, "nice": 10 }, { "pid": 2000, "nice": -5 } ] },
                { "t_us": 61300000, "set": [ { "pid": 3100, "policy": "idle" } ] } ] }
```

Every rule of this table is fixed in the data contracts §7, under the words in bold.

| Fact | Where in §7 |
|---|---|
| a listed process has one nice value, -20 to 19, and one policy, `normal` or `idle`, and every thread of it carries both | **Values** |
| a process starts with the values of its record; a field the record lacks it takes from its parent as the parent stands at that instant; the root, where its record has none, is nice 0 and `normal`. The simulator does this, for processes with no thread as well, and the schedule never carries a starting value | **Start** |
| a child started mid-run has the values of its nearest listed ancestor at its start and at every instant after, so an entry on the ancestor changes the children already running | **A child started mid-run** |
| at `t_us` each element changes the fields it gives; a field it does not give, and a process it does not name, stay. Under `idle` the nice value is kept and has no effect. An entry may return a process from `idle` to `normal` | **An entry** |
| an element naming a process that has ended is ignored, and its `pid` goes in `ignored`. Under the conditions written in one step this is an ordinary case | **An entry**; the memo of 2026-12-29 §4 |
| entries apply in list order; where two of one time name one process, the later stands | **Order** |
| a process that starts at an entry's `t_us` has started, with its starting values, when the entry applies, and the entry is not refused for naming it | **Order**; the memo of 2026-12-29 §5 |
| an entry at or after `duration_us` is ignored with no line, and no other entry is | **The file's end** |
| a schedule with no entry is a whole schedule: the Linux default's | **Order** |
| `t_us` is when the values take effect; of questions and answers the simulator knows nothing | **Time** |
| the whole file is refused, nothing repaired and nothing skipped, where an element names a `pid` not in the process table or a process not started at the entry's time, or carries a value out of range; where an entry or an element is wrong in form; or where either setting is missing | **Refusal** |
| the trace up to an instant depends only on the entries at or before that instant | **Causality** |

Causality is what the turns of the daemon and the simulator rest on: each step runs the file again from its start, and what was read of the earlier part must come out again (the data contracts §5, rule 7, on how the daemon learns who has ended; the memo of 2026-12-19 §5).

## 6. The trace, line by line

JSON lines, ordered by `t`, ties by a rule of the simulator's own that is deterministic (the data contracts §9). The first line is the header; then nine event types and nothing else that is read. An event whose name begins with `x_` is the simulator's own, passed over by every reader.

| Line | Its fields | When | Where fixed |
|---|---|---|---|
| `meta` | `workload_id`, `condition`, `sim`, `schedule_entries`, `base_slice_us`, `context_switch_us` | the first line | the data contracts §9; §7, **The record** |
| `task_arrive` | `t`, `task`; `source`: `file` or `spawn`; `parent` with `spawn` | a thread arrives or a child is forked | §9 |
| `task_end` | `t`, `task`; `reason`: `exit` or `depart` | a thread or a child ends | §9 |
| `process_end` | `t`, `pid` | a listed process has ended (below) | §9, **A process's end** |
| `ready` | `t`, `task`; `cause`: `arrive`, `wake`, `sleep_end`, `timer_tick` or `fork_slot` | a task becomes runnable | §9 |
| `run_start` | `t`, `task` | a task takes the lane | §9 |
| `run_end` | `t`, `task`; `reason`: `block`, `preempt`, `exit` or `depart`; `blocked_on` with `block`: `wait`, `sleep`, `timer` or `fork_slot` | it gives the lane up | §9 |
| `deadline` | `t`, `task`, `due`, `met`, `slack_us` | one per job of a `TIMER` task, a skipped tick's with `met` false; no measure reads it | §9, its second closing rule |
| `config_applied` | `t`, `index`, the entry's place in `schedule`; `ignored`, a list of `pid`, empty where none | an entry has taken effect | §7, **The record** |
| `wake_drop` | `t`, `task`, `channel` | a timer wake is dropped, at its own time | §9; the interpretation contract §3 |

`task` is the string id of the thread or the child; `pid` is the process table's.

**When a listed process has ended** (the data contracts §5, rule 5, and §9, **A process's end**; the memo of 2026-12-29 §3):

| The process | Its line |
|---|---|
| ends on its own | at the latest of three: the end of its last thread, of the last child it started mid-run, and of the last listed process below it |
| is closed by the user | at its `t_depart` |
| has no thread and is there from the file's start | none before its `t_depart` |
| lasts to the file's end | none |

The line comes after the `task_end` that brought it about. Where several processes end at one instant, a process's line comes before its parent's. The daemon reads these lines alone, and the harness takes a job's time to finish from that of its first process.

**What the measures take as given** is `../harness/metrics.md` §12, six items: a wait on a wake already held writes its `ready(wake)` line at once; wakes on a channel queue with depth, the `timer:` channel's second dropped; a thread's `ready(wake)` lines come in the order of its program's waits; a thread whose first instruction is a WAIT has no `ready(arrive)` line; the end of a process is its `process_end` line; a thread still running at the file's end has a `run_start` with no `run_end`. The memo of 2026-12-31 §3 gives the last as the mock simulator's reading and asks to be told where the simulator reads it otherwise; the measures rest on it. The third item there calls the channel of a `WAIT_UNTIL` the thread's event channel, where the interpretation contract §3 gives it one that nothing else names; the lines are the same either way.

## 7. Where a memo has been overtaken

The memos stay as they were sent. These of their sentences are replaced by a later source.

| The memo | It says | What stands |
|---|---|---|
| 2026-12-19 §2 | `nice` and `policy` are written only where the program set them on itself | they are written where they differ from the parent's (the memo of 2026-12-20 §2; the data contracts §4) |
| 2026-12-19 §8 | a process has ended when it and its children started mid-run have | the listed processes below it as well (the memo of 2026-12-29 §3; the data contracts §5, rule 5) |
| 2026-12-19 §8 | three things are not known, on which the contract could change | all three were closed on 2026-12-20 and the contract stands (`_dev/docs/spec/jioh/task-14.5-to-14.8-the-datasets-material.md`, decision 20) |
| 2026-12-20, TL;DR | every process of the session is there from the file's start | one that is a job's first process starts with the job: Tracker's miner in a file with the index, `snapd` in a file with the snap refresh (the data contracts §4, **The session**). It takes its starting values then, and an entry that names it earlier is refused |
| 2026-12-31 §1 | where no application is in front, the job starts at 60 s and no time is pinned after it | true of `none--train-terminal--alone`, the memo's example, and not of every such file (§3, **The file's end**) |
| 2026-12-20 §2 | the core set is 39 files | the dataset is 5,618 files since 2026-12-27 (the data contracts §4, and its changelog, §14) |

## 8. What is open

### 8.1 인경민's to decide

- **The inside of the simulator.** Its structure, its data structures, its build, its tests. The contracts fix what goes in and what comes out.
- **Which of Linux v7.0's EEVDF mechanisms it models.** "Which of v7.0's EEVDF mechanisms the simulator models is 인경민's to state, and one it does not model is stated as a limit" (the data contracts §7, **The kernel**). With it goes where a thread that arrives, wakes or is forked is placed in virtual time.

### 8.2 The asks of the four memos, still open

| Memo | What is asked |
|---|---|
| 2026-12-19 §7 | say which mechanisms of v7.0's EEVDF are not modelled; `sched_delayed` and `PREEMPT_SHORT` are named as examples of ones v6.8 did not have |
| 2026-12-19 §4, 6) | the test of the `idle` policy, `simulator/tests/test_idle_class.py`, changed with the policy |
| 2026-12-20, TL;DR | say when the simulator reads the process table's form |
| 2026-12-29 §7 | write the `process_end` line; apply a start before an entry of the same instant; say where the rule of an ended process is awkward to judge |
| 2026-12-31 §1 | take the file's end from `duration_us` |
| 2026-12-31 §2 | bring in, with EEVDF, what was told before: the process table, the schedule of nice values, the `process_end` and `config_applied` lines, the two settings in the trace's first line |
| 2026-12-31 §5 | `harness/boot-defaults/`, kept for the simulator's tests, cleared away when the simulator takes the new schedule |
| 2026-12-31 §3 | say where the simulator reads the contracts otherwise than the mock did |

### 8.3 What the contracts do not decide

The harness's tests run on a mock simulator, `harness/tools/tests/mocks/`, which had to read each of these one way. Its reading is given so that a difference can be seen and told. **It is a reading and not a rule**, and its scheduling is not EEVDF: it shares the lane by weight, and no value of it is a result. Where the simulator reads a point otherwise, 인지오 is told and the contract's sentence is corrected (the memo of 2026-12-31 §3).

| Open point | The mock's reading |
|---|---|
| **A process whose `t_depart` is the file's end.** The memo of 2026-12-31 §3: §9 of the data contracts says both that a process the user closes has a line at its `t_depart`, and that a process that lasts to the file's end has none. Every application of the files built is such a process. The daemon reads no time at or after the end | it writes the line, at `duration_us` |
| **The order within one instant**, beyond what is fixed: a start before an entry, a `process_end` after its `task_end` and before its parent's | the processes that start, the departs, the end of a RUN or a slice, the sleeps and timed waits that are over, the arrivals and wakes in file order, the `process_end` lines; then the entries; then the lane. So a process that ends at an entry's time is in its `ignored`, and the `config_applied` line follows the instant's other lines but those by which the lane is then given |
| **What a change of values does to a thread that is running or waiting.** §7 of the data contracts says that the values become those given | in force at once, the time already run counted at the old weight. An entry that makes the holder `idle`, or a waiting thread `normal`, is treated as a `normal` thread's wake is |
| **Who pays for a context switch, and when.** §7 of the data contracts has it "charged as the simulator charges it today", and that sentence is of 2026-12-19, when the simulator did not model EEVDF | the thread that takes the lane pays, before its work, when it is not the last that held it; the time counts in its virtual runtime and not in its RUN or its slice |
| **A process with no thread that starts partway through the file, with nothing below it that ends** | no line: no `task_end` brings its end about. The harness's solo run makes such processes, since its view of a file keeps one work's threads and the whole process table (`../harness/metrics.md` §5) |
| **A schedule for another `workload_id`; entries out of time order.** Neither is in §7's list of refusals, which has "wrong in form" | both refused |
| **One process named twice in one entry's `set`** | the elements apply in order, so the later stands |
| **A depart in the middle of a RUN** | what is left of the RUN is dropped; a thread that holds the lane writes `run_end` with `depart`, and every one `task_end` with `depart` |
| **Instructions that take no CPU**: those before a program's first RUN, and a wake whose wait is followed by another wait with no RUN between, which the files hold | worked at the instant, without the lane: a `ready` line for the wait, and no `run_start` |
| **A wait met inside an occupancy, its wake already held** | the `ready` line stands inside the occupancy, which goes on into the next RUN. The measures admit this and the row above (`../harness/metrics.md` §4.1) |
| **The end of a slice where the same thread is to go on** | it keeps the lane, with no line |
| **The fork slot**: two children that end at one instant, or a child that ends as its parent reaches the FORK; and whether a FORK that finds a slot writes a `ready` line | each end is worked in turn and frees its slot as it is worked, the waiting FORK being taken again there; every FORK that starts a child writes `ready` with `fork_slot`, one that did not wait as well |
| **The words for a wait on `children:<id>`** | `blocked_on` is `wait` and the `cause` is `wake` |

## 9. What comes after it runs

The end check runs three situations of each of the eleven shapes, both files of each, under all seven conditions: sub-task 14.13 on the harness's mock simulator, for what does not rest on the simulator's values, and sub-task 14.14 on the simulator, on the same files. Sub-task 14.15 sets the simulator beside real Linux on the same situations, the real machine with autogrouping off and no CPU divided by cgroup, and there Ubuntu's changes to v7.0 are read (`_dev/TODO.md`, 인지오's Phase 14). A contract that turns out wrong or reads two ways on the way is put to 인지오 and corrected by the freeze rule (the data contracts §13).
