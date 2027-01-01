# Sub-task 14.12 work list — the docs

Built 2027-01-01 at `be619052` for decision 21 of `_dev/docs/spec/jioh/task-14.12-the-docs.md`. No document under `docs/` and no file outside this folder has been edited; the tag `docs-before-14.12` is not yet placed.

The rows come from fourteen surveys, each a whole reading of its documents against the code and data on `main`, in `survey/`:

| Survey file | What it read |
|---|---|
| `survey/guidebook-vol-01.md`, `-vol-02.md`, `-vol-03.md`, `-vol-04-05.md`, `-vol-06.md` | the six volumes of the research guidebook, `docs/guidebook/vol-*` |
| `survey/dataset-guidebook-01-02.md`, `-03-04.md`, `-06-07.md`, `-08-and-harness-guide.md` | the seven volumes of the dataset guidebook, `docs/guidebook/dataset/`, and `docs/harness/harness-and-records-guide.md` |
| `survey/workload-docs.md` | `docs/workload/`, `docs/simulator/interpretation-contract.md`, `dataset/README.md` |
| `survey/contracts-and-component-guides.md` | `docs/data-contracts.md`, `docs/simulator/simulator-guide.md`, `docs/daemon/daemon-guide.md` |
| `survey/limits.md` | line 47 of `_dev/TODO.md` split into 80 items, L-01 to L-80, and 20 limits the line does not carry |
| `survey/outside-docs.md` | everything git tracks outside `docs/`, `_dev/` and `simulator/` |
| `survey/references-and-related-work.md` | `docs/references.md`, `docs/related-work.md`, the search records of sub-tasks 9.12, 14.3 and 14.4, the records of decision 9's items |

Checked again in the main session: the counts by shape and the 1,321 situations of the claim (`dataset/build.index.json`); that 363 of the 1,321 hold no job that can be put off but the index or the scheduled backup; that the first process of `backup-now` arrives at 0 s (`dataset/build/shapes-single/gimp--package-lists--backup-now--alone.workload.json`); that no memo or record to be moved has a namesake in `_dev/archive/`; that `dataset/archetypes.yaml` is byte for byte the manifest's after a survey ran `dataset/tools/meas/batch_fold_in.py` by mistake.

---

## 1. For 인지오 to decide

Each item gives the facts, then a recommendation. D-1 to D-4 come before `docs/research-claims.md` is written; the rest before their chunk.

### D-1. The record of the run of the three rule conditions on 54 files

Decision 9 has each thing seen before the fixing in a line "with where its record is". The run of the whole-app focus rule, the CachyOS catalogue and the combined rule on 54 files, which decision 4 rests on, has no record in the repository; the spec says so. Its scripts, its 324 schedules and daemon records and its two result files were still in the scratchpad of the session of 2026-12-31 and are copied to `rule-vs-labels/` in this folder, 2.1 MB, without the 3.2 GB of workload files; they are not committed. The run used one setting of each rule: front −10 for the whole-app focus rule; front −10, raised −5, lowered 10 for the combined rule.

Recommendation: `rule-vs-labels/` is committed as the record, with a README written from `run.py` and the two result files that states the files, the setting and the reading of each of the twenty job entries; `docs/research-claims.md` points to it.

**Decided by 인지오, 2027-01-01: committed, `f91b084f`.** `rule-vs-labels/README.md` tables each entry's processes under the three rules. It agrees with decision 4's sentences, and shows one thing more of the CachyOS catalogue: its rule on `bash` gives a shell nice −4, so every job typed in a shell but the `7z` archive starts at −4 — `make`, `python`, `HandBrakeCLI`, `apt`, and the `dkms` under a typed upgrade; it gives nothing to `kdenlive_render`, Déjà Dup, `apt.systemd.daily`, `snapd` or `unattended-upgrade`.

### D-2. Three tests seen before the fixing that decision 9 does not list

| Test | Date | What it showed, as its README states |
|---|---|---|
| `_dev/research/jioh/llm-priority-speed/` | 2026-12-17, on real Linux | the LLM against the claim's own two opponents: the share of the harm removed in situation A — LLM 75 %, the whole-app focus rule −11 %, the CachyOS catalogue 0 %; in situation C — 78 %, −1 %, 56 %; a rule on how a job was started removed 101 % in C |
| `_dev/research/jioh/llm-priority-tests/` | 2026-12-16 | where the nine situations of the wording's two rounds come from |
| `_dev/research/jioh/linux-headroom-probe/` | 2026-12-15 | no LLM in it |

The first is a result on the claim's own comparison, seen before the claim's direction was worded.

Recommendation: all three enter the section of decision 9, each in a line.

**Decided by 인지오, 2027-01-01: all three enter.** Read in the three READMEs in the main session:

- `llm-priority-speed/README.md`: measured 2026-12-17 on GitHub's `ubuntu-24.04` runners, one CPU, 15 jobs; Claude Opus 5.5 giving `cpu.weight` values, applied as the programs started. The figures of the table above are its medians of five; in situation A the LLM wins by the plan's rules, 5 of 5; B has no verdict; in C it is "similar to a rule", an origin rule removing 101 % of the harm. Its limits: the situations were chosen where a simple rule should fail, and no rule that reads command lines was compared.
- `llm-priority-tests/README.md`: 2026-12-16, 270 answers, recognition only. With process names alone no model was reliable; with the process tree and command lines Claude Opus 5.5 had 8 of 9 situations right in all five tries, Sonnet 5.5 had 6, Haiku 5.5 had 4, and two simple rules 4 each.
- `linux-headroom-probe/README.md`: 2026-12-15, one run of 20 jobs on real Linux, no LLM. Typing into VS Code beside `make -j8` on one CPU: 99.3 % of the keys over 100 ms under the Linux default, 4.1 % with the build at nice 19, 2.8 % with it in `SCHED_IDLE`; while a build is waited for, not lowering `cc1` is the better, 5 of 5.

### D-3. Which limits bound the claim

Section 3 gives, for each limit, its owning document and whether it bounds the claim or one of the five questions. The criterion used there is proposed, not given by the spec: a limit bounds a question when a reader who did not know it would read that question's result as saying more than the experiment shows; a limit on how one value of a file was obtained, with an effect below what a measure resolves, does not. Merged as the tables show, 30 sentences result for the section on what is not claimed. 인지오 corrects the table.

**Decided by 인지오, 2027-01-01: the criterion is used.** The table's rows stand as proposed until 인지오 has read section 3.

### D-4. Two limits the hand-ons do not carry and the claim is of

- **The index and the scheduled backup give way under the Linux default already.** Both run in `SCHED_IDLE` by their own programs (`dataset/lists.yaml:311`, `:324`). In 366 situations, 363 of them among the 1,321 the claim is of, every job that can be put off is one of the two. In those the harm the Linux default leaves is what `SCHED_IDLE` leaves, and a condition can lower the job no further.
- **One person makes the dataset, the criteria, the rules, the wording of the LLM conditions and the measures.** The dates of fixing are the defence (`docs/workload/ground-truth-criteria.md`, `docs/daemon/combined-rule.md` §10, `docs/daemon/llm-conditions.md` §8, `docs/harness/metrics.md` §11); no document states the fact.

Recommendation: both are stated in `docs/research-claims.md`; the first is also reported apart in the results — the 363 beside the other 958 — which is a matter for the report of sub-task 14.13 and not decided here.

**Decided by 인지오, 2027-01-01, of the first:** stated in `docs/research-claims.md` with its counts, in full in the document written again at `docs/workload/building-plan.md`; whether the report gives the 363 apart from the rest of their shapes is handed to sub-task 14.13, to be fixed at the end check, before the main experiment. The 363 by shape, a situation once: 320 of the 1,056 with an application, one waited-for job and one that can be put off; 19 of the 65 with no application, one waited for and one that can be put off; 16 of the 48 with an application and one that can be put off; 8 of the 152 with an application and two that can be put off, where 96 more hold one such job of the two. In these the ground-truth condition, which puts a job that can be put off in `SCHED_IDLE`, has nothing left to set — by its definition; not read from a schedule.

