# Measures — what is observed, the share of the harm removed, and the report

> Status: normative · Created 2026-09-08 · Updated 2027-01-01

Every number the project reports is defined here: what the harness observes of a run, the number a run gives, the run a work is compared with, the share of the harm a condition removes, how the LLM is set against the rules, the measure of the reading, and what the report holds. It was written again on 2026-12-31 for the direction of Phase 14 (`_dev/docs/spec/jioh/task-14.11-the-harness.md`), none of the earlier document kept beside it; that document is at the tag `harness-before-14.11`. The measures were **fixed on 2026-12-31**, before any condition was run on the dataset; §11 states what fixing means.

The formats read are in `../data-contracts.md`: the workload file (§4), the schedule (§7), the daemon's record (§8), the trace (§9), the invocation and the store of answers (§11).

---

## 1. Vocabulary

- **File** — one workload file of the dataset. **Situation** — the application in front, or none, and the jobs: 2,809 of them, each built as two files, at two **levels**: `alone`, with nothing else open, and `open`, with every other application that has a state out of use open behind.
- **Shape** — whether an application is in front, and the labels of the jobs behind: one of eleven (`_dev/docs/spec/jioh/phase-14-the-pivot.md`, decision 7).
- **Work** — what a measure is taken of: the application in front, or a job. A **job** is one start — one action of the user or one run a mechanism starts — and holds the entries of that start, one after the other.
- **Label** — a job's: `waited for` or `can be put off` (`../workload/ground-truth-criteria.md`).
- **Scored work** — the application in front and a waited-for job. A job that can be put off is measured, reported and not scored.
- **Condition** — one of the seven (`../data-contracts.md` §11). **Setting** — a rule condition's knobs, or an LLM condition's model, effort, asking and delay. **Run** — one file under one condition at one setting.
- **Asking** — one whole run of a file under an LLM condition, every question of it asked under one number of the asking.
- **The file's end** — `meta.duration_us` (§4.5).

## 2. What is read

| What | From |
|---|---|
| which shape a file is, which application is in front and how it is driven, which jobs it holds, which tasks are one work | the dataset's index, `dataset/build.index.json`, written from the rule that composes the files (`dataset/tools/index.py`) |
| the file's length, its process table, its jobs' labels, the wakes and the programs' WAITs of the threads followed | the workload file |
| what happened | the trace |
| what a condition decided, and how | the schedule and the daemon's record |
| what an LLM answered | the store of answers, by the key the record names |

The harness reads what a file holds from the index and nowhere else: a workload file says nothing of its shape or of which tasks are one work. A test holds every built file to its record of the index. Between files a work is named by its application or its entries, never by a `pid`.

A thread belongs to the task whose id it carries: the id itself, or the id and a suffix after a point (`code.t057`, `chrome-tabs.2`, `build-terminal.j1.cc1`).

## 3. The works, and the kinds of measure

| Work | Kind of measure | Unit | A run's number |
|---|---|---|---|
| an application typed into — Writer, VS Code, Thunderbird, Chrome | the response to a keystroke | µs | the sum of its `input_latency` values (§4.1) |
| an application driven by the pointer — GIMP, Kdenlive | the response of a pointer-driven application | µs | the sum of its `app_latency` values (§4.2) |
| mpv playing a video | late video frames | a count | its late cycles (§4.3) |
| Chrome's video call | late audio cycles | a count | its late cycles (§4.3) |
| a job | the time to finish | µs | from its start to its end (§4.4) |

The five kinds are never joined: no sum, ratio or comparison is formed across two of them.

- The video call's work is the call and the Chrome it is opened in: one browser.
- The two entries of one start — an upgrade the user types and the module build it starts — are one job.
- Music playing behind, and every other application open behind, has no measure.

## 4. The measures

A run's values are taken from its trace in one pass. Of the file's threads only those whose lines start a service, and the cycle threads, are followed.

### 4.1 `input_latency` — the response to a keystroke

*From a keystroke to the start of its service.*

