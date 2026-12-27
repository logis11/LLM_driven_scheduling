# dataset/

The **workload dataset**: everything that produces the canonical workload files the simulator and harness consume. Authored as human-readable **timelines**, compiled to machine-readable **canonical JSON** by **wlc** (the workload compiler, `tools/wlc/`) — wlc resolves all randomness at compile time, so the simulator replays concrete values and two conditions always face byte-identical workloads.

## Layout

```
archetypes.yaml        # behavior library (v0.3) — 32 entries, one per program kind and, where the runs differ, per how the run starts, every one measured in our CI campaigns (category_source: meas); no meas-pending value
sources.yaml           # machine registry of citation sources (subset of docs/references.md)
lists.yaml             # the lists of applications and jobs (Phase 14): an application its measurement record and its desktop record from the dock; a job a program and how its run starts, with the references that establish the start and the desktop record of it — the compiler writes each job's label from its start (docs/workload/ground-truth-criteria.md)
desktop-map.yaml       # which process of the desktop record each measured process is, and its parent; each job's record and first process (hand-written)
desktop.yaml           # the desktop record folded for the compiler by tools/desktop_fold_in.py from desktop-map.yaml and the records of sub-task 14.5: the session's 103 processes, each program's processes, each job's start (generated; do not edit)
meas-releases.yaml     # the release map: every meas-ci campaign the data cites -> the GitHub release(s) holding its raw records, each asset's sha256 (make lint checks it)
schema/
  workload.schema.json # canonical format, machine form — the simulator's loader contract
timelines/
  coreset/             # the core set: 19 authored *.timeline.yaml, 20 derived *.timeline.yaml written by tools/derive.py from the *.variant.yaml recipes (committed; check holds them to their bytes)
stimulus/              # the SWELL-KW input streams whose keystrokes the compiler replays into the input windows of office-writer, code-editor, mail-client and web-browser: swell-word-c1, swell-outlook-c23, swell-ie-c1 (.jsonl), indexed by streams.json
launch/                # ten launch-<entry>.json.gz: an entry's observed launch phase per pooled repeat, which the compiler replays for a task arriving after 0 s (9.10 D136)
build/                 # compiled artifacts — NOT committed; verified via the manifest
  coreset-single/      # the core set's 39 workloads, compiled single-lane, each with its compile report
build.manifest.json    # lockfile: hashes of the last blessed build — its inputs (library, schema, compiler sources, the desktop record and the lists, streams), its artifacts and their compile reports — + the static demand per file (utilization, demand_class): offered demand, not the lane's load (Rules of the tree)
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
    V["timelines/coreset/*.variant.yaml"] -- "wlc deriver" --> T
    T["timelines/coreset/*.timeline.yaml"] --> W
    A["archetypes.yaml"] --> W
    D["desktop.yaml, lists.yaml"] --> W
    R["stimulus/, launch/"] --> W
    S["seed (per timeline)"] --> W
    W{{"wlc — workload compiler"}}
    W --> G["build/coreset-single/"]
    W --> M["build.manifest.json"]
```

Same timeline + same library + same streams + same seed ⇒ byte-identical output. That determinism is load-bearing (experiment hygiene), which is why `build/` isn't committed: CI recompiles and diffs hashes against the manifest instead.

## Workload Dataset

### Canonical format

One `*.workload.json` per workload, validated by `schema/workload.schema.json`, five top-level keys — `meta`, `ground_truth`, `focus`, `processes`, `events`. All times are integer **microseconds**. An abridged excerpt of the compiled `c2-p1a`:

