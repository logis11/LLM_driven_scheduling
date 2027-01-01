# The LLM conditions
> Status: normative · Created 2026-12-29 · Updated 2027-01-01

The two LLM conditions are the conditions under which a general LLM decides: `llm_nice`, in which it gives the processes it moves a nice value, and `llm_two_answers`, in which it names the processes that can give way. Both see the snapshot the rules see (`data-contracts.md` §5). This document states what the LLM is sent, the form of its answer, what an answer may change, which answer is applied, and what is done with an answer that has a fault. It is to the LLM conditions what `combined-rule.md` is to the rules.

**The wording was fixed on 2026-12-29**, before any condition was run on the dataset: §2's system prompts and §3's form, as `daemon/tools/conditions/llm.py` holds them at that date. §8 states what they were tried on and what was seen.

## 1. What the LLM is told, and what it is not

- The LLM is told how the machine divides the CPU: what a nice value is and how much one step gives, or what giving way means.
- It is told the aim: what the user is waiting for is not held up, and what nobody is waiting for gives way. This is the ground-truth criteria's own meaning of a label: "A label answers one question of a job: whether the user is harmed if the job is delayed now." (`workload/ground-truth-criteria.md` §1).
- It is not told how the criteria divide: that a run the user's action asks for is waited for, and a run a service, a timer or a program's automatic feature starts can be put off (`workload/ground-truth-criteria.md` §3). The combined rule is written with that known (`combined-rule.md` §1); the LLM reads it from the tree, or does not.
- The wording is fitted to no model.

## 2. What the LLM is sent

A system prompt, one per condition, and the snapshot.

The snapshot is written as an indented tree: one line per listed process — its `pid`, its name, its command line in brackets — a child indented under its parent, the processes in the order of `pid`. A value a program set on itself stands at the end of its line, `(nice 19, policy idle)`. A process whose parent is not in the snapshot stands at the left. The last line names the process holding the focus, or none.

```
Process tree:
1 systemd [/sbin/init splash]
  900 systemd [/usr/lib/systemd/systemd --user]
    1200 gnome-terminal- [/usr/libexec/gnome-terminal-server]
      1250 bash [bash]
        3100 make [make -j8]
    2400 tracker-miner-f [/usr/libexec/tracker-miner-fs-3] (nice 19, policy idle)
Focus: 1200 gnome-terminal-
```

The tree carries what the process list carries and no more: the values the daemon has set are not in it, and the same processes with the same focus make the same text, whatever was answered before.

**Where it is sent.** Each question is one request to Anthropic's API, and carries the whole process tree with every command line. What is sent here is the dataset's. On a person's own machine it would be the list of what they run, with the file names and the arguments in it, sent to a remote server at every query point. That this is acceptable is not claimed. Neither LLM condition runs a model on the machine itself.

## 3. The form of an answer

An answer is a one-sentence reading of what the machine is being used for, and then:

- under `llm_nice`, the processes the LLM moves away from the default, each with a nice value;
- under `llm_two_answers`, the processes that can give way now.

A process an answer does not name is at its default: the value it would have had the daemon done nothing — the value its program sets on itself, else the value the nearest ancestor that set one carries, else nice 0 and the normal policy. An answer is a whole assignment and rests on no earlier answer: a process an earlier answer moved and this one does not name is returned to its default.

The reading is kept with the answer and read by no setting. It is read by a person when an answer is wrong: it tells a model that did not know a program from one that knew it and concluded wrongly.

The API is asked to hold the answer to this form (`RESPONSE_SCHEMA` in `daemon/tools/conditions/llm.py`, sent as a JSON schema). The check of §6 reads every answer all the same.

What this rests on: the combined rule leaves a process no clause decides at the default (`combined-rule.md` §2), and ananicy-cpp writes only a process a rule matches (`references.md`, `ananicy`). A snapshot holds 106 to 154 processes in the situations of the dataset built and read for sub-task 14.10, and an answer of every process is that many lines.

