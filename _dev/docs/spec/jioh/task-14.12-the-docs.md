# 14.12 — The docs

Sub-task 14.12 of 인지오's Phase 14 (`_dev/docs/spec/jioh/phase-14-the-pivot.md`, decision 1), decided in the grill of 2026-12-31 to 2027-01-01: the proposal, the contracts, the claims and the guides rewritten to the paper about dividing the CPU, the claim and the research questions worded, and `_dev/TODO.md`'s Backlog read again under the new direction, with what sub-tasks 14.2 to 14.11 handed to it. It moves the Phase 14 spec's decisions 1, 8 and 10; decision 23 hands the amendments on.

Read for these decisions:

- `docs/README.md`, and every document under `docs/` by its header, its headings and a count of the lines that carry the earlier direction's terms and the new direction's; `docs/research-claims.md`, `docs/harness/metrics.md` and `docs/daemon/combined-rule.md` in full; the Phase 14 spec in full.
- `dataset/build.index.json`, the situations counted by shape; `dataset/lists.yaml`, the twenty job entries and how each run starts.
- The three rule conditions — the whole-app focus rule, the CachyOS catalogue, the combined rule — run by the daemon on 54 files of the dataset that hold the twenty job entries, each job's processes read against its label from the schedule, by a subagent; the simulator was not run. The scripts and schedules are outside the repository.
- `harness/tools/harness/reading.py` and `report.py`, for which conditions the reading is computed and what an LLM run is compared with.
- The citations of `docs/data-contracts.md`'s numbered sections, counted by tree; the branches on `origin`; the memos' open and closed lists.

## Scope

- The claim, what counts against it, and the five research questions with their wording (decisions 1 to 8).
- What was seen before the fixing (decision 9).
- Which documents are written again, which leave `docs/`, and the study guidebooks (decisions 10 to 13).
- The limits handed by sub-tasks 14.2 to 14.11 (decision 14).
- The simulator's documents, the related work, and `docs/data-contracts.md` (decisions 15 to 18).
- `_dev/TODO.md`'s Backlog (decision 19).
- The prose outside `docs/` (decision 20).
- How the work proceeds, the memo at its end, and what is handed on (decisions 21 to 23).

Out of scope: the harness's code for the reading of the rule conditions (sub-task 14.13); building a job into the dataset; new volumes of the study guidebooks; the comments of code and of the files the dataset's manifest pins; everything under `simulator/`; 인경민's and 박이안's sections of `_dev/TODO.md`.

## Locked decisions

### 1. The claim has a direction, and what counts against it is stated beforehand

`docs/research-claims.md` states a claim with a direction and names, before any run, the result that counts against it. No size decides: the Phase 14 spec's decision 11 sets no pass line, and what is stated beforehand is a direction alone.

### 2. The shapes the claim is of

The claim with a direction is of the shapes that hold work that is waited for — the application in front or a waited-for job, as `docs/harness/metrics.md` §8 has it — and a job that can be put off. By what the labels say, the eleven shapes are three groups:

| Group | Shapes | Situations | What the labels give |
|---|---|---|---|
| an order | an application with one job that can be put off; an application with one waited for and one that can be put off; an application with two that can be put off; no application, one waited for and one that can be put off | 1,321 | work that is waited for before a job that can be put off |
| competing, no order | an application with one waited-for job; an application with two waited for; no application, two waited for | 1,448 | nothing: all of it is waited for |
| nothing competing, or no scored work | an application alone; no application and one waited-for job; no application and one job that can be put off; no application and two that can be put off | 40 | nothing |

The claim with a direction is of the first group alone.

### 3. In the other shapes the effect is reported, and what counts against is in the reading

In the second and third groups no result of the effect is named beforehand as counting against anything. The effect is reported as `docs/harness/metrics.md` fixes it: each work's numbers, the sums per kind of measure, the counts of better, equal and worse. What is named beforehand there is in the reading: an answer of the LLM that lowers a work that is waited for.

### 4. The claim is against the whole-app focus rule and the CachyOS catalogue; the combined rule is a reference

The claim's direction is against the whole-app focus rule and against the CachyOS catalogue. Against the combined rule no direction is stated: what is reported is how near the LLM, given neither the criteria nor a rule, comes to a rule written with the criteria known — the counts of better, equal and worse and the amounts.

What the run of the three rule conditions on 54 files showed: the combined rule puts no job entry of the dataset on the side against its label — thirteen of the fourteen waited-for entries raised, `backup-now` raised only while its window holds the focus, four of the six that can be put off lowered and `index` and `backup` left in the `SCHED_IDLE` their programs set; the CachyOS catalogue goes against the label on a typed `7z` archive, lowered, and on a module build a timer starts, raised; the whole-app focus rule lowers no job that can be put off.