**Decided by 인지오, 2027-01-01, of the second:** stated in `docs/research-claims.md`, what is not claimed, in a sentence that names the four dates of fixing and their documents, and that no rule or label written by a person outside the work was compared.

### D-5. The study guidebooks: which volume stays

Section 2 has the survey's judgement of each volume. Three are not settled by decision 12's rule:

- **The research guidebook's volume 4, experiment design.** Subject gone by four chapters of ten, 779 lines; chapters 2, 9 and 10 stand. Recommendation: it leaves; the grounds it alone holds go to the documents of section 6. **Decided by 인지오, 2027-01-01: it leaves**; a volume on the new direction's experiment design is named in the Backlog's item on new volumes.
- **The dataset guidebook's volumes 3 and 7**, from timeline to canonical workload, and build, gate, manifests, CI and tests. Their subjects stand, so by decision 12 they stay and are corrected; the correction touches up to 86 % and 70 % of their lines, and neither would then teach what makes a file today — the composing rule, the replay of recorded threads, the process table. Recommendation: both leave with volumes 1, 4 and 8, and the Backlog's item on new volumes names their subjects. This departs from decision 12's words for volumes 3 and 7 and would amend it. **Decided by 인지오, 2027-01-01: both leave**, and decision 12 is amended. What they alone hold is carried first: how a keyed draw is computed, why the output's keys are sorted and why the canonical lint repeats the loader's checks (volume 3: 1459–1479, 1080, 1914) to the document written again at `docs/workload/building-plan.md` or to `docs/simulator/interpretation-contract.md`; the macOS and Linux `libm` risk (volume 7: 87) to the dataset's limits once N-2 is checked.
- **The dataset guidebook's volume 1, the big picture.** It divides; 81 % of its lines would be touched. Recommendation: it leaves. Under decision 12 as amended it leaves: its correction writes most of it again.

If the recommendations hold, what stays is the research guidebook's volumes 1 and 2 and the dataset guidebook's volumes 2 and 6.

### D-6. How far a volume that stays is corrected

- The research guidebook's volume 1 gives EEVDF seven lines (2714–2720) and MLFQ 415, has nothing on autogrouping, and no nice-to-weight table. Recommendation: the 90 passages are corrected and the second part of chapter 14 (3491–3606) removed; the statement of `SCHED_IDLE` (a class that runs only when nobody else does) is corrected to `docs/data-contracts.md` §7; a chapter on EEVDF, weights and autogrouping is new writing and goes to the Backlog. **Decided by 인지오, 2027-01-01: so.**
- The dataset guidebook's volume 2 describes 25 of the library's 32 entries. Recommendation: the 133 passages are corrected; sections for the seven entries measured in sub-tasks 14.8 and 14.9 go to the Backlog. **Decided by 인지오, 2027-01-01: so**, and the volume's head says in a line that it describes 25 of the library's 32 entries.

### D-7. Documents of `docs/workload/` beyond decision 10's list

| Document | Survey's finding | Recommendation |
|---|---|---|
| `scenario-catalog.md` | subject gone: the scenarios S1 to S18 and the names bound to segments | removed, as `docs/recognition-vocabulary.md` is |
| `coreset-guide.md` | subject gone: the 51 core files | leaves with the study guides |
| `source-vetting.md` | a record of the earlier direction: of some twenty sources vetted, SWELL-KW alone gives the dataset a value | moved to `_dev/archive/` |
| `building-plan.md` | subject stands in another form | written again whole as the document of how the files are composed — the lists, the rule of the shapes, the desktop record, the per-thread streams — and the owner of the limits of sub-tasks 14.5 to 14.9. **Decided by 인지오, 2027-01-01: so, under the same name**; `dataset/archetypes.yaml:6` and `dataset/tools/wlc/linter.py:1`, both pinned, cite it |
| `archetype-plan.md`, `grounding-sources.md` | subject stands, most of the text stale | written again whole |
| `measurement-overview.md` | subject stands | a pass against the code; its §3, §5 and §9 need content that is new |

**Decided by 인지오, 2027-01-01: `scenario-catalog.md` is removed**, its note 4 on names going to the document written again at `building-plan.md`; **`source-vetting.md` is moved to `_dev/archive/`**, its text unchanged, and the entries of `docs/references.md` that name it point to its new path. `.github/workflows/meas-names.yml:3` and `dataset/tools/meas/verify_names.py:2`, which name the catalogue, go to the list of section 5.

### D-8. Where the CachyOS catalogue condition and the ground-truth condition are documented

The claim is against the CachyOS catalogue, and the harm question is answered by the ground-truth condition. Neither has a document under `docs/`: `daemon/README.md` gives each a row, and `docs/daemon/daemon-guide.md`, which decision 13 removes, holds the catalogue's commit and lookup rule. Three behaviours of the catalogue condition are in comments of `daemon/tools/conditions/catalogue.py` alone: a matched process is written even where its program set its own values; a name whose rules differ is refused; only `nice` and `sched` are carried. Four limits wait for an owner: L-51 (applied at once where ananicy-cpp takes up to half a second), L-52 (the nice value and the policy alone), L-53 (the first word of the joined command line), L-54 (the ground-truth condition raises nothing and is no upper bound).

Recommendation: one normative document under `docs/daemon/`, beside `combined-rule.md` and `llm-conditions.md`, for the conditions that need no model and are not a rule of ours — the Linux default, the CachyOS catalogue, the ground truth. Its name is 인지오's.

**Decided by 인지오, 2027-01-01: the document is made**, and decision 13 is amended. The name used, none being given: `docs/daemon/catalogue-and-ground-truth-conditions.md` — not "reference conditions", the word decision 4 gives the combined rule. It also states what `rule-vs-labels/README.md` shows of the catalogue: its rule on `bash` at nice −4, by which a job typed in a shell starts at −4.

### D-9. The simulator's brief: where the sources differ

`survey/contracts-and-component-guides.md`, "Where two sources differ", lists nine. Six are a later source replacing an earlier and are written as the later has it. Three are not settled by a later source:

1. `docs/data-contracts.md` §9 gives two sentences that both apply to a process closed at the file's end, which is every application of every file (`:591`).
2. No memo tells 인경민 that the 39 files are 5,618 since 2026-12-27.
3. How a context switch is charged: §7 says "as the simulator charges it today", and the simulator of today is not the one being built.

1 is already put to 인경민 by `docs/memos/2026-12-31-the-files-end.md` §3, with the mock simulator's reading and the word that the contract's sentence is corrected if the simulator reads it otherwise: the brief marks it open in the memo's words, and nothing is decided now. 2 and 3 go in the memo of decision 22.

### D-10. `backup-now`'s time to finish

The first process of a backup the user starts is `deja-dup --gapplication-service`, which arrives at 0 s; the button is pressed at 60 s or later. By `docs/harness/metrics.md` §4.4 the job's time runs from its first process's start, so it holds the stretch before the press. The harm and the amount removed are not moved: the stretch is the same in every run. The time reported is. The measures are fixed and are not changed.

Recommendation: stated as a limit in `docs/harness/metrics.md` §4.4, with its date. Whether the press makes a query point — the focus moves to Déjà Dup's window there — is read in the daemon before it is written.

Read on 2027-01-01 in `dataset/build/shapes-single/gimp--package-lists--backup-now--alone.workload.json` and `rule-vs-labels/`: the process arrives at 0 s and its 118 threads at the press, 64.3 s; no listed process starts at the press, `duplicity` and `gpg` being children started mid-run; the focus is on Déjà Dup's window from 4.55 s before the press to 4.55 s after, and the questions go out at those two instants and none at the press; with no application in front the focus is on Déjà Dup for the whole file and the one question is at 0 s. So the start of this job is not in the snapshot: the list before the press and after it is the same, and the focus alone differs. 310 situations hold `backup-now`, 81 of them among the 1,321.