One value for each input wake event of the workload file on the application — a keystroke, at its recorded time. The keystroke wakes the application's **delivering thread**; its service starts on the **input-serving thread**, the thread of the application that waits on its own `input:` channel and has no keystroke of its own. Where no other thread does, the delivering thread serves its keystrokes itself.

The k-th keystroke is served by the input-serving thread's k-th `ready(cause = wake)` line on that channel, wakes queuing with depth. The value is the start of that service — the `run_start` after the line, or the line's own time where it falls inside the thread's occupancy or where no RUN lies before its next line — less the keystroke's time. A wait at any hop of the chain between the two threads lies inside the value.

A keystroke no line served inside the file is **censored**: its value runs from the keystroke to the thread's end or the file's, whichever is first, a lower bound, and the run's count of censored values is kept. A keystroke at or after the thread's end has no value.

### 4.2 `app_latency` — the response to an application's other outside events

*From an outside event to the start of its service.*

One value for each wake event of the workload file on an `app:` channel of the application: an event the measurement's own input caused — a pointer event, a driver's request — and a run of the input-serving thread whose recorded chain starts at a timer. The application's k-th such wake, in time order, is served by the k-th `ready(cause = wake)` line of the thread that waits on its own `app:` channel; the value and its censoring are §4.1's.

For an application driven by the pointer, which has no keystroke, these values are its response: the interaction latency of a task with no keystroke stream. In the compiled file a pointer event and a run the thread's own timer woke are on one channel and are not told apart. For an application typed into they are reported and not scored (§7.4).

### 4.3 A cycle — a video frame, an audio cycle

*Whether a cycle completed before the next one started.*

A **cycle** of an application that plays is one turn of its reference thread: for mpv the video output thread, one frame, about 33 ms; for Chrome's video call the audio service's worker thread, 10 ms. The cycle is what the library carries of each; for the call it is not a video frame. The file holds each cycle's start as a wake on the thread's `cycle:` channel, at its recorded time.

Cycle k starts at the k-th such wake and is due at the (k+1)-th. It completes when the thread reaches its (k+1)-th `cycle:` WAIT, its own work of the cycle done: at the time it blocked there, or at once where the next cycle's wake was already held. A cycle is **late** when it has not completed by the next cycle's start. A cycle that has not completed inside the file is late, and is counted as **unfinished** as well. The file's last cycle, with no next start, is not counted.

The deadline comes from the recording alone: no period of a display enters it.

What a late cycle is not (stated 2027-01-01): a frame dropped or a gap heard. mpv by default drops a frame that is late on its video output — it "still decodes and filters all frames, but doesn't render them" (`mpv`, `../references.md`) — where the simulation replays the recorded work of every cycle, a late one included. And the library's entries for the three that play state that an audio server buffers ahead of the device, "so a late cycle is not by itself an audible gap or a dropped frame" (`dataset/archetypes.yaml`, the scopes of `video-player`, `audio-player` and `video-call`).

### 4.4 A job's time to finish

*From the start of the job's first process to that process's end.*

A job's first process is the `pid` of the `ground_truth` record of its first entry; the records of its other entries are below it in the process table. Its start is that process's `t_arrive`. Its end is the process's `process_end` line of the trace, which the simulator writes when the process, the children it started mid-run and every listed process below it have ended (`../data-contracts.md` §9). The harness works out no end of a process from `task_end` lines.

A run in which a job has no `process_end` line is refused by a guard (§9) and gives no value: every job ends inside its file under every condition (`_dev/docs/spec/jioh/task-14.9-the-eleven-shapes.md`, decision 9). A job that can be put off is measured the same way.

One job's first process is there before the job is started (stated 2027-01-01): a backup the user starts from Déjà Dup's window, `backup-now`, whose first process, `deja-dup --gapplication-service`, arrives with the window at 0 s and whose work arrives when the button is pressed, at 60 s or later. Its time to finish holds the stretch before the press. The stretch is the same in every run of the file and in the solo run, so the harm and the amount removed are not moved; the time reported is longer by it.