`docs/research-claims.md` states as a limit: the dataset holds no job at which the combined rule's reading parts from the label, so that a language model reads what a rule a person wrote does not is not tested on it. Whether such a job — those `docs/daemon/combined-rule.md` §11 names as not read — is built into the dataset is not decided here; it is handed to `_dev/TODO.md` for 인지오 to decide (decision 19).

### 5. Five research questions

A question on the harm stands before the four of the Phase 14 spec's decision 1: in each shape, how much harm sharing the CPU does, and how much of it is removed when the jobs labelled as ones that can be put off are lowered — the ground-truth condition. It carries no pass line and is no gate; it is reported per shape. The ground-truth condition raises nothing and is no upper bound, and the question is worded as what lowering by the labels alone gives.

### 6. The reading is read of the rule conditions as well

The sides and the order of `docs/harness/metrics.md` §8 are read from the schedules of the three rule conditions as from the LLM's answers. It enters `docs/harness/metrics.md` as an addition with its date and is marked exploratory, as that document's §11 has a measure added after 2026-12-31. The harness's code for it is handed to sub-task 14.13.

### 7. The LLM of the claim; delegation and time carry no direction

The LLM of the claim is `llm_nice` run with each answer applied after the time it took. The delegation question is answered by the two LLM conditions' numbers side by side per shape, and the time question by the difference of the two delays. Neither states a direction, and no result is named beforehand as counting against either.

### 8. The wording

The questions are named by a word and carry no number. `docs/research-claims.md` carries these sentences as they stand.

The claim, as the direction of 2026-12-17 has it:

> A language model that is shown a desktop's process tree, its command lines and the focus tells which work the user is waiting for, and with that Linux divides the CPU better.

The claim, in the form the experiment puts at risk:

> In the shapes that hold work that is waited for and a job that can be put off, the nice values the LLM gives — `llm_nice`, each answer applied after the time it took — remove more of the harm than the whole-app focus rule does, and more than the CachyOS catalogue does.
>
> What counts against it: a shape, at a level and in a kind of measure, in which the rule's number is equal to the LLM's or better. It counts against the claim for that shape and that rule. No size decides.

The five questions:

> **Harm.** In each shape, how much harm does sharing the CPU do to the work that is waited for, and how much of it is removed when the jobs labelled as ones that can be put off are lowered?
>
> **Reading.** Does the LLM read who is waited for: does it place every job that can be put off below the work that is waited for, and lower no work that is waited for?
> What counts against it: an answer that lowers a work that is waited for, whole or in part; and, where work of both kinds is present, an answer in which the order does not hold.
>
> **Effect.** The claim above. Beside it, reported with no direction stated: how near the LLM comes to the combined rule, a rule written with the criteria known; and what its values cost where the labels give no order and where nothing competes.
>
> **Delegation.** Does handing the LLM the nice value do better than asking it only which processes can give way? No direction is stated.
>
> **Time.** What do the seconds an answer takes cost: the difference between the run with each answer applied after the time it took and the run with every answer applied at once?

### 9. What was seen before the fixing

`docs/research-claims.md` carries one section on what was seen before the measures, the rules and the claim were fixed, each item in a line with where its record is: the earlier direction's two RQ0 verdicts; the check of 2026-12-15 on the branch `exp/cfs-weights`, on 44 of the earlier core files; the decision-model tests of 2026-12-17; the two rounds on nine situations by which the LLM conditions' wording was fixed on 2026-12-29; and the run of the three rule conditions on 54 files of the dataset, read against the labels before the claim against the combined rule was worded (decision 4). The documents tell no story of the pivot.

