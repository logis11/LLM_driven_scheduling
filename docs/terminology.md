# Terminology

> Status: normative · Created 2026-08-23 · Updated 2027-01-01

What the project's words mean, each in a sentence or two, with the document that fixes it. Where a word here and its fixing document differ, the fixing document is right. It was written again on 2027-01-01 for the direction of Phase 14 (`_dev/docs/spec/jioh/task-14.12-the-docs.md`); the earlier document is at the tag `docs-before-14.12`.

The Korean the team speaks is given once, beside the first use of a term that has one.

---

## 1. The desktop as the work sees it

| Term | Meaning | Fixed in |
|---|---|---|
| **application in front** (앞에서 쓰는 앱) | the application the user is using: typed into, driven by the pointer, or playing. A file has one, or none | `workload/building-plan.md` |
| **application behind** | an application open and out of use; it has no measure | `harness/metrics.md` §3 |
| **job** | one start of heavy work — one action of the user, or one run a mechanism starts — and the entries of that start, one after the other. An upgrade the user types and the module build it starts are one job | `harness/metrics.md` §1 |
| **entry** | a line of the lists: a program and how its run starts. The dataset has twenty job entries | `dataset/lists.yaml` |
| **start** | how a run was started: by the user's action — a command typed, a button pressed — or by a mechanism — a service, a timer, a program's automatic feature | `workload/ground-truth-criteria.md` §3 |
| **label** | a job's: **waited for** (기다리는 작업), where the user's action asks for the work, or **can be put off** (미뤄도 되는 작업), where a mechanism runs it. How long a job takes has no part in it | `workload/ground-truth-criteria.md` |
| **work that is waited for** | the application in front, or a waited-for job | `harness/metrics.md` §8 |
| **focus** | the process holding the window focus, or none | `data-contracts.md` §4, §5 |

## 2. The dataset

| Term | Meaning | Fixed in |
|---|---|---|
| **lists** | the applications and the jobs every file is composed from | `dataset/lists.yaml`; `workload/building-plan.md` |
| **rule of the shapes** | the one rule that composes every file from the lists: what may be in one file, the timing, the operations' rates. No file is written by hand | `dataset/shapes.yaml`; `workload/building-plan.md` |
| **situation** | the application in front, or none, and the jobs. 2,809 of them | `harness/metrics.md` §1 |
| **level** | each situation is built twice: `alone`, with nothing else open, and `open`, with every other application that has a state out of use open behind. 5,618 files | `harness/metrics.md` §1 |
| **shape** | whether an application is in front, and the labels of the jobs behind: one of eleven | `_dev/docs/spec/jioh/phase-14-the-pivot.md`, decision 7 |
| **file**, **workload file** | one compiled situation at one level: its process table, its focus track, its jobs' labels and its events, every time a concrete number | `data-contracts.md` §4 |
| **timeline** | what the rule composes for a file before it is compiled | `data-contracts.md` §3 |
| **library**, **entry of the library** | the measured behaviour of each kind of program, one entry a kind and, where the runs differ, a way of starting | `dataset/archetypes.yaml`; `workload/archetype-plan.md` |
| **recorded threads** | the per-thread recordings of a measured program that the compiler replays, one task a thread | `workload/building-plan.md` |
| **desktop record** | the recorded process tree of one installed desktop, from which a process's name, command line and parent are taken | `data-contracts.md` §4 |
| **process table** | a file's `processes`: every listed process with its `pid`, parent, name, command line and start, and its own nice value and policy where it sets them | `data-contracts.md` §4 |
| **listed process** | a process of the process table. A process a program starts as it runs — a compiler under `make` — is a **child started mid-run**, is not listed, and follows its nearest listed ancestor | `data-contracts.md` §4, §7 |
| **thread**, **task** | a task is one thread of the file; it belongs to one listed process | `data-contracts.md` §4 |
| **manifest** | the committed record of a build: each file's hashes, and the inputs'. The files themselves are not kept | `dataset/README.md` |
| **index** | what each file holds, as the rule gives it: its situation, level and shape, the application in front, each job's start, label and tasks | `dataset/build.index.json` |

## 3. What is shown, and what is given

| Term | Meaning | Fixed in |
|---|---|---|
| **snapshot**, **process list** | what the LLM and the rules are shown at one instant: each listed process running then, with its `pid`, parent, name and command line and the nice value and policy its program set on itself, and the process holding the focus | `data-contracts.md` §5 |
| **query point** | an instant at which a snapshot is made and a question asked: a listed process starts, a listed process ends, or the focus moves | `data-contracts.md` §5, rule 6 |
| **nice value** | an integer from −20 to 19 on a process; a lesser value is a greater weight, one step a factor of about 1.25 in weight. It sets a share of the CPU, not an order | `data-contracts.md` §7 |
| **policy** | `normal`, or `idle`, Linux's `SCHED_IDLE`: the weight 3 in the same queue as the rest, preempted when a `normal` thread wakes | `data-contracts.md` §7 |
| **default** of a process | what it would have had the daemon done nothing: what its program sets on itself, else its nearest ancestor's that set one, else nice 0 and `normal` | `harness/metrics.md` §8 |
| **schedule** | what the daemon hands the simulator: a list of entries, each "at this time these processes' values become these" | `data-contracts.md` §7 |
| **answer** | an LLM's reply to one question: the processes it moves and their values, with a one-line reading that is kept and not graded | `daemon/llm-conditions.md` |

## 4. The conditions

The experiment runs seven conditions (`data-contracts.md` §11); a name in code font is the daemon's.

