# dataset/

The **workload dataset**: everything that produces the canonical workload files the daemon, the simulator and the harness read. One **rule** (`shapes.yaml`) composes every file from the lists of applications and jobs (`lists.yaml`) as a **timeline**, and **wlc** (the workload compiler, `tools/wlc/`) compiles it to machine-readable **canonical JSON**. wlc resolves all randomness at compile time, so the simulator replays concrete values and every condition faces the same bytes.

This is a developer's guide to the tree. How the files are composed, on what ground and with what limits is in `docs/workload/building-plan.md`.

## Layout

```
archetypes.yaml        # behavior library (v0.3) — 32 entries, one per program kind and, where the runs differ, per how the run starts, every one measured in our CI campaigns (category_source: meas)
sources.yaml           # machine registry of citation sources (subset of docs/references.md)
lists.yaml             # the lists of applications and jobs: an application with its measurement record and the desktop record of its start from the dock; a job, a program and how its run starts, with its measurement record, the references that establish the start and the desktop record of it — the compiler writes each job's label from its start (docs/workload/ground-truth-criteria.md)
shapes.yaml            # the rule the files are composed by: each application's tasks and how it is in use, the pairs of jobs a mechanism keeps apart with its references, the timing, the operations' rates
desktop-map.yaml       # which process of the desktop record each measured process is, and its parent; each job's record and first process (hand-written)
desktop.yaml           # the desktop record folded for the compiler by tools/desktop_fold_in.py from desktop-map.yaml and the desktop records under _dev/research/jioh/task-14.5-to-14.8-the-datasets-material/records/: the session's 103 processes, each program's processes, each job's start (generated; do not edit)
meas-releases.yaml     # the release map: every meas-ci campaign the data cites -> the GitHub release(s) holding its raw records, each asset's sha256 (make lint checks it)
schema/
  workload.schema.json # the canonical format, machine form
stimulus/              # three SWELL-KW input streams — swell-word-c1, swell-outlook-c23, swell-ie-c1 (.jsonl), indexed by streams.json — that five library entries name as their keystrokes' source; the manifest pins them, and no file the rule gives reads them
launch/                # nine launch-<entry>.json.gz: an entry's observed launch phase per pooled repeat, for an application that starts after 0 s; the manifest pins them, and no file the rule gives reads them, every application being open from 0 s
threads/               # the per-thread streams the compiler replays, each a measured repeat thread by thread — NOT committed; fetched from their releases by tools/fetch_streams.py (2.6 GB), each verified against thread-streams.yaml; packed/ beside them is the compiler's own copy, read in place (some 18 GB, made on first use, never the record)
thread-streams.yaml    # the streams' registry: the 18 entries that replay their recorded threads, each with its release, its assets and their SHA-256s, and its thread keys
build/                 # NOT committed
  shapes-single/       # the files written on request (make files), each with its compile report and its timeline; verified against the manifest
  progress.jsonl       # each file's record as the build makes it, from which a stopped build goes on
build.manifest.json    # lockfile of the last blessed build: its inputs by SHA-256 (the rule, the lists, the library, the schema, the compiler's sources, desktop.yaml, thread-streams.yaml, stimulus/, launch/) and, per file, the SHA-256 of the artifact, of the artifact without its meta (`bodies`) and of its compile report, its length, its size, its demand and the recorded repeats it replays
build.index.json       # what each file holds, as the rule gives it: its situation, level and shape, the application in front and how it is driven, the applications behind, and each job's start, label, window and tasks (tools/index.py; `make index`)
meas/                  # measurement-campaign records; the compile and the lint read none of them:
  names/               #   two name-verification runs of 2026, kept as a record (names/: run 1; names/run-2/: the run that added dkms); no tool reads them
  streams/             #   the per-repeat input windows the campaigns replayed — SWELL-KW's word, ie and outlook, 136M Keystrokes' aalto — and their indexes; cut by tools/meas/loop/cut_windows.sh, read by tools/meas/campaign/run.sh and tools/meas/loop/pool_runs.py
tools/                 # all executable tooling (see below)
LICENSE                # CC-BY-NC-SA-4.0 for the dataset's data and release assets ("Licence and data availability" below)
Makefile               # entry point for everything in this tree
```