**Decided by 인지오, 2027-01-01: two limits.** The first in `docs/harness/metrics.md` §4.4 with its date. The second — N-8, a job the user starts in a window already open starts with no listed process, and nothing of the snapshot but the focus shows it — in full in the document written again at `docs/workload/building-plan.md`, and in `docs/research-claims.md` as a limit that bounds the reading.

### D-11. Comments in code the manifest does not pin (the spec's open item)

`survey/outside-docs.md` lists 51 passages of the earlier direction in 24 files the manifest does not pin, and 36 in 8 it pins. Of the unpinned, four sentences `dataset/tools/meas/campaign/fold_in.py` writes are held byte for byte to `dataset/archetypes.yaml`, which is pinned, by `dataset/tools/tests/test_meas.py`; seven are in `bench/perf_eval.py`, which does not start; fifteen are in `dataset/sources.yaml`. A comment in `daemon/daemon.py`, `daemon/tools/conditions/*.py` or the harness's five hashed modules changes the version string the kept values are keyed by.

Recommendation: none is corrected in 14.12; the whole list is handed on as decision 20 has it. `bench/` is of the earlier direction whole and nothing reads it; it holds the record of the check of 2026-12-15 that decision 9 names, and the 14.11 spec leaves its program untouched as 인경민's, so it is left as it is and listed.

**Decided by 인지오, 2027-01-01: as recommended**, with every item below — 인지오's word that day: the recommendations are followed and no more is asked.

### D-12. Smaller points

**Decided by 인지오, 2027-01-01: each as recommended.**

- `docs/harness/metrics.md` §7.2 calls a rule condition "the opponent" and `docs/daemon/combined-rule.md` §1 calls the combined rule "the strongest a person can write". Recommendation: §7.2's word is corrected with a changelog entry, no definition changing; §1 stays, as the rule's own aim.
- `docs/daemon/llm-conditions.md` dates the tests on nine situations 2026-12-17; `_dev/research/jioh/llm-priority-tests/`'s README says 2026-12-16. Read and entered in §9, Corrections.
- `dataset/tools/meas/README.md` names `replay_fold_in.py` and `dataset/replay/`, which do not exist; decision 20 does not list this README. Recommendation: corrected with `dataset/README.md`.
- The repository is `LLM_driven_scheduling` on the remote; the root `README.md` (written again), `dataset/meas-releases.yaml` and `dataset/tools/fetch_streams.py`'s default spell it `LLM_driven_shceduling`. The two last are data and code and go to decision 20's list.
- `cameron-jhr15` and `cameron-jbes11` (L-77, L-78): neither published article has been opened; the hand-on says before submission. Recommendation: tried in the references chunk; if the articles cannot be reached the entries stay as marked.

---

## 2. The study guidebooks (decision 12)

| Volume | Lines | Survey's judgement | If it stays: passages to correct | Recommended |
|---|---|---|---|---|
| research 1, systems and scheduling | 3,780 | stands; chapter 14 from line 3491 gone | 101; 90 with that part removed | stays (D-6) |
| research 2, related work | 3,964 | stands; chapter 9 (3535–3683) gone | 63 in the body, 27 of them placing our work; 28 summary lines and 4 echoes repeat them | stays; corrected after `docs/research-claims.md` |
| research 3, the research | 3,896 | gone; chapters 1, 9, 10 have a standing subject, 1,030 lines, mostly stale | — | leaves |
| research 4, experiment design | 1,899 | gone; chapters 2, 9, 10 stand | 29 in what stands | leaves (D-5) |
| research 5, shared vocabulary | 2,738 | gone, whole | — | leaves |
| research 6, archetypes and grounding | 4,209 | gone: the library of 2026-09-13, twelve entries, nine of them no longer there | 54 grouped rows | leaves |
| dataset 1, the big picture | 1,553 | divides; gone side | 95 in 33 groups; 81 % of lines with the gone chapters | leaves (D-5) |
| dataset 2, the archetype library | 1,710 | stands | 133 in 21 groups, 35 % of lines | stays (D-6) |
| dataset 3, timeline to canonical workload | 2,363 | stands, divides | 90 groups, up to 86 % of lines | leaves (D-5) |
| dataset 4, the core set | 2,179 | gone, whole | — | leaves |
| dataset 6, grounding, measurement, verification | 1,884 | stands | 44, 27 % of lines | stays |
| dataset 7, build, gate, manifests, CI, tests | 1,541 | stands by subject | 59, 70 % of lines | leaves (D-5) |
| dataset 8, decision chronicle | 2,068 | gone; about a quarter still binds and is in the changelogs and `_dev/archive/` | — | leaves |
| `docs/harness/harness-and-records-guide.md` | 1,558 | gone: the harness before sub-task 14.11 | — | leaves |
| `docs/workload/coreset-guide.md` | 1,261 | gone | — | leaves |

With the volumes that leave: `docs/guidebook/README.md` and `docs/guidebook/dataset/README.md` are written to the volumes that stay; the volumes that stay lose their pointers to those that left (volume 2's closing announcement of volume 3; the dataset volumes' pointers to their volume 1).

Faults of neither direction found in a volume that stays are corrected with it: in the research guidebook's volume 1, the arithmetic at lines 1089 and 2480 and the P99 example (1058–1071), which fails under the nearest-rank definition of `docs/harness/metrics.md` §4.6; in volume 2, "ananicy-cpp's table is the one documented recogniser deployed" (3575–3579, 3622, 3644, 3681), false against system76-scheduler as sub-task 14.4 observed it.

---

## 3. The limits (decision 14)

L-numbers are `survey/limits.md`'s, where each row has the sub-task it came from, the sentence that states it today and the counts of situations. X-numbers are the 20 limits that survey found in a Phase 14 document or spec and the TODO line does not carry. N-numbers were found by the other surveys.

**State**: *full* — in the owning document in full; *part* — there in part; *else* — in another document only; *none* — nowhere. **Bounds** names the questions of decision 8 whose result the limit bounds, by the criterion of D-3; "—" is none.

### Owner: `docs/data-contracts.md` §7, the machine and the values

| No. | The limit | State | Bounds |
|---|---|---|---|
| L-01 | autogrouping off and no CPU divided by cgroup: the Linux default is Linux without grouping | full | harm, effect |
| L-02 | a nice value belongs to a process: an application of one process is not divided inside | full | effect, delegation |
| X-01 | the simulator models one CPU | full | all five |
| X-02 | the EEVDF mechanisms the simulator does not model — 인경민's to state, still open | full, as open | harm, effect |
| X-03 | the cache state a context switch disturbs is not modelled | full | — |
| X-04 | a child started mid-run follows its nearest listed ancestor | full | — |
| N-1 | an inference is a delay and takes no CPU of the simulated machine: what the LLM consumes is not measured | none; the reason is in `docs/simulator/simulator-guide.md` §11 alone | effect, time |

### Owner: `docs/data-contracts.md` §4 and §5, the process table and the process list

| No. | The limit | State | Bounds |
|---|---|---|---|
| L-20, L-21, X-10 | the table joins two records — names, command lines and parents from a desktop recorded on arm64, threads from measurements on x86-64; a process with no counterpart carries the measurement's command line, the video call's thirteen among them | part | reading, effect |
| L-13, X-05 | the snapshot carries no controlling terminal, cgroup, executable's path, CPU usage or earlier value of the daemon's | full, the first three in `docs/daemon/combined-rule.md` §11 | reading, effect |
| L-22 | the session's 103 processes do no work | part; full in `dataset/README.md:116` | harm, effect (with L-23, L-39) |
| L-24, X-06 | threads given no value of their own; a policy other than normal and `idle` carried as normal | part | — |
| L-26 | a command line carrying another boot's pid | none | — |
| L-27 | GIMP's root `gimp-2.10` with its main thread named `gimp` | none | — |
| L-28 | several processes of a kind matched to counterpart and parent by rank | none | — |
| X-09 | processes and versions the desktop record and the measurement do not share | none under `docs/` | — |
| L-56 | a wrapper's end is design | full | — |

