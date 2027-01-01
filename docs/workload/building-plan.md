# How a file of the dataset is composed

> Status: normative · Created 2026-08-25 · Updated 2027-01-01

Every workload file of the dataset is given by one rule from two lists. This document states the rule, what an entry of the lists holds, how the record of a real desktop and the measurements are joined in a file, how an application and a job are replayed, how a random draw is made, and the limits of files made this way. It was written again on 2027-01-01 for the dataset of Phase 14 (`_dev/docs/spec/jioh/task-14.9-the-eleven-shapes.md`, `_dev/docs/spec/jioh/task-14.5-to-14.8-the-datasets-material.md`), none of the earlier document kept beside it; that document is at the tag `docs-before-14.12`.

What is stated elsewhere: the formats of a timeline, a workload file and the process table, `../data-contracts.md` (§3, §4); what an instruction of a program means, `../simulator/interpretation-contract.md`; the labels, `ground-truth-criteria.md`; the library of measured programs, `archetype-plan.md`; how a value was measured, `measurement-overview.md`; the commands that build, write and check the files, `../../dataset/README.md`.

The counts below are of situations, a situation once for its two files, read from `dataset/build.index.json`. "The 1,321" are the situations that hold work that is waited for and a job that can be put off, the ones the claim with a direction is of (`../research-claims.md`).

---

## 1. What a file is made from

| Source | What it gives | Written by |
|---|---|---|
| `dataset/shapes.yaml` | the rule: which applications and jobs may be in one file, the timing, how often an operation occurs | hand |
| `dataset/lists.yaml` | the lists: ten applications and twenty job entries | hand |
| `dataset/archetypes.yaml` | the library: how each program behaves, as measured | the measurement tools, and hand |
| `dataset/thread-streams.yaml` | the registry of the recorded threads: for each entry that replays them, its recordings, each with its SHA-256 | `dataset/tools/fetch_streams.py` |
| `dataset/desktop.yaml` | the record of a real desktop: names, command lines, parents, nice values and policies | `dataset/tools/desktop_fold_in.py`, from `dataset/desktop-map.yaml` and the records |

`dataset/tools/wlc/compose.py` reads the rule and the lists and writes a timeline for each file; the compiler turns the timeline into the workload file. `dataset/tools/index.py` asks the same composer what each file holds and writes `dataset/build.index.json`. No file, pair or seed is chosen by hand.

## 2. The lists

### 2.1 An application

An entry names the program, the library entries that carry it, the measurement they rest on, and the desktop records of its start from the dock. It also states how its processes in the desktop record compare with those measured (`compared`), and where the two differ, which the file carries (`table_carries`; §5). There are ten:

| In front | Behind | Applications |
|---|---|---|
| typed into, by a keystroke stream | out of use | LibreOffice Writer, VS Code, Thunderbird, Google Chrome |
| driven by a scripted pointer loop | out of use | GIMP, Kdenlive |
| playing | never | mpv playing a video; a video call in Chrome, with the browser it is opened in |
| never | out of use, or playing audio | Element; mpv playing audio |

The video and the call have no measured state out of use, so neither is opened behind. Element was measured with no message sent, and audio has no measure in front, so neither is in front.

Chrome stands for one window of five tabs: the browser with the page in use, and four hidden tabs, each a renderer process of its own. Five is from Firefox's telemetry on Linux (`glam`); one renderer a tab was observed in Chrome (`meas-ci:desktop:2026-10-04`).

### 2.2 A job

A job's entry is a program together with how its run starts. One program started in two ways is two entries. An entry holds four things, and a job that lacks one is not in the list:

1. the measurement of that run: the library entries and the campaign;
2. the start, `start`: `by: user` with the action, or `by: mechanism` with the mechanism;
3. the references that establish the start, as `ground-truth-criteria.md` §4 requires;
4. the desktop record of that start carried out.

No entry states a label. The compiler writes it from the start: a user's action gives `waited for`, a mechanism gives `can be put off`.