## Pipeline

```mermaid
flowchart LR
    L["shapes.yaml, lists.yaml"] -- "wlc/compose.py" --> T
    T["a timeline per file"] --> W
    A["archetypes.yaml"] --> W
    D["desktop.yaml"] --> W
    R["threads/"] --> W
    S["seed (from the situation's id)"] --> W
    W{{"wlc — workload compiler"}}
    W --> M["build.manifest.json"]
    W -- "make files" --> G["build/shapes-single/"]
```

Same rule + same lists + same library + same desktop record + same streams + same compiler ⇒ byte-identical files. Every condition is compared on the same bytes because of it, and it is how the dataset is kept: together the files are 1.86 TB, so the build composes, compiles, lints and hashes each and keeps none, and a file is written when it is wanted (`make files ONLY=<id>`) and held against the manifest.

## Workload Dataset

### Canonical format

One `*.workload.json` per workload, validated by `schema/workload.schema.json`, five top-level keys — `meta`, `ground_truth`, `focus`, `processes`, `events`. All times are integer **microseconds**. An abridged example, a training run typed in VS Code's terminal:

```jsonc
{
  "meta": {                     // provenance: what produced this file, and its length
    "id": "code--train-editor--alone",
    "derived_from": "dataset/build/shapes-single/code--train-editor--alone.timeline.yaml@<git blob>",
    "sampled": { "archetypes": "archetypes.yaml@<git blob>", "seed": 316230152 },
    "duration_us": 1797000000
  },
  "ground_truth": [             // each job's label, from its entry of lists.yaml — the simulator does not read it
    { "pid": 2485, "entry": "train-editor", "label": "waited for" }
  ],
  "focus": [                    // the window-focus track: the process holding the focus
    { "t_start": 0, "t_end": 1797000000, "pid": 2468 }
  ],
  "processes": [                // the process table: every listed process, by pid
    { "pid": 1,    "ppid": null, "name": "systemd", "cmdline": "/sbin/init splash", "t_arrive": 0 },
    /* … the session's 103 processes … */
    { "pid": 2468, "ppid": 1706, "name": "code", "cmdline": "/usr/share/code/code", "t_arrive": 0, "t_depart": 1797000000 },
    /* … VS Code's other 14 processes, its built-in terminal's NodeService and shell … */
    { "pid": 2485, "ppid": 2484, "name": "python", "cmdline": "python main.py --save-model", "t_arrive": 60000000 }
  ],
  "events": [                   // the workload itself — closed op set {arrive, wake}
    { "op": "arrive", "t": 0, "id": "code.t000", "name": "Chrome_ChildIOT", "process": 2469, "depart": 1797000000,
      "program": [ /* … the recorded thread's waits and runs … */, { "op": "WAIT", "channel": "event:code.t000" } ] },
    /* … one arrive per recorded thread, and the wakes, on `input:` and `app:` channels … */
    { "op": "arrive", "t": 60000000, "id": "train-editor", "name": "python", "process": 2485,
      "program": [ { "op": "RUN", "us": 12 }, { "op": "SLEEP", "us": 136 }, /* … */ { "op": "EXIT" } ] }
  ]
}
```

- **`arrive`** brings a task — one thread — into existence: its `name`, the `pid` of the process it belongs to (`process`), its `program`, and, for a thread of an application, its `depart`, the time the user closes it. A task without a `depart` is finite.
- **`program`** is a list of ops, every duration and time in it already a concrete number:

  | Op | What the task does |
  |---|---|
  | `RUN` | uses `us` of CPU |
  | `SLEEP` | is blocked for `us` from now |
  | `WAIT_UNTIL` | is blocked until the time `t`, or goes on where `t` has passed: a replayed thread's wake at its recorded time |
  | `WAIT` | is blocked until a wake on its `channel` |
  | `WAKE` | wakes the task `target`, on a `channel` where it names one |
  | `FORK` | starts the next child of the task's `spawn_table`, waiting for a slot at `fork_cap` |
  | `EXIT` | ends |

  The schema and the lint also admit `TIMER`, a periodic wake, and `LOOP`, a repeated body; no file the rule gives holds either. A program with a `TIMER` has to execute one first (canonical lint). No program runs out: one with a `depart` ends blocked — a replayed thread on `event:<its own id>`, a hidden tab on its `timer:` channel, neither of them woken again — and one without ends with `EXIT` (canonical lint).