```jsonc
{
  "meta": {                     // provenance: what produced this file, and its length
    "id": "c2-p1a",
    "derived_from": "dataset/timelines/coreset/c2-p1a.timeline.yaml@<git blob>",
    "sampled": { "archetypes": "archetypes.yaml@<git blob>", "seed": 201 },
    "duration_us": 99435000
  },
  "ground_truth": [             // each job's label, from its entry of lists.yaml — the simulator does not read it
    { "pid": 2485, "entry": "train-editor", "label": "waited for" }
  ],
  "focus": [                    // the window-focus track: the process holding the focus
    { "t_start": 0, "t_end": 99435000, "pid": 2468 }
  ],
  "processes": [                // the process table: every listed process, by pid
    { "pid": 1,    "ppid": null, "name": "systemd", "cmdline": "/sbin/init splash", "t_arrive": 0 },
    /* … the session's 103 processes … */
    { "pid": 2468, "ppid": 1706, "name": "code", "cmdline": "/usr/share/code/code", "t_arrive": 0, "t_depart": 99435000 },
    /* … VS Code's other 14 processes, its built-in terminal's NodeService and shell … */
    { "pid": 2485, "ppid": 2484, "name": "python", "cmdline": "python main.py --save-model", "t_arrive": 60000000 }
  ],
  "events": [                   // the workload itself — closed op set {arrive, wake}
    { "op": "arrive", "t": 0, "id": "editor.t000", "name": "Chrome_ChildIOT", "process": 2469, "depart": 99435000,
      "program": [ /* … the recorded thread's waits and runs … */ ] },
    /* … one arrive per recorded thread, and the wakes … */
    { "op": "arrive", "t": 60000000, "id": "hog", "name": "python", "process": 2485,
      "program": [ { "op": "RUN", "us": 191 }, { "op": "SLEEP", "us": 472 }, /* … */ { "op": "EXIT" } ] }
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

### Coresets

One compiled set, 39 workloads:

| Set | What it is |
|---|---|
| `build/coreset-single/` | compiled single-lane, every measured value as measured on one CPU; each file's demand recorded in the manifest |

Each task of a timeline names its entry of `lists.yaml` (`entry`), but a session process's; a timeline carries `meta.duration`, its length. The files come in six groups, kept from the core set's design (`docs/workload/building-plan.md`); which of the eleven shapes each falls in is sub-task 14.9's:

| Group | Files | What it holds |
|---|---|---|
| **C1** calibration | 15 | One situation per file: an application in use, or a job beside one, or the session alone (`c1-idle`). |
| **C2** pairs | 4 (2 pairs) | The same foreground beside a job the user waits for in one file and one that can be put off in the other: P1 the training run (`python`) against Tracker's index (`tracker-miner-f`); P3 the video editor's export (`kdenlive_render`) against Déjà Dup's scheduled backup (`deja-dup`). The two files in a pair differ in the job alone. |
| **C3** transition arcs | 2 | Two authored arcs — a workday (browsing → office → compile → mail) and a creation chain. |
| **C4** distractor injection | 2 | A C1 file plus one process injected at 30 s: Chrome during a compile, a `7z` archive during office work. |
| **C6** a call inside the browser | 1 | `c6-fold`: a call under the browser's own name. |
| **C7** counterparts | 15 | One per C1 file, derived from its base: the interactive files gain Ubuntu 24.04's stock unattended upgrade (`unattended-upgr`); the compile's build is replaced by an observed DKMS autoinstall (`dkms`); the batch files keep their job. Each is its base's first C seconds, C the job's CPU total. |

The desktop's session processes — GNOME Shell, the PipeWire stack, systemd, the D-Bus daemons and the rest of the 103 — are listed in every file; their measured work is bound in `c1-idle` and `c7-idle` alone, as tasks of `compositor-shell`, `audio-server`, `service-manager` and `message-bus`, and every other file gives them no thread, their active state unobservable on the runner (9.10 D28).

### Generalsets

*Not built, and not scheduled.* The second timeline set, `generalset-single`: naturalistic workloads emitted by a generator rather than hand-authored, sharing the same compile path, linter, and provenance as the coresets. The naturalistic generator, the generalset and the full condition matrix wait for a source of Linux-desktop co-occurrence and transition frequency, which 9.10's search did not find.

## Commands

Needs Python 3.12 — the version every CI run and every blessed build uses — with `pip install -r tools/requirements.txt` (PyYAML, jsonschema-rs, pytest, numpy, each at the exact version it names). `make` runs `python3` unless given `PY=python3.12`.

```
make dataset    # derive the recipes' timelines, compile every timeline under timelines/ (each artifact with its compile report beside it), refresh the manifest
make desktop    # fold the desktop record into desktop.yaml, from desktop-map.yaml and the records (after editing desktop-map.yaml)
make lint       # the checks before a compile: repo + timeline lints, the bound values' sources, the release map, and zero `meas-pending` among them (no writes; seconds)
make test       # invariant test suite (pytest, tools/tests/); the tests that read the set take the blessed build when the hashes match
make check      # the gate, after `dataset`: derive --check, desktop.yaml re-folded unchanged, the manifest and every derived timeline equal to its committed bytes, build/ equal to the manifest
```

The compile runs one timeline per worker process, as many as the CPU has (`--jobs N` to change); the canonical lints run inside the compile on every artifact, validated by `jsonschema-rs`. CI (`.github/workflows/dataset.yml`) runs `lint` / `dataset` / `test` / `check` on every PR and push to `main`, and by hand (`workflow_dispatch`) on any branch — one Linux run that compiles every set once and compares what it wrote with the committed manifest. If you edit any timeline, variant file, `archetypes.yaml`, `lists.yaml`, `desktop.yaml`, a stream or the compiler, run `make dataset` and commit the manifest and every derived timeline with it — otherwise `check` fails. `compile.py --check` remains for an independent in-memory verification; it is not in the gate.

## Tools map

```
tools/compile.py       # CLI: timelines -> canonical + compile reports + manifest (+ --check verify mode)
tools/derive.py        # CLI: variant recipes -> derived timelines (+ --check)
tools/desktop_fold_in.py # CLI: desktop-map.yaml + the desktop records -> desktop.yaml (+ --check)
tools/check_build.py   # CLI: the manifest and every derived timeline equal their committed bytes; build/ equals the manifest — every file pinned, every pin present
tools/lint.py          # CLI: all lints before a compile — repo, timelines, bound values' sources, release map (+ --freeze rejects `meas-pending`; `make lint` passes it)
tools/beyond_hash.py   # report: which artifacts change beyond the library's hash, and which demands move, against HEAD
tools/end_bound.py     # report: by when a file's batch job ends on one lane under every work-conserving policy (9.10 D78's arithmetic)
tools/stimulus/        # build_streams.py: the stimulus/ streams from the extracted SWELL-KW uLog files
tools/wlc/             # wlc, the workload compiler — the library behind those CLIs:
                       #   timeline.py / compiler.py  parse + compile
                       #   threads.py                 a replayed entry's recorded threads
                       #   process_table.py           the process table, the pids, the focus and the jobs' labels
                       #   library.py                 the archetype library's loader
                       #   deriver.py                 variants: / inherit() / inject: sugar
                       #   sampling.py / units.py     seeded draws, integer-µs times
                       #   linter.py                  lint rules
