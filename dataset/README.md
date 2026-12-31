# dataset/

The **workload dataset**: everything that produces the canonical workload files the simulator and harness consume. One **rule** (`shapes.yaml`) composes every file from the lists of applications and jobs (`lists.yaml`) as a **timeline**, and **wlc** (the workload compiler, `tools/wlc/`) compiles it to machine-readable **canonical JSON**. wlc resolves all randomness at compile time, so the simulator replays concrete values and two conditions always face byte-identical workloads.

## Layout

```
archetypes.yaml        # behavior library (v0.3) — 32 entries, one per program kind and, where the runs differ, per how the run starts, every one measured in our CI campaigns (category_source: meas); no meas-pending value
sources.yaml           # machine registry of citation sources (subset of docs/references.md)
lists.yaml             # the lists of applications and jobs (Phase 14): an application its measurement record and its desktop record from the dock; a job a program and how its run starts, with the references that establish the start and the desktop record of it — the compiler writes each job's label from its start (docs/workload/ground-truth-criteria.md)
shapes.yaml            # the rule the files are composed by (14.9 spec): each application's tasks and how it is in use, the pairs of jobs a mechanism keeps apart with its references, the timing, the operations' rates
desktop-map.yaml       # which process of the desktop record each measured process is, and its parent; each job's record and first process (hand-written)
desktop.yaml           # the desktop record folded for the compiler by tools/desktop_fold_in.py from desktop-map.yaml and the records of sub-task 14.5: the session's 103 processes, each program's processes, each job's start (generated; do not edit)
meas-releases.yaml     # the release map: every meas-ci campaign the data cites -> the GitHub release(s) holding its raw records, each asset's sha256 (make lint checks it)
schema/
  workload.schema.json # canonical format, machine form — the simulator's loader contract
stimulus/              # the SWELL-KW input streams whose keystrokes the compiler replays into the input windows of office-writer, code-editor, mail-client and web-browser: swell-word-c1, swell-outlook-c23, swell-ie-c1 (.jsonl), indexed by streams.json
launch/                # nine launch-<entry>.json.gz: an entry's observed launch phase per pooled repeat, which the compiler replays for a task arriving after 0 s (9.10 D136)
threads/               # the per-thread streams the compiler replays — NOT committed; fetched from their releases by tools/fetch_streams.py (2.6 GB), each verified against thread-streams.yaml; packed/ beside them is the compiler's own copy, read in place (some 18 GB, made on first use, never the record)
thread-streams.yaml    # the streams' registry: each entry's release, assets, SHA-256s and thread keys
build/                 # files written on request (make files) — NOT committed; verified via the manifest
  shapes-single/       # each with its compile report and its timeline
build.manifest.json    # lockfile of the last blessed build: its inputs (the rule, the lists, the library, the schema, the compiler's sources, the desktop record, the streams) and, per file, the SHA-256 of the artifact, of the artifact without its meta (`bodies`) and of its compile report, its length, its size, its static demand (offered demand, not the lane's load) and the recorded repeats it replays
build.index.json       # what each file holds, as the rule gives it: its situation, level and shape, the application in front and how it is driven, the applications behind, and each job's start, label and tasks (tools/index.py; `make index`)
meas/                  # measurement-campaign records; the compile and the lint read none of them:
  names/               #   the Phase 2 and Phase 7 name-verification runs over the pre-rebuild names (names/: run 1; names/run-2/: the dkms run), kept as history; no tool reads them
  streams/             #   the per-repeat input windows the campaigns replayed — SWELL-KW's word, ie and outlook, 136M Keystrokes' aalto — and their indexes; cut by tools/meas/loop/cut_windows.sh, read by tools/meas/campaign/run.sh and tools/meas/loop/pool_runs.py
tools/                 # all executable tooling (see below)
LICENSE                # CC-BY-NC-SA-4.0 for the dataset's data and release assets (Licence and data availability)
Makefile               # entry point for everything in this tree
```

## Pipeline

```mermaid
flowchart LR
    L["shapes.yaml, lists.yaml"] -- "wlc compose" --> T
    T["a timeline per file"] --> W
    A["archetypes.yaml"] --> W
    D["desktop.yaml"] --> W
    R["threads/, stimulus/, launch/"] --> W
    S["seed (from the situation's id)"] --> W
    W{{"wlc — workload compiler"}}
    W --> M["build.manifest.json"]
    W -- "make files" --> G["build/shapes-single/"]
```

