# How the Workload Dataset Is Measured
> Status: draft · Created 2026-09-29 · Updated 2027-01-01

Every entry of the library, `dataset/archetypes.yaml`, takes its values from our own measurement of the real program on a CI runner. This document says which programs were measured, what each measurement job runs and why it resembles real use, how a run becomes a carried value or a replayed recording, when the repeats stop, the exceptions, the checks, the literature behind the method, and what the values claim. How an entry is specified and compiled is in `archetype-plan.md`, and how the files are composed from the entries in `building-plan.md`.

The rules a campaign follows are in `_dev/research/jioh/measurement-campaign-workflow.md`; every campaign's repeats, values and machine draws are in `_dev/research/jioh/measurement-campaign-record.md`. A letter and a number after a sub-task's, such as "9.5 D13", is a decision of that sub-task's changelog, said in words where it is used.

## 1. Principles

- **Verification standard.** A value taken from a source is recorded with its verbatim passage, its locator and the copy read. A value no source states carries no source tag and is labelled for what it is: design, convention or arithmetic. A value awaiting measurement carries `meas-pending`, which `make lint`'s freeze rejects, so none enters the dataset.
- **One observation per entry.** Every number of an entry comes from one observation: the measurement of one program in one state. Where more than one campaign gives an entry its values, its scope names which value comes from which:
  - `cpu-batch` holds two programs, each measured in its own campaign. Of its `python3` program, the run between voluntary blocks and the block per run come from a later re-measurement, `meas-ci:background:2026-11-20`, and every other value from `meas-ci:background:2026-10-03`.
  - `mail-client` and `video-editor` take the idle phase from one campaign and the phases with or after the input from another.
  - `code-editor-build-output` takes the editor beside a printing build with nothing typed from `meas-ci:interactive:2026-12-27`, and typed into from `meas-ci:interactive:2026-12-27b`.
  - A launch phase comes from its own campaign (§5).
- **Our own measurement runs on CI runners only.** What a runner cannot observe comes from literature or public traces, or is labelled design. The venue is a stated limitation of every measured value (§11).

## 2. The measured programs

| domain | entries | subject |
|---|---|---|
| interactive applications | `office-writer`, `code-editor`, `code-editor-build-output`, `mail-client`, `web-browser`, `image-editor`, `video-editor` | LibreOffice Writer; VS Code; VS Code while `make -j8` prints in its built-in terminal; Thunderbird; Google Chrome; GIMP; Kdenlive |
| playback and calls | `video-player`, `audio-player`, `video-call` | mpv playing a video file, mpv playing its sound, a WebRTC call in Chrome |
| a hidden tab and a chat client | `renderer-hidden`, `chat-client` | a Chrome renderer in a background tab, Element Desktop |
| builds | `build-orchestrator`, `compiler-child`; `module-build-orchestrator`, `module-compiler-child`; `module-build-orchestrator-typed`, `module-compiler-child-typed` | GNU make and gcc building a Linux kernel (linux-6.6, `-j8`); DKMS building NVIDIA's open kernel module for a new kernel, run by the stock unattended upgrade; the same build run by an `apt upgrade` a user types |
| batch programs | `cpu-batch`, `video-transcoder`, `file-archiver` | PyTorch's basic MNIST example trained on the CPU (`python3`) and Kdenlive's export of the `video-editor` project (`kdenlive_render`, its `melt-7` doing the work); HandBrakeCLI transcoding a 4K clip to 1080p at its default preset; 7-Zip |
| the system's own jobs, and their counterparts a user starts | `package-upgrade`, `package-upgrade-typed`; `package-lists-update`; `file-indexer`; `incremental-backup`, `incremental-backup-button`; `snap-refresh` | the stock Ubuntu 24.04 unattended upgrade installing a published glibc security update, and `apt upgrade` typed for the same update; the daily refresh of the package lists; Tracker's first index of a home; Déjà Dup's scheduled weekly incremental backup, and the same backup after "Back Up Now" is pressed; snapd refreshing Firefox |
| session processes | `compositor-shell`, `audio-server`, `service-manager`, `message-bus` | GNOME Shell with Mutter, the PipeWire stack, systemd, dbus-daemon — in one idle Ubuntu 24.04 desktop session |

All 32 entries are in the table. Three jobs were measured twice, once as a mechanism starts them and once as a user does, because the two runs carry different labels and the work was not known to be the same. On one runner the typed upgrade takes 8.4 % less CPU than the unattended one (95 % interval 6.0 to 10.8 %), and the backup from the button 30.2 % more than the scheduled one (29.0 to 31.3 %). Between the two module builds no such comparison on one runner was made; their CPU totals differ by 0.5 %, inside both half-widths.

Every entry carries tables, and eighteen carry recordings as well. Those eighteen are compiled from their recorded threads, which §5 describes; their tables describe the pooled repeats and are not compiled. Of `cpu-batch` this holds for the export alone. The others are compiled from their tables. Which entry is which is in `archetype-plan.md` §4, the inventory.

No entry carries a nice value or a policy. A process's values are the process table's, from the record of the installed desktop (`../data-contracts.md` §4, the process table). Two of the measured programs run under values of their own, and the record shows the same: every thread of Tracker's miner and its extractor sets itself to `SCHED_IDLE` at nice 19, and Déjà Dup's monitor starts the scheduled backup under `chrt --idle 0 ionice -c3`.

## 3. From a run to a value

```
real program + realistic drive
   → one job on a fresh GitHub runner    (machine gate, one pinned core, settle, phases, perf sched record)
   → analysis per repeat                 (wakes, runs, gaps, per-thread components)
   → pool across repeats                 (the stability rule decides when to stop)
   → fold-in: the tables, and for 18 entries the threads
        tables    dataset/archetypes.yaml       (quantile tables and rates; scope and half-widths stated)
        threads   one stream file per repeat    (every thread's runs; registered in dataset/thread-streams.yaml)
   → wlc compiles each task from the one or the other   (seeded, byte-identical)
   → workload files
```