| Condition | What it does | Fixed in |
|---|---|---|
| **the Linux default**, `linux_default` | nothing: every process at its default | `daemon/catalogue-and-ground-truth-conditions.md` |
| **the whole-app focus rule**, `focus_rule` | raises the process holding the focus and all its descendants | `daemon/combined-rule.md` §9 |
| **the CachyOS catalogue**, `catalogue` | what ananicy-cpp gives each process with the catalogue CachyOS ships | `daemon/catalogue-and-ground-truth-conditions.md` |
| **the combined rule** (종합 규칙), `combined_rule` | a rule written with the ground-truth criteria known: a process's value from its own line, its ancestors and the focus, the first clause that applies deciding | `daemon/combined-rule.md` |
| **the ground truth**, `ground_truth` | puts each job labelled as one that can be put off in `SCHED_IDLE` | `daemon/catalogue-and-ground-truth-conditions.md` |
| **the LLM, two answers**, `llm_two_answers` | the LLM names the processes that can give way; they are put in `SCHED_IDLE` | `daemon/llm-conditions.md` |
| **the LLM, nice values**, `llm_nice` | the LLM gives the processes it moves a nice value. The LLM of the claim | `daemon/llm-conditions.md` |

- **rule condition** — the whole-app focus rule, the CachyOS catalogue or the combined rule.
- **LLM condition** — either of the two.
- **setting** — a rule condition's knobs, or an LLM condition's model, effort, asking and delay (`harness/metrics.md` §1).
- **reference** — the combined rule's place in the claim: the LLM is set beside it with no direction stated (`research-claims.md`).

## 5. The machine

| Term | Meaning | Fixed in |
|---|---|---|
| **simulator** | the program that plays a workload file out under a schedule and writes a trace. It models one CPU under EEVDF, following Linux v7.0 | `data-contracts.md` §7; `simulator/simulator-guide.md` |
| **EEVDF** | the scheduler of Linux's fair class, to which the kernel began moving in v6.6; the one scheduler the simulator models | `references.md`, `linux-sched-eevdf` |
| **Linux without grouping** | the simulated machine: autogrouping off and no CPU divided by cgroup, every thread competing directly with every other | `data-contracts.md` §7 |
| **run settings** | `base_slice_us`, 700, and `context_switch_us`, 2, at the top of a schedule | `data-contracts.md` §7 |
| **trace** | what happened in a run, line by line | `data-contracts.md` §9 |
| **the file's end** | `meta.duration_us`: a run covers the file from 0 to it | `data-contracts.md` §4 |

## 6. The measures

| Term | Meaning | Fixed in |
|---|---|---|
| **work** | what a measure is taken of: the application in front, or a job | `harness/metrics.md` §1 |
| **scored work** | the application in front and a waited-for job. A job that can be put off is measured, reported and not scored | `harness/metrics.md` §1 |
| **run** | one file under one condition at one setting | `harness/metrics.md` §1 |
| **asking** | one whole run of a file under an LLM condition, every question of it asked under one number of the asking | `harness/metrics.md` §1 |
| **`input_latency`** | from a keystroke to the start of its service | `harness/metrics.md` §4.1 |
| **`app_latency`** | from another outside event of an application to the start of its service | `harness/metrics.md` §4.2 |
| **cycle**, **late cycle** | one turn of the reference thread of an application that plays — a video frame of mpv, an audio cycle of the video call; late when it has not completed by the next cycle's start | `harness/metrics.md` §4.3 |
| **a job's time to finish** | from the start of its first process to that process's end | `harness/metrics.md` §4.4 |
| **solo run** | the simulator run under the Linux default on a view of the file that holds one work alone | `harness/metrics.md` §5 |
| **harm** | a work's number under the Linux default less its number in its solo run | `harness/metrics.md` §7.1 |
| **amount removed**, **share** | the Linux default's number less a condition's; and that amount over the harm | `harness/metrics.md` §7.1 |
| **a shape's number** | the sum of the amounts removed over the sum of the harms, over the situations of a shape, within one kind of measure and one level | `harness/metrics.md` §10 |
| **reading** | the measure that sets an answer against the labels: each labelled work's **side** — lowered, left, raised, lowered in part — and whether the **order** holds, every job that can be put off below every work that is waited for | `harness/metrics.md` §8 |
| **guard** | a check that refuses a run; its values are not kept | `harness/metrics.md` §9 |
| **exploratory** | of a measure added after the measures were fixed on 2026-12-31 | `harness/metrics.md` §11 |

## 7. The claim and the questions

| Term | Meaning | Fixed in |
|---|---|---|
| **the claim** | in the form the experiment puts at risk: in the shapes that hold work that is waited for and a job that can be put off, the LLM's nice values remove more of the harm than the whole-app focus rule does and more than the CachyOS catalogue does | `research-claims.md` |
| **counts against** | a result named beforehand as going against the claim or a question. No size decides: there is no pass line | `research-claims.md` |
| **harm**, **reading**, **effect**, **delegation**, **time** | the five questions, named by a word and not numbered | `research-claims.md` |
| **fixed** | written down with its date before the runs it governs, and not changed after: the criteria, the rules, the wording of the LLM conditions, the measures, the claim | each document's section on what fixing means |

## 8. The trees, and who builds them

| Tree | What it is | Whose |
|---|---|---|
| `dataset/` | the lists, the rule, the library, the compiler, the manifest and the index | 인지오 |
| `daemon/` | the seven conditions: from a workload file, and for an LLM condition the simulator's trace, to a schedule and a record | 인지오 |
| `harness/` | the runs of a file under the conditions, the measures, the report | 인지오 |
| `simulator/` | the simulator | 인경민 |
| `docs/data-contracts.md` | every format the trees pass to one another; a frozen contract is changed by 인지오's decision, entered in its changelog, and told to 인경민 by a memo | 인지오 |
