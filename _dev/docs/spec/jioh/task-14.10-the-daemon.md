# 14.10 — The daemon

Sub-task 14.10 of 인지오's Phase 14 (`_dev/docs/spec/jioh/phase-14-the-pivot.md`, decisions 2, 3 and 10), decided on 2026-12-29: the daemon rebuilt on the three contracts frozen on 2026-12-19 — the new input, the nice values as output, the seven conditions — with what sub-tasks 14.2, 14.4 and 14.9 handed to it settled.

Sources read for these decisions, on 2026-12-29: `docs/data-contracts.md`, its sections on the process table, the process list, the schedule, the recognition log, the trace and the invocation; `docs/daemon/combined-rule.md`; `daemon/daemon.py` as it stands on `main`; the record of the model tests of 2026-12-17, `_dev/research/jioh/decision-model-tests/` and `_dev/research/jioh/llm-priority-tests/`, with the answer times in `answers-claude-nice.jsonl`; four situations built from the dataset, `none--train-terminal--alone`, `code--alone`, `chrome--open` and `none--upgrade--alone`, their process tables read by script; ananicy-cpp at tag `v1.2.0` (commit `cf5ac2eb`) and the CachyOS catalogue at commit `03ef03fb`, cloned and read.

## Scope

- The daemon's part in the loop of asking, running the simulator and reading which processes have ended (decisions 1, 6, 7 and 16).
- What the LLM is sent, the form of its answer, and what an answer may change (decisions 2, 3, 8, 9 and 10).
- The time an answer takes and which answer is applied (decisions 4 and 5).
- The check on an answer and the record the daemon leaves (decisions 11 and 12).
- The conditions that are not the LLM: the CachyOS catalogue, the ground truth, the two rules (decisions 13, 14 and 15).
- The existing daemon, and the models the daemon can call (decisions 17 and 18).
- What closes 14.10 and what it hands on (decision 19).

Out of scope: the runner that drives the loop, the delays and the number of repeats that are run, the measures and the report (sub-task 14.11); the guides and the wording of the limits (sub-task 14.12); a run joined to the simulator, and whether every file and every setting can be run (sub-task 14.13); the choice of the model or models of the main experiment (outside Phase 14).

## Locked decisions

### 1. The daemon does one step

One invocation of the daemon is one step: it takes the workload file, the schedule written so far and the trace of the run under that schedule, handles the query points the trace still holds for, and writes the longer schedule, the record, and whether it has finished. It does not start the simulator. The runner of sub-task 14.11 alternates the two. What crosses between the programs stays the command line, the files it names and the exit code.

### 2. An answer names only the processes it moves

The LLM answers with the processes it moves away from the default, and a one-line reading of the situation before them. A process an answer does not name is at its default: the value it would have had the daemon done nothing — the value its program sets on itself, else the value the nearest ancestor that set one carries, else nice 0 and the normal policy. Each answer is a whole assignment and rests on no earlier answer: a process an earlier answer moved and this one does not name is returned to its default.

A snapshot holds 106 to about 160 listed processes — 106, 118 and 154 in the three situations built — where the trees of the model tests of 2026-12-17 held 16. The combined rule leaves a process no clause decides at the default, and ananicy-cpp writes only the processes a rule matches (`docs/references.md`, `ananicy`).

### 3. One tool for each LLM condition

The nice-value condition writes nice values and never a policy. The two-answer condition writes policies and never a nice value: a process answered as one that can give way is put in `SCHED_IDLE`, and a process the daemon itself put there is returned to the normal policy when a later answer does not name it. Either condition may name any listed process, one whose program set its own values among them. Neither returns a process that put itself in `SCHED_IDLE` to the normal policy.

Setting a nice value leaves the policy as it is, and under `SCHED_IDLE` the nice value has no effect (`docs/data-contracts.md`, the schedule; `sched(7)`). In the dataset six processes of the session set their own values — `systemd-journald` at nice -1, `rtkit-daemon` at 1, `pipewire`, `wireplumber` and `pipewire-pulse` at -11, `tracker-miner-fs-3` at 19 under `SCHED_IDLE`. Two jobs run under a `SCHED_IDLE` of their own: Tracker's index, and Déjà Dup's scheduled backup, which its monitor starts as `chrt --idle 0 ionice -c3 deja-dup --backup --auto` (`dataset/lists.yaml`). Both are jobs that can be put off in every file; the backup the user asks for, "Back Up Now", carries no value of its own.

