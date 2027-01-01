# Check of `docs/related-work.md` against its sources

2027-01-01. The document was read as it stands in the working tree, 79 lines, not committed. Each of its cited entries of `docs/references.md` was read whole, with the search records of sub-tasks 14.12, 14.4 and 14.3 and this project's documents it points to. Line numbers are the document's, unless another file is named. Findings 1 to 21 must be mended before the commit; 22 to 34 are smaller.

## Says more than the source bears

1. **Line 33: "What no rule above reads is which of two jobs behind the focused window the user started and which a timer started."** system76-scheduler, above at line 25, reads this for a job its name list does not hold. Its entry: "`include cgroup="/system.slice/*"` under `system-services`", nice 12, and a process nothing assigns gets `background`, nice 6. A system timer's unattended upgrade is in neither the name list nor the exceptions and runs as a system service, so it gets 12, where a training run typed in a terminal behind the focus gets 6. Line 25 itself says the daemon reads a cgroup. `docs/daemon/combined-rule.md` §4 rests its clause on a process under the system's service manager on this same profile. The sentence holds only for the names the list carries (`make`, `7z`, `apt`), which are given one value whoever started them.

2. **Line 41: "In all of these the model's output is a scheduler, a policy or a parameter for the machine, for a workload that is given; which work is the target comes with the workload."** Four members of the group do not fit.
   - AgentCgroup: the model declares the need of its own next tool call, mapped to "a memory limit of the call's cgroup"; "The model speaks for its own work and judges no other program" (`agentcgroup-arxiv26`).
   - Jadhav et al.: the model makes the decisions of an HPC queue, as line 37 says. That is neither a scheduler, a policy nor a parameter.
   - AKTS: the agent "recognizes a workload regime" from telemetry (`akts-arxiv26`). The regime is read and not given.
   - Kgent: its entry names no workload.

3. **Line 41: "This work shares with them the model kept out of the scheduler's path for each decision."** `jadhav-arxiv25`: "the only work in this line that puts the model *in* the decision path". "Them" includes it, from line 37.

4. **Line 13: what BrainKernel's model is given.** The document lists the name, the CPU, memory and disk use and the parent's name. The prompt also carries how the process was launched: `- Parent: {deep_ctx['parent_name']} ({deep_ctx['launch_context']})`, quoted in `search/primary-reads.md` §1. In `main.py` at the commit cited, `launch_context` is `"User"` where the parent's name is in `USER_LAUNCHERS`, which holds `bash`, `zsh` and `fish`, and `"System"` otherwise (`:103-106`, `:401`). The prompt also carries a description of a known program, a mark for one the code lists as bloatware, the running time and the count of violations (`:448-470`). So the nearest prior system tells its model whether a shell started the process, which is close to what this work asks. The entry `brainkernel` leaves it out as well.

5. **Line 37: three statements of SchedCP that its entry does not carry.** The gap ("a kernel's policy cannot understand what an application needs"), the "profiling tools", and the "1.79× total improvement over EEVDF on a kernel compilation" are not in `schedcp-mlsys25`. Sub-task 9.12's record has all three, from v4 (`_dev/research/jioh/task-9.12-related-work-prose/search/S1-literature.md`, S1-12). The entry is what lacks them.

6. **Line 37: "Kgent synthesizes kernel extensions from natural language".** `kgent-ebpf24` gives the title, the line of work and the authors' spellings, and nothing of what Kgent takes as input. The same 9.12 record bears it (S1-13). The entry lacks it.

7. **Line 29: "On Linux a program or its unit sets a scheduling policy and a nice value for itself [man-sched]".** The entry is of `sched(7)`: the policies, who may set them, inheritance, autogrouping. It says nothing of a unit.

8. **Line 29: Game Mode, stated in the present with no note of the deprecation.** `gamemode-docs`: "Carry the deprecation note wherever these APIs are cited: 'The Game Mode APIs are deprecated in Windows 10, version 1809 and later.'" The exclusive CPU sets are taken from those APIs' pages.

9. **Line 31, the heading "Proposed: the focus, with the nice value as the lever".** RSIO stands under it and is neither. Its entry has it find a process "from its accesses to the keyboard, mouse, audio and network", and `search/primary-reads.md` §15 gives its lever as "a priority bonus of 10" under the O(1) scheduler.

10. **Line 11, the heading "A model that sets a process's priority by what matters to the user".** Of the four systems under it only SmartOS does this.
    - BrainKernel "looks for a process that misuses the machine … and not for the work the user waits for" (`search/candidates.md`).
    - ACARS's types "are of workload … and not of who waits" (`savarimalai-jcce26`).
    - In CogniOS the model "explains and sets nothing" (`cognios`), as line 19 says.

11. **Line 45: "their operators report on them", with the maintainers' slides as the first case.** `schedext-lpc24`: "A self-report: the slide names neither the operator of those machines nor a method."

12. **Line 51: "MLFQ sorts tasks by how they use the CPU [ostep, corbato-sjcc62]".** `corbato-sjcc62` is on file as the source for how the original differs: "Initial placement is **by program size**, not at the top queue", and the classification depends "on performance and program size" (p. 342).

13. **Line 51: CFS and EEVDF in one sentence, "the eligible task with the earliest virtual deadline run next".** That is EEVDF alone. CFS "always tries to run the task with the smallest p->se.vruntime value" (`linux-sched-cfs`), and lag is in the EEVDF entries alone. The sentence also stands as a case of what a scheduler infers from behaviour, and the CFS entry quotes "has no heuristics whatsoever".

14. **Line 51: `lavd-ossna24` cited for scx_lavd's design.** Its role is Min's reported figures from traces of games, "Cited for the game of the earlier dataset". The design and its motive are `scx`'s. The citation-tier rule: "do not cite outside the role."

15. **Line 57: "Each maps a state a person has formalised to actions, and is trained for its workload [decima-sigcomm19 §7.4; firm-osdi20; park-neurips19 §3.3]".**
    - No entry of the three says a person formalised the state.
    - Decima's entry gives §7.4 for the seconds of a training iteration alone.
    - Park's gives §3.3 for the gap between simulation and reality. Park is a platform and maps nothing itself.
    - FIRM's entry does not say it is trained for its workload, and 9.12's record says otherwise: trained "on the Train-Ticket benchmark" and evaluated "on the DeathStarBench benchmarks" (S1-07, p. 13).

## Wrong against this project's documents

16. **Line 5: the model "gives each process a nice value".** `docs/daemon/llm-conditions.md` §3: "the processes the LLM moves away from the default, each with a nice value"; a process not named is at its default. `docs/research-claims.md` §1: "gives the processes it moves a nice value".

17. **Line 72: "the two shipped rules the claim is stated against".** One of the two is shipped. The whole-app focus rule is written for this work: `docs/daemon/catalogue-and-ground-truth-conditions.md` counts it among "The two rules written here", and `docs/daemon/combined-rule.md` §9 fixes it. `docs/research-proposal.md` calls it "a rule of the kind two desktops ship". Lines 5 and 69, "the rules desktops ship", lean the same way.

18. **Line 7: which search each section rests on.**
    - Section 3's first paragraph, Kgent to AKTS, rests on reads of September and October 2026 by its entries' status lines. The search of 2027-01-01 found only the second paragraph's sources.
    - In section 2, Evans et al. and RSIO were read on 2027-01-01, and the sources on ananicy-cpp, CachyOS, macOS, Windows and Feral GameMode mostly in September and October 2026. The readings of 2026-12-19 named there cover system76-scheduler, uresourced and systemd.
    - Of sections 4 to 6, `asa-arxiv25` was read in full in its second version on 2027-01-01.

19. **Line 29: "the passage the ground-truth criteria rest on".** They rest on two. `docs/workload/ground-truth-criteria.md` §2: "The division is taken from two of them", `app.slice` and `background.slice`. The document quotes the second alone.

20. **Line 27: "every job typed in one starts there", at nice −4.** `docs/daemon/catalogue-and-ground-truth-conditions.md` §3 makes the exception, "`7z` apart", and `docs/research-claims.md` §5 says "every other job typed in one". The `7z` archive has nice 16 and `SCHED_IDLE` from the instant of its start.

21. **Line 76: "One paper not read."** `search/candidates.md`, "Seen and not read", lists about twenty more. Those nearest the claim are missing from section 8:
    - "Capturing and Predicting User Frustration to Support a Smart Operating System" (IUI '23 Companion), by SmartOS's group; Crossref's record alone was seen.
    - SchedAgent, a thesis whose PDF answered 403.
    - TideSand, which sets a CPU weight by the class of an agent's tool call; the abstract and two passages were read.

## Smaller

22. Line 7 and section 8 do not say that the desktops' shipped rules were not searched again on 2027-01-01 (`search/search-log.md` §8). The third item of section 7 rests on the search of 2026-12-19 for them.
23. Line 70: no query of the search of 2027-01-01 names a labelled set. What bears the item is `_dev/research/jioh/task-14.3-ground-truth-criteria/search/os-literature.md`, Part E, three web searches, which the document does not name for it.
24. Line 78: 14.3 read more papers that have no entry, among them Vertigo, ULE and "Customer Appeasement Scheduling" (`os-literature.md`, A7, A8, A10). The line reads as the whole list.
25. Section 8 and sections 1 and 3 are silent on two sources the search read and placed: scx_llm, a language model in the path of every decision, and Android's App Standby Buckets, a deployed learned judgement of which application matters (`search/candidates.md`).
26. Line 33: "a job the user waits for from one put aside". Under the criteria a job "the user started and left running" is waited for as well (`ground-truth-criteria.md` §1), so the `make` Evans et al. do not raise is, in this project's terms, a job waited for.
27. Line 27: "A catalogue gives every run of a program one value." Upstream Ananicy's rules can be narrowed by the command line (`ananicy`). The sentence is true of CachyOS's catalogue under ananicy-cpp.
28. Line 27: the counts 15,813 and 13,528 stand with no commit or date. The entry: "any recount must carry its own commit and date".
29. Line 39: AgentCgroup's agent "declares before a call"; the source has "may declare". "By three of LumOS's and TuxBot's authors" and "by three of SchedCP's authors" read as the whole author lists, which are nine and six.
30. Line 45: sched_ext "brings the same", after "delegates the kernel's scheduling decisions to userspace agents". `schedext-docs` speaks of a BPF scheduler that is loaded, not of userspace agents.
31. Line 47: that a program "with the right" may set the two values is `man-sched`'s. `docs/data-contracts.md` §7 does not state it.
32. Line 53: "Behaviour does not say who is waited for" is this project's inference and is not marked as one.
33. Line 13: "hobby project" is the search log's word. Neither the entry nor the repository's README says it. That `lower` sets nice 10 on a POSIX system alone is left out.
34. Line 51, "it was moved by gaming workloads": the entry has "motivated".

## The four things of section 7

No source the search read or listed does one of the four, as they are worded. The nearest to each:

- **A measurement of a language model's priorities on work that is waited for:** MorphSched measures a scheduler a model wrote, on a server target given to it. BrainKernel measures nothing.
- **The whole tree, the command lines and the focus:** SchedCP's agent starts "from process name and commands" of the workload it is given (9.12's S1-12, v4 p. 4), not of a desktop. BrainKernel: finding 4.
- **Beside the rules desktops ship:** none. SmartOS, which is no language model, is set beside four fixed focus rules.
- **A labelled set:** the SmartOS thesis has 109 reports whose right actions its author made from the user's text. They are not jobs labelled waited for or able to be put off.

The scope sentence, "to our knowledge, in the literature and the public repositories searched through 2027-01-01", is borne, once section 8 states what finding 21 names.

## Checked and found right

- **Ids.** Every id in square brackets has one entry in `docs/references.md`, `ostep`, `corbato-sjcc62`, `eevdf-tr95`, `linux-sched-eevdf`, `linux-sched-cfs` and `lavd-ossna24` among them. The sources named with no id, all in section 8, are said there not to be cited.
- **Quotations.** The quoted passages were compared by script, letters and digits in order, with `docs/references.md` and the search's records, and all were found. They were not compared again with the copies of the sources.
- **Entries' warnings.** Those of `brainkernel`, `smartos-apsys21` and `savarimalai-jcce26` on what may not be written are kept, and no number of ACARS is given. `asa-arxiv25`'s, that recognition has been measured before, is kept.
- **Sources stated as their entries have them:** SmartOS and its thesis, ACARS, CogniOS, uresourced, system76-scheduler but for line 33, Evans et al., Vulcan, TuneAgent, TuxBot, LumOS, MorphSched, Polymorph, ghOSt, the two LPC 2025 abstracts, SteamOS, LAPS.
- **This project.** The catalogue on the twenty job entries, but for finding 20; EEVDF as what the simulator models; the package upgrade under both labels; the combined rule as a reference. Every path pointed to exists, and so does the tag `docs-before-14.12`.
- **Register.** The header has its form. No story of the change of direction, no argument against an alternative that is not about a source, nothing of 박이안.

## Not checked

No source was fetched again. Of the copies in the repository only BrainKernel's `main.py` was opened, its SHA-256 equal to the entry's, and system76-scheduler's two configuration files were searched.

**Not yet: 21 findings must be mended before it is committed.**

# Second reading, after the mending

2027-01-01. The document was read whole as it stands in the working tree, 86 lines, not committed, against `docs/references.md` at `dc1c13c4`. Line numbers are of this text. The section above stands as it was written and is of the earlier text.

## The twenty-one

Twenty are mended, each by a sentence its entry or a document of this project bears. Finding 12, on the multi-level feedback queue, is mended in its own sentence, and what it says now stands against the sentence before it: finding 2 below. The closing paragraph of section 2, new in place of finding 1's sentence, says one thing that is wrong: finding 1 below.

## To be mended

1. **Line 39: "The combined rule of this work is built from them — system76-scheduler's list and its conditions, with a clause on an interactive shell".** "Them" are the four just named, a name, the focus, a cgroup and the terminal's foreground group. The combined rule reads neither of the last two. `docs/daemon/combined-rule.md` §11: "The controlling terminal of a process, its cgroup and the path of its executable: the snapshot carries none of them." And not all of system76-scheduler's conditions are taken. §5, "Left out of the base": "the conditions on a cgroup path: `session-services`' two, and `system-services`, nice 12, whole." A system's service is read from the chain of parents instead, which §4 calls design.

2. **Line 57: "What a scheduler infers of a task by itself it infers from how the task runs."** The paragraph's own members do not all fit: "the original placed a program first by its size", and scx_lavd's estimate takes the task's weight, which is set and not observed (`scx`). CFS, by the quotation there, has no heuristics. The sentence stood in the first text and the first reading did not report it.

## Smaller

3. Line 11: of the sources of section 3's first paragraph and sections 4 to 6, only LAPS is said to have been read again on 2027-01-01. SchedCP's v4 and the kept copy of Kgent were as well, by their entries' status lines.
4. Line 85: App Standby Buckets as "a deployed learned judgement". The page says the system "might rely on a preloaded app that uses machine learning" (`search/primary-reads.md` §12).
5. Line 85: "Read and not cited" leaves out "ML Engine for Linux Scheduler", read whole but for its figures, the end of its future work and its references (`search/primary-reads.md` §13).
6. Line 82: the rules desktops ship "rest on the search of 2026-12-19", where line 10 says, rightly, that the sources on ananicy-cpp and CachyOS were read earlier.
7. Line 63: Decima sets "an upper limit on the number of executors" (`decima-sigcomm19`), not how many a job gets.
8. Line 57: that the textbook's queue lowers a job which has used up its allotment is Rule 4's. The entry `ostep` says only that the rule "counts the allotment across a job's bursts".
9. Line 47: Kgent, AKTS and Jadhav et al. are covered by the paragraph's first sentence alone. Nothing said there is false of them.

## Checked and found right

- **BrainKernel, line 19,** against the entry and `main.py:103-106`, `:398-407`: the list, "User" and "System", the direct parent alone, the compiler under `make`. The prompt's other parts, a description and the marks for bloatware and for a program killed before, are in the entry and not in the document.
- **system76-scheduler, line 31:** nice 0, 6 and 12 as the entry has them. The comparison holds for a job of a user's service too, which `session-services` puts at 9.
- **The quotations.** All were compared by script with `docs/references.md`, and the three of SchedCP and the one of Kgent with the copies as well, whose SHA-256 are the entries': all found.
- **Section 3's closing paragraph, member by member:** "In none of these" holds of all eleven. What is said of the writers holds of SchedCP, Vulcan, MorphSched and Polymorph; of the tuners, of TuneAgent, TuxBot and LumOS; of AgentCgroup, as its entry has it. AKTS, TuxBot and Polymorph each state the model out of the path.
- **Sections 4 to 6** but for the above: the slides that name no operator, CFS and EEVDF each by its own quotation, lag by the 1995 report, `lavd-ossna24` no longer cited, Park as a platform, the premise of line 59 marked as one.
- **Section 7's first paragraph,** each clause against its entry. "A focus rule of the kind two desktops ship" is borne by Pop!_OS and Fedora Workstation.
- **Section 8** against `search/search-log.md`, `candidates.md` and `primary-reads.md`, and the three web searches of Part E: right but for 4 to 6.
- **Ids.** Every id in square brackets has one entry.

**Not yet: 2 findings must be mended before it is committed, lines 39 and 57.**