| Start | Entries |
|---|---|
| typed in a terminal application, and typed in VS Code's built-in terminal: two entries each | `make -j8` on Linux 6.6; a PyTorch training run; a `7z` archive; a HandBrake transcode; `apt upgrade`; the module build an upgrade that brings a kernel starts |
| a button | Kdenlive's export; Déjà Dup's "Back Up Now" (`backup-now`) |
| a mechanism | Tracker's first index of a home (`index`); Déjà Dup's scheduled backup (`backup`); the unattended upgrade (`upgrade`); the module build after it (`module-build`); the refresh of the package lists (`package-lists`); snapd's refresh of a snap (`snap-refresh`) |

An entry also states:

- **what a file binds** (`bind`): the job's whole measured CPU total, or its number of object jobs and its parallelism, each value with its source or the label `convention`;
- **the window of the action** (`start.where`): a terminal application's, VS Code's, Kdenlive's, or the job's own;
- **the entry it follows** (`follows`), for a module build, which an upgrade's run starts;
- **the comparison** of its processes in the desktop record and in the measurement (`compared`), which confirms all twenty;
- **the values its program or unit sets on itself** (`own_values`), under which the Linux default already runs it;
- **its premise** where it rests on a package the user installed: an NVIDIA module package for the module builds, Déjà Dup for the two backups;
- whether the combined rule's name list holds its processes (`name_list`). The jobs were chosen without regard to it.

## 3. Which files there are

**A start** is one action of the user or one run a mechanism starts. An upgrade that brings a kernel is one start of two entries, the upgrade and the module build after it. The twenty entries give twenty starts: fourteen of the user and six of a mechanism.

**A situation** is the application in front, or none, and no start, one start, or two starts in order. Every combination the rule admits is a situation. Two rules admit it:

- **A job started inside an application needs that application open.** A job typed in VS Code's terminal needs VS Code, and the export needs Kdenlive. That application is in front, or behind another that is in front, so such a job is in no situation with none in front. Seven of the twenty starts are of this kind.
- **Two starts are in one file, in an order, unless something keeps them apart.** Of the 400 ordered pairs of starts, 313 are admitted.

| Left out | Ordered pairs | Ground |
|---|---|---|
| the same measured run twice: every start with itself; a typed job with the same job typed in the other terminal; an upgrade with the same one bringing a kernel, as both begin with one measured run | 42 | no recording is placed twice in a file |
| an upgrade with another upgrade, or with the package lists' refresh after it | 22 | dpkg's frontend lock, which an upgrade holds for its whole run (`apt`, `unattended-upgrades`) |
| the package lists' refresh, then the unattended upgrade | 2 | one lock that `apt.systemd.daily` holds for both of its stages (`apt`) |
| Déjà Dup's two backups, in both orders | 2 | one process a session, which makes one backup at a time (`deja-dup`) |
| the index as the second job, after any other | 19 | its start is the session's own start (`tracker-miners`) |

A pair left out on two grounds is counted once, in the first row that names it. The source lines that show the locks and Déjà Dup's one process are in `dataset/shapes.yaml`, under `apart`; the index is under `first_only`, and the lines that show its start are in `../references.md`, `tracker-miners`. One order of the apt jobs is not kept apart and is in the dataset: the refresh first and a typed upgrade second (§9.6).

Both orders of an admitted pair are situations of their own, but for the index and for the refresh with a typed upgrade, which are there in one order.

**The shape** of a situation is the labels of its jobs and whether an application is in front:

| Jobs | With an application in front | With none |
|---|---|---|
| none | 8 | — |
| one waited for | 112 | 7 |
| one that can be put off | 48 | 6 |
| one waited for and one that can be put off | 1,056 | 65 |
| two waited for | 1,296 | 40 |
| two that can be put off | 152 | 19 |
| all | 2,672 | 137 |

2,809 situations; each of the eight applications that can be in front is in front in 334 of them.

**The level.** Each situation is built twice, 5,618 files:

