# The primary texts read in the search for the prior work nearest the claim

Read on 2027-01-01, which is the access date of every source below. Papers and pages were fetched with `curl`, repositories with `git clone`; no request named the project or a person in it. The copies are not in the repository: each is fetched again from its address and checked against its SHA-256.

Fifteen sources, in four kinds of extent, stated for each: **whole**; **in part**, the parts named; **searched**, a search by words over the rest. Lines opening with `>` are quotations. Every quotation in this file, in `candidates.md` and in `proposed-entries.md` was checked by script as a substring of its copy, comparing letters and digits in order, so that ligatures, line-break hyphens and spacing do not count; titles, and wordings of this project put in quotation marks, are not quotations. "PDF p." is the page of the file fetched.

## 1. BrainKernel

- `github.com/mprajyothreddy/brainkernel`, commit `b528c4783f3c756de0ff8e75a9f81259675785a2` (2026-01-04), the head of `main`; 11 commits from 2025-12-30. MIT. `main.py` is unchanged since `84bcd23a053f4493babda3cf3e6a19adcdd09144` (2025-12-30).

| Copy | SHA-256 |
|---|---|
| `main.py` (923 lines) | `58cdbf0c79fd96d5ab6cfc155cae1a38fa2c0db0ce44afc427eb3bc27a3b13a2` |
| `README.md` | `ed08d717637d262756b74046a59f06a64683755c5a2038a603e9269b5e7a3db3` |

- Read: `README.md` whole; `main.py` at lines 1–130, 148–285, 385–560 and 735–923, the rest searched. Not run. The author's thread on Hacker News, item 46435142, read for what the author says of it.

What it says of itself (`README.md`):
> "BrainKernel is a TUI (Terminal User Interface) process manager that uses an LLM to analyze *why* a process is running."

The question to the model (`main.py:464-475`), one process at a time:
> "- Foreground: {fg_name}"
> "- Parent: {deep_ctx['parent_name']} ({deep_ctx['launch_context']})"
> "- If Browser/Chat/DevTool/Media -> IGNORE or LOWER only. (NEVER KILL/SUSPEND)."
> "Return ONLY JSON: {{"action": "ignore|lower|suspend|kill", "roast": "Funny 10-word roast"}}"

What `lower` does: `do_action` calls `nice_process` (`:770-771`), with no confirmation asked, where `suspend` and `kill` ask for one (`:776-801`); `nice_process` sets, on a POSIX system, `p.nice(10)` (`:264`), and on Windows the below-normal priority class (`:266`).

What the code does that the README does not say:
- The one call of the analysis passes the word "Unknown" as the foreground's name, `self.run_smart_analysis(all_procs, "Unknown")` (`:891`), so the prompt never names the application in front. The foreground process is found on Windows only (`get_foreground_pid`, `:272-285`) and is left out of the analysis (`:899`).
- Asked about: the 20 processes that use the most CPU (`:897`), less those below half of a threshold on CPU use (`:905`) and those on a fixed list of system names. The first answer that acts ends the round (`:909-911`).
- A process of a known browser, chat, media, developer or game name never reaches the model: above 60 % of a CPU it is lowered by a rule (`:500-504`).
- The prompt carries no command line, no tree beyond the parent's name, and no other process.
- One direction and one value: nothing is raised.
- The default model is `llama-3.1-8b-instant` on a remote API (`:22`), or a local model through Ollama.
- No measurement, test or labelled case is in the repository.

## 2. SmartOS, the workshop paper

- Goodarzy, Nazari, Han, Keller, Rozner, APSys '21. `https://eric-keller.github.io/papers/2021/smartos_APsys_2021.pdf`, 8 pages, SHA-256 `f2c6c3c66849a0c0f4622dbc07c0deb3ba931c594f34378d25a29a1ce1512552`. 14.3 read another copy of the paper in part (`par.nsf.gov`, `185e8857…`). Crossref's record of the DOI: pages 48–55, 2021-08-24.
- Read: whole; the figures by their captions and the text on them.

> "The goal of this paper is to explore a learning-based approach to resource management in modern operating systems in which the OS automatically learns what tasks the user deems to be most important at that time"
— abstract, PDF p. 1