Same rule + same lists + same library + same streams ⇒ byte-identical files. That determinism is load-bearing (experiment hygiene), and it is how the dataset is kept: together the files are 1.86 TB, so the build composes, compiles, lints and hashes each and keeps none, and a file is written when it is wanted (`make files ONLY=<id>`) and held against the manifest.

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
      "program": [ /* … the recorded thread's waits and runs … */ ] },
    /* … one arrive per recorded thread, and the wakes … */
    { "op": "arrive", "t": 60000000, "id": "train-editor", "name": "python", "process": 2485,
      "program": [ { "op": "RUN", "us": 12 }, { "op": "SLEEP", "us": 136 }, /* … */ { "op": "EXIT" } ] }
  ]
}
```

- **`arrive`** brings a task — one thread — into existence: its `name`, the `pid` of the process it belongs to (`process`), its pre-sampled `program` over the six grammar primitives (RUN/SLEEP/TIMER/WAIT/WAKE/FORK+EXIT — every RUN duration already a concrete number; an unbounded LOOP repeats a body until the depart), and its lifetime. A segment-bound task has a pinned `depart`, and its program never runs out: it ends blocked — on a trailing WAIT on its last wake's channel, a trailing TIMER, or an unbounded LOOP — until the depart removes it; a task without a `depart` is finite and ends with EXIT (canonical lint, 9.23 D16). An orchestrator's record also carries its `spawn_table` and `fork_cap`; a spawn-table entry is a child started mid-run and names no process.
- **`processes`** is the process table (`docs/data-contracts.md` §4): the session's processes with nothing opened under the desktop record's `pid`s, each application's processes, each job's first process and its start's processes — the terminal and the shell it was typed in, or the mechanism that runs it — every one with its parent, name, command line and start, and its `nice` and `policy` where they differ from its parent's. A process a program starts as it runs (a launch's helpers, a batch job's children) is not listed: its threads name its nearest listed ancestor.
- **`wake`** delivers an exogenous wake at a pinned time on a channel — a keystroke on `input:<id>`, or a wake the measurement recorded; a task blocked in `WAIT` on that channel becomes runnable. This is how "interactive" behavior exists without modeling a human.
- **Keystrokes** are replayed from SWELL-KW streams (`stimulus/streams.json`) for four applications: LibreOffice Writer and VS Code from the Word stream, Thunderbird from the Outlook stream, Chrome from the Internet Explorer stream. The editors of Kdenlive and GIMP receive none: their measured driven phases are pointer-driven.
- **`ground_truth`** is one record per job: the `pid` of its first process, its entry of `lists.yaml`, and its label, `waited for` where the entry's start is the user's action and `can be put off` where it is a mechanism (`docs/workload/ground-truth-criteria.md` §3). The compiler writes it; no timeline does. It never reaches the simulator.
- **`focus`** — the timeline's window-focus track carried through compilation: which process holds the focus over which pinned intervals, `[{t_start, t_end, pid}]`, empty when no window does. The timeline's `input` track, the keystroke windows, is consumed at compile time and lies inside the task's focus intervals.

Field semantics are normative in `docs/simulator/interpretation-contract.md`; the schema is the machine check, not the definition.

### The files

A **situation** is the application in front, or none, and the jobs taken from the lists; the rule makes every combination the jobs' starts admit, and none is chosen by hand (`_dev/docs/spec/jioh/task-14.9-the-eleven-shapes.md`). A file's **shape** is the labels of its jobs and whether an application is in front:

| Jobs behind | With an application in front | Without |
|---|---|---|
| none | 8 | — |
| one waited for | 112 | 7 |
| one that can be put off | 48 | 6 |
| one waited for and one that can be put off | 1,056 | 65 |
| two waited for | 1,296 | 40 |
| two that can be put off | 152 | 19 |

2,809 situations, each built twice, 5,618 files: `…--alone`, with nothing else open, and `…--open`, with every other application that has a measured state out of use open behind. A file's id is the application in front, or `none`, then each job in the order it starts, then the level: `chrome--export--train-terminal--open`. An `apt upgrade` that brings a kernel is one job of two entries, written `upgrade-terminal+module-build-terminal`.

- **In front**: Writer, VS Code, Thunderbird and Chrome typed into by a keystroke stream; GIMP and Kdenlive driven by a pointer loop; mpv playing a video; Chrome's video call.
- **Left out**: the same measured run twice; the pairs a mechanism keeps from overlapping, each with its references in `shapes.yaml`; Tracker's index as the second job. A job started inside an application is in no file without that application open, nor in one with none in front.
- **Timing**: the first job starts at 60 s, the second when half of the first's CPU total has passed since. For a job the user starts, the focus is on the window the action takes place in for 9.1 s, the start at the middle. A file lasts until its last job has ended under every policy that leaves no runnable thread waiting beside an idle lane, a bound the compiler reads off each file again; a file with no job lasts 600 s.
- **Seed**: read from the situation's id, so the two files of a situation draw alike.

The desktop's session processes — GNOME Shell, the PipeWire stack, systemd, the D-Bus daemons and the rest of the 103 — are listed in every file with no thread: their active state is unobservable on the runner (9.10 D28).

The 39 core files this set replaced are at the tag `dataset-before-14.9`.

### Generalsets

*Not built, and not scheduled.* A second set, `generalset-single`: naturalistic workloads emitted by a generator rather than composed by the rule, sharing the same compile path, linter, and provenance. The naturalistic generator, the generalset and the full condition matrix wait for a source of Linux-desktop co-occurrence and transition frequency, which 9.10's search did not find.

## Commands

Needs Python 3.12 — the version every CI run and every blessed build uses — with `pip install -r tools/requirements.txt` (PyYAML, jsonschema-rs, pytest, numpy, each at the exact version it names). `make` runs `python3` unless given `PY=python3.12`.

```
make files ONLY='chrome--index--*'   # write the files a pattern names into build/shapes-single/, each with its report and its timeline, and hold them against the manifest
make dataset      # compose, compile, lint and hash every file and write the manifest: 1 h 41 min with 5 worker processes on an M1 Pro; a run that was stopped goes on where it was (build/progress.jsonl)
make desktop      # fold the desktop record into desktop.yaml, from desktop-map.yaml and the records (after editing desktop-map.yaml)
make lint         # the checks before a build: the repo lints, the values the files bind and their sources, the rule, the release map, and zero `meas-pending` among them (no writes; seconds)
make test         # invariant test suite (pytest, tools/tests/); the tests that read the per-thread streams are skipped where they are not fetched
make index        # write build.index.json, what each file holds
make check        # desktop.yaml re-folded unchanged, the manifest equal to its committed bytes and its inputs the working tree's, every file kept in build/ the one it pins, the index the one the rule gives
make check-files  # SAMPLE files (40) drawn by the inputs' hash compiled again and held against the manifest; SAMPLE= for all
```

The per-thread streams come first: `python3 tools/fetch_streams.py`. A worker process takes some 3 GB for the largest files (`JOBS=N` to change their number); the canonical lints run inside the build on every file, validated by `jsonschema-rs`. CI (`.github/workflows/dataset.yml`) runs `lint`, `test`, `check` and `check-files` over 12 files on every PR and push to `main`. If you edit the rule, the lists, `archetypes.yaml`, `desktop.yaml`, a stream or the compiler, run `make dataset` and commit the manifest with it — otherwise `check` fails. `compile.py --check` compiles every file again.

## Tools map

```
tools/compile.py       # CLI: the rule -> every file composed, compiled, linted, hashed -> manifest (+ --only writes files, --check verifies)
tools/fetch_streams.py # CLI: the per-thread streams from their releases into threads/ (+ --register)
tools/desktop_fold_in.py # CLI: desktop-map.yaml + the desktop records -> desktop.yaml (+ --check)
tools/check_build.py   # CLI: the manifest equals its committed bytes, its inputs the working tree's, and every file kept in build/ is the one it pins
tools/lint.py          # CLI: all lints before a compile — repo, bound values' sources, the rule, release map (+ --freeze rejects `meas-pending`; `make lint` passes it)
tools/beyond_hash.py   # report: which files change beyond the library's hash, and which demands move, against HEAD
tools/end_bound.py     # report: by when a file's batch job ends on one lane under every work-conserving policy (9.10 D78's arithmetic)
tools/stimulus/        # build_streams.py: the stimulus/ streams from the extracted SWELL-KW uLog files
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