- `alone`: nothing else is open but what the file needs — the browser a call is opened in, the application a job is started in;
- `open`: every other application with a measured state out of use, or playing audio, is open behind as well.

**The id** of a file is the application in front, or `none`, then each start in order, then the level, joined by `--`; the two entries of one start are joined by `+`. `chrome--export--train-terminal--open` is Chrome in front, the export and then a training run typed in a terminal, with everything else open.

## 4. The timing

| What | Value | Ground |
|---|---|---|
| the first job starts | 60 s into the file | design |
| the second job starts | when half of the first job's CPU total has passed since the first started | design |
| the focus stays on the window a job is started in | 9.1 s, the start at its middle | `swell-icmi14`; the middle is design |
| Chrome loads a page | 163.2 times an hour of use, every 22 s | `swell-icmi14` |
| Thunderbird sends a mail | 5.3 times an hour of use, every 11 min | `karagiannis-www09` over `mark-chi16` |
| GIMP applies an unsharp mask | 3.7 times an hour of use, every 16 min | `lafreniere-uwtr09` |
| an operation's first occurrence | half a period into the use | design |
| a file with no job | 600 s | design: one recorded driven phase |

- **The applications** are all there from 0 s to the file's end. None is opened or closed in a file, and the one in front is in use for as long as it holds the focus.
- **The second job overlaps the first** under every condition, as a job cannot end before its CPU total has passed. Where a start has two entries, the total is of both.
- **The second entry of a start** is placed where the first can be done at the earliest, and waits until it is done.
- **The focus.** With an application in front, the focus is on it, but for the stay at the window of each start the user makes elsewhere. Where the job is started in the application in front, the focus does not move. With none in front, the focus is on the window of the user's first start from 0 s, and moves to the window of the user's second start, where that is another one, 4.55 s before it. A mechanism's start moves no focus; with none in front and no start by the user, no process holds the focus (25 situations). Two stays that would overlap are cut where the second begins, or joined where they are at one window.
- **An operation** recurs over the time its application is in use in front; the time the focus is elsewhere is not counted. Thunderbird's first mail is sent 340 s into its use and GIMP's first filter runs 486 s into its use, so a shorter file holds none.

**The file's end.** A file lasts until its last job has ended under every policy that leaves no runnable thread waiting beside an idle CPU. The end is the next whole second after the sum of:

- the lead-in, or the latest recorded time a job waits for where that is later;
- the CPU of everything in the file, the applications' up to the end among it;
- the most the jobs' own sleeps can add: for a replayed job the largest sum along one path of its threads, since threads that sleep side by side add only the longer sleep;
- the time of the context switches, 2 µs each, at most twice the times a thread starts or blocks and once for each 700 µs of CPU.

The bound is worked out again from each compiled file, and a file it does not hold for is composed a second longer. The files last from 74 s to 22,840 s, the median 2,237 s (`dataset/build.manifest.json`).

## 5. The desktop record, and how it is joined to the measurements

A measurement was made on a CI runner, where a program's parents are the measurement's own scripts. What a program looks like on a desktop — what started it, under what name and command line — comes from a desktop.

**The record.** Ubuntu 24.04 installed from Canonical's arm64 desktop image with the installer's default selection, in a virtual machine, in the Wayland session the login screen starts by default. The programs of the lists were installed on it. The whole machine's processes were recorded with nothing opened, and again with each application opened from the dock and each job's start carried out: for each process its id, parent, name, command line, nice value and policy. The records and how each was made are in `_dev/research/jioh/task-14.5-to-14.8-the-datasets-material/`.

**The map.** `dataset/desktop-map.yaml` states by hand which process of the record each measured process is.

**The join**, made by `dataset/tools/wlc/process_table.py`:

