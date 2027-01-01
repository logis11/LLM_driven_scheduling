# Data Contracts — every format in the project, with examples
> Status: normative · Created 2026-08-28 · Updated 2027-01-01

The dataset, the daemon, the simulator and the harness talk to one another through data: a file one of them writes and another reads. Each such format is a **contract**: while both sides hold to it, each can be built and tested alone. This document states every contract, shows each with an example and explains the example in plain sentences. An example of §2 to §4 is taken from the library or from the file it names, unless its text says it is illustrative; those of §5 to §11 are illustrative. General knowledge of computer science is enough to read it; `background-guide.md` gives the background. 인지오 makes the dataset, the daemon and the harness and owns the contracts; 인경민 makes the simulator.

Every contract here is **frozen**: §13 states what a change takes, and §14 lists every change by its date. The dataset's are held by code as well: the library, the lists and the rule are committed files, and `make` composes and compiles every workload file from them and pins each in the committed manifest (§4).

§6, the proposal, and §10, the driver table, were removed on 2027-01-01 and keep their numbers. The document as it stood before that date is at the tag `docs-before-14.12`.

---

## 1. How everything connects

**The simulator and the daemon never talk to each other at run time.** Each is a program that reads files and writes files. Neither starts the other: the harness's runner starts both, with a command line each (§11), and what one has to know of the other it reads from a file the other wrote.

```mermaid
flowchart TB
    subgraph DATASET ["the dataset — dataset/"]
        A["archetypes (§2)<br/>the behaviour library"] --> W{{"wlc<br/>the workload compiler"}}
        T["timelines (§3)<br/>written by the rule from the lists"] --> W
        W --> K["workload files (§4)"]
        IX["index<br/>build.index.json"]
    end

    K -->|"run file:<br/>events, process table, length"| S
    K -->|"visible projection:<br/>process table, focus, length"| D
    K -. "ground_truth,<br/>the ground-truth condition alone" .-> D
    K -. "ground_truth" .-> H
    K -->|"length, process table,<br/>wakes, WAITs"| H
    IX --> H

    subgraph DAEMON ["the daemon — one file under one condition at one setting"]
        D["snapshot (§5) →<br/>the condition's decision →<br/>the values that change"]
    end
    D <--> ST["store of answers (§11)<br/>the two LLM conditions"]
    D --> SC["schedule (§7)"]
    D --> DR["the daemon's record (§8)"]

    SC --> S["the simulator<br/>one file under one schedule"]
    S --> TR["trace (§9)"]
    TR -->|"process_end lines,<br/>the two LLM conditions"| D

    TR --> H["the harness<br/>measures and report"]
    SC --> H
    DR --> H
    ST --> H
```

1. **The dataset.** The **archetype** library says how each kind of program uses the CPU. A **timeline** says which processes one file holds, when each starts and where the focus is; the rule writes it from the lists. **wlc**, the workload compiler, joins the two, makes every draw once, and writes the **workload file**: no program after it draws anything from the library.
2. **The views.** The simulator and the daemon each have a loader of their own, which takes from the workload file what its program may see and drops the rest as it reads. The simulator takes the **run file**: the events, the process table and the file's length. The daemon takes the **visible projection**: the process table, the focus intervals and the file's length. The dataset writes no view.
3. **The daemon** makes, at each query point, the **snapshot** — the listed processes running and the process holding the focus — and decides by one condition which processes' nice values or policies change. It writes the **schedule** for the simulator and its own **record** for the harness. Under the Linux default, the whole-app focus rule, the CachyOS catalogue, the combined rule and the ground truth it writes the schedule whole before the simulator is started. Under the two LLM conditions it has to know which processes have ended, which is an outcome of scheduling, so the daemon and the simulator take turns (§5, rule 7): the daemon adds an entry, the runner runs the simulator under the longer schedule, and the daemon reads the trace's `process_end` lines.
4. **The simulator** takes the run file and a schedule and writes the **trace**: what every thread did, and when each listed process ended.
5. **The harness** reads, after the run, the trace, the schedule, the daemon's record and the store of answers; of the workload file its length, its process table, its labels, the wakes, and the order of the WAITs in the threads it follows; and the dataset's index, for what the file holds. From these it computes every measure (`harness/metrics.md`).

**Who sees the labels.** `ground_truth` reaches the ground-truth condition and the harness, the dotted lines above. The simulator drops it. The LLM and the three rules are never shown it: the snapshot they decide on is made from the visible projection, which does not hold it.

| # | Contract | Shape | Writes → reads | Status |
|---|---|---|---|---|
| 1 | Archetype (§2) | YAML, `dataset/archetypes.yaml` | the measurements' fold-ins → wlc | **frozen** (v0.3) |
| 2 | Timeline (§3) | YAML, written per file by the rule (`dataset/shapes.yaml`, `dataset/lists.yaml`) | the rule → wlc | **frozen**; changed 2026-12-27 |
| 3 | Workload file (§4) | JSON, `dataset/build/`, schema `dataset/schema/workload.schema.json` | wlc → the simulator and the daemon by the two views, the ground-truth condition, the harness | **frozen**; the process table frozen 2026-12-19 and filled 2026-12-20 |
| 3a | Run file, a view of 3 (§4) | taken by the simulator's loader | the workload file → the simulator | **frozen**; changed 2026-12-19 and 2026-12-31 |
| 3b | Visible projection, a view of 3 (§4) | taken by the daemon's loader | the workload file → the daemon | **frozen**; changed 2026-12-19, and the file's length in it since 2026-12-31 |
| 4 | Process list (§5) | the snapshot, made inside the daemon | the daemon → the LLM and the rules | **frozen** 2026-12-19, in place of the telemetry |
| 5 | Proposal (§6) | — | — | removed 2027-01-01 |
| 6 | Schedule (§7) | JSON | the daemon → the simulator, the harness | **frozen** 2026-12-19, in place of the config schedule |
| 7 | The daemon's record (§8) | JSON | the daemon → the harness | **frozen** 2026-12-29, in place of the recognition log |
| 8 | Trace (§9) | JSONL, `*.trace.jsonl(.gz)` | the simulator → the harness; its `process_end` lines → the daemon | **frozen**; changed 2026-10-31, 2026-12-19, 2026-12-29 and 2026-12-31 |
| 9 | Driver table (§10) | — | — | removed 2027-01-01 |
| 10 | Invocation (§11) | a command line — named options, absolute paths, an exit code | the runner → the daemon, the simulator | **frozen**; written again 2026-12-29 |

The entries of the changelog do not all keep to these numbers, and some number a contract by its section; each names its contract in words as well.

Two more files cross between programs. `dataset/build.index.json` says what each workload file holds — its situation, its level, its shape, the application in front, its jobs and their tasks: `dataset/tools/index.py` writes it and states its fields, and the harness reads it (`harness/metrics.md` §2). The **store of answers** is the daemon's file, and the harness reads the LLM's answers from it: §11 states its key, and `daemon/tools/conditions/llm.py` writes its lines.

---

## 2. Archetype — how one kind of program behaves

**Frozen (v0.3, 2026-12-07 — §14). File: `dataset/archetypes.yaml`. Read only by wlc, at compile time — the simulator never sees archetypes.**

An entry carries no scheduling values: a process's nice value and policy are the process table's (§4), the desktop record's values for the process (2026-12-20, §14).

