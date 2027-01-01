# The archetype library

> Status: normative · Created 2026-08-25 · Updated 2027-01-01

How one kind of program is specified and grounded in `dataset/archetypes.yaml`, how each entry becomes tasks of a workload file, and what the library holds. It was written again whole on 2027-01-01; the earlier document is at the tag `docs-before-14.12`.

What is elsewhere: how the files are composed from the entries, `building-plan.md`; how the values were measured, `measurement-overview.md`; what each instruction does when it is run, `../simulator/interpretation-contract.md`; the form of a workload file, `../data-contracts.md` §4, the process table and the events. An id in code type is an entry of `../references.md`.

## 1. What an archetype is

An archetype is the behaviour of one kind of program as the scheduler sees it: when its threads become runnable, how long each runs, what it blocks on, whom it wakes, when it forks and when it ends. An entry of the library is one archetype.

Where two runs of one program were measured apart because they start differently, each is an entry: the upgrade a timer starts (`package-upgrade`) and the one a user types (`package-upgrade-typed`).

**What an entry does not hold.** Each of these belongs to another file, and the library never states it:

| What | Where it is |
|---|---|
| a process's name, command line, parent, nice value and policy | the process table, filled from the desktop record (`dataset/desktop.yaml`; `../data-contracts.md` §4, the process table) |
| how many of an entry a file holds, and the size of a job | the rule and the lists (§3) |
| whether the work is waited for or can be put off | the label, which the compiler writes from how the run starts (`ground-truth-criteria.md`) |
| which programs are together, and when each starts | the rule, `dataset/shapes.yaml` |

**An entry is made in three steps.**

1. A named program is measured in one state, and its behaviour is written in the instructions a workload file may carry: `RUN`, `SLEEP`, `WAIT`, `WAKE`, `FORK` with `EXIT`, `TIMER`, and a wait until a given time, `WAIT_UNTIL`. No entry a file binds compiles to a `TIMER`: the two players and the call replay their threads, and each of their cycles starts at its recorded time.
2. Its numbers enter as distributions, each with the campaign it was measured in, and, for an entry that replays its recorded threads, as the recording itself (§4).
3. `validation_stats` states what the entry was held to: the campaign, its repeats and runs, the measured statistics, and the scope of the observation with every limit it has.

## 2. What grounds an entry

Every entry rests on our own measurement of the program it names. `category_source` is `meas` in all 32, and so is every entry's referee, `meas-ci`: the campaign that measured it. One kind of value is not the campaign's own: the keystrokes a typed application was measured under, SWELL-KW's recorded times (`swell-icmi14`), named by the entry's `stimulus`. What a value claims is this software on this machine — one CPU of an AMD EPYC 7763 on a GitHub-hosted runner — and not a desktop's (`measurement-overview.md` §11, what the values claim).

A source tag justifies a value and the structure the source describes. It does not justify a field's name: the fields are this project's, and where an entry's form is more than the source shows, `modeling_notes` says so.

The library claims no completeness. It holds what the lists and the rule bind, the children those entries fork, and four processes of the idle session that no file gives a thread (§4).

## 3. Counts

A count is a number and carries a source, as any other. The library holds none: `binding_params` names what has to be given, and the value stands where it is bound, with its source beside it — a job's in `dataset/lists.yaml` (`bind`, `bind_source`), an application's in `dataset/shapes.yaml` (`count_source`).

There are two kinds.

- **A count the program's progress makes.** `build-orchestrator` is given the number of object jobs, 2,908, the measured build's (`meas-ci:build:2026-09-18`), and a cap. How many compilers run at one instant follows from the schedule. The module builds' jobs are not given: the entry carries the measured order of them, 1,557 in all.
- **A count fixed for the file.** Chrome's hidden tabs are four `renderer-hidden` tasks: five tabs, one of them in use, and one renderer a tab, observed in Chrome (`meas-ci:desktop:2026-10-04`). The five is this project's rounding of 4.67, the median over Firefox clients on Linux of the most tabs each had open at once (`glam`).