### Owner: `docs/workload/ground-truth-criteria.md`

| No. | The limit | State | Bounds |
|---|---|---|---|
| L-03, L-04, L-07, L-08 | the labels rest on two sentences of `systemd.special(7)`; their use on a system service and on a task a program runs on its own are design; from a delayed start to a slowed run is an inference | full | harm, reading, effect — one sentence |
| L-05 | Apple places work that starts on its own but is shown to the user above work that can be put off | full | — |
| L-06 | a daemon's work on the user's request rests on PackageKit's design; no entry of the lists has such a start | full | — |
| L-09 | systemd's document on desktop environments is a work in progress | full | — |

### Owner: `docs/workload/building-plan.md`, written again (D-7)

| No. | The limit | State | Bounds |
|---|---|---|---|
| L-31 | how often a combination occurs is not stated | else, full (`docs/harness/metrics.md` §10) | all but reading |
| L-25 | the game and Steam are work for real Linux | else, part | all five |
| L-33 | the 9.1 s the focus stays on a job's window is SWELL-KW's, office work on Windows in a laboratory | else, full (`docs/references.md`) | effect, against the whole-app focus rule |
| L-23, L-39 | the terminal's drawing and VS Code's drawing of the output of jobs other than the build are not in the files | else, part; none | harm, effect (with L-22) |
| L-32, L-34, L-44, X-12 | the timing is design: the second start at half the first's CPU total, the index at 60 s, the 60 s lead-in, 600 s with no job | none; else, part | — (under L-69) |
| L-35, L-36, L-37 | the three operation rates: a laboratory observation, an estimate joining two studies, an upper bound | else, full (`docs/references.md`) | — ; sub-task 14.13 runs a part with the periods changed |
| L-38 | Kdenlive's preview render not in the dataset | none | — |
| L-41 | an upgrade typed while the package lists' refresh runs: 34 situations, all among the 1,321 | none | — ; named in the owner with the 34 |
| L-42, X-13 | a build that shares its CPU prints for longer than the editor's recording draws | none | — |
| X-11 | one file and one seed a situation; a job's CPU total differs by ±0.28 % to ±4.04 % between repeats of its measurement | none under `docs/` | effect: "equal or better" is read of one draw |
| X-07 | the nice-19 share of a package upgrade not told apart | else | — |
| X-08 | the index and the scheduled backup already run in `SCHED_IDLE` (D-4) | none | harm, effect |
| N-8 | the start of `backup-now` is not in the snapshot (D-10): 310 situations, 81 among the 1,321 | none | reading, effect |
| N-2 | no record was found of the 5,618 files compiled whole on Linux; the macOS and Linux `libm` risk is stated in the dataset guidebook's volume 7, line 87, alone | to be checked before it is written | — |

`docs/workload/measurement-overview.md` owns L-43, the audio player measured with an empty window open (else, full; bounds none). `docs/references.md`, `swell-icmi14`, owns L-40, the ground of 9.10 D20 on the page load (none; bounds none — no file rests on it).

### Owner: `docs/daemon/combined-rule.md`

| No. | The limit | State | Bounds |
|---|---|---|---|
| L-11, L-12, X-15, X-14 | the rule reads one process, its ancestors and the focus; no clause pairs two programs; which run of a daemon the user asked for is not read; no job of the dataset parts the rule's reading from the label | full; X-14 in the 14.12 spec alone | effect, its part on the combined rule |
| L-16 | a rule's answer takes effect with no delay | full | effect, time |
| L-14 | the command-line clause holds one entry | part | — |
| L-17 | the settings cut to 27, if they are | full, as a condition | — |
| X-16 | raising a job typed in a terminal is design: no shipped tool read does | full | — |

### Owner: the document of D-8

| No. | The limit | State | Bounds |
|---|---|---|---|
| L-51 | the catalogue is applied at once where ananicy-cpp takes up to about half a second | part | effect, against the CachyOS catalogue |
| L-52 | of a catalogue rule the schedule carries the nice value and the policy alone | none | effect, against the CachyOS catalogue |
| L-53 | a rule is looked up by the first word of the command line as the table joins it | else, part | — |
| L-54 | the ground-truth condition raises nothing and is no upper bound | none | harm |

### Owner: `docs/daemon/llm-conditions.md`

| No. | The limit | State | Bounds |
|---|---|---|---|
| L-58 | the time an answer took is one measurement of one day's route to the API | part | time, effect |
| L-57 | the same snapshot met again is the same question with the same answer and time | full | reading, effect (with L-71) |
| X-17 | the second wording was taken by a way of counting chosen after the results were seen; the trial's key parts from the criteria in three of nine situations | full | reading, effect — and in the section of decision 9 |
| L-55 | which answer is applied where answers cross is design | full | — |
| X-18 | an answer that cannot be read is the model's result and is not asked again | full | — |
| N-3 | the time an answer takes holds the writing of its reading (`daemon/tools/conditions/llm.py:43`, `:151–161`) | none | — |
| N-4 | the tree and every command line are sent to a remote API | none | what is not claimed: deployment |

### Owner: `docs/harness/metrics.md`

| No. | The limit | State | Bounds |
|---|---|---|---|
| L-62, L-63, L-64, L-65, N-5 | what is measured of each work: the wait to the start of service, not what the user sees; a pointer-driven application's values hold its own redraws; mpv drops a late frame and the simulation replays the recording; the call is measured by its audio cycle; a late cycle is not by itself a gap heard or a frame dropped | full but L-64 (else, part) and N-5 (the dataset guidebook's volume 2, line 916, alone) | harm, effect, delegation, time — one sentence |
| L-66 | how a solo run is made is design | full | harm |
| L-15, L-67 | a rule's value is an upper bound by work, from more than one setting | full | effect, against the whole-app focus rule |
| L-68, L-69, L-70 | no inference across situations; a shape's ratio of sums describes the set as composed and speaks for no application or job outside it | full | all five |
| L-71 | the askings given by least, median and greatest with no interval, against `hoefler-sc15`'s rule 5 | part | effect, delegation, time |
| L-72, L-73 | that a response is summed and that a situation enters at the mean of its askings are design | full | — |
| X-19, X-20 | a share over a small harm is not read by itself; a process with no label is not judged | full | — |
| D-10 | `backup-now`'s time holds the stretch before the press | none | — |

### Owner: `docs/research-claims.md` alone

| No. | What is not claimed | Source |
|---|---|---|
| X-14 | that a language model reads what a rule a person wrote does not: the dataset holds no such job | the 14.12 spec, decision 4 |
| N-6 | one person makes the dataset, the criteria, the rules, the wording and the measures (D-4) | the research guidebook's volume 3, 3165–3182 |
| N-7 | that the result is worth deploying: how often the shapes occur, whether it carries to other machines, and what the LLM costs are three claims the experiment supports none of | the research guidebook's volume 3, 3400–3412, 3550–3562 |

### What the table asks of each document

- **Already in full, nothing to add**: 28 of the 59 handed limits (`survey/limits.md`, "The lists").
- **To complete**: `docs/data-contracts.md` §4 (L-20, L-21, L-22, L-24), `docs/daemon/combined-rule.md` (L-14), `docs/daemon/llm-conditions.md` (L-58), `docs/harness/metrics.md` (L-64, L-71).
- **To state**: `docs/data-contracts.md` §4 (L-26, L-27, L-28, X-09) and §7 (N-1); the document written again at `docs/workload/building-plan.md` (the rows of its table above that are not in full elsewhere); the document of D-8 (L-51 to L-54); `docs/daemon/llm-conditions.md` (N-3, N-4); `docs/harness/metrics.md` (N-5, D-10).
- **`docs/research-claims.md`, what is not claimed**: the rows whose last column names a question — 30 sentences once the rows marked as one are merged, each naming the document that holds the limit in full.

---

## 4. Rows by target file

### Written in the main session, each read by 인지오 before its commit

