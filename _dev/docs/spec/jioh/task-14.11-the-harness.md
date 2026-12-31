# 14.11 — The harness

Sub-task 14.11 of 인지오's Phase 14 (`_dev/docs/spec/jioh/phase-14-the-pivot.md`, decisions 8 and 11), decided on 2026-12-31: the harness rebuilt on the new direction — the measures and the share of the harm removed, the report per situation and per shape, the runner that drives the daemon and the simulator, the old judging apparatus removed — with what sub-tasks 14.1, 14.2, 14.4, 14.5 to 14.8, 14.7, 14.9 and 14.10 handed to it settled. It moves the Phase 14 spec's decision 11 and its first open item, and decision 2 of the spec of sub-task 14.9 (`_dev/docs/spec/jioh/task-14.9-the-eleven-shapes.md`); decision 24 hands the amendments on.

Read for these decisions, on 2026-12-31:

- `docs/data-contracts.md`, its sections on the workload file, the process list, the schedule, the daemon's record, the trace and the invocation; `docs/daemon/combined-rule.md` §7 to §9; `docs/daemon/llm-conditions.md` §7 and §8; `docs/harness/metrics.md` §3, §4, §6.2, §6.6, §6.12, §6.13, §9 and §10.
- The specs of sub-tasks 14.9 and 14.10.
- The harness, the simulator and the daemon as they stand on `main`, by an inventory a subagent made and whose three findings on the file's end were read again in the code (`harness/tools/harness/reader.py`, `simulator/src/sim.cpp`, `daemon/daemon.py`).
- Files built for it: `code--alone` and `code--open`, compared thread by thread; the eight files of an application alone or with one job, their wakes counted by channel; `none--package-lists--upgrade-terminal+module-build-terminal--alone`, its ground truth and process tree.
- A search of the literature on four questions — the work running alone, a ratio whose denominator is near zero, samples that share components, how often an LLM is asked — recorded in `_dev/research/jioh/task-14.11-the-harness/search/statistics.md`.

## Scope

- The measures: what is observed for the application in front, a video or a call, and a job, and the number a run gives (decisions 3 to 7).
- The work running alone, and the share of the harm removed (decisions 1, 2 and 9).
- The comparison with the rules' settings (decisions 10 and 17).
- The analysis: no inference across situations, how often the LLM is asked, the delays (decisions 11 to 13).
- The report per situation and per shape, and the measure of the reading (decisions 14 to 17).
- Where the harness reads what a file holds, and where a file ends (decisions 8 and 18).
- The runner, what a run keeps, and what the harness is checked against (decisions 19, 20 and 23).
- The old judging apparatus, and the document of the measures (decisions 21 and 22).
- What closes 14.11 and what it hands on (decision 24).

Out of scope: the rewriting of the guides and the wording of the limits (sub-task 14.12); a run joined to the simulator, whether every file and every setting can be run, and the number of times the LLM is asked in the main experiment (sub-task 14.13); the choice of the model or models, and where the main experiment's store of answers is published (outside Phase 14).

## Locked decisions

### 1. The measure of a work running alone comes from a run derived from the same file

A scored work is the application in front or a waited-for job. Its measure running alone is taken from a solo run: the harness's loader derives from the file a view that holds that work alone, and the simulator is run on it under the Linux default. The inputs arrive at the same times and the job holds the same CPU as in the file, so the two runs differ in nothing but the other work. The view is derived as a stream, the largest built file being over 3 GB.

Dividing by a program's own run alone has precedent: Snavely and Tullsen's weighted speedup (ASPLOS 2000, §4) and Mutlu and Moscibroda's slowdown (MICRO 2007). No passage read says how the run alone is obtained; the procedure here is design.

*Corrected 2026-12-31, the day it was written, on the second reading of the sources (`docs/references.md`, `snavely-asplos00`, `mutlu-micro07`): a passage does say how. Mutlu and Moscibroda's run alone is "in the same memory system using the FR-FCFS policy" (§6.2), their baseline scheduler, as the solo run here is under the Linux default. Both papers form a ratio of the two runs, where the harm here is their difference; the precedent is for the run alone as the reference. Deriving it from the same file is the design.*

### 2. A solo run holds the scored work alone

Everything else is taken out: the other work, the applications open behind, and the application a job was started in. The session's processes stay. Every process a condition can give a value to is thereby inside the harm.