### 4.5 A run's number, over the whole file

A run's number for a work is taken over the whole file, `[0, meta.duration_us]`: the sum of every keystroke's or every outside event's value, the count of late cycles, the job's time. The inputs and the cycles are fixed in the file at their times, so they are the same under every run of it; a file's runs are scored only where each holds the same number of observations of a work.

An input or a cycle in a stretch with no job running enters a run's number like any other. Under the Linux default and in the solo run (§5) it has about the same value, so it adds about nothing to the harm.

The sum is taken first and a ratio after, the form `fleming-cacm86` (rule 3) and `hoefler-sc15` (rule 4) give for a summary over raw results (`../references.md`). That a response is summed, and not read at a percentile, is design: a percentile of the whole file moves with the length of the stretches with no job running, a length the dataset sets.

### 4.6 The distribution, reported and not scored

Of a run's `input_latency` and `app_latency` values, and of the times its cycles took: the count, the sum, the count censored, the 50th, 95th and 99th percentiles and the greatest. A percentile is by nearest rank: the least value with at least p per cent of the values at or below it.

No time after which a response counts as slow is set, and no share of inputs over one is reported. What is measured is the wait from an input to the start of its service; what a user sees adds the application's own work, the compositor and the display, which the files and the simulator do not hold.

## 5. The solo run

The measure of a work running alone is taken from a **solo run**: the simulator run under the Linux default on a view of the file that holds that work alone.

- **What the view holds.** The arrive events of the work's threads and the wake events sent to them, each in the bytes the file holds it in, and the rest of the file as it is — the process table whole, so every `pid` stands for the process it stands for in the file. Everything else's threads are out: the other work, the applications open behind, and the application a job was started in.
- **The work's own threads are as the file compiles them.** VS Code in a file whose build prints in its built-in terminal replays that recording in its solo run as well.
- **A thread kept that wakes a thread left out** would wait for ever; a file in which a work does so is refused.
- **One solo run a situation.** A work's threads and wakes are the same in the two files of a situation, so the solo run is made from the file with nothing else open and both levels take their values from it.
- **A work that is all its file holds** — an application alone with nothing else open — has the file itself as its view: its solo run is the file's own Linux default run, and its harm is exactly zero.

Every process a condition can give a value to is thereby inside the harm.

Reading a program's shared run against its own run alone has precedent — `snavely-asplos00` divides each job's rate by "its natural offer rate if run alone", and `mutlu-micro07` reads a thread's slowdown against its stall time "when running alone in the same memory system using the FR-FCFS policy", its baseline scheduler, as the solo run here is under the Linux default. Both form a ratio of the two runs; the harm here is their difference. Deriving the run alone from the same file is design.

## 6. The runs of a file

| Condition | Runs |
|---|---|
| the Linux default | 1 |
| a solo run of each scored work (§5) | 1 a work, shared by the two levels |
| the whole-app focus rule | 4, its settings (`../daemon/combined-rule.md` §9) |
| the CachyOS catalogue | 1 |
| the combined rule | 150, its settings; 27 if they are cut (`../daemon/combined-rule.md` §7) |
| the ground truth | 1 |
| an LLM condition, `llm_two_answers` and `llm_nice` | one for each asking and each of two delays |

- **A condition written in one step** is the daemon once and the simulator once. **An LLM condition** is a loop: the daemon's step and the simulator take turns until a record says `complete` (`../data-contracts.md` §5, rule 7, and §11).
- **The two delays.** An LLM condition is run with each answer applied after the time it took, and with every answer applied at once (`--latency-us 0`). The run at the time taken is the one compared with the rules. The run at zero is what the reading alone gives, under the rules' own condition of an answer with no delay; the difference of the two is what the seconds cost.
- **The askings.** How many times a file is asked in the main experiment is fixed in sub-task 14.13, before the main experiment, from the end check's ten askings; ten is design, the count `atil-eval4nlp25` ran each of its conditions. It enters here when it is fixed.
- **Two runs whose schedules hold the same entries** under the same run settings are one run of the simulator: the same workload and the same schedule give the same trace (`../data-contracts.md` §9).

