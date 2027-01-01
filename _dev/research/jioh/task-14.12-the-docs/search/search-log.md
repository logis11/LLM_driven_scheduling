# Search log — the prior work nearest the claim

Run on 2027-01-01 for decision 16 of `_dev/docs/spec/jioh/task-14.12-the-docs.md`. Three things were looked for: (1) a language model that sets the priority of an operating system's processes from what the processes are; (2) a learned policy that does the same on a desktop or a phone; (3) the successors of the line of LLM agents already on file, and the titles the earlier searches saw and did not follow. What was on file before is in `../survey/references-and-related-work.md`, Part B.

"Read" below means read in the primary text, in the extent `primary-reads.md` states. A source followed no further than a search result, an abstract or a listing is called seen and not read.

## 1. Web search

One general web search engine, 23 queries, all listed. The engine returns about ten titles and a summary; the summaries were used only to pick what to fetch.

| # | Query | Followed | Returned and not followed |
|---|---|---|---|
| W1 | LLM sets nice values of processes desktop Linux "nice" priority large language model process scheduling arXiv | MorphSched | HiveMind, arXiv:2604.17111 (requests to a model); Customer Appeasement Scheduling (on file, 14.3 A10); KernelOracle |
| W2 | large language model assigns process priority from process name command line operating system scheduler user intent interactive background | none | system76-scheduler (on file); Semantic Scheduling for LLM Inference, arXiv:2506.12204 (requests to a model) |
| W3 | LLM cgroup cpu.weight per application semantic importance operating system resource control agent 2026 paper | AgentCgroup; TideSand in passages | AgentLens, arXiv:2610.25231; ToolSched, arXiv:2611.05269 |
| W4 | LLM agent renice ionice daemon GitHub AI process prioritizer Linux desktop ollama | none | `reniced` (regular expressions, no model), manual pages |
| W5 | sched_ext LLM per-process priority hints semantic "process names" scheduler agent classify tasks latency-critical background 2026 arXiv | Polymorph, MorphSched | papers on serving models |
| W6 | SchedCP successor sched-agent Yusheng Zheng Andi Quinn 2026 LLM agent Linux scheduler OS policy paper | the SchedCP authors' page of 2026-07-10 on eunomia.dev, looked at through a fetching tool's summary: no successor named | "Large Language Models for AI Infrastructure", arXiv:2611.19061 |
| W7 | machine learning classify processes interactive foreground background set nice priority desktop Linux scheduler learned policy | "ML Engine for Linux Scheduler" (2023) | tutorials |
| W8 | Android smartphone learning-based process priority foreground background apps CPU scheduling user-perceived reinforcement learning task classification cgroup | the ACARS paper (Savarimalai et al., 2026) | Learning EAS (Han & Lee, 2020) and MobiRL (ACM TACO): by the result's text they set CPU frequency and migration, not a process's priority; USENIX ATC '23, Sung et al. |
| W9 | on-device LLM infers user intent prioritizes background apps smartphone resource management operating system agent foreground | none | LLMs as a service on phones, arXiv:2403.11805; a user-driven scheduling patent, US 10320704 |
| W10 | "SmartOS" Goodarzy Rozner follow-up learning user preferences … | SmartOS, and Goodarzy's thesis | "Capturing and Predicting User Frustration to Support a Smart Operating System" (IUI '23 Companion) |
| W11 | "SchedAgent" Dynamic CPU Scheduler Selection via Reward-Driven Behavioral Cloning | its landing page; the PDF answered 403 | AdaptiveSched (a repository: an online bandit over sched_ext schedulers) |
| W12 | LLM hints to CPU scheduler nice value "latency-sensitive" background tasks application semantics command line prompt model "nice" sched_ext userspace agent per-task weight | none | pull requests that give an AI agent's own processes a fixed nice value |
| W13 | Windows or macOS machine learning foreground background process classification energy efficiency EcoQoS learned importance of app user "process" priority paper | none | nothing on the subject |
| W14 | "zapOS" OR "An Agentic OS Kernel for Flexible and Enhanced Semantics" LLM operating system scheduling priority foreground application | zapOS | arXiv:2611.00002 (system calls composed by an LLM) |
| W15 | LLM-powered process manager "process name" classify essential background prioritize CPU Windows Linux "LLM" "set priority" psutil nice project | none | library pages and tutorials |
| W16 | random forest OR neural network automatically assign nice value Linux processes user activity active window desktop responsiveness study | none | a genetic algorithm that assigns nice values to meet deadlines (Real-Time Systems, 2025) |
| W17 | "LFS: Learning-Based Flexible CPU Scheduler" | the paper, an author's copy | — |
| W18 | LLM personal computer background process throttling user waiting for task "language model" scheduler priorities desktop "foreground" focus window prototype blog 2026 | none | papers on a model's own foreground and background requests |
| W19 | LLM semantic understanding of applications to guide OS scheduling on smartphone HarmonyOS Android … identify user-perceived threads key tasks priority | none | "Surviving the Impossible Trinity: Revisiting CPU Scheduling Problem on Modern COTS Mobile Devices" (OSDI '26): by the result's text it marks interaction-critical threads by hooks, no model |
| W20 | LLM decides nice value or SCHED_IDLE or cgroup weight for co-located processes "interference" agent Linux server … classification of process command lines | none | pull requests as in W12; arXiv:2609.05425 |
| W21 | patent OR paper "language model" determine priority of processes running on computing device based on process name and user activity adjust CPU allocation | Lim & Cho (2007), not obtained | patents US 12632289, US 10528387, US 2012/0185862 |
| W22 | "Intelligent OS process scheduling using fuzzy inference with user models" Lim Cho pdf … | the publisher's page is paywalled; no open copy | — |
| W23 | BrainKernel LLM process manager Hacker News "Replacing the OS process scheduler with an LLM" similar projects | the project's own thread | a copy of the repository under another account; no second project of the kind |

## 2. arXiv's API

25 queries on the abstract field or an author, newest first, the first 20 hits of each looked at.

| Query (abstract field unless said) | Hits | Followed |
|---|---|---|
| "nice value" and (language model or LLM) | 0 | — |
| "nice values", cs.OS | 0 | — |
| "process priority" and (language model or LLM) | 1 | none: compilers |
| "process priorities", cs.OS | 0 | — |
| (language model or LLM) and (CPU scheduler, CPU scheduling, Linux scheduler, process scheduling or kernel scheduler) | 15 | MorphSched, Polymorph; AKTS and SchedCP on file |
| sched_ext | 7 | the same; AgentCgroup |
| "process names" and (scheduling or scheduler) | 4 | none on operating systems |
| "process tree" and (scheduling, scheduler or priority) | 0 | — |
| (language model or LLM) and cgroup | 10 | AgentCgroup |
| (language model or LLM) and foreground and background, cs.OS | 1 | none: a model's own requests |
| desktop and scheduler, cs.OS | 3 | none |
| interactive and background and priority, cs.OS | 0 | — |
| (language model, LLM or agentic) and (priority or priorities), cs.OS | 7 | none: serving models |
| (language model or LLM) and (user intent or semantic) and scheduling, cs.OS | 10 | none beyond the above |
| (language model or LLM) and eBPF, cs.OS | 15 | zapOS |
| reinforcement learning and scheduling, cs.OS | 13 | arXiv:2611.35986 and 2510.08479, abstracts only |
| classif* and processes and scheduler, cs.OS | 3 | arXiv:1011.1735, a survey of 2010, abstract only |
| (smartphone, mobile or Android) and learning and (scheduling or priority), cs.OS | 1 | none |
| "user experience" and CPU, cs.OS | 3 | SuperPass, arXiv:2607.18097, abstract only: no learned part |
| (language model or LLM) and "process manager" | 35 | none: business processes |
| (language model or LLM) and CPU allocation, shares or weight, and desktop, interactive or personal computer | 1 | none |
| author Yusheng Zheng, cs.OS | 23 | AgentCgroup; nothing further on a CPU scheduler |
| author Georgios Liargkovas | 7 | Polymorph |
| author Mohammad Alizadeh, cs.OS | 1 | none |
| author Rohit Dwivedula | 7 | none new on a CPU scheduler |

## 3. GitHub's repository search

Name, description and topics, 34 queries, not signed in. With "LLM", "AI" or "ollama": renice, nice, process priority, process scheduler, process manager, process classifier, process prioritizer, task manager, system optimizer, cgroup weight, sched_ext, scx, ananicy, kernel scheduler. Without a model's name: machine learning with nice or process priority; focus-aware scheduler.

- "LLM process scheduler" returned **`mprajyothreddy/brainkernel`** — followed, read.
- "process prioritizer AI" returned **`devlup-labs/CogniOS`** — followed, read.
- "LLM kernel scheduler" returned **`clairesrc/kernel-scheduler-llms`** (scx_llm) — followed, read.
- "AI process manager linux" returned `madihaashraf21/AI-OS-Assistant`: cloned and searched for `nice`; it reads the value and sets none.
- "AI renice" returned `PHPCraftdream/win-nice`, by its description a wrapper for the processes of coding agents: not followed.
- `musleh007/thalamus-os` and `bobble1118/sched_ext_LLM_research`: not followed.

The queries with "nice", "renice" or "ananicy" beside "LLM" returned nothing of use: BrainKernel sets a nice value, and its description does not carry the word. A project that does the same and describes itself otherwise would be missed in the same way.

## 4. Hacker News

Five queries of its search over stories. "LLM OS scheduler processes" returned BrainKernel's thread (item 46435142, 2025-12-30, 77 points), read for other projects of the kind: none is named. The other four (process priority, renice, scheduler nice, sched_ext, each with LLM) returned nothing on the subject.

## 5. Works that cite

- **SchedCP** (Semantic Scholar, 15 citing works): Polymorph, zapOS, AKTS, ASA and LFS followed or on file. Seen and not read: ScheduleBench (arXiv:2612.47509), "Runtime Performance Introspection for Specialized OS Policies" (arXiv:2612.29785), pMVX, Fuyun, "ML-Based Intelligent Kernel Scheduler" (UBMK 2026), "Optimizing Linux Kernel Scheduler Parameters Using Reinforcement Learning" (2026).
- **SmartOS** (OpenAlex, 10 works listed of 11 counted): none sets a process's priority by its title; "Capturing and Predicting User Frustration to Support a Smart Operating System" (IUI '23 Companion) is the same group's, and its study is in the thesis read here.