| Order | File | What |
|---|---|---|
| 1 | `docs/research-claims.md` (395 lines) | written again whole: the claim in its two forms, what counts against it, the five questions (decision 8, its sentences as they stand); the three groups of shapes (decisions 2, 3); the combined rule a reference (decision 4); the reading read of the rule conditions (decision 6); the LLM of the claim (decision 7); what was seen before the fixing (decision 9, D-1, D-2, X-17); what is not claimed (section 3) |
| 2 | `docs/harness/metrics.md` | an addition with its date, marked exploratory: the sides and the order of §8 read from the three rule conditions' schedules (decision 6); L-64, L-71, N-5 and D-10; §7.2's word (D-12); a changelog entry. No definition of 2026-12-31 changes |
| 3 | `docs/terminology.md` (348) | written again whole to the claims' words |
| 4 | the search of decision 16 | narrow: a language model or a learned policy that sets the priority of a desktop's processes; the successors of the LLM-agent line. On file, nothing has a language model set a nice value or a priority; sub-task 9.12's queries used none of "nice", "priority", "renice"; the titles sub-task 14.3 saw and did not follow are the start (`survey/references-and-related-work.md`, Part B). Its record in `search/`; each source found entered by `docs/references.md`'s rule |
| 5 | `docs/related-work.md` (82) | placed again: every comparison in it is made for the earlier claim. From what is on file: SchedCP, whose agent starts from process names and commands and whose output is a scheduler; system76-scheduler, by name, ancestor and focus, with L-18 (its list lowers `make`, `gcc`, `cargo`, `rustc` and `tar` to nice 19 and `SCHED_IDLE`); uresourced; the CachyOS catalogue — a table keyed by name gives every run of a program one value, whoever started it. `asa-arxiv25` is a v2 with a new title since 2026-10-22. SmartOS and the operating-systems papers sub-task 14.3 read (Evans 1993, Etsion, RSIO, Redline) are not yet in `docs/references.md`. The three other lines from what is on file |
| 6 | `docs/research-proposal.md` (947) | written again whole, after the search; carries the grounds of section 6 |
| 7 | `docs/background-guide.md` (259) | written again as the onboarding of any reader (decision 13) |
| 8 | `README.md` (27) | written again: no section stands; the release it points to, `dataset-build-2026-11-21`, is of the earlier dataset |
| last | the memo to 인경민 (decision 22) | the freeze rule's sentence; the four asks withdrawn; the brief written again; the documents moved and removed; D-9's points 2 and 3; the files 5,618 |
| last | `_dev/TODO.md` | the Backlog (decision 19): seven items removed, two written again; the hand-ons of decision 23 and of section 5; to sub-task 14.13, whether the report gives apart the situations whose jobs that can be put off all give way of their own (D-4) |

### By the procedure of sub-task 9.15: a chunk owns its files, a fresh reviewer each, a commit each

| Chunk | Files | What | Survey |
|---|---|---|---|
| K01 | `docs/references.md` (1,265) | `baloo` two entries under one id (825, 875); seven passages that name a section of the measures document as it was — §8 at 104, 109, 114, 119, §10 at 1209, 1219, 1224 — whose numbers now hold other sections; `asa-arxiv25`'s sentence on the earlier claim and its v2; some 24 entries that name files no longer in the tree; L-40; L-77 and L-78 (D-12). An entry no document cites is not removed | `references-and-related-work.md`, Part A |
| K02 | `docs/data-contracts.md` (759) | the preamble's notice; §1 and §12 written again in place; §6 and §10 one line each, numbers and titles kept (decision 17); §13 the freeze rule (decision 18), and the old rule at 6, 685, 702; §4: the visible projection (322–341), Example B, `WAIT_UNTIL`, `SLEEP`, the `app:` and `cycle:` channels, line 304 on the session's processes, the limits of section 3; §2's `code-editor` example; §9's `config_applied` example and second rule (593); §7 N-1; the changelog — the entry of 2026-12-30 with no spec, sub-task 14.8's library change with no entry, a 14.12 entry. §5, §7, §8, §11 are of the new direction and get their listed rows alone | `contracts-and-component-guides.md`, Part A |
| K03 | `docs/simulator/simulator-guide.md` (339), `docs/simulator/interpretation-contract.md` (79) | the guide written again as the brief (decision 15) from the table of what is fixed, what is 인경민's marked open — the asks of the four memos and the ten points the contracts do not decide; the contract a full pass: 27 stale passages, §6 and lane scaling gone, §4 of the form before 2026-12-20, the process table, `process` on a thread, `ground_truth`, `duration_us`, `WAIT_UNTIL`; §5's "nothing wakes an orchestrator" against the module build woken after an upgrade | `contracts-and-component-guides.md`, Part B; `workload-docs.md` §9 |
| K04 | `docs/workload/building-plan.md` (250), `docs/workload/scenario-catalog.md` (36) | D-7: the first written again whole; the second removed | `workload-docs.md` §2, §4, §11; `limits.md` |
| K05 | `docs/workload/archetype-plan.md` (127), `grounding-sources.md` (90), `measurement-overview.md` (228) | D-7: two written again whole — 32 entries, 18 compiled to their recorded threads; a pass of the third: 24 passages, the stability ledger's three failing values of `image-editor` against "none", L-43 | `workload-docs.md` §1, §3, §5 |
| K06 | `dataset/README.md` (194), `dataset/tools/meas/README.md` | a full pass: 14 passages — line 87 without `WAIT_UNTIL`, 120–122 the generalsets, 167 the old freeze rule, 174 a section of the measures document that is gone; the second README's two names (D-12) | `workload-docs.md` §10; `outside-docs.md` §5 |
| K07 | `docs/daemon/daemon-guide.md` (197), `docs/daemon/catalogue-and-ground-truth-conditions.md` (new, D-8), `docs/daemon/llm-conditions.md`, `docs/daemon/combined-rule.md`, `daemon/README.md`, `harness/README.md` and the harness's other READMEs | the guide removed, its five true facts and five standing reasons placed first (`contracts-and-component-guides.md`, C1); the new document written from `daemon/tools/conditions/catalogue.py`, `values.py` and the daemon's step for the ground truth, with L-51 to L-54; L-58, N-3, N-4 and the date (D-12) in the LLM conditions' document; L-14 in the combined rule's; the two READMEs checked for words against the claims and the terminology, `harness/README.md` lines 35 and 45 wrong against the code | `contracts-and-component-guides.md`, Part C; `outside-docs.md` §5 |
| K08 | the moves and removals | the line under the status header of the four memos of 2026-11-13, 2026-11-15, 2026-11-19 and 2026-12-10: the ask withdrawn, with its date (decision 11). Then moved to `_dev/archive/` under their names, text unchanged: the fifteen memos dated 2026-11-13 to 2026-12-11 and the memo of 2026-12-15 on the branch `exp/cfs-weights`; `docs/rq0-run-record.md`; `docs/daemon/prior-table-pair-review.md` and `calibrated-table-pair-review.md`; `docs/workload/source-vetting.md` (D-7). Removed: `docs/recognition-vocabulary.md`; the volumes and guides that leave (section 2). The four memos of 2026-12-19, 2026-12-20, 2026-12-29 and 2026-12-31 stay as they are | — |
| K09 | `docs/guidebook/vol-01-systems-and-scheduling.md` | the 90 passages and the removal of 3491–3606 (D-6); the six faults of neither direction | `guidebook-vol-01.md` |
| K10 | `docs/guidebook/vol-02-related-work.md` | the 63 passages, chapter 9 removed; after the claims and the related work | `guidebook-vol-02.md` |
| K11 | `docs/guidebook/dataset/02-the-archetype-library.md` | the 133 passages in 21 groups | `dataset-guidebook-01-02.md` |
| K12 | `docs/guidebook/dataset/06-grounding-measurement-verification.md` | the 44 passages | `dataset-guidebook-06-07.md` |
| K13 | `docs/guidebook/README.md`, `docs/guidebook/dataset/README.md` | to the volumes that stay | — |
| K14 | `docs/README.md` (184) | the index: every document written again, moved, removed or new; the memos' list; the reading paths. Alone, last | — |