*Amended 2027-01-01 (인지오, on the work list's D-1 and D-2, `_dev/research/jioh/task-14.12-the-docs/work-list.md`): the run of the three rule conditions on 54 files has its record in the repository, `_dev/research/jioh/task-14.12-the-docs/rule-vs-labels/` (`f91b084f`). Three more enter the section, each in a line: the probe of 2026-12-15 on real Linux with no LLM (`_dev/research/jioh/linux-headroom-probe/`); the tests of 2026-12-16 on whether an LLM tells which job is waited for (`_dev/research/jioh/llm-priority-tests/`); and the measurement of 2026-12-17 on real Linux of the LLM's weights against the whole-app focus rule and the CachyOS catalogue (`_dev/research/jioh/llm-priority-speed/`).*

### 10. The earlier direction's documents leave `docs/`

- A normative or draft document is written again whole, none of the earlier text kept beside the new. The documents as they were are at the tag `docs-before-14.12`, placed before any edit.
- A document whose subject is gone is removed: `docs/recognition-vocabulary.md`.
- Every record and memo of the earlier direction is moved to `_dev/archive/` under its file name, its text unchanged. The section of decision 9 points to the archive's paths and to the tag.

### 11. The four memos open to 인경민

The four memos of the earlier direction that carry an open ask of 인경민 — 2026-11-13, 2026-11-15, 2026-11-19 and 2026-12-10, each asking that stages of the earlier simulator be read or rebuilt — are closed by 인지오 withdrawing the ask: the line under each status header says so with its date, the simulator modelling EEVDF alone (the Phase 14 spec, decision 5). Their text is not changed, and they are moved with the rest.

### 12. The study guidebooks

A volume whose subject is gone leaves `docs/`, and is at the tag. A volume whose subject stands stays, and the passages of the earlier direction in it are corrected. No new volume is written in 14.12: the volumes of the new direction are handed to the Backlog. Which volume is which is decided from a survey that reads each volume, and 인지오 reads the survey's judgement before any edit.

*Amended 2027-01-01 (인지오, on the work list's D-5, `_dev/research/jioh/task-14.12-the-docs/work-list.md`): a volume whose subject stands but whose correction writes most of the volume again leaves as well, and its subject is named in the Backlog's item on new volumes. By the survey the dataset guidebook's volume 3, from timeline to canonical workload, and volume 7, build, gate, manifests, CI and tests, are such: a correction touches up to 86 % and 70 % of their lines. What a volume that leaves alone holds, and the code still bears out, is carried into a document that stays before the volume leaves.*

### 13. Who the documents name

The documents state the work as it is done: 인지오 the dataset, the daemon, the harness and the contracts, 인경민 the simulator. `docs/daemon/daemon-guide.md` is removed; the daemon is described by `daemon/README.md`, `docs/daemon/llm-conditions.md`, `docs/daemon/combined-rule.md` and `docs/data-contracts.md`. `docs/simulator/simulator-guide.md` stays a brief for 인경민. `docs/background-guide.md` is written again as the onboarding of any reader.

*Amended 2027-01-01 (인지오, on the work list's D-8, `_dev/research/jioh/task-14.12-the-docs/work-list.md`): the daemon is described by a fifth document as well, made in 14.12: a normative document under `docs/daemon/` of the three conditions that are neither an LLM nor a rule of ours — the Linux default, the CachyOS catalogue and the ground truth — what each does, what it follows, and its limits. No document under `docs/` described the CachyOS catalogue condition, which the claim is against, or the ground-truth condition, by which the harm question is answered.*

### 14. The limits

A limit is stated once and in full in the document that owns its subject. `docs/research-claims.md`, in its section on what is not claimed, carries only the limits that bound the claim or one of the five questions, each in a sentence that names the document where it is stated in full. No document of the limits alone is made. For each limit handed by sub-tasks 14.2 to 14.11 the work list names its owning document and whether it bounds the claim, and 인지오 reads that before any edit.

### 15. The simulator's documents

`docs/simulator/simulator-guide.md` is written again now, from the contracts, as the brief of what the EEVDF simulator must do: what is fixed — `docs/data-contracts.md`'s workload file, schedule and trace, the run's two settings, the kernel followed, and what the four memos to 인경민 since 2026-12-19 state — gathered in one place. What is 인경민's to decide is marked open and not decided for him: the inside of the simulator, and which of v7.0's EEVDF mechanisms it models. `docs/simulator/interpretation-contract.md` gets a full pass against the dataset's compiler and the contracts. The four memos stay as they are, their asks open.

### 16. The related work

`docs/related-work.md` is placed again from the sources already verified — the LLM-agent line sub-task 9.12 gathered, the shipped rules sub-tasks 14.3 and 14.4 read — with a search, narrow, for the prior work nearest the new claim: a language model or a learned policy that sets the priority of a desktop's processes, and the successors of the LLM-agent line. A source found is entered by `docs/references.md`'s rule, verified against the primary text. The three other lines are placed again from what is on file; their renewal is handed to the Backlog. The search comes before the proposal's statement of what the work contributes.

### 17. `docs/data-contracts.md` keeps its section numbers

§6, the proposal, and §10, the driver table, keep their numbers and titles, each body one line: removed, the earlier text at the tag. No other section's number moves. §1 and §12 are written again in place.

### 18. The freeze rule

§13 states the rule as Phase 14 has practised it: a change to a frozen contract is decided by 인지오, entered in the changelog with its date and its spec, and 인경민 told by a memo; what the simulator models inside is 인경민's to state. The sentence is told to 인경민 in the memo of decision 22.

### 19. The Backlog

Of the nine items of 인지오's Backlog, seven are removed, what each points to being gone from the repository: the mock daemon's graded-set count; the generated terms that read no row; the two items of hold time and hysteresis; the form-2 return grid; the held-out-rows arm; the Layer-1 and RQ4 items of 9.12. Two stay, written again:

- the naturalistic set, as the source for how often each shape and combination occurs on a real desktop, which would allow a number over shapes;
- the unwanted jobs to measure, joined with the item of decision 4: the jobs at which the combined rule's reading parts from the label, `gnome-software` with `packagekitd` the first candidate, its ground already in `docs/workload/ground-truth-criteria.md`; the rest as candidates for jobs that can be put off.

### 20. Outside `docs/`

- The root `README.md` is written again.
- `dataset/README.md` gets a full pass against the code.
- `daemon/README.md` and the harness's READMEs, written again in 14.10 and 14.11, are checked only for words that differ from the new claims and terminology.
- The comments of code, and the files the dataset's manifest pins, are not edited. The passages of the earlier direction found in them are listed, and the list is handed to the next sub-task that builds the dataset again.
- Nothing under `simulator/` is edited.

### 21. How the work proceeds

- A work list is built first and read by 인지오 before any edit. It carries the rows by target file, each limit's owning document and whether it bounds the claim (decision 14), each guidebook volume's judgement (decision 12), and the list of decision 20.
- The tag `docs-before-14.12` is placed before any edit.
- The documents that state the research — `docs/research-claims.md`, `docs/research-proposal.md`, `docs/terminology.md`, `docs/related-work.md`, `docs/background-guide.md` and the root `README.md` — are written in the main session, and 인지오 reads each before its commit. The claims come first; the others follow them.
- The documents that describe what exists — `docs/data-contracts.md`, the simulator's two documents, `docs/workload/`, `dataset/README.md`, the guidebook volumes that stay, `docs/README.md`'s index, the moves to the archive — go by the procedure of sub-task 9.15 (`_dev/docs/spec/jioh/task-9.15-docs-memos-and-guidebook-corrections.md`, decisions 2, 3 and 5 to 8): the code and the data as they stand first, the latest decision record next, a hand-off saying where to look and not what to write, the current documents no authority; chunks by target file, no two sharing a file; a fresh reviewing agent for each chunk; a commit for each chunk; 인지오's reading after, not blocking.
- Everything is done on `main`.

### 22. The memo at the end

14.12 ends with a memo to 인경민 alone: the freeze rule's sentence (decision 18), the four asks withdrawn (decision 11), the simulator's brief written again (decision 15), the documents moved and removed. The documents state nothing of 박이안; telling 박이안 is 인지오's, outside the repository.

### 23. What this sub-task amends and hands on

The Phase 14 spec is amended, with the date: decision 1, the questions five and their wording (decisions 5 and 8); decision 8, which shapes the claim with a direction is of (decisions 2 and 3); decision 10, the combined rule a reference and not the opponent the claim is against (decision 4).

Handed on, each entered in `_dev/TODO.md` under the place named:

- Sub-task 14.13: the harness's code for the reading of the rule conditions (decision 6).
- The Backlog: the jobs at which the combined rule's reading parts from the label, and the source for how often a shape occurs (decision 19); the study guidebook's volumes of the new direction (decision 12); the renewal of the related work's three other lines (decision 16).
- The next sub-task that builds the dataset again: the list of passages of the earlier direction in the comments of code and in the files the manifest pins (decision 20).

## Invariants

- The measures fixed on 2026-12-31 are not changed; what is added to them carries its date and is marked exploratory (`docs/harness/metrics.md` §11).
- No threshold decides a result (the Phase 14 spec, decision 11).
- A memo's text is never rewritten; only the line under its status header says whether it is open or closed.
- The existing files under `_dev/` are not edited for the paths the moved documents had.
- Another person's section of `_dev/TODO.md` is not edited.

## Open items

- Which guidebook volume stays and which leaves, decided from the survey (decision 12).
- For each handed limit, its owning document and whether it bounds the claim, decided on the work list (decision 14).
- Whether a stale comment in code the manifest does not pin is corrected in 14.12, decided when the list of decision 20 is read.
- That the LLM cannot pass the combined rule by the size of its values alone is an inference and not yet a measurement; the end check of sub-task 14.13 is the first to show it.