> "We limited the environment state to the applications' resource usage profiles, whether the applications are foreground or background, and whether the application is a video/audio application."
— §3, PDF p. 3

> "CPU: We used the nice value of -20 for high priority and 0 for normal priority to control CPU allocation."
— §3, PDF p. 4

> "As for the reward, to test the space of a wide variety of user behavior, we created a script that generates user feedback synthetically."
— §3, PDF p. 4

> "Both the foreground and runaway background applications are implemented as stress applications that make intensive equal use of the CPU, memory, and disk I/O, consuming the same resources on the same core in an Ubuntu 20.04 virtual machine"
— §4.1, PDF p. 5

> "SmartOS needs to be tested under realistic use cases, i.e., working with several typical applications."
— §5, PDF p. 7

Its rivals are four fixed rules on the foreground (§4, PDF p. 4). It converged after 400 feedbacks on the four scenarios together (§4.5, Table 1).

## 3. SmartOS, the thesis

- Goodarzy, *SmartOS: Automating Allocation of Operating System Resources to User Preferences via Reinforcement Learning*, Ph.D. thesis, University of Colorado. `https://eric-keller.github.io/thesis/SepidehGoodarzy_PhD_Dissertation_8_2022.pdf`, 72 pages, SHA-256 `153545f9bd59925e4dbdd88cfb2e47ddcd2b68e1d98e037ea3f0568ffd639f50`. The title page prints 2023; the file's name says August 2022.
- Read: the abstract, §2.2, §3.1–3.2, chapters 4 to 6, and the end of §2.1. Searched: chapter 1, the rest of §2.1, §3.3. Not read: the figures.

> "∗ Application command: Application command names were added to a list, and their indexes in the list were used for encoding the command."
— §4.2.2, PDF p. 42

> "The human study in this chapter was designed for data collection, so the SmartOS app did not modify the resource allocations policy on the user's computer."
— §4.2, PDF p. 39

> "In this chapter, a human study with fifteen users was completed."
— §4.4, PDF p. 52

> "The state of the RL Learning model was a continuous vector, identical to the data collected in Section 4.1.2."
— §5.2, PDF p. 55

> "The action of the RL Learning model was a discrete vector, the same as the action in Section 3.2."
— §5.2, PDF p. 55

> "After that, a simulated environment was developed using python, which fed the state data at the time of the report to the RL algorithm model as the input"
— §5.3, PDF p. 61

The actions that count as right for each of the 109 reports were made by the author from the user's text and the resource use (§5.3). Setting priorities on users' machines is named as future work (§6.2).

## 4. ACARS

- Savarimalai, Chellappan, Nidhya, Thomas, Nallathambi, Selvaraj, *Journal of Computational and Cognitive Engineering* 5(2), 321–332, 2026-02-24. `https://ojs.bonviewpress.com/index.php/JCCE/article/download/6664/1842`, 12 pages, SHA-256 `ec5492ec67186d7cf8ee66275c0b2b4ca31f2cfdf30ea4915ec88f61b44f2bd4`. Crossref's record of the DOI agrees.
- Read: whole, but for the figures.

> "F(p) = [process_name, command_arguments, thread_count, process_age, parent_process_name, user_id, cpu_usage_percent, memory_usage_mb, io_read_rate, io_write_rate, network_bytes_total, syscall_frequency, time_of_day, system_cpu_load, system_memory_free, user_input_recent, queue_wait_time, response_time]"
— §5.1, PDF p. 5

> "The proposed scheduler employs a hierarchical four-tier queue system: Q_interactive for latency-critical applications (web servers, GUI applications), Q_standard for regular computational workloads (compilation, database operations), Q_background for CPU-intensive tasks (ML training, video encoding), and Q_system for system services and cleanup operations"
— §4.1, PDF p. 4

> "The ACARS framework was evaluated using a Python-based implementation with a synthetically generated dataset."
— §6, PDF p. 7

> "The dataset comprised 50,000 process samples uniformly distributed across five categories"
— §6, PDF p. 7

How a name or an argument enters the classifier is not said, and its table of what places a process (Table 1) holds CPU, I/O, memory, network and system-call figures alone. The gains it reports are of its own Python implementation; no kernel is named as having run it. Numbers in it disagree with one another: the abstract's "up to 42.2% responsive time reduction" on interactive work is "42.2–7.4 ms" and 82.5 % in §7.3.