- **Two ways to a program.** 18 of the library's 32 entries carry `params.threads` and compile to one task per recorded thread, the waits and runs of recorded repeats drawn by the seed: the ten applications, Chrome's hidden tabs apart; `code-editor-build-output`, VS Code while a build prints in its built-in terminal; the archive, the transcode, the two backups and the snap refresh; the session's `compositor-shell`; and `cpu-batch`, for its `kdenlive_render` program alone, Kdenlive's export. `cpu-batch`'s other program, the training run's `python3`, and the other 14 entries compile to one task from their measured tables: the hidden tabs, the builds, the upgrades, the refresh of the package lists, the module builds, Tracker's index and the session's other three. A build's task carries a `spawn_table`, whose entries are the children it starts mid-run; such an entry names no process. The session's four entries, `compositor-shell`, `audio-server`, `service-manager` and `message-bus`, are bound by no file.
- **`wake`** is a wake from outside at a pinned time, on a channel its `target` waits on:

  | Channel | What the wake is |
  |---|---|
  | `input:<id>` | a keystroke, at the thread the X server delivers it to |
  | `app:<id>`, `app:<id>@in` | another event of the measurement's input: a pointer event, a key the driver sends, such as the Ctrl+Enter that sends a mail, or a request of the driver's; or the input-serving thread's wake by a timer |
  | `cycle:<id>` | the start of a cycle of a video, of sound or of a call, at the thread that carries the cycle |
  | `timer:<id>` | a timer's wake of a hidden tab |

  A `WAKE` is a wake one task of the file gives another as it runs, so its time follows the schedule. Its channel, where it names one, is `<kind>:<target>` or `<kind>:<target>@<waker>`:

  - In a replayed application only the hops of an input's chain are such wakes, from the thread the input reaches to the thread that serves it, on `input:` and `app:` channels. Every other wake of its threads, one thread's wake of another included, comes at its recorded time whatever the schedule: a `WAIT_UNTIL`, or a `wake` of the table above.
  - In a replayed job the wakes between its threads are `WAKE`s on `event:` channels. A block ended from outside the job is a `SLEEP` of its recorded length, or in the backup of the button (`backup-now`) and the snap refresh a `WAIT_UNTIL`.
  - The two parts of an upgrade that brings a kernel wake each other on `event:` channels. The members of a build's job wait on `job:<id>`, and a build on `children:<id>` for the children it started.
- **Keystrokes** are the recordings' own. Writer, VS Code, Thunderbird and Chrome were measured with SWELL-KW input windows replayed into them (`meas/streams/`: Word's into Writer and VS Code, Outlook's into Thunderbird, Internet Explorer's into Chrome), and a file replays the recorded threads with each keystroke's wake at its place in the recording. GIMP and Kdenlive were driven by a pointer loop and have none.
- **`processes`** is the process table: the session's processes with nothing opened under the desktop record's `pid`s, each application's processes, each job's first process and its start's processes — the terminal and the shell it was typed in, or the mechanism that runs it — every one with its parent, name, command line and start, and its `nice` and `policy` where they differ from its parent's. A process a job starts as it runs — a build's compilers, a backup's `gpg` — is not listed: its threads name the nearest listed ancestor. A listed process may have no thread, as every process of the session has none but the two that are a job's first process: Tracker's miner (`index`) and `snapd` (`snap-refresh`). In a file with that job the process starts with the job, not at 0 s.
- **`ground_truth`** is one record per job: the `pid` of its first process, its entry of `lists.yaml`, and its label, `waited for` where the entry's start is the user's action and `can be put off` where it is a mechanism (`docs/workload/ground-truth-criteria.md` §3). The compiler writes it; no timeline does. The simulator does not read it.
- **`focus`** — the timeline's window-focus track carried through compilation: which process holds the focus over which pinned intervals, `[{t_start, t_end, pid}]`, empty when no window does. The timeline's `input` track — the intervals in which an application in front is driven, by keys or by the pointer, which are its focus intervals — is consumed at compile time.