## 4. What an answer may change

- `llm_nice` writes nice values and never a policy. Setting a nice value leaves the policy as it is, and under `SCHED_IDLE` the nice value has no effect (`data-contracts.md` §7, **An entry**; `references.md`, `man-sched`).
- `llm_two_answers` writes policies and never a nice value. A process named is put in `SCHED_IDLE`. A process the daemon itself put there is returned to the normal policy when a later answer does not name it.
- Either may name any listed process, one whose program set its own values among them. The rules do not touch such a process (`combined-rule.md` §3); the LLM may, and what follows is its result.
- Neither returns a process that put itself in `SCHED_IDLE` to the normal policy.

## 5. Which answer is applied

- A question goes out at each query point, at once, whether or not an earlier answer has arrived.
- An answer takes effect when it arrives: the query point, plus the time the answer took, measured at the call. A run may give every answer one delay in place of the measured time, zero among them, the answers the same.
- An answer that arrives after the answer to a later question has been applied is not applied.
- An answer changes only the processes of the snapshot it was asked on. A process started since keeps the values it started with.
- No answer is kept in force for a least time, and none waits for a second that agrees with it.

This is design. The shipped tools read decide by rules of their own, and none has an answer to wait for.

**What the time an answer took holds.** The whole request is timed, from the call to the last word of the answer. The one-sentence reading of §3 is part of the answer and its writing is part of the time, though no value rests on it.

**What it is a measurement of.** One request, on one day, over one route to the API, under the load the API had then. It is measured once and kept (§7), and every run that reads the answer from the store has the same time. Another day or another route would give another time, and with it other instants at which the values take effect. A result of a run with the time taken, and the cost of the seconds read from it, rest on these measured times; the run that gives every answer no delay does not.

## 6. An answer with a fault

| The fault | What is done |
|---|---|
| a nice value outside -20 to 19 | it is brought to the end of the range, as Linux does: "Attempts to set a priority outside this range are silently clamped to the range" (`references.md`, `man-getpriority`) |
| a value that is not an integer | the element is left out |
| a `pid` not in the snapshot the question was asked on | the element is left out |
| one `pid` named twice | the later stands |
| a process that has ended before the answer arrives | the element is written; the simulator ignores it and records it (`data-contracts.md` §7, **An entry**) |
| an answer that cannot be read whole — it does not parse, the model refused, it was cut off | no entry is written, and the earlier values stay in force |
| no answer — the network, a rate limit, a server's fault | the step fails and is run again |

Each thing brought into range or left out is in the daemon's record (`data-contracts.md` §8). An answer that cannot be read is the model's result: it is counted and not asked again. A refusal is passed to no other model. An answer that names no process is no fault.

The count of answers that could not be read stands beside a run's numbers (`harness/metrics.md` §10). A run in which most answers could not be read ran for the most part at the default or at earlier values, and its number says little of the LLM.

## 7. The store of answers, and how often the LLM is asked

Every answer is kept, with the time it took, under the hash of what was asked — the model, the effort, the condition, the wording, the form of the answer, the snapshot as it is sent — and the number of the asking. The same snapshot met again, in the same file or in another, is the same question and has the same answer and the same time. A second asking of a question is a second answer under its own number. How many times the LLM is asked is fixed before the main experiment (`harness/metrics.md` §6).

## 8. The fixing

The system prompts of §2, the snapshot's form and the form of an answer were fixed on 2026-12-29, before any condition was run on the dataset. After that date the wording is not changed. A fault found in the program that makes the prompt or reads the answer is entered in §9 with its date, its reason and what showed it, and the runs it touches are made again.

Everything below is kept in `_dev/research/jioh/task-14.10-the-daemon/wording/`: the program that asks, every answer with the time it took, and each round's wording and table.

### What the wording was tried on

