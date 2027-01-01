# Docs index

> Status: normative · Created 2026-08-27 · Updated 2027-01-01

Prose only, organized by domain — one `##` section per area below, the full index table at the bottom. Statuses: **normative** (states what is; kept current) · **draft** (content real, form not final) · **record** (append-only history; never rewritten) · **memo** (a point-in-time note; never rewritten, a later fact appended as a dated correction). The research guidebook (`guidebook/vol-*`) carries no status header; its rows in the full index give the state its README lists for each volume (완성 complete, 초고 draft). Decision history lives in `_dev/archive/`; machine-read files live outside `docs/` (see the placement rule in `CLAUDE.md`).

**New member (~40 min):** [research-proposal](research-proposal.md) → [background-guide](background-guide.md) → [terminology](terminology.md) → [research-claims](research-claims.md). That is the whole mental model; everything else is depth.

## Guidebook (`guidebook/`)

A textbook series that teaches the whole research from zero operating-systems background, in Korean with English terms. Self-contained: no status headers, no section-number cross references — a concept needed again is restated where it is needed. Volume list with each volume's state, and the in-text devices — three that connect the content, four that mark what is not yet settled, and vol-06's 재구축 이후 (after the rebuild): [guidebook/README.md](guidebook/README.md).

- [guidebook/vol-01-systems-and-scheduling.md](guidebook/vol-01-systems-and-scheduling.md) — 공부용 (Korean): processes and states, context switch cost, the performance metrics and why averages lie, FIFO / SJF / STCF / Round Robin / priority / MLFQ / lottery / fair-share / EDF worked by hand, periodic work and chains, what Linux, Windows and macOS actually ship, and the hand-written semantic tables inside them
- [guidebook/vol-02-related-work.md](guidebook/vol-02-related-work.md) — 공부용 (Korean): how to read a systems paper and what each of the four kinds of citation may support, the classics behind the algorithms with their verified quotes, then the four lines of work — policy-replaceable mechanisms, behavioural inference, learned schedulers, LLM agents for kernel policy — plus the shipped name tables measured file by file, the benchmark landscape and why the dataset had to be built, the two-axis map, and how a related-work section is constructed from the objections it absorbs. Every quote is read from the primary source, with the edition, version and access date given in place; where two versions of a paper differ, the volume says which one a sentence comes from, and no place is left marked 확인 필요 (to be checked)

## Dataset guidebook (`guidebook/dataset/`)

Seven volumes on the workload dataset alone, end to end, in Korean with English terms, for a reader new to operating systems: every decision with its recorded reason, every count checked against the tree when written (2026-10-14), and in the docs-correction task (9.15) each volume's corrections checked against the 2026-10-17 tree; after 9.16 and Phase 9's end (2026-10-18), the passages still calling them in progress against 9.16's record and the 2026-10-20 tree; on 2026-10-31, each volume to that day's rebuilt dataset; on 2026-11-21, the passages Phases 10 and 11 overtook, against their records and the 2026-11-21 tree. Index and reading order: [guidebook/dataset/README.md](guidebook/dataset/README.md).

- [guidebook/dataset/02-the-archetype-library.md](guidebook/dataset/02-the-archetype-library.md) — 공부용 (Korean): the 29 entries of `archetypes.yaml`, each field, each slice's entries with their measured values and decisions, the library's past and its stated limits
- [guidebook/dataset/06-grounding-measurement-verification.md](guidebook/dataset/06-grounding-measurement-verification.md) — 공부용 (Korean): citations and tags, the verification standard, the `meas-ci` campaigns and the stability rule, the 2026-09-13 findings, the audits, the slices as research

## Research

The project itself: what it proposes, what it claims, how it is positioned, and the shared onboarding.

- [research-proposal.md](research-proposal.md) — what the research asks and why the question is open, the idea, the experiment and why it is built as it is, what the work adds, what remains
- [background-guide.md](background-guide.md) — the onboarding of any reader, self-contained: the problem in one story, what Linux can do if told, what ships today, the idea, the experiment, the dataset, what is claimed, and what to read next
- [research-claims.md](research-claims.md) — the claim in its two forms and what counts against it, the shapes it is of, the rules the LLM is set beside, the five questions — harm, reading, effect, delegation, time — what was seen before the fixing, and what is not claimed
- [related-work.md](related-work.md) — the work this research is set beside: a model that sets a process's priority, the rules desktops ship and the rules proposed, language models for kernel policy, and three older lines; where this work stands, and what the searches did not cover
- [references.md](references.md) — what we cite, in what form, for what claim — and the id-minting rule
- [terminology.md](terminology.md) — what our words mean