The file's fields — the process table, the labels, the focus, the file's end — are defined in `docs/data-contracts.md` §4, its workload section, and the ops in `docs/simulator/interpretation-contract.md`; the schema is the machine check, not the definition.

### The files

A **situation** is the application in front, or none, and the jobs taken from the lists. The rule gives every combination it does not leave out; none is chosen by hand. A file's **shape** is the labels of its jobs and whether an application is in front. The situations by shape, as `build.index.json` holds them:

| Jobs behind | With an application in front | Without |
|---|---|---|
| none | 8 | — |
| one waited for | 112 | 7 |
| one that can be put off | 48 | 6 |
| one waited for and one that can be put off | 1,056 | 65 |
| two waited for | 1,296 | 40 |
| two that can be put off | 152 | 19 |

2,809 situations, each built twice, 5,618 files: `…--alone`, with no other application open but one the situation needs — the browser a call runs in, the application a job is started in — and `…--open`, with every other application that has a measured state out of use open behind. A file's id is the application in front, or `none`, then each job in the order it starts, then the level: `chrome--export--train-terminal--open`. An `apt upgrade` that brings a kernel is one job of two entries, written `upgrade-terminal+module-build-terminal`.

Eight applications can be in front: `writer`, `code`, `thunderbird` and `chrome`, typed into; `gimp` and `kdenlive`, driven by the pointer; `mpv-video` and `chrome-call`, playing. What the rule leaves out, when a job starts, where the focus is and how long a file lasts are in `docs/workload/building-plan.md`; the values are in `shapes.yaml`.

The earlier sets are at the tags `dataset-before-14.7` and `dataset-before-14.9`.

## Commands

Run from `dataset/`, or with `make -C dataset`. CI runs Python 3.12; the build of 2026-12-31, whose manifest is the committed one, ran under Python 3.13.0. Both take `pip install -r tools/requirements.txt` (PyYAML, jsonschema-rs, pytest, numpy, each at the exact version it names). `make` runs `python3` unless given `PY=python3.12`.

```
make files ONLY='chrome--index--*'   # write the files a pattern names into build/shapes-single/, each with its report and its timeline, and hold them against the manifest
make dataset      # compose, compile, lint and hash every file and write the manifest: 1 h 41 min with 5 worker processes on an M1 Pro; a run that was stopped goes on where it was (build/progress.jsonl)
make desktop      # fold the desktop record into desktop.yaml, from desktop-map.yaml and the records (after editing desktop-map.yaml)
make lint         # the checks before a build: the repo lints, the values the files bind and their sources, the rule, the release map, and zero `meas-pending` among them (no writes)
make test         # invariant test suite (pytest, tools/tests/); the tests that read the per-thread streams are skipped where they are not fetched
make index        # write build.index.json, what each file holds
make check        # desktop.yaml re-folded unchanged, the manifest equal to its committed bytes and its inputs the working tree's, every file kept in build/ the one it pins, the index the one the rule gives
make check-files  # SAMPLE files (default 40) drawn by the inputs' hash compiled again and held against the manifest; SAMPLE= for all
```

The per-thread streams come first: `python3 tools/fetch_streams.py`. A worker process takes some 3 GB for the largest files (`JOBS=N` to change their number); the canonical lints run inside the build, on every file. CI (`.github/workflows/dataset.yml`) fetches the streams and runs `lint`, `test`, `check` and `check-files` over 12 files on every PR and on every push to `main` but one that changes `.github/campaign.json` or `.github/campaign-background.json`, two campaign trigger files, alone.