- The work's own threads stay as the file compiles them: VS Code in a file whose build prints in its built-in terminal replays that recording in its solo run as well.
- The video call's work is the call with the Chrome it is opened in.
- The two entries of one start are one work.
- The two files of a situation, `--alone` and `--open`, share one solo run: the work's threads and wakes are the same in both. This was seen on one pair, `code--alone` and `code--open`, and a test holds it.

### 3. The time to respond to an input, by the kind of application

For an application typed into — Writer, VS Code, Thunderbird, Chrome — the observations are its keystrokes: `input_latency`, from a keystroke to the start of its service by the input-serving thread. For an application driven by the pointer — GIMP, Kdenlive — which has no keystroke, they are all of its `app_latency` rows, as `docs/harness/metrics.md` §6.13 defines the interaction latency of a task with no keystroke stream. In the compiled file a pointer event and a run the input-serving thread's own timer woke are on one channel and cannot be told apart; this is stated as a limit.

### 4. A run's number is the sum over every input of the file

The harm of an application in front is the sum, over every input of the whole file, of its response under the Linux default less its response in the solo run, input paired with input. The share removed is the sum of the Linux default less the condition, over that harm. The inputs are the same under every run. An input in a stretch with no job running enters both sums at about nothing.

The distribution of a run's responses — p50, p95, p99 and the greatest — is reported and not scored. An input not served by the file's end enters at its lower bound, the run marked censored, as `docs/harness/metrics.md` §6.12 has it.

The sum taken first and the ratio after is the form Fleming and Wallace (1986, rule 3) and Hoefler and Belli (SC 2015) give.

*Corrected 2026-12-31 (`fleming-cacm86`, `hoefler-sc15`): Fleming and Wallace's rule holds "whenever This 'Total' Has Some Meaning" and takes each benchmark as of equal importance; Hoefler and Belli speak of the mean of the costs before the normalization, not of their sum. That a response is summed and not read at a percentile rests on neither: it is design.*

### 5. No cut for a slow response

No time after which a response counts as slow is set, and no share of inputs over one is reported. What is measured is the wait from an input to the start of its service; what the user sees adds the application's own work, the compositor and the display, which the files and the simulator do not hold. A threshold of perception is of the whole, and is not set against a part. The Phase 14 spec's first open item is closed so: none found, the distribution reported with no cut.

### 6. A late cycle

For a video playing and for a call, a cycle is late when it has not completed by the start of the next cycle, the `job` row of `docs/harness/metrics.md` §6.2 as it stands. For mpv a cycle is one frame of the video output thread, about 33 ms. For Chrome's video call it is one cycle of the audio service's worker thread, 10 ms, which is what the library carries; its measure is named the share of late audio cycles.

A run's number is the count of late cycles over the whole file, the cycles starting at the same times under every run; the share removed is the Linux default's count less the condition's, over the Linux default's less the solo run's.

### 7. A job's time to finish

From the `t_arrive` of the job's first process to that process's `process_end` line in the trace. The job's first process is the `pid` of the `ground_truth` record that has no other record's process among its ancestors; a record below it is a part of the same job. A label on a job is enough for the measure.

A run in which a job has no `process_end` is stopped by a guard and gives no value: every job ends inside its file under every condition (the spec of sub-task 14.9, decision 9). A job that can be put off is read the same way, reported and not scored.

### 8. What a file holds is read from an index the dataset writes

The dataset writes an index of its files, made from the composer that gives them: for each file its situation, level and shape, the application in front and how it is in use, each job's entry and label, and the tasks of each work. It is committed as the manifest is. The harness reads what a file holds from the index alone, and a test holds a built file's `ground_truth` and `focus` to it. No workload file changes. Between files a work is named by its entry or its application, not by a `pid`.

### 9. No floor; the absolute values come first

For every situation and every scored work the report gives the measures in their own units — under the Linux default, in the solo run and under the condition — with the harm and the amount removed. The share removed stands beside them as computed, below zero and above one alike, never cut. Where the harm is exactly zero no share is formed, and the condition is read by its difference from the Linux default. An application alone with nothing else open is such a file.

No source read derives a floor. Hoefler and Belli (SC 2015): "one should never report ratios without absolute values." Franz (2007) warns against reporting only the ratios that pass a criterion.