- **Canonical semantics live in the docs, not here.** The compiler implements `docs/simulator/interpretation-contract.md`; the set's design is the 14.9 spec's (`_dev/docs/spec/jioh/task-14.9-the-eleven-shapes.md`); archetype authoring follows `docs/workload/archetype-plan.md`. The docs define meaning. When code and a doc disagree, the latest recorded decision on the matter decides: a doc that missed a decision is corrected to it, and code that departs from the doc without one is fixed. A frozen contract changes only under the freeze rule (`docs/data-contracts.md` §13: all three owners and a §14 entry).
- **Behavior parameters live in `archetypes.yaml`, never inline in a timeline.** Timelines bind `(name, archetype)` and supply only the knobs listed in the archetype's `binding_params`.
- **Every parameter value is sourced.** Numbers carry a `source` tag resolving through `sources.yaml` → `docs/references.md`. A measured value is tagged `meas-ci:<workflow>:<campaign>`, the campaign the launch date of its first batch (`YYYY-MM-DD`, a letter added for a second campaign of that workflow launched that date; a run number in its place names a one-run campaign from before that form); `meas-releases.yaml` maps each campaign tag the data carries to the release or releases holding its raw records, and the lint fails a tag it does not map. The values the files bind too (9.10 D32): a job's `bind_source` in `lists.yaml` mirrors its `bind` keys, and an application's `count_source` in `shapes.yaml` its count, each entry a tag, a list of tags, or one of the labels `design` / `convention` / `arithmetic`; the linter checks the key sets and the tags.
- **A process's name and command line are the desktop record's** (14.5 to 14.8 spec, decision 5): a measured process takes its counterpart's on the installed desktop; one with no counterpart, the measurement record's command line, cut at 200 characters. A thread's name is its recorded `comm`; a task compiled from tables carries its timeline name, the program's kernel `comm` (9.10 D25).
- **Demand is reported, not held.** The compiler records each file's static utilization under `demand` in the manifest; no file fails on it and none is redesigned for it (9.14 decision 4). Since 9.10 D17 binds every job whole as measured, a file's demand follows from the measurement. The estimate spreads each task's demand uniformly from its arrival to its pinned depart or the file's end, not as the lane's load. A file's `demand_class` names its design: `oversubscribed` a file with a job, `calibration` one with none.
- **No `meas-pending`.** A value awaiting a measurement campaign is tagged `meas-pending`; `make lint`'s freeze rejects the tag in the library's parameters and in the values the files bind. The library holds none: its 32 entries are measured (`category_source: meas`).
- **A process's values are the process table's.** No archetype entry and no task carries a scheduling value; a process's nice value and policy are its desktop record's, written in the table where they differ from its parent's (14.5 to 14.8 spec, decision 19), and the repo lint refuses a `declared_class`.
- **TIMER first.** A compiled program that contains a TIMER anywhere has a TIMER as its first executed instruction — a LOOP head's body counting — so TIMER's t₀, its first execution, is the task's arrival (canonical lint; `docs/harness/metrics.md` §11).