- **The job.** A GitHub-hosted `ubuntu-24.04` runner, 4 vCPU. The measured process tree is pinned to one CPU; the harness, the tracer, the input driver and any peer server (a page server, a mail peer, a Matrix homeserver) run on the others. Where a second load stands beside the measured one — the build whose output VS Code prints — it has one CPU of its own, on another physical core. `perf sched record` on `CLOCK_MONOTONIC` traces whole phases; the build, batch and background jobs add a taskstats listener on the measured CPU, which reads each process's CPU at its exit.
- **A repeat** is one full job on a fresh runner — the level at which the largest random variation enters, and so the unit the rule counts.
- **A campaign** is every repeat of one measurement, tagged `meas-ci:<workflow>:<launch date of its first batch>`, a letter added for a second campaign of the same workflow launched that date (`meas-ci:background:2026-10-02b`). Its raw records are one or more GitHub releases (§9), made by hand when the campaign is pooled, before GitHub deletes a workflow's artifacts after 90 days (`gh-artifact-retention`). `dataset/meas-releases.yaml` maps every campaign tag the data carries to its releases, with each asset's SHA-256, and `make lint` fails a tag without one.
- **The fold-in of the tables** writes the pooled values into the entry, with its scope (the program, build, machine, repeats and every stated limit) and its `validation_stats` (the runs, the per-repeat ranges).
- **The fold-in of the threads** (`dataset/tools/meas/thread_fold_in.py`) reads the raw release again and writes every thread's runs, one file a repeat (§5). The files are release assets, each registered with its SHA-256 in `dataset/thread-streams.yaml`, fetched and verified before a build.

## 4. How a job resembles real use

- **The real program.** The stock build with its installed defaults. The build is pinned where the vendor allows it (VS Code; the upgrade, package list, DKMS, indexer, training, transcode, export and backup jobs, each run in a chroot of Ubuntu 24.04's default desktop layer built from Ubuntu's snapshot service as the archive stood on a stated date; the revision of the snap that is refreshed); otherwise it is recorded per repeat and the mix is stated with the values (Chrome, Thunderbird).
- **Recorded human input where it exists.** The typing entries replay SWELL-KW (`swell-icmi14`: 25 students and interns doing knowledge-work tasks in a lab, about three hours each, character keystrokes timestamped with the focused application) at the recorded times: the Word stream into LibreOffice and into VS Code, with and without a build printing in it, the Outlook stream into Thunderbird's message body, the Internet Explorer stream into a page's text box. Keys only: the recorded pointer events are not replayed. Each repeat replays the next 600 s window of the recording; beside a printing build it replays three, as the build lasts longer than one.
- **Stimulus timing may come from any platform, the response only from Linux.** SWELL-KW was recorded on Windows in 2012; what the program does in response to each key is measured on Linux.
- **Benchmark-defined operations where no recording exists.** An operation is triggered repeatedly through a phase: GIMP's unsharp mask on PCMark 10's image size and settings (`pcmark10`), Kdenlive's preview render of a 1080p H.264 clip, Chrome's page load of a built feed page (page kind from `pcmark10` and `cpsmark-tbench23`, sizes design), Thunderbird's send of a reply with a Word attachment (kind from `cpsmark-tbench23`, size design). A file replays one recorded operation at a time, from its trigger to its completion; the preview render is in no file. GIMP and Kdenlive, for which no observed input exists, are driven by a scripted pointer loop (design).
- **Documented mechanisms fix unattended states.** Background tabs are measured past Chromium's documented intensive-throttling grace; the chat client idles on matrix-js-sdk's 30 s `/sync` long poll; the session is left untouched until its 300 s idle delay locks the screen and blanks the monitor.
- **A job is started as it is on a desktop, or as near as a runner allows.** The typed `apt upgrade` runs on a pseudo-terminal, `-y` standing for the user's answer to its one question; "Back Up Now" is pressed in Déjà Dup's open window; the package lists are refreshed by the command of the timer's service. Snapd's refresh is asked of the daemon, where a desktop's snapd starts it by itself: the change holds the same 22 tasks in the same order either way, as the record of the installed desktop shows (`_dev/research/jioh/task-14.5-to-14.8-the-datasets-material/campaign/method.md` §8).
- **The audio player was measured with a window.** mpv ran with `--no-video --force-window=yes`: the first disables the video, the second opens a window even so (`mpv`), and nothing is drawn in it. What the player does for that window is in its recording and is not told apart. A player with no window was not measured. The player has no measure of its own; it is open behind the other work in each of the 2,809 files of the level `open`.
- **Real inputs and links where the work depends on them.** Déjà Dup's incremental and 7-Zip read Matt Mahoney's 10 GB benchmark set, 79,431 files from one laptop (`mahoney-10gb`), the incremental after seven days of Cumulus's personal-machine change rates (`vrable-fast09`); Tracker indexes HippoCamp's Bei profile placed as a home's `~/Documents` (`hippocamp`); HandBrakeCLI transcodes Big Buck Bunny's 4K edition (`big-buck-bunny`) to 1080p at its default preset (`handbrake`), CpsMark+'s transcode with the codec and target its code names (`cpsmarkplus`); the training run is PyTorch's basic MNIST example at its defaults (`pytorch-examples`); Kdenlive exports the `video-editor` project at its shipped default profile (`kdenlive`); the unattended upgrade installs the glibc security update Ubuntu published on 2026-07-27 (`unattended-upgrades`, `glibc`); DKMS rebuilds NVIDIA's open module for the security kernel of 2026-09-23 (`dkms`, `nvidia-open-kernel-modules`); the typed upgrade installs the same glibc update, and the typed kernel upgrade builds the same module. The package lists are refreshed from one day's archive to the next, and Firefox is refreshed from revision 9362 to 9387 (`snapd`), both over a link shaped to 121 Mbit/s, the byte-weighted median of Valve's per-country download rates (`steam-download-stats`), with an `fq_codel` queue (`fqcodel-rfc18`). The kernel build and the DKMS rebuild run `-j8`, the `nproc` rule applied to an eight-thread desktop (`archetype-plan.md` §3, counts): DKMS and NVIDIA's `dkms.conf` read `nproc`; GNU make defaults to one job.
- **Steady behaviour.** A settle precedes each measured idle or play phase. Where the traces cannot tell launch work from behaviour that recurs, one long probe of the phase (1,400–3,600 s) runs first: episodes that stop set the settle, episodes that recur lengthen the phase to hold them. Chrome settles 420 s, Thunderbird 390 s, the call 210 s, Kdenlive 240 s before a 180 s idle phase, the hidden renderers 1,030 s past the tabs' backgrounding, VS Code beside a build 240 s; VS Code's idle phase without one is read from 200 s past its start.
- **The launch, measured apart and not used.** A warm relaunch was traced from exec to the end of the entry's settle for nine entries: `office-writer`, `mail-client`, `video-editor`, `video-player`, `audio-player`, `chat-client`, `web-browser`, `renderer-hidden` and `video-call`. A launch is replayed for an application a file starts after 0 s, and the rule opens every application at 0 s, already steady.
- **What no source states is labelled design** — the document length, the clip, the twelve renderers, the attachment size, the home the indexer reads — and the scope says so.