| Of a file's processes | From the desktop record | From the measurement |
|---|---|---|
| the session with nothing opened, 103 processes | everything | nothing: they have no thread |
| an application's processes | the name, the command line, the nice value and the policy of each one's counterpart; the process that starts the application | which processes there are, which is whose child, their threads; the command line of one with no counterpart |
| a job's first process | its name, command line, nice value and policy; every process above it | its threads, and those of the processes it starts |
| a process a job starts as it runs | nothing: it is not listed | its threads, which name their nearest listed ancestor |

A process that an operation starts — Thunderbird's, as it sends a mail — is listed from the operation's start. Each program's processes were compared in the two records. VS Code, Thunderbird, GIMP and Kdenlive differ, and for these the file carries the measured processes. The video call was not opened on the desktop and carries the measurement's command lines.

What is there before a job starts:

- **Typed in a terminal**: the terminal and its shell are open from 0 s. Two jobs typed in one application have one terminal process and a shell each, as recorded on the desktop with two at once. The two `sudo` above an upgrade start with the upgrade.
- **Déjà Dup's button**: the process that holds the window makes the backup, and is there from 0 s.
- **The index and snapd's refresh**: the job's first process is a process of the session, Tracker's miner or `snapd`. In a file with the job it is listed from the job's start; in every other file from 0 s, doing no work.
- **The export**: Kdenlive is open from 0 s. The export's process starts with the job, under the session and not under Kdenlive.
- **Every other start**: nothing but the session. The job's process, and those between it and the session, start with the job.

How each field of the table is filled is `../data-contracts.md` §4. The limits of joining two records are stated there.

## 6. How a program's work is filled in

### 6.1 An application is replayed from its recorded threads

Every application but Chrome's hidden tabs is compiled to one task for each recorded thread. A recording is one repeat of the measurement, kept per phase: in use (`driven`), out of use (`idle`), an operation (`op`), or playing (`play`).

- **The phase.** While the focus is on a typed or pointer-driven application in front it replays its driven phase, and otherwise its idle phase. An application with one recorded phase — a video, a call, audio, Element — replays it throughout. GIMP's idle recordings hold no wake, so out of use it is listed and has no thread. An operation replays one recorded operation of its name from its trigger to its completion, in place of what the application would have done.
- **The slice.** For each stretch a repeat and an offset in it are drawn. The slice begins at the first instant at or after the offset at which none of the program's threads is busy, and where the repeat runs out the stretch goes on in another drawn repeat.
- **A wait and its run.** A thread waits until the time the recording has for its wake, then uses the CPU that run took. The wake falls at the recorded time whatever the schedule did before it, so the program's other activity arrives at the same times under every condition.
- **What is measured follows cause.** A keystroke's path through the program is replayed as hand-offs: the keystroke wakes the thread the X server delivers it to, and each thread on the path wakes the next at the recorded point of its run. A thread late on that path makes the next one late. The pointer loop's events and the requests of an operation are replayed the same way on a channel of their own, and the start of each cycle of a video, a call or audio is marked.
- **The keystrokes** are those the recording was made under: the input streams of `swell-icmi14`, from Word for Writer and VS Code, from Outlook for Thunderbird, from Internet Explorer for Chrome.
- **A build printing in VS Code.** From one second before a build typed in VS Code's terminal starts, VS Code replays a recording of itself with a build printing there: one drawn repeat of it typed into where the file has it typed into, and one of it not typed into where it is not. Where the focus leaves VS Code and returns while the build prints, the replay changes from the one to the other and back, each time at the point the build has reached. This is so in 7 situations: VS Code in front, the build typed in it first, and the user's second start in another window. After the recording's end VS Code is in its own states again, with the terminal open.

### 6.2 A job is replayed from its recorded threads

Eight of the twenty job entries — the two archives, the two transcodes, the export, the two backups and snapd's refresh — replay one recorded repeat of the whole job, drawn by the seed.

- A wake from one thread of the job to another is a hand-off at its recorded point.
- Every other block is a sleep of its recorded length. For `backup-now` and snapd's refresh it ends instead at its recorded time from the job's start: the server paces the refresh, and for the backup, sleeps of recorded length had made two of its twelve repeats end 60 s late alone on a CPU.
- Each thread exits after its last run, and the job has ended when all have.