An entry that replays its recorded threads carries `params.threads` (§14, 2026-12-07): `entry`, the entry of the stream registry `dataset/thread-streams.yaml` whose per-thread streams it replays; `deliver` and `serve`, the thread the X server's input wakes first and the input-serving thread, each a key `[process kind, rank, comm, rank]`; `cycle`, a periodic entry's reference thread, one cycle of which is its job; `program`, the binding that replays where an entry holds several (`cpu-batch`'s `kdenlive_render`); `blocks: recorded-time`, a job whose blocks end at their recorded time; `sampling` and `source`. The compiler makes one task per recorded thread from the streams (`dataset/tools/wlc/threads.py`); such an entry's pattern and its other params describe the pooled repeats and are not compiled.

An archetype is a reusable behavior template: "things of this kind use the CPU in this pattern." There are 32 (`dataset/archetypes.yaml`): the interactive applications (`office-writer`, `code-editor`, `code-editor-build-output` — the same editor while a build prints in its built-in terminal —, `mail-client`, `web-browser`, `image-editor`, `video-editor`, `video-player`, `audio-player`, `video-call`); the browser's hidden-tab renderers and a client idling beside the foreground (`renderer-hidden`; `chat-client`, Element Desktop); the batch and build jobs (`cpu-batch`, `compiler-child`, `build-orchestrator`, `module-build-orchestrator`, `module-compiler-child`, `file-archiver`, `package-upgrade`, `file-indexer`, `video-transcoder`, `incremental-backup`); the jobs measured in 14.8, whose run starts another way or that a daily timer or snapd starts (`package-upgrade-typed`, `module-build-orchestrator-typed`, `module-compiler-child-typed`, `incremental-backup-button`; `package-lists-update`, `snap-refresh`); and the desktop's session processes (`compositor-shell`, `audio-server`, `service-manager`, `message-bus`). Every value in the library records its source: every entry is measured by us in CI (`category_source: meas`, each measured value tagged with its campaign, `meas-ci:<workflow>:<campaign>`; the five entries whose recording was typed into name the keystroke stream's source, SWELL-KW, `swell-icmi14`).

### Example A — a batch job, `cpu-batch` (abridged)

```yaml
cpu-batch:
  category_source: meas
  pattern:
    constructor: batch-loop
    program:
      - loop:                    # until total_work of CPU is spent
          - RUN: <program>_run
          - SLEEP: <program>_block
      - EXIT: {}
  params:                        # one table pair per bound program
    python3_run:
      {dist: quantiles, p: [14, 141, 155, 191, 1223, 20473778, 204750672, 334780629, 759669393, 1177733035],
       min: 7, max: 1297955204, means: […], sampling: per-iteration, source: "meas-ci:background:2026-11-20"}
    python3_block:
      {dist: quantiles, p: [9, 71, 102, 330, 446, 521, 591, 629, 713, 799],
       min: 1, max: 1109, means: […], sampling: per-iteration, source: "meas-ci:background:2026-11-20"}
    kdenlive_render_run:   {dist: quantiles, …, source: "meas-ci:background:2026-10-03c"}
    kdenlive_render_block: {dist: quantiles, …, source: "meas-ci:background:2026-10-03c"}
  lifetime: finite
  binding_params: [total_work, program]
```

In sentences: this archetype describes a process that computes until its job is done, measured on the programs the dataset binds to it: PyTorch's basic MNIST training example (`program: python3`, its process shown as `python`) and Kdenlive's export of a project (`kdenlive_render`, the tree in which `melt-7` does the work). Its behavior `program` is a loop: a run drawn from the bound program's measured runs between voluntary blocks, then the block that followed such a run, until `total_work` of CPU is spent, then exit; a zero block means the program ran on, so the runs either side of it are one RUN. The tables of `python3` are what the compiler draws from; those of `kdenlive_render`, a binding that replays its recorded threads (`params.threads`, above), are a stated statistic of its repeats and are not drawn from. The `program` binding chooses the program's record, never the task's display name. The entry carries no job size of its own, because how *big* the job is depends on the scenario, not on the kind of program — so `total_work` and `program` are listed under `binding_params`, meaning "the timeline that uses me must supply these values"; a file binding a measured program binds its measured CPU total, the whole job. Its `lifetime: finite` says the process ends by finishing its work (whenever the scheduler lets that happen), rather than by the user closing it. `category_source: meas` records that the behavior class is what our CI measurements show: programs runnable for the whole of their job on one dominant thread. (The real entry carries three more fields this excerpt trims: `scalable`, which is empty in every entry and which no pass of the compiler reads; `validation_stats`, the campaign runs and what each observation covered; and `modeling_notes`, prose recording every modeling judgment.)

### Example B — a measured application, `code-editor` (abridged)

Before reading it, one convention that governs every number in the library: a parameter is never a bare value but a **distribution object** — `{dist, …parameters…, sampling, source}`. The `dist` field names the distribution family — `quantiles`, a measured table of ten quantiles (p1, p5, p10, p25, p50, p75, p90, p95, p99, p99.9 in integer microseconds) with its `min`, `max` and `means`, sampled by interpolation, which carries almost every value in the library; `constant` for point values — the family's parameters follow, `sampling` says how often wlc draws from it (`per-instance`: once per task; `per-task`: one draw reused across iterations; `per-iteration`: a fresh draw every loop turn), and `source` names the citation or measurement the value stands on. Nothing in the library is an unsourced number.

```yaml
code-editor:
  category_source: meas
  pattern:                     # describes the pooled repeats; not compiled
    program:
      - loop:
          - WAIT: input
          - RUN: event
  params:
    threads:                   # what is compiled: the recorded threads, a stream each
      {entry: code-editor, deliver: [main, 0, code, 0], serve: [renderer, 0, code, 0],
       sampling: per-task, source: "meas-ci:interactive:2026-09-25"}
    input_run:                 # a stated statistic: the CPU one keystroke costs the whole process tree
      {dist: quantiles, p: [12581, 13479, 15293, 55826, 79706, 108730, 179444, 230709, 550568, 1179716],
       min: 4494, max: 3040360, means: […], sampling: per-iteration, source: "meas-ci:interactive:2026-09-25"}
    stimulus:                  # the keystrokes the recording was typed with
      {stream: swell-word-c1, kinds: [key], sampling: per-task, source: "swell-icmi14:word-c1"}
    components:                # stated statistics: the program's own wakes, per thread comm
      - comm: "gpu/VizCompositorTh"
        threads: 1
        wakes_per_s: 23.083
        gap: {dist: quantiles, p: [72, 111, 139, 790, 8119, 17124, 174883, 318104, 425059, 458235],
              min: 21, max: 487333, means: […], sampling: per-iteration, source: "meas-ci:interactive:2026-09-25"}
        run: {dist: quantiles, p: [19, 22, 23, 29, 42, 64, 101, 2311, 2412, 2585],
              min: 14, max: 6062, means: […], sampling: per-iteration, source: "meas-ci:interactive:2026-09-25"}
      # …more comms, and `residual` pooling the comms below the coverage cut
  lifetime: segment-bound
  binding_params: []
```

In sentences: this archetype describes one application a person is using — Visual Studio Code, measured in our CI campaign with a TypeScript project open (`meas-ci:interactive:2026-09-25`). It replays its recorded threads. `threads` names the entry of the stream registry, and the two threads a keystroke passes through: `deliver`, the main process's main thread, which the X server wakes, and `serve`, the main thread of the renderer process, where the keystroke is served. The compiler makes one task of every recorded thread — 104 in the file of VS Code alone, `code--alone` — and gives each the wakes and the runs of the record: inside the timeline's input windows from the part of a repeat that was typed into, outside them from the part that was not, the repeat and the place in it drawn by the file's seed. No run and no gap is drawn from a table: `input_run` and `components` state what the pooled repeats measured.

What has no recorded threads is compiled from its tables: `cpu-batch`'s `python3` (Example A), the package jobs, Tracker's index, the builds, and the renderers of the browser's hidden tabs, each of whose own timer wakes is a wake on the task's timer channel with a run drawn for it. There `sampling: per-iteration` means a fresh draw for every run and every wait. The processes a build starts are sampled `per-instance`: each draws each of its steps once.

`lifetime: segment-bound` means this process ends when the user closes it, at a time pinned in the timeline, and not by finishing. An archetype fixes no process's name or command line: its streams name the program's threads, and the names, command lines and parents of its processes are the process table's (§4).

---

## 3. Timeline — who is on stage, when, and what it truly means

**Frozen; changed 2026-12-27 (§14). Written by the rule that composes the dataset (`dataset/shapes.yaml` and `dataset/lists.yaml`, read by `dataset/tools/wlc/compose.py`), one per file, and read only by wlc. No timeline is committed: `make -C dataset files ONLY=<id>` writes a file's beside it in `dataset/build/shapes-single/`.**

A timeline is a scenario script. Where an archetype says how one kind of program *behaves*, a timeline says which processes *exist*, over what time span, and which entry of the lists (`dataset/lists.yaml`) each is — from which the compiler writes each job's label, the workload's hidden ground truth.

### Example — a complete timeline, `code--train-editor--alone` (the real file, its header comment left out and its lines broken)

```yaml
meta: {"id": "code--train-editor--alone", "seed": 316230152, "duration": 1797000000, "demand": "oversubscribed"}
tasks:
  - {"id": "code", "name": "code", "archetype": "code-editor", "entry": "code", "arrive": 0, "depart": 1797000000}
  - {"id": "train-editor", "name": "python", "archetype": "cpu-batch", "entry": "train-editor", "arrive": 60000000,
     "bind": {"total_work": "1389.885s", "program": "python3"},
     "source": {"total_work": "meas-ci:background:2026-10-03",
                "program": ["pytorch-examples", "meas-ci:background:2026-10-03"]}}
input:
  - {"from": 0, "to": 1797000000, "task": "code"}
focus:
  - {"from": 0, "to": 1797000000, "task": "code"}
operations: []
```

In sentences: this file is "a developer typing in VS Code, and at the one-minute mark they start a training run in its built-in terminal." A time is an integer of microseconds, or a number with a unit (`99.435s`). `meta.duration` is the file's length, 1,797 s: by then the training run has ended under every policy that leaves no runnable thread waiting beside an idle lane. The `tasks` block puts two programs on stage: `code`, behaving per the `code-editor` archetype, the lists' application `code`, present until the file's end; and `train-editor`, shown as `python`, behaving per `cpu-batch`, the lists' job of that name, from 60 s. `entry` names the task's entry of `dataset/lists.yaml`; the compiler checks the task's archetype against the entry's library and writes the job's label from the entry's start (§4). The entry also fixes where the job's process hangs in the process table — here under the shell of VS Code's built-in terminal. `cpu-batch` demands two bindings: `program: python3` chooses the measured tables of PyTorch's basic MNIST example, and `total_work` is that run's whole measured CPU total. The `input` track is where the keystroke stream lands, inside the task's focus intervals. The `focus` track is where the focus is.

**The seed** is read from the situation's id — the file's id without its level — so the two files of a situation, `--alone` and `--open`, draw alike.

**`source`** on a task mirrors its bound values — the `bind` keys and `count` when stated — each entry a registry tag (`meas-ci:background:2026-10-03`), a list of tags, or one of the labels `design`, `convention`, `arithmetic`. The values are the lists' and the rule's, where the linter checks that the key sets agree, that every tag resolves through `dataset/sources.yaml`, and that every `meas-ci:<workflow>:<campaign>` tag resolves to a release in `dataset/meas-releases.yaml` (§14, 2026-10-16). A value awaiting measurement is tagged `meas-pending`, which `make lint`'s freeze check rejects.

**`count`** is multiplicity: `{"id": "chrome-tabs", "archetype": "renderer-hidden", "count": 4, …}` becomes four tasks, `chrome-tabs.1` to `chrome-tabs.4`, each with its own independently sampled program. They are the page renderers of the four other tabs of one five-tab window: five tabs from Firefox's Linux telemetry (`glam`), one renderer per tab as observed in Chrome (`meas-ci:desktop:2026-10-04`). The count is a floor: a real page's cross-site iframes take renderers this count leaves out.

**`after`** on a job's task names the job it is the second part of, the two one start (an `apt upgrade` that brings a kernel, and the module build it starts): it begins when that job's work is done, and that job's process ends once it has ended.

**`prints`** on an editor's task names the job whose output it draws: from that job's start the editor replays its recording with a build printing in its built-in terminal, once, and before and after it its own states.

**A focus interval** names a `task`, or `window_of`: the window the named job was started in — the terminal it was typed in, the application whose button or built-in terminal it was started from, or its own.

**`operations: [{at, task, name}]`** places one of a measured entry's operations — `web-browser`'s `page-load`, `mail-client`'s `send`, `image-editor`'s `unsharp-mask` — at a point in a task's lifetime; the compiler draws its length from the operation's measured duration, so only its start is written.

**`meta.demand`** — `oversubscribed` for a file with a job, `calibration` for one with none — is a label the build manifest records beside each file's computed demand.

A task may carry **`process_names: {recorded: shown}`**, the names its processes show in place of their own, no two names to one shown name; no file of the rule carries it.

---

## 4. Workload (canonical) — the compiled master file, and its two views

**Frozen; the process table filled and the ground truth rewritten 2026-12-20 (§14). Files: the 5,618 the rule gives (`dataset/README.md`), one compile mode, single-lane, since 2026-10-09 (§14). None is committed or kept: `dataset/build.manifest.json` pins each by its hash, and `make -C dataset files ONLY=<id>` writes one into `dataset/build/shapes-single/` and holds it to its hash. The examples are taken from the files they name, each as the manifest pins it on 2027-01-01. Schema: `dataset/schema/workload.schema.json`. Produced by wlc.**

This is the file at the center of everything — everything soft in the two contracts above (distributions, archetype references, sugar) resolved to hard numbers. One file has five top-level keys — `meta`, `ground_truth`, `focus`, `processes` and `events`. `processes` is the process table (below): every listed process, each named by its `pid`. Every thread is one task, its `arrive` naming its process by `process`; the `focus` intervals name the process holding the focus by `pid`. The simulator and the daemon each read a view of it that holds only what they may see (below).

### Example A — `meta`, `ground_truth` and `focus` (from `none--snap-refresh--train-terminal--alone`)

```jsonc
"meta": {
  "id": "none--snap-refresh--train-terminal--alone",
  "derived_from": "dataset/build/shapes-single/none--snap-refresh--train-terminal--alone.timeline.yaml@7c143e4…",
  "sampled": { "seed": 4025031966, "archetypes": "archetypes.yaml@ee7d9ed…" },
  "duration_us": 1477000000
},
"ground_truth": [
  { "pid": 644,  "entry": "snap-refresh",   "label": "can be put off" },
  { "pid": 2470, "entry": "train-terminal", "label": "waited for" }
],
"focus": [ { "t_start": 0, "t_end": 1477000000, "pid": 2468 } ]
```

In sentences: this file has no application in front; snapd refreshes a snap, and a training run is typed in a terminal. `meta` is provenance — which timeline produced the file, sampled from which library with which seed, each file named by the git blob hash of its content (`git hash-object`), so that any number of the file can be traced to its origin — and the file's length, the timeline's `meta.duration`, in integer **microseconds** (1,477,000,000 µs = 1,477 s; every time in this format is an integer of microseconds).

`ground_truth` holds one record per job: the `pid` of the job's first process, the job's entry of the lists (`dataset/lists.yaml`), and its label. The compiler writes the label from the entry's start by the ground-truth criteria (`workload/ground-truth-criteria.md` §3): `waited for` where the start is the user's action, a command typed or a button pressed, and `can be put off` where it is a mechanism, a service, a timer or a program's automatic feature. Here the training run is typed, and snapd starts the refresh of itself. No timeline writes a label by hand. An application has no record; what is in front is read from `focus`. Only the ground-truth condition and the harness read `ground_truth`.

`focus` is the timeline's focus track carried through compilation: the pinned intervals over which one process holds the window focus, in time order, never overlapping, empty when no window holds it — here the terminal, for the whole file. For an application that replays its threads it names the process the X server delivers input to. It is not part of the answer key: the LLM and the rules are shown it (§5).

### Example B — two `arrive` events showing two kinds of task

```jsonc
// (1) A thread of an application: the main process's main thread of VS Code, the one a keystroke
//     wakes first (from code--alone). Every number was fixed at compile time.
{ "op": "arrive", "t": 0, "id": "code.t018", "name": "code", "process": 2468, "depart": 600000000,
  "program": [
    { "op": "WAIT_UNTIL", "t": 476647 }, { "op": "RUN", "us": 256 },
    { "op": "WAIT_UNTIL", "t": 476944 }, { "op": "RUN", "us": 72 },
    // …21 more such pairs, then the first keystroke:
    { "op": "WAIT", "channel": "input:code.t018" },
    { "op": "RUN",  "us": 240 },
    { "op": "WAKE", "target": "code.t045", "channel": "input:code.t045@code.t018" },
    { "op": "RUN",  "us": 63 },
    // …8,173 more WAIT_UNTILs and 671 more keystrokes…
    { "op": "WAIT", "channel": "event:code.t018" }
  ] }

// (2) An orchestrator: `make` and the 2,908 object jobs it starts, six processes each
//     (from mpv-video--build-terminal--train-terminal--open).
{ "op": "arrive", "t": 60000000, "id": "build-terminal", "name": "make", "process": 2520, "fork_cap": 48,
  "program": [ { "op": "RUN", "us": 608 }, { "op": "FORK" } /* ×6 */,
               { "op": "RUN", "us": 764 }, { "op": "FORK" } /* ×6 */,
               /* …2,906 more jobs… */
               { "op": "WAIT", "channel": "children:build-terminal" }, { "op": "EXIT" } ],
  "spawn_table": [
    { "id": "build-terminal.j1.sh", "name": "sh",
      "program": [ { "op": "RUN", "us": 649 }, { "op": "WAKE", "target": "build-terminal.j1.gcc" },
                   { "op": "WAIT", "channel": "job:build-terminal.j1.sh" } /* …three more runs, the last
                   followed by a WAKE to each other member… */, { "op": "EXIT" } ] },
    { "id": "build-terminal.j1.gcc", "name": "gcc", /* … */ },
    { "id": "build-terminal.j1.cc1", "name": "cc1",
      "program": [ { "op": "WAIT", "channel": "job:build-terminal.j1.cc1" }, { "op": "RUN", "us": 485828 },
                   { "op": "WAKE", "target": "build-terminal.j1.gcc" },
                   { "op": "WAIT", "channel": "job:build-terminal.j1.cc1" }, { "op": "EXIT" } ] }
    // …then build-terminal.j1.as, .j1.fixdep and .j1.rm, and the same six for every further job:
    //   17,448 fully written entries in all
  ] }
```

Every `arrive` names the listed process its thread belongs to by `process`, a `pid` of the process table. A spawn-table entry names none: it is a child started mid-run, which follows the listed process of the task that spawns it (§7). No task record carries a scheduling value: a process's nice value and policy are the process table's.

**(1)** The thread is there from the file's start and is removed at exactly t = 600 s: a task with a `depart` is segment-bound, closed by the user. It is one of the 104 threads VS Code is compiled to, and its program is that thread's record: wait until the recorded time, run for the recorded CPU time. At a keystroke it waits on its `input:` channel instead, since when a keystroke is served is an outcome of scheduling. The keystroke then goes on by `WAKE` through the threads the record shows it pass: from `code.t018` to `code.t045`, the renderer process's compositor thread, and from there to `code.t057`, the renderer's main thread, which serves it.

The program's last step is a WAIT nothing ends, and it is the `depart` that removes the thread. Every task with a `depart` ends so, blocked, and every task without one, top-level or spawned, ends with `EXIT`; the canonical lint holds both (`dataset/tools/wlc/linter.py`, `lint_canonical`).

**(2)** `make` arrives at 60 s carrying a `spawn_table` of 17,448 entries, each a complete program already sampled: 2,908 object jobs — the Linux kernel's defconfig built whole — of six member processes each (`sh`, `gcc`, `cc1`, `as`, `fixdep`, `rm`). Within a job the members wake one another in the job's parent-child order: `sh` runs first, every other member waits on its own `job:` channel until woken, and a member that has done its work waits until `sh` ends the job. Each member's CPU is drawn from its table measured on that build (`meas-ci:build:2026-09-18`). For each job `make` runs one dispatch step and FORKs the job's six members, but never more than `fork_cap` are alive at once — 48, the build's parallelism cap of 8 times six: eight object jobs in flight, `make -j8`. Which children exist is fixed in the file; *when* each starts depends on how the scheduler treats the family. After its last FORK `make` waits on `children:build-terminal`, which ends when every child it spawned has ended, and at once, with a zero-wait `ready` line, if none is live when `make` reaches it. `make` has no `depart` and its children end in `EXIT`: those are the other two lifetime classes, finite and spawned.

### Example C — a `wake` event (the other, and only other, event kind)

```jsonc
{ "op": "wake", "t": 883764, "channel": "input:code.t018", "target": "code.t018" }
```

In sentences: at exactly t = 0.883764 s a keystroke arrives for VS Code, its first in `code--alone`. If `code.t018` is blocked in a `WAIT` on that channel it becomes runnable, and its next `RUN` competes for the CPU. Every wake is pinned to an absolute time. `code--alone` holds 28,917 of them: 672 keystrokes, replayed from a SWELL-KW recording, and 28,245 on `app:code.t057`, the runs of the thread that serves input whose recorded chain starts at a timer. Every condition therefore meets the same user and the same program.

### The ops and the channels

| Op | What the thread does | Where the compiler writes it |
|---|---|---|
| `RUN us` | takes `us` of CPU | every program |
| `WAIT channel` | blocks until a wake on the channel | below |
| `WAIT_UNTIL t` | blocks until the time `t`, or goes on at once if `t` has passed | a replayed application's run woken from outside the chains followed; the blocks of a replayed job whose entry says `blocks: recorded-time` |
| `SLEEP us` | blocks for `us` | the other blocks of a job, recorded or drawn |
| `WAKE target`, with or without `channel` | wakes the target | a hop of a keystroke's or another outside event's chain; a hand-off between two threads of a job, or between the two parts of one start; the members of a build's object job |
| `FORK` | starts the next entry of its spawn table, waiting for a slot at `fork_cap` | the builds |
| `EXIT` | ends | every task with no `depart` |

The schema admits two ops more. `TIMER period_us`, an absolute periodic wake, is what the compiler writes for a periodic entry with no recorded threads; the library's three periodic entries, `video-player`, `audio-player` and `video-call`, carry theirs, so no file of the rule holds a TIMER. `LOOP` the compiler writes nowhere.

| Channel | What a wake on it is |
|---|---|
| `input:<thread>` | a keystroke, on the thread the X server wakes; or the last hop of its chain, on the thread that serves it |
| `app:<thread>` | another outside event of the application — a pointer event, a driver's request — or the last hop of such an event's chain, on the thread that serves it; or a run of the input-serving thread whose recorded chain starts at a timer. `app:<thread>@in` where the outside event falls on another thread than the one that serves it |
| `cycle:<thread>` | the start of one cycle of an application that plays: a video frame, an audio cycle |
| `timer:<task>` | a wake of its own of a task compiled from its tables: in the files of the rule, the renderers of Chrome's hidden tabs |
| `event:<thread>@<waker>` | a hand-off from the thread `<waker>`, in a job or between the two parts of one start. `event:<thread>` alone is the channel a replayed application's thread waits on at its program's end |
| `children:<task>` | the end of the last child the task spawned |
| `job:<child>` | another member of the same object job |

`input:<thread>@<waker>` and `app:<thread>@<waker>` are the hops between the first thread of a chain and the last.

A wake that finds its thread busy is held. On `input:`, `app:`, `cycle:` and `event:` every one is held, and each completes one later WAIT in the order they came; on `timer:` one is held, the first, and a later one is dropped with a `wake_drop` line (§9). A `WAKE` that names a channel ends a WAIT on that channel alone. A wake to a child not yet started is held for it. What each op and channel does, in full, is `simulator/interpretation-contract.md` §3.

### The process table

**Frozen 2026-12-19 by 인지오's decision (§13, §14); its definition of a listed process amended and its values filled 2026-12-20 (인지오's sub-task 14.7, §14). The example is illustrative: its ids, its command lines and its tree are made up to show the form.**

```jsonc
"processes": [
  { "pid": 1,    "ppid": null, "name": "systemd",         "cmdline": "/sbin/init",                         "t_arrive": 0 },
  { "pid": 900,  "ppid": 1,    "name": "systemd",         "cmdline": "/usr/lib/systemd/systemd --user",    "t_arrive": 0 },
  { "pid": 1200, "ppid": 900,  "name": "gnome-terminal-", "cmdline": "/usr/libexec/gnome-terminal-server", "t_arrive": 0 },
  { "pid": 1250, "ppid": 1200, "name": "bash",            "cmdline": "bash",                               "t_arrive": 0 },
  { "pid": 2000, "ppid": 900,  "name": "code",            "cmdline": "/usr/share/code/code",               "t_arrive": 0, "t_depart": 1717000000 },
  { "pid": 2400, "ppid": 900,  "name": "tracker-miner-f", "cmdline": "/usr/libexec/tracker-miner-fs-3",    "t_arrive": 0, "nice": 19, "policy": "idle" },
  { "pid": 3100, "ppid": 1250, "name": "make",            "cmdline": "make -j8",                           "t_arrive": 2000000 }
]

// a thread names its process by pid
{ "op": "arrive", "t": 2000000, "id": "build", "process": 3100, /* … */ }
```

In sentences: every workload file carries `processes`, one record per **listed process** — a process whose start is fixed in the file: the processes of the desktop's session with nothing opened, an application's processes, a job's first process, and every ancestor of any of these up to the root, the shell, the terminal and the service manager among them. The daemon and the simulator both read this table.

- **`pid`** is an integer, unique within the file. It names the process everywhere: in this table, in what the LLM and the rules are shown (§5), in the schedule (§7), in the `focus` intervals and in a thread's `process`. The string ids stay, as the names of threads.
- **`ppid`** is the `pid` of the process's parent, itself a listed process; it is `null` on the root alone. Every listed process's parent is in the table.
- **`name`** and **`cmdline`** are the process's name, its kernel `comm`, and its command line.
- **`nice`** and **`policy`** are present only where the process's own value differs from its parent's — a value its program or its unit sets on itself: a nice value from -20 to 19, and `normal` or `idle`, Linux's `SCHED_IDLE`. Tracker's threads run `SCHED_IDLE` at nice 19 (`workload/measurement-overview.md`), so its record above carries both. A process whose record carries neither starts with its parent's (§7). A process's value is its main thread's; a policy other than `normal` and `idle` is carried as `normal`.
- **`t_arrive`** is the process's start. **`t_depart`** is the time the user closes it; a process that ends on its own, or lasts the whole file, has none.

A listed process may have no thread: an ancestor that does no work — the shell, above — is in the table for the parent it is and for the values its children start with, and so is a session process the file gives no work. Every thread names its process by `process` — the process it belongs to, or for a thread of a child started mid-run its nearest listed ancestor — and every thread of a process carries the process's values (§7).

A **child started mid-run** is a process whose start is an outcome of scheduling: a spawn table's entry (Example B, the compilers `make` forks), or a process the program's progress starts. It is not a listed process. It has no `pid`, it is in nothing the LLM and the rules are shown, and no schedule names it; it follows its nearest listed ancestor (§7).

**Where the values come from** (2026-12-20, §14; `_dev/docs/spec/jioh/task-14.5-to-14.8-the-datasets-material.md`, decisions 3, 5, 8, 18 and 19). The compiler makes the table from three sources: the record of the depicted desktop, Ubuntu 24.04 installed from Canonical's arm64 image, folded into `dataset/desktop.yaml` (`dataset/tools/desktop_fold_in.py`, from `dataset/desktop-map.yaml` and the records); the lists, `dataset/lists.yaml`; and the processes each replayed entry's draws list.

- **The session.** Every user-space process of the session with nothing opened, 103, under the `pid` the desktop record shows. Each is there from the file's start but one that is a job's first process, which starts with the job: Tracker's miner in a file with the index, `snapd` in a file with the snap refresh. A process with no command line, a kernel thread, is not listed. A session entry's task (`compositor-shell`, `audio-server`, `service-manager`, `message-bus`) would be the session process whose wakes it carries; the rule puts none in a file.
- **An application.** Each process its draws list as an entry is a listed process, and each one they list as a child is a child started mid-run. A process carries its counterpart's name, command line and values from the desktop record, its parent by the measurement's tree; a process with no counterpart carries the measurement record's command line, cut at 200 characters. The application's first process starts under the process the dock's click starts it under, `gnome-shell`.
- **A job.** Its first process carries the desktop record of its entry's start: its name, command line and values, and its ancestors up to the session — or, typed in an editor's built-in terminal, up to the editor — each a listed process with no thread. A terminal and its shell are open from the file's start, an editor's built-in terminal closing with the editor; every other process of a start — the two `sudo` of a typed upgrade, a mechanism's processes — starts with the job (2026-12-30, §14). A job started from its own program's window, Déjà Dup's "Back Up Now", has its first process from the file's start, its threads starting at the press. Where one start holds two entries, an upgrade and the module build it starts, the second's first process hangs under the first's, and the processes between the two start with the second and have no `t_depart`.
- **`pid`.** The session's processes keep the record's. Every process that starts after them is given a number greater than the session's greatest, in the order of start within the file, a parent before its child; processes that start at one instant in the timeline's order of tasks.

**What the table does not hold true of a real desktop.** These are its limits.

- **It joins two records.** The names, the command lines, the values and the ancestors are of a desktop recorded on arm64; an application's tree and every thread, its wakes and its CPU, are of measurements on an x86-64 machine, an AMD EPYC 7763. No process tree of an x86-64 desktop was recorded. What is known to differ by the architecture is the kernel build, which compiles device trees on arm64 and not on x86-64, and the name of the compiler DKMS runs.
- **The two hold different versions.** Recorded on the desktop and as measured: VS Code 1.151.1 and 1.138.0; Thunderbird 161.0, and 156.0 and 156.0.1; Google Chrome 159.0.8154.112, and 152.0.7977.82 and 153.0.8010.52, its hidden tabs 154.0.8037.57; Element Desktop 1.12.38 and 1.12.28; and the module a kernel's upgrade builds, NVIDIA's, 595.112.07 and 595.91.07. LibreOffice, GIMP, Kdenlive, mpv, 7-Zip, HandBrake and Déjà Dup are of one version in both. The processes the desktop record alone holds are left out: VS Code's `copilot-runtime` and `dconf`, and Thunderbird's two `Isolated Web Content`.
- **Some command lines are the measurement's.** A process with no counterpart in the desktop record shows the line it was measured under, with the measurement's options and paths and cut at 200 characters, and has nice 0 and the normal policy. The thirteen processes of the video call are all such: the call was not started on the desktop.
- **A command line carries numbers of the boot it was recorded in.** Chromium's `--crashpad-handler-pid`, in VS Code and Chrome, `--clientProcessId` of a VS Code language server, `-parentPid` and `-crashHelperPid` of Thunderbird's child processes, the first argument of its `crashhelper`, and `--pid` of Kdenlive's render each give a `pid` of that boot. In the files read no process has that `pid`.
- **Counterparts are matched by rank.** Where a program has several processes of one kind — renderers, utilities, zygotes — the first measured takes the line and the values of the first recorded, and so on in order of `pid`; where fewer were recorded the rest share the last one's. GIMP's three `script-fu` carry one line. Which of several alike has which threads is therefore not known to be right.
- **GIMP has two names.** Its first process is `gimp-2.10`, the name the dock's start gives it, and its main thread is `gimp`, as measured; on a real machine the two are one.
- **The session does no work.** None of the session's 103 processes has a thread in any file, but one that is a job's first process. The reason is that the session in use was not measured, and could not be on the machine the measurements ran on. The library has four entries of it — GNOME Shell, the PipeWire stack, systemd and the D-Bus daemons — and each was observed in one state alone: a session with nobody present, locked, its screen blanked. In use these programs do other work: the compositor draws frames, the sound server runs while sound plays, the buses carry the applications' traffic. The machine measured, a hosted runner, has no display refresh and no sound device, so that work cannot be observed on it. The rule therefore gives no file the four entries' wakes, and the CPU a real session would take beside an application or a job is in no run.
- **A thread has no value of its own.** Some threads were recorded under another value than their process's main thread, and carry the process's. In the files compiled on 2026-12-20 these were Mesa's disk-cache thread in `mpv` and Kdenlive, recorded in `SCHED_BATCH` at nice 19, at most 0.015 % of its process's CPU, and Kdenlive's `SDLHotplugALSA`, at nice 19, at most 0.27 %. No process of the desktop record that the table takes its values from has its main thread under another policy than `normal` or `idle`.

### The two derived views

**Frozen 2026-09-06; changed 2026-12-19 and 2026-12-31 (§14). These views are not files the dataset builds — each consumer's own loader extracts its view from `*.workload.json` and discards the rest at the parse boundary. The dataset tree stays consumer-agnostic: it builds the raw canonical files and no view.**

**Run file** (the simulator's input): the workload without what the simulator must not see — `ground_truth` and `focus` gone, `meta` reduced to the id and the file's length.

```jsonc
{ "workload_id": "code--alone",
  "duration_us": 600000000,            // the file's end (below)
  "processes": [ /* the process table */ ],
  "events": [ /* the arrive and wake events */ ] }
```

Of each record of the table the simulator reads `pid`, `ppid`, `nice`, `policy` and the times, and of each thread its `process`.

**Visible projection** (the daemon's input): the process table whole, the `focus` intervals and the file's length.

```jsonc
{ "workload_id": "code--alone",
  "duration_us": 600000000,
  "processes": [ /* the process table */ ],
  "focus": [ { "t_start": 0, "t_end": 600000000, "pid": 2468 } ] }
```

In sentences: the projection holds what is public on a real machine — each process's id, parent, name, command line and the values its program set on itself, and the focused window — with the times the file pins. It holds nothing of the threads, the programs or the children started mid-run, and no library entry's name. When a process ends on its own is an outcome of scheduling and is not in it: the daemon reads that from the trace (§5, rule 7). The snapshots of §5 are made from it, and a snapshot shows less: neither a start nor a close still to come. One condition, the ground truth, also reads `ground_truth`, each job's `pid` and label; no other condition does.

**The file's end.** The file ends at `duration_us`, the workload's `meta.duration_us`, for the daemon, the simulator and the harness alike. A run covers `[0, duration_us]`: a segment-bound task departs at its `depart`, nothing is written after the end, and a schedule entry stamped at or after it is ignored, with no line (§7). The latest arrival, depart or wake of a file is not its end: where no application is open nothing is pinned after the last job's start, and `none--train-terminal--alone` is 1,454 s long with its latest pinned time at 60 s, the instant the job starts.

---

## 5. The process list — what the LLM and the rules are shown

**Frozen 2026-12-19 by 인지오's decision (§13, §14). It replaces the telemetry frozen 2026-09-06. The list never crosses a tree boundary as a file of its own: the daemon builds it from the process table (§4) and the simulator's record. The wording the LLM is sent and the form of its answer are in `daemon/llm-conditions.md`. The example is illustrative, as §4's process table is.**

```jsonc
// 2 s into the file: `make` has just started under the shell — a listed process started, so a question is asked
{ "t_us": 2000000,
  "processes": [
    { "pid": 1,    "ppid": null, "name": "systemd",         "cmdline": "/sbin/init" },
    { "pid": 900,  "ppid": 1,    "name": "systemd",         "cmdline": "/usr/lib/systemd/systemd --user" },
    { "pid": 1200, "ppid": 900,  "name": "gnome-terminal-", "cmdline": "/usr/libexec/gnome-terminal-server" },
    { "pid": 1250, "ppid": 1200, "name": "bash",            "cmdline": "bash" },
    { "pid": 2000, "ppid": 900,  "name": "code",            "cmdline": "/usr/share/code/code" },
    { "pid": 2400, "ppid": 900,  "name": "tracker-miner-f", "cmdline": "/usr/libexec/tracker-miner-fs-3", "nice": 19, "policy": "idle" },
    { "pid": 3100, "ppid": 1250, "name": "make",            "cmdline": "make -j8" } ],
  "focus": 2000 }
```

In sentences: at a **query point** the daemon makes one **snapshot** — the processes running at that instant and the process holding the focus — and every condition that decides anything, the LLM and the rules alike, is shown that same snapshot. Seven rules fix it, so two builders make the same list.

**(1) Who is listed.** Every listed process of the process table (§4) that has started and has not ended, one line each, sorted by `pid`. Processes of one name are not folded into a count. The ancestors are in it like any other process: the shell a job was started from, the terminal, the service manager, up to the root.

**(2) What a line holds.** `pid`, `ppid`, `name` and `cmdline`, and `nice` and `policy` where the process table carries them — the values the program sets on itself. The values the schedule has set (§7) are never shown: the same processes and the same focus make the same snapshot, whatever was answered before. Leaving the daemon's own earlier values out is a design choice; no source says an answer should or should not be given them.

**(3) The focus.** `focus` is the `pid` of the process holding the window focus, `null` when no window holds it.

**(4) What is left out.** A child started mid-run (§4) — `make`'s compilers appear in no snapshot; the threads of a process; CPU usage and run time; `ground_truth`. Nor does a line carry the process's controlling terminal, its cgroup or the path of its executable: the process table has none of them.

**(5) When a process has ended.** A listed process has ended when its last thread and the last child it started mid-run have ended. It is closed by the user, at its `t_depart`, or ends on its own, when its work is done; either way it is in no later snapshot. While a child it started mid-run still runs, a process stays listed. A listed process has not ended while a listed process below it has not (2026-12-29, §14): the processes a job is started under that have no thread of their own — `/bin/sh /usr/lib/apt/apt.systemd.daily install` above `unattended-upgrade`, the two `sudo` above `apt upgrade` — end with the job. This is design; it stands for a parent that waits for what it started. Every process's ancestors are therefore in every snapshot the process is in. In the dataset the rule moves the end of such processes alone: a job's process that has a thread and a listed process below it — the upgrade's, above the module build — waits for that process in its own program and ends after it. A listed process with no thread that is there from the file's start — a terminal, its shell, a session process the file gives no work — has not ended before its `t_depart`, or before the file's end where it has none.

**(6) The query points.** A snapshot is made, and a question asked, whenever the list or the focus changes: a listed process starts, a listed process ends — closed by the user or ended on its own, alike — or the focus moves. Everything that happens at one instant makes one snapshot. Nothing else makes one: no timer, no periodic question. Under a condition where a process's value rests on nothing that another process's end changes — the Linux default, the whole-app focus rule, the CachyOS catalogue, the combined rule and the ground truth — a question at a process's own end changes no value, and the query points are those the file fixes: a start, a close by the user, a move of the focus (2026-12-29, §14).

**(7) How the daemon knows who has ended.** When a process ends on its own is an outcome of scheduling, so the daemon cannot read it from the workload file. It reads it from the simulator: the simulator is run under the schedule written so far, and its record says which processes have ended, and when, before the next query point — one `process_end` line for each (§9; 2026-12-29, §14). The daemon and the simulator therefore take turns: ask, run, read, ask again (§11). Neither the simulator nor the schedule's form is changed by this: the simulator is run again from the start each time, which is sound because a run's record up to an instant depends only on the schedule's entries up to that instant (§7, **Causality**). Two things follow. The snapshots of one file can differ from condition to condition, since a job ends sooner under one schedule than under another; and so can the query points, in their times and in their number. The daemon and the simulator take turns under the two LLM conditions alone: the five conditions of rule 6 need no record, and the daemon writes each one's schedule whole before the simulator is run once.

## 6. Proposal — what the recognizer answers

Removed on 2027-01-01: no program writes or reads a proposal, and the earlier text is at the tag `docs-before-14.12`.

---

## 7. The schedule — what the daemon hands the simulator

**Frozen 2026-12-19 by 인지오's decision (§13, §14). It replaces the config schedule frozen 2026-09-06. Flows daemon → simulator, one file per run. The example is illustrative.**

```jsonc
{
  "workload_id": "…",
  "condition": "…",                          // who produced this schedule
  "base_slice_us": 700,                      // the run's settings: EEVDF's base slice,
  "context_switch_us": 2,                    // and the lane time one context switch costs
  "schedule": [
    { "t_us": 2450000,                       // the answer to the question of 2 s, in force 450 ms later
      "set": [ { "pid": 3100, "nice": 10 },
               { "pid": 2000, "nice": -5 } ] },

    { "t_us": 61300000,
      "set": [ { "pid": 3100, "policy": "idle" } ] }
  ]
}
```

In sentences: a schedule is a finished list of "at time T, these processes' values become these." The simulator applies each entry at its time and neither knows nor cares whether an LLM, a rule or nothing at all produced it; that ignorance is what makes the conditions comparable. The first entry above sets two processes' nice values; the second puts one process in the `idle` policy. The rules below fix what the simulator does with the file, so the daemon's builder and the simulator's read it the same way.

**The machine.** The simulator models one CPU of a Linux machine that does not group: every thread competes directly with every other, each with its own weight. On a real machine this is the setting with autogrouping off — `/proc/sys/kernel/sched_autogroup_enabled` at 0, or the `noautogroup` boot parameter — and no CPU divided by cgroup (`references.md`, `man-sched`). With autogrouping on, a nice value set on a process "has an effect only for scheduling relative to other processes executed in the same session" (`man-sched`), so a result may differ there; the paper states this as a limit. The Linux default condition is this machine with nothing set: Linux without grouping.

**The kernel.** The simulator follows Linux v7.0, the mainline tag — the kernel line of the desktop the dataset depicts (`linux-sched-fair`). Ubuntu's 7.0 kernel, which that desktop runs, changes the wake-up pick in `fair.c` (`linux-sched-fair`); those changes are read when the simulator is compared with real Linux. Which of v7.0's EEVDF mechanisms the simulator models is 인경민's to state, and one it does not model is stated as a limit.

**The run's settings.** Two fields at the top of the file, both required and neither given a default. `base_slice_us` is EEVDF's base slice, 700: v7.0's `sysctl_sched_base_slice`, 0.70 ms, whose scaling factor is 1 at one CPU (`linux-sched-fair`). `context_switch_us` is the lane time one context switch costs, charged as the simulator charges it today, 2: the 2.41 µs measured on the dataset's machine — 2.414 µs by the direct estimate from two processes passing a byte over pipes, 2.38 to 2.44 µs by lmbench's `lat_ctx`, 19 repeats on an AMD EPYC 7763 under kernel `6.17.0-1022-azure` (`meas-ci:costs:2026-10-08`) — rounded to the simulator's whole microsecond. It is the cost of the switch itself; the cache state a switch disturbs is not modelled.

**Values.** Every listed process (§4) has a nice value, an integer from -20 to 19, and a policy, `normal` or `idle` — Linux's `SCHED_IDLE`. Every thread of the process carries them. Linux itself keeps a nice value per thread (`man-getpriority`, `man-sched`); one value per process, set on every thread of it, is what the shipped tool does (`ananicy`). An application of one process cannot be divided inside; the paper states this as a limit.

**Start.** A listed process starts with the `nice` and the `policy` its record in the process table carries. A field its record does not carry it takes from its parent, as the parent stands at that instant: "A child created by fork(2) inherits its parent's nice value" (`man-getpriority`), and "Child processes inherit the scheduling policy and parameters across a fork(2)" (`man-sched`). The root, where its record carries none, has nice 0 and `normal`. The simulator does this from the process table, and holds for it the ancestors that have no thread. The schedule never carries a starting value, and no schedule opens with an entry of them.

**A child started mid-run.** At its start and at every instant after, a child started mid-run (§4) has the nice value and the policy of its nearest listed ancestor: an entry that changes the ancestor changes the children already running with it. This is design, not what Linux does of itself — there a child inherits once, at its start. It stands for a daemon that, on a real machine, sees such children and sets each.

**An entry.** At `t_us`, for each element of `set`, the named process's `nice`, its `policy`, or both become the values given. A field an element does not give is left as it is: setting the nice value leaves the policy, and under `idle` the nice value is kept and has no effect — "the process nice value has no influence for this policy" (`man-sched`). A process no element names keeps its values. An element naming a process that has ended (§5, rule 5) is ignored. An entry may return a process that put itself in `idle` to `normal`.

**The file's end.** An entry whose `t_us` is at or after the file's end, `duration_us` (§4), is ignored and writes no line; no other entry is (2026-12-31, §14). An answer that arrives after the file's end makes no entry to begin with (§8).

**Order.** Entries are sorted by `t_us` and apply in list order; where two entries of one time name the same process, the later stands. A process that starts at an entry's `t_us` has started, with its starting values (**Start**), when the entry applies: a rule's answer takes effect at the query point of the start it answers (`daemon/combined-rule.md` §1), so the entry of that instant names the process, and is not refused for it (2026-12-29, §14). The schedule of a condition that sets nothing — the Linux default — has no entry.

**Time.** `t_us` is the instant the values take effect. The daemon stamps it — the query point, plus the time the answer took — and the simulator knows nothing of questions or answers. Where a newer question went out before an older answer arrived, every answer is applied at the time it arrives, except one that arrives after the answer to a later question has been applied: that one is not applied. An answer changes only the processes of the snapshot it was asked on (2026-12-29, §14). This is design: no shipped tool read answers with a delay. Whatever is applied is written as entries of this form.

**What an inference costs.** An answer enters a run as a delay alone, the time it took. The simulated machine holds the workload's threads and nothing of the daemon, so the CPU an inference would take on the user's own machine is in no run and is not measured; of what an answer consumes the store keeps the count of its tokens alone. The reason is that every condition is compared on the same demand for the CPU. With the inference in the file an LLM condition would carry work the others do not, and a difference between two conditions would be part the values given and part that work, with nothing to tell the two apart. This is a limit: a run of an LLM condition shows what its values and its delay do, and not what they cost.

**Weights.** A `normal` thread's weight is the kernel's for its nice value, `sched_prio_to_weight` (`linux-sched-core`, read at v7.0), and the simulator uses the table as written; the daemon converts nothing:

```
 nice -20 … -16     88761   71755   56483   46273   36291
 nice -15 … -11     29154   23254   18705   14949   11916
 nice -10 …  -6      9548    7620    6100    4904    3906
 nice  -5 …  -1      3121    2501    1991    1586    1277
 nice   0 …   4      1024     820     655     526     423
 nice   5 …   9       335     272     215     172     137
 nice  10 …  14       110      87      70      56      45
 nice  15 …  19        36      29      23      18      15
```

One step of nice is a factor of about 1.25 in weight: "each unit of difference in the nice values of two processes results in a factor of 1.25 in the degree to which the scheduler favors the higher priority process" (`man-sched`). An `idle` thread has the weight 3 (`WEIGHT_IDLEPRIO`; `linux-sched-sched-h`, `linux-sched-core`) and stands in the same queue as the others. It is preempted when a `normal` thread wakes, and does not preempt one when it wakes itself: "Preempt an idle entity in favor of a non-idle entity (and don't preempt in the inverse case)", "BATCH and IDLE tasks do not preempt others" (`linux-sched-fair`, v7.0).

**Refusal.** The simulator refuses the whole file, repairing nothing and skipping nothing, where an element names a `pid` the process table does not have; names a process that has not started at the entry's time; carries a `nice` that is not an integer from -20 to 19, or a `policy` that is neither `normal` nor `idle`; or where an entry or an element is wrong in form, or `base_slice_us` or `context_switch_us` is missing. The one case ignored is an element naming a process that has ended (**An entry**), which a late answer produces of itself. Bringing an answer's value into range, and recording that it was done, is the daemon's: Linux clamps such a value silently — "Attempts to set a priority outside this range are silently clamped to the range" (`man-getpriority`) — and here it is done where it is counted.

**Causality.** A run's record up to an instant depends only on the entries whose `t_us` is at or before that instant. §5's rule 7 rests on this.

**The record.** When the simulator applies an entry it writes one line to its record (§9): `{"event":"config_applied", "t":2450000, "index":0, "ignored":[]}` — `t` the instant the entry took effect, `index` its place in `schedule`, `ignored` the `pid` of every element left out because its process had ended, empty where none was. The line carries no `algorithm` and no `provenance`. The record's first line carries `base_slice_us` and `context_switch_us`.

**No provenance.** An entry carries no provenance (2026-12-29, §14): the schedule holds what the simulator reads, and how a value came about — an answer as it came, a value brought into range, an answer that could not be read — is in the daemon's record, which names an entry by its place in `schedule`.

---

## 8. The daemon's record — what the daemon hands the harness

**Written 2026-12-29 by 인지오's decision (§13, §14; `_dev/docs/spec/jioh/task-14.10-the-daemon.md`, decision 12). It replaces the recognition log frozen 2026-09-06. Flows daemon → harness, one file per run. The schedule is what a condition decided; this is the record of how. The examples are illustrative.**

```jsonc
// a rule condition: one entry per query point the file fixes
{ "workload_id": "…", "condition": "combined_rule",
  "setting": { "front": -10, "raised": -5, "lowered": "idle" },
  "complete": true,
  "queries": [
    { "t_us": 0, "processes": 127, "focus": 2468,
      "entry": 0,                                        // its place in the schedule; null where nothing changed
      "set": [ { "pid": 635,  "clause": "origin:system-service" },
               { "pid": 1706, "clause": "name:desktop-environment" },
               { "pid": 2468, "clause": "focus" } ] },
    { "t_us": 60000000, "processes": 128, "focus": 2472, "entry": null, "set": [] } ] }

// an LLM condition: one entry per question asked
{ "workload_id": "…", "condition": "llm_nice",
  "setting": { "model": "…", "effort": "medium", "sample": 0, "latency_us": "measured" },
  "complete": false,                                     // the loop of §5's rule 7 is not over
  "queries": [
    { "t_us": 60000000, "processes": 128, "focus": 2472,
      "key": "9f2c…",                                    // the answer's key in the store of answers
      "stop_reason": "end_turn",
      "took_us": 2517000,                                // the time the answer took, measured at the call
      "delay_us": 2517000,                               // the delay it was given: the same, or the one given in its place
      "arrives_us": 62517000,
      "entry": 1,
      "faults": [ { "pid": 2492, "fault": "brought into range", "from": -25, "to": -20 } ] },
    { "t_us": 64550000, "processes": 128, "focus": 2468, "key": "41aa…", "stop_reason": "end_turn",
      "took_us": 2204000, "delay_us": 2204000, "arrives_us": 66754000,
      "entry": null, "why": "the answer changed no value", "faults": [] } ] }
```

In sentences: the record holds what happened at each query point and nothing that can be made again. `setting` is the condition's setting — a rule's knobs; for the catalogue nothing, its directory being left out; an LLM condition's model, effort, the number of the asking, and the delay its answers were given, `measured` or a number of microseconds. `complete` says whether the schedule beside it is whole: always true under the five conditions written in one step, and under an LLM condition true only at the last step of the loop (§11). Each entry of `queries` carries the query point's time, the number of listed processes and the focus of its snapshot, and `entry`, the place in `schedule` of the entry it made, or `null`.

**No snapshot, no prompt, no answer.** A snapshot is made again from the workload file and the trace by §5's rules. What an LLM was sent, the answer as it came and its one-line reading are in the store of answers, one JSON line per answer under `key`; the record names the line and repeats none of it. The schedule carries no provenance (§7): the record is where a value's history is.

**A rule condition** — `focus_rule`, `catalogue`, `combined_rule`, `ground_truth` — lists in `set`, for each element of the entry it wrote, the process and what decided it: the clause of `daemon/combined-rule.md`, the catalogue's rule and its type (`<rule>:<type>`), or the label. The clauses are `origin:interactive-shell`, `origin:system-service`, `focus`, `none`, and `name:` with what of the name list matched: a profile, as in `name:desktop-environment`, with `:parent` or `:ancestor` after it where the match is on one of those, or an addition, `name:added:<name>`, with the words it asks for. `linux_default` asks nothing and has no query.

**An LLM condition** — `llm_nice`, `llm_two_answers` — carries the store's `key`, the call's `stop_reason`, the three times, and `faults`: one element for each thing the check did to the answer — a nice value brought into range, with `from` and `to`; an element left out because its value is not an integer or its `pid` is not in the snapshot the question was asked on; a `pid` named twice, the later standing. Where the query made no entry, `why` says so: the answer could not be read, in which case `faults` holds why; the answer changed no value; the answer to a later question had been applied (§7, **Time**); the answer arrived after the file's end; or, in the record of a step before the last, the step ended before the answer arrived. An answer that names no process is no fault.

**What the harness reads from it:** how many questions a condition asked and when; how long the answers took; how many answers could not be read, and how many values were brought into range or left out. By the `key` of each query it finds the answer in the store and reads it against the labels (`harness/metrics.md` §8). The count of elements that fell on an ended process is in the trace's `config_applied` lines (§7); under the five conditions written in one step it has no meaning, an element for an ended process being the ordinary case there (§5, rule 6).

---

## 9. Trace — what happened, written down

**Frozen 2026-08-28; changed 2026-10-31, 2026-12-19, 2026-12-29 and 2026-12-31 (§14). Flows simulator → harness: a log of everything that happened, from which the harness computes every measure after the run; the simulator itself computes no statistics. The daemon reads its `process_end` lines under the two LLM conditions.**

The format is **JSONL** — one JSON object per line, lines ordered by `t`, ties resolved by the simulator's deterministic tie-break rule. All times integer microseconds. Traces may be gzipped on disk (`*.trace.jsonl.gz`); the harness streams either. Same workload file + same schedule ⇒ byte-identical trace — this doubles as the reproducibility test and the golden-trace regression net.

The first line is a header identifying the run:

```jsonc
{"event":"meta", "workload_id":"code--train-editor--alone", "condition":"combined_rule",
 "sim":"simulator@<version-or-commit>", "schedule_entries":2,
 "base_slice_us":700, "context_switch_us":2}          // the run's settings (§7, The record)
```

Then **nine runtime event types**, and nothing else the harness and the daemon read (the lines below are illustrative, drawn from several runs):

```jsonc
// task lifecycle — arrivals included even though file tasks' arrivals are in the
// input, because spawned children's start times are EMERGENT and belong here:
{"event":"task_arrive", "t":60000000, "task":"build-terminal",       "source":"file"}
{"event":"task_arrive", "t":60000608, "task":"build-terminal.j1.sh", "source":"spawn", "parent":"build-terminal"}
{"event":"task_end",    "t":60500512, "task":"build-terminal.j1.sh", "reason":"exit"}      // or "depart"
//   (§4, Example B: make's first FORK follows its 608 µs RUN; job 1's six members run one after
//    another, 499,904 µs of CPU, so its sh ends no earlier than 60,500,512)

// a listed process (§4) that has ended, whatever ended it (2026-12-29, §14) — the one line the daemon reads:
{"event":"process_end", "t":93412700, "pid":3100}

// readiness — the moment a task becomes runnable, with why:
{"event":"ready", "t":10000, "task":"editor", "cause":"wake"}
//   cause ∈ arrive | wake | sleep_end | timer_tick | fork_slot

// lane occupancy — who held the CPU, from when to when, and why it ended:
{"event":"run_start", "t":20000, "task":"editor"}
{"event":"run_end",   "t":23000, "task":"editor", "reason":"block", "blocked_on":"wait"}
//   reason ∈ block | preempt | exit | depart;  blocked_on ∈ wait | sleep | timer | fork_slot

// one line per job of a TIMER task:
{"event":"deadline", "t":15625, "task":"player", "due":16667, "met":true, "slack_us":1042}

// each entry of the schedule taking effect (§7, The record):
{"event":"config_applied", "t":61300000, "index":1, "ignored":[]}

// a timer wake dropped, at its own time: it came while its task already held one on that timer channel
// (2026-10-31, §14); the WAIT and RUN compiled for it pass later with no line
{"event":"wake_drop", "t":1250000, "task":"chrome-tabs.1", "channel":"timer:chrome-tabs.1"}
```

Why `ready` is its own event. For interactive work what is measured is the response to each stimulus, from its wake in the workload file to the start of its service, and the harness cannot work that start out from the workload file. A keystroke that comes while its thread is busy completes its WAIT later than the wake's own time. In an application whose keystrokes pass through several threads the service is another thread's than the one the wake names, after the hops between them. Each of these is an outcome of scheduling. The `ready` line gives the instant a thread became runnable and why, so the harness never works out again what the simulator decided. For the same reason the `task_arrive` of a spawned child is in the trace: when it is forked is an outcome.

How every measure maps (2026-12-31, §14; the definitions are `harness/metrics.md` §4's):

| Measure | Computed from |
|---|---|
| The response to a keystroke | the service start of the input-serving thread's k-th `ready(cause=wake)` line on its own input channel (its `run_start`, or the line inside an occupancy) − the k-th keystroke's wake time in the workload file |
| The response to an application's other outside events | the same on its `app:` channel: the k-th `ready(cause=wake)` line of the thread that waits on its own `app:` channel, against the application's k-th `app:` wake in time order |
| A late cycle — a video frame, an audio cycle | the thread's k-th cycle starts at its k-th `cycle:` wake in the workload file and is due at the (k+1)-th; it completes when the thread reaches its (k+1)-th `cycle:` WAIT, at its `run_end(reason=block, blocked_on=wait)` there or at the `ready` line where the wake was already held |
| A job's time to finish | the `process_end` line of the job's first process − that process's `t_arrive` |
| The elements that fell on an ended process | the `ignored` of the `config_applied` lines |

**A process's end** (2026-12-29, §14). The simulator writes one `process_end` line for each listed process that ends, at the instant it has ended by §5's rule 5: the latest of the end of its last thread, of the last child it started mid-run and of the last listed process below it; or its `t_depart`, where the user closes it. A process with no thread that is there from the file's start has no line before its `t_depart`. A process that lasts to the file's end has no line. The line follows the `task_end` that brought it about, and where several processes end at one instant a process's line comes before its parent's. A `task_end` names a thread or a child by its string id; whether a process has ended is an outcome only the simulator holds — it has the process table and each thread's `process` for the values — so it is written here, and the daemon works out nothing from `task_end` lines. The daemon reads no other line of the trace.

Two rules complete the contract.

**The set of events is closed.** The ten event types above, the header with them, are what is read. Anything the simulator writes for its own debugging goes under an event name that begins with `x_` (`{"event":"x_…", …}`), and the harness passes over every such line.

**The `deadline` line is a TIMER task's, one per job.** Job k starts when tick k is consumed, is due at tick k + period, and completes when the task next reaches its TIMER. A TIMER reached after ticks have passed consumes the latest and skips the others, each a job that missed, with a line of its own whose `met` is false. No measure of `harness/metrics.md` reads the line, and no file of the rule holds a TIMER (§4).

---

## 10. Driver table — what the mapper looks up

Removed on 2027-01-01: no program writes or reads a driver table, and the earlier text is at the tag `docs-before-14.12`.

---

## 11. Invocation — how the runner calls the daemon and the simulator

**Written 2026-12-29 by 인지오's decision (§13, §14; `_dev/docs/spec/jioh/task-14.10-the-daemon.md`, decisions 1 and 16). It replaces the invocation frozen 2026-09-11, whose six rules of mechanics stand (below). Not a file: the command line each program is started with.**

```sh
# a condition written in one step: the daemon once, the simulator once
<daemon command> --workload     /abs/…/code--build-editor--alone.workload.json \
                 --condition    combined_rule --front -10 --raised -5 --lowered idle \
                 --out-schedule /abs/runs/…/schedule.json \
                 --out-record   /abs/runs/…/record.json

<simulator command> --workload  /abs/…/code--build-editor--alone.workload.json \
                    --schedule  /abs/runs/…/schedule.json \
                    --out-trace /abs/runs/…/trace.jsonl.gz

# an LLM condition: the two take turns. The first step is given no schedule and no trace
<daemon command> --workload /abs/….workload.json --condition llm_nice \
                 --responses /abs/…/answers.jsonl --model <id> --effort medium --sample 0 \
                 --out-schedule /abs/runs/…/step-0/schedule.json --out-record /abs/runs/…/step-0/record.json
<simulator command> --workload … --schedule /abs/runs/…/step-0/schedule.json --out-trace /abs/runs/…/step-0/trace.jsonl.gz
# every later step is given the schedule the step before wrote and the trace of the run under it
<daemon command> --workload /abs/….workload.json --condition llm_nice \
                 --responses /abs/…/answers.jsonl --model <id> --effort medium --sample 0 \
                 --schedule-in /abs/runs/…/step-0/schedule.json --trace /abs/runs/…/step-0/trace.jsonl.gz \
                 --out-schedule /abs/runs/…/step-1/schedule.json --out-record /abs/runs/…/step-1/record.json
# … until a record says "complete": true; the schedule of that step equals the one it was given,
#   and the trace it was given is the run's trace
```

In sentences: a **run** is one workload file under one condition at one setting. The daemon takes the canonical workload file, the condition and the condition's setting, and writes the schedule (§7) and its record (§8). The simulator takes the workload file and the schedule and writes the trace (§9). Nothing crosses between the runner and a program but the command line, the files it names and the exit code; neither program starts the other.

**The conditions and their settings.** A setting is given by named options; one a condition does not take is refused, one it takes is required, none has a default.

| `--condition` | Its options |
|---|---|
| `linux_default` | none |
| `focus_rule` | `--front`, one of -5, -10, -15, -20 |
| `catalogue` | `--catalogue`, the directory of the CachyOS catalogue at its pinned commit |
| `combined_rule` | `--front` and `--raised`, each one of 0, -5, -10, -15, -20; `--lowered`, one of 0, 5, 10, 15, 19, `idle` |
| `ground_truth` | none |
| `llm_nice`, `llm_two_answers` | `--responses`, the store of answers; `--model`; `--effort`; `--sample`, the number of the asking; and, optional, `--latency-us`, a delay every answer is given in place of the time it took, and `--offline`, which refuses a question the store does not hold |

**One step, or a loop.** The five conditions above the last row are written whole in one invocation, with no trace (§5, rule 6). Under the two LLM conditions one invocation is one step (§5, rule 7). A step works the file from its start: the store gives back every answer already asked, so the entries of the schedule it was given come out again, and a step whose entries differ from them refuses — the schedule was written under another store, model or option. The trace holds for the instants before the first entry a step adds (§7, **Causality**), so a step adds one entry and ends; the runner runs the simulator under the longer schedule and starts the next. A step that adds no entry has asked at every query point to the file's end: its record says `complete`. The first step has no trace and knows nothing of who has ended; it asks the question at the file's start, and applies its answer only where the answer arrives at once. `--schedule-in` and `--trace` are given together or not at all.

**The store of answers** is the daemon's own file, JSON lines, appended to. Its key is the SHA-256 of what was asked — the model, the effort, the condition, the wording, the form of the answer, the snapshot as it is sent — and the number of the asking, so one question asked twice is two lines. A stored answer is read back with the time it took: a step asks again nothing a step before it asked, the same snapshot met again in a file or in another file is the same question, and a run from the store alone needs no network.

**The mechanics** are those frozen on 2026-09-11. **Paths:** the runner passes absolute paths and creates the output directory beforehand; a program writes exactly the declared output files — and the daemon, under an LLM condition, its store — so its working directory never matters; a trace is written gzipped exactly when its output path ends in `.gz`, and the daemon reads one so named as gzip. **Exit code:** 0 means every declared output was written; any other code is failure, and the runner treats the run's outputs as absent whatever is on disk. An answer that does not come — the network, a rate limit, a server's fault — is a failure of the step, which is run again; an answer that cannot be read is not (§8). **Streams:** standard output is ignored; standard error is captured to a log file beside the outputs, for humans, and never parsed. **Determinism:** the same argument line over the same input files, the store among them, produces byte-identical declared outputs; an LLM condition's first asking of a question is the one thing not made again, and it is kept. **Identity:** the contract carries no version channel; the runner's configuration names each command with a version string and hashes that into its cache key. **Command prefix:** the runner appends the flags above to a configured command, and whatever that prefix carries is the program's own business.

---

## 12. Terms used in this document

| Term | Meaning here |
|---|---|
| **contract** | a data format two components agree on, so each side can be built and tested alone |
| **frozen** | fixed by decision; a change takes what §13 states. Where a program reads the format, real files conform and a schema, a lint or the reader holds them to it |
| **schema** | a machine-checkable description of a format, such as `workload.schema.json` |
| **view** | the part of the workload file one program may see, which its own loader takes from the canonical file: the run file, the simulator's, and the visible projection, the daemon's (§4) |
| **binding** | a timeline naming the archetype a task behaves by and giving the values its `binding_params` ask for, such as `total_work` |
| **session** | the processes of the desktop with nothing opened, 103 of them, listed in every file (§4) |
| **listed process** | a process whose start is fixed in the workload file, with a record in the process table and a `pid`: the session's processes, an application's processes, a job's first process, and every ancestor of any of these up to the root (§4) |
| **child started mid-run** | a process whose start is an outcome of scheduling: a spawn table's entry, or a process the program's progress starts. It has no `pid`, is in no snapshot and no schedule, and follows its nearest listed ancestor (§4, §7) |
| **label** | what a job's record in `ground_truth` says of it: `waited for` or `can be put off` (§4) |
| **focus holder** | the process holding the window focus, by `pid`; `null` when no window does (§5, rule 3) |
| **query point** | an instant at which the list or the focus changes — a listed process starts, a listed process ends, or the focus moves — and a question is asked (§5, rule 6) |
| **snapshot** | what the LLM and the rules are shown at one query point: the listed processes running then, one line each, and the focus holder (§5) |
| **pinned / emergent** | times fixed in the workload file (arrivals, wakes, closes by the user) against times that are an outcome of scheduling (the end of a job, the start of a spawned child) |
| **the file's end** | `duration_us`, the file's length, where a run ends (§4) |
| **condition** | what decides the values of a run, one of seven: the Linux default (`linux_default`), the whole-app focus rule (`focus_rule`), the CachyOS catalogue (`catalogue`), the combined rule (`combined_rule`), the ground truth (`ground_truth`), and the two LLM conditions, in which the LLM gives nice values (`llm_nice`) or names the processes that can give way (`llm_two_answers`) |
| **setting** | the options of a condition (§11): a rule's knobs, or an LLM condition's model, effort, number of the asking and delay |
| **run** | one workload file under one condition at one setting (§11) |
| **schedule, entry, element** | the daemon's output for the simulator (§7): a list of entries, each a time and a `set`, whose elements each give one process a nice value, a policy or both |
| **step** | one invocation of the daemon under an LLM condition, which adds at most one entry to the schedule (§11) |
| **the daemon's record** | what the daemon did at each query point of a run (§8) |
| **store of answers** | the daemon's file of every answer an LLM gave, under the hash of what was asked (§11) |
| **closed set** | a fixed list of allowed values — ops, event types, policies, labels; anything outside it is refused |
| **provenance** | the recorded origin of a file: a workload file's `meta` block (§4) |
| **JSONL** | "JSON Lines": a file in which each line is one JSON object |

## 13. The freeze rule

A change to a frozen contract is decided by 인지오, entered in the changelog (§14) with its date and its spec, and 인경민 is told by a memo. What the simulator models inside is 인경민's to state.

Every contract of this document is frozen. A sentence that turns out wrong, or that reads two ways, is put to 인지오 and corrected by the same rule; no program departs from a contract quietly.

---

## 14. Changelog

Every change to a frozen contract lands here, dated, with the sub-task that made it.

- **2027-01-01 — the document after the change of direction (jioh 14.12).** Decided by 인지오 (`_dev/docs/spec/jioh/task-14.12-the-docs.md`, decisions 14, 17 and 18). The freeze rule (§13) is the one practised since 2026-12-19: a change is decided by 인지오, entered here with its date and its spec, and 인경민 told by a memo, where the earlier rule asked every owner's agreement; what the simulator models inside is 인경민's to state. The proposal (§6) and the driver table (§10) are removed, their numbers and titles kept, and no section's number moves; the earlier text is at the tag `docs-before-14.12`. §1 and §12 are written again. No other contract changes in form or in meaning. Written to what the code does: the visible projection (§4), the process table with the `focus` intervals, in force since 2026-12-19, and the file's length, which the daemon reads since 2026-12-31 (`c1ff45d6`) and no entry named for this view; the ops and the channels the compiler writes, entered here on 2026-10-31, 2026-11-29 and 2026-11-30 and not stated in §4; the two cases of a job's first processes entered on 2026-12-27 and 2026-12-31; Tracker's miner and `snapd` starting with the job they are the first process of; the names of the clauses in the daemon's record (§8); what the `deadline` line means, kept in §9 since `harness/metrics.md` no longer defines it. Stated as limits: what the process table does not hold true of a real desktop (§4), and that the CPU an inference would take is in no run and not measured (§7). The examples of §2, §4 and §9 are of the dataset as it stands. Of the entry of 2026-12-19 on the pivot's contracts, the three things not known when it was written were closed on 2026-12-20 (`_dev/docs/spec/jioh/task-14.5-to-14.8-the-datasets-material.md`, decision 20).
- **2026-12-31 — the file's end, the index of the files, and the trace's measures (jioh 14.11).** Decided by 인지오 (`_dev/docs/spec/jioh/task-14.11-the-harness.md`, decisions 8, 18 and 21), the trace's and the run file's contracts being 인지오's to decide (`_dev/docs/spec/jioh/task-14.2-the-contracts.md`, decision 19 as amended); 인경민 told by `memos/2026-12-31-the-files-end.md`. Contract 3a (run file): it carries `duration_us`, the workload's `meta.duration_us`, and the file ends there for the daemon, the simulator and the harness — a run covers `[0, duration_us]`, and the largest pinned time, which the simulator and the harness took until now, is no longer the end (§4). Contract 6 (schedule): an entry at or after the file's end is ignored and writes no line (§7). Contract 8 (trace): the table of what is computed from it is the measures of `harness/metrics.md`, written again the same day — the response to a keystroke and to an application's other outside events, a late cycle, a job's time by its `process_end` line; the header's example carries the run's two settings (§9). The dataset: `dataset/build.index.json` says what each file holds — its situation, level and shape, the application in front, its jobs and their tasks — written from the composer by `dataset/tools/index.py` and held to it by `make check`; no workload file changes for it. The same day, contract 4 (process table), a fault corrected: in the 432 files that hold an upgrade typed in an editor's built-in terminal and the module build it starts, the processes between the two carried the editor's close as their `t_depart`, so the upgrade's process ended at the file's end; they carry none now, as the same job's typed in a terminal application did (`dataset/tools/wlc/process_table.py`), and the manifest is made again.
- **2026-12-30 — the `sudo` of a typed upgrade starts with the upgrade (jioh 14.10).** Decided by 인지오. Contract 4 (process table): of a start typed in a terminal or an editor's built-in terminal, the terminal's host and its shell are open from the file's start, and the processes past the shell — the two `sudo` of `sudo apt upgrade` — start with the job and have no close of their own, as a mechanism's processes do. Before, the compiler listed them from the file's start, 68 to 141 seconds before `apt upgrade` in the files built and read, and to the file's end. What showed it: the snapshots written for the LLM conditions. The 932 files with an upgrade typed in a terminal and the 864 with one typed in an editor's terminal change, by the start of two processes and the `pid`s after them; the manifest is made again. *(Noted 2027-01-01: the change is commit `9634a793`, of 2026-12-31; sub-task 14.10's spec does not record the decision.)*
- **2026-12-29 — a listed process's end in the trace, a wrapper's end, and what the daemon's sub-task settled of the schedule (jioh 14.10).** Decided by 인지오 (`_dev/docs/spec/jioh/task-14.10-the-daemon.md`, decisions 4, 6, 7 as amended, 12, 14 and 16), the record's form 인지오's to decide (`_dev/docs/spec/jioh/task-14.2-the-contracts.md`, decision 19 as amended); 인경민 told by the memo `memos/2026-12-29-the-line-for-an-ended-process.md`. The trace (§9): a ninth runtime event, `{"event":"process_end", "t":…, "pid":…}`, one line for each listed process that ends, at the instant it has ended, after the `task_end` that brought it about and a process before its parent; the daemon reads this line and no other. The process list (§5): rule 5 gains that a listed process has not ended while a listed process below it has not — a parent waits for what it started, a wrapping shell with no thread of its own among them — design, by which a process's ancestors are in every snapshot it is in; rule 6 states that under the Linux default, the whole-app focus rule, the CachyOS catalogue, the combined rule and the ground truth the query points are those the file fixes; rule 7 names the line, and states that the daemon and the simulator take turns under the two LLM conditions alone. The schedule (§7): where a newer question went out before an older answer arrived, every answer is applied as it arrives but one that arrives after a later question's answer was applied, and an answer changes only the processes of its own snapshot — design; an entry carries no provenance; a process that starts at an entry's `t_us` has started, with its starting values, when the entry applies. The workload (§4): the ground-truth condition, and no other, reads `ground_truth`. The schedule's form, the process table and every existing line of the trace are unchanged. The daemon's record (§8) replaces the recognition log: per query point what happened and nothing that can be made again — no snapshot, no prompt, no answer, the store of answers named by key — with the clause that decided each element under a rule condition, and the times and the faults of each answer under an LLM condition (decision 12). The invocation (§11) is written anew: a run is one file under one condition at one setting; the five conditions that need no trace in one invocation, an LLM condition as a loop of steps the runner drives, a step given the schedule before it and the trace of the run under it and adding one entry (decisions 1 and 16); the six rules of mechanics of 2026-09-11 stand.
- **2026-12-27 — the files composed by one rule, and three timeline fields (jioh 14.9).** Decided by 인지오 (`_dev/docs/spec/jioh/task-14.9-the-eleven-shapes.md`). Contract 3 (timeline): the rule of `dataset/shapes.yaml` and `dataset/lists.yaml` writes every timeline, none is committed, and the variant recipes and an input window's `slice_of` are gone; new are a job's `after`, an editor's `prints` and a focus interval's `window_of` (§3). Contract 4 (workload): no field, no op and no channel is new. A file's name and place are new — `shapes-single/<situation>--<level>.workload.json` — and no file is kept: the manifest pins 5,618, together 1.86 TB, and one is written when it is asked for. Two typed jobs in one terminal application have a shell each under its one process, as the desktop record of two shows; a job started from its program's own window (Déjà Dup's "Back Up Now") has that process from the file's start; the two parts of one start hand off by `WAKE` and `WAIT` on `event:` channels of theirs.
- **2026-12-27 — the library from 25 entries to 32 (jioh 14.8).** Entered 2027-01-01, the change having been left out at its time. Decided by 인지오 (`_dev/docs/spec/jioh/task-14.5-to-14.8-the-datasets-material.md`, decision 21 and the closing of its open item on which candidates are measured, for the jobs; `_dev/research/jioh/task-14.5-to-14.8-the-datasets-material/README.md`, "The typed jobs", 2026-12-20, for VS Code while a build prints). The archetype (§2): no field is new. Seven entries are — the jobs whose run starts another way, `package-upgrade-typed`, `module-build-orchestrator-typed`, `module-compiler-child-typed` and `incremental-backup-button`; the jobs a timer or snapd starts, `package-lists-update` and `snap-refresh`; and `code-editor-build-output`, VS Code while a build prints in its built-in terminal. `incremental-backup-button`, `snap-refresh` and `code-editor-build-output` replay their recorded threads, the first two with `blocks: recorded-time`. The process table (§4): where the editor's entry replays the host of its built-in terminal, a job typed there hangs under that process, and the table holds no second host (`dataset/desktop-map.yaml`, `terminal`; `dataset/tools/wlc/process_table.py`).
- **2026-12-20 — the process table filled, a listed process's definition amended, and each job's label written by the compiler (jioh 14.7).** Decided by 인지오 (`_dev/docs/spec/jioh/task-14.5-to-14.8-the-datasets-material.md`, decisions 2, 3, 5, 8 and 15–19; the start of each typed job in the files that stay chosen with 인지오, 2026-12-20: the editor's built-in terminal where VS Code is open, a terminal application elsewhere); 인경민 told by the memo `memos/2026-12-20-the-process-table-filled.md`. Contract 4 (workload): every file carries five keys; `processes` is the process table, filled from the record of the depicted desktop (`dataset/desktop.yaml`), the lists (`dataset/lists.yaml`) and the measured processes, by the rules of §4's "Where the values come from"; a listed process is now also each process of the desktop's session with nothing opened, 103 under the record's own `pid`; every `arrive` names its process by `pid`; the `focus` intervals name a `pid`; `declared_class` is gone from every task record and every spawn-table entry, and the old `processes` entries with it; `ground_truth` is one record per job — its first process's `pid`, its entry, its label `waited for` or `can be put off` — the segments of `mode` and attributes gone; `meta.duration_us` the file's length. Contract 3 (timeline): `meta.duration` the file's length; `entry` on every task but a session process's, its entry of the lists; no `segments` track, and the recipes' `patch-segment` and `set-segments` ops gone. Contract 2 (archetype): `declared_class` gone; `game-task-chain`, `game-client`, `game-download`, `game-download-idle` and `cpu-batch`'s `chrome` spoof binding removed with the chain constructor (spec decisions 12, 13; 14.6). The core set is 39 files: those with the game or Steam, `c6-spoof`, and `c5-t4`, `c5-t5` and `c6-alias`, which bind mpv under another name, removed. The sensitivity variants, the generated layer, the tuning set and the coverage grid removed (spec decision 16); the dataset the RQ0 runs name is built again from the tag `dataset-before-14.7`. The simulator, the daemon and the harness read the old form until 인경민's EEVDF, sub-task 14.10 and sub-task 14.11 read this one.
- **2026-12-19 — the run's settings, the line for an applied entry, and the kernel followed (jioh 14.2).** Decided by 인지오 (`_dev/docs/spec/jioh/task-14.2-the-contracts.md`, decisions 21–23), frozen with the three contracts of this date; 인경민 told by the memo `memos/2026-12-19-the-pivots-contracts.md`. The schedule (§7): `base_slice_us` and `context_switch_us` at the top of the file, both required, a file without either refused — 700, v7.0's base slice at one CPU (`linux-sched-fair`), and 2, the 2.41 µs measured on the dataset's machine rounded to a whole microsecond (`meas-ci:costs:2026-10-08`), in place of the 5 µs assumed on branch `exp/cfs-weights`. The trace (§9): the `config_applied` line carries `t`, `index` and `ignored`, the `pid` of each element left out because its process had ended, and no `algorithm` or `provenance`; the first line carries the two settings. The kernel: the simulator follows mainline Linux v7.0; Ubuntu's changes to the wake-up pick are read when the simulator is compared with real Linux (jioh 14.14). 인경민's to state is which of v7.0's EEVDF mechanisms the simulator models, an unmodelled one a stated limit.
- **2026-12-19 — the pivot's contracts: the process table, the process list and the schedule of nice values (jioh 14.2).** Decided by 인지오 (`_dev/docs/spec/jioh/task-14.2-the-contracts.md`, decisions 1–20), the machine the simulator models with 인경민 (decision 14; 2026-12-19, verbally). Frozen on 2026-12-19 by 인지오's decision (§13); 인경민 told by the memo `memos/2026-12-19-the-pivots-contracts.md`. The workload (§4): every file carries `processes`, one record per listed process — `pid`, an integer unique within the file and the one id the snapshots, the schedule, the `focus` intervals and a thread's `process` use; `ppid`, every listed process's parent in the table up to the root, the shell, the terminal and the service manager present as processes of their own; `name` and `cmdline`; `nice` and `policy` where the program sets them on itself, in place of `declared_class`; `t_arrive`, and `t_depart` where the user closes it. A listed process may have no thread. A child started mid-run — a spawn table's entry, a process the program's progress starts — has no `pid` and no line anywhere. The run file carries the table; the daemon's view is the table with the `focus` intervals. Telemetry (§5) gives way to the process list: one line per listed process that has started and not ended, with its `pid`, `ppid`, `name`, `cmdline` and the `nice` and `policy` its program sets on itself, never the values the schedule set (a design choice); `focus` a `pid`; no fold by name, no count, no second shape without the focus. A process has ended when its last thread and the last child it started mid-run have ended, and is in no later snapshot whether the user closed it or it ended on its own. A query point is any change of the list or of the focus. The daemon reads who has ended from the simulator's record of a run under the schedule written so far, so the daemon and the simulator take turns; the simulator and the schedule's form are as they would be without it. The config schedule (§7) gives way to the schedule: entries of `t_us` and `set`, each element a `pid` with a `nice`, a `policy` or both; an entry changes only what it names, an element naming an ended process is ignored, `t_us` is the instant the values take effect; no algorithm, no parameters per entry, no boot entry, no drain. What the simulator does with it: Linux without grouping — autogrouping off, no CPU divided by cgroup (`man-sched`); a process's values on every thread of it (`ananicy`); a listed process starting with its own values or its parent's (`man-getpriority`, `man-sched`); a child started mid-run following its nearest listed ancestor at its start and after (design); the kernel's `sched_prio_to_weight` for a nice value (`linux-sched-core`); `idle` as Linux's `SCHED_IDLE`, the weight 3, preempted by a waking `normal` thread and preempting none (`linux-sched-sched-h`, `linux-sched-fair`), in place of the strict band; the whole file refused on anything else a correct daemon cannot write; a run's record up to an instant depending only on the entries up to it. Not written here: the process table's values (jioh 14.5 to 14.7); the wording the LLM is sent, the form of its answer, which answer is applied when a newer question went out first, the daemon's record and whether an entry carries a provenance (jioh 14.10); the runner that drives the turns (jioh 14.11). Not known when written: whether any program's threads carry different values, the recorded tables (`classes.tsv`) not read — if one does, the value per process is decided again; whether any child started mid-run sets a value on itself; whether any file has a process that ends while children it started mid-run still run. §1, §6, §8, §10 and §11 are not changed and are no longer in step with these three; they are rewritten in jioh 14.12.
- **2026-12-11 — the condition `oracle_attribute_flipped` (jioh 13.5).** Decided by 인지오 (`_dev/docs/spec/jioh/task-13.5-the-third-rq0-gate-spec.md`, decisions 7 and 16), in force as written. A condition beside `oracle`, the third RQ0 gate's compared arm (`harness/experiments/rq0-third-gate.yaml`): at every query point the ground-truth segment covering it gives the mode, and `background_wanted` is negated; one run per file, no seed, `proposal.system` filled as every condition fills it and `source` the segment it read, as `oracle`'s (§8); where the ground truth carries no `background_wanted` it proposes nothing and the entry falls back, as `oracle`'s does. It reads `system` only and receives the row's default entry (§10). §12's condition row names it; §10, §12 and the contract index's driver table row state that the calibrated table ran the second RQ0 gate and, tuned again on the rebuilt tuning set, runs the third and every reported result. The daemon (`daemon/daemon.py`, `daemon@5db07b22fe7e`) and the harness's mock daemon implement it, byte-identical on the 51 core files (`harness/CHANGELOG.md`, 2026-12-11).
- **2026-12-07 — the archetype library v0.3: an entry that replays its recorded threads, `threads` (jioh 13.3).** Decided by 인지오 (`_dev/docs/spec/jioh/task-13.3-the-correction-and-the-bless.md`, decisions 4–10, 16, 18 and 26; the sub-task's changelog, `_dev/research/jioh/task-13.3-the-correction/changelog.md`, D1–D45). In force since 인경민 and 박이안 signed off in person (2026-12-08; decision 20; §13). Contract 2 (archetype) moves from v0.2 to v0.3. The 18 entries that replay their recorded threads — the interactive, playback and desktop applications, GNOME Shell, and the batch jobs of HandBrake, 7-Zip, Déjà Dup, SteamCMD (`game-download` and `game-download-idle`) and `cpu-batch`'s `kdenlive_render` binding — carry `params.threads`, naming their streams in the registry and the threads the compiler marks (§2); their pattern and their other params stay as stated statistics of the pooled repeats and are not compiled (decision 16), and each such entry's scope and notes state its correction and the audit verdict it answers (`dataset/tools/meas/corrected.py`). A sensitivity variant's library copy carries `threads.scale`, and a carried value on a replayed entry names the threads it scales, `threads` in `dataset/variants.yaml` (`dataset/tools/wlc/variants.py`). The library's header states both rules. The bless of 2026-12-07 rebuilt every set on it (`docs/rq0-run-record.md`).
- **2026-12-06 — a replayed task's other process names in a familiarity-ladder file: `process_names` (jioh 13.3).** Decided by 인지오 (`_dev/docs/spec/jioh/task-13.3-the-correction-and-the-bless.md`, decision 24; the sub-task's changelog, `_dev/research/jioh/task-13.3-the-correction/changelog.md`, D43). In force since 인경민 and 박이안 signed off in person (2026-12-08; decision 20; §13). Contract 3 (timeline): a task may carry `process_names`, a map from the names its processes carry — a replayed task's recorded processes, a build's spawned members — to the names they show, no two names to one shown name (the timeline loader, `dataset/tools/wlc/timeline.py`). The generator writes it on a familiarity-ladder file's renamed tasks: a name the timeline sets takes the cell's substitute where the cell renames it, any other name the application's own at the cell's tier (`dataset/tools/gen/cells.py`, `dataset/tools/generate.py`); the generated set's manifest lists them under each file's `renamed_processes`. wlc shows each process and each spawned member under its mapped name, a replayed process's threads recorded under its comm with it, and where the timeline names a replayed task otherwise than its record, every process bearing the focus process's recorded name under the task's name (`dataset/tools/wlc/compiler.py`). Contract 4 (workload): unchanged in form; the names in `processes` are the shown ones. The familiarity ladder's two generated tier-3 files are retired: tier 3 is the C1 files that show a program's own opaque name as they stand, render's and backup's among them (`dataset/grids.yaml`).
- **2026-12-05 — a process that starts partway through a file: an entry from a scripted action, a child from the program's progress (jioh 13.3).** Decided by 인지오 (`_dev/docs/spec/jioh/task-13.3-the-correction-and-the-bless.md`, decisions 22 and 23; the sub-task's changelog, `_dev/research/jioh/task-13.3-the-correction/changelog.md`, D41). In force since 인경민 and 박이안 signed off in person (2026-12-08; decision 20; §13). Contract 4 (workload): a `processes` entry is an entry or a child. An entry carries pinned times: an application's lasting process — one its steady state's snapshots list (`dataset/thread-streams.yaml`'s `lasting`) — the application's arrival and departure, as before; a process an operation starts, the operation's start and no departure, one entry for each recorded process the file's operations run; a batch job's root, the job's arrival. A child — a launch's process that does not last, a batch job's process after its root — carries `parent`, the id of the entry it is counted under (the application's focus process, the job's root), and no times (`dataset/schema/workload.schema.json`; the compiler, `dataset/tools/wlc/threads.py`; the canonical lints). A replayed application none of whose threads runs in its draws compiles to no task, its processes listed and its focus on the process input reaches as before. Contract 4b (visible projection): one entry per process entry; each child folded by name and class into its parent's `children` with a count, as a spawn table's are (`daemon/daemon.py`, the harness's mock daemon). Contract 5 (telemetry): unchanged in form; a child enters with its parent and never leaves, an operation's process enters at the operation's start and never leaves (rule 1, a count change, is a set change).
- **2026-12-05 — the game chain's fan and join (jioh 13.3).** Decided by 인지오 (`_dev/docs/spec/jioh/task-13.3-the-correction-and-the-bless.md`, decision 2; the sub-task's changelog, `_dev/research/jioh/task-13.3-the-correction/changelog.md`, D38). In force since 인경민 and 박이안 signed off in person (2026-12-08; decision 20; §13). Contract 2 (archetype): `game-task-chain` gains `fan_width`, 4, the task workers that each wake `dxvk-cs` in the LAVD talk's waker–waiter graph (`lavd-ossna24` slide 16). Contract 4 (workload): wineserver wakes the `fan_width` members after it; each of them wakes the member after the fan with a `WAKE` on that member's `event:<member>@<waker>` channel, and that member's loop opens with one `WAIT` on each, so it runs once every member of the fan has woken it; the members after it relay one to the next as before (`dataset/tools/wlc/compiler.py`; the interpretation contract §6). No value changes: the tasks, their names and their runs are as before. §9's metric map: the join's `ready_wait` rows carry channel kind `edge`; the chain a `job` row reads is the head and every task its stages wake, the tail unchanged (`docs/harness/metrics.md` §3, §6.1; `harness/tools/harness/reader.py`).
- **2026-12-02 — a replayed batch job: its threads' hand-offs, its other blocks as sleeps, its exit, and its bound as a share of the job (jioh 13.3).** Decided by 인지오 (`_dev/docs/spec/jioh/task-13.3-the-correction-and-the-bless.md`, decisions 9 and 10; the sub-task's changelog, `_dev/research/jioh/task-13.3-the-correction/changelog.md`, D29–D33, D37). In force since 인경민 and 박이안 signed off in person (2026-12-08; decision 20; §13). Contract 4 (workload): a replayed batch job — HandBrake (`video-transcoder`), 7-Zip (`file-archiver`), the Kdenlive export (`cpu-batch`'s `kdenlive_render` binding; `python3` stays on its tables), Déjà Dup (`incremental-backup`), SteamCMD's untraced install (`game-download`, `game-download-idle`) — compiles to one task per recorded thread of one seed-drawn repeat of its job. A wake from another thread of the job on a pair the interrupt test keeps is a `WAKE` on `event:<task>@<waker>` at the recorded point in the waker's run; every other block is a `SLEEP` of its recorded length, or, where the entry's `threads` binding says `blocks: recorded-time` (SteamCMD's), a `WAIT_UNTIL` at the run's recorded ready from the job's arrival; each thread task ends with `EXIT` after its last run (`dataset/tools/wlc/threads.py`). A timeline's `total_work` for such a job is `whole`, the drawn repeat to its exit; `<fraction> whole`, that share of the repeat's own CPU total; or a duration — the job cut, every thread exiting, when that much of its CPU, summed over its threads in the record's order, is spent. The generated sets scale a `whole` binding as a fraction of it (`dataset/tools/gen/compose.py`). §9's metric map: the job's `arrival`, `cpu_delivered`, `demand`, `completed` and `turnaround` rows under its instance id (`docs/harness/metrics.md` §6.6; `harness/tools/harness/reader.py`, `primitives.py`).
- **2026-11-30 — a replayed periodic entry's job, one cycle of its reference thread: the `cycle:` channel (jioh 13.3).** Decided by 인지오 (`_dev/docs/spec/jioh/task-13.3-the-correction-and-the-bless.md`, decision 15; the sub-task's changelog, `_dev/research/jioh/task-13.3-the-correction/changelog.md`, D22). In force since 인경민 and 박이안 signed off in person (2026-12-08; decision 20; §13). Contract 4 (workload): a sixth channel kind, `cycle:`. A replayed periodic entry — the call, `video-player`, `audio-player` — has each cycle start of its reference thread (`utility/AudioWorkerThre`, `vo`, `ao`; where a cycle starts, 9.5 D75) wait on `cycle:<task>`, ended by an exogenous `wake` at its recorded time; the entry plays its one `play` phase over its whole lifetime (`dataset/tools/wlc/threads.py`; the per-thread fold-in, which writes each `play` phase's cycle starts; tests). Contract 4a (run file): a `cycle:` channel holds a wake that finds its task busy with depth, as `input:`, `event:` and `app:` do; the simulator needs no change. §9's metric map: job k of the entry starts at the k-th `cycle:` wake, is due at the (k+1)-th, and completes when the thread reaches its (k+1)-th `cycle:` WAIT, the row the entry's under its instance id (`docs/harness/metrics.md` §6.2; `harness/tools/harness/reader.py`, `primitives.py`).
- **2026-11-30 — a replayed application's outside events and its input-serving thread's timer wakes: the `app:` channel (jioh 13.3).** Decided by 인지오 (`_dev/docs/spec/jioh/task-13.3-the-correction-and-the-bless.md`, decision 14; the sub-task's changelog, `_dev/research/jioh/task-13.3-the-correction/changelog.md`, D17). In force since 인경민 and 박이안 signed off in person (2026-12-08; decision 20; §13). Contract 4 (workload): a fifth channel kind, `app:`. A replayed application's outside event other than a keystroke — a run the measurement's own input woke: the X server's wake right after `xdotool` woke it, the driver's request (GIMP's, through `script-fu`) — whose recorded chain reaches the input-serving thread compiles as a keystroke's chain does on `input:`, and each run of the input-serving thread whose chain starts at a timer is an exogenous wake on `app:<serve>` at its own recorded wake, the hops before it at their recorded times (D19): its own wake an exogenous `wake` on `app:<task>` where it falls on the input-serving thread and on `app:<task>@in` where it falls on another, each recorded hop a channel `WAKE` on `app:<receiver>@<sender>`, the hop into the served run on `app:<serve>`, a hop the record does not show placed on the entry's event path as a keystroke's is (D18); `WAKE`'s channel is one of the target's own `input:`, `event:` or `app:` channels (`dataset/schema/workload.schema.json`; the compiler, `dataset/tools/wlc/threads.py`; the per-thread fold-in, `dataset/tools/meas/thread_fold_in.py`, which writes each phase's injected events; tests). Contract 4a (run file): an `app:` channel holds a wake that finds its task busy with depth, as `input:` and `event:` do (stage AG admits it, `simulator/src/sim.cpp`; `docs/simulator/interpretation-contract.md` §3). §9's metric map: a replayed application's k-th outside event, in time order, is served by its input-serving thread's k-th line on `app:<serve>`, the row `app_latency`'s under the application's instance id (`docs/harness/metrics.md` §6.13; `harness/tools/harness/reader.py`, `primitives.py`). The streams of the four entries already replayed are folded again with their injected events and published anew.
- **2026-11-30 — a replayed thread's wake from outside as one step, `WAIT_UNTIL` (jioh 13.3).** Decided by 인지오 (the sub-task's changelog, `_dev/research/jioh/task-13.3-the-correction/changelog.md`, D14). In force since 인경민 and 박이안 agreed to it in person (2026-11-30; decision 20; §13). Contract 4 (workload): a program step `{"op": "WAIT_UNTIL", "t": <µs>}` — block until the absolute time `t`, or pass at once if it has passed — in a top-level program only, outside a LOOP, its times in program order; a replayed thread's wait for a wake from outside the tree, or for a recorded wake between two threads off a keystroke's chain (D7, D10), is one, in place of a `WAIT` on its `event:<task>` channel and a top-level `wake` at `t`, the k-th taking the thread's k-th wake time (`dataset/schema/workload.schema.json`; the compiler, `dataset/tools/wlc/threads.py`; the canonical lints; tests). Contract 4a (run file): the simulator reads it as a `WAIT` on a channel of the task's own, `until:<task>`, that no file names, and writes its wake at `t` itself, queued with the file's wakes in the compiler's order (stage AH, `simulator/src/sim.cpp`; `docs/simulator/interpretation-contract.md` §3): the trace is byte for byte the two-part form's, checked on VS Code's repeats 1 driven and idle (1,710,681 and 301,970 lines). The harness's reader takes it as the two-part form (`harness/tools/harness/reader.py`). On the corrected library `c6-dual`'s file is 266 MB in place of 679 MB, its compile's peak memory 4.71 GB in place of 6.95 GB and its simulation's 4.78 GB in place of 6.35 GB.
- **2026-11-29 — the replayed applications: a thread a task, a process an entry, a WAKE on a channel (jioh 13.3).** Decided by 인지오 (`_dev/docs/spec/jioh/task-13.3-the-correction-and-the-bless.md`, decisions 4, 5, 6, 8 and 23; the sub-task's changelog, `_dev/research/jioh/task-13.3-the-correction/changelog.md`, D3, D7 and D9). In force since 인경민 and 박이안 signed off in person (2026-12-08; decision 20; §13). Contract 4 (workload): a replayed application compiles to one task per recorded thread, each `arrive` carrying `process`; a fifth top-level key, `processes`, lists every recorded process of the tree — `{id, name, declared_class, t_arrive, t_depart}`, a process none of whose threads runs among them — present only where a replayed application is, so every other file's bytes are unchanged; a `focus` interval names a `task` or a `process`, the replayed application's the process the X server delivers input to. `WAKE` gains an optional `channel`, one of a top-level target's own `input:` or `event:` channels, `<kind>:<target>` or `<kind>:<target>@<waker>` (`dataset/schema/workload.schema.json`; the compiler, `dataset/tools/wlc/threads.py`; the canonical lints; tests). Contract 4a (run file): the events, the thread tasks among them; the simulator reads the channel `WAKE` (stage AG, `simulator/src/sim.cpp`; `docs/simulator/interpretation-contract.md` §3): it ends the target's `WAIT` on that channel alone, and is held on it with depth when the target waits elsewhere; the channel-less `WAKE` is unchanged, and every file of the core set as built runs to a byte-identical trace. Contract 4b (visible projection): one entry per listed process under its recorded name, none for a thread task (`daemon/daemon.py`, the harness's mock daemon). Contract 5 (telemetry): unchanged in form; a replayed application's processes enter the multiset, the focus holder the name of the process the focus names. The stream registry: `dataset/thread-streams.yaml`, each per-thread stream's release asset and SHA-256, pinned among the manifest's inputs; `dataset/tools/fetch_streams.py` fetches and verifies them into `dataset/threads/`.
- **2026-11-26 — the calibrated table's pick over the points safe on every scored tuning file (jioh 12.6).** Decided by 인지오 (`_dev/docs/spec/jioh/task-12.6-the-pre-run-smoke-and-the-cost-response.md`, decision 12; the Phase 12 spec, decision 11), in force as written. §10 gains one sentence beside "scored best": a point whose run fails a guard or holds a wait over 30 s on any scored file of the tuning set is out of every row's pick. It states the tuning procedure's out-of-pick rule as widened after the first freeze (`harness/CHANGELOG.md`, 2026-11-26), by which the calibrated table was re-read and frozen again. Nothing of the format, the schema, the lint or the daemon changes.
- **2026-11-22 — the identical-pair statement on the calibrated table: `identical_pair` (jioh 12.4).** Decided by 인지오 (`_dev/docs/spec/jioh/task-12.4-the-tuning-set-and-the-tuning-procedure.md`, decisions 18–20; the Phase 12 spec, decision 7). In force since 2026-11-22: 인경민 and 박이안 each agreed verbally to 인지오 on 2026-11-22 (§13), to the proposal of `memos/2026-11-22-the-identical-pair-statement.md` with `no-gain-past-the-floor` as restated in its correction (jioh 12.5). §10: the driver-table schema gains an optional row field `identical_pair`, allowed on a calibrated table only, its value one of three cases — `no-scored-term`, neither row's tuning files carry a term; `no-gain-past-the-floor`, on neither row does the best point beat the boot default by the floor; `the-same-tuned-point`, both rows moved, to the same configuration. The lint passes a mode whose two rows compose byte-identical default configurations only when both rows carry the field with the same case, and fails a row that carries it when its pair is not identical; the row's `justification` carries the sentence the tuning tool writes from the field. The field changes nothing the mapper composes: the daemon's sources and its version are unchanged (`daemon@62c71f0d2de0`); the schema, the lint and five tests change (`daemon/driver-table/schema/driver-table.schema.json`, `daemon/tools/drivertable/lint.py`). The case is certain before any run: neither idle cell carries a scored term, so both idle rows are the boot default and carry `no-scored-term`. If either of the two objects to the field, the fallback is the sentence alone in the row's `justification`, a change to the lint and not the schema, which needs the same agreement. The tuning run does not wait for the agreement; the calibrated table's freeze does. `no-gain-past-the-floor` was restated before the tuning run, from "any point" to "the best point" (jioh 12.5; `_dev/docs/spec/jioh/task-12.5-the-tuning-run-and-the-freeze.md`, decision 4), in the memo's correction of the same date.
- **2026-11-21 — the second RQ0 gate's table (jioh 12.3).** Decided by 인지오 (`_dev/docs/spec/jioh/task-12.3-the-second-rq0-gate-spec.md`, decision 22; the route change, `docs/rq0-run-record.md`, 2026-11-21), in force as written; `memos/2026-11-21-the-route-change.md` informed 인경민 and 박이안. §10: the prior table "ran the first RQ0 gate and serves as the baseline of RQ5's fragility check", in place of "runs the RQ0 gate and serves as the baseline of RQ5's fragility check"; the calibrated table "runs the second RQ0 gate and every reported result", in place of "Every reported result runs on it". §12's glossary row follows. Nothing else of §10 changes: no format, schema, lint or program. The second RQ0 gate spec is `harness/experiments/rq0-second-gate.yaml`.
- **2026-11-21 — the prior table from reasons: `evidence` (jioh 12.1).** Withdrawn 2026-11-21 (jioh 12.2), never in force. Sub-task 12.1 (`_dev/docs/spec/jioh/task-12.1-the-table-rewrite.md`, decisions 12 to 14 and 16). Proposed; in force once 인경민 and 박이안 agree (§13), in answer to `memos/2026-11-21-the-prior-table-from-reasons.md`. §10: the driver-table schema gains an optional `evidence` list on the row and on the entry, parallel to `sources` — case ids, each a heading of the evidence document `docs/daemon/prior-from-reasons-evidence.md`, status record, which holds each case's mechanism, the programs on the path, the prediction and the result; the lint resolves every id against it as it resolves `sources` against `docs/references.md`. `sources` stays required on the prior table; `basis` keeps its three values. The prior table's definition is restated: written from reasons and not tuned, every value resting on a reference, the executor's documented rules, or a traced mechanism confirmed by a counterfactual predicted before its run, no value taken for scoring best among candidates; two files carry the role, `prior.yaml`, which ran the first RQ0 run and is kept as run, and `prior-from-reasons.yaml`, the prior table in force, which runs the second; §12's glossary row follows. `prior.yaml` and the three `prior-floor-*.yaml` tables are unchanged. Withdrawn by sub-task 12.2 (`_dev/docs/spec/jioh/task-12.2-the-route-change.md`, decisions 6 and 7): §10's text and §12's glossary row are restored as they were before this entry, the schema and the lint reverted, the memo this entry answers removed unsent (readable at `215c3943`), and the evidence document moved to `_dev/research/jioh/task-12.1-the-table-rewrite/cap-cases.md`.
- **2026-11-01 — a driver table derived for a reporting line: `variant_of` (jioh).** Sub-task 10.1 (`_dev/docs/spec/jioh/task-10.1-gate-spec-pre-run-lines.md`, decisions 4 and 6). §10: the driver-table schema gains the optional top-level key `variant_of`, the base table's file name; the lint checks the base sits beside the table and skips the byte-identical pair cross-check on it. `prior.yaml` and the calibrated table are unchanged; the three `prior-floor-*.yaml` tables the RQ0 gate spec's cap band reads carry it.
- **2026-10-31 — a measured program's own wakes by origin: the `event:` channel, the timer channel's one-wake mailbox, `wake_drop` (jioh).** Decided by 인지오 (`_dev/docs/spec/jioh/timer-wakes-by-origin.md`; the measurements in `_dev/research/jioh/2026-10-31-wake-origins/`) and handed to 인경민 in `../_dev/archive/2026-10-30-harness-changes-for-the-simulator.md`. The workload contract gains a channel kind: a measured program's own wakes compile onto `timer:<id>` where the measured wake's chain starts at a timer interrupt and onto `event:<id>` where it starts elsewhere — the measurement's input, another process, a kernel thread, the X server relaying any of them (§2, Example B; §4, Example C) — every component split into its two parts, each channel with its own coverage cut and `residual`; the launch and trace-replay streams carry each wake's channel as a fourth column. The interpretation contract's `WAIT(channel)` row fixes each kind's mailbox: `input:` and `event:` hold a wake that finds its task busy with depth, `timer:` holds one, the first, and drops a later one, the WAIT and RUN compiled for it passing with no line when the program reaches them. The trace contract gains an eighth runtime event type, `wake_drop`, written at the dropped wake's time (§9), and its metric map reads a task with no keystroke stream from both channels. The harness's primitive is `app_latency` in place of `timer_latency` (`harness/metrics.md` §6.13); the guard spec is 1.4. The core set, its variants and the generated layer are rebuilt.
- **2026-10-31 — an orchestrator's wait for its children in force (jioh).** 인경민 agreed verbally to 인지오 to the 2026-10-16 entry's run-semantics rule: the executor completes an orchestrator's `WAIT children:<id>` when every child it spawned has ended, and without blocking, with a zero-wait `ready` line, when none is live at the WAIT (§4, Example B). The rule is in force; the reference simulator implementing it is the RQ0 gate spec's conformance item (g), still owed. No data changes.
- **2026-10-30 — interaction latency from a timer wake (jioh).** §9's metric map reads a task with no keystroke stream from its own timer wakes the same way: the service start of the `ready(cause=wake)` line matching a timer wake − the wake's time in the input file. The trace contract is unchanged in shape. The harness's primitive is `timer_latency` (`harness/metrics.md` §6.13). No artifact changes.
- **2026-10-30 — interaction latency from the keystroke (jioh).** Decided by 인지오 (`simulator/memo/memo_261023.md` Part H2). The trace contract is unchanged in shape: §9's metric map reads interaction latency from the keystroke's wake time in the input file to the service start of the `ready(cause=wake)` line matching it, in place of `run_start − ready`, and the paragraph on why `ready` is its own event says so. The harness's primitive is `input_latency` (`harness/metrics.md` §6.12). No artifact changes.
- **2026-10-30 — TIMER skips missed ticks (jioh).** Decided by 인지오 on 2026-10-07 (9.11 D3; `../_dev/archive/2026-10-07-timer-skip-rule-for-the-simulator.md`); the interpretation contract's `TIMER(period)` row reads the wording that memo's §6 proposes, which 인경민 confirms his simulator implements (`simulator/memo/memo_261023.md` Part G): "absolute periodic wake on the grid t₀ + k·period, drift-free. Reached after one or more ticks have passed, the task consumes the last passed tick at once and skips the earlier ones, each a missed job with no work", in place of "Late iterations accumulate as backlog; they are not silently skipped". §4's Example B and §9 state the same. The workload contract and the trace contract are unchanged in shape: a skipped tick is one `deadline` line with `met: false`, no new event type or field. The reference simulator does so since 2026-10-23 (its stage Y); the RQ0 gate spec's `simulator-conformance` statement carries it as item (b). No artifact changes.
- **2026-10-21 — a wake to a child not yet forked is held (jioh).** Decided by 인지오 on 인경민's `simulator/memo/memo_261021.md` Part E. The workload contract is unchanged in shape. The interpretation contract's `WAKE(target)` row, which already names a spawn-table child as a target, states that a wake sent to a child not yet forked is held and taken at its birth: `fork_cap` is `parallelism_cap × 6` while the module build's job trees have 8 and 10 members, so the cap splits a job and its root can wake a member the parent has not forked yet; a dropped wake leaves that member waiting forever. The reference simulator does so since 2026-10-21 (its stage W); the RQ0 gate spec's `simulator-conformance` statement carries it as item (i).
- **2026-10-17 — a switch's drain and the entries' index order (jioh 9.15).** Decided by 인지오 on the 9.15 work list (`_dev/research/jioh/task-9.15-docs-memos-and-guidebook-corrections/work-list.md`, W-0949); the phase's final memo carries the change to 인경민 and 박이안. The config schedule (contract 6) is unchanged in shape; "the simulator applies each entry at its time" gains two rules (§7). The drain: a switch out of MLFQ, EDF or LOTTERY stamped while a task holds the lane applies the next time the lane is free; a switch on a free lane or out of FIFO, and an entry with the same algorithm, apply at their time. The index order: the entries apply in list order, so an entry stamped while a switch is draining, a same-algorithm one included, waits behind it and applies at the same instant, after it — amending the 2026-09-09 rule that a same-algorithm entry applies at its stamped time (the algorithm-switch memo's §7, `../_dev/archive/2026-09-08-algorithm-switch-semantics-for-the-simulator.md`). In force as written: the reference simulator applies both since 2026-10-10 (`simulator/src/sim.cpp`, `on_config_apply` and `dispatch`; its owner's rule U3, `simulator/memo/memo_261010.md` Part B). No artifact changes.
- **2026-10-16 — an orchestrator's wait for its children; the freeze over bound values; the release map (jioh 9.15).** Decided by 인지오 on the 9.15 work list (`_dev/research/jioh/task-9.15-docs-memos-and-guidebook-corrections/work-list.md`, W-0743, W-0750, W-0732); the phase's final memo carries the change to 인경민 and 박이안. The workload contract is unchanged in shape. Proposed, in force once 인경민 agrees in answer to the final memo (§13): its run semantics gain one rule — the executor completes an orchestrator's `WAIT children:<id>` — the step `build-orchestrator` and `module-build-orchestrator` take after their last FORK (`dataset/tools/wlc/compiler.py`) — when every child it spawned has ended, and without blocking, with a zero-wait `ready` line, when none is live at the WAIT (§4, Example B); no data changes, the WAIT being in the compiler's output since its first commit. The RQ0 gate spec's `simulator-conformance` statement lists the rule as item (g), and the final memo asks 인경민 to agree to it and implement it in the simulator. In force now, binding the dataset's side alone — the timeline and archetype contracts: under `make lint`'s freeze a timeline's bound value tagged `meas-pending` fails as a library param does (`lint_bound_sources`), and every `meas-ci:<workflow>:<campaign>` tag the library, the timelines, the recipes and the grid definition carry resolves to a release in `dataset/meas-releases.yaml`, which lists each campaign's GitHub releases and their assets' SHA-256 (`lint_releases`; §3). No artifact changes through these rules; the rebuild that brought the two lints re-blessed the seven manifests (`harness/CHANGELOG.md`, 2026-10-16).
- **2026-10-15 — no program runs out; three canonical lints (jioh 9.23).** Decided by 인지오 (`_dev/research/jioh/task-9.23-guidebook-findings/changelog.md`, D14, D16); the phase's final memo carries the rule to 인경민 and 박이안. The workload contract is unchanged in shape (the schema unchanged): a segment-bound program ends with the blocking step its loop takes next — a wake-driven program a WAIT on its last wake's channel, so N wakes meet N + 1 WAITs; a timer-driven program the next TIMER, whose tick falls at or past the depart — or an unbounded LOOP, and its pinned depart removes it; a task without a pinned depart, top-level or spawned, ends with EXIT (§4, Example B). The canonical lint (`dataset/tools/wlc/linter.py`, `lint_canonical`) holds that rule, that a spawned child's WAKE targets resolve as a top-level task's, and that every name, top-level and spawned, is within the kernel's 15-character `comm` limit (`linux-sched-h`). Nothing new executes; every artifact's bytes change through the trailing steps, and the seven manifests are re-blessed.
- **2026-10-12 — the distractor grid, the familiarity ladder, and `c5-t3` to `c6-alias` (jioh 9.20).** Decided by 인지오 alone in the 2026-10-12 grill (spec `_dev/docs/spec/jioh/task-9.20-c4-and-c5-grids.md`; the audit record's C4 and C5 directions). Contracts 3 and 4 are unchanged in shape. Two generated sets join the layer, each with its manifest (`dataset/build.distractor-grid.manifest.json`, `dataset/build.familiarity-ladder.manifest.json`): the distractor grid (272) — the user stays in A, both segments labelled A, another mode's task set or one program outside the modes arriving at 60 s; its `grid` records carry `relation`, `a`, `b` and `focus_name_shared`, and the 26 files whose two focus holders share a name carry `pre_committed_miss: true` on their second segment — and the familiarity ladder (66) — each mode's task set in a 60 s segment with its names substituted at tiers 3–5; its records carry `mode`, `tier`, `carrier`, `carriers`, `renamed` and, at tier 3, `sources`; each file's segment carries `familiarity`, so the annotation is no longer the three authored C5 files' alone (§4). The core set: `c5-t3` is `c6-alias` — the same tasks, archetypes and seed, its segment carrying `spoof` and `pre_committed_miss` and no `familiarity` (another program's real name is a name collision, not the player's own opaque name); the build manifest and the variants manifest are re-blessed, and the RQ0 gate spec's reporting list and pins follow (`harness/CHANGELOG.md`). Every process name the generated layer sets is checked against the kernel's 15-character `comm` limit (`linux-sched-h`; `comm_limit` in `dataset/grids.yaml`).
- **2026-10-11 — the generated layer beside the core set (jioh 9.19).** Decided by 인지오 alone in the 2026-10-11 grill (spec `_dev/docs/spec/jioh/task-9.19-generator-and-the-c3-grids.md`; Phase 9 spec decision 9). Contract 3 (timeline) is unchanged in shape: a generated timeline is an ordinary timeline, written by `dataset/tools/generate.py` from `dataset/grids.yaml` and the sixteen C1 timelines into `dataset/generated/<set>/` (not committed) and compiled by the same compiler under the same schema and lints. New beside the build manifest: one manifest per generated set, `dataset/build.<set>.manifest.json`, with the build manifest's sections (`inputs`, `artifacts`, `reports`, `demand`) — its `inputs` also the definition, the generator and the C1 timelines — and a `grid` section, per artifact its coordinates (`a`, `b`, and `form`, `middle` or `interval` with `interval_source`) and, where the set is split, `split: tuning | measurement`. The canonical workload (contract 4) is unchanged. `make check` verifies `build/` against every manifest the definition names. The three sets: the transition grid (480), the return grid (720), the flap-stress set (24); every file design, no realism claim.
- **2026-10-11 — the bound values' sources and the slice rule (jioh 9.18).** Decided by 인지오 alone in the 2026-10-11 grill, on the 2026-10-10 audit's findings A1 and A2 (`_dev/docs/audit/jioh/2026-10-10-dataset-audit-before-9.15.md`; spec `_dev/docs/spec/jioh/task-9.18-compiler-schema-and-build-gate.md`). Contract 3 (timeline): a task carrying `bind` or `count` carries a `source` map with the same keys — a registry tag, a list of tags, or a label (`design`, `convention`, `arithmetic`), checked by the linter (`dataset/tools/wlc/linter.py`, `lint_bound_sources`); an input window may carry `slice_of: {from, to, index}`, the stream window it is a slice of, which the deriver writes for a window inside a base window of its task and the compiler draws the stimulus offset for, so a derived file's keystrokes are its base's over the slice. The canonical workload (contract 4) is unchanged in shape; every artifact's bytes change through `meta.derived_from`, and the ten interactive counterparts' input wakes become subsets of their bases'. The build manifest pins its inputs by content (the library, the schema, the compiler's sources, the stimulus and replay streams) and each artifact's compile report beside it; `make check` verifies `build/` against both manifests.
- **2026-10-11 — the focus in the telemetry (jioh 9.17).** Decided by 인지오 alone, on the 2026-10-11 review recorded in `_dev/docs/audit/jioh/2026-10-10-dataset-audit-before-9.15.md` and the sub-task's spec; the phase's final memo carries the change to 인경민 and 박이안. Contract 3 (timeline): the keystroke-window track is renamed `input`; a `focus` track, required on every timeline, states which top-level task of count one holds the window focus over which intervals — within its lifetime, never overlapping, every `input` window inside a `focus` interval of its own task (`dataset/tools/wlc/timeline.py`; the deriver's `set-input` and `set-focus`). Contract 4 (workload): a fourth top-level key, `focus`, the track carried through compilation as `[{t_start, t_end, task}]`, the task a top-level `arrive` id — for a constructor task the member carrying its display name (`dataset/schema/workload.schema.json`; compiler, canonical lints, tests); every artifact's hash changes, the set re-blessed and re-pinned. Contract 4a (run file): unchanged — the events alone. Contract 4b (visible projection): each task the track names carries its intervals, `focus: [{t_start, t_end}]`. Contract 5 (telemetry): rule 6 — the set is the multiset with the focus holder's name, `null` when none; a focus change emits a snapshot, a move between two instances of one name does not; the two shapes, `focus` and `names`, with the query points defined on the full set under both. Contract 8 (recognition log): a top-level `telemetry` field naming the shape shown. Contract 10 (invocation): the daemon's required flag `--telemetry focus|names`; a run is one workload × one condition × one shape, × one seed where the condition draws. The harness: the shape is an identity column, `telemetry`, of records, aggregates, scores, guards and grades (and `partner_telemetry` on a paired grades row), an axis `telemetry` of the per-experiment spec — every condition under every shape listed, the criterion judged on the first — and of the runner's matrix and cache key; the mock daemon implements the rule and the flag. The core set's focus tracks follow one rule — the mode's foreground program holds the focus over its lifetime, the C3 arcs move it at the segment boundaries, the C4 injections leave it, `c6-dual` alternates it between the editor and the game every 688 s (`gonzalez-chi04`'s mean continuous working-sphere segment, 11 min 28 s; 9.10 C-gonzalez-1) with the typing following the editor's turns; `c1-idle` and `c7-idle` have none. Grounds: spec `_dev/docs/spec/jioh/task-9.17-focus-in-the-telemetry.md`; changelog `_dev/research/jioh/task-9.17-focus-in-the-telemetry/changelog.md`.
- **2026-10-09 — the declared scheduling class; the single-lane set alone (jioh 9.13).** Contract 2 (archetype, now v0.2): every entry carries `declared_class`, required, from the closed set `normal` and `idle` — `idle` on `file-indexer` and `incremental-backup`, and on the new `game-download-idle`, which shares `game-download`'s tables by reference for the `c2-p2a` bounding check (its file `c2-p2a-idle` is outside the judging set). Contract 3 (workload): every `arrive` event and every spawn-table entry carries `declared_class`, required, the bound entry's (`dataset/schema/workload.schema.json`; compiler, lints, tests); the native compile mode is gone and `dataset/build/coreset-single/` is the only set. Contract 3a (run file): the field reaches the simulator with the events; the executor runs an `idle` task only when no task of another class is runnable and preempts it at once when one wakes, under every algorithm. Contract 3b (visible projection): the class is shown per task. Decided by 인지오 on the 2026-10-08 declared-scheduling-class memo, which 인경민 and 박이안 agreed; the phase's final memo carries the actual change. Grounds: 9.11 D4–D6, D16, D18, D21; spec `_dev/docs/spec/jioh/task-9.13-rebuild.md`.
- **2026-09-11 — invocation contract (jioh 8.5).** New §11: the command line the runner starts the daemon and the simulator with becomes contract 10, frozen — one run per invocation; named required flags (the daemon: workload, condition, driver table, boot default, seed exactly when the condition draws; the simulator: workload, schedule); absolute paths, declared outputs only, gzip by `.gz`; exit 0 or failure, stdout ignored, stderr captured; byte-identical outputs from the same argument line as the one behavioural clause; no version channel; a configured command prefix. The boot default becomes a committed file under `harness/boot-defaults/` with its schema. The mock daemon and mock simulator (`harness/tools/tests/mocks/`) are the first implementations. No frozen contract changed; Terms, the freeze rule, and this changelog renumber to §12–§14; the glossary gains *run* and *boot default*.
- **2026-09-11 — boot default example values (jioh 8.1).** No contract changed. The example schedules in §6 and §7 and the EDF example sentence carry the re-sourced boot default (`recognition-vocabulary.md` §2, changelog): MLFQ `timeslice_us` 10000, EDF `residual_timeslice_us` 10000. Field lists, ranges, and provenance rules are as frozen.
- **2026-09-09 — `sources` on driver-table rows and entries (jioh 6.3).** Contract 9 gains an optional `sources` list of `docs/references.md` ids on the row and on each entry (schema), checked by the lint; the prior table requires it on every row and every `basis: theory` entry. Nothing else in the format changes; the calibrated table's `tuned` entries carry no sources.
- **2026-09-08 — familiarity tier in `ground_truth` (jioh 5.2).** Contract 3's `ground_truth` segments may carry an optional `familiarity` integer (1–5), carried through compilation from the timeline's authored annotation only (`dataset/schema/workload.schema.json`; compiler + test). The three C5 artifacts' hashes change in `dataset/build.manifest.json`; every other artifact is byte-identical. Consumer: the harness's grader, which reports recognition accuracy split by tier (metrics doc, `harness/metrics.md`). Same date, §9: the two definitions deferred to the metric-definitions freeze now point at `harness/metrics.md` §6.1–6.2, and the `deadline` example names the chain head (`game.chain.1`), which is the task the rule emits for; the format is unchanged.
- **2026-09-07 — driver table and proposal (jioh 4.2).** New §10: the driver table becomes contract 9, format frozen — rows keyed by `(mode, background_wanted)`, per-row cap and default, one to four per-algorithm entries with `basis` and justification; two `role`s, prior and calibrated, one schema; the missing-entry rule for `llm_algo`; schema and lint in `daemon/driver-table/` and `daemon/tools/`. §6 proposal frozen: the read scope is applied before validation and the validator checks the composed configuration; under `llm_algo` the block is `{algorithm}`. Every protocol contract is now frozen.
- **2026-09-06 — protocol freeze (jioh 3.3).** Run file (3a), visible projection (3b), telemetry (4), config schedule (6), and the recognition log's envelope (7) move from draft to frozen by ratified decision; the proposal (5) stays draft until the driver-table contract lands (Phase 4). Fixed in the same step, so that two builders read one file the same way: 3b — one entry per canonical task instance, never folded; 4 — the five snapshot rules (name→count multiset; one snapshot per timestamp; `processes` sorted by name; the terminal snapshot is emitted; nothing else emits) and the example's first snapshot corrected from 59 s to t = 0; 6 — one entry per query point including `held` (from 3.2), ordering with tie-break, post-validation payload, validity on load, entries at or after the end ignored, stale-answer policy deferred to the daemon; 7 — non-LLM entry shape (`proposal.system` for every condition, optional `source`, top-level `seed`), `proposal: null` + `raw` for unparseable answers, `validation` mirrors schedule `provenance`, grading scope, latency for non-LLM and replay. Glossary: `frozen` no longer requires enforcing code as a precondition. Recorded choice for 3a: the run file keeps only `workload_id` of `meta`; a trace is tied to a build through the manifest and the simulator version in its header, not through the run file.