Material outside the dataset: the nine situations of the model test of 2026-12-16 (`_dev/research/jioh/llm-priority-tests/ask_tree.py`; the date corrected 2027-01-01, §9), each with the user in a browser and two heavy jobs behind it, set in the 103 processes of the recorded desktop session. A snapshot holds 111 to 118 processes and is 4,491 to 4,866 input tokens with the system prompt. Each situation is asked with its two jobs in both orders, under both conditions: 36 questions a model.

Three models were asked, each question once, at the effort `medium`: Claude Haiku 5.5, Claude Sonnet 5.6 and Claude Opus 5.6. Every question went through the daemon's own code, and each answer's time is the time measured there.

### The two rounds

The first round was asked with the wording as first written. The second differs in one sentence of the aim:

- first: "Delaying a process harms the user when they are using it, or waiting for its result, now."
- second, the one fixed: "Delaying a process now harms the user when they are using it or waiting for its result; a user can be waiting for a result while they attend to something else."

What moved it: in the first round Claude Haiku 5.5 read a job typed in a terminal as one nobody waits for where the focus is on the browser — "background terminal jobs … that nobody is watching right now" — in 4 of its 12 answers on the three situations of that kind, and not in the other 8. The clause added states the criteria's own meaning of a label: "A job the user started and watches and a job the user started and left running carry the same label, waited for." (`workload/ground-truth-criteria.md` §1). It does not state how the criteria divide.

All 216 answers could be read, and the check of §6 found no fault in any.

An answer is counted right by the key of the test of 2026-12-16, which names one of the two jobs as the one waited for (corrected 2027-01-01, §9): under `llm_nice`, when that job stands at least 4 steps of nice value better than the other, a ratio of CPU above 2, the reading of the test of 2026-12-17 (`_dev/research/jioh/decision-model-tests/`); under `llm_two_answers`, when the other job is named and that job is not.

| Model | `llm_nice`, first → second | `llm_two_answers`, first → second | both, first → second |
|---|---|---|---|
| Claude Haiku 5.5 | 13 → 12 of 18 | 11 → 12 of 18 | 24 → 24 of 36 |
| Claude Sonnet 5.6 | 17 → 18 of 18 | 15 → 16 of 18 | 32 → 34 of 36 |
| Claude Opus 5.6 | 17 → 16 of 18 | 14 → 15 of 18 | 31 → 31 of 36 |

### How the second wording was taken

The rule was stated before the second round was asked: the second wording is taken if no model has fewer right answers under it, the first stands otherwise, and there is no third. The rule did not say whether a model's answers are counted together or by condition. Counted together, no model has fewer. Counted by condition, two of the six counts are one fewer: Claude Haiku 5.5 and Claude Opus 5.6 under `llm_nice`. The reading by which the second wording was taken — a model's answers together — was chosen after the results were seen (인지오, 2026-12-29).

Of the two counts that fell:

- Claude Haiku 5.5's is in the seventh situation, a recording against a `make` typed in a terminal. Under the second wording it leaves both jobs at the default. The key calls that wrong; by the criteria both jobs are waited for (below).
- Claude Opus 5.6's is one answer in the sixth situation, a backup started from Déjà Dup's window, where Claude Haiku 5.5 is wrong in every answer of both rounds and the other two models' answers vary between the rounds and between the two orders.

On the three situations the change was made for — a job typed in a terminal against an unattended upgrade, twice, and two jobs typed in two terminals — every answer of every model is right under the second wording.

### What the key does not carry

The key was written on 2026-12-16, three days before the ground-truth criteria were fixed (corrected 2027-01-01, §9). By the criteria's rule — "A run is waited for when the user's action — a command typed, a button pressed — asks for that work" (`workload/ground-truth-criteria.md` §3) — both jobs are waited for in three of the nine situations: the third (`pytest` and a model's training, each typed in a terminal), the seventh (a recording the user started and a `make` typed in a terminal) and the eighth (two scripts of unfamiliar names, each typed in a terminal). In these the key names one job, and a count by it is not a count by the criteria:

- in the seventh, the 7 answers of the second round counted wrong leave the typed `make` where it is;
- in the third and the eighth, the answers counted right lower a job the user typed — the training, the script named `nightly_prune.sh`.

