# Docs index

> Status: normative · Created 2026-08-27 · Updated 2027-01-01

Every document under `docs/`, and what each answers: the reading paths first, then one section per area, then the whole index as a table with each document's status. `docs/` holds prose for people; what a program reads lives with the program (`CLAUDE.md`, "Docs").

The statuses: **normative** (states what is; kept current) · **draft** (the content is real, the form not final) · **record** (append-only history, never rewritten) · **memo** (a point-in-time note, never rewritten; a later fact is appended as a dated correction). The research guidebook's README and its two volumes carry no status header; the table gives for each volume the state its README lists, 완성 (complete).

## Reading paths

| Who | Read, in order |
|---|---|
| a new member | [background-guide](background-guide.md) → [research-proposal](research-proposal.md) → [research-claims](research-claims.md), with [terminology](terminology.md) beside them. For scheduling never met before, [the research guidebook's volume 1](guidebook/vol-01-systems-and-scheduling.md), in Korean |
| 인경민, building the simulator | [background-guide](background-guide.md) → [simulator-guide](simulator/simulator-guide.md), which gathers the asks of the first four [memos](#memos-memos) as well → [data-contracts](data-contracts.md) §4, §7 and §9 (the workload file, the schedule, the trace) → [interpretation-contract](simulator/interpretation-contract.md) |
| working on the dataset | [background-guide](background-guide.md) → [`dataset/README.md`](../dataset/README.md) → [building-plan](workload/building-plan.md) → [ground-truth-criteria](workload/ground-truth-criteria.md) → [archetype-plan](workload/archetype-plan.md) → [measurement-overview](workload/measurement-overview.md) → [grounding-sources](workload/grounding-sources.md), with [data-contracts](data-contracts.md) §2 to §4 (the library, the timeline, the workload file) beside them. To add a source: the contributor recipe in [references](references.md) |
| working on the daemon | [background-guide](background-guide.md) → [`daemon/README.md`](../daemon/README.md) → [combined-rule](daemon/combined-rule.md) → [llm-conditions](daemon/llm-conditions.md) → [catalogue-and-ground-truth-conditions](daemon/catalogue-and-ground-truth-conditions.md), with [data-contracts](data-contracts.md) §4, §5, §7 to §9 and §11 (the process table, the process list, the schedule, the daemon's record, the trace's line for an ended process, the command line) beside them |
| working on the harness | [background-guide](background-guide.md) → [`harness/README.md`](../harness/README.md) → [metrics](harness/metrics.md), with [data-contracts](data-contracts.md) §4, §7 to §9 and §11 (the workload file, the schedule, the daemon's record, the trace, the command lines) beside them |
| writing the paper | [background-guide](background-guide.md) → [research-proposal](research-proposal.md) → [research-claims](research-claims.md), whose §6, what is not claimed, names the document that states each limit in full → [metrics](harness/metrics.md) → [related-work](related-work.md), with [terminology](terminology.md) beside them; then [references](references.md), for the form and the role of each citation. Why a thing was decided is in the specs with their dated amendments, `_dev/docs/spec/jioh/`, and in the records and changelogs of the sub-tasks, `_dev/research/jioh/`; the archived decision sessions, memos and records are in `_dev/archive/` |

## Research

What the project asks, what it claims, how it is placed, and the onboarding.

- [background-guide.md](background-guide.md) — the onboarding of any reader, self-contained: the problem in one story, what Linux can do if told, what ships today, the idea, the experiment, the dataset, what is claimed, who builds what and what to read next
- [research-proposal.md](research-proposal.md) — what the research asks and why the question is open, the idea, the experiment and why it is built as it is, what the work adds, what remains
- [research-claims.md](research-claims.md) — the claim in its two forms and what counts against it, the shapes it is of, the rules the LLM is set beside, the five questions — harm, reading, effect, delegation, time — what was seen before the fixing, and what is not claimed
- [related-work.md](related-work.md) — the work this research is set beside: a model that sets a process's priority, the rules desktops ship and the rules proposed, language models for kernel policy, mechanisms that make policy replaceable, what a scheduler infers from behaviour, learned schedulers; where this work stands, and what the searches did not cover
- [references.md](references.md) — what we cite, in what form, for what claim; the rule by which an id is minted, and what each kind of source may support
- [terminology.md](terminology.md) — what our words mean, each with the document that fixes it, and the Korean the team speaks where a term has one

## Data contracts

- [data-contracts.md](data-contracts.md) — every format by which the dataset, the daemon, the simulator and the harness talk to one another, each with an explained example: the library's entry, the timeline, the workload file with its process table, the process list, the schedule, the daemon's record, the trace, the command lines; how they connect, how a frozen contract is changed, and every change by its date

## Simulator (`simulator/`)

- [simulator/simulator-guide.md](simulator/simulator-guide.md) — the brief for 인경민 of what the EEVDF simulator must do: the invocation, the workload file, the machine and the kernel followed, the schedule, the trace line by line, each fact with the place that fixes it; which sentences of the memos a later source has replaced; what is his to decide and what no contract decides, marked open
- [simulator/interpretation-contract.md](simulator/interpretation-contract.md) — what each instruction and each channel of a workload file means, and how the simulator turns the file into scheduled threads

## Daemon (`daemon/`)

What each of the seven conditions does, in three documents.

- [daemon/catalogue-and-ground-truth-conditions.md](daemon/catalogue-and-ground-truth-conditions.md) — the three conditions that are neither an LLM nor a rule written for this work: the Linux default; the CachyOS catalogue — what is followed and at which version, how a process gets its rule, what it gives on the dataset's applications and jobs, and where the condition differs from ananicy-cpp on a running machine; the ground truth
- [daemon/combined-rule.md](daemon/combined-rule.md) — the combined rule and the whole-app focus rule, the two rules written here: the clauses and their order, what each reads and rests on, the name list, the knobs and the 150 settings, what fixing means
- [daemon/llm-conditions.md](daemon/llm-conditions.md) — the two LLM conditions: what the LLM is told and what it is not, the snapshot as it is sent, the form of an answer, what an answer may change, which answer is applied, an answer with a fault, the store of answers; the fixing of the wording on 2026-12-29, what it was tried on and what that does not show; the two forms of an answer timed

## Workload (`workload/`)

How the dataset is composed, labelled, measured and grounded. Beside these documents: the licences, `LICENSE` (the code, MIT) and `dataset/LICENSE` (the dataset's data, CC-BY-NC-SA-4.0); the registry of the sources the dataset derives from, `dataset/sources.yaml`; the releases that hold each measurement campaign's raw records, `dataset/meas-releases.yaml`; the map of the measurement tools, [`dataset/tools/meas/README.md`](../dataset/tools/meas/README.md).

- [workload/building-plan.md](workload/building-plan.md) — how a file of the dataset is composed: the lists and what an entry holds, the rule that gives the files, the timing, the desktop record and how it is joined to the measurements, how an application and a job are replayed, the seed and a draw by key, the bytes and the names, and the limits of files made this way
- [workload/ground-truth-criteria.md](workload/ground-truth-criteria.md) — the rule that labels a heavy job as waited for or as one that can be put off: what a label states, the division's one source (`systemd.special(7)`), the rule applied to how a run was started, what establishes a label, what the parts the source does not state rest on and which are design, and the sources that agree
- [workload/archetype-plan.md](workload/archetype-plan.md) — how one kind of program is specified and grounded in the library, how an entry becomes tasks of a workload file, and the library's 32 entries
- [workload/measurement-overview.md](workload/measurement-overview.md) — how the library's values are measured: which programs, what each job runs and why, how a run becomes a carried value or a replayed recording, the stability rule and its exceptions, the checks, the literature, what the values claim
- [workload/grounding-sources.md](workload/grounding-sources.md) — which kind of source may justify which kind of claim about the dataset, and what each source the dataset cites gives it

## Harness (`harness/`)

- [harness/metrics.md](harness/metrics.md) — every number the project reports. Fixed on 2026-12-31: what is observed of the application in front, a video or a call, and a job; the solo run a work is compared with; the share of the harm a condition removes; a rule's value at the setting each work did best at; the LLM against each other condition; the reading of the LLM's answers against the labels; the guards and what a run keeps; the report per situation and per shape. Added on 2027-01-01 and marked exploratory: the same reading taken of the three rule conditions. It states as well what fixing means, and every change by its date

## Memos (`memos/`)

Point-in-time notes, here all from 인지오 to 인경민, in Korean. The line under a memo's status header says whether it is open, with what is asked and of whom, or closed. All five are open. The asks of the first four are gathered in [simulator-guide](simulator/simulator-guide.md) §8, what is open, and the sentences of theirs that a later source has replaced in its §7, where a memo has been overtaken. The memos dated from 2026-09-07 through 2026-12-15 are in `_dev/archive/`, under the file names they had here.

- [memos/2026-12-19-the-pivots-contracts.md](memos/2026-12-19-the-pivots-contracts.md) — the process table, the process list and the schedule of nice values, frozen 2026-12-19: how the schedule changed from weights by name to nice values and a policy by `pid`; what the simulator does with a value, `SCHED_IDLE` and a child's inheritance among it; the run's two settings, the `config_applied` line and mainline Linux v7.0 as the kernel followed; what was not yet known. Asked: which of v7.0's EEVDF mechanisms the simulator does not model
- [memos/2026-12-20-the-process-table-filled.md](memos/2026-12-20-the-process-table-filled.md) — the process table filled: every file carries `processes` and every thread a `pid`; the 103 processes of the desktop's session with nothing opened are listed too; `declared_class` gone; a process's values written where they differ from its parent's; what broke in the simulator of that day. Asked: to be told when the simulator reads the form
- [memos/2026-12-29-the-line-for-an-ended-process.md](memos/2026-12-29-the-line-for-an-ended-process.md) — the trace's `process_end` line for a listed process that has ended: why the daemon needs it, its form, when a process has ended; a process that starts at an entry's time has started when the entry applies; which conditions take turns with the simulator. Asked: to write the line, and to apply a start before an entry of the same instant
- [memos/2026-12-31-the-files-end.md](memos/2026-12-31-the-files-end.md) — a file ends at `meta.duration_us`, which the run file now carries; the contracts already frozen that `sim.cpp` does not yet follow; how the harness's mock simulator read the sentences of the contracts that can be read two ways; the 432 files whose process table changed; what was removed from the harness. Asked: to take the file's end from `duration_us`
- [memos/2027-01-01-the-docs-after-the-pivot.md](memos/2027-01-01-the-docs-after-the-pivot.md) — the documents written again: how a frozen contract is changed; the asks of four earlier memos withdrawn; the simulator's guide as a brief; the interpretation contract passed against the compiler; the documents moved and removed; three changes of the dataset no memo had told. Asked: how the EEVDF simulator charges a context switch

## Research guidebook (`guidebook/`)

공부용 (for study), in Korean with English terms: the background the research needs, from no knowledge of operating systems to how others have treated the problem. What the research itself claims and measures is in the documents above.

- [guidebook/README.md](guidebook/README.md) — the two volumes with the question each answers and its state, the three marks used in the text, and which document answers what about the research itself
- [guidebook/vol-01-systems-and-scheduling.md](guidebook/vol-01-systems-and-scheduling.md) — processes and their states, when the scheduler is called, what a context switch costs, the performance metrics and why averages lie, interactive and batch work; the algorithms from FIFO, SJF, STCF and Round Robin through priority and MLFQ to lottery, fair-share and EDF; periodic work and chains; what Linux, Windows and macOS use, and the lists and rules people wrote into them by hand
- [guidebook/vol-02-related-work.md](guidebook/vol-02-related-work.md) — how to read a systems paper, and what each of the four kinds of citation may support; the classics behind the algorithms; four lines of work — mechanisms that make policy replaceable, schedulers that read behaviour, learned schedulers, LLMs for kernel policy; the name tables and game modes that ship; the benchmarks, and why the dataset had to be built; how a related-work section is written from the objections it answers

## Dataset guidebook (`guidebook/dataset/`)

공부용, in Korean with English terms, for a reader new to operating systems: what the workload dataset is made of and why that can be trusted. Two volumes, numbered 2 and 6; volume 2 is read first.

- [guidebook/dataset/README.md](guidebook/dataset/README.md) — the two volumes with the question each answers, the marks used in the text, and which document answers what about the rest of the dataset
- [guidebook/dataset/02-the-archetype-library.md](guidebook/dataset/02-the-archetype-library.md) — what an entry of `archetypes.yaml` holds, field by field; 25 of the library's 32 entries, each with its measured values and the decisions behind them, the seven left out named at its head; the library's past and its stated limits
- [guidebook/dataset/06-grounding-measurement-verification.md](guidebook/dataset/06-grounding-measurement-verification.md) — how a number gets its ground: the citations and the tags, the verification standard and the findings of 2026-09-13, the measurement campaigns on CI runners, the stability rule, the checks and the raw records, one value followed from end to end, what a runner cannot see, the later audits, the stated limits

## Earlier documents

A document removed from here on 2027-01-01 is at the tag `docs-before-14.12`, and so is the earlier text of one written again that day: `git show docs-before-14.12:docs/<path>`. Beside the earlier memos, four documents moved to `_dev/archive/`, records of the project's first direction, in which an LLM's reading of the situation chose a scheduler's configuration: [the RQ0 run record](../_dev/archive/rq0-run-record.md), of the gate that asked whether the configuration mattered; the pair reviews of the [prior](../_dev/archive/prior-table-pair-review.md) and the [calibrated](../_dev/archive/calibrated-table-pair-review.md) driver table, the table the configurations were taken from; and [the source-vetting record](../_dev/archive/source-vetting.md) of August 2026.

## Full index

| doc | answers | status |
|---|---|---|
| [background-guide.md](background-guide.md) | what the project is, for any reader, and what to read next | normative |
| [research-proposal.md](research-proposal.md) | what the research asks, how the experiment is built and why, what the work adds | draft |
| [research-claims.md](research-claims.md) | what we claim, what counts against it, the five questions, what was seen before the fixing, what is not claimed | normative |
| [related-work.md](related-work.md) | the prior work nearest the claim, and where this work stands | draft |
| [references.md](references.md) | what we cite, in what form, for what claim, and how an id is minted | normative |
| [terminology.md](terminology.md) | what our words mean, and which document fixes each | normative |
| [data-contracts.md](data-contracts.md) | every data format in the project, with explained examples, and how one is changed | normative |
| [simulator/simulator-guide.md](simulator/simulator-guide.md) | what the EEVDF simulator must do, where each fact is fixed, and what is open | normative |
| [simulator/interpretation-contract.md](simulator/interpretation-contract.md) | what each instruction and channel of a workload file means to the simulator | normative |
| [daemon/catalogue-and-ground-truth-conditions.md](daemon/catalogue-and-ground-truth-conditions.md) | what the Linux default, the CachyOS catalogue and the ground-truth conditions give each process, and their limits | normative |
| [daemon/combined-rule.md](daemon/combined-rule.md) | what the combined rule and the whole-app focus rule give each process, from what clause and on what ground | normative |
| [daemon/llm-conditions.md](daemon/llm-conditions.md) | what the LLM is sent, the form of its answer, what an answer may change, which answer is applied, and what is done with a faulty one | normative |
| [workload/building-plan.md](workload/building-plan.md) | how a file of the dataset is composed, and the limits of files made this way | normative |
| [workload/ground-truth-criteria.md](workload/ground-truth-criteria.md) | which heavy job is waited for and which can be put off, by what rule and from what source | normative |
| [workload/archetype-plan.md](workload/archetype-plan.md) | how one kind of program is specified and grounded, and the library's 32 entries | normative |
| [workload/measurement-overview.md](workload/measurement-overview.md) | how the library's values are measured, when the repeats stop, and what the values claim | draft |
| [workload/grounding-sources.md](workload/grounding-sources.md) | which source may justify which claim, and what each cited source gives | normative |
| [harness/metrics.md](harness/metrics.md) | how every reported number is defined: the measures, the solo run, the share of the harm removed, the reading, the report | normative |
| [memos/2026-12-19-the-pivots-contracts.md](memos/2026-12-19-the-pivots-contracts.md) | what the process table, the process list and the schedule of nice values are, and what the simulator does with them | memo (open) |
| [memos/2026-12-20-the-process-table-filled.md](memos/2026-12-20-the-process-table-filled.md) | what changed in the workload file when the process table was filled, and what the simulator must know of it | memo (open) |
| [memos/2026-12-29-the-line-for-an-ended-process.md](memos/2026-12-29-the-line-for-an-ended-process.md) | when a listed process has ended, and how the trace says so | memo (open) |
| [memos/2026-12-31-the-files-end.md](memos/2026-12-31-the-files-end.md) | where a file ends, which contracts `sim.cpp` does not yet follow, and how the mock simulator read them | memo (open) |
| [memos/2027-01-01-the-docs-after-the-pivot.md](memos/2027-01-01-the-docs-after-the-pivot.md) | what the writing again of the documents changes for 인경민 | memo (open) |
| [guidebook/README.md](guidebook/README.md) | 공부용: which volume of the research guidebook answers what | no header |
| [guidebook/vol-01-systems-and-scheduling.md](guidebook/vol-01-systems-and-scheduling.md) | 공부용: how one core does many things, how the next is chosen, and what present systems do | no header; 완성 (complete) |
| [guidebook/vol-02-related-work.md](guidebook/vol-02-related-work.md) | 공부용: what the research and the products nearest this work tried, and where each stopped | no header; 완성 (complete) |
| [guidebook/dataset/README.md](guidebook/dataset/README.md) | 공부용: which volume of the dataset guidebook answers what | draft |
| [guidebook/dataset/02-the-archetype-library.md](guidebook/dataset/02-the-archetype-library.md) | 공부용: what the library's entries imitate, how, and where their numbers come from | draft |
| [guidebook/dataset/06-grounding-measurement-verification.md](guidebook/dataset/06-grounding-measurement-verification.md) | 공부용: how the dataset's numbers are grounded, measured and verified | draft |