Waves, no two chunks of a wave sharing a file: after the claims are committed — K01 alone; then K02, K04, K05, K08; then K03, K06, K07, K09, K11, K12; then K10, K13; then K14.

---

## 5. Outside `docs/` (decision 20)

The list is `survey/outside-docs.md`: the 31 files the manifest pins and the rule by which they are pinned (§1); 87 passages of the earlier direction in comments, docstrings and schema descriptions — 36 in 8 pinned files, 51 in 24 unpinned (§2); 14 strings a user reads (§3); identifiers in 16 files and the 12 file names of `harness/boot-defaults/` (§4). `survey/workload-docs.md` §12 and the end of `survey/contracts-and-component-guides.md` add passages found beside their documents.

Handed with it to the next sub-task that builds the dataset again, as findings and not as rows of 14.12:

- `harness/tools/tests/fixtures/fix-object/generate.py` reads `declared_class`, which no entry has, and passes `_tree_job` eight arguments where it takes seven: by the code, it can no longer rebuild the fixture `fix-tree`. Not run.
- `dataset/tools/wlc/threads.py`, pinned, and `harness/tools/harness/reader.py:394` cite §6.2, §6.12 or §6.13 of the measures document, gone since sub-task 14.11.
- `dataset/sources.yaml` holds ids nothing in the library, the lists or the rule cites — nine by one survey's count, twelve by another's.
- `daemon/rules/names.yaml` names a test file, `test_rules.py`, that does not exist; the test is `daemon/tools/tests/test_daemon.py:193`.
- `dataset/meas-releases.yaml` and `dataset/tools/fetch_streams.py` spell the repository `LLM_driven_shceduling`.
- `harness/CHANGELOG.md`: 54 of the 282 file names in its old entries are neither in the tree nor at the tag `harness-before-14.11`; the driver table is at none of the four `*-before-14.*` tags, removed on 2026-12-15 in `cf649ca1`.
- `bench/` (D-11).

### Added by the chunks

Findings of the logs in `logs/` that neither the list above nor `survey/outside-docs.md` holds, each read in the tree on 2027-01-01. Not repeated: what `survey/workload-docs.md` §12 and the end of `survey/contracts-and-component-guides.md` hold already, among it the schema's descriptions of `WAKE`, of `WAIT`'s channels and of a wake's, and the "ten runtime event types" of `harness/tools/harness/reader.py:9`. No tool, build or test was run for it. "K05, review" is `logs/K05-review.md`.

#### `dataset/`, files the manifest pins

| File and line | What is there | What is so, and where it is established | Log |
|---|---|---|---|
| `dataset/archetypes.yaml:20` | a lognormal only where a source gives a span, "archetype-plan OQ-5" | `docs/workload/archetype-plan.md` has no open question of that name since 14.12; the distributions are in its §5, the fields and what the lint holds. The header's other pointers to that document, §2, §3 and §5, hold | K05 |
| `dataset/archetypes.yaml:6` | "layer rules: docs/workload/building-plan.md §1–§2" | since 14.12 §1 of that document is what a file is made from and §2 the lists; neither holds layer rules | K04 |
| `dataset/tools/wlc/linter.py:1` | "building-plan §6" as the ground of the lint | since 14.12 §6 is how a program's work is filled in; the checks are in §8, the bytes of a file, its checks and its names | K04 |
| `dataset/tools/wlc/compiler.py:1` | "interpretation-contract §2–§7" | `docs/simulator/interpretation-contract.md` has six sections: §2 to §5 hold the meaning of a file, §6 is its scope, and there is no §7 | K03 |
| `dataset/archetypes.yaml:254`, `code-editor`, `scope` | the pinned VS Code 1.138.0 "ships no assistant runtime" | the recordings and the installed desktop hold a process of it, `@github/copilot-linux-x64/index.js` (`dataset/thread-streams.yaml:1705`, `dataset/desktop.yaml:720–722`). In `code--alone` it is `pid` 2477, in the list the LLM is shown, with one thread. What 1.139.0 adds is the `copilot-runtime` process. The sentence is written by `dataset/tools/meas/campaign/fold_in.py:150`, and `dataset/tools/tests/test_meas.py:741` holds the library to that tool byte for byte: the two change together | K11; K11, review |
| `dataset/archetypes.yaml:1244`, `:1274`, `:1304`, the `scope` of `video-player`, `audio-player`, `video-call`; `:51–52` of the header | one periodic job a cycle, "its deadline is the next cycle's start (period-implicit, liu-jacm73 (A2))" | the three replay their recorded threads, and no file the rule gives holds a `TIMER` or a deadline (`docs/data-contracts.md` §4, the ops). The passage describes the pooled values alone. Written by `dataset/tools/meas/campaign/fold_in.py:750` | K05 |
| `dataset/archetypes.yaml:1516–1520`, `cpu-batch`, `scope` | `python3`'s two block values are "carried with their half-widths instead of the 5 % tolerance" | one of the two meets the tolerance: the block per run, ±2.15 % over 107 repeats, `passes` true in `_dev/research/jioh/task-11.3-the-re-measurement/campaign/results/pooled.json`, and counted as met by the ledger. The run between blocks, ±5.89 %, does not | K12, review |
| `dataset/archetypes.yaml:267`, `code-editor-build-output`, `threads` | `source: meas-ci:interactive:2026-12-27b` alone | the streams are of two campaigns: nothing typed from `2026-12-27`, typed into from `2026-12-27b` (`dataset/thread-streams.yaml:2668–2670`, which lists both; `docs/workload/measurement-overview.md` §1) | K05 |
| `dataset/thread-streams.yaml:8329`, `mail-client`; `:10860`, `video-editor`; each entry with a `launch` phase; and the `threads` of the same entries in the library | one `source` tag an entry, where the header (`:3–4`) says `source` names the campaign or campaigns the streams are folded from | the idle phase of `mail-client` and `video-editor` is of another campaign than their other phases, and a launch phase of its own (`docs/workload/measurement-overview.md` §1, one observation per entry) | K05 |
| `dataset/tools/wlc/process_table.py:203` | a job whose first process is a session process moves that process's start to the job's. In a file with `snap-refresh`, `snapd` is not listed until the refresh starts, and its start makes a query point: 328 situations, 318 of the 1,321. In `none--snap-refresh--train-terminal--alone` it starts at 60 s; in `code--alone` at 0 s | on the recorded desktop `snapd` runs in the session with nothing opened (`dataset/desktop.yaml:74`), and a refresh it starts adds no listed process. Decision 8 of the spec of sub-tasks 14.5 to 14.8 has every session process present from the file's start. Stated as a limit in `docs/workload/building-plan.md` §9.9 and as the rule in `docs/data-contracts.md` §4. Open: whether the next build lists it from 0 s | K04; K04, review |
| `dataset/tools/wlc/sampling.py:6–7` | "All math is pure-Python and platform-deterministic" | not shown. A draw calls `math.exp` (`:27`) and raises a float to a power (`:92`), which rest on the platform's `libm`. No record was found of the 5,618 files compiled whole on Linux: the committed build ran on macOS, and CI compiles 12 files. `docs/workload/building-plan.md` §7 does not say that two machines agree. Handed to 14.13 in `_dev/TODO.md` | K04 |
| `dataset/stimulus/*.jsonl`, `dataset/launch/*.json.gz`, 12 of the manifest's 31 inputs | pinned as inputs of the build | no file the rule gives reads them: the typed entries replay their recordings, and every application is open from 0 s, where `_launch_stream` returns nothing (`dataset/tools/wlc/compiler.py:569`). Stated in `dataset/README.md:19–20`. An edit to one fails `make -C dataset check` and changes no file | K06, K11, K12 |

#### `dataset/`, other files