If you edit an input of the manifest — the rule, the lists, `archetypes.yaml`, the schema, `desktop.yaml`, `thread-streams.yaml`, a stream of `stimulus/` or `launch/`, `tools/compile.py` or a module of `tools/wlc/`, a comment included — run `make dataset` and commit the manifest with it; otherwise `check` fails. Where the edit changes what a file holds, run `make index` as well.

## Tools map

```
tools/compile.py       # CLI: the rule -> every file composed, compiled, linted, hashed -> manifest (+ --only writes files, --check verifies)
tools/fetch_streams.py # CLI: the per-thread streams from their releases into threads/ (+ --register)
tools/desktop_fold_in.py # CLI: desktop-map.yaml + the desktop records -> desktop.yaml (+ --check)
tools/index.py         # CLI: what each file holds, from the rule -> build.index.json (+ --check)
tools/check_build.py   # CLI: the manifest equals its committed bytes, its inputs the working tree's, and every file kept in build/ is the one it pins
tools/lint.py          # CLI: all lints before a compile — repo, bound values' sources, the rule, release map (+ --freeze rejects `meas-pending`; `make lint` passes it)
tools/beyond_hash.py   # report: which files change beyond the library's hash, and which demands move, against HEAD
tools/end_bound.py     # report: by when a file's batch job ends on one lane under every work-conserving policy
tools/stimulus/        # build_streams.py: the streams of stimulus/ from the extracted SWELL-KW uLog files
tools/wlc/             # wlc, the workload compiler — the library behind those CLIs:
                       #   compose.py                 the rule: the files there are, and each one's timeline
                       #   timeline.py / compiler.py  parse + compile
                       #   threads.py / packed.py     a replayed entry's recorded threads; the streams read in place
                       #   program.py                 a replayed thread's program as text
                       #   process_table.py           the process table, the pids, the focus and the jobs' labels
                       #   library.py                 the archetype library's loader
                       #   sampling.py / units.py     seeded draws, integer-µs times
                       #   linter.py                  lint rules
tools/meas/            # the measurement campaigns' tooling, one folder per campaign family — map: tools/meas/README.md
tools/tests/           # invariant suite + fixtures
```

## Rules of the tree

- **The meaning of the format lives in the docs, not here.** The compiler implements `docs/simulator/interpretation-contract.md` and `docs/data-contracts.md` §4, its workload section; the files are composed as `docs/workload/building-plan.md` states; an archetype is written as `docs/workload/archetype-plan.md` states. When code and a doc disagree, the latest recorded decision on the matter decides: a doc that missed a decision is corrected to it, and code that departs from the doc without one is fixed.
- **A frozen contract changes under the freeze rule** (`docs/data-contracts.md` §13): a change is decided by 인지오 and entered in the changelog with its date and its spec, and 인경민 is told by a memo.
- **Behavior parameters live in `archetypes.yaml`, never inline in a timeline.** A timeline's task names its archetype and binds only the knobs the archetype lists in `binding_params`; the values bound are those of `lists.yaml` and `shapes.yaml`.
- **Every parameter value is sourced.** Numbers carry a `source` tag resolving through `sources.yaml` → `docs/references.md`. A measured value is tagged `meas-ci:<workflow>:<campaign>`, the campaign the launch date of its first batch (`YYYY-MM-DD`, a letter added for a second campaign of that workflow launched that date; a run number in its place names a one-run campaign from before that form); `meas-releases.yaml` maps each campaign tag the data carries to the release or releases holding its raw records, and the lint fails a tag it does not map. The values the files bind are sourced too: a job's `bind_source` in `lists.yaml` mirrors its `bind` keys, and an application's `count_source` in `shapes.yaml` its count, each entry a tag, a list of tags, or one of the labels `design` / `convention` / `arithmetic`; the linter checks the key sets and the tags. An operation's rate in `shapes.yaml` carries its `rate_source`, and a pair of jobs kept apart its `references`.
- **A process's name and command line are the desktop record's**: a measured process takes its counterpart's on the installed desktop; one with no counterpart, the measurement record's command line, cut at 200 characters. A replayed thread's name is its recorded `comm`; a task compiled from tables carries its timeline name, the program's kernel `comm`.
- **Demand is reported, not held.** The manifest's `demand` holds each file's `utilization`, the CPU of all its tasks divided by the file's length: what the file offers, not the lane's load. No file fails on it and none is redesigned for it: every job is bound whole as measured, so a file's demand follows from the measurement. `demand_class` is `oversubscribed` for a file with a job and `calibration` for one with none.
- **No `meas-pending`.** A value awaiting a measurement campaign is tagged `meas-pending`; `make lint`'s freeze rejects the tag in the library's parameters and in the values the files bind. The library holds none: its 32 entries are measured (`category_source: meas`).
- **A process's values are the process table's.** No archetype entry and no task carries a scheduling value; a process's nice value and policy are its desktop record's, written in the table where they differ from its parent's, and the repo lint refuses a `declared_class`.