*Corrected 2026-12-31 (`franz-arxiv07`): Franz's warning is narrower. Of a ratio reported only where its confidence interval is bounded, the confidence level in effect "can, however, be arbitrarily low" (p. 9). It is of intervals so selected; the harness forms no interval, and carrying the warning to shares is ours.*

### 10. The setting at which a rule does best, by work

For each scored work of a file, a rule condition's value is that of the setting at which that work's measure is lowest. The LLM is compared with it work by work. No two works are joined into one number. The values of two works may come from two settings, so the opponent is an upper bound no one setting need reach.

Beside it, reported and not scored: whether any one setting is at least as good as the LLM on every scored work of the file and better on one.

The LLM is compared with each rule condition by itself. The report does not claim the combined rule is the strongest in every situation.

### 11. No inference across situations

No interval, test or p-value is formed over situations. The claim is of the dataset's applications and jobs. That the files sharing one application or one job are not independent is met by showing it: within a shape the results are given by the application in front and by the job.

The methods for crossed samples give no guarantee at eight and about thirteen levels: "Currently we are not aware of an ideal approach to deal with this problem" (Cameron and Miller 2015); a nominal 5 % test rejected 12.6 % of the time at ten by ten (Cameron, Gelbach and Miller 2011). A claim that does not go beyond the stimuli used needs no such interval (Clark 1973, read so).

*Corrected 2026-12-31 (`cameron-jhr15`, `cameron-jbes11`, `clark-jvlvb73`): the 12.6 % is in the authors' working paper of 2009 (§3.1.2) and was not found in the later version, so it is cited to the working paper; the 2011 article was not opened. Cameron and Miller go on to two potential solutions after the sentence quoted, and the counts of eight and about thirteen are ours. Clark does not say that such a claim needs no interval; that is our inference. What he says: "reporting the data for single cases separately is always justifiable", and "It is the lumping together of data, obliterating the single cases, that requires the strong assumption" (p. 354). He supports the values given situation by situation, and is a caution on a number pooled over situations (decision 14), not a ground for it.*

### 12. How often the LLM is asked

One asking of a file is one whole run of it under an LLM condition, every question under one number. The number of askings of the main experiment is fixed in sub-task 14.13, before the main experiment and with its reason: the end check asks ten times and gives the first measurement of how far the askings of one situation lie apart. Ten is design, borrowed from Atil et al. (`docs/references.md`, `atil-eval4nlp25`).

Fixed now, whatever the number:

- every run of a situation is reported — per work the least, the median and the greatest, every value kept;
- the comparison with a rule is made run by run: in how many of the runs the LLM was better than the rule's value, and decision 10's line run by run;
- where situations are summed, a situation enters at the mean of its runs; answers are not pooled across situations (Miller 2024).

*Corrected 2026-12-31 (`miller-arxiv24`): what Miller rules out is a standard error pooled over all the answers, not a pooled mean; the harness forms no standard error, and with the same number of askings a situation the mean of the situations' means is the mean of all the runs. Entering a situation at the mean of its runs is design. Hoefler and Belli's rule 5 asks for confidence intervals of nondeterministic data; the least, the median and the greatest are given in their place, and the paper is not cited for it.*

### 13. Two delays

An LLM condition is run at the time each answer took and at zero. The run at the time taken is the one the report compares with the rules. The run at zero is what the reading alone gives, under the rules' own condition of an answer with no delay. The difference of the two is what the seconds cost.

### 14. A shape's number is a ratio of sums

For a shape, per kind of measure: the sum over its situations of the amount removed, over the sum of the harm. Beside it, always: the distribution of the amount removed over the situations, and the count of situations in which the LLM was better than a rule's value.

- A sum is formed within one kind of measure alone: the response to a keystroke, the response of a pointer-driven application, late video frames, late audio cycles, a job's time to finish.
- The two levels are reported apart.
- No sum is formed over shapes (the Phase 14 spec, decision 8).

The number describes the set the rule composes, every combination once, and no frequency on a desktop.

*Added 2026-12-31 (`clark-jvlvb73`): the number does not speak for an application or a job outside the set; the situations' own values stand beside it (decision 9). This is stated as a limit.*

### 15. The reading is measured

A measure of the reading is added: the LLM's answer set against the labels. It is reported and enters no share of the harm removed. The one-line reading an answer carries is still not graded.

### 16. What the reading is judged against