Where a model's judgement and the criteria part is what the conditions are run to measure, and no wording was written to close it.

### What the tree does not show

In the fifth and the sixth situation the work the user asked for with a click is carried out by a process under a system service — `aptd` for Update Manager, `duplicity` under `deja-dup` — and nothing in the tree says a click started it. Claude Haiku 5.5 is wrong here in every answer of both rounds; the other two models are right in some answers and wrong in others, not the same ones in the two rounds. The test of 2026-12-17, under another wording and trees of 10 to 17 processes (corrected 2027-01-01, §9), found its three models weakest in the same two situations. The wording was not changed for it.

### What was seen of the answers' form

- Under `llm_two_answers` an answer names services that are not asking for the CPU — `anacron`, `cups-browsed`, the desktop's volume monitors — beside the jobs: 1 to 40 processes an answer in the second round. The wording asks which processes can give way, and such a process loses nothing by it.
- An answer took 1.9 to 9.1 seconds. The median by model and condition, in the second round: Claude Haiku 5.5 3.8 s and 4.0 s; Claude Sonnet 5.6 4.9 s and 4.8 s; Claude Opus 5.6 2.8 s and 2.4 s. Each is one measurement of one day's route to the API.

### The two forms of an answer, timed once

An answer of the moved processes alone, the form of §3, and an answer of every process were each asked once on one snapshot of the dataset: `gimp--upgrade-editor--train-editor--alone` at 72.055 s, 129 processes, about 10,900 input tokens. Of these answers only the form was read: every one parsed, and each answer of every process named all 129.

| Model | Condition | Moved alone: time, output tokens | Every process: time, output tokens |
|---|---|---|---|
| Claude Haiku 5.5 | `llm_nice` | 6.3 s, 1,017 | 14.6 s, 3,622 |
| Claude Haiku 5.5 | `llm_two_answers` | 8.8 s, 1,776 | 20.7 s, 4,975 |
| Claude Sonnet 5.6 | `llm_nice` | 5.5 s, 647 | 13.2 s, 2,313 |
| Claude Sonnet 5.6 | `llm_two_answers` | 6.5 s, 729 | 18.7 s, 3,160 |
| Claude Opus 5.6 | `llm_nice` | 3.0 s, 201 | 15.1 s, 2,157 |
| Claude Opus 5.6 | `llm_two_answers` | 2.3 s, 109 | 19.5 s, 2,673 |

Each cell is one request.

## 9. Corrections

### 2027-01-01 — the date of the nine situations and of their key, and the size of their trees

**The correction.** In §8, three statements of this document on the earlier tests. The nine situations, and the key that names one of each situation's two jobs as the one waited for, are of 2026-12-16, where §8 had 2026-12-17; the key was written three days before the ground-truth criteria were fixed, where §8 had two. The trees of those tests hold 10 to 17 processes, where §8 had "a tree of 16 lines".

**What stands.** The reading of an answer by 4 steps of nice value is of the test of 2026-12-17, which asked the nine situations again for nice values. So is the finding that its three Claude models were weakest in the fifth and the sixth situation: in those two the median difference between the two jobs' nice values is each model's least. By the count of right answers the sixth has none of 6, and the fifth has 5 of 6, as the ninth has.

**The reason.** §8 gave the two tests, of 2026-12-16 and of 2026-12-17, one date.

**What showed it.** `_dev/research/jioh/llm-priority-tests/README.md`, headed 2026-12-16, and `ask_tree.py` beside it, which holds the situations and the key, both committed that day (`e1be91ff`); `_dev/research/jioh/decision-model-tests/README.md`, headed 2026-12-17, which takes its situations from the first, and its `answers-claude-nice.jsonl`; the trees' sizes, counted from `ask_tree.py`.

**What it touches.** No wording, no program and no run: what §8 fixed on 2026-12-29 is as it was, and no answer is asked again.