*Corrected 2026-12-29, the day it was written: the sentence first named Tracker's miner as the one process that puts itself in `SCHED_IDLE`, read from the session's processes alone. `none--train-terminal--backup--alone` and `gimp--package-lists--backup-now--alone`, built and read, show the scheduled backup's `policy: idle` and none on "Back Up Now".*

### 4. Every answer is applied when it arrives

A question goes out at each query point, at once, whether or not an earlier answer has arrived. An answer takes effect at the time it arrives. An answer that arrives after the answer to a later question has been applied is not applied. An answer changes only the processes of the snapshot it was asked on; a process started since keeps the values it started with.

This is design. No shipped tool read answers with a delay.

### 5. The time an answer took

The time an answer took is measured at the call and kept with the answer in the response store; a run that reads the store writes the same schedule. An option replaces the measured time with a given one, zero among them, the answers the same. The rules' answers take effect at the query point, as `docs/daemon/combined-rule.md` fixes.

### 6. The simulator writes when a listed process has ended

The trace gains one line for a listed process that has ended, carrying the time and the process's `pid`. The daemon reads who has ended from those lines alone, and its view of the workload file stays the process table and the focus intervals. The trace contract is amended by 인지오, whose it is to decide (`_dev/docs/spec/jioh/task-14.2-the-contracts.md`, decision 19 as amended), and 인경민 is told by a memo.

### 7. A listed process with no thread ends with the processes below it

A listed process that has no thread and no `t_depart`, and starts after the file's start, has ended when every listed process below it has ended. This is design. It adds to the process list's rule on when a process has ended, which speaks only of a process's last thread and last child started mid-run. In `none--upgrade--alone` the two shells of `apt.systemd.daily` above `unattended-upgrade` are such processes.

*Amended 2026-12-29, the day it was written, and its reason corrected 2026-12-30: the rule is wider. A listed process has not ended while a listed process below it has not — a parent waits for what it started — and the wrapper with no thread is one case of it. A listed process with no thread that is there from the file's start still has not ended before its `t_depart` or the file's end. The rule is a guard: by it a process's ancestors are in every snapshot it is in, whatever a file holds. In the dataset it moves the end of the processes with no thread alone. The reason first written here — that in the 1,346 files with a module build `apt upgrade`'s thread ends before the module build's, so that `apt` left the snapshot — was false: the upgrade's program ends `WAKE`, `WAIT`, `EXIT`, waiting for the module build, and its thread ends after it (`dataset/tools/tests/test_compose.py`, `test_the_two_parts_of_one_start_hand_off`). It came of a lint check that read the tree and not the programs. 인지오 kept the wider rule on 2026-12-30 with this known.*

### 8. What the LLM is told

The LLM is told how the machine divides the CPU and what the aim is: what the user is waiting for is not held up, and what nobody is waiting for gives way — the criteria's own meaning of a label, whether delaying the job now harms the user (`docs/workload/ground-truth-criteria.md`). It is not told how the criteria divide, by who started a run.

### 9. The wording is fixed before any condition is first run on the dataset

The system prompt, the form the snapshot is written in and the form of the answer are tried on material outside the dataset — the nine situations of the model tests of 2026-12-17, each set in the recorded session's processes — and fixed before any condition is first run on the dataset. Of the dataset only form is looked at before the fixing: whether an answer parses, the time it took, its tokens. The wording is not fitted to a model. A fault found afterwards in the program that makes the prompt is entered as a correction with its date and reason, and the runs it touches are made again.

### 10. The snapshot is written as an indented tree

The form starts from that of the second model test of 2026-12-17: one line per process — its `pid`, its name and its command line — a child indented under its parent, the values a program set on itself at the end of its line, the focus last. It carries what the process list carries. The form is settled as the wording is tried, and fixed with it (decision 9).

### 11. An answer with a fault

| The fault | What the daemon does |
|---|---|
| a nice value outside -20 to 19 | brings it to the end of the range |
| a value that is not an integer | leaves the element out |
| a `pid` not in the snapshot the question was asked on | leaves the element out |
| one `pid` named twice | the later stands |
| a process that has ended before the answer arrives | writes it; the simulator ignores it and records it |
| an answer that cannot be read whole — it does not parse, the model refused, it was cut off | writes no entry; the earlier values stay in force |
| no answer — the network, a rate limit, a server's fault | ends the run as failed; it is made again |

Each thing brought into range or left out is recorded. An answer that cannot be read is the model's result and is not asked again. An answer that names no process is no fault: every process is at its default.

### 12. The daemon's record