Recorded, for each answer and each labelled job and the application in front: whether the answer lowered it, left it or raised it against its default, and the value. Reported from it:

- by label, the count of jobs lowered, left and raised;
- where a file holds work of both kinds, whether every job that can be put off stands below every waited-for work.

The two are not joined into one accuracy.

- A job is its first process and the listed processes below it that carry a thread, the processes the ground-truth condition acts on. All lowered is lowered; some is counted apart.
- The unit is an answer that could be read, and a job of the snapshot it was asked on. An answer that was not applied is counted: the reading is the answer, not its effect. The harness reads the store of answers for it.
- A process with no label is not judged; how many an answer moved is reported.

### 17. A value not scored, under a rule condition

A value reported and not scored — when a job that can be put off finishes, a typed-into application's `app_latency` — is given, for each scored work, at the setting at which that work did best, and beside it as its least and greatest over all the settings. In a file with no scored work it is given as the least and greatest alone.

### 18. A file ends at its `duration_us`

The file's end is `meta.duration_us` for the daemon, the simulator and the harness. The run file gains `duration_us`; the simulator ignores a schedule entry at or after it and no other; the harness measures over `[0, duration_us]`. The largest pinned time of a file, which the simulator and the harness take today, is 60 s in a file with no application in front, the instant its job starts. `docs/data-contracts.md` is amended by 인지오, whose it is to decide (`_dev/docs/spec/jioh/task-14.2-the-contracts.md`, decision 19 as amended), and 인경민 is told by a memo, which also states that the simulator on `main` reads neither the new process table nor the schedule of nice values and writes no `process_end`.

### 19. The harness is checked against a mock simulator of the new contracts

The harness's mock simulator is written again to the contracts as they stand: the process table and the file's end, the schedule of nice values and the `idle` policy, the starting values, a child started mid-run following its ancestor, the `process_end` line, the `config_applied` line. Its scheduling is not EEVDF. The runner, the solo runs, the measures and the report are tested on it over small files of the dataset. It is a test fixture; no value of it is reported as a result. The run joined to the simulator is sub-task 14.13's.

### 20. What a run keeps

The store of answers; the schedule and the daemon's record; the hash of the trace; the values of the measures. The trace and the workload file are deleted once the measures are taken; either is made again, the trace to its hash. The store of answers is a file outside git and is not deleted.

Followed without a decision of their own: a file's runs are the Linux default, a solo run for each scored work, the whole-app focus rule's four settings, the CachyOS catalogue, the combined rule's 150 settings, the ground truth, and each LLM condition at each asking and each delay; two settings that write the same schedule for a file are run once; a file is written as it is run and removed after; within one number of the asking a question is asked once, runs in parallel included.

### 21. The old apparatus is removed at once

What the fixed measures read and the guards that hold them stay: the trace's reader, `input_latency`, `app_latency`, the `job` row of a cycle, the runner's means of starting a program and keeping its result, the output of tables, the guards of determinism and of the stimulus. Everything else of the harness is removed, none kept beside the new: the grader, the driver table's reader, the evaluator, the pin comparison, the configuration search, the tuning, the re-runs, the generated sets' manifest reader, the three spec lints, the primitives no measure reads, `harness/experiments/` with its results, `harness/scoring/`, `harness/guards/`, `harness/grades/` and the old schemas, `harness/tools/weight_run.py` and `weight_oracle.py`. The commit before the removal is tagged `harness-before-14.11`.

`harness/boot-defaults/` stays: the simulator's tests read it. *Added 2026-12-31: so do the two reference fixtures `harness/tools/tests/fixtures/fix-object` and `fix-tree`, which `make -C simulator/src check` reads at that path; the removal took them and they were put back the same day.* `bench/perf_eval.py` is 인경민's and is not touched. The memo of decision 18 says that the two `weight_*` tools are removed and that `bench/perf_eval.py` does not run.

### 22. The measures are fixed in `docs/harness/metrics.md`

14.11 writes `docs/harness/metrics.md` again as the normative document of the measures, none of the old kept beside the new, and the day 14.11 closes is the day they are fixed. After it a definition is not changed. A fault in the program that computes a measure is entered as a correction with its date and reason, and the runs it touches are made again. A measure added after it is marked exploratory in the paper. The number of askings alone enters the document later, in sub-task 14.13 (decision 12).