## 5. What a run is turned into

- **Wake.** A schedule-in preceded by a wakeup of that thread since its last sleep. A resume after preemption is folded into the wake it continues.
- **Run.** The CPU time of one wake.
- **Gap.** Taken over a component's merged wake times and wrapped round the span observed, so a gap mean is exactly the span over the wakes and the rate a gap table implies is the rate measured.
- **Component.** One thread comm within one process role (`gpu/Chrome_ChildIOT`, `pid1/systemd`); for `chat-client`, one thread comm across the tree's processes (the 9.8 desktop slice's rule). Components are kept in descending wake rate until they cover 95 % of the phase's wakes; the rest is pooled as one residual. A component that does not wake at least twice in every repeat is reported as sporadic, not carried, unless it is carried as a sparse component (§7).
- **Table.** The ten pooled quantiles p1 … p99.9, the sample's minimum and maximum, and the measured mean of the samples in each interval, so a draw keeps both the quantiles and the sample's mean.
- **Per kind of entry.** A typing entry carries its per-input run: the tree's CPU from one input to the next, less the idle rate over that span, bounded below by zero, a window quieter than the idle rate carrying no input work (9.5 D13, the interactive-typing slice's window rule). An operation carries its duration table, the table of each measured operation's largest run with the channel its wake takes (`_dev/docs/spec/jioh/timer-wakes-by-origin.md`, decision 17), and its components, pooled without those runs. A playback or call entry carries its cycle's period and the tree's CPU per cycle. A build, batch or background program carries its runs between voluntary blocks and the block after each run.

### The recorded threads

An application whose threads run side by side is not one stream of events, and a table does not keep which wake came after which. For 18 entries the recording itself is carried, thread by thread, for a file to replay (`dataset/tools/wlc/threads.py`). The files replay 17 of them; `compositor-shell` is in no file. One file holds one repeat, and for each of its phases:

- **the processes** the phase's snapshots show, and every thread that ran at least once. A thread is matched from repeat to repeat by the kind of its process, its name and its rank;
- **each run** of each thread, from one voluntary block to the next: the instant it became runnable, its CPU, and who woke it — another thread of the program, or something outside it;
- **the wakes it makes**, each at its recorded point in the run;
- **the keystrokes**, each with its path from the thread the X server wakes to the thread that serves it; in a phase with no typing, the pointer's and the driver's events in the same form; in the players and the call, the runs that start a cycle;
- **the quiescent points**, the instants at which no thread of the program is runnable. Recordings are joined there.

`perf` names as the waker whichever task held the CPU when a timer fired, so a pair of threads is taken as waker and woken only where its wakes stand clearly above what timer interrupts alone would give (13.3 D5, D6, the tests of a waking pair).

In an application, a wake that is not on the path of a keystroke or a pointer event keeps its recorded time, whoever made it. A reply from outside therefore arrives at its recorded time even where the thread that asked was delayed; each entry's notes state this as its limit. In a batch job the wakes between its own threads are replayed as wakes.

How a file draws repeats and where it cuts them is in `building-plan.md`. The streams, 554 files and 2.6 GB, are in these releases:

| entry | release | repeats, by phase |
|---|---|---|
| `office-writer` | `threads-office-writer-2026-11-30c` | typed into 14, idle 14, launch 5 |
| `code-editor` | `threads-code-editor-2026-11-29` | typed into 43, idle 44 |
| `code-editor-build-output` | `threads-code-editor-build-output-2026-12-27b` | while the build prints: 30 typed into, 30 not; the terminal open and nothing running: 30 typed into, 30 not |
| `mail-client` | `threads-mail-client-2026-11-30b` | typed into 8, sending 8, idle 77, launch 5 |
| `web-browser` | `threads-web-browser-2026-11-30b` | typed into 38, loading pages 38, idle 38, launch 5 |
| `image-editor` | `threads-image-editor-2026-11-30b` | driven 5, filtering 5, idle 5 |
| `video-editor` | `threads-video-editor-2026-11-30b` | driven 20, rendering a preview 20, idle 16, launch 5 |
| `video-player` | `threads-video-player-2026-11-30` | playing 24, launch 5 |
| `audio-player` | `threads-audio-player-2026-11-30` | playing 31, launch 5 |
| `video-call` | `threads-video-call-2026-11-30` | in the call 45, launch 5 |
| `chat-client` | `threads-chat-client-2026-12-01` | idle 18, launch 5 |
| `compositor-shell` | `threads-compositor-shell-2026-12-01` | idle session 24 |
| `cpu-batch`'s `kdenlive_render` | `threads-cpu-batch-kdenlive_render-2026-12-02b` | the whole job 30 |
| `file-archiver` | `threads-file-archiver-2026-12-02` | the whole job 6 |
| `video-transcoder` | `threads-video-transcoder-2026-12-02` | the whole job 5 |
| `incremental-backup` | `threads-incremental-backup-2026-12-02` | the whole job 28 |
| `incremental-backup-button` | `threads-incremental-backup-button-2026-12-27` | the whole job 12 |
| `snap-refresh` | `threads-snap-refresh-2026-12-27` | the whole job 9 |

