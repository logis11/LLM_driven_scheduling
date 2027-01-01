# Docs index

> Status: normative · Created 2026-08-27 · Updated 2027-01-01

Prose only, organized by domain — one `##` section per area below, the full index table at the bottom. Statuses: **normative** (states what is; kept current) · **draft** (content real, form not final) · **record** (append-only history; never rewritten) · **memo** (a point-in-time note; never rewritten, a later fact appended as a dated correction). The research guidebook (`guidebook/vol-*`) carries no status header; its rows in the full index give the state its README lists for each volume (완성 complete, 초고 draft). Decision history lives in `_dev/archive/`; machine-read files live outside `docs/` (see the placement rule in `CLAUDE.md`).

**New member (~40 min):** [research-proposal](research-proposal.md) → [background-guide](background-guide.md) → [terminology](terminology.md) → [research-claims](research-claims.md). That is the whole mental model; everything else is depth.

## Guidebook (`guidebook/`)

A textbook series that teaches the whole research from zero operating-systems background, in Korean with English terms. Self-contained: no status headers, no section-number cross references — a concept needed again is restated where it is needed. Volume list with each volume's state, and the in-text devices — three that connect the content, four that mark what is not yet settled, and vol-06's 재구축 이후 (after the rebuild): [guidebook/README.md](guidebook/README.md).