Writing the paper: references.md (citations + roles) → `_dev/archive/` (decision rationale, and the source-vetting record of August 2026).

## Data contracts

The formats everything communicates through — the seams between the trees.

- [data-contracts.md](data-contracts.md) — every data format in the project, with explained examples and how they connect (includes the frozen trace format)

## Simulator (`simulator/`)

Reading order: background-guide → simulator-guide → data-contracts → interpretation-contract (the binding fine print).

- [simulator/simulator-guide.md](simulator/simulator-guide.md) — the brief for 인경민 of what the EEVDF simulator must do: the invocation, the workload file, the machine and the kernel followed, the schedule, the trace line by line, each fact with the place that fixes it; what is his to decide and what no contract decides, marked open
- [simulator/interpretation-contract.md](simulator/interpretation-contract.md) — what each instruction and each channel of a workload file means, and how the simulator turns the file into scheduled threads — the spec the simulator is built to

## Daemon (`daemon/`)

Reading order: background-guide → data-contracts §5, §7 and §8 → the three documents below.

- [daemon/catalogue-and-ground-truth-conditions.md](daemon/catalogue-and-ground-truth-conditions.md) — the three conditions that follow no rule of this project's and ask no LLM: the Linux default; the CachyOS catalogue — what is followed and at which version, how a process gets its rule, what it gives on the dataset's applications and jobs, and where the condition differs from ananicy-cpp on a running machine; the ground truth
- [daemon/combined-rule.md](daemon/combined-rule.md) — the combined rule and the whole-app focus rule, the hand-written conditions the LLM is compared with: the clauses and their order, what each reads and rests on, the name list, the knobs and the 150 settings, what fixing means
- [daemon/llm-conditions.md](daemon/llm-conditions.md) — the two LLM conditions (14.10): what the LLM is told and what it is not, the snapshot as it is sent, the form of an answer, what an answer may change, which answer is applied, an answer with a fault, the store of answers, and the fixing of the wording on 2026-12-29 — what it was tried on, the two rounds, what the count does not carry, the two forms of an answer timed

## Workload (`workload/`)

How the dataset was designed and grounded. Reading order: building-plan → archetype-plan → interpretation-contract → the citation recipe in references.md. Developer README: `dataset/README.md`; machine registry: `dataset/sources.yaml`; release map (each measurement campaign's releases and their assets' hashes): `dataset/meas-releases.yaml`; the measurement tooling's map: `dataset/tools/meas/README.md`; licences: `LICENSE` (the code, MIT) and `dataset/LICENSE` (the dataset's data, CC-BY-NC-SA-4.0).

- [workload/building-plan.md](workload/building-plan.md) — how a file of the dataset is composed: the lists and what an entry holds, the rule that gives the files, the timing, the desktop record and how it is joined to the measurements, how an application and a job are replayed, the seed and a draw by key, the bytes and the names, and the limits of files made this way
- [workload/archetype-plan.md](workload/archetype-plan.md) — how one kind of program is specified and grounded in the library, how an entry becomes tasks of a workload file, and the library's 32 entries
- [workload/measurement-overview.md](workload/measurement-overview.md) — how the library's values are measured: which programs, what each job runs and why, how a run becomes a carried value or a replayed recording, the stability rule and its exceptions, the checks, the literature, what the values claim
- [workload/grounding-sources.md](workload/grounding-sources.md) — which kind of source may justify which kind of claim about the dataset, and what each source the dataset cites gives it
- [workload/ground-truth-criteria.md](workload/ground-truth-criteria.md) — the rule that labels a heavy job as waited for or as one that can be put off: what a label states, the division's one source (`systemd.special(7)`), the rule applied to how a run was started, what establishes a label, what the parts the source does not state rest on and which are design, and the sources that agree

## Harness (`harness/`)

The experiment harness: the files of the dataset run under the seven conditions, the traces measured, the report. Reading order: metrics → data-contracts (workload file, schedule, daemon record, trace, invocation) → `harness/README.md`.