### Two directories of streams no file reads

`dataset/stimulus/` holds the three SWELL-KW streams, `swell-word-c1`, `swell-outlook-c23` and `swell-ie-c1`: every input event's time and kind of the named conditions in participant order, a segment or file boundary counted as one 2,000 ms gap, under CC-BY-NC-SA-4.0, the DANS record's licence (`dataset/tools/stimulus/build_streams.py`). `dataset/launch/` holds the nine launch phases, five repeats each (`dataset/tools/meas/desktop/launch_fold_in.py`). The compiler reads a stimulus stream only for a typed entry compiled from its tables, and every typed entry replays its recorded threads, whose keystrokes are those the repeat was measured under; it reads a launch only for an application that starts after 0 s, and there is none. Both are inputs of the build's manifest.

## 6. The stability rule

| element | what it says | ground |
|---|---|---|
| One CPU model | Only the AMD EPYC 7763 counts. A job that draws another model stops within about 20 s, before installing anything, and is not a repeat. Over the campaigns behind the dataset's values, 15.7–83 % of a campaign's jobs drew it; in those of December 2026, 19–23 %. | `maricq-osdi18`: servers "with supposedly identical parts" differ run to run. Measured here: an Intel Xeon Platinum 8573C ran `cc1` at 0.72× and `fixdep` at 0.50× the EPYC's time. |
| Level of repetition | The interval is taken over independent repeats, never over samples within a run. | `kalibera-ismm13` §3, §9.3 |
| Criterion | Every value the fold-in carries, each component on its own and never averaged across components: the 95 % t half-width is at most 5 % of the mean, or 1 µs where larger. A rate or share is read by its per-repeat values; a table by the count-weighted mean it carries. | 5 % is design: half the smallest effect reported as a comparison of carried values (the kernel build's 10 % between `-j8` and `-j1`). 1 µs is the trace's resolution. The table's half-width is the ratio estimator's (`cochran-st77`). |
| Minimum and stopping | At least five repeats. Repeats are added one at a time — or one batch sized by the pool's own projection, then one at a time — until every value holds. No ceiling (9.5 D33, the interactive-typing slice's stopping decision). | `kalibera-ismm13` §11; `georges-oopsla07` §4.3 for runs added until a set precision |
| What the stop guarantees | Stopping at the first count that passes makes the stated half-width optimistic. Simulated at the widest value of `office-writer`, `mail-client`, `image-editor` and `audio-player`, which sits within half a point of the tolerance, the stated 95 % interval covers the true mean in about 91–95 % of campaigns and the stopped mean leans by at most 0.2 %; their scopes say so. The entries measured in December 2026 state no such figure. | `chow-aoms65`: first-crossing coverage reaches the nominal level only asymptotically, with a lower bound near .929 in the normal case with a t rule (Starr's computations, reported p. 461) |

Qualifications carried with the rule: `maricq-osdi18` recommends nonparametric intervals of the median unless normality is shown; the rule's is a t interval. `cochran-st77`'s ratio variance is a large-sample result, and the campaigns' counts are 5 to 107.

A spread the harness, the analysis or the observation makes is not answered with repeats but with a change of design — keys-only replay, a longer phase, a component identity that survives a renamed thread.

## 7. The exceptions

A value whose spread is not the program's is carried under one of five classes in place of the tolerance. The first four are taken per value by 인지오's decision, after the value is seen failing; the fifth follows from the recording's length. Every such value's half-width, range and repeat count are stated in the entry's scope, and no reported result may rest on a difference smaller than a stated half-width.

| class | when it applies | carried in | how it is carried |
|---|---|---|---|
| Spread follows the machine | The value moves with the runner — its disk, its speed, its kernel's housekeeping — or with the network and the server at its other end, and not with the program: its run times move together across every thread of a repeat while wake rates hold, or its blocks follow the job's elapsed time. | `cpu-batch`'s `python3` run between blocks (±5.9 % over 107 repeats; the runner's `khugepaged`); `module-build-orchestrator`'s tail block per run (±8.4 %; dkms's progress loop and the runner's disk); `package-lists-update`'s block per run (±9.4 %) and `snap-refresh`'s run between blocks and block per run (±16.7 %, ±23.8 %), both the network's and the server's; two run means of `renderer-hidden` (±11.4 %, ±18.1 %), two of `chat-client` (±7.2 %, ±7.7 %) and `video-editor`'s driven `kdenlive` (±5.4 %) | With its half-width, range and count, over at least five repeats; only for a value no reported effect rests on |
| Varies between sessions | A window of the phase's length slid along one long run moves the value far less than it moves across repeats; the class was extended to components whose spread lies in part within one run. | `code-editor`'s `utility/libuv-worker`, and five of its event parts, each of which wakes 9 to 71 times a phase; two event parts of `web-browser`; `renderer-hidden`'s `Chrome_ChildIOT`, `Compositor` and `PerfettoTrace`; `audio-server`'s `wireplumber/gmain`; `service-manager`'s pid 1 run mean; `message-bus`'s system bus (the widest ±18.9 %, the run mean of `code-editor`'s `gpu/VizCompositorTh`) | Its wake rate, gap mean and run mean together, with both spreads |
| Sparse component | It wakes only a few times a phase, so the spread is its count's own. | `renderer-hidden`'s residual (5.0–7.2 wakes per renderer per phase, its run mean ±61.3 %); `web-browser`'s `utility/ThreadPoolForeg` event part (±12.0 %); `mail-client`'s `BgIOThr~Pool` (±6.6 %) | Its three values together, with its wake count stated |
| Rare event within a run | An event a repeat catches none, one or two times. | Chrome's `MemoryInfra` heavy pass (8 over 22,800 s of idle phase, about one per 47 min) | The event's runs above a stated threshold leave the component and are carried as separate events at their pooled rate |
| Recording runs out | A phase replays recorded input and the recording has no further window. | `mail-client`'s input and send (the Outlook recording's 8 windows; the widest ±28.9 %, the send's `Socket Thread`); `web-browser`'s input and page load (38 windows, the widest ±15.4 %); `code-editor-build-output` typed into (55 windows, the widest ±28.8 %) | With its half-widths, every window the recording holds pooled |

**`image-editor`'s three values.** The unsharp mask's `gimp` event part is carried outside the tolerance and under none of the five classes: its wake rate at ±5.4 %, its gap mean at ±5.4 % and its run mean at ±16.0 %, over five repeats. It fell outside when each operation's largest run was taken apart from it on 2026-10-31, and no repeat could be added: the hosted runners had moved from kernel `6.17.0-1022-azure` to `7.0.0-1017-azure`, on which six further repeats ran the filter in 2,823–2,861 ms against the five's 2,342–2,396 ms. Those six are kept as the evidence of it and are not pooled (`_dev/docs/spec/jioh/timer-wakes-by-origin.md`, decision 18; the entry's scope).

**In a replayed entry none of these values is drawn.** They describe the pooled repeats. A file replays repeats, so a spread between repeats enters a file as which repeat its seed draws.

Values of a few microseconds pass by the 1 µs floor rather than the 5 %: the block per run of `file-archiver`, `package-upgrade`, `package-upgrade-typed`, `video-transcoder`, `incremental-backup`, `incremental-backup-button` and `cpu-batch`'s `kdenlive_render`, and two run means of `mail-client`'s send.

**The ledger.** Counted on 2027-01-01 from the committed pooled records, by the rules of `dataset/tools/meas/stability_ledger.py`:

| | values |
|---|---|
| on the stability lists of the records the 32 entries are folded from | 640 |
| met the tolerance | 544, of them 9 by the 1 µs floor |
| recording runs out | 41 |
| varies between sessions | 36 |
| spread follows the machine | 10 |
| sparse component | 6 |
| `image-editor`'s, under no class | 3 |

Four of the 640 are the per-input means of the stimulus-sensitivity check (§8), on the lists and not carried. The rare event is carried beside the rule and is not among them. The tool takes `code-editor-build-output` from its first campaign alone; the second, the editor typed into while a build prints, has 78 values more, of which 40 met the tolerance and 38 are carried because the recording runs out. `cpu-batch`'s `python3` is counted from its re-measurement.

The largest half-width carried is ±61.3 %, `renderer-hidden`'s residual run mean. Among the values that met the tolerance the widest is `file-archiver`'s block per run, ±40.5 %, a half-width of 0.065 µs and so inside the floor.

## 8. Checks and controls

- **Validity per repeat**, before a repeat counts: the replay sent every event of its window; every operation completed; screenshots show the input landed where designed; the steady phase's 10 s profile shows no launch work; no harness process is in the measured tree; every byte of a shaped phase went through the shaper; a job's state before it was the one stated — for the package lists, a desktop's of the day before; for the backups, at least 99 % of the set in the page cache. A failing repeat is left out with its reason, and the rule is read over the rest.
- **Wakes traced to their cause** (the session processes). Each wake of the four session entries is traced through its wakers; wakes caused by the harness or by software a stock Ubuntu 24.04 desktop does not run (`ubuntu-desktop-manifest`, `systemd-ubuntu`, `livecd-rootfs`, `netplan`) leave the components and are stated. Jobs bound to a clock time are stated as events, not carried.
- **The untraced control** (the interactive, playback, renderer, chat and session entries), finished 2026-09-27. Each phase those entries carried at that date ran twice in six jobs per subject, traced and untraced in alternating order, each thread's CPU time and switches read from `/proc`. Where a difference is resolved, a wake rate's ratio, untraced over traced, lies in 0.97–1.04, and a run mean's in 0.72–0.98: tracing lengthens some threads' runs. Each difference is stated in the entry's notes; the carried values, and the recordings, stay the traced ones. The phases measured later were not controlled: the launch phases, `renderer-hidden`'s steady phase, `video-editor`'s idle phase, and both campaigns of `code-editor-build-output`. `renderer-hidden`'s stated ratios were read on Google Chrome 153, on the steady phase `meas-ci:desktop:2026-09-20` measured, not on the phase it now carries (Chrome 154). The build campaign cross-checks perf against taskstats (1.005 for `cc1`).
- **The stimulus-sensitivity check.** Each typing entry but `code-editor-build-output` also replays transcription typing from the 136M Keystrokes data (`dhakal-chi18`) and compares per-input means, repeat by repeat: `office-writer` 1.12, `web-browser` 1.34, `mail-client` 0.91, `code-editor` not resolved. The entries carry SWELL-KW whatever the check shows; the ratio is stated in each scope.
- **Build mix.** Where the build cannot be pinned, the two builds' repeats are compared value by value against the first build's own spread; the few that differ are stated.
- **The runner's kernel changed.** The values measured to early October 2026 are of kernel `6.17.0-1022-azure`, those of November 2026 of `7.0.0-1017-azure` and those of December 2026 of `7.0.0-1020-azure`. Two jobs were measured again on the last, to set each new job beside its counterpart on one kernel: the unattended upgrade takes 0.3 % less CPU than it did (95 % interval −4.3 to +3.8 %) and the scheduled backup 0.6 % less (−1.4 to +0.2 %), no difference resolved (`_dev/research/jioh/task-14.5-to-14.8-the-datasets-material/campaign/venue-check/`). On `7.0.0-1017-azure` the training run's CPU total, 1,413.8 s over 107 repeats, lies inside the interval of the carried value, 1,389.9 s ±4.0 %, and GIMP's unsharp mask ran longer (§7). No other program was measured in one state on two kernels. VS Code and the module build were measured on both, each in another state — VS Code alone and beside a build, the module build after the unattended upgrade and after a typed one — so what the kernel changes in them is not told apart.
- **Time windows.** Every phase the interactive, playback, renderer, chat and session entries carried as components, operations or a periodic job in October 2026 is also read in 100 s windows (20 s for a phase under 300 s); where part of the work happens only in part of the phase, the scope says so. The carried values stay the phase means.
- **Spans longer than the phase.** A file lasts from 74 s to 22,840 s, and a recorded phase of an application from 120 s to 700 s, or as long as one build. An application's lifetime is filled with slices of the recorded repeats, one after another, so a long file holds recorded behaviour again and again and nothing that only a long session shows. How far a phase stands for a longer span was read in long probes, which are never repeats: `office-writer`'s idle phase over 1,429 s, `web-browser`'s over 1,610 s past its settle, `video-editor`'s over 2,870 s and its pointer loop over 4,832 s, the hidden renderers over 3,600 s, and `code-editor` typed into over 12,068 s. The readings are in the entries' scopes, `web-browser`'s in the changelog of sub-task 9.10. At the placement every repeat takes, the phases of `web-browser` and `video-editor` keep the probe's CPU and wakes within 5 %, and `office-writer`'s idle phase its wakes, its CPU 7.5 % below; a hidden renderer's CPU lies between 7.8 % below and 10.4 % above, by where the phase is placed; the work `code-editor` does for a key shows no trend over the probe. In each of VS Code's two probed sessions one of its processes ran at up to 400 s of CPU in a 600 s window, for two to four windows somewhere between 6,100 and 12,050 s into the input, until VS Code replaced it; that episode is in no recording and so in no file. Nothing was read past 12,068 s.
- **Compile fidelity, from tables.** Tests check that a table's draws keep its mean, that each component's gap table implies its measured wake rate within 2 %, and that each set of components compiles at the wake rate it carries, within 5 % or four standard errors of the count (the tolerances ours; the count's standard error `feller-ipta50`'s). What a table does not keep is order. In a job compiled from tables the stages fall anywhere: the package lists' waits for the server are spread over the whole job. Of the applications only the hidden renderers are compiled so, and their streams do not keep the order of a component's gaps nor its components waking together. Nor do they keep wakes that coincide across renderers: on the 2026-09-20 probe all twelve hidden renderers woke in the same 1 s bin 243 times and in the same 10 ms bin 32 times (9.8 D15, the browser slice's long-phase probe), while a file's four are drawn apart, each from the file's seed. At 1–100 ms the measured wake counts of a hidden renderer are 1.26–1.44 times as dispersed as the compiled ones (`dataset/tools/meas/burstiness.py`, read 2026-10-17, before its wakes were split by origin).
- **Replay fidelity, from recordings.** A replayed thread keeps its order, its runs and the wakes of the repeat it is drawn from. Each stream file carries a SHA-256, and the fold-in's `--check` builds it again from the raw release. Each repeat of the two replayed jobs measured in December 2026 was compiled and run alone on one lane: it gives its record's CPU to the microsecond and its end within 0.01 s (`_dev/research/jioh/task-14.5-to-14.8-the-datasets-material/campaign/method.md` §8).

## 9. Campaigns at a glance

A repeat index relaunched in more than one run can land more than once, and every landing is pooled: `chat-client`'s 18 hold repeat 17 twice, the DKMS pair's 26 landings hold repeats 7, 10 and 11 twice.

| entry | repeats | stopped by | carried under an exception |
|---|---|---|---|
| `office-writer` | 14 | the rule | — |
| `code-editor` | 44 | window 44 of the Word recording's 57; every value the rule is read on holds at 44 | `utility/libuv-worker` and five event parts (between sessions) |
| `code-editor-build-output` | not typed into 30; typed into 30 | the rule; typed into, the Word recording's last usable window, the 55th | typed into: 38 of its 78 values (recording runs out) |
| `mail-client` | idle 77; input and send 8 | idle: the rule; input and send: the Outlook recording's last window | 28 input and send values (recording runs out); one event part (sparse) |
| `web-browser` | 38 | the Internet Explorer recording's last window | the per-input mean and 12 page-load values (recording runs out); two event parts (between sessions), one (sparse); `MemoryInfra` (rare event) |
| `image-editor` | 5 | the rule, at the minimum; three values fell outside it later (§7) | the three |
| `video-editor` | driven 20; idle 16 | the rule | the driven `kdenlive` run mean (machine) |
| `video-player` | 24 | the rule | — |
| `audio-player` | 31 | the rule | — |
| `video-call` | 45 | the rule | — |
| `renderer-hidden` | 5 | the rule, at the minimum | two run means (machine); three quiet threads (between sessions); the residual (sparse) |
| `chat-client` | 18 | the rule | two run means (machine) |
| `build-orchestrator`, `compiler-child` | 14 | the rule | — |
| `module-build-orchestrator`, `module-compiler-child` | 26 landings of 23 repeats | the rule | the tail's block per run (machine) |
| `module-build-orchestrator-typed`, `module-compiler-child-typed` | 21 | the rule | — |
| `cpu-batch` | `python3` 6, its two block values re-measured at 107; `kdenlive_render` 30 | the rule; the re-measurement at the count fixed before it | `python3`'s run between blocks (machine) |
| `video-transcoder` | 5 | the rule, at the minimum | — |
| `file-archiver` | 6 | the rule | — |
| `package-upgrade` | 9 | the rule | — |
| `package-upgrade-typed` | 11 | the rule | — |
| `package-lists-update` | 24 | the rule | its block per run (machine: the network and the server) |
| `file-indexer` | 18 | the rule | — |
| `incremental-backup` | 28 (of 30; repeats 12 and 25 fetched no input set) | the rule | — |
| `incremental-backup-button` | 12 | the rule | — |
| `snap-refresh` | 9 | the rule, on its CPU total | its run between blocks and its block per run (machine: the network and the server) |
| `compositor-shell`, `audio-server`, `service-manager`, `message-bus` | 24, shared | the rule | `wireplumber/gmain`, pid 1's run mean and the system bus (between sessions) |

Raw records: the GitHub releases holding the campaigns whose values the library and the lists carry, and the untraced control's. `dataset/meas-releases.yaml` maps each of the 27 campaign tags to its releases, with each asset's SHA-256. The recordings replayed from them are separate releases (§5).

| release | holds |
|---|---|
| `meas-ci-2026-09-18` | `office-writer`, `image-editor`, `video-editor`'s phases with or after the input, `video-player`, `audio-player`; `mail-client`'s first 43 idle repeats |
| `meas-ci-2026-09-20` | `web-browser`, `video-call` |
| `meas-ci-2026-09-25` | `code-editor` |
| `meas-ci-2026-09-27` | `mail-client`'s input and send repeats |
| `meas-ci-2026-09-28` | `mail-client`'s 34 added idle repeats |
| `meas-ci-build-2026-09-18` | `build-orchestrator`, `compiler-child` |
| `meas-ci-background-2026-09-19` | `file-archiver` |
| `meas-ci-desktop-2026-09-20` | `chat-client` |
| `meas-ci-session-2026-09-24` | the four session entries |
| `meas-ci-control-2026-09-27` | the untraced control |
| `meas-ci-background-2026-10-01` | `package-upgrade` |
| `meas-ci-background-2026-10-02` | `module-build-orchestrator`, `module-compiler-child` |
| `meas-ci-background-2026-10-02b` | `file-indexer` |
| `meas-ci-background-2026-10-03` | `cpu-batch`'s `python3`, with the `madvise` check (§11) |
| `meas-ci-background-2026-10-03b` | `video-transcoder` |
| `meas-ci-background-2026-10-03c` | `cpu-batch`'s `kdenlive_render` |
| `meas-ci-background-2026-10-04` | `incremental-backup` |
| `meas-ci-desktop-2026-10-04` | the Chrome tab set: one renderer a tab, the ground of the four hidden tabs of every file that holds Chrome |
| `meas-ci-desktop-2026-10-04b` | the launch phases of seven entries: all nine but `video-editor` and `renderer-hidden` |
| `meas-ci-interactive-2026-10-05` | `video-editor`'s idle phase |
| `meas-ci-desktop-2026-10-05` | `video-editor`'s launch phase |
| `meas-ci-desktop-2026-10-05b` | `renderer-hidden` and its launch phase |
| `meas-ci-interactive-2026-10-31` | the six repeats of `image-editor` on a later kernel, not pooled (§7) |
| `meas-ci-background-2026-11-20` | `cpu-batch`'s `python3`: its run between voluntary blocks and its block per run, re-measured |
| `meas-ci-background-2026-12-27` | `package-upgrade-typed`, `module-build-orchestrator-typed`, `module-compiler-child-typed`, `package-lists-update`, `incremental-backup-button`, `snap-refresh`; and the two jobs measured again on the later kernel (§8) |
| `meas-ci-interactive-2026-12-27` | `code-editor-build-output`, nothing typed |
| `meas-ci-interactive-2026-12-27b` | `code-editor-build-output`, typed into |

The probes of §8 and the long probes behind the settles and phase lengths of §4 carry no value and are in releases of their own, `meas-ci-probes-2026-09-20`, `-2026-09-23`, `-2026-10-05`, `-2026-10-17` and `-2026-12-02`; which probe is in which is in the scopes and in `_dev/research/jioh/measurement-campaign-record.md`. `meas-ci-probes-2026-10-07b` is a census of every thread's scheduling policy, real-time priority and nice over one dry job of each interactive, playback, desktop and session subject: it gives the parent of every replayed process of a program but the first, and the command line of those the record of the installed desktop does not hold (`dataset/desktop-map.yaml`). The runner's scheduler tunables (`meas-ci-sched-2026-10-07`) and the kernel-cost and LLM-latency campaign (`meas-ci-costs-2026-10-08`) hold no value of the library.

## 10. Literature

The method:

| id | what it grounds |
|---|---|
| `maricq-osdi18` | holding one CPU model and reading the repeat count on it |
| `kalibera-ismm13` | repetition at the highest level of variation, the t interval over repeats, on-line stopping, the minimum of five |
| `georges-oopsla07` | the same construction: an interval over independent runs, runs added until a set precision |
| `cochran-st77` | the half-width of a count-weighted table mean (the ratio estimator) |
| `chow-aoms65` | what stopping at the first passing count guarantees |
| `feller-ipta50` | the standard error of a compiled wake count |
| `gh-artifact-retention` | why a campaign's release is made before 90 days pass |

The drive and the states:

| id | what it grounds |
|---|---|
| `swell-icmi14` | the replayed typing |
| `dhakal-chi18` | the sensitivity check's transcription typing only |
| `pcmark10`, `cpsmark-tbench23` | the operations' kinds, sizes and settings |
| `mahoney-10gb` | the backup and archive input set; its set check against `fm-results-tables` (GNU/Linux users' median file size) and `meyer-fast11` (half of the bytes in files over 30 MB, Windows, 2009) |
| `vrable-fast09` | the size of the change set before the incremental backup |
| `deja-dup`, `duplicity` | what the scheduled backup and the button run, and their defaults |
| `hippocamp`, `tracker-miners` | the indexed home and what the indexer does |
| `pytorch-examples` | the training job |
| `kdenlive`, `mlt` | the export and its progress loop |
| `big-buck-bunny`, `handbrake`, `cpsmarkplus` | the transcode's clip, preset, codec and target |
| `unattended-upgrades`, `apt`, `glibc` | the unattended and the typed upgrade, the update they install, and the refresh of the package lists |
| `dkms`, `nvidia-open-kernel-modules` | the module rebuild and the module |
| `steam-download-stats`, `fqcodel-rfc18` | the rate of the shaped link and why `fq_codel` was the queue tried (its adoption: 9.7 D25, the background slice's queue test) |
| `snapd` | how snapd refreshes a snap |
| `mpv` | what the options the audio player was measured with do |
| `glam` | one browser window and its five tabs, the tab-set campaign's drive |
| `ubuntu-desktop-manifest`, `systemd-ubuntu`, `livecd-rootfs`, `netplan` | what a stock Ubuntu 24.04 desktop holds and runs |
| `glean` | Thunderbird's daily 04:00 metrics thread, stated as a clock event |

Vendor and project documentation (Chromium's process model and throttling, the Matrix client-server spec, GNOME's idle defaults, the kbuild, GCC and make sources) is cited in each measurement's search records. No literature value is carried as a number of the library: literature grounds the method, the drive and the states, and the numbers are the campaigns'.

## 11. What the values claim

Every measured value is this software on this machine: a GitHub-hosted runner, one pinned AMD EPYC 7763 core shared with the runner's own agent, no GPU, no display refresh, no sound device, no human, one CPU model over some fourteen weeks and three kernels (§8). The machine is x86-64. The values are not desktop truth. The precision stated is precision on that configuration — reproducibility, a separate property from representativeness. No value was checked against a desktop in use.

- **The display.** The application entries were measured as X11 clients of Xvfb (Kdenlive's `QXcbEventQueue`, mpv with `--vo=x11`); the session entries in a Wayland session whose compositor is the display server, Xwayland started only on demand and not running at idle. How each program would run on a Wayland desktop, natively or through Xwayland, is not observed.
- **The session in use.** The session was measured idle and locked. What GNOME Shell does while an application draws was not observed.
- **Huge pages.** The campaigns to October 2026 ran with transparent huge pages in `always` mode, the runner's own at that time, and the jobs measured in November and December 2026 had it set to `always`; Ubuntu 24.04's desktop kernel defaults to `madvise`. Under `madvise` the MNIST training run takes ×1.144 the CPU (95 % interval ×1.102–×1.185) and blocks only at its start — a venue effect measured on one program; the others' sensitivity to the mode is unmeasured. The harness neither set nor recorded the mode for `code-editor-build-output`; the runner's own on 2026-12-27, the day both its campaigns were launched, was `madvise`.
- **The CPU model.** Another CPU model changes each program's speed by its own factor: in the build campaign an Intel Xeon Platinum 8573C ran `cc1` at 0.72× and `fixdep` at 0.50× the EPYC 7763's time. A common factor does not represent such per-program ratios.
- **No GPU.** The training run is an actual training run on the CPU, not a claim that desktop users train MNIST; GPU training is unobservable on the runner.
- **The runner's own agent.** It shares the measured CPU. On the later kernel a process of it, `provjobd` and a number, woke VS Code's threads 28,566 to 98,050 times over the build in 5 of the 30 repeats typed into, against at most 397 in the others; the five are pooled and replayed, and in the most woken the runs so started are some 0.4 % of one CPU.
- **The idle I/O class.** The scheduled backup runs under `ionice -c3`. The disks it was measured on had no I/O scheduler, so the class had no effect there.
- **The network.** The package lists and the snap came over one shaped link from two public services. Their waits are those services' and that link's, and are carried with the half-widths of §7.

How a measured process is joined to its counterpart on the installed desktop, and what the two machines do not share, is in `../data-contracts.md` §4, the process table. What the composition of the files adds to these limits is in `building-plan.md`.

## Where to go deeper

| question | where |
|---|---|
| the rules a campaign follows, in full | `_dev/research/jioh/measurement-campaign-workflow.md` |
| every campaign's repeats, values, exceptions and machine draws | `_dev/research/jioh/measurement-campaign-record.md` |
| one domain's method and decisions | `_dev/research/jioh/task-9.<5–10>-*/campaign/` (`method.md`; 9.10's per campaign) and the slice's `changelog.md`; for the jobs and the editor measured in December 2026, `_dev/research/jioh/task-14.5-to-14.8-the-datasets-material/campaign/` and `_dev/research/jioh/task-14.9-the-eleven-shapes/campaign/` |
| which tool runs, analyses, pools or folds in a campaign | `dataset/tools/meas/README.md` |
| where a campaign's raw records are | `dataset/meas-releases.yaml` |
| how an entry's threads became its recording | `_dev/research/jioh/task-13.3-the-correction/changelog.md`, `dataset/tools/meas/thread_fold_in.py` |
| what one entry carries and its stated limits | its entry in `dataset/archetypes.yaml` (`validation_stats.scope`, `modeling_notes`) |
| where a cited source says what | `docs/references.md` |