**The cap of 8.** Every build binds `parallelism_cap` 8, as `make -j8` was measured and is typed, and the compiler lets cap × 6 children be alive at once, six being the processes of one object job. The value is labelled `convention`: as many jobs as the machine has hardware threads, on a desktop of eight. One published evaluation shows the same pairing: `ocallahan-atc17` builds DynamoRio 6.1.0 "with make -j8" (§4.1) on "a Dell XPS15 laptop with a quad-core Intel Skylake CPU (8 SMT threads)" (§4.1). The paper gives no reason for the 8 and does not say how many jobs users run: it is one instance of the convention and not the value's source.

## 4. The inventory

`dataset/archetypes.yaml`, version 0.3, holds 32 entries: twelve of applications, ten of batch jobs, six of builds and four of session processes. By how long they live, 16 last until the file closes them (`segment-bound`), 13 end when their work is done (`finite`) and 3 are forked by another entry (`spawned`).

**An entry compiles by one of two ways** (`dataset/tools/wlc/compiler.py`).

- **From its recorded threads.** An entry whose parameters hold `threads` becomes one task for each recorded thread, and each task replays what that thread did in recorded repeats drawn by the file's seed (`dataset/tools/wlc/threads.py`; the streams are registered in `dataset/thread-streams.yaml`). 18 entries have it. In `cpu-batch` it holds for the binding `kdenlive_render` alone. The pattern and the other parameters of such an entry describe the pooled repeats and are not compiled.
- **From its tables.** The other entries become one task each, whose runs and waits are drawn from the measured tables. An orchestrator's children are tasks too, one for each process of a job.

What decides is whether a single stream drawn from the tables does what the program does. In two cases it does not, and the entry replays its threads.

- **Several threads have work side by side.** A single stream puts the work of all of them in one line. The thread that serves the user's input then waits behind work it does not wait for, or a job asks for the CPU one run at a time where its threads ask together. This is the case of every replayed entry but one.
- **The keystrokes of `office-writer`.** One thread does 99.97 % of the CPU of each keystroke, so one stream would stand for its threads. But the table draws a keystroke's run apart from the gap that follows it, and joins into one run the bursts the thread makes for it. It replays its threads for these two (`_dev/docs/spec/jioh/task-13.3-the-correction-and-the-bless.md`, decision 7, which entries move to replay). The tables of the other typed applications have the same two faults.

A program that is one chain of work is compiled from its tables. Of the jobs measured in December 2026, read off two repeats each, two or more threads are runnable in 3.4 % of the typed upgrade's runnable time and in 3.8 to 4.1 % of the package lists' refresh, both compiled from tables, against 8.0 to 8.9 % of snapd's refresh and 77 to 78 % of the backup from Déjà Dup's window, which replay (`_dev/research/jioh/task-14.5-to-14.8-the-datasets-material/campaign/method.md` §8). The entries measured before these were judged one by one in `_dev/docs/audit/jioh/2026-11-29-the-foreground-model-audit.md`.

In the tables below, a campaign is given without its prefix `meas-ci:`, and "in the files as" is the id in `dataset/lists.yaml`.

### Applications

| Entry | The program measured | Campaign | Compiled from | In the files as |
|---|---|---|---|---|
| `office-writer` | LibreOffice Writer, typed into at the end of a long document | `interactive:2026-09-18` | recorded threads | `writer` |
| `code-editor` | Visual Studio Code on a TypeScript project, typed into | `interactive:2026-09-25` | recorded threads | `code` |
| `code-editor-build-output` | the same editor while `make -j8` prints in its built-in terminal, typed into and not | `interactive:2026-12-27`, `interactive:2026-12-27b` | recorded threads | `code`, in a file that holds `build-editor` |
| `mail-client` | Thunderbird, typed into, with the sending of a mail | `interactive:2026-09-27`, its idle phase `interactive:2026-09-19` | recorded threads | `thunderbird` |
| `web-browser` | Google Chrome with the page in use, typed into, with the loading of a page | `interactive:2026-09-20` | recorded threads | `chrome` |
| `renderer-hidden` | the renderer of one hidden tab of Chrome | `desktop:2026-10-05b` | tables | `chrome`, four tasks |
| `image-editor` | GIMP driven by a pointer loop, with an unsharp mask | `interactive:2026-09-18` | recorded threads | `gimp` |
| `video-editor` | Kdenlive driven by a pointer loop | `interactive:2026-09-18`, its idle phase `interactive:2026-10-05` | recorded threads | `kdenlive` |
| `video-player` | mpv playing a video of 30 frames a second | `playback:2026-09-18` | recorded threads | `mpv-video` |
| `audio-player` | mpv playing the same file's sound | `playback:2026-09-18` | recorded threads | `mpv-audio` |
| `video-call` | a WebRTC call in one page of Chrome, looped back | `playback:2026-09-20` | recorded threads | `chrome-call` |
| `chat-client` | Element Desktop, idle in one room | `desktop:2026-09-20` | recorded threads | `element` |