### 23. No model is asked in 14.11

The harness's tests run the loop on a store of answers written by hand, with the daemon refusing a question the store does not hold. The first asking of a model on the dataset is the end check's, after the measures are fixed: with decision 15, an answer on a file of the dataset is a result.

### 24. What closes 14.11, and what it hands on

14.11 closes with:

- small files of the dataset run to the end on the mock simulator under all seven conditions — an application typed into, one driven by the pointer and one that plays, a waited-for job and one that can be put off, one start of two entries, a file with no application in front — with their solo runs, measures, reading and report;
- the old apparatus removed after the tag;
- the three lists of awaited tests in `harness/tools/tests/conftest.py` empty, and the harness's lint and tests passing on this machine and in CI;
- the dataset's index, and the test that holds a built file to it;
- `docs/harness/metrics.md` fixed; the amendments to `docs/data-contracts.md` (decision 18, and the trace's table of metrics), to the Phase 14 spec (decision 11: the sentence on a late frame, the measure of the reading; the first open item closed) and to the spec of sub-task 14.9 (decision 2: the call's measure); the sources relied on entered in `docs/references.md`, each quotation checked against the copy read; the memo to 인경민; the docs index.

Handed on, each entered in `_dev/TODO.md` under the sub-task named:

- Sub-task 14.12: the limits — what is measured is the wait to the start of service; a pointer-driven application's observations hold its own redraws; mpv drops a late frame and the simulation replays the recording; the call is measured by its audio cycle; how a solo run is made is design; a rule's value is an upper bound by work; no inference across situations, the claim of these applications and jobs; a shape's ratio of sums describes the set as composed and does not speak for an application or a job outside it; the askings are given by their least, median and greatest, with no interval. The record documents that cite `harness/experiments/` point to the tag. The guide `docs/harness/harness-and-records-guide.md`.
- Sub-task 14.13: ten askings at the end check and the number of the main experiment fixed from them; the run joined to the simulator and where the mock differs; the size of a trace; how many runs the 150 settings are once the same schedules are run once; the store of answers under runs in parallel; the daemon reading the whole workload file at every step of the loop.
- 인경민: the file's end and the run file's `duration_us` (decision 18).

## Invariants

- What is measured, how it is computed, what it is compared with and how it is reported are fixed before any run on the dataset (the Phase 14 spec, decision 11).
- No threshold decides what is reported.
- A value no source states is written as design, with what it rests on.

## Open items

- Of the sources of decisions 1, 4, 9, 11 and 12, each passage was read by a subagent against the paper's own text and by no one since; each quotation is checked against the copy as it enters `docs/references.md`. Eyerman and Eeckhout (2008) and Jain (1991) were not opened and nothing rests on them. *Closed 2026-12-31: each was read a second time, by another subagent, and entered in `docs/references.md` — `snavely-asplos00`, `mutlu-micro07`, `fleming-cacm86`, `hoefler-sc15`, `franz-arxiv07`, `cameron-jhr15`, `cameron-jbes11`, `clark-jvlvb73`, `miller-arxiv24` — 54 quotations held to the copies by `_dev/research/jioh/task-14.11-the-harness/check_reads.py`; five sentences of this spec were corrected from it, each marked above. Of five sources the copy read is the authors' and not the publisher's; `cameron-jbes11` is read in two versions of 2009 and not in the article.*
- Sub-task 9.5's decision D74, which `docs/harness/metrics.md` §6.2 cites for a playback job's deadline being the next cycle's start, was not opened (decision 6).
- That the two files of a situation hold the same threads and wakes for a work was seen on one pair (decision 2).
- Left to the building: the form of the tool that writes the index, the form of the report's files, the means by which runs in parallel share the store of answers.

## Found in the building

- **A fault of the dataset, fixed 2026-12-31 on 인지오's word.** In the 432 files that hold an upgrade typed in an editor's built-in terminal and the module build it starts, the four processes between the two — `dpkg`, `linux-headers-7`, `run-parts`, `dkms_autoinstal` — carried the editor's close as their `t_depart`. A listed process has not ended while one below it has not, so the upgrade's process ended at the file's end under every condition and the job's time was the same under all. The processes of a start's second part now carry no close, as those of the same job typed in a terminal application did (`dataset/tools/wlc/process_table.py`); the manifest is made again. The mock simulator's rewriting found it.

