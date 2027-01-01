# Candidates — what was found, and how each stands to the claim

Read on 2027-01-01; the copies, the extents read and more passages are in `primary-reads.md`. The claim is `docs/research-claims.md` §1: a language model that is shown a desktop's process tree, its command lines and the focus tells which work the user is waiting for, and with that Linux divides the CPU better. Three words place a source: **the same thing**, **a neighbour**, **another problem**.

No source read is the same thing in full. One, BrainKernel, does the act itself: a language model decides that a process of a desktop is lowered, and a nice value is set.

## In one table

| Source | Decides with | Is shown | Sets | Evaluated on | Stands |
|---|---|---|---|---|---|
| BrainKernel (repository, 2025-12) | a language model | one process at a time: name, CPU, memory, disk use, parent's name | nice 10, or suspends or kills | nothing | the nearest; the same act, without the situation and without a measurement |
| SmartOS (APSys '21; thesis, 2023) | reinforcement learning | resource use, foreground or not, audio or video; in the thesis the command's name as an index | nice −20 or 0, and memory, network, I/O | stress programs in a VM; the thesis, a simulated environment | the nearest learned policy |
| ACARS (2026) | a random forest and a deep Q-network | 18 features, the name, arguments and parent's name among them | one of four queues, a slice | 50,000 generated samples in Python | a neighbour: the inputs |
| CogniOS (repository, 2026) | rules on names, a classifier behind them | names, CPU and memory; whole-machine counters | nice −10 to +7 by a fixed table | no comparison of speed | a neighbour: recognise, then set |
| MorphSched (arXiv, 2026) | a language model writes a scheduler | a workload described to it, and its measurements | a sched_ext program that favours a named task | four server and CPU benchmarks | a neighbour: the LLM-agent line |
| Evans et al. (1993) | a rule | the focus, and a terminal's foreground job | nice −20 or the default | typing, scrolling and scripted tools on one workstation | a neighbour: the focus rule, with the terminal read |
| RSIO (2010) | a rule | reads and writes of keyboard, mouse, audio, network | a priority bonus | desktop and remote workloads, real kernel | a neighbour: who the user interacts with |
| App Standby Buckets (Android) | machine learning, where the system has it | an application's past use | how often its jobs and alarms may run | not stated | a neighbour: another lever |
| AgentCgroup (arXiv, 2026) | an AI agent, of its own tool calls | its own next call | a memory limit | memory traces replayed | another problem |
| Polymorph (arXiv, 2026) | a tuner an agent wrote once | three counters | one of three settings for the whole machine | server workloads | another problem; a successor of TuxBot |
| zapOS (arXiv, 2026), in passages | policies agents write | kernel state | any kernel policy | five server and agent workloads | another problem |
| LFS (NSDI '27), in passages | a policy learned from an objective | kernel counters | the order of tasks | server workloads | another problem |
| scx_llm (repository, 2026) | a language model | waiting tasks: name, last CPU, weight | a CPU and a slice | a test that it runs | another problem: placement |
| "ML Engine for Linux Scheduler" (2023) | gradient boosting | CPU, memory, priority, nice, state | nothing | accuracy of three classes | another problem |

## Line 1 — a language model that sets a process's priority

### BrainKernel — the nearest

A terminal program, for POSIX systems and Windows by its code, that asks a language model about one busy process at a time and acts on its answer: "Return ONLY JSON: {{"action": "ignore|lower|suspend|kill"" (`main.py:475`), where `lower` sets "p.nice(10)" (`:264`) without asking the user.

- **In common with the claim:** a language model, a desktop, a process's name and who started it, and a nice value set on the answer.
- **Not in common:**
  - It looks for a process that misuses the machine, "to distinguish between "Critical System Update" (Safe) and "Vendor Bloatware" (Kill)" (`README.md`), and not for the work the user waits for. Nothing is raised, and no two processes are compared.
  - The model is not shown the process tree, a command line or the other processes. The prompt has a place for the application in front, and the code passes the word "Unknown" into it (`:891`).
  - One value, for one process, when it uses much CPU.
  - Browsers, editors, chat, media and games never reach the model: a rule lowers them above 60 % of a CPU (`:500-504`), the one in front left out on Windows alone.
  - No measurement of any kind, of its answers or of speed.
- **What it takes away:** the sentence "no one has had a language model set the nice value of a desktop's processes", in any form that does not add what is shown or that it is measured.

### scx_llm — another problem

A sched_ext scheduler that sends waiting tasks to a language model, which answers where each runs and for how long: "Rules: balance load across CPUs, prefer prev_cpu for cache affinity," (`src/llm.rs:100`). A task's name is sent and no instruction uses it. Its README is written as a joke. Its use here: the project that puts the model in the path of every decision, with the scheduling latency its README gives.

## Line 2 — a learned policy on a desktop or a phone

### SmartOS — the nearest learned policy

It is to learn "what tasks the user deems to be most important at that time" (abstract) and sets the CPU by nice value: "We used the nice value of -20 for high priority and 0 for normal priority to control CPU allocation." (§3). 14.3's record, which the survey rests on, had not noted that the lever is the nice value.

- **In common:** the aim, nearly word for word; the lever; a desktop's foreground as an input; fixed foreground rules as the rivals.
- **Not in common:** it learns from a reward the user gives, where the claim's model is told nothing and has seen no feedback. The paper shows the learner neither a name nor a command line. Its applications are stress programs, its user a script, and it says itself that it "needs to be tested under realistic use cases" (§5).
- **The thesis** adds the command's name, encoded by its place in a list — which tells one program from another and carries no meaning — and frustration reports from 15 users. Its policies were run in a simulated environment (§5.3), and setting priorities on users' machines is left as future work (§6.2).
- **What it takes away:** "the first to set nice values by what matters to the user", and "the first learned policy" to do so.

### ACARS — the inputs are not new

Its classifier's features open with "process_name, command_arguments, thread_count, process_age, parent_process_name" (§5.1) and hold whether the user gave input recently. So a learned policy that is given names, arguments and the parent is on record. It sorts a process into one of five types, web server to background, and not by whether it is waited for: compilation is "regular computational" work whoever started it (§4.1). Nothing says how a name or an argument is encoded or used. The evaluation is of generated samples in Python (§6), and its numbers disagree with one another. To be cited for what it takes as input and for no result.

### CogniOS — recognise the situation, then set nice values

It names what the user is doing and applies a table of nice values. The recognition is a list of names first; a classifier "takes over only when no process signature is strong" (`README.md`), and its own report calls the change from the classifier to rules "a vital architectural maturation" (`docs/FOCUSOS_PROJECT_REPORT.md` §12). By its table a build gets −10 and everything else that is not protected +7, whoever waits for it, so that, read from the code and not run, an upgrade's build would be raised above the editor in front: the case the claim is about, decided the other way. Its language model explains and sets nothing.

### App Standby Buckets — a learned policy that is deployed

Android may use machine learning "to determine how likely each app is to be used" (the page), and the bucket limits how often an application's jobs and alarms run while on battery. It is a learned judgement, on phones, of which application matters, and its lever is when deferred work starts and not the CPU's division. It bears on an inference the labels already state: that what may be delayed may also be slowed.

### "ML Engine for Linux Scheduler" — another problem

Three classes predicted from resource use; the process's name was dropped as one that does "not contribute to the scheduling methodology" (§V). Nothing is scheduled by it. Not worth an entry.

## The rules of old that stand closer than the focus rule

### Evans et al., 1993

The window manager tells the kernel which processes have the focus, and the kernel "boosts its priority and gives it a large nice value (-20)" (§4.2). Through the terminal it follows the job in front of the shell, so that the user may "place jobs such as make, etc. in the background to reduce their impact on the rest of the system, or leave them in the foreground and maintain their high priority" (§4.2).

- It is a rule, without a model, that parts a `make` that is waited for from one that is not, by how it was started. The claim's first rival, the whole-app focus rule, does not.
- It works only while the focus is on that terminal. It says nothing of a build in a window behind another, which is where the claim's shapes are.
- It reads the terminal's process group. The snapshot the LLM and the rules are given does not carry the controlling terminal; `docs/research-claims.md` §6 states that.

### RSIO, 2010

It raises a process while it handles input or output of the user's, and holds that a program is not the right unit: it says of the focus that it "may also unintentionally raise the priority of non-interactive applications" (§2), its example a compute job in the focused window. A build the user waits for neither reads input nor plays sound, and the paper counts a kernel compile as work that is not latency-sensitive (§3.1): RSIO knows interaction and not waiting.

## Line 3 — the successors of the LLM-agent line

| On file | Successor found | What it changes |
|---|---|---|
| SchedCP | none on CPU scheduling by its authors. AgentCgroup, by three of them, is on the resources of AI agents | an agent declares the need of its own next tool call, and the wrapper sets a memory limit (§5). The model speaks for itself and judges no other program |
| SchedCP, by another group | MorphSched | the model writes a whole scheduler for a workload given to it. In the case shown it "classifies only redis-server as the target" (§6.8): a process is favoured by its name, and which one is told and not read |
| LumOS, TuxBot | Polymorph, by three of the same authors | "no LLM is called during the online loop" (§5): the model moves from tuner to author |
| Vulcan | zapOS, two of Vulcan's authors among its eleven | agents replace kernel policies. Its policy for coding agents orders steps by "the CPU time of prior runs of the same command" (PDF p. 10): a command as a key to past times, not as meaning |
| ASA, AKTS | none | ASA's second version is on file as not entered |

LFS stands beside them on the learned side: the operator writes the objective, and the policy is learned from counters. The line has moved away from the claim. In MorphSched, Polymorph and zapOS the model works before the run, writing a policy for a workload that is given to it, and all three are evaluated on server workloads and benchmarks. None asks who is waiting.

## What the findings do to the wording of novelty

`docs/research-claims.md` states no novelty, so nothing in it is contradicted. What the proposal and the related work may say is narrower than an empty file would have allowed.

**Not to be written:**

- that no one has had a language model set the priority, or the nice value, of processes on a desktop — BrainKernel does;
- that no learned policy sets nice values by what matters to the user — SmartOS does;
- that names, arguments and the parent are inputs no learned policy has used — ACARS lists them;
- that rules cannot tell a waited-for build from another — Evans et al. do, within the focused terminal.

**What the searches leave standing**, each to be dated and scoped to them ("to our knowledge, in the literature and the public repositories searched through 2027-01-01"):

- no prior work **measures** what priorities given by a language model do to the work a user waits for;
- none shows a language model **the situation** — the whole process tree, the command lines and the focus together — and has it place the processes against one another;
- none sets a language model's nice values beside the rules desktops ship, or beside a rule written with the criteria known;
- none scores such answers against labels of which work is waited for and which can be put off.

The first is the strongest and the easiest to defend, and the contribution is best worded there: a question asked and measured, and not a mechanism that is new. BrainKernel should be named in the related work, and first: a reviewer who searches for an LLM and a process scheduler finds it at once.

## Seen and not read

Known from a title, a listing, an abstract or a search result alone; nothing here may be cited.

| Source | Why it was noticed | How far it was seen |
|---|---|---|
| Lim & Cho, "Intelligent OS Process Scheduling Using Fuzzy Inference with User Models", LNCS 4570, 725–734 (2007), DOI 10.1007/978-3-540-73325-6_72 | **The one most worth obtaining.** By the search's summary, processes are classed as batch, interactive or real-time and the priority set by fuzzy inference from the class and the user's preference: line 2, fourteen years before SmartOS | Crossref's record and a summary; paywalled |
| "Capturing and Predicting User Frustration to Support a Smart Operating System", IUI '23 Companion, 29–32, DOI 10.1145/3581754.3584124 | SmartOS's group, the thesis's user study | Crossref's record |
| SchedAgent, Santa Clara University master's thesis (2026) | a policy that switches schedulers by behaviour | landing page; PDF 403 |
| MobiRL (ACM TACO), Learning EAS (IEEE Access, 2020) | learned policies on phones | search result: frequency and migration |
| "Surviving the Impossible Trinity" (OSDI '26) | priority for a phone's interaction-critical threads | search result: hooks, no model |
| TideSand, arXiv:2611.31118 | sets a CPU weight by the class of an agent's tool call | abstract and two passages |
| AgentLens, arXiv:2610.25231; ToolSched, arXiv:2611.05269 | after AgentCgroup | search result |
| pMVX; Fuyun; "ML-Based Intelligent Kernel Scheduler" (UBMK 2026); "Optimizing Linux Kernel Scheduler Parameters Using Reinforcement Learning" (2026); ScheduleBench, arXiv:2612.47509; arXiv:2612.29785 | cite SchedCP | listing, and some abstracts |
| arXiv:2510.08479 v3; arXiv:2611.35986; arXiv:2611.00002; SuperPass, arXiv:2607.18097 | learned or LLM-driven kernel work; priority on phones | abstracts |
| KernelOracle, arXiv:2505.15213; BYOS, arXiv:2503.09663 | carried over from the earlier searches | title |
| Patents US 12632289, US 10528387, US 2012/0185862 | process priority from a scenario or a learned label | search result |