tools/meas/            # the measurement campaigns' tooling, one folder per campaign family — map: tools/meas/README.md
tools/tests/           # invariant suite + fixtures
```

## Rules of the tree

- **Canonical semantics live in the docs, not here.** The compiler implements `docs/simulator/interpretation-contract.md`; the build order and set design follow `docs/workload/building-plan.md`; archetype authoring follows `docs/workload/archetype-plan.md`. The docs define meaning. When code and a doc disagree, the latest recorded decision on the matter decides: a doc that missed a decision is corrected to it, and code that departs from the doc without one is fixed. A frozen contract changes only under the freeze rule (`docs/data-contracts.md` §13: all three owners and a §14 entry).
- **Behavior parameters live in `archetypes.yaml`, never inline in a timeline.** Timelines bind `(name, archetype)` and supply only the knobs listed in the archetype's `binding_params`.
- **Every parameter value is sourced.** Numbers carry a `source` tag resolving through `sources.yaml` → `docs/references.md`. A measured value is tagged `meas-ci:<workflow>:<campaign>`, the campaign the launch date of its first batch (`YYYY-MM-DD`, a letter added for a second campaign of that workflow launched that date; a run number in its place names a one-run campaign from before that form); `meas-releases.yaml` maps each campaign tag the data carries to the release or releases holding its raw records, and the lint fails a tag it does not map. A timeline's bound values too (9.10 D32): a task's `source` map mirrors its `bind` keys and its `count`, each entry a tag, a list of tags, or one of the labels `design` / `convention` / `arithmetic`; the linter checks the key sets and the tags.
- **A process's name and command line are the desktop record's** (14.5 to 14.8 spec, decision 5): a measured process takes its counterpart's on the installed desktop; one with no counterpart, the measurement record's command line, cut at 200 characters. A thread's name is its recorded `comm`; a task compiled from tables carries its timeline name, the program's kernel `comm` (9.10 D25).
- **A derived file's keystrokes are its base's.** A derived input window lying inside a base window of its task is written as that window's slice (`slice_of: {from, to, index}`, the deriver's doing), and the compiler draws the stimulus offset for the base window, so a counterpart's keystrokes are its base's over the slice, less those that fall inside the counterpart's own operations (the compiler emits no keystroke inside an operation).
- **Demand is reported, not held.** The compiler records each `-single` file's static utilization under `demand` in the manifest; no file fails on it and none is redesigned for it (9.14 decision 4). Since 9.10 D17 binds every job whole as measured, a file's demand follows from the measurement. The estimate spreads each task's demand uniformly from its arrival to its pinned depart or the file's end, so a batch job that outlives its file reads as offered demand above one lane, not as the lane's load. A file's `demand_class` names its design: `oversubscribed` a file designed to hold contention, `calibration` one that is not.
- **No `meas-pending`.** A value awaiting a measurement campaign is tagged `meas-pending`; `make lint`'s freeze rejects the tag in the library's parameters and in the timelines' bound values. The library holds none: its 32 entries are measured (`category_source: meas`).
- **A process's values are the process table's.** No archetype entry and no task carries a scheduling value; a process's nice value and policy are its desktop record's, written in the table where they differ from its parent's (14.5 to 14.8 spec, decision 19), and the repo lint refuses a `declared_class`.
- **TIMER first.** A compiled program that contains a TIMER anywhere has a TIMER as its first executed instruction — a LOOP head's body counting — so TIMER's t₀, its first execution, is the task's arrival (canonical lint; `docs/harness/metrics.md` §11).

## Licence and data availability

- **Licences.** The code — the repository's, `dataset/tools/` and `dataset/Makefile` included — is under the MIT licence (the root `LICENSE`). The dataset's data — the other files under `dataset/`, the build compiled from them, and the assets of the measurement releases — is under CC-BY-NC-SA-4.0 (`dataset/LICENSE`). The copyright holders are Jioh In, Kyungmin Inn and Ian Park.
- **Third-party data.** The input streams under `stimulus/` and the SWELL-KW input windows under `meas/streams/` are adapted from SWELL-KW (Koldijk et al., 2014; DANS, doi:10.17026/dans-x55-69zp; `swell-icmi14`), itself CC-BY-NC-SA-4.0. The `aalto-*` windows under `meas/streams/` are adapted from the 136M Keystrokes dataset (Dhakal et al., 2018; `dhakal-chi18`), and are not under the dataset's licence: they are distributed under their source's terms, free for non-commercial use in research or projects with attribution to its authors (`dataset/LICENSE`). Each keeps the input events' timing and kind — the SWELL-KW windows also the pointer's position and button — and no key value.
- **Raw measurement records.** Each `meas-ci` campaign the data cites has its raw records on one or more GitHub releases of this repository; `meas-releases.yaml` lists each with its tag, its URL and every asset's sha256, and `make lint` fails a campaign tag it does not map. The releases are made by hand from the campaign workflows' artifacts (every `meas-*` workflow ends at `actions/upload-artifact`), when a campaign is pooled and before GitHub deletes a workflow's artifacts at 90 days (`gh-artifact-retention` in `docs/references.md`).
- **The compiled dataset.** `build/` is not published: it is reproduced from the repository and checked against the committed manifest (`make dataset`, then `make check`). At submission a snapshot — the repository's tag and the compiled build — goes to a DOI-minting data repository, the data under CC-BY-NC-SA-4.0.

## Where to go deeper

| Question | Doc |
|---|---|
| What do the canonical ops/fields *mean*? | `docs/simulator/interpretation-contract.md` |
| Why this set design, what are the groups? | `docs/workload/building-plan.md` |
| How is an archetype authored/measured? | `docs/workload/archetype-plan.md` |
| What did each campaign measure, on what machine? | `docs/workload/measurement-overview.md` |
| Which measurement tool does what? | `tools/meas/README.md` |
| Where does a number come from? | `docs/references.md` + `sources.yaml` |
| Where are a campaign's raw records? | `meas-releases.yaml` |
| Who may use the data, and on what terms? | `LICENSE` (the data), the repository root's `LICENSE` (the code) |