- [harness/metrics.md](harness/metrics.md) — every number the project reports, fixed on 2026-12-31: what is observed of the application in front, a video or a call, and a job; the solo run a work is compared with; the share of the harm a condition removes; a rule's value at the setting each work did best at; the LLM against each rule; the reading; the guards and what a run keeps; the report per situation and per shape

## Memos (`memos/`)

Point-in-time notes. A memo's text is never rewritten: a later fact is appended as a dated correction, and the line under its status header says whether it is open — its ask and its owner — or closed, with where its content now lives. The memos dated through 2026-12-15, and the records of the project's first direction — the RQ0 run record, the two pair reviews of the driver table, the source-vetting record — are in `_dev/archive/`, under the file names they had here.

### Open

- [memos/2026-12-19-the-pivots-contracts.md](memos/2026-12-19-the-pivots-contracts.md) — to 인경민 (Korean): the pivot's three contracts, frozen 2026-12-19 (14.2) — the process table, the process list and the schedule of nice values (`data-contracts.md` §4, §5, §7): how the schedule changed from weights by name to nice values and a policy by `pid`; what the simulator does — Linux without grouping, a process's values on every thread, the kernel's nice-to-weight table, `SCHED_IDLE` as Linux has it in place of the strict band, a process starting with its own values or its parent's, a child started mid-run following its nearest listed ancestor, the refusals; the run's two settings, `base_slice_us` 700 and `context_switch_us` 2, the `config_applied` line and mainline v7.0 as the kernel followed; the one thing asked of 인경민, which of v7.0's EEVDF mechanisms the simulator models; what is not yet known
- [memos/2026-12-20-the-process-table-filled.md](memos/2026-12-20-the-process-table-filled.md) — to 인경민 (Korean): the process table filled (14.7) — every file carries `processes` and every thread a `pid`; a listed process now also each of the 103 processes of the desktop's session with nothing opened; `declared_class` gone; a process's values written where they differ from its parent's; a thread of a child started mid-run naming its nearest listed ancestor; the core set of 39 files
- [memos/2026-12-31-the-files-end.md](memos/2026-12-31-the-files-end.md) — to 인경민 (Korean): a file ends at `meta.duration_us`, which the run file now carries (14.11) — the simulator on `main` takes the largest pinned time, 60 s in a file with no application in front, and ignores every answer of an LLM after it; the contracts already frozen that `sim.cpp` does not yet follow; how the harness's mock simulator read the sentences of the contracts that can be read two ways; the 432 files of the dataset whose process table changed; what was removed from the harness, the two `weight_*` tools among it
- [memos/2026-12-29-the-line-for-an-ended-process.md](memos/2026-12-29-the-line-for-an-ended-process.md) — to 인경민 (Korean): the trace's line for a listed process that has ended (14.10) — `process_end`, with its time and `pid`, the one line the daemon reads (`data-contracts.md` §9); a listed process has not ended while a listed process below it has not (§5, rule 5); a process that starts at an entry's time has started when the entry applies (§7); the two LLM conditions alone take turns with the simulator, the other five run it once; asked of 인경민: to write the line
- [memos/2027-01-01-the-docs-after-the-pivot.md](memos/2027-01-01-the-docs-after-the-pivot.md) — to 인경민 (Korean): the documents written again for the new direction (14.12) — the freeze rule as it is practised (`data-contracts.md` §13); the asks of four earlier memos withdrawn; the simulator's guide written again as a brief, with the memo sentences a later source has replaced and what is open; the interpretation contract passed against the compiler; the documents moved and removed; three changes of the dataset no memo had told; one thing asked, how the EEVDF simulator charges a context switch

### Closed

None here: the closed memos are in `_dev/archive/`.

## Full index