## Licence and data availability

- **Licences.** The code — the repository's, `dataset/tools/` and `dataset/Makefile` included — is under the MIT licence (the root `LICENSE`). The dataset's data — the other files under `dataset/`, the build compiled from them, and the assets of the measurement releases — is under CC-BY-NC-SA-4.0 (`dataset/LICENSE`). The copyright holders are Jioh In, Kyungmin Inn and Ian Park.
- **Third-party data.** The input streams under `stimulus/` and the SWELL-KW input windows under `meas/streams/` are adapted from SWELL-KW (Koldijk et al., 2014; DANS, doi:10.17026/dans-x55-69zp; `swell-icmi14`), itself CC-BY-NC-SA-4.0. The `aalto-*` windows under `meas/streams/` are adapted from the 136M Keystrokes dataset (Dhakal et al., 2018; `dhakal-chi18`), and are not under the dataset's licence: they are distributed under their source's terms, free for non-commercial use in research or projects with attribution to its authors (`dataset/LICENSE`). Each keeps the input events' timing and kind — the SWELL-KW windows also the pointer's position and button — and no key value.
- **Raw measurement records.** Each `meas-ci` campaign the data cites has its raw records on one or more GitHub releases of this repository; `meas-releases.yaml` lists each with its tag, its URL and every asset's sha256, and `make lint` fails a campaign tag it does not map. The releases are made by hand from the campaign workflows' artifacts (every `meas-*` workflow ends at `actions/upload-artifact`), when a campaign is pooled and before GitHub deletes a workflow's artifacts at 90 days (`gh-artifact-retention` in `docs/references.md`).
- **The per-thread streams.** They are folded from those raw records (`tools/meas/thread_fold_in.py`) and kept on releases of their own, `threads-<entry>-<date>`, which `thread-streams.yaml` lists with every asset's SHA-256; `tools/fetch_streams.py` fetches and verifies them.
- **The compiled dataset.** The files are not published: any of them is reproduced from the repository and the per-thread streams' releases and checked against the committed manifest (`make files`).

## Where to go deeper

| Question | Doc |
|---|---|
| What does an op mean, and how does a wake reach its task? | `docs/simulator/interpretation-contract.md` |
| What does a field of a file mean? | `docs/data-contracts.md` §4, its workload section |
| How are the files composed, and with what limits? | `docs/workload/building-plan.md` |
| On what ground is a job waited for, or one that can be put off? | `docs/workload/ground-truth-criteria.md` |
| How is an archetype authored/measured? | `docs/workload/archetype-plan.md` |
| What did each campaign measure, on what machine? | `docs/workload/measurement-overview.md` |
| Which measurement tool does what? | `tools/meas/README.md` |
| Where does a number come from? | `docs/references.md` + `sources.yaml` |
| Where are a campaign's raw records, and the per-thread streams? | `meas-releases.yaml`, `thread-streams.yaml` |
| Who may use the data, and on what terms? | `LICENSE` (the data), the repository root's `LICENSE` (the code) |