## Licence and data availability

- **Licences.** The code — the repository's, `dataset/tools/` and `dataset/Makefile` included — is under the MIT licence (the root `LICENSE`). The dataset's data — the other files under `dataset/`, the build compiled from them, and the assets of the measurement releases — is under CC-BY-NC-SA-4.0 (`dataset/LICENSE`). The copyright holders are Jioh In, Kyungmin Inn and Ian Park.
- **Third-party data.** The input streams under `stimulus/` and the SWELL-KW input windows under `meas/streams/` are adapted from SWELL-KW (Koldijk et al., 2014; DANS, doi:10.17026/dans-x55-69zp; `swell-icmi14`), itself CC-BY-NC-SA-4.0. The `aalto-*` windows under `meas/streams/` are adapted from the 136M Keystrokes dataset (Dhakal et al., 2018; `dhakal-chi18`), and are not under the dataset's licence: they are distributed under their source's terms, free for non-commercial use in research or projects with attribution to its authors (`dataset/LICENSE`). Each keeps the input events' timing and kind — the SWELL-KW windows also the pointer's position and button — and no key value.
- **Raw measurement records.** Each `meas-ci` campaign the data cites has its raw records on one or more GitHub releases of this repository; `meas-releases.yaml` lists each with its tag, its URL and every asset's sha256, and `make lint` fails a campaign tag it does not map. The releases are made by hand from the campaign workflows' artifacts (every `meas-*` workflow ends at `actions/upload-artifact`), when a campaign is pooled and before GitHub deletes a workflow's artifacts at 90 days (`gh-artifact-retention` in `docs/references.md`).
- **The compiled dataset.** The files are not published: any of them is reproduced from the repository and the per-thread streams' releases and checked against the committed manifest (`make files`).

## Where to go deeper

| Question | Doc |
|---|---|
| What do the canonical ops/fields *mean*? | `docs/simulator/interpretation-contract.md` |
| Why these files, and what rests on what? | `_dev/docs/spec/jioh/task-14.9-the-eleven-shapes.md` |
| How is an archetype authored/measured? | `docs/workload/archetype-plan.md` |
| What did each campaign measure, on what machine? | `docs/workload/measurement-overview.md` |
| Which measurement tool does what? | `tools/meas/README.md` |
| Where does a number come from? | `docs/references.md` + `sources.yaml` |
| Where are a campaign's raw records? | `meas-releases.yaml` |
| Who may use the data, and on what terms? | `LICENSE` (the data), the repository root's `LICENSE` (the code) |