### 6.3 A job compiled from its measured tables

The other twelve entries, and Chrome's hidden tabs, are drawn from tables of the measured distributions.

- **One task for a whole run**: the training, the upgrades, the package lists' refresh and the index. Runs and the blocks after them are drawn until the measured CPU total is spent. All the processes of the run — an upgrade's `dpkg` and its scripts, the index's extractor — are in that one task, under the first process's name; the order of the run's stages is not kept.
- **A build**: `make` starts 2,908 object jobs, at most eight at once. In the workload format only a top-level task can start tasks, so an object job's tree — `sh`, `gcc`, `cc1`, `as`, `fixdep`, `rm` — is six tasks started together, which wake one another in the order the real processes ran. The order, each one's CPU, the number of jobs at once and the build's time to finish are kept. The start and the end of one of the six are not: a member that has finished waits, with no CPU, for its job to end.
- **A module build** is built the same way from the trees of its four kinds of job, in the order the measured build ran them, then its serial tail.

**A draw from a table.** A table carries ten percentiles of the sample, its least and greatest value, and the measured mean of each of the eleven intervals between them. A draw picks an interval by its probability and falls inside it on a curve set so that the interval's mean is the measured one. The percentiles and the mean are both kept, and the mean is what decides how much CPU a program takes.

**The first gap.** A hidden tab is already running at 0 s. An arbitrary instant falls more often in a long gap between wakes than in a short one, so the time to its first wake is not drawn as an ordinary gap: a gap is drawn with a probability in proportion to its length, and the instant falls anywhere inside it.

## 7. The seed, and a draw by key

All randomness is resolved when a file is compiled. The simulator draws nothing, so two conditions face the same work.

**The seed** of a file is the first four bytes, as an integer, of the SHA-256 of its situation's id. No two situations share one. The two files of a situation have one seed, so their jobs are the same and start at the same times; an application's slices are drawn with the same numbers, and can begin elsewhere in a recording where the two files differ in length.

**A draw** is not the next number of a running generator. It is computed from its own address (`dataset/tools/wlc/sampling.py`):

1. the seed and the draw's key — the task, what is drawn, which draw it is — are joined by `|` into one string;
2. the string's SHA-256 is taken;
3. its first eight bytes, as an integer, are divided by 2^64, which gives a number between 0 and 1.

In `code--alone` the string `1452593290|code|threads|driven|0|0|repeat` gives the bytes `2d4b29e8d7b31ea1` and the number 0.1769; of the 43 recordings of VS Code in use it picks the eighth.

The same address always gives the same number. An edit to one task of a file therefore moves no draw of another; from a running generator, one task more would shift every draw after it.

## 8. The bytes of a file, its checks and its names

**The bytes.** A workload file is written as JSON with its keys sorted, no spaces, and one newline at the end. Times are whole microseconds. The keys are sorted so that the order in which the compiler happens to build a record cannot change a byte. The first key is therefore `events`, not `meta`.

**The hashes.** A file's `meta` names its timeline and the library by git's blob hash. `dataset/build.manifest.json` holds the SHA-256 of each file, and another of the file without its `meta`, which stays the same where an edit to the library changed nothing the file uses. Together the files are 1.86 TB, so they are kept as these hashes and one is written when it is wanted.

**The checks.** The timeline's loader checks what goes into the compiler; the linter checks what comes out (`dataset/tools/wlc/linter.py`, `lint_canonical`). Some rules are in both — the focus inside its holder's lifetime, no two intervals overlapping — because the compiler decides in between which process of an application holds the focus, and only a check of its output finds a mistake made there.

**The names.**