| doc | answers | status |
|---|---|---|
| [research-proposal.md](research-proposal.md) | what the research asks, how the experiment is built and why, what the work adds | draft |
| [research-claims.md](research-claims.md) | what we claim, what counts against it, the five questions, what was seen before the fixing, what is not claimed | normative |
| [related-work.md](related-work.md) | the prior work nearest the claim, and where this work stands | draft |
| [references.md](references.md) | what we cite, in what form, for what claim — and the id-minting rule | normative |
| [terminology.md](terminology.md) | what our words mean | normative |
| [background-guide.md](background-guide.md) | the onboarding of any reader, self-contained | normative |
| [data-contracts.md](data-contracts.md) | every data format in the project, with explained examples | normative |
| [simulator/simulator-guide.md](simulator/simulator-guide.md) | what the EEVDF simulator must do, where each fact is fixed, and what is open | normative |
| [simulator/interpretation-contract.md](simulator/interpretation-contract.md) | what each instruction and channel of a workload file means to the simulator | normative |
| [daemon/catalogue-and-ground-truth-conditions.md](daemon/catalogue-and-ground-truth-conditions.md) | what the Linux default, the CachyOS catalogue and the ground-truth conditions give each process, and their limits | normative |
| [daemon/combined-rule.md](daemon/combined-rule.md) | what the combined rule and the whole-app focus rule give each process, from what clause and on what ground | normative |
| [daemon/llm-conditions.md](daemon/llm-conditions.md) | what the LLM is sent, the form of its answer, what an answer may change, which answer is applied, and what is done with a faulty one | normative |
| [workload/building-plan.md](workload/building-plan.md) | how a file of the dataset is composed, and the limits of files made this way | normative |
| [workload/archetype-plan.md](workload/archetype-plan.md) | how one kind of program is specified and grounded, and the library's 32 entries | normative |
| [workload/measurement-overview.md](workload/measurement-overview.md) | how the library's values are measured, when the repeats stop, and what the values claim | draft |
| [workload/grounding-sources.md](workload/grounding-sources.md) | which source may justify which claim, and what each cited source gives | normative |
| [workload/ground-truth-criteria.md](workload/ground-truth-criteria.md) | which heavy job is waited for and which can be put off, by what rule and from what source | normative |
| [guidebook/README.md](guidebook/README.md) | 공부용: the research guidebook's volume list with each volume's state, and its in-text devices | — |
| [guidebook/vol-01-systems-and-scheduling.md](guidebook/vol-01-systems-and-scheduling.md) | 공부용: everything about scheduling needed before the research, from zero OS background | complete |
| [guidebook/vol-02-related-work.md](guidebook/vol-02-related-work.md) | 공부용: the four lines of prior work, what each achieved and where it stopped, and the empty quadrant | complete |
| [harness/metrics.md](harness/metrics.md) | the measures, the solo run, the share of the harm removed, the reading, the report — every reported number's definition | normative |
| [memos/2026-12-19-the-pivots-contracts.md](memos/2026-12-19-the-pivots-contracts.md) | to 인경민 (Korean): the pivot's three contracts frozen — what changed in the schedule, what the simulator does, the run's two settings, the trace line and the kernel followed, the one thing asked of 인경민, what is not yet known | memo (open) |
| [memos/2026-12-20-the-process-table-filled.md](memos/2026-12-20-the-process-table-filled.md) | to 인경민 (Korean): the process table filled — what changed in the workload file, what the simulator must know, what breaks now | memo |
| [memos/2026-12-31-the-files-end.md](memos/2026-12-31-the-files-end.md) | to 인경민 (Korean): the file's end at `duration_us`, the contracts `sim.cpp` does not yet follow, the mock simulator's readings of the contracts, the dataset's 432 changed files, what the harness removed | memo (open) |
| [memos/2026-12-29-the-line-for-an-ended-process.md](memos/2026-12-29-the-line-for-an-ended-process.md) | to 인경민 (Korean): the trace's `process_end` line — why the daemon needs it, its form, when a process has ended, a wrapper's end, what does not change, what 인경민 is asked | memo (open) |
| [memos/2027-01-01-the-docs-after-the-pivot.md](memos/2027-01-01-the-docs-after-the-pivot.md) | to 인경민 (Korean): the freeze rule, four asks withdrawn, the simulator's brief, the documents moved and removed, three changes of the dataset not told before, and how a context switch is charged asked | memo (open) |
| [guidebook/dataset/README.md](guidebook/dataset/README.md) | 공부용: the dataset guidebook's index, reading order and conventions | draft |
| [guidebook/dataset/02-the-archetype-library.md](guidebook/dataset/02-the-archetype-library.md) | 공부용: the 29 archetype entries, their fields, values, decisions and limits | draft |
| [guidebook/dataset/06-grounding-measurement-verification.md](guidebook/dataset/06-grounding-measurement-verification.md) | 공부용: grounding, the measurement campaigns, the verification standard, the findings and audits | draft |