The record holds, per query point: its time, the number of listed processes and the focus, the place of the schedule entry the answer made or why it made none, the time the answer took and the delay applied, and each element brought into range or left out. For an LLM condition it holds the response store's key; the prompt, the answer as it came and the one-line reading are in the store. For a rule condition it holds, for each process given a value other than the default, the clause that decided it. No snapshot is held: it is made again from the workload file and the trace. A schedule entry carries no provenance. The record replaces the recognition log in `docs/data-contracts.md`.

### 13. The CachyOS catalogue condition

The condition does what ananicy-cpp's code does at `v1.2.0` with the catalogue at `03ef03fb`. It writes only a process a rule matches. It writes over the values a program set on itself. Of a rule it writes the fields the rule carries: a type with a nice value alone leaves the policy as it is. It writes when a process starts, and reads no focus. Its values take effect at the query point, with no delay.

### 14. The ground-truth condition

The first process of each job labelled as one that can be put off, and the listed processes below it, are put in `SCHED_IDLE` at the query point of their start, with no delay. The condition raises nothing, and is written as what knowing the labels alone gives. It is the one condition that reads `ground_truth`; the daemon's view in `docs/data-contracts.md` is amended to say so, and a test holds the other conditions off it.

### 15. The rule conditions

The combined rule and the whole-app focus rule are as `docs/daemon/combined-rule.md` fixes them. The name list a program reads is held to the document's table by a test. A run is one file, one condition and one setting, the setting's values given to the daemon; the runner of sub-task 14.11 goes through the settings.

### 16. Five conditions end in one step

The Linux default, the whole-app focus rule, the CachyOS catalogue, the combined rule and the ground truth are written whole in one step, with no trace: under each, a process's value rests on nothing that another process's end changes. Their query points are those the file fixes — a start, a close by the user, a move of the focus. The two LLM conditions alone go through the loop. The process list's rule on the query points gains a sentence on this.

A check holds that in no file a listed process outlives a listed ancestor, the case in which one step and the loop could differ.

*Amended 2026-12-29: no check is needed for a process that ends on its own. By decision 7 as amended a listed process has not ended while a listed process below it has not, so its ancestors are in every snapshot it is in. A check put in the dataset's lint was taken back the same day: the lint's source is one of the build's pinned inputs, and a change to it makes the build refuse every file until the manifest is made again.*

### 17. The existing daemon is replaced at once

The conditions, the options and the schema of the daemon on `main` are not kept beside the new. The commit before the change is tagged. The harness tests that start the existing daemon are marked as awaiting sub-task 14.11.

### 18. One provider, behind one function

The daemon calls Anthropic's API alone, the call behind one function, and takes the model as an option. A refusal is not passed to another model. The number of the asking is part of the response store's key, so one question can be asked more than once.

### 19. What closes 14.10, and what it hands on

14.10 closes with the wording fixed (decision 9) and its date entered; the fixing is not moved to a later sub-task. Before it closes, the two forms of an answer — every process, and the moved processes alone — are timed once on a snapshot of the dataset, the time and the tokens recorded.

Written with it: the amendments to `docs/data-contracts.md` (decisions 6, 7, 12, 14 and 16, and the invocation as decision 1 has it); the memo to 인경민 (decisions 6 and 7); a normative document of the LLM conditions, as `docs/daemon/combined-rule.md` is of the rules; the entries on ananicy-cpp in `docs/references.md`.

Handed on, each entered in `_dev/TODO.md` under the sub-task named:

- Sub-task 14.11: which delays are run and how many times the LLM is asked; the harness tests marked by decision 17; that the count of answers fallen on an ended process has no meaning under the five conditions of decision 16.
- Sub-task 14.12: the limits — ananicy-cpp applies a rule up to about half a second after a process starts, by its code, and the condition applies it at once; the ground-truth condition is no upper bound; which answer is applied is design (decision 4); a wrapper's end is design (decision 7).
- 인경민: the trace's line for a process that has ended, and the rule of decision 7.

## Open items

- How much sooner an answer of the moved processes alone arrives than one of every process is not measured (decision 19). *Closed 2026-12-29: timed once on a snapshot of 129 processes with three models — 2.3 to 8.8 seconds against 13.2 to 20.7 (`docs/daemon/llm-conditions.md` §8).*
- Of ananicy-cpp's code, read by 인지오's session against the clone: `src/worker.cpp` lines 78, 87 and 99, the event handler in `src/platform/linux/process.cpp`, and the catalogue's `00-types.types`. The rest of what decision 13 rests on is a subagent's reading, and each quotation is checked against the copy as it enters `docs/references.md`.
- That no file has a listed process outliving a listed ancestor is not established (decision 16). *Closed 2026-12-30: by decision 7 as amended none can; none was found that did under the rule as first written.*