`video-editor` also carries a measured operation no file uses, Kdenlive's preview render.

### Batch jobs

Each has the constructor `batch-loop`. Compiled from its tables, such a job is a loop: a run drawn from the measured runs between two blocks, then a block drawn from the blocks that followed them, until `total_work` of CPU is spent. The order of the job's stages is not kept. Compiled from its recorded threads, it is one recorded repeat, whole.

| Entry | The program measured | Campaign | Compiled from | In the files as |
|---|---|---|---|---|
| `cpu-batch`, `python3` | PyTorch's basic MNIST example, trained on the CPU | `background:2026-10-03`, two values from `background:2026-11-20` | tables | `train-terminal`, `train-editor` |
| `cpu-batch`, `kdenlive_render` | Kdenlive's export, with the `melt-7` it starts | `background:2026-10-03c` | recorded threads | `export` |
| `file-archiver` | 7-Zip archiving a 10 GB set with eight threads | `background:2026-09-19` | recorded threads | `archive-terminal`, `archive-editor` |
| `video-transcoder` | HandBrakeCLI transcoding a 4K film at its default preset | `background:2026-10-03b` | recorded threads | `transcode-terminal`, `transcode-editor` |
| `package-upgrade-typed` | `apt upgrade` as a user types it | `background:2026-12-27` | tables | `upgrade-terminal`, `upgrade-editor` |
| `package-upgrade` | the install stage of Ubuntu 24.04's unattended upgrade | `background:2026-10-01` | tables | `upgrade` |
| `package-lists-update` | the daily refresh of the package lists, `apt.systemd.daily update` | `background:2026-12-27` | tables | `package-lists` |
| `file-indexer` | Tracker's first index of a home | `background:2026-10-02b` | tables | `index` |
| `incremental-backup` | Déjà Dup's scheduled weekly backup | `background:2026-10-04` | recorded threads | `backup` |
| `incremental-backup-button` | the same backup after "Back Up Now" is pressed in Déjà Dup's window | `background:2026-12-27` | recorded threads | `backup-now` |
| `snap-refresh` | snapd refreshing one snap, Firefox | `background:2026-12-27` | recorded threads | `snap-refresh` |

Which table set `cpu-batch` uses is chosen by the binding `program`, never by the task's name.

A replayed job's blocks follow one of two rules. In the Kdenlive export, 7-Zip, HandBrakeCLI and the scheduled backup, a block that no thread of the job ends keeps its recorded length. In `incremental-backup-button` and `snap-refresh` it ends at its recorded time from the job's start (`blocks: recorded-time`): the network paces snapd's refresh, and with blocks of recorded length two of the backup's twelve repeats, run alone, end 60 s late.

### Builds

An orchestrator forks the processes of each job and is woken when they have ended. All six entries compile from tables.

| Entry | What it is | Campaign | In the files as |
|---|---|---|---|
| `build-orchestrator` | GNU make building linux-6.6's default configuration at `-j8`: one dispatch run before the six processes of each object job | `build:2026-09-18` | `build-terminal`, `build-editor` |
| `compiler-child` | an object job of that build: `sh`, `gcc`, `cc1`, `as`, `fixdep`, `rm`, each waiting for and waking the others in the measured order | `build:2026-09-18` | its children |
| `module-build-orchestrator` | DKMS building NVIDIA's open kernel module for a new kernel the unattended upgrade brings: the jobs in the order they ran, then the serial tail | `background:2026-10-02` | `module-build` |
| `module-compiler-child` | the jobs of that build, of four kinds: object, kbuild probe, and the configuration test without and with an assembler | `background:2026-10-02` | its children |
| `module-build-orchestrator-typed` | the same build after an `apt upgrade` the user types | `background:2026-12-27` | `module-build-terminal`, `module-build-editor` |
| `module-compiler-child-typed` | the jobs of that build | `background:2026-12-27` | its children |