| File and line | What is there | What is so, and where it is established | Log |
|---|---|---|---|
| `dataset/tools/meas/stability_ledger.py:90–92` | `code-editor-build-output` is read from its first campaign alone | the second, typed into, has 78 values more, 38 of them outside the tolerance (`_dev/research/jioh/task-14.9-the-eleven-shapes/campaign/editor-typed-build/results/pooled.json`). The ledger's 640 values leave them out, as `docs/workload/measurement-overview.md` §7 says | K05, K12 |
| the same `pooled.json` of the typed campaign | none of the 38 failing values carries a flag of an exception class | they are carried because the recording runs out (`docs/workload/measurement-overview.md` §7; the entry's `scope`). With the campaign added to the ledger and no flag set, the 38 would be printed as unresolved | K05 |
| `dataset/tools/meas/stability_ledger.py:49`, `CLASSES` | four classes: `sparse`, `session_spread`, `limited`, `excepted` | `image-editor`'s three values outside the tolerance, of the unsharp mask's `gimp` event part, are flagged `venue_limited` in their record, which is none of the four, so the ledger prints them as unresolved. They are carried by `_dev/docs/spec/jioh/timer-wakes-by-origin.md`, decision 18 | K05, K12 |
| `dataset/tools/meas/batch_fold_in.py:141–143` | any call without `--check` writes `dataset/archetypes.yaml`, `--help` included | the library is pinned. The docstring's usage line does not say it; `dataset/tools/meas/README.md` does. The docstring (`:6–12`) also leaves out the five jobs of sub-task 14.8 the tool writes | K06 |
| `dataset/tools/meas/analyze.py:4–6` | reads the repeats of `meas-cli` and `meas-gui` | neither workflow is in `.github/workflows/`; `dataset/tools/tests/test_meas.py` alone imports the module | K06 |
| `dataset/tools/meas/proc_sampler.py:7–8` | its `--ctxt` is "for the GUI workflow" | that workflow is gone, and no workflow or script in the tree runs the sampler; `test_meas.py` alone imports it | K06 |
| `dataset/tools/tests/conftest.py:38` | links `stimulus`, `launch` and `replay` beside the test's library | there is no `dataset/replay/`; the link dangles. Nothing fails | K05 |
| `dataset/sources.yaml:313–322`, `glam` | that Firefox's distribution is read for Chrome's tab count is said to be in `archetypes.yaml`, `renderer-hidden` | the notes of `renderer-hidden` do not hold it. `glam` is cited by `dataset/shapes.yaml`; the rounding of the median client's peak, 4.67, to five tabs is in `docs/workload/grounding-sources.md` | K12 |
| `dataset/sources.yaml`, the ids nothing cites | the list above has nine or twelve | twelve of 35 are in none of the library, the lists and the rule: `lavd-ossna24` (82), `cpsmark-tbench23` (129), `pcmark10` (147), `sysmark30` (156), `steam-downloads` (165), `steamos-refresh` (174), `gonzalez-chi04` (185), `linux-sched-h` (353), `feral-gamemode` (359), `tuned` (369), `systemd-oomd` (379), `kalibera-ismm13` (391). Two of them are named by code: `linux-sched-h` by `wlc/linter.py:27`, `kalibera-ismm13` by `meas/stability.py` and two `pool.py`. Open: whether the others leave the file | K05; K05, review |
| `dataset/build.manifest.json`, `dataset/tools/compile.py` | the manifest does not record the version of Python it was built under | the committed build ran under 3.13.0 (`dataset/build/build.log`, `.venv/pyvenv.cfg`) and CI runs 3.12 (`.github/workflows/dataset.yml:17`); `dataset/README.md:147` gives both. Handed to 14.13 in `_dev/TODO.md` | K06; K06, review |
| GitHub releases `threads-game-client-2026-12-01`, `threads-game-download-2026-12-02`, `threads-cpu-batch-kdenlive_render-2026-12-02`, `threads-code-editor-build-output-2026-12-27` | four releases of per-thread streams | `dataset/thread-streams.yaml` names none of them: two are of entries the library no longer holds, two are first versions replaced by a `b` | K12 |
| `dataset/tools/meas/campaign/run.sh` | neither sets nor records the kernel's transparent huge pages | the mode of `code-editor-build-output`'s two campaigns is not recorded; the runner's own that day was `madvise`, where the other jobs of November and December 2026 had it set to `always`. `docs/workload/measurement-overview.md` §11 states it. A later run that records the mode would settle what it does to the editor | K05; K05, review |
| `dataset/tools/meas/stopping.py` | the stopping rule was simulated for four entries | what the stated 95 % interval covers was not simulated for the entries measured in December 2026: `docs/workload/measurement-overview.md` §6 says they state no such figure | K05 |
| `dataset/tools/meas/burstiness.py` | compares the measured wakes with the compiled | its reading of `renderer-hidden`, 1.26 to 1.44 times as dispersed, is of 2026-10-17, before the wakes were split by origin, and was not read again; `docs/workload/measurement-overview.md` §8 dates it | K05, K11 |
| the entries measured on 2026-12-27 | threads recorded under another value than their process carry the process's | the shares of CPU `docs/data-contracts.md` §4 gives for it are of the files compiled on 2026-12-20. No reading was found of the seven entries added since | K02 |
| `package-upgrade-typed`, `package-lists-update` | each is one task at one value | the share of their CPU at nice 19 was not read (`docs/workload/building-plan.md` §9.10); the unattended upgrade's is 2.67 %. The raw records were not opened for it | K04, review |

#### `daemon/`

| File and line | What is there | What is so, and where it is established | Log |
|---|---|---|---|
| `daemon/tools/conditions/catalogue.py:15` | "a rule is applied when the process starts", in the list of what ananicy-cpp does | true of the condition and less than ananicy-cpp does: it looks a process up at each event the kernel reports of it, an `exec`, a `fork` and, in one of its two builds, a change of name (`docs/daemon/catalogue-and-ground-truth-conditions.md` §3; `docs/references.md`, `ananicy`). A change of the comment changes the daemon's version string | K07 |
| `daemon/tools/conditions/catalogue.py`, and the command lines of `dataset/desktop.yaml`, which carry the arguments joined by spaces | the rule is looked up by the first word of the joined line, at the process's start | four things are stated as not known or as inferences not run in `docs/daemon/catalogue-and-ground-truth-conditions.md` §3: how long ananicy-cpp takes to apply a rule; which of its two builds CachyOS ships; whether an application with no rule starts at `gnome-shell`'s nice -12 (1,336 situations, 628 of the 1,321), with it the value of the video call's first process and of its audio service (334 and 157). A machine where ananicy-cpp runs would settle them; handed to 14.14 in `_dev/TODO.md` | K07; K07, review |
| `daemon/catalogue/ananicy-rules`, its rules on `gimp` and `thunderbird` | neither matches the recorded Ubuntu programs, `gimp-2.10` and `thunderbird-bin` | under what names CachyOS starts the two was not read (the same document, §3): 668 situations, 314 of the 1,321. Not in `_dev/TODO.md`'s line of 14.14 | K07 |

#### `harness/`

| File and line | What is there | What is so, and where it is established | Log |
|---|---|---|---|
| `harness/runner.yaml`, git-ignored, on the home machine | the configuration of the harness before 14.11: no `catalogue_dir` and no `build_command`, the keys `build_dir`, `boot_defaults_dir`, `cache_dir`, `workers`, `heavy_workers`, `heavy_mb`, and the versions of earlier programs | `harness/tools/harness/runner.py:148–149` refuses the catalogue condition without `catalogue_dir`, and `load_machine` (`:88–104`) reads none of the six keys. To be made again from `harness/runner.example.yaml`; handed to 14.13 in `_dev/TODO.md` | K15 |
| `harness/tools/tests/fixtures/fix-object/generate.py:56` | the list above says it can no longer rebuild `fix-tree` | by the code it writes neither fixture: the `KeyError` on `declared_class` comes before the loop that writes the two (`:61`). The committed fixtures are unchanged. Not run | K15; K15, review |
| `harness/tools/harness/runner.py:310`; `harness/tools/harness/report.py` | the reading of an answer against the labels is taken of the LLM runs alone | `docs/harness/metrics.md` §8 adds it for the three rule conditions (2027-01-01, exploratory). Handed to 14.13 by the 14.12 spec, decision 23, and in `_dev/TODO.md` | K15; K15, review |
| `harness/tools/harness/runner.py:14–15`, docstring | two runs of a file whose schedules hold the same entries are one run of the simulator | so for the five conditions written in one step (`:281–283`), and not for an LLM condition, each of whose runs is made (`:290`, `loop`). `docs/harness/metrics.md` §6 says it of every condition too. No value differs. In `_dev/TODO.md` under 14.13 | K15; K15, review |
| `harness/tools/harness/reader.py:223–232`; the docstring of `dataset/tools/wlc/threads.py:22–23`, pinned | a `WAIT_UNTIL` is a WAIT on `event:<task>` with a wake on it at its time, as `docs/harness/metrics.md` §12, item 3, has it | `docs/simulator/interpretation-contract.md` §3 gives it a channel of the task's own that nothing else names. The trace is the same: in the files read, no wake falls on a plain `event:<thread>` channel | K03; K03, review |
| `harness/tools/tests/mocks/scripted_daemon.py:6–7`, docstring | the answers are written "from the names in the snapshot alone" | the focus is read too (`:36`) | K15 |
| `harness/tools/tests/mocks/scripted_daemon.py:50–52` | a third asking writes an answer with faults | no test makes a third asking: `test_runner.py` runs one or two (`:90`, `:113`, `:203`), and its `askings=3` (`:37`) only counts runs. The check of an answer is tested by `daemon/tools/tests/test_llm.py` | K15, review |
| `harness/tools/tests/test_mock_simulator.py:531–537` | runs four files of the dataset to the end, with no mark `slow` | `harness/Makefile:18` and `harness/tools/tests/conftest.py:27` say `make test-quick` leaves such tests out; it runs these where the files are built | K15 |

#### `bench/`

None beyond the list above: the logs report nothing new of it.

#### Specs and records under `_dev/`

| File and line | What is there | What is so, and where it is established | Log |
|---|---|---|---|
| `_dev/docs/spec/jioh/task-14.5-to-14.8-the-datasets-material.md:92`, decision 8 | of the session's processes the four measured, `gnome-shell`, `pipewire`, `systemd` and `dbus-daemon`, "have threads; the rest do no work" | the rule of `dataset/shapes.yaml` and `dataset/lists.yaml` binds none of their four entries, so in the files none of the four has a thread. Those that have are Tracker's miner and `snapd`, each where it is a job's first process (`docs/data-contracts.md` §4, its limits) | K02; K02, review |
| `_dev/docs/spec/jioh/task-14.9-the-eleven-shapes.md:161`, decision 14; row X-11 of section 3 above | between the repeats of one measurement a job's CPU total differs by ±0.28 % to ±4.04 % | in `dataset/archetypes.yaml` this is the half-width of the 95 % interval of the mean. The repeats lie further apart: the training's six from 1,293.8 to 1,455.8 s (`:1482`), the package lists' from 7.73 to 10.68 s. `docs/workload/building-plan.md` §9.7 has it so | K04; K04, review |
| `_dev/docs/spec/jioh/task-14.10-the-daemon.md:126`, decision 19 | ananicy-cpp applies a rule "up to about half a second after a process starts, by its code" | half a second is how long its worker waits on an empty queue; how long a rule takes to be applied is not established (`docs/daemon/catalogue-and-ground-truth-conditions.md` §3) | K07 |
| `_dev/docs/spec/jioh/task-14.10-the-daemon.md:65`, decision 9, with `:5`, `:29`, `:69`; `_dev/research/jioh/task-14.10-the-daemon/wording/try_wording.py:10` | the nine situations are of "the model tests of 2026-12-17" | the situations and their key are of 2026-12-16 (`_dev/research/jioh/llm-priority-tests/README.md`); the test of 2026-12-17 read them again by nice values. `docs/daemon/llm-conditions.md` §9 enters the correction | K07; K07, review |
| `_dev/docs/spec/jioh/task-14.10-the-daemon.md:29` | the trees of the model tests "held 16" listed processes | the nine trees hold 10 to 17 processes (`docs/daemon/llm-conditions.md` §9) | K07; K07, review |
| `_dev/research/jioh/task-14.12-the-docs/rule-vs-labels/README.md:75` | the CachyOS catalogue goes against the label "on two entries" | on three of the twenty: the typed `7z` archive is two, `archive-terminal` and `archive-editor`, and the timer's module build is the third (`dataset/lists.yaml`; `docs/daemon/catalogue-and-ground-truth-conditions.md` §3) | K07, review |

---

## 6. Grounds held only in documents that leave or are written again

Each is carried into the document named before its source leaves `docs/`.

| Ground | Held in | Goes to |
|---|---|---|
| why an inference is a delay and not a task of the simulated machine, and the price: its CPU is not measured | the research guidebook's volume 4, 323–373; `docs/simulator/simulator-guide.md` §11 | `docs/data-contracts.md` §7 (N-1); the proposal |
| why the simulator draws nothing at run time: a draw during the run would come in another order under another schedule | volume 4, 1524–1565; `docs/research-proposal.md:716` | the proposal; the simulator's brief |
| why what is measured is fixed before a result is seen, and what fixing does not protect against | volume 4, 1635–1681, 1759–1769 | the proposal |
| why the reading is measured apart from the effect; why a guard is no part of a score; why a share is not cut at 0 or 1 | volume 4, 623–658, 1308–1316, 160–168 | the proposal; `docs/harness/metrics.md` states each rule and is not given the reasons |
| why the LLM is not shown CPU usage or run time — the reason as written rests on the earlier claim, and whether it holds for the new one is decided when the proposal is written | volume 4, 1371–1385; `docs/daemon/daemon-guide.md:51`, `:99` | the proposal |
| that the side arguing for the LLM writes the rules it is compared with | volume 4, 510–520 | `docs/research-claims.md` (N-6) |
| why a single core; and, when cores are added, that the demand per core is held fixed | the dataset guidebook's volume 8, 140–161; the research guidebook's volume 3, §9.7 and 3257–3309 | the proposal |
| "worth deploying" is three claims — frequency, transfer, cost | volume 3, 3400–3412 | `docs/research-claims.md` (N-7) |
| the least observation that would say how often a situation occurs | volume 3, 3491–3532 | the Backlog's item on the source for how often a shape occurs |
| the table of mechanisms that ship and what switches each on; 56 of 1,438 Debian source packages | volume 3, 51–58, 109; `docs/research-proposal.md` §2.1, §2.2 | the proposal; the sources are in `docs/references.md` |
| the published `make -j8` build ran on a laptop of 8 hardware threads, the ground of the job cap of 8 — read against the paper again before it is used | the research guidebook's volume 6 | `docs/workload/archetype-plan.md` |
| reasons of the measured jobs — the module build NVIDIA's open module, Chrome's five tabs | the dataset guidebook's volumes; sub-task 9.10's changelog | stay in the changelog; not carried |
| the table of each library entry's limits with the direction of its bias, 12 of 22 rows standing | the dataset guidebook's volume 2, §12.5 | stays with volume 2 |

---

## 7. Found beside the work

- `docs/daemon/llm-conditions.md` and `_dev/research/jioh/llm-priority-tests/` disagree on a date (D-12).
- The stability ledger, run read-only on 2027-01-01, gives 640 values and 3 that fail the rule with no exception class, all `image-editor`'s; `docs/workload/measurement-overview.md` says there are none. Why is not read.
- Nothing the rule composes reads `dataset/stimulus/` or `dataset/launch/`, both pinned by the manifest and described in `dataset/README.md` as replayed; no file the rule gives holds a TIMER or a LOOP. Read from the compile paths and the 30 files kept under `dataset/build/`, not from all 5,618.
- The two RQ0 gates' report files exist only at the tag `harness-before-14.11`.