## 7. The share of the harm removed

### 7.1 The harm, the amount removed, the share

For a scored work of a file, with D its number under the Linux default, S its number in the solo run and C its number under a condition:

```
harm    = D − S
removed = D − C
share   = removed / harm
```

Every value is reported in its own unit — D, S, C, the harm and the amount removed — for every file and every scored work. The share stands beside them **as computed**: below zero where a condition did worse than the Linux default, above one where it did better than the solo run, never cut. **Where the harm is exactly zero no share is formed**, and the condition is read by the amount removed, its difference from the Linux default; an application alone with nothing else open is such a file.

No floor is set under the harm: no source read derives one. `hoefler-sc15`: "one should never report ratios without absolute values." A share over a small harm is not read by itself — "if the denominator is noisy and 'too close' to zero the estimate for the ratio goes astray" (`franz-arxiv07`, p. 4) — and the shares are not filtered by a criterion: of a ratio reported only where its confidence interval is bounded, the same guide says the confidence level in effect "can, however, be arbitrarily low" (p. 9). Carrying that warning to shares that have no interval is ours.

### 7.2 A rule condition's value: the setting each work did best at

For each scored work of a file, a rule condition with settings — the whole-app focus rule, the combined rule — has the value of **the setting at which that work's number is lowest**. No two works are joined into one number. The values of two works of one file may come from two settings: a rule condition's value is an upper bound that no one setting need reach.

### 7.3 The LLM against each other condition

Each run of an LLM condition is set, work by work, against the Linux default and against each other condition's value: **better** where its number is lower, **equal**, or **worse**. The comparison is of the numbers themselves and needs no harm. The LLM is compared with each rule condition by itself; the report does not claim the combined rule is the strongest in every situation.

Beside it, reported and not scored: for each run of an LLM condition and each rule with settings, whether **any one setting** is at least as good as the run on every scored work of the file and better on one.

### 7.4 A value not scored

A job that can be put off — its time to finish — and an application typed into — its `app_latency` — are measured and reported, and enter no harm and no share. Under a rule condition with settings such a value is given at the setting each scored work of the file did best at, and as its least and greatest over all the settings. In a file with no scored work — only jobs that can be put off, and none in front — it is given as the least and greatest alone.

### 7.5 The askings

Every run of a situation is reported; no run is left out. Per work, condition and delay, the least, the median and the greatest of its askings are given, with their mean. The comparison with a rule is made run by run. Where situations are summed (§10), a situation enters at the mean of its askings. Entering at the mean is design; with the same number of askings a situation it is the mean over all the runs. No interval is formed over the askings: `hoefler-sc15`'s rule 5, "For nondeterministic data, report confidence intervals of the measurement", is not followed for them, and a difference between two conditions is read beside the least and the greatest of each (stated 2027-01-01).

## 8. The reading

The measure of the reading sets an LLM's answers against the labels. It is reported, and enters no harm and no share. The one-line reading an answer carries is not graded.

- **The unit** is an answer that could be read and a labelled work of the snapshot it was asked on. An answer that was not applied — it came late, or the answer to a later question had been applied — is counted: the reading is the answer, not its effect. An answer is read as the daemon's check leaves it (`../daemon/llm-conditions.md` §6).
- **A work's processes.** A job is its first process and the listed processes below it, the processes the ground-truth condition acts on; the application in front is the processes of its threads. In both, those that carry a thread.
- **A process's default** is the value it would have had the daemon done nothing: what its program sets on itself, else what its nearest ancestor that set one carries, else nice 0 and the normal policy.
- **The side.** Against its default each process is lowered, left or raised by the answer: under `llm_nice` by its nice value, under `llm_two_answers` lowered where the answer names it and its default policy is not already `idle`. A work whose processes are all lowered is **lowered**; all raised, **raised**; all left, **left**; some lowered and some not, **lowered in part**, counted apart.
- **The order.** Where the snapshot holds a job that can be put off and work that is waited for — a waited-for job or the application in front — the answer is read for whether **every process of every job that can be put off stands below every process of every waited-for work**: the `idle` policy below any nice value, a greater nice value below a lesser.