## 5. CogniOS

- `github.com/devlup-labs/CogniOS`, commit `47ee6a1abc589b82a609ddec3766da41d36fd733` (2026-12-29), the head of `main`; 432 commits from 2026-06-12. MIT.

| Copy | SHA-256 |
|---|---|
| `README.md` | `ec450a219dbc1b1b3d69917faf458fe3d5b70c209efb6a0343a704d0cc8d813a` |
| `focusos/policy.py` | `ccc54faa583dc004e1f62125df9afcfdd88d34c86a69e47914eeb6302e3f4e6b` |
| `focusos/optimisation.py` | `b2a5c37fa10f59cf6db34b9e4d2f910c120193955ec0ec1a123f99d53000b1fa` |
| `focusos/state_manager.py` | `961da903eee1d51960d5ec2d7d66ccc712df1cf8fd2dd0009c6bf3406fa61fd7` |
| `focusos/models/classifier.py` | `6ff861d2f028b58c49b1cff4fa935e142f89c993786415a72804be91746ff321` |
| `focusos/rules/process_vocab.py` | `2a961798b2902505a87e51652f0f232d808b2ffb50fe6fffb0964c83f9b74cc6` |
| `focusos/rules/rule_engine.py` | `cf1f0630d9e30d540350e8351a66510b3823a119eb72d7605f5cc68a1e93859e` |
| `docs/FOCUSOS_PROJECT_REPORT.md` | `36fcc97ea3e54339bd49f94d38211eafa2a1273e5f0e6bbdd8f0c29a3d751d74` |

- Read: `README.md` to the command list; `policy.py`, `classifier.py`, `process_vocab.py`, `rule_engine.py` whole; `optimisation.py` from line 100; `state_manager.py` from line 60; the report's §1, §3.2, §10 to §12; `cognios_as_daemon.py` at lines 307–370. The rest searched. Not run.

> "**Optimizes** scheduling responsiveness under CPU contention by dynamically adjusting Linux `nice` values (`-10` to `+7`) for foreground vs. background processes"
— `README.md:36`

> "An **XGBoost** model over 22 telemetry features (classes: `idle`, `browsing`, `coding`, `video_call`) adds evidence and takes over only when no process signature is strong."
— `README.md`, "FocusOS"

The values are a fixed table by workload (`policy.py`): in a compilation, −10 to the processes of the build and +7 to every other that is not protected, the editor included (`optimisation.py:145-192`). The model's features are of the whole machine, with three flags for whether an editor, a browser and a compiler run (`classifier.py`, `FEATURE_COLUMNS`). The language model explains and sets nothing: the nice values are set in `optimisation.py` alone, from the table. The focused window's title is read in `focusos/collector.py:53-54`; where it goes was not followed.

## 6. scx_llm

- `github.com/clairesrc/kernel-scheduler-llms`, commit `1f56b3b8c5c687a10bf7b2f71e08e74bb0aabb17` (2026-02-22), its only commit. `README.md` `7bc17d5fe7eaf0b1941456bee74c87a521271c1c7423d17d771f484e9b9db48a`; `src/llm.rs` `58aec0bd7f0c9a115329643603f48c88b85ddc6572bd741f5df52c4608341336`.
- Read: `README.md` whole; `src/llm.rs` to line 200; the rest searched. Not run.

> "Rules: balance load across CPUs, prefer prev_cpu for cache affinity,"
— `src/llm.rs:100`

The model is given each waiting task's PID, name, last CPU and weight (`:10-15`) and answers a CPU and a time slice of 1 to 20 ms. The README gives a scheduling latency of "5,000–30,000 milliseconds".

## 7. MorphSched

- Zhang et al., arXiv:2611.08509v1, 2026-09-27, the only version; no comment or journal line. `https://arxiv.org/pdf/2611.08509`, 15 pages, SHA-256 `39756fe581ad22e58f1eba2a90ca9cd444de068bded42509d5d63dc28debee5f`.
- Read: the abstract, the opening of §1, part of §4.2 with its Figure 4, the set-up of §6, §6.8, §7 to §9. Searched: the rest.

