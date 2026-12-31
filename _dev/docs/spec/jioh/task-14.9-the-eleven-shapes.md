# 14.9 — The eleven shapes

Sub-task 14.9 of 인지오's Phase 14 (`_dev/docs/spec/jioh/phase-14-the-pivot.md`, decisions 7 and 8), decided on 2026-12-27: how the dataset's files are composed from the lists of applications and jobs so that all eleven shapes hold files. It moves the Phase 14 spec's decision 7 and decision 15 of the spec of sub-tasks 14.5 to 14.8 (`_dev/docs/spec/jioh/task-14.5-to-14.8-the-datasets-material.md`); decision 18 hands the amendments on.

Read for these decisions, on 2026-12-27:

- The 39 compiled core files (`dataset/build/coreset-single/`), read by script: each file's tasks, job labels and `focus` track.
- `dataset/lists.yaml`, and the state each library entry was measured in (`dataset/archetypes.yaml`, `validation_stats.scope` and `stats`).
- The record of the depicted desktop and of sub-task 14.8's measurements, `_dev/research/jioh/task-14.5-to-14.8-the-datasets-material/README.md`.
- The search records of sub-task 9.10, `_dev/research/jioh/task-9.10-scenarios-timelines/search/` (application co-occurrence; SWELL-KW's focus episodes, S3-01), and its `changelog.md`, D20.
- The measurement of 2026-12-17 on real Linux, `_dev/research/jioh/llm-priority-speed/README.md`.
- A search for the rates of four operations in real use, made for this sub-task: `_dev/research/jioh/task-14.9-the-eleven-shapes/search/operation-rates.md`.

## Scope

- What a shape is a property of, what an application in front is, and what one job is (decisions 1 to 3).
- The rule that composes the dataset: which applications and jobs may be in one file, and which variations every situation takes (decisions 4 to 8).
- The timing of a file: its length, when its jobs start, where the focus is, how often an application's operations occur (decisions 9 to 11 and 16).
- VS Code where a job runs in its built-in terminal; Tracker's index (decisions 12 and 13).
- The seed, the size of the dataset, and what is run if the whole cannot be (decisions 14 and 15).
- What follows for the questions the earlier sub-tasks handed on, and what this sub-task hands on (decisions 17 and 18).

Out of scope: the daemon (sub-task 14.10); the measures, the statistics and the report (sub-task 14.11, the harness); the rewriting of the documents (sub-task 14.12); whether the whole dataset can be run (sub-task 14.13, the end check).

## Locked decisions

### 1. A shape belongs to a file

A file's shape is decided by what the file declares: whether an application is in front in it, and the labels of the jobs it starts. The stretch before a job starts and the stretch after it ends are part of the situation and are no shape of their own.

A job's end is not in the dataset. No job of a compiled file carries a departure; it ends when its program is done, at a time that depends on the condition run.

Read this way, the 39 compiled core files fall as follows, and seven of the eleven shapes hold none:

| Jobs behind | With an application in front | Without |
|---|---|---|
| none | 9 | no shape: `c1-idle` |
| one waited for | 13 | 0 |
| one that can be put off | 15 | 1 |
| one waited for and one that can be put off | 0 | 0 |
| two waited for | 0 | 0 |
| two that can be put off | 0 | 0 |

### 2. The application in front, and the focus with none in front

An application is in front when an application of the lists holds the focus. A terminal application is not an application of the lists (`dataset/lists.yaml`; the spec of sub-tasks 14.5 to 14.8, decision 9), and a file whose focus is on a terminal is a file with no application in front.

In a file with no application in front:

- where a typed job runs, the focus is on the terminal the job was typed in. The desktop record shows the Terminal's focus on `gnome-terminal-server`, every shell and typed job its descendant;
- where only jobs that a mechanism starts run, no process holds the focus.

Eight applications of the lists can be in front, each measured in a state of use that the Phase 14 spec's decision 11 gives a measure for:

| In front | Measured in use as | Measure |
|---|---|---|
| Writer, VS Code, Thunderbird, Chrome | typed into by an input stream | the time to respond to an input |
| GIMP, Kdenlive | driven by a scripted pointer loop | the time to respond to an input |
| mpv playing a video | 1280×720 at 30 fps | the share of late frames |
| Chrome's video call | a call opened in the running browser, about 20 fps | the share of late frames |

Element, measured idle with no message sent, and mpv playing audio, which has no measure in front, are never in front. They are open behind (decision 7). The video call is with Chrome running.

*Amended 2026-12-31 (sub-task 14.11, `_dev/docs/spec/jioh/task-14.11-the-harness.md`, decision 6): the video call's measure is the share of late audio cycles, not of late frames. The library's periodic job of the call is one cycle of its audio service's worker thread, 10 ms; its video work is on a pool of threads with no period of their own (`dataset/archetypes.yaml`, `video-call`).*

### 3. One start is one job

A job of a shape is one start: one action of the user, or one run a mechanism starts. An `apt upgrade` the user types that brings a kernel is one waited-for job, its two entries — the upgrade and the module build after it — placed one after the other. A shape of two jobs holds two different starts whose runs overlap in time.

The ground truth of a file still carries a label for each entry.

### 4. The dataset is composed anew, by one rule

All eleven shapes are composed by one rule. A situation is the application in front, or none, and the jobs taken from the lists. No situation is chosen by hand. The measured library is reused.

The 39 existing core files are replaced by the files the rule gives.

### 5. The starts decide what may be in one file, and every combination is a file

An application and a job, or two jobs, may be in one file when the start of each is established and the starts do not exclude each other. `dataset/lists.yaml` holds each job's start with its reference and the desktop record of it.

- A job started inside an application needs that application open in the file: a job typed in an editor's built-in terminal needs VS Code, and the export needs Kdenlive.
- A job typed in a terminal application, and a job a mechanism starts, need nothing else.

What is linked is linked, and what is independent is a variation. Every combination the rule admits is a file; none is selected.

The dataset does not state how often a combination occurs. Sub-task 9.10's search found no observation of which applications run together on Linux desktops across a population.

### 6. A host application is in front or behind

For a job started inside an application, the link is that the application is open. Both become files: the host in front, and the host open behind while another application of the lists is in front.

### 7. What else is open: two levels

Every situation is built twice:

- with nothing else open;
- with every other application of the lists that has a measured state out of use open behind: the typed-into and pointer-driven applications idle, Chrome's hidden tabs, Element idle, mpv playing audio.

A video playing and a video call have no measured state out of use and are not opened behind.

### 8. Two jobs in one file

The two jobs of a file are two different measured runs; no measured run is placed twice in a file. A pair is left out where a mechanism keeps the two runs from overlapping, and each pair left out carries the reference that establishes the mechanism. Every other pair is a file, and the two starts of a typed job are both crossed.

Left out, each read in the source of the version measured (`dataset/shapes.yaml`, `apart`; `_dev/research/jioh/task-14.9-the-eleven-shapes/README.md`):

- the jobs that run apt, among one another, but for one order: the package lists' refresh first and an upgrade the user types second. The refresh's first stage does not take the lock the upgrade waits for, so the two run at once. Those are 34 situations;
- Déjà Dup's two backups, in both orders.

### 9. Every job ends inside its file

A file lasts until its last job has ended under every condition, a bound computed from the work the file holds. The application in front is in use for the whole file.

The bound is the lead-in, or the latest time a job waits for where that is later, with the CPU of everything in the file, the most the jobs' own sleeps can add, and the lane time of the context switches. The compiler works it out again from each compiled file and fails a file it does not hold for.

A file with no job lasts 600 s, the length of one recorded driven phase. It is design.

The Phase 14 spec's decision 11 measures a waited-for job by "the time to finish" and reports of a job that can be put off "when it finishes".

### 10. When the jobs start

- A file starts with no job running. The first job starts after a lead-in of 60 s.
- In a file of two jobs, the second starts when half of the first job's CPU total has passed since the first started. A job started cannot end before its CPU total has passed, so the two overlap under every condition.
- Which of the two starts first is a variation: both orders are files.

The lead-in is design. An answer took 3 to 7 s in the measurement of 2026-12-17 (one model, Claude Opus 5.5 at medium effort), and the models of the main experiment are not chosen.

Half of the first job's CPU total is design: the mean of a second start placed evenly over the stretch in which the first job is certainly running. That the second start is evenly placed is an assumption with no reference.

### 11. The focus follows the action

At the moment the user starts a job, the focus is on the window the action takes place in: the terminal or VS Code for a typed job, Kdenlive for the export, Déjà Dup's window for "Back Up Now".

- Where another application is in front, the focus moves from it to that window and back.
- Where the host is in front, and where no application is in front, the focus stays on that window.
- A job a mechanism starts moves no focus.

The focus stays on the window for 9.1 s, and the job starts at the middle of the stay: the focus arrives 4.55 s before the start and leaves 4.55 s after.

9.1 s is the median time the focus stayed on one application in SWELL-KW: 6,147 focus episodes of 25 students and interns over 75 sessions and 44.3 working hours, on Windows 7 with Word, Internet Explorer and Outlook, in a laboratory in 2012, counted from the raw logs by sub-task 9.10 (`search/S3-traces-datasets.md`, S3-01). 83.4 % of the episodes between two others were followed by a return to the application before. The same dataset is the source of the input streams (`docs/references.md`, `swell-icmi14`).

The middle of the stay is design. SWELL-KW records office work on Windows, not a visit to a terminal; it is the nearest observation.

### 12. VS Code where a job runs in its built-in terminal

- VS Code behind, a build printing in its built-in terminal: `code-editor-build-output`, the state measured.
- VS Code in front, typed into, while a build prints in its built-in terminal: measured anew, sub-task 14.8's editor campaign with an input stream added. Drawing the build's output is 6.73 % of one CPU and falls on the application whose response the file measures.
- The other typed jobs: `code-editor`. The desktop record read VS Code's CPU to draw their output at about 0.9 % of one CPU under the training, 0.7 % under the transcode and none under 7z; under the typed upgrade it was not read. It is stated as a limit, as the terminal application's is.

### 13. Tracker's index is the first job only

In a file of two jobs the index is the first to start, never the second. It starts at the lead-in. A file that holds the index is read as a session that started a short while before.

The index's start is the session's start: its user unit is installed `WantedBy=gnome-session.target`, and the miner sleeps 15 s before it indexes (`docs/references.md`, `tracker-miners`). The file's 60 s where the real start is at 15 s, and an application already in use by then, are stated as limits.

### 14. One file per situation

A situation is one file. Its seed is derived from the situation's id by a rule; no seed is chosen by hand.

Between the repeats of one measurement a job's CPU total differs by ±0.28 % to ±4.04 % (`dataset/archetypes.yaml`).

### 15. Everything is built

Every file the rule gives is built.

| Shape | Situations with an application in front | Without |
|---|---|---|
| an application alone | 8 | |
| one waited for | 112 | 7 |
| one that can be put off | 48 | 6 |
| one waited for and one that can be put off | 1,056 | 65 |
| two waited for | 1,296 | 40 |
| two that can be put off | 152 | 19 |
| all | 2,672 | 137 |

With decision 7's two levels, 5,618 files.

Together they are 1.86 TB, so the build writes none of them out: `dataset/build.manifest.json` holds each one's hash, and a file is written when it is asked for and held to its hash.

If the experiment cannot run them all, it is run on a part drawn by a seed, the draw divided by shape. The rule of the draw is fixed, and the draw made, before any condition is run. The division and the size are sub-task 14.13's.

### 16. How often an application's operations occur

While the application is in use, each operation recurs at a period of its own. The first falls half a period after the use begins.

| Operation | Rate per hour of use | Period | What the rate is |
|---|---|---|---|
| Chrome's page load | 163.2 | about 22 s | SWELL-KW's `Browser URL changed` events per hour of browser focus, the median over sessions (IQR 112.8 to 216.1), counted from the raw logs for this sub-task: a laboratory observation |
| Thunderbird's mail send | 5.3 | about 11 min | a median of 8 mails sent a day (Karagiannis and Vojnovic 2009, the Exchange logs of over 100,000 employees) divided by 1.5 h a day on mail (Mark et al. 2016): an estimate joining two studies of real use |
| GIMP's unsharp mask | 3.7 | about 16 min | an upper bound from ingimp's command logs of 211 GIMP users (Lafreniere et al. 2009), taken as the value; the logs give no rate |

Kdenlive's preview render is not in the dataset. No count of it in use was found; in Kdenlive a preview render is started by hand at the default setting. Kdenlive in front is driven by its pointer loop alone.

The sources, their passages and the arithmetic are in `_dev/research/jioh/task-14.9-the-eleven-shapes/search/operation-rates.md`.

Sub-task 9.10's D20 placed one operation in each focus window on the ground of SWELL-KW's page loads at "about one a minute". That rate was per hour of the whole working block; Internet Explorer held the focus for 34.9 % of it.

### 17. What follows for what the earlier sub-tasks handed on

- The commit before the 39 existing files are removed is tagged, as sub-task 14.7 tagged its own.
- A file's labels are written by the compiler from its jobs' entries. The files that labelled a training run, an export or a transcode as work nobody asked for; the file that marked the index after the user's reset as wanted; `c7-ml-train`, `c7-render` and `c7-transcode`: none stays as a question.
- `c1-idle`, the session's processes alone, falls in no shape and is not in the dataset.
- A job that needs a host application — one typed in an editor's built-in terminal, the export — is in no file without an application in front.
- Where the process tree of a combination is not in the desktop record — two terminals open at once — it is recorded anew on the depicted desktop (the spec of sub-tasks 14.5 to 14.8, decision 3).

### 18. What this sub-task hands on

- To the Phase 14 spec: decision 7's "The existing 51 core files stay, each in the shape it falls in" and its amendment's "A core file stays only if every program in it is in the lists" no longer hold. To the spec of sub-tasks 14.5 to 14.8: decision 15's "A core file stays only if every program in it is in the lists" no longer holds.
- To sub-task 14.10, the daemon: where the focus moves for a job's start, a question goes out at the start and another 4.55 s later, as the focus leaves — inside the 3 to 7 s an answer took.
- To sub-task 14.11, the harness: how the stretches with no job running enter the measure of the application in front, the inputs arriving at the same times under every condition; the music playing behind has no measure; how the measure of a work running alone is obtained; a situation whose harm is near nothing; the files sharing one measured job or application are not independent samples, and the analysis and its reference; how many times the LLM is asked.
- To sub-task 14.12, the docs: the limits — how often a combination occurs is not stated; the second start evenly placed is an assumption; SWELL-KW is office work on Windows in a laboratory; the index at 60 s where the real start is at 15 s; the three operation rates and what each is; the preview render not in the dataset; VS Code's drawing of the output of jobs other than the build; D20's ground on the page load.
- To sub-task 14.13, the end check: whether the whole can be run, and the division and size of the draw; a run of a part of the files with the operations' periods changed, to show whether the results hold.

## Invariants

- The criterion every decision is judged by: the dataset is modelled close to the real desktop.
- No situation, pair or seed is chosen by hand.
- A value no source states is written as design, with what it rests on.

## Open items

- Crichton, Christin and Cranor, "How Do Home Computer Users Browse the Web?" (257 home users), was not opened. If it is read, the page load's rate is set again from it.

Closed on 2026-12-27:

- The pairs of decision 8 are read in apt's, unattended-upgrades's and Déjà Dup's sources.
- mpv's manual: `--no-video` disables video playback, and a window opens without a video only where `--force-window` asks for it. The audio player was measured with both, so it had a window open with nothing drawn in it.
- GIMP's record: 120 s idle in each of five repeats, with no wake in any. It is opened behind with its processes and no CPU.
- The sources of decisions 11 and 16 are in `docs/references.md`: `swell-icmi14`, `karagiannis-www09`, `mark-chi16`, `lafreniere-uwtr09`.