- [guidebook/vol-01-systems-and-scheduling.md](guidebook/vol-01-systems-and-scheduling.md) — 공부용 (Korean): processes and states, context switch cost, the performance metrics and why averages lie, FIFO / SJF / STCF / Round Robin / priority / MLFQ / lottery / fair-share / EDF worked by hand, periodic work and chains, what Linux, Windows and macOS actually ship, and the hand-written semantic tables inside them
- [guidebook/vol-02-related-work.md](guidebook/vol-02-related-work.md) — 공부용 (Korean): how to read a systems paper and what each of the four kinds of citation may support, the classics behind the algorithms with their verified quotes, then the four lines of work — policy-replaceable mechanisms, behavioural inference, learned schedulers, LLM agents for kernel policy — plus the shipped name tables measured file by file, the benchmark landscape and why the dataset had to be built, the two-axis map, and how a related-work section is constructed from the objections it absorbs. Every quote is read from the primary source, with the edition, version and access date given in place; where two versions of a paper differ, the volume says which one a sentence comes from, and no place is left marked 확인 필요 (to be checked)
- [guidebook/vol-03-the-research.md](guidebook/vol-03-the-research.md) — 공부용 (Korean): the research itself, in outline — what the hardcoded tables can and cannot express, the recognition layer as an architecture (shared signal, thin consumer drivers, the slow-loop/fast-loop split and why its floor is an ordinary scheduler), why the model is not handed subsystem configuration and the admission test that keeps the vocabulary shared, the four things a proposal may never do and the four provenance outcomes worked through one by one, the claim in its two forms and the two mechanisms a name table fails by, the seven-link chain (link 1–link 7) with a diagnosis procedure for reading a result table, RQ0–RQ5 with the pre-registered gate and the good-table/bad-table instrument check, what falsifies the claim and what is never claimed, the honest weaknesses including the single-lane record and the author overlap, and the three sub-claims a deployment argument would need. Marked open wherever the repo is open; nothing beyond RQ0 is stated as decided
- [guidebook/vol-04-experiment-design.md](guidebook/vol-04-experiment-design.md) — 공부용 (Korean): the apparatus that turns the claim into numbers — the floor-and-ceiling normalisation that makes a miss rate and a makespan comparable, holding the executor fixed and swapping only the recognizer, the eight conditions — the two name-table conditions among them — and what each isolates, the two measurement layers, what is counted and which four aggregates are actually scored, how a file's score is composed, the eight guards checked apart from any score, what the workloads must contain and the information asymmetry that defines them, why the simulator draws nothing at run time, and what is committed to a file before any result is seen
- [guidebook/vol-05-shared-vocabulary.md](guidebook/vol-05-shared-vocabulary.md) — 공부용 (Korean): the vocabulary's actual content — the one list four places read and why there is no mapping layer between them, the shape of one recognizer answer and which block is the contract, the sixteen modes with the chain from label to segment to scenario catalogue to cited source, the boundaries between neighbouring names and how the dataset drew them, the single attribute with its vacuous-true rule and its batch-mode reading, the ground-truth-only labels and what each does in grading, the admission test applied to real candidates including one that passed and was still rejected, four scenarios labelled by hand, and what freezing a vocabulary means with every change since ratification
- [guidebook/vol-06-archetypes-and-grounding.md](guidebook/vol-06-archetypes-and-grounding.md) — 공부용 (Korean): where the archetype numbers come from — a process as the scheduler sees it and what an archetype may not contain, the six primitives and why periodic work uses TIMER, the three-step definition and every schema field including the distribution language, the four grades of evidence, the twelve entries of the 2026-09-13 library (the current 29-entry library is the dataset guidebook's vol 2), existence closed by harvesting and sufficiency closed only by verification, counts as numbers, what meas-ci measured and how it corrected a model, `compiler-child` followed from source sentence to sampled event stream, and every weak spot gathered in one place. Each source sentence is quoted from the primary text with the copy and access date given in place; where the primary text disagrees with the repository's description of it, the volume follows the primary text and marks the gap rather than correcting the repository

## Dataset guidebook (`guidebook/dataset/`)

Seven volumes on the workload dataset alone, end to end, in Korean with English terms, for a reader new to operating systems: every decision with its recorded reason, every count checked against the tree when written (2026-10-14), and in the docs-correction task (9.15) each volume's corrections checked against the 2026-10-17 tree; after 9.16 and Phase 9's end (2026-10-18), the passages still calling them in progress against 9.16's record and the 2026-10-20 tree; on 2026-10-31, each volume to that day's rebuilt dataset; on 2026-11-21, the passages Phases 10 and 11 overtook, against their records and the 2026-11-21 tree. Index and reading order: [guidebook/dataset/README.md](guidebook/dataset/README.md).

- [guidebook/dataset/01-the-big-picture.md](guidebook/dataset/01-the-big-picture.md) — 공부용 (Korean): what the dataset is for, the three layers, the tree and pipeline, the sets at a glance, where the numbers come from, how the consumers read it
- [guidebook/dataset/02-the-archetype-library.md](guidebook/dataset/02-the-archetype-library.md) — 공부용 (Korean): the 29 entries of `archetypes.yaml`, each field, each slice's entries with their measured values and decisions, the library's past and its stated limits
- [guidebook/dataset/03-timeline-to-canonical-workload.md](guidebook/dataset/03-timeline-to-canonical-workload.md) — 공부용 (Korean): the timeline and canonical formats field by field, the compiler traced by hand, seeds and determinism, demand, lints, the format's history
- [guidebook/dataset/04-the-coreset.md](guidebook/dataset/04-the-coreset.md) — 공부용 (Korean): the 32 cells, the seven groups, every one of the 51 files, the C7 derivation, 24 → 51
- [guidebook/dataset/06-grounding-measurement-verification.md](guidebook/dataset/06-grounding-measurement-verification.md) — 공부용 (Korean): citations and tags, the verification standard, the `meas-ci` campaigns and the stability rule, the 2026-09-13 findings, the audits, the slices as research
- [guidebook/dataset/07-build-gate-manifests-ci-tests.md](guidebook/dataset/07-build-gate-manifests-ci-tests.md) — 공부용 (Korean): the manifest, blessing and pins, `make check` and the `--check` flags with worked failures, the `make` targets, CI and the runner, the test suites
- [guidebook/dataset/08-decision-chronicle.md](guidebook/dataset/08-decision-chronicle.md) — 공부용 (Korean): the decisions from the 2026-08-23 design meeting to 9.23, Phase 10's open items and 11.3's re-measurement and second bless, with their recorded reasons, the reversals, what is open

## Research

The project itself: what it proposes, what it claims, how it is positioned, and the shared onboarding.

- [research-proposal.md](research-proposal.md) — the system design, research questions, experimental design, milestones
- [background-guide.md](background-guide.md) — the onboarding of any reader, self-contained: the problem in one story, what Linux can do if told, what ships today, the idea, the experiment, the dataset, what is claimed, and what to read next
- [research-claims.md](research-claims.md) — the claim in its two forms and what counts against it, the shapes it is of, the rules the LLM is set beside, the five questions — harm, reading, effect, delegation, time — what was seen before the fixing, and what is not claimed
- [related-work.md](related-work.md) — how we position against prior work
- [references.md](references.md) — what we cite, in what form, for what claim — and the id-minting rule
- [terminology.md](terminology.md) — what our words mean

Writing the paper: references.md (citations + roles) → `_dev/archive/` (decision rationale, and the source-vetting record of August 2026).

## Data contracts

The formats everything communicates through — the seams between the trees.

- [data-contracts.md](data-contracts.md) — every data format in the project, with explained examples and how they connect (includes the frozen trace format)
- [recognition-vocabulary.md](recognition-vocabulary.md) — the shared vocabulary: the 16-mode menu, `background_wanted`, the frozen `cpu_scheduler` config schema, the recognizer output schema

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
- [workload/coreset-guide.md](workload/coreset-guide.md) — 공부용 (Korean): the three layers, the 29 archetypes, how compile works, and all 51 core-set files with their compiled numbers

## Harness (`harness/`)

The experiment harness: the files of the dataset run under the seven conditions, the traces measured, the report. Reading order: metrics → data-contracts (workload file, schedule, daemon record, trace, invocation) → `harness/README.md`.

- [harness/metrics.md](harness/metrics.md) — every number the project reports, fixed on 2026-12-31: what is observed of the application in front, a video or a call, and a job; the solo run a work is compared with; the share of the harm a condition removes; a rule's value at the setting each work did best at; the LLM against each rule; the reading; the guards and what a run keeps; the report per situation and per shape
- [harness/harness-and-records-guide.md](harness/harness-and-records-guide.md) — 공부용 (Korean): what the harness reads and writes, every primitive with worked examples, three mock traces computed by hand, and the upper half — scores, guards, the Layer-1 grader, the mocks and the invocation contract, the per-experiment spec and the RQ0 gate evaluator, the runner. Each folder under `harness/` also has its own README. **It describes the harness before sub-task 14.11**, which is at the tag `harness-before-14.11`

## Memos (`memos/`)

Point-in-time notes. A memo's text is never rewritten: a later fact is appended as a dated correction, and the line under its status header says whether it is open — its ask and its owner — or closed, with where its content now lives. The memos dated through 2026-12-15, and the records of the project's first direction — the RQ0 run record, the two pair reviews of the driver table, the source-vetting record — are in `_dev/archive/`, under the file names they had here.

### Open

- [memos/2026-12-19-the-pivots-contracts.md](memos/2026-12-19-the-pivots-contracts.md) — to 인경민 (Korean): the pivot's three contracts, frozen 2026-12-19 (14.2) — the process table, the process list and the schedule of nice values (`data-contracts.md` §4, §5, §7): how the schedule changed from weights by name to nice values and a policy by `pid`; what the simulator does — Linux without grouping, a process's values on every thread, the kernel's nice-to-weight table, `SCHED_IDLE` as Linux has it in place of the strict band, a process starting with its own values or its parent's, a child started mid-run following its nearest listed ancestor, the refusals; the run's two settings, `base_slice_us` 700 and `context_switch_us` 2, the `config_applied` line and mainline v7.0 as the kernel followed; the one thing asked of 인경민, which of v7.0's EEVDF mechanisms the simulator models; what is not yet known
- [memos/2026-12-20-the-process-table-filled.md](memos/2026-12-20-the-process-table-filled.md) — to 인경민 (Korean): the process table filled (14.7) — every file carries `processes` and every thread a `pid`; a listed process now also each of the 103 processes of the desktop's session with nothing opened; `declared_class` gone; a process's values written where they differ from its parent's; a thread of a child started mid-run naming its nearest listed ancestor; the core set of 39 files
- [memos/2026-12-31-the-files-end.md](memos/2026-12-31-the-files-end.md) — to 인경민 (Korean): a file ends at `meta.duration_us`, which the run file now carries (14.11) — the simulator on `main` takes the largest pinned time, 60 s in a file with no application in front, and ignores every answer of an LLM after it; the contracts already frozen that `sim.cpp` does not yet follow; how the harness's mock simulator read the sentences of the contracts that can be read two ways; the 432 files of the dataset whose process table changed; what was removed from the harness, the two `weight_*` tools among it
- [memos/2026-12-29-the-line-for-an-ended-process.md](memos/2026-12-29-the-line-for-an-ended-process.md) — to 인경민 (Korean): the trace's line for a listed process that has ended (14.10) — `process_end`, with its time and `pid`, the one line the daemon reads (`data-contracts.md` §9); a listed process has not ended while a listed process below it has not (§5, rule 5); a process that starts at an entry's time has started when the entry applies (§7); the two LLM conditions alone take turns with the simulator, the other five run it once; asked of 인경민: to write the line

### Closed

None here: the closed memos are in `_dev/archive/`.

## Full index

| doc | answers | status |
|---|---|---|
| [research-proposal.md](research-proposal.md) | what the project is, the system design, the experiment | draft |
| [research-claims.md](research-claims.md) | what we claim, what counts against it, the five questions, what was seen before the fixing, what is not claimed | normative |
| [related-work.md](related-work.md) | how we position against prior work | draft |
| [references.md](references.md) | what we cite, in what form, for what claim — and the id-minting rule | normative |
| [terminology.md](terminology.md) | what our words mean | normative |
| [background-guide.md](background-guide.md) | the onboarding of any reader, self-contained | normative |
| [data-contracts.md](data-contracts.md) | every data format in the project, with explained examples | normative |
| [recognition-vocabulary.md](recognition-vocabulary.md) | the shared vocabulary and the frozen config schema | normative |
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
| [guidebook/vol-03-the-research.md](guidebook/vol-03-the-research.md) | 공부용: the gap, the recognition layer as an architecture, the claim's seven links (link 1–link 7), the research questions, and what would falsify it | complete |
| [guidebook/vol-04-experiment-design.md](guidebook/vol-04-experiment-design.md) | 공부용: the apparatus that produces the numbers — conditions, layers, scoring, guards, determinism, pre-registration | draft |
| [guidebook/vol-05-shared-vocabulary.md](guidebook/vol-05-shared-vocabulary.md) | 공부용: the shared vocabulary's content — the sixteen modes and where they came from, the boundaries between them, the one attribute, the ground-truth-only labels, the admission test applied, and what freezing it means | complete |
| [guidebook/vol-06-archetypes-and-grounding.md](guidebook/vol-06-archetypes-and-grounding.md) | 공부용: the archetype library's content and grounding — primitives, schema, evidence grades, the twelve entries of the 2026-09-13 library (the current one is the dataset guidebook's vol 2), harvesting and verification, counts, measurement, one entry traced end to end, and the weak spots | complete |
| [workload/coreset-guide.md](workload/coreset-guide.md) | 공부용: every coreset file explained, with compiled numbers | draft |
| [harness/metrics.md](harness/metrics.md) | the measures, the solo run, the share of the harm removed, the reading, the report — every reported number's definition | normative |
| [harness/harness-and-records-guide.md](harness/harness-and-records-guide.md) | 공부용: the harness before sub-task 14.11 — records, primitives, mocks by hand, scores, guards, grader, evaluator, runner | draft |
| [memos/2026-12-19-the-pivots-contracts.md](memos/2026-12-19-the-pivots-contracts.md) | to 인경민 (Korean): the pivot's three contracts frozen — what changed in the schedule, what the simulator does, the run's two settings, the trace line and the kernel followed, the one thing asked of 인경민, what is not yet known | memo (open) |
| [memos/2026-12-20-the-process-table-filled.md](memos/2026-12-20-the-process-table-filled.md) | to 인경민 (Korean): the process table filled — what changed in the workload file, what the simulator must know, what breaks now | memo |
| [memos/2026-12-31-the-files-end.md](memos/2026-12-31-the-files-end.md) | to 인경민 (Korean): the file's end at `duration_us`, the contracts `sim.cpp` does not yet follow, the mock simulator's readings of the contracts, the dataset's 432 changed files, what the harness removed | memo (open) |
| [memos/2026-12-29-the-line-for-an-ended-process.md](memos/2026-12-29-the-line-for-an-ended-process.md) | to 인경민 (Korean): the trace's `process_end` line — why the daemon needs it, its form, when a process has ended, a wrapper's end, what does not change, what 인경민 is asked | memo (open) |
| [guidebook/dataset/README.md](guidebook/dataset/README.md) | 공부용: the dataset guidebook's index, reading order and conventions | draft |
| [guidebook/dataset/01-the-big-picture.md](guidebook/dataset/01-the-big-picture.md) | 공부용: what the dataset is, its three layers, its tree, its sets, its consumers | draft |
| [guidebook/dataset/02-the-archetype-library.md](guidebook/dataset/02-the-archetype-library.md) | 공부용: the 29 archetype entries, their fields, values, decisions and limits | draft |
| [guidebook/dataset/03-timeline-to-canonical-workload.md](guidebook/dataset/03-timeline-to-canonical-workload.md) | 공부용: the two formats and the compiler, traced by hand | draft |
| [guidebook/dataset/04-the-coreset.md](guidebook/dataset/04-the-coreset.md) | 공부용: every core-set file, the set's history | draft |
| [guidebook/dataset/06-grounding-measurement-verification.md](guidebook/dataset/06-grounding-measurement-verification.md) | 공부용: grounding, the measurement campaigns, the verification standard, the findings and audits | draft |
| [guidebook/dataset/07-build-gate-manifests-ci-tests.md](guidebook/dataset/07-build-gate-manifests-ci-tests.md) | 공부용: manifests, pins, the gate, make targets, CI, tests | draft |
| [guidebook/dataset/08-decision-chronicle.md](guidebook/dataset/08-decision-chronicle.md) | 공부용: the dataset's decisions in date order, reversals, open items | draft |