## 6. The titles the earlier searches saw and did not follow

| Title | What was done now |
|---|---|
| SchedAgent (Bekheet, 2026) | A master's thesis of Santa Clara University. The PDF answered 403; the landing page alone was seen. Not read |
| arXiv:2510.08479 | Now v3, titled "No Provenance Left Behind: Revisiting Reference Monitor Guarantees with Learned Kernel Scheduling". Abstract only: a scheduler learned for provenance collection. Not read |
| KernelOracle, arXiv:2505.15213 | Fetched, not read: by its title it predicts the scheduler's next task |
| BYOS, arXiv:2503.09663 | Not followed: kernel configuration, a neighbour of `tuneagent-kdd26` |
| AgentOS, arXiv:2603.08938; Semantic Scheduling, arXiv:2506.12204 | Not followed: by their listings the first is an interface to applications, the second orders requests to a model |
| the survey arXiv:2407.14567 | Not followed again |

## 7. Looked for and not found

- A **paper**, of any venue or none, in which a language model sets a nice value, a CPU weight or a scheduling class of a desktop's processes. What was found is one hobby repository, BrainKernel.
- Any **measurement** of what an LLM's priorities do to the work a user waits for. BrainKernel's repository holds none.
- A language model shown a desktop's **whole process tree**, its **command lines** or its **focus**. BrainKernel shows one process with its parent's name, no command line, and a slot for the foreground that its code fills with the word "Unknown".
- A learned policy or a language model that **places a job the user waits for above one that can be put off**, both running behind the application in front, from what the jobs are.
- A labelled set of desktop jobs a user waits for and jobs that can be put off.
- A successor to SchedCP on CPU scheduling by its own authors. Their later work on resources is AgentCgroup.
- An open copy of Lim & Cho (2007).

## 8. What this search does not cover

Patents were not searched beyond the one query W21. No search was made in a language other than English, in the ACM's or IEEE's own libraries, or in code (GitHub's code search needs an account). Shipped desktops' rules were 14.4's subject and were not searched again. An absence above is of these searches, on this date.