### Session processes

`compositor-shell` (GNOME Shell with Mutter), `audio-server` (the PipeWire stack), `service-manager` (systemd) and `message-bus` (dbus-daemon) were measured in an idle session, campaign `session:2026-09-24`. `compositor-shell` holds recorded threads and the other three tables. The rule binds none of them: every file lists the session's processes and gives them no thread, because what they do in a session in use was not observed (`../data-contracts.md` §4, the process table).

## 5. The fields, and what the lint holds

An entry's key is its id. Eight fields are required.

| Field | What it holds |
|---|---|
| `category_source` | what grounds the entry (§2) |
| `pattern` | the program in the instructions of §1, and a `constructor` where the compiler expands the entry: `batch-loop` or `module-build`. A forked entry holds the tree of its job and its members' names |
| `params` | the measured values, below |
| `lifetime` | `segment-bound`, `finite` or `spawned` |
| `binding_params` | the names of what has to be bound: `total_work`, `program`, `spawn_count`, `parallelism_cap`, `child_name`. Names only |
| `scalable` | the fields a compile may scale. Empty in every entry, and nothing in the compiler reads it |
| `validation_stats` | the referee, the campaign's repeats and runs, the statistics and the scope |
| `modeling_notes` | what the encoding adds to the source: the form chosen, what is left out, what is not carried |

`spawns` and `spawned_by` join an orchestrator and its child.

**The distributions.** A number is an object with its distribution, its `sampling` and its `source`. 515 are quantile tables and 5 are constants, three cycle periods and the two module builds' tail work. A table carries the ten quantiles from p1 to p99.9, the sample's least and greatest value, and the mean of each of the eleven intervals between them, so that what is drawn keeps the sample's mean. `sampling` says how often a value is drawn: `per-iteration`, `per-instance` or `per-task`. An application may also carry `components`, one for each thread name of each kind of process, `focus_components` for the state it is driven in, `stimulus`, `operations`, `heavy_events`, `launch` and `threads`.

**What a tag covers.** A tag names one source of one value. A value no source states is not given one: in the values a file binds it carries a label instead, `design`, `convention` or `arithmetic`, the last for a value computed from others. Of the three the lists use `convention` alone, for the cap of 8.

**The lint** (`make lint`; `dataset/tools/wlc/linter.py`) refuses:

- an entry that lacks a required field, whose lifetime is not one of the three, or that is `spawned` and names no `spawned_by`;
- an entry with a `declared_class`: a process's values are the process table's;
- a number without a source, with a source that is not in `dataset/sources.yaml` or a locator its pattern does not allow, or with an unknown `sampling`;
- a table without ten quantiles in order, or whose extremes or interval means do not fit them;
- a component without its name, gaps and runs, or on a channel other than `timer` or `event`; an operation without its duration, its largest run and that run's channel; a heavy event that states a gap;
- a stimulus or launch stream with no file;
- `meas-pending`, the tag of a value still to be measured;
- a bound value in the lists or a count in the rule with no source or label;
- a campaign that `dataset/meas-releases.yaml` maps to no release.

`category_source` is checked for being there, not for what it says.

**The tests** hold the tables to what was measured (`dataset/tools/tests/test_measured_fidelity.py`): for the 13 entries that carry components, each component's gaps give its measured wake rate within 2 %, and each set of components compiles at its measured rate and CPU; for the two players and the call, the run table gives a CPU share inside the range of the repeats; for the builds and the batch jobs, the tables are written again from the committed pooled records and come out the same. They read the tables of an entry whether or not a file replays its threads. What holds a replayed entry to its recording is in `measurement-overview.md` §8, checks and controls.