- A process's name is the kernel's name for it (`comm`) in the desktop record. A process with no counterpart there has the name the measurement recorded.
- A replayed thread has its recorded name.
- A task compiled from tables has the name of the process it stands for: a job's is its first process's in the desktop record, a hidden tab's is `chrome`, and a build's members have the names of their programs.
- A name is at most 15 characters, the kernel's limit (`linux-sched-h`); the linter refuses a longer one. `tracker-miner-f` and `unattended-upgr` are names so cut.
- No name is made up. A task that stands for all the processes of a run shows the name of the first alone: under `unattended-upgr` is the CPU of everything the upgrade ran.

## 9. Limits

### 9.1 How often a combination occurs is not stated

The dataset holds every combination the starts admit, each once. It does not state how often one occurs on a real desktop: no observation of which applications run together on Linux desktops across a population was found. A number over situations describes the set as it is composed and no user's day. This holds for all 2,809 situations.

For the same reason there is no second, naturalistic set, whose files would follow how often programs run together and how often a user moves between them: sub-task 9.10's search for a source of these on Linux desktops found none (`_dev/research/jioh/task-9.10-scenarios-timelines/search/`).

### 9.2 The game and Steam are not in the dataset

No situation holds a game, the Steam client or a game's download. The game was not measured: what was known of it were three values and the thread names of a talk, the games and the machine unnamed (`lavd-ossna24`), and the virtual machine of the desktop record has no GPU. Steam's client is published for i386 and amd64 alone and could not be recorded on that arm64 desktop. Both are work for real Linux.

### 9.3 What is not in the files

- **Drawing a job's output.** A terminal is listed and takes no CPU. On the desktop record's machine it took 0.18 to 1.27 % of one CPU while a typed job ran, the most under the build (`_dev/research/jioh/task-14.5-to-14.8-the-datasets-material/README.md`, "The typed jobs"). 1,462 situations hold a job typed in a terminal application, 504 of the 1,321.
- **The same in VS Code**, for every job but the build: about 0.9 % of one CPU under the training, 0.7 % under the transcode and none under the archive, its idle work taken off, read on the desktop record's machine (the same section of that README); under a typed upgrade it was not read. 1,152 situations hold such a job typed in VS Code's terminal, 360 of the 1,321; in 144 of them, 45 of the 1,321, VS Code is in front and is the work measured.
- **The build's output is drawn from a recording of another pace.** VS Code's recording was made with the build on a CPU of its own. In a file the build shares its CPU and prints for longer than VS Code draws. Of the 78 values of VS Code typed into with its terminal open, 40 hold the measurements' tolerance (`measurement-overview.md` §6) and the rest are carried with their half-widths. 288 situations, 88 of the 1,321; in 36 of them, 11 of the 1,321, VS Code is in front.
- **Kdenlive's preview render.** No count of it in use was found, and by default the user starts each one by hand. Kdenlive in front is driven by its pointer loop alone: 334 situations, 157 of the 1,321.
- **The start or the close of an application, and a third job.** No file holds either.

The processes of the session do no work in any file; that limit is `../data-contracts.md` §4's.

### 9.4 The timing is design

- **The lead-in of 60 s**, in the 2,801 situations with a job, the start at the middle of the stay, and the first operation half a period into the use.
- **The second start.** Half of the first job's CPU total is the mean of a start placed evenly over the stretch in which the first is certainly running. That it is evenly placed is an assumption with no reference. It decides how long two jobs overlap in 2,628 situations, 1,273 of the 1,321.
- **The index at 60 s.** The miner begins to index 15 s after the session's start (`tracker-miners`). In a file it begins at 60 s, beside applications already in use, and the miner is listed from then. 173 situations, 167 of the 1,321.
- **600 s for a file with no job**: 8 situations, none of the 1,321.
- **The stay of 9.1 s is observed, and not of this act.** It is the median time the focus stayed on one application in SWELL-KW: students and interns at office work on Windows 7 in a laboratory (`swell-icmi14`). It is not of a visit to a terminal; it is the nearest observation found. After 83.4 % of such stays the focus returned to the application before, as it does in the files. The focus leaves the application in front for such a stay in 2,362 situations, 989 of the 1,321, and the whole-app focus rule follows it.

### 9.5 The operations' rates