> "MorphSched synthesizes a "Safe Redis latency scheduler" that classifies only redis-server as the target, only stress-ng/stress_cpu workers as background interferers, and all remaining tasks as OTHER."
— §6.8, PDF p. 13

> "Our evaluation focuses on one foreground target colocated with one background interferer."
— §7, PDF p. 13

> "MorphSched improves the primary foreground metric over EEVDF by 26.5% on average and up to 87.3%."
— abstract, PDF p. 1

The targets are Redis, Nginx, memcached and Sysbench; which is the target is given with the workload (§6).

## 8. Polymorph

- Sysman, Liargkovas, Zussman, Zengin, Hedesiu, Franke, Eilam, Kaffes, Cidon, arXiv:2611.23644v1, 2026-11-18, the only version, marked "Preprint." `https://arxiv.org/pdf/2611.23644`, 15 pages, SHA-256 `5436cc5ef6c475017da92d84b9b15d517c4186d5152d0e3d6b7cd839757b72b3`. Liargkovas, Franke and Kaffes are authors of LumOS and TuxBot, both on file.
- Read: the abstract, the first part of §1, the opening of §5, §5.3, the set-up of §6.2, §7, §8, part of Appendix A. Searched: the rest.

> "In Polymorph, an agent writes the policy and the tuner once, and importantly, no LLM is called during the online loop."
— §5, PDF p. 6

> "The tuner reads only system counters, never the application's latency or throughput"
— §5.3, PDF p. 7

Three numbers of one sched_ext policy are switched among three settings: the queue's scope, the boost at a wake-up, the slice. Server workloads on one machine of two 14-core processors, each pinned to 11 CPU threads (§6.2).

## 9. AgentCgroup

- Zheng, Fan, Fu, Yang, Zhang, Quinn, arXiv:2602.09345v3, 2026-07-22 (v1 2026-02-10). `https://arxiv.org/pdf/2602.09345`, 8 pages, SHA-256 `535ea6b9d278dd3a83c653212a1e108a320816f6752c6a2bfb9d2477ad7b9cee`. Zheng, Zhang and Quinn are authors of SchedCP.
- Read: the abstract, part of §1, §5, §6, the opening of §7. Searched: the rest.

> "before each tool call, the agent may declare its expected resource need via an environment variable (e.g., AGENT_RESOURCE_HINT="memory:high" for a test suite, "memory:low" for a file read); the wrapper maps these to per-tool-call memory.high limits."
— §5, PDF p. 6

> "On CPU, AgentCgroup uses sched_ext [15] to maintain per-workload and per-tool-call metadata in BPF maps, prioritizing latency-sensitive tool calls"
— §5, PDF p. 6

The evaluation replays memory traces; the session of high priority is fixed by the authors (§6, PDF p. 6–7). No CPU result is reported in §6.

## 10. zapOS