Reported: by label, the count of works lowered, left, raised and lowered in part; the count of answers that held work of both kinds, and of those in which the order held; and how many processes with no label the answers moved. The two are not joined into one accuracy. A process with no label is not judged.

The answers are counted in the runs at the time taken.

**The reading of the rule conditions — added 2027-01-01, exploratory** (§11; `_dev/docs/spec/jioh/task-14.12-the-docs.md`, decision 6). The sides and the order above are read of the whole-app focus rule, the CachyOS catalogue and the combined rule as well, from their schedules: the unit is a query point of the condition's record and a labelled work of the snapshot at it, and a process's value is the one in force after the entry of that instant, set against its default. For a rule with settings the reading is given at each setting. It is reported in the tables of the reading, per shape, level and condition, and enters no harm and no share. It was added after the measures were fixed and is marked exploratory in the paper.

## 9. The guards, and what a run keeps

A **guard** refuses a run; its values are not kept.

| Guard | What refuses |
|---|---|
| determinism | a program started twice on one command line wrote different bytes (`../data-contracts.md` §11) |
| the stimulus | more service lines than the file has wakes for; a `ready(cause = wake)` line past the last WAIT of a followed thread's program; a service before its wake; a cycle completed before its start; more cycle WAITs completed than cycle wakes; a `wake_drop` line that names no timer wake of the file, or with no timer wake held |
| a job's end | a job with no `process_end` line |
| the simulator | a trace whose header names another simulator than the machine's configuration; a line that is not of the trace's format |
| the work | a work with no wake of its kind in the file; an application whose keystrokes, or whose `app:` wakes, fall on more than one of its tasks; one that plays with other than one cycle thread; an application whose `app:` wakes no thread waits for on its own channel |
| the loop | an LLM run in which no record says `complete` |
| the observations | a work with another number of observations under one run of a file than under another |

**What a run keeps:** its schedule and the daemon's record; the hash of its trace; the values of its measures; for an LLM run, what its record says (§10) and the reading of each of its answers. The store of answers is a file outside git and is not deleted. The trace, the solo views and a workload file the runner wrote are deleted once the values are taken: each is made again, the trace to its hash. A file whose values are kept under the same programs and the same plan is not run again.

Within one number of the asking a question is asked once, runs in parallel included.

## 10. The report

Per situation and per shape; no number is formed over shapes (`_dev/docs/spec/jioh/phase-14-the-pivot.md`, decision 8).