Each of the three applications is in front in 334 situations, 157 of the 1,321.

| Operation | What its rate is |
|---|---|
| Chrome's page load | a laboratory observation: the median over SWELL-KW's sessions of page loads per hour of browser focus, interquartile range 112.8 to 216.1 (`swell-icmi14`) |
| Thunderbird's mail send | an estimate joining two studies: a median of 8 mails sent a day in one company (`karagiannis-www09`) over an hour and a half a day on mail in another group (`mark-chi16`) |
| GIMP's unsharp mask | an upper bound taken as the value: the logs of 211 GIMP users give no rate, and the true one may be far lower (`lafreniere-uwtr09`). The filter runs on the thread that serves GIMP's input, so its rate moves the response measured |

### 9.6 An upgrade typed while the package lists are refreshed

In 34 situations, all among the 1,321, a typed upgrade starts while the package lists' refresh runs. On a real machine the refresh's second half, which downloads packages, would find the lock taken by the upgrade and end. In the file it runs on, as its recording was made with nothing else running: a job that can be put off takes CPU a real one would not.

### 9.7 One file and one seed a situation

Each situation is one draw, built at two levels. A difference in one situation is read from that draw alone. How far one run of a job lies from another is in the library, with each entry's measurement (`dataset/archetypes.yaml`, `validation_stats`). The package lists' refresh took from 7.73 to 10.68 s of CPU over its repeats. The training took from 1,293.8 to 1,455.8 s over the six repeats its total is taken from, and from 1,344.8 to 1,487.6 s over 107 later ones. A job compiled to a CPU total carries the mean of its repeats, and the half-width of that mean's 95 % interval is from ±0.28 % (the index) to ±4.04 % (the training, 1,389.885 s; the later repeats' mean, 1,413.843 s, is inside its interval). A replayed job carries one repeat's total.

### 9.8 Two jobs that give way under the Linux default already

The index and the scheduled backup run in `SCHED_IDLE` of their own: Tracker's miner sets it on itself, and Déjà Dup's monitor starts the scheduled backup under it. The Linux default runs them so. Where every job that can be put off is one of these two, the harm the Linux default leaves is what `SCHED_IDLE` leaves; no condition can lower the job further, and the ground-truth condition, which puts such a job in `SCHED_IDLE`, has nothing left to set.

This is so in 366 situations, 363 of the 1,321:

| Shape, of the 1,321 | Situations | Every job that can be put off is the index or the scheduled backup |
|---|---|---|
| an application, one waited for and one that can be put off | 1,056 | 320 |
| no application, one waited for and one that can be put off | 65 | 19 |
| an application and one that can be put off | 48 | 16 |
| an application and two that can be put off | 152 | 8; in 96 more, one of the two |
| all | 1,321 | 363 |

### 9.9 Starts the process list shows otherwise than they are

- **A backup the user starts shows no start.** "Back Up Now" is pressed in a window already open, and the window's own process makes the backup. That process is listed from 0 s, and what it starts is not listed. The list of processes before the press and after it is the same. The focus alone shows something: with an application in front it arrives at Déjà Dup's window 4.55 s before the press and leaves 4.55 s after. 310 situations, 81 of the 1,321.
- **snapd's refresh shows a start the desktop does not have.** On the desktop `snapd` runs in the session with nothing opened, and a refresh it starts by itself adds no process that is listed. In a file with the refresh, `snapd` is not listed until the refresh starts, and its start makes a query point. 328 situations, 318 of the 1,321.

### 9.10 The nice-19 part of a package upgrade

In the measured unattended upgrade `dpkg` and `apt-check` ran at nice 19, 2.67 % of the upgrade's CPU over nine repeats (`_dev/research/jioh/task-9.11-scheduler-constants/changelog.md`, D20, its entry on the CPU spent at other nice values). The upgrade is one task, so this part is not told apart and runs at the upgrade's value. 448 situations, 436 of the 1,321. The share was not read for the typed upgrade or for the package lists' refresh.