- Durg et al., arXiv:2612.26896v1, 2026-12-16, the only version. `https://arxiv.org/pdf/2612.26896`, SHA-256 `6ba5009ef96e989d524364f32aebd54d54469c20c5c88758f6b6e5f4b7ac698d`.
- Read: the abstract (on arXiv's page), the passages on coding agents and Table 1 (PDF p. 10–11), the list of scheduling policies in the appendix. Searched: the rest. **Not read as a paper.**

> "SPRF favors steps that have consumed little CPU time and ranks the rest by their predicted remaining time, estimated from the CPU time of prior runs of the same command."
— PDF p. 10

## 11. LFS

- Ro, Zhang, Arun, Kim, Lin, Rossbach, Wang, Akella. `https://daehyeok.kim/assets/papers/lfs-nsdi27.pdf`, an author's copy, 19 pages, SHA-256 `c340fcb15d126400fe4bd73c7e5408920622d5e0c40126b63f2d0b6a2d1ec1a5`. That author's publications page lists it for NSDI, May 2027; the copy prints no venue.
- Read: the abstract, the first page of §1, the opening of §3, Table 2, part of §6.4. Searched: the rest.

> "a framework that synthesizes CPU scheduling policies directly from a user-specified objective"
— abstract, PDF p. 1

Its inputs are counters of `task_struct`, `perf` and `sysinfo` (Table 2, PDF p. 6); "user" is the operator who writes the objective.

## 12. App Standby Buckets

- Google, Android Developers. `https://developer.android.com/topic/performance/appstandby`, "Last updated 2026-12-24 UTC.", SHA-256 of the page `ae30934d502346fe34685c6b3c5f4c90f239c1f6747b0675c6ae8a531a72376f`. 14.3 read the page of 2026-12-16 (`vendor-docs.md` B7).
- Read: from the opening to the restrictions of the restricted bucket.

> "The system might rely on a preloaded app that uses machine learning to determine how likely each app is to be used, and assigns apps to the appropriate buckets."

> "In particular, the bucket determines how frequently the app's jobs run and how often the app can trigger alarms."

## 13. "ML Engine for Linux Scheduler"

- Anusha G H et al., Quest Journals, *Journal of Software Engineering and Simulation* 9(7), 2023, 20–29. `https://www.questjournals.org/jses/papers/Vol9-issue-7/09072029.pdf`, SHA-256 `2c6d140db56d0cbefac40385a617e3a184424513cd052f5f997db101c4b9e001`.
- Read: whole, but for the figures, the end of the future work and the references.

> "In our case, we have dismissed columns such as process ID, process name which do not contribute to the scheduling methodology."
— §V, PDF p. 6

It sorts processes into three classes; the nice value is an input. No scheduler is run with it.

## 14. Evans et al., 1993

- Evans, Clarke, Singleton, Smaalders, "Optimizing Unix Resource Scheduling for User Interaction", USENIX Summer 1993. `https://www.usenix.org/legacy/publications/library/proceedings/cinci93/full_papers/evans.txt`, 1,044 lines, no page numbers, SHA-256 `a7e7434fa47fc8a4e07c3187ac33859d7442c09694260fb02610b6331683bd27`, the copy 14.3 read.
- Read: whole, but for the references.

> "The driver marks this process as interactive, boosts its priority and gives it a large nice value (-20)."
— §4.2

> "Secondly, the prototype kernel transfers the interactive status of a session leader (typically a shell) when another process group becomes the controlling process group for the attached terminal."
— §4.2

> "This allows users to place jobs such as make, etc. in the background to reduce their impact on the rest of the system, or leave them in the foreground and maintain their high priority as long as the keyboard focus remains in that window."
— §4.2

Measured on a SparcStation IPX with 16 MB under Solaris 2.2 (§5.3): the script of window tools took 56 s beside a background `make` where the unchanged system took 89 s (Table 1).

## 15. RSIO

- Zheng, Nieh, SIGMETRICS '10. `https://www.cs.columbia.edu/~nieh/pubs/sigmetrics2010_rsio.pdf`, SHA-256 `f3bb7d73584d64da50900e5beefd5d8169921273b933d2c74168c10cfd80a39f`, the copy 14.3 read. Crossref's record of DOI 10.1145/1811039.1811069: pages 263–274.
- Read: the abstract, §1 to §3.1, part of §3.2, the end of §8, the opening of §9 and of §9.2. Searched: the rest.

> "RSIO automatically identifies processes involved in a user interaction and boosts their priorities at the time the interaction occurs to improve system response time."
— abstract, PDF p. 1

> "Using input focus can work well, but may also unintentionally raise the priority of non-interactive applications, for example, if the user leaves the mouse focus on a window running a compute-intensive batch application."
— §2, PDF p. 2

> "If a process becomes an activated handler or cohandler for a RSIO I/O channel, it is assigned a priority bonus of 10 until it is deactivated."
— §8, PDF p. 8

## Fetched or opened, and not counted as read

- **TideSand**, arXiv:2611.31118v1 (`94338ea375c2f96b24b2520742e43a1712335b9d71f8752a0eb6dff4a33d727d`): the abstract and two passages on its controller copied from AgentCgroup, by which a call's class, derived from the call, sets its CPU weight (PDF p. 16).
- **KernelOracle**, arXiv:2505.15213 (`63cfec14802ae420afc3315482a4e614a5f5fff59332da159a7f1eddc72e8dc1`): fetched, not opened.
- **Etsion et al., 2004**: the address 14.3 used answered "Not Found". Not read again, so no entry is proposed. **Etsion et al., 2006**, **Redline** and the other papers 14.3 read were not fetched again, to keep to about a dozen sources.