| Table | Holds |
|---|---|
| `situations` | for each work of each file under each condition: D, S, the harm, C, the amount removed and the share (§7.1); a rule condition at the setting that work did best at (§7.2); an LLM condition once a run; a value not scored as §7.4 has it |
| `distributions` | §4.6, for each run and each solo run |
| `askings` | §7.5, for each scored work of each file under each LLM condition and delay: the least, the median, the greatest and the mean of its askings |
| `comparisons` | §7.3, each run of an LLM condition against each other condition's value |
| `dominance` | §7.3, whether one setting matches a run on every scored work |
| `shapes`, `by_application`, `by_job` | a shape's numbers, below |
| `reading`, `reading_order`, `reading_unlabelled` | §8, per shape, level and condition: the works by label and side; the answers that held work of both kinds and those in which the order held; the answers, those that moved a process with no label, and the processes so moved |
| `record` | for each LLM run: the questions asked, the entries made, the answers that could not be read, the values brought into range, left out and named twice, the least, median and greatest time an answer took (`../data-contracts.md` §8), and the elements that fell on an ended process (the trace's `config_applied` lines) |

**A shape's number.** For a shape and a level, per kind of measure and per condition:

```
ratio = Σ removed / Σ harm        over the situations of the shape
```

and always beside it the count of the situations, the count of those whose harm is zero, the two sums, the least, the quartiles and the greatest of the amount removed over the situations, and in how many runs the LLM was better than, equal to and worse than each other condition.

- A sum is formed within one kind of measure and one level.
- The two levels are reported apart.
- No sum is formed over shapes.

The same is given by the application in front and by the job, a file of two jobs under each.

**What the numbers are of.** No interval, test or p-value is formed over situations. The claim is of the dataset's applications and jobs. The files that share one application or one job are not independent samples, and this is shown, not modelled: every shape's number is given by the application in front and by the job as well. The methods for samples crossed by two factors give no guarantee at eight and about thirteen levels: "Sometimes we are worried about multi-way clustering, but one or both of the ways has few clusters. Currently we are not aware of an ideal approach to deal with this problem" (`cameron-jhr15`, §VI.E.3); in a simulation at ten clusters by ten, a test at a nominal 5 % rejected a true null 12.6 % of the time (`cameron-jbes11`, its working paper of 2009).

A shape's ratio of sums describes the set the rule composes, every combination once, and no frequency on a desktop: the dataset does not state how often a combination occurs. It does not speak for an application or a job outside the set. `clark-jvlvb73` holds that giving each case's values is always justifiable and that a pooled number needs the statistics of a random factor to stand for each instance; the situations' own values are in `situations`, and the pooled number is not offered as standing for other applications.

## 11. What fixing means

Fixed on 2026-12-31:

- what is observed for each kind of work, and a run's number (§3, §4);
- the solo run (§5);
- the runs of a file and the two delays (§6);
- the harm, the amount removed and the share; a rule's value; the comparisons (§7);
- the reading (§8);
- what the report holds, and a shape's number (§10).

After that day a definition is not changed; what is added carries its date, and a sentence marked "stated" with a date states a limit of a measure and changes none. A fault in the program that computes a measure is entered in §13 with its date and its reason, and the runs it touches are made again. A measure added after that day is marked exploratory in the paper. The number of askings alone enters later (§6).

## 12. What the measures rest on in the trace

The simulator's behaviour the readings above take as given (`../data-contracts.md` §9; `../simulator/interpretation-contract.md`):

1. A thread that reaches a WAIT with a wake already held on that channel does not block: it writes its `ready(cause = wake)` line at once, a zero wait.
2. Wakes on one channel queue with depth: the k-th wake completes the k-th WAIT on it. A timer-channel wake that arrives while one is held is dropped, with a `wake_drop` line, and the WAIT compiled for it passes with no line.
3. A thread's `ready(cause = wake)` lines come in the order of its program's WAITs. A `WAIT_UNTIL` is a WAIT on the thread's event channel and a wake on it at its time.
4. A thread whose program's first instruction is a WAIT has no `ready(cause = arrive)` line.
5. A listed process's end is written as one `process_end` line, by the rule of `../data-contracts.md` §5, rule 5.
6. A thread still running at the file's end has a `run_start` with no `run_end`.

## 13. Corrections

None.

## 14. Changelog

- **2027-01-01** — sub-task 14.12 (`_dev/docs/spec/jioh/task-14.12-the-docs.md`, decisions 6 and 14). Added, exploratory: the reading read of the three rule conditions' schedules (§8). Stated, no definition changing: what a late cycle is not (§4.3); the first process of `backup-now` there before the job is started (§4.4); no interval over the askings (§7.5). §7.2's "the opponent" reworded to "a rule condition's value", the combined rule being a reference and not a condition the claim is against (`../research-claims.md`).
- **2026-12-31** — written again for Phase 14 (`_dev/docs/spec/jioh/task-14.11-the-harness.md`, decisions 1 to 24): the measures of the application in front, a video or a call, and a job; the solo run; the share of the harm removed; a rule's value by work; the reading; the report per situation and per shape. Removed with the old judging apparatus: the primitives no measure reads, the records, the aggregates, the share of headroom against an oracle, the floors, `T_interaction`, the cluster bootstrap. The earlier document and its changelog are at the tag `harness-before-14.11`.
