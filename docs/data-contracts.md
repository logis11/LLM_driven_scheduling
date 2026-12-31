# Data Contracts — every format in the project, with examples
> Status: normative · Created 2026-08-28 · Updated 2026-12-31

Everything the three of us build talks to everything else through data — a file one side writes and another side reads. Each such format is a **contract**: as long as both sides honor it, we can work independently and integration stays boring. This document lists every contract in the project, shows what each one looks like with examples — real where the dataset's files hold them (§2–§4), illustrative elsewhere — and explains every example in plain sentences. Same audience as `background-guide.md`: general CS knowledge is enough, no OS background needed.

Some contracts are **frozen** — by the dataset tree and the code that enforces it (archetype, timeline, workload: the library, the lists and the rule are committed files; `make` composes and compiles every canonical workload file from them and pins each in the committed manifest, §4), or by ratified decision (the `cpu_scheduler` config schema in `recognition-vocabulary.md`, and the trace). The protocol contracts froze on 2026-09-06 (§14). The proposal and the driver table's format froze on 2026-09-07. Every contract in this document is now frozen. Frozen is not untouchable: changing a frozen contract is always possible, it just takes everyone's sign-off plus a changelog entry — so propose edits rather than deviating quietly.

**The new direction (2026-12-19, §14).** The project changed direction in Phase 14: the LLM gives each process a nice value, and the simulator models one scheduler. Three parts of this document are written to that direction and frozen on 2026-12-19 by 인지오's decision (§13): the process table (§4), the process list (§5) and the schedule (§7). The daemon's record (§8) and the invocation (§11) were written to it on 2026-12-29 (§14). Every other section describes the project before the change — the modes, the proposal, the driver table — and is rewritten in 인지오's sub-task 14.12. Where the two disagree, the process table, §5 and §7 stand; §1's statement that the daemon finishes before any simulation starts is one such place (§5, rule 7).

---

## 1. How everything connects

The single most important framing fact: **the simulator and the daemon never talk to each other at run time.** Both are offline programs that read files and write files. The daemon does all of its recognition work *before* any simulation happens, and hands the simulator a finished schedule of configurations. The whole experiment is a pipeline of files:

```mermaid
flowchart TB
    subgraph COMPILE ["compile time — dataset/ (done)"]
        A["archetypes<br/>(behavior library)"] --> W{{"wlc<br/>workload compiler"}}
        T["lists + the rule<br/>(scenarios)"] --> W
        W --> K["workload files<br/>(canonical JSON)"]
    end

    K --> RF["run file<br/>(events only — no answers)"]
    K --> VP["visible projection<br/>(names, counts, classes,<br/>pinned times, focus)"]
    K -. "ground_truth" .-> D
    K -. "ground_truth" .-> H

    subgraph DAEMON ["daemon — one pass per workload × condition"]
        D["telemetry → recognizer →<br/>proposal → validator → mapper"]
    end
    VP --> D
    D --> CS["config schedule"]
    D --> RL["recognition log"]

    subgraph SIM ["simulator — one pass per workload × schedule"]
        S["DES core + scheduler"]
    end
    RF --> S
    CS --> S
    S --> TR["trace"]

    TR --> H["harness<br/>metrics + plots"]
    RL --> H
```

Read it as one piece of data's life story:

1. **Compile time** (already done, lives in `dataset/`): the **archetype** library says how each kind of program behaves, **timelines** say which processes are on stage when and what each moment truly means, and **wlc** — the workload compiler — combines them, rolls all the dice once, and writes **canonical workload files**. This half is finished and frozen; nobody re-runs it during experiments.
2. Each consumer's **own loader** extracts its permitted **view** of the workload file — the dataset tree produces no views and knows nothing about its consumers: it provides the library, the timelines, the compiler and the manifests, from which the raw canonical files are built. The simulator's loader keeps the **run file** view (the events, stripped of the answer key) and discards everything else at the parse boundary; the daemon's loader keeps the **visible projection** view (just the process names, counts, pinned lifetimes, each task's declared scheduling class and its focus intervals). The information asymmetry is enforced by each loader discarding what its program may not see — structurally, at the boundary, so nothing downstream could branch on it even by accident.
3. The **daemon** takes the visible projection and runs the whole recognition pipeline offline: it renders the projection into **telemetry** snapshots, feeds each one to a **recognizer** (the LLM, or one of the two name tables — `shipped_catalogue`, the CachyOS catalogue as ananicy-cpp applies it, and `strongest_name_table`, the strongest name table in that catalogue's design — or random; one per experimental condition; the oracle condition reads `ground_truth` instead of the projection), validates and clamps what comes back, maps it to scheduler settings, and writes two outputs: a **config schedule** (for the simulator) and a **recognition log** (for the grader).
4. The **simulator** takes the run file plus a config schedule and plays the workload out under it, writing a **trace** of everything that happened.
5. The **harness** reads traces and recognition logs after the fact and computes every metric and plot in the paper — comparing conditions, and comparing recognition logs against `ground_truth`.

The dotted lines are the deliberate cheat paths, and they are the experiment's core design: `ground_truth` reaches only the oracle recognizer and the grader. The simulator never sees it (the run file doesn't contain it); the LLM never sees it (the projection doesn't contain it).

| # | Contract | Shape | Producer → Consumer | Status |
|---|---|---|---|---|
| 1 | Archetype | YAML, `dataset/archetypes.yaml` | measurements/literature → wlc | **frozen** (v0.3) |
| 2 | Timeline | YAML, written per file by the rule (`dataset/shapes.yaml`, `dataset/lists.yaml`) | the rule → wlc | **frozen**; changed 2026-12-27 (§3, §14) |
| 3 | Workload (canonical) | JSON, `dataset/build/`, schema `dataset/schema/workload.schema.json` | wlc → the two views, oracle, grader | **frozen**; the process table frozen 2026-12-19 and filled 2026-12-20 (§4, §14) |
| 3a | Run file (view of 3) | extracted by the simulator's loader | workload file → simulator | **frozen**; changed 2026-12-19 (§4, §14) |
| 3b | Visible projection (view of 3) | extracted by the daemon's loader | workload file → daemon | **frozen**; changed 2026-12-19 (§4, §14) |
| 4 | Telemetry | JSON, internal to the daemon | daemon-internal (recorded in 7) | replaced 2026-12-19 by the process list, **frozen** (§5, §14) |
| 5 | Proposal | JSON, internal to the daemon | daemon-internal (recorded in 7) | **frozen** |
| 6 | Config schedule | JSON | daemon → simulator | replaced 2026-12-19 by the schedule of nice values, **frozen** (§7, §14) |
| 7 | Recognition log | JSON | daemon → harness | **frozen** (envelope; the `proposal` slot follows contract 5) |
| 8 | Trace | JSONL, `*.trace.jsonl(.gz)` | simulator → harness | **frozen** |
| 9 | Driver table | YAML, `daemon/driver-table/{prior,calibrated}.yaml`, schema `daemon/driver-table/schema/driver-table.schema.json` | 인지오 → daemon (config mapper) | **frozen** (format; the prior table written, it ran the first RQ0 gate; the calibrated table tuned and frozen 2026-11-26, `c99e1f67…`, it ran the second RQ0 gate; tuned again on the rebuilt tuning set, it runs the third RQ0 gate) |
| 10 | Invocation | a command line — named flags, absolute paths, an exit code | runner → daemon, runner → simulator | **frozen** (2026-09-11) |

---

## 2. Archetype — how one kind of program behaves

**Frozen (v0.3, 2026-12-07 — §14). File: `dataset/archetypes.yaml`. Read only by wlc, at compile time — the simulator never sees archetypes.**

An entry carries no scheduling values: a process's nice value and policy are the process table's (§4), the desktop record's values for the process (2026-12-20, §14).

An entry that replays its recorded threads carries `params.threads` (§14, 2026-12-07): `entry`, the entry of the stream registry `dataset/thread-streams.yaml` whose per-thread streams it replays; `deliver` and `serve`, the thread the X server's input wakes first and the input-serving thread, each a key `[process kind, rank, comm, rank]`; `cycle`, a periodic entry's reference thread, one cycle of which is its job; `program`, the binding that replays where an entry holds several (`cpu-batch`'s `kdenlive_render`); `blocks: recorded-time`, a job whose blocks end at their recorded time; `sampling` and `source`. The compiler makes one task per recorded thread from the streams (`dataset/tools/wlc/threads.py`); such an entry's pattern and its other params describe the pooled repeats and are not compiled.

An archetype is a reusable behavior template: "things of this kind use the CPU in this pattern." There are 32 (`dataset/archetypes.yaml`): the interactive applications (`office-writer`, `code-editor`, `code-editor-build-output` — the same editor while a build prints in its built-in terminal —, `mail-client`, `web-browser`, `image-editor`, `video-editor`, `video-player`, `audio-player`, `video-call`); the browser's hidden-tab renderers and a client idling beside the foreground (`renderer-hidden`; `chat-client`, Element Desktop); the batch and build jobs (`cpu-batch`, `compiler-child`, `build-orchestrator`, `module-build-orchestrator`, `module-compiler-child`, `file-archiver`, `package-upgrade`, `file-indexer`, `video-transcoder`, `incremental-backup`); the jobs measured in 14.8, whose run starts another way or that a daily timer or snapd starts (`package-upgrade-typed`, `module-build-orchestrator-typed`, `module-compiler-child-typed`, `incremental-backup-button`; `package-lists-update`, `snap-refresh`); and the desktop's session processes (`compositor-shell`, `audio-server`, `service-manager`, `message-bus`). Every value in the library records its source: every entry is measured by us in CI (`category_source: meas`, each measured value tagged with its campaign, `meas-ci:<workflow>:<campaign>`; the four entries that replay keystrokes name their stream's source, SWELL-KW, `swell-icmi14`).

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

In sentences: this archetype describes a process that computes until its job is done, measured on the programs the dataset binds to it: PyTorch's basic MNIST training example (`program: python3`, its process shown as `python`) and Kdenlive's export of a project (`kdenlive_render`, the tree in which `melt-7` does the work). Its behavior `program` is a loop: a run drawn from the bound program's measured runs between voluntary blocks, then the block that followed such a run, until `total_work` of CPU is spent, then exit; a zero block means the program ran on, so the runs either side of it are one RUN. The `program` binding chooses which tables are drawn, never the task's display name. The entry carries no job size of its own, because how *big* the job is depends on the scenario, not on the kind of program — so `total_work` and `program` are listed under `binding_params`, meaning "the timeline that uses me must supply these values"; a file binding a measured program binds its measured CPU total, the whole job. Its `lifetime: finite` says the process ends by finishing its work (whenever the scheduler lets that happen), rather than by the user closing it. `category_source: meas` records that the behavior class is what our CI measurements show: programs runnable for the whole of their job on one dominant thread. (The real entry carries three more fields this excerpt trims: `scalable`, the fields the lane-scaling compile pass may transform — none here; `validation_stats`, the campaign runs and what each observation covered; and `modeling_notes`, prose recording every modeling judgment.)

### Example B — a measured application, `code-editor` (abridged)

Before reading it, one convention that governs every number in the library: a parameter is never a bare value but a **distribution object** — `{dist, …parameters…, sampling, source}`. The `dist` field names the distribution family — `quantiles`, a measured table of ten quantiles (p1, p5, p10, p25, p50, p75, p90, p95, p99, p99.9 in integer microseconds) with its `min`, `max` and `means`, sampled by interpolation, which carries almost every value in the library; `constant` for point values — the family's parameters follow, `sampling` says how often wlc draws from it (`per-instance`: once per task; `per-task`: one draw reused across iterations; `per-iteration`: a fresh draw every loop turn), and `source` names the citation or measurement the value stands on. Nothing in the library is an unsourced number.

```yaml
code-editor:
  category_source: meas
  pattern:
    program:
      - loop:                  # one merged event stream, made explicit at compile time
          - WAIT: input
          - RUN: event
  params:
    input_run:                 # the CPU one keystroke costs
      {dist: quantiles, p: [12581, 13479, 15293, 55826, 79706, 108730, 179444, 230709, 550568, 1179716],
       min: 4494, max: 3040360, means: […], sampling: per-iteration, source: "meas-ci:interactive:2026-09-25"}
    stimulus:                  # the keystrokes replayed inside the timeline's input windows
      {stream: swell-word-c1, kinds: [key], sampling: per-task, source: "swell-icmi14:word-c1"}
    components:                # the program's own wakes, per thread comm and channel
      - comm: "gpu/VizCompositorTh"   # its wakes whose measured chain starts at a timer
        threads: 1
        wakes_per_s: 23.083
        gap: {dist: quantiles, p: [72, 111, 139, 790, 8119, 17124, 174883, 318104, 425059, 458235],
              min: 21, max: 487333, means: […], sampling: per-iteration, source: "meas-ci:interactive:2026-09-25"}
        run: {dist: quantiles, p: [19, 22, 23, 29, 42, 64, 101, 2311, 2412, 2585],
              min: 14, max: 6062, means: […], sampling: per-iteration, source: "meas-ci:interactive:2026-09-25"}
      # …seven more comms, and `residual` pooling the comms below the coverage cut
      - comm: "code"                  # the main process's wakes whose chain starts elsewhere
        channel: event
        threads: [2, 4]
        wakes_per_s: 0.15633
        gap: {dist: quantiles, p: [9, 10, 11, 19, 66, 195, 30428092, 60000816, 60004647, 99985977],
              min: 5, max: 99987596, means: […], sampling: per-iteration, source: "meas-ci:interactive:2026-09-25"}
        run: {dist: quantiles, p: [5, 5, 6, 6, 13, 76, 118, 146, 206, 291],
              min: 5, max: 581, means: […], sampling: per-iteration, source: "meas-ci:interactive:2026-09-25"}
      # …seven more event parts, and the event channel's own `residual`
  lifetime: segment-bound
  binding_params: []
```

In sentences: this archetype describes one application a human is actively using — Visual Studio Code, measured in our CI campaign with a TypeScript project open (`meas-ci:interactive:2026-09-25`). Its program is a loop of "wait, then do a short burst of work", and the waits come from two sources the compiler merges into one explicit event stream per task: the **stimulus**, a recorded keystroke stream (`swell-word-c1`, from the SWELL-KW dataset, `swell-icmi14`) of which a contiguous slice is replayed inside each of the timeline's input windows, each keystroke a wake on the task's input channel and a run drawn from `input_run`; and the **components**, the program's own threads waking — per thread comm, a measured rate (`wakes_per_s`), the gap between wakes and the run after each — each wake a WAIT with no deadline: on the task's timer channel where the measured wake's chain starts at a timer interrupt, and on its event channel (`channel: event`) where it starts elsewhere — the measurement's input, another process, a kernel thread — each channel holding its components and its own `residual` (2026-10-31, §14). Like `cpu-batch`'s tables, these `params` are **distributions, not constants**, and `sampling: per-iteration` means wlc draws a *fresh* value for every wake (that's why a compiled editor program is thousands of concrete numbers, one run per wake, §4). `lifetime: segment-bound` means this process ends when the "user" closes it — at a time pinned in the timeline — rather than by finishing. And note what an archetype *never* fixes: the task's process name. Its components name the program's threads; the timeline names the process — `code` in the core set, `text-editor` in the familiarity ladder's tier-4 files that rename the editor — and both bind this same behavior; that separation of name from behavior is what several experiments are built on.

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

**Frozen; the process table filled and the ground truth rewritten 2026-12-20 (§14). Files: the 5,618 the rule gives (`dataset/README.md`), one compile mode, single-lane, since 2026-10-09 (§14). None is committed or kept: `dataset/build.manifest.json` pins each by its hash, and `make -C dataset files ONLY=<id>` writes one into `dataset/build/shapes-single/` and holds it to its hash. The examples are of the set the rule's files replaced on 2026-12-27 (the tag `dataset-before-14.9`); the form is the same. Schema: `dataset/schema/workload.schema.json`. Produced by wlc.**

This is the file at the center of everything — everything soft in the two contracts above (distributions, archetype references, sugar) resolved to hard numbers. One file has five top-level keys — `meta`, `ground_truth`, `focus`, `processes` and `events`. `processes` is the process table (below): every listed process, each named by its `pid`. Every thread is one task, its `arrive` naming its process by `process`; the `focus` intervals name the process holding the focus by `pid`. *No experiment component reads the whole file*: each consumer gets a derived view containing only its slice.

### Example A — `meta` and `ground_truth` (real, from the compiled `c2-p1a`)

```jsonc
"meta": {
  "id": "c2-p1a",
  "derived_from": "dataset/timelines/coreset/c2-p1a.timeline.yaml@9707f13…",
  "sampled": { "seed": 201, "archetypes": "archetypes.yaml@e3f6025…" },
  "duration_us": 99435000
},
"ground_truth": [
  { "pid": 2485, "entry": "train-editor", "label": "waited for" }
]
```

In sentences: `meta` is pure provenance — which timeline produced this file, sampled from which library with which seed, each file named by the git blob hash of its content (`git hash-object`; the two above as built at this writing — each moves whenever its file's bytes do) — so any number anywhere in the file can be traced to its origin, and the file's length, the timeline's `meta.duration`, in integer **microseconds** (99435000 µs = 99.435 s — all times in this format are integer microseconds, everywhere). `ground_truth` holds one record per job: the `pid` of the job's first process, the job's entry of the lists (`dataset/lists.yaml`), and its label, which the compiler writes from the entry's start by the ground-truth criteria (`workload/ground-truth-criteria.md` §3) — `waited for` where the start is the user's action, a command typed or a button pressed, and `can be put off` where it is a mechanism, a service, a timer or a program's automatic feature. The training run of `c2-p1a` is typed in the editor's built-in terminal, so it is waited for; Tracker's index, which takes its place in `c2-p1b`, is started by its user unit, so it can be put off. An application has no record: what is in front is read from `focus`. No timeline writes a label by hand, and a file carries no segment of mode or attributes. This is the answer key: only the ground-truth condition and the harness read it; the simulator does not. `focus` (2026-10-11, §14) is the timeline's focus track carried through compilation — `[{"t_start": 0, "t_end": 99435000, "pid": 2468}]` for this file, VS Code's main process — the pinned intervals over which one process holds the window focus, in time order, never overlapping, empty when no window holds it; for a replayed application the process the X server delivers input to. It is not part of the answer key: the LLM and the rules are shown it (§5).

### Example B — two `arrive` events showing two kinds of task

```jsonc
// (1) An interactive, segment-bound task — the editor (from c2-p1a). Its program is a
//     long flat list of concrete numbers; every value was drawn at compile time.
{ "op": "arrive", "t": 0, "id": "editor", "name": "code", "process": 2000, "depart": 99435000,
  "program": [
    { "op": "WAIT", "channel": "timer:editor" },
    { "op": "RUN",  "us": 22 },
    { "op": "WAIT", "channel": "timer:editor" },
    { "op": "RUN",  "us": 250 },
    // …11,342 more WAIT/RUN pairs — 10,817 more on timer:editor, 525 on input:editor —
    //   each RUN a fresh draw
    { "op": "WAIT", "channel": "timer:editor" }
  ] }

// (2) An orchestrator — `make` driving 2,908 object jobs of six processes each (from c1-compile).
{ "op": "arrive", "t": 2000000, "id": "build", "name": "make", "process": 3100, "fork_cap": 48,
  "program": [ { "op": "RUN", "us": 229 },  { "op": "FORK" } /* ×6 */,
               { "op": "RUN", "us": 1564 }, { "op": "FORK" } /* ×6 */,
               /* …2,906 more jobs… */
               { "op": "WAIT", "channel": "children:build" }, { "op": "EXIT" } ],
  "spawn_table": [
    { "id": "build.j1.sh", "name": "sh",
      "program": [ { "op": "RUN", "us": 848 }, { "op": "WAKE", "target": "build.j1.gcc" },
                   { "op": "WAIT", "channel": "job:build.j1.sh" } /* …three more runs, the last followed
                   by a WAKE to each member… */, { "op": "EXIT" } ] },
    { "id": "build.j1.gcc", "name": "gcc", /* … */ },
    { "id": "build.j1.cc1", "name": "cc1",
      "program": [ { "op": "WAIT", "channel": "job:build.j1.cc1" }, { "op": "RUN", "us": 476877 },
                   { "op": "WAKE", "target": "build.j1.gcc" }, { "op": "WAIT", "channel": "job:build.j1.cc1" },
                   { "op": "EXIT" } ] }
    // …then build.j1.as, build.j1.fixdep, build.j1.rm, and the same six for every further job:
    //   17,448 fully-written entries in all
  ] }
```

Every `arrive` names the listed process its thread belongs to by `process`, a `pid` of the process table; the example's numbers are illustrative. A spawn-table entry names none: it is a child started mid-run, which follows the listed process of the task that spawns it (§7). No task record carries a scheduling value: a process's nice value and policy are the process table's.

In sentences, one per task: **(1)** the editor arrives at time zero and will be forcibly removed at exactly t = 99.435 s (`depart` present = segment-bound — the "user" closes it). Its program alternates "wait for a wake on one of my channels" with "compute for exactly this many microseconds" — 22 µs, then 250 µs, and so on; the variety that was a distribution in the archetype is now literal numbers. Most of its wakes are its measured components' (§2, Example B), 10,740 on `timer:editor` and 28 on `event:editor`; 525 are keystrokes on `input:editor`. The program ends with one WAIT more than it has wakes: after its last wake it waits again on that wake's channel — for a measured entry usually its timer channel: in the core set 95 of the 103 measured tasks end so, 5 on their event channel and 3 on their input channel — and it is the depart that removes it, not the program's end. Every segment-bound program ends so, blocked — on a trailing WAIT, a trailing TIMER whose tick falls at or past the depart, or an unbounded LOOP — and every task without a pinned depart, top-level or spawned, ends with `EXIT`; the canonical lint holds both (2026-10-15, §14). **(2)** `make` arrives at t = 2 s carrying a `spawn_table` of 17,448 entries, each a complete program already sampled: 2,908 object jobs — the Linux kernel's defconfig built whole — of six member processes each (`sh`, `gcc`, `cc1`, `as`, `fixdep`, `rm`, ids `build.j<n>.<member>`). Within a job the members wake one another in the job's parent-child order — `sh` runs first, every other member waits on its own `job:` channel until woken, and a member that has done its work waits until `sh` ends the job — and each member's CPU is drawn from its (role, step) table measured on that build (`meas-ci:build:2026-09-18`). For each job make runs one dispatch step and FORKs the job's six members from the table, but never more than `fork_cap` — 48, the build's parallelism cap of 8 times six — are alive at once: eight object jobs in flight, `make -j8`. Which children exist is fixed in the file; *when* each one gets to start depends on how the scheduler treats the family. After its last FORK make waits on `children:build`, and then EXITs. In force since 인경민 agreed to it verbally (proposed 2026-10-16, recorded 2026-10-31, §14): the executor completes that WAIT when every child make spawned has ended — and without blocking, with a zero-wait `ready` line, if none is live when make reaches it. Note also (2) has no `depart` and its children end in `EXIT`: those are the other two lifetime classes, finite and spawned.

### Example C — a `wake` event (the other, and only other, event kind)

```jsonc
{ "op": "wake", "t": 2090485, "channel": "input:editor", "target": "editor" }
```

In sentences: at exactly t = 2.090485 s, a keystroke arrives for the editor — its first in `c2-p1a`. If the editor is currently blocked in a `WAIT` on channel `input:editor`, it becomes runnable and its next `RUN` burst begins competing for CPU. Every wake is pinned to an absolute time: `c2-p1a` holds 11,293 — 525 keystrokes on `input:editor`, the pre-sampled trace of the simulated human's hands replayed from a SWELL-KW recording, and the editor's own measured wakes, 10,740 on `timer:editor` and 28 on `event:editor` — so that every experimental condition faces the identical user and the identical program. Across the core set a file holds from none (seven files) to 1,370,845 (`c6-dual`).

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

- **The session.** Every user-space process of the session with nothing opened, 103, under the `pid` the desktop record shows, from the file's start. A process with no command line, a kernel thread, is not listed. A session entry's task (`compositor-shell`, `audio-server`, `service-manager`, `message-bus`) is the session process whose wakes it carries.
- **An application.** Each process its draws list as an entry is a listed process, and each one they list as a child is a child started mid-run. A process carries its counterpart's name, command line and values from the desktop record, its parent by the measurement's tree; a process with no counterpart carries the measurement record's command line, cut at 200 characters. The application's first process starts under the process the dock's click starts it under, `gnome-shell`.
- **A job.** Its first process carries the desktop record of its entry's start: its name, command line and values, and its ancestors up to the session — or, typed in an editor's built-in terminal, up to the editor — each a listed process with no thread. A terminal and its shell are open from the file's start, an editor's built-in terminal closing with the editor; every other process of a start — the two `sudo` of a typed upgrade, a mechanism's processes — starts with the job (2026-12-30, §14).
- **`pid`.** The session's processes keep the record's. Every process that starts after them is given a number greater than the session's greatest, in the order of start within the file, a parent before its child; processes that start at one instant in the timeline's order of tasks.

### The two derived views

**Frozen 2026-09-06. These views are not files the dataset builds — each consumer's own loader extracts its view from `*.workload.json` and discards the rest at the parse boundary. The dataset tree stays consumer-agnostic: it builds the raw canonical files and no view.**

**Run file** (`simulator` input): the workload minus everything the simulator must not see — `ground_truth` gone, `focus` gone (the scheduler does nothing with it), `meta` reduced to the id and the file's length. Structurally it is the `events` list and the process table (below):

```jsonc
{ "workload_id": "c2-p1a",
  "duration_us": 99435000,             // the file's end (2026-12-31, below)
  "processes": [ /* the process table */ ],
  "events": [ /* exactly the arrive and wake events of Example B and C */ ] }
```

**Visible projection** (`daemon` input): what a recognizer is entitled to know — names, counts, *pinned* lifetime times, each task's `declared_class`, a fact as public on a real machine as the process name (`/proc`, `sched_getattr`), and each task's pinned focus intervals (2026-10-11, §14), as public as the focused window. No programs, no burst durations, no labels, and no archetype — the canonical file carries no archetype id at all. From `c1-compile`:

```jsonc
{ "workload_id": "c1-compile",
  "tasks": [
    { "name": "code", "declared_class": "normal", "t_arrive": 0, "t_depart": 1717000000 },
    { "name": "code", "declared_class": "normal", "t_arrive": 0, "t_depart": 1717000000,
      "focus": [ { "t_start": 0, "t_end": 1717000000 } ] },
    /* 13 more `code` entries as the first: VS Code's processes, 15 in this file */
    { "name": "make", "declared_class": "normal", "t_arrive": 2000000,
      "children": [ { "name": "as",     "declared_class": "normal", "count": 2908 },
                    { "name": "cc1",    "declared_class": "normal", "count": 2908 },
                    { "name": "fixdep", "declared_class": "normal", "count": 2908 },
                    { "name": "gcc",    "declared_class": "normal", "count": 2908 },
                    { "name": "rm",     "declared_class": "normal", "count": 2908 },
                    { "name": "sh",     "declared_class": "normal", "count": 2908 } ] }
  ] }
```

In sentences: the projection says fifteen processes named `code` exist from 0 to 1,717 s (their depart is pinned, so the projection may know it), VS Code's main process holding the window focus throughout, and a process named `make` appears at 2 s with no known end (it's finite — when it ends is a scheduling outcome, so the projection *cannot* contain it). The `children` entry handles spawn tables: *which* children `make` will create is compile-time knowledge — six names, 2,908 processes each, 17,448 in all — so they are visible, grouped by name and class with their counts and attributed to their parent's lifetime; *when* each individually starts and stops is emergent and therefore absent. This is what lets a recognizer see the `{code, make, sh×2908, gcc×2908, cc1×2908, as×2908, fixdep×2908, rm×2908}` swarm that reads as "compile," without leaking any behavioral ground truth. Top-level tasks are **one entry per canonical task instance, never folded**: `c1-browsing`'s `chrome` entries — eleven of the browser's processes and its four hidden-tab renderers, each renderer a task of its own — are fifteen entries with their own pinned times, and it is the telemetry builder that aggregates them into `chrome × 15`. Only `children` carry a `count`, because a spawn table's children have no pinned times of their own. A replayed application (2026-11-29, §14) is **one entry per process** of its `processes` list, under the process's recorded name, with its class, its pinned times and the focus intervals that name it, and its thread tasks give no entry: VS Code's tree shows as its processes, sixteen in a repeat, fifteen of them named `code`, and none of its hundred-odd threads. A child process (2026-12-05, §14) is folded by name and class into the `children` of the entry it names, as a spawn table's children are: Writer launched mid-file shows `soffice.bin` and `oosplash` with its launch's `sh`, `sed`, `grep` and the rest counted under `soffice.bin`; Déjà Dup shows `deja-dup` with `gpg × 18`, `duplicity × 8` and the rest of its job under it; a Kdenlive render's `kdenlive_render` is an entry of its own from the render's start.

**The file's end (2026-12-31, §14).** The run file carries `duration_us`, the workload's `meta.duration_us`, and that is where the file ends for the daemon, the simulator and the harness alike. A run covers `[0, duration_us]`: a segment-bound task departs at its `depart`, nothing is written after the end, and a schedule entry stamped at or after it is ignored, with no line (§7). Until this date the simulator and the harness took the end as the file's largest pinned time — the latest arrival, depart or wake. In the files of the rule a file with no application in front pins nothing after its job's start: `none--train-terminal--alone` is 1,454 s long and its largest pinned time is 60 s, the instant the job starts, so the run was over before any answer of an LLM could arrive.

**Frozen 2026-12-19 (§14).** The run file also carries `processes`: the simulator reads each record's `pid`, `ppid`, `nice`, `policy` and times, and each thread's `process`. The daemon's view is the process table whole with the `focus` intervals, and nothing of the threads, the programs or the children started mid-run; §5's list is built from it and from the simulator's record. One condition, the ground truth, also reads `ground_truth`, each job's `pid` and label; no other condition reads it (2026-12-29, §14).

---

## 5. The process list — what the LLM and the rules are shown

**Frozen 2026-12-19 by 인지오's decision (§13, §14). It replaces the telemetry frozen 2026-09-06. The list never crosses a tree boundary as a file of its own: the daemon builds it from the process table (§4) and the simulator's record. The wording the LLM is sent and the form of its answer are the daemon's (인지오's sub-task 14.10). The example is illustrative, as §4's process table is.**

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

**(4) What is left out.** A child started mid-run (§4) — `make`'s compilers appear in no snapshot; the threads of a process; CPU usage and run time; `ground_truth`.

**(5) When a process has ended.** A listed process has ended when its last thread and the last child it started mid-run have ended. It is closed by the user, at its `t_depart`, or ends on its own, when its work is done; either way it is in no later snapshot. While a child it started mid-run still runs, a process stays listed. A listed process has not ended while a listed process below it has not (2026-12-29, §14): the processes a job is started under that have no thread of their own — `/bin/sh /usr/lib/apt/apt.systemd.daily install` above `unattended-upgrade`, the two `sudo` above `apt upgrade` — end with the job. This is design; it stands for a parent that waits for what it started. Every process's ancestors are therefore in every snapshot the process is in. In the dataset the rule moves the end of such processes alone: a job's process that has a thread and a listed process below it — the upgrade's, above the module build — waits for that process in its own program and ends after it. A listed process with no thread that is there from the file's start — a terminal, its shell, a session process the file gives no work — has not ended before its `t_depart`, or before the file's end where it has none.

**(6) The query points.** A snapshot is made, and a question asked, whenever the list or the focus changes: a listed process starts, a listed process ends — closed by the user or ended on its own, alike — or the focus moves. Everything that happens at one instant makes one snapshot. Nothing else makes one: no timer, no periodic question. Under a condition where a process's value rests on nothing that another process's end changes — the Linux default, the whole-app focus rule, the CachyOS catalogue, the combined rule and the ground truth — a question at a process's own end changes no value, and the query points are those the file fixes: a start, a close by the user, a move of the focus (2026-12-29, §14).

**(7) How the daemon knows who has ended.** When a process ends on its own is an outcome of scheduling, so the daemon cannot read it from the workload file. It reads it from the simulator: the simulator is run under the schedule written so far, and its record says which processes have ended, and when, before the next query point — one `process_end` line for each (§9; 2026-12-29, §14). The daemon and the simulator therefore take turns — ask, run, read, ask again — and §1's statement that the daemon finishes before any simulation starts no longer holds. Neither the simulator nor the schedule's form is changed by this: the simulator is run again from the start each time, which is sound because a run's record up to an instant depends only on the schedule's entries up to that instant (§7, **Causality**). Two things follow. The snapshots of one file can differ from condition to condition, since a job ends sooner under one schedule than under another; and so can the query points, in their times and in their number. The daemon and the simulator take turns under the two LLM conditions alone: the five conditions of rule 6 need no record, and the daemon writes each one's schedule whole before the simulator is run once.

## 6. Proposal — what the recognizer answers

**Frozen 2026-09-07, together with the driver table (§10). Like telemetry, the proposal is internal to the daemon — the recognizer's raw answer before validation, preserved verbatim inside the recognition log.**

```jsonc
{
  "reasoning": "code is a programmer's editor and holds the focus. python arriving
                beside it is most plausibly a training or data job the developer
                started deliberately, so it is wanted background work —
                it should be throttled below the editor, not deferred outright.",

  "situation": "Development with a user-initiated training run",

  "system": {
    "mode": "ml-train",
    "background_wanted": true
  },

  "subsystems": {
    "cpu_scheduler": {
      "algorithm": "MLFQ",
      "params": { "num_queues": 3, "timeslice_us": 10000, "timeslice_growth": 2, "boost_interval_us": 100000 },
      "batch_bandwidth_cap": 0.15
    }
  }
}
```

In sentences: the proposal has four parts with sharply different fates. `reasoning` is mandatory prose — the model must explain its reading *before* concluding; it flows to the recognition log only. `situation` is a one-line human summary, same destination. `system` is the heart of the contract: the machine-readable claim about the world, in the closed shared vocabulary fixed by `recognition-vocabulary.md` — exactly one `mode` from the 16-entry menu plus the boolean `background_wanted`. It is subsystem-neutral: a power-management driver could act on this very same block. `subsystems` is a namespace of per-consumer suggestions — this project only ever fills `cpu_scheduler` — and it is the *least* trusted part: depending on the condition it is ignored entirely (`llm_vocab` and every non-LLM condition: only `system` is used, and the driver table picks the configuration), consulted for the algorithm choice only (`llm_algo`), or taken in full (`llm_full`). **The read scope is applied before validation, and the validator's five rules run on the composed configuration — the thing the simulator will receive — not on the raw block.** Under `llm_algo` the block is `{ "algorithm": … }`; any other field in it is unread and stays in the log. Only under `llm_full` is the raw block itself what gets validated. Without this rule an `llm_algo` answer carrying only `algorithm` would fail rule 2 (exact `params`) whenever it disagreed with the row — the one case in which the condition differs from `llm_vocab` at all. The model may never invent vocabulary: an unknown mode, attribute, or subsystem key is rejected by the validator, full stop.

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

One step of nice is a factor of about 1.25 in weight: "each unit of difference in the nice values of two processes results in a factor of 1.25 in the degree to which the scheduler favors the higher priority process" (`man-sched`). An `idle` thread has the weight 3 (`WEIGHT_IDLEPRIO`; `linux-sched-sched-h`, `linux-sched-core`) and stands in the same queue as the others. It is preempted when a `normal` thread wakes, and does not preempt one when it wakes itself: "Preempt an idle entity in favor of a non-idle entity (and don't preempt in the inverse case)", "BATCH and IDLE tasks do not preempt others" (`linux-sched-fair`, v7.0). This replaces the strict band of `declared_class: idle` (§4), under which an idle task ran only while no task of another class was runnable.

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
      "set": [ { "pid": 262,  "clause": "origin:system-service" },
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

In sentences: the record holds what happened at each query point and nothing that can be made again. `setting` is the condition's setting — a rule's knobs; an LLM condition's model, effort, the number of the asking, and the delay its answers were given, `measured` or a number of microseconds. `complete` says whether the schedule beside it is whole: always true under the five conditions written in one step, and under an LLM condition true only at the last step of the loop (§11). Each entry of `queries` carries the query point's time, the number of listed processes and the focus of its snapshot, and `entry`, the place in `schedule` of the entry it made, or `null`.

**No snapshot, no prompt, no answer.** A snapshot is made again from the workload file and the trace by §5's rules. What an LLM was sent, the answer as it came and its one-line reading are in the store of answers, one JSON line per answer under `key`; the record names the line and repeats none of it. The schedule carries no provenance (§7): the record is where a value's history is.

**A rule condition** — `focus_rule`, `catalogue`, `combined_rule`, `ground_truth` — lists in `set`, for each element of the entry it wrote, the process and what decided it: the clause of `daemon/combined-rule.md` (`origin:interactive-shell`, `origin:system-service`, `name:<entry>`, `focus`, `none`), the catalogue's rule and its type, or the label. `linux_default` asks nothing and has no query.

**An LLM condition** — `llm_nice`, `llm_two_answers` — carries the store's `key`, the call's `stop_reason`, the three times, and `faults`: one element for each thing the check did to the answer — a nice value brought into range, with `from` and `to`; an element left out because its value is not an integer or its `pid` is not in the snapshot the question was asked on; a `pid` named twice, the later standing. Where the query made no entry, `why` says so: the answer could not be read, in which case `faults` holds why; the answer changed no value; the answer to a later question had been applied (§7, **Time**); the answer arrived after the file's end; or, in the record of a step before the last, the step ended before the answer arrived. An answer that names no process is no fault.

**What the harness reads from it:** how many questions a condition asked and when; how long the answers took; how many answers could not be read, and how many values were brought into range or left out. The count of elements that fell on an ended process is in the trace's `config_applied` lines (§7); under the five conditions written in one step it has no meaning, an element for an ended process being the ordinary case there (§5, rule 6).

---

## 9. Trace — what happened, written down

**Frozen 2026-08-28. Flows simulator → harness — the simulator's only real product: an append-only log of everything that happened, from which the harness computes every metric after the fact; the simulator itself computes no statistics.** (As with every frozen contract: not untouchable — if implementing it surfaces something awkward, propose the change rather than deviating quietly.)

The format is **JSONL** — one JSON object per line, lines ordered by `t`, ties resolved by the simulator's deterministic tie-break rule. All times integer microseconds. Traces may be gzipped on disk (`*.trace.jsonl.gz`); the harness streams either. Same workload events + same config schedule ⇒ byte-identical trace — this doubles as the reproducibility test and the golden-trace regression net.

The first line is a header identifying the run:

```jsonc
{"event":"meta", "workload_id":"c1-office", "condition":"fixed",
 "sim":"simulator@<version-or-commit>", "schedule_entries":1,
 "base_slice_us":700, "context_switch_us":2}          // the run's settings (§7, The record)
```

Then **nine runtime event types**, and nothing else the harness and the daemon read (the lines below are illustrative, drawn from several runs):

```jsonc
// task lifecycle — arrivals included even though file tasks' arrivals are in the
// input, because spawned children's start times are EMERGENT and belong here:
{"event":"task_arrive", "t":2000000, "task":"build",       "source":"file"}
{"event":"task_arrive", "t":2000229, "task":"build.j1.sh", "source":"spawn", "parent":"build"}
{"event":"task_end",    "t":2489483, "task":"build.j1.sh", "reason":"exit"}      // or "depart"
//   (c1-compile, §4: make's first FORK follows its 229 µs RUN; job 1's six members run one
//    after another, 489,254 µs of CPU, so its sh ends no earlier than 2,489,483)

// a listed process (§4) that has ended, whatever ended it (2026-12-29, §14) — the one line the daemon reads:
{"event":"process_end", "t":93412700, "pid":3100}

// readiness — the moment a task becomes runnable, with why:
{"event":"ready", "t":10000, "task":"editor", "cause":"wake"}
//   cause ∈ arrive | wake | sleep_end | timer_tick | fork_slot

// lane occupancy — who held the CPU, from when to when, and why it ended:
{"event":"run_start", "t":20000, "task":"editor"}
{"event":"run_end",   "t":23000, "task":"editor", "reason":"block", "blocked_on":"wait"}
//   reason ∈ block | preempt | exit | depart;  blocked_on ∈ wait | sleep | timer | fork_slot

// one line per periodic job:
{"event":"deadline", "t":15625, "task":"game.chain.1", "due":16667, "met":true, "slack_us":1042}

// each config-schedule entry taking effect — from 2026-12-19 the line is
// {"event":"config_applied", "t":…, "index":…, "ignored":[…]} (§7, The record; §14):
{"event":"config_applied", "t":60450000, "index":1, "algorithm":"MLFQ", "provenance":"unmodified"}

// a timer wake dropped, at its own time: it came while its task already held one on that timer channel
// (2026-10-31, §14); the WAIT and RUN compiled for it pass later with no line
{"event":"wake_drop", "t":1250000, "task":"editor", "channel":"timer:editor"}
```

Why `ready` is its own event — the one non-obvious call: for interactive work, the number that matters is *per-stimulus* latency, keystroke → service: from the keystroke's wake event in the input file to the start of the service of the WAIT it completes, the `run_start` after that WAIT's `ready` line, or the line itself when it falls inside the task's occupancy. The harness cannot reconstruct that service from the input file, because it is emergent: a keystroke queued while the task is mid-burst completes its WAIT at a different moment than the wake event's timestamp, and the scheduling delay after it, `run_start − ready`, is a second number the line gives, and `sleep_end`/`timer_tick`/`fork_slot` readiness times all depend on scheduling. Emitting readiness explicitly means the harness never re-implements simulator semantics — the class of bug that produces silently wrong papers. The same logic puts spawned children's `task_arrive` in the trace: fork times are emergent, and "how fast did the build fan out" reads straight off it.

How every measure maps (2026-12-31, §14; the definitions are `harness/metrics.md` §4's):

| Measure | Computed from |
|---|---|
| The response to a keystroke | the service start of the input-serving thread's k-th `ready(cause=wake)` line on its own input channel (its `run_start`, or the line inside an occupancy) − the k-th keystroke's wake time in the workload file |
| The response to an application's other outside events | the same on its `app:` channel: the k-th `ready(cause=wake)` line of the thread that waits on its own `app:` channel, against the application's k-th `app:` wake in time order |
| A late cycle — a video frame, an audio cycle | the thread's k-th cycle starts at its k-th `cycle:` wake in the workload file and is due at the (k+1)-th; it completes when the thread reaches its (k+1)-th `cycle:` WAIT, at its `run_end(reason=block, blocked_on=wait)` there or at the `ready` line where the wake was already held |
| A job's time to finish | the `process_end` line of the job's first process − that process's `t_arrive` |
| The elements that fell on an ended process | the `ignored` of the `config_applied` lines |

**A process's end** (2026-12-29, §14). The simulator writes one `process_end` line for each listed process that ends, at the instant it has ended by §5's rule 5: the latest of the end of its last thread, of the last child it started mid-run and of the last listed process below it; or its `t_depart`, where the user closes it. A process with no thread that is there from the file's start has no line before its `t_depart`. A process that lasts to the file's end has no line. The line follows the `task_end` that brought it about, and where several processes end at one instant a process's line comes before its parent's. A `task_end` names a thread or a child by its string id; whether a process has ended is an outcome only the simulator holds — it has the process table and each thread's `process` for the values — so it is written here, and the daemon works out nothing from `task_end` lines. The daemon reads no other line of the trace.

Two rules complete the contract; the second describes the project before the change of direction, and its definitions of a periodic job and of starvation are no measure of `harness/metrics.md` since 2026-12-31. **The harness set is closed**: the ten event types above, the header with them, are what the harness reads — but anything the simulator wants to emit for its own debugging is welcome under an `x_`-prefixed event name (`{"event":"x_mlfq_boost", …}`); the harness ignores the prefix wholesale, so diagnostics need no schema negotiation. And **two definitions live with the metric definitions**, not with this format — fixed 2026-09-08 in `harness/metrics.md`: what "a periodic job completes" means (§6.2 there: job k starts when tick k is consumed and is due at tick k + period; a single-stage task's job completes when the task next reaches its TIMER; for a WAKE chain the frame completes when the tail stage ends the iteration that tick's consumption started, which the harness reconstructs from the run file, so a chain head's `deadline` line measures the head stage alone; a TIMER reached after ticks have passed consumes the latest and skips the others, each a job that missed — the skip rule of §4, which the reference simulator runs since its stage Y, 2026-10-23), and that starvation is measured from `ready`, never from arrival (§6.1 there: a task sleeping voluntarily is not starving). The `deadline` line is emitted per TIMER task — in the game chain that is the head, `game.chain.1`, as the example above shows.

---

## 10. Driver table — what the mapper looks up

**Frozen 2026-09-07 (the format). Files: `daemon/driver-table/prior.yaml` (written in Phase 6) and, once tuned, `calibrated.yaml`; schema `daemon/driver-table/schema/driver-table.schema.json`; lint `daemon/tools/lint.py` (CI: `daemon` workflow). Authored by 인지오; read by the daemon's config mapper.**

The table turns an accepted situation reading into a scheduler configuration. It is keyed by `(mode, background_wanted)` — 32 rows, every combination present. One row, from a prior table (values illustrative):

```yaml
role: prior                       # prior | calibrated
rows:
  - mode: ml-train
    background_wanted: true
    batch_bandwidth_cap: 0.30     # per row — the attribute's decision, shared by every entry
    default: MLFQ                 # what every system-only condition receives
    justification: "A training run the user started should progress but never take the editor's slice."
    sources: [ostep]              # references.md ids the row's judgement rests on
    entries:                      # one to four, one per algorithm
      MLFQ:
        params: { num_queues: 3, timeslice_us: 10000, timeslice_growth: 2, boost_interval_us: 100000 }
        basis: theory             # theory | schema-default | tuned
        justification: "Interactive editor plus one CPU-bound job is MLFQ's home case."
        sources: [ostep]
```

In sentences: a row says what the situation *wants* (the cap) and what the driver *does on its own* (the default), and then lists what each algorithm would be configured as in that situation. Which entry a condition receives depends only on how much of the recognizer's answer the condition reads: `random`, `shipped_catalogue`, `strongest_name_table`, `llm_vocab`, `oracle` and `oracle_attribute_flipped` read `system` only and receive the row's **default** entry — the invariant that makes the executor byte-identical across those conditions at the table as well as in the simulator. `llm_algo` additionally reads the algorithm the model named and receives **that algorithm's entry** from the same row; if the row has no such entry, the mapper composes one from the config schema's defaults for that algorithm with the row's cap, bounding as it composes — LOTTERY's `batch_share` becomes `min(schema default, cap)` — so the composed configuration is legal as built and the schedule entry is `unmodified` (the model proposed nothing about the share, so `clamped` would misattribute mapper arithmetic to the recognizer). Nothing is rejected on this path, and on the calibrated table, which the lint requires to be full, it is never taken; it exists for the deferred vocabulary-gap arm. The composed configuration — `{algorithm, params, batch_bandwidth_cap}` — is what the validator checks and the simulator receives.

The two tables are instances of one schema and differ by `role`. The **prior table** is written from theory before any measurement: exactly one entry per row, `basis: theory`, one sentence of justification on the row and on the entry. It ran the first RQ0 gate and serves as the baseline of RQ5's fragility check; `llm_algo` does not run on it. The **calibrated table** is tuned per row on the disjoint driver table tuning set (workload building plan §4): all four entries present (lint-required), `basis: tuned` where the search moved a value, and its `default` is the algorithm whose tuned entry scored best. A point whose run fails a guard or holds a wait over 30 s on any scored file of the tuning set is out of every row's pick, so "scored best" is read over the points that pass on every scored tuning file. It ran the second RQ0 gate and, tuned again on the rebuilt tuning set, runs the third RQ0 gate and every reported result. Because the calibrated default is by construction the best-scoring algorithm on the driver table tuning set, `llm_algo` cannot beat `llm_vocab` there when the situation reading is correct; the delegation rung is therefore scored as algorithm-choice accuracy against the default plus the cost of delegation (research-proposal §4.6).

A table derived from another beside it for a reporting line of an experiment spec carries `variant_of: <the base's file name>` — the RQ0 gate spec's cap band reads three, `prior-floor-0.2.yaml`, `prior-floor-0.333.yaml` and `prior-floor-0.5.yaml`, `prior.yaml` with every unwanted row's cap moved to a wanted value and nothing else changed (sub-task 10.1). The lint checks the base is beside it and skips the byte-identical pair check on it, the pair's collapse being what the line measures.

What the lint enforces, beyond the schema's shape: all 32 rows present, none duplicated; the default names a present entry; each entry's `params` are exactly its algorithm's fields, in range (the machine-readable field lists live in `daemon/tools/drivertable/config_schema.py`, the first importable copy of `recognition-vocabulary.md` §2 — the daemon's validator should import it, not re-type it); the cap is `null` or within 0.05–0.95; LOTTERY `batch_share ≤ cap`; a justification on every row and on every entry whose `basis` is not `schema-default`; the prior table carries exactly one entry per row and the calibrated table four; every id in a `sources` list is a heading in `docs/references.md`, and on the prior table every row and every `basis: theory` entry carries a non-empty `sources` list (added 2026-09-09: a judgement in the table rests on a reference, as the dataset's `source` tags do); and, per mode, the `wanted=true` and `wanted=false` rows must not compose to byte-identical default configurations — identical is a bug, and it is the case that would make a C2 pair's gap zero for reasons unrelated to recognition. On the calibrated table a mode's two rows may compose identical when both carry the optional row field `identical_pair` with the same case, the statement that the attribute showed no effect on that mode on the driver table tuning set: `no-scored-term` (neither row's tuning files carry a term), `no-gain-past-the-floor` (on neither row does the best point beat the boot default by the floor) or `the-same-tuned-point` (both rows moved, to the same configuration); the row's `justification` carries the sentence the tuning tool writes from it. The field is allowed on the calibrated table alone, fails on a row whose pair is not identical, and changes nothing the mapper composes — in force since 2026-11-22, 인경민 and 박이안 having agreed (§14). How far apart is far enough is a research judgement and stays with the pair review.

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
| **frozen** | the format is fixed by ratified decision and changing it is a team decision with a changelog entry; where a consumer exists, real files conform and a schema or CI enforces it — enforcement follows the first consumer, it is not a precondition of the freeze |
| **draft** | the intended shape is agreed at the level shown here, but the exact schema awaits a named decision (no contract is in this state today) |
| **schema** | a machine-checkable description of a format (like `workload.schema.json`) — validation, not documentation |
| **view** | the slice of the workload one consumer may see, which its own loader extracts from the canonical file (run file, visible projection) |
| **binding** | a timeline attaching a concrete process name and scenario-specific values (like `total_work`) to an archetype |
| **query point** | an instant at which the list or the focus changes — a listed process starts, a listed process ends, or the focus moves — and a question is asked (§5, rule 6; frozen 2026-12-19). Before that: a pinned set change in the visible projection, the set the name→count multiset with the focus holder |
| **snapshot** | what the LLM and the rules are shown at one query point: the listed processes running then, one line each, and the process holding the focus (§5; frozen 2026-12-19). Before that: one telemetry message, the live process names with counts |
| **focus holder** | the process holding the window focus, by `pid`; `null` when no window does (§5, rule 3; frozen 2026-12-19). Before that it was given by name. From the timeline's `focus` track, through the canonical file's `focus` list (§3–§5) |
| **listed process** | a process whose start is fixed in the workload file, with a record in the process table and a `pid`: an application's processes, a job's first process, and every ancestor of either up to the root (§4; frozen 2026-12-19) |
| **child started mid-run** | a process whose start is an outcome of scheduling — a spawn table's entry, a process the program's progress starts. It has no `pid`, is in no snapshot and in no schedule, and follows its nearest listed ancestor (§4, §7; frozen 2026-12-19) |
| **telemetry shape** | what the daemon shows of the set: `focus` (the multiset with the holder) or `names` (the multiset alone); a flag of the invocation (§11), a field of the log (§8), an axis of every experiment |
| **pinned / emergent** | times fixed in the workload file (arrivals, wakes, user-closes) vs. times that depend on scheduling (finite-task exits, spawn starts) |
| **closed vocabulary** | a fixed menu of allowed values (modes, attributes, ops); anything outside the menu is rejected, never improvised |
| **provenance** | the recorded origin story of a piece of data — a config entry's `unmodified/clamped/held/fallback` stamp, or a workload's `meta` block |
| **condition** | one rung of the experiment ladder (`fixed`, `random`, `shipped_catalogue`, `strongest_name_table`, `llm_*`, `oracle`), or `oracle_attribute_flipped`, the third RQ0 gate's compared arm — the ground truth's mode with `background_wanted` negated — realized as one daemon recognizer |
| **JSONL** | "JSON Lines": a log where each line is one standalone JSON object; trivially appendable and streamable |
| **prior table / calibrated table** | the driver table written from theory before measurement (one entry per row; ran the first RQ0 gate) / the one tuned on the driver table tuning set (four entries per row; ran the second RQ0 gate and, tuned again on the rebuilt tuning set, runs the third RQ0 gate and every reported result) — one schema, two `role`s |
| **protocol freeze** | the deliberate moment the draft contracts harden; afterwards, changes require all three of us plus a changelog entry |
| **run** | one workload file × one condition × one telemetry shape, × one seed where the condition draws — the unit of one invocation of the daemon and of the simulator (§11), and of every identity column downstream |
| **boot default** | the configuration in force at t = 0 before any recognition, and the one `fallback` retreats to; a committed file the runner hands the daemon (§11, `harness/boot-defaults/`) |

## 13. The freeze rule

The dataset contracts (archetype, timeline, workload) are frozen and enforced by schema and CI today; the `cpu_scheduler` config schema and the trace are frozen by ratified decision (2026-08-28). The protocol contracts — the two views, telemetry, the config schedule, and the recognition log's envelope — froze on 2026-09-06, the **protocol freeze**, because they are exactly the seams where the three of us could silently build against three slightly different assumptions and discover it at integration time. The proposal (contract 5) and the driver table's format (contract 9) followed on 2026-09-07, once the table's row structure settled what the proposal's `subsystems` slot means under `llm_algo`. Frozen or draft, the operating rule is the same: any change to a frozen contract needs all three of us and a changelog entry, and until a draft freezes it is the shared starting point — build to it, and bring friction to the freeze discussion rather than working around it quietly. The pivot's three contracts — the process table (§4), the process list (§5) and the schedule (§7) — were frozen on 2026-12-19 by 인지오's decision, 인경민 told by `memos/2026-12-19-the-pivots-contracts.md` (§14). They and the trace were amended on 2026-12-29 by 인지오's decision, 인경민 told by `memos/2026-12-29-the-line-for-an-ended-process.md` (§14).

---

## 14. Changelog
- **2026-12-31 — the file's end, the index of the files, and the trace's measures (jioh 14.11).** Decided by 인지오 (`_dev/docs/spec/jioh/task-14.11-the-harness.md`, decisions 8, 18 and 21), the trace's and the run file's contracts being 인지오's to decide (`_dev/docs/spec/jioh/task-14.2-the-contracts.md`, decision 19 as amended); 인경민 told by `memos/2026-12-31-the-files-end.md`. Contract 3a (run file): it carries `duration_us`, the workload's `meta.duration_us`, and the file ends there for the daemon, the simulator and the harness — a run covers `[0, duration_us]`, and the largest pinned time, which the simulator and the harness took until now, is no longer the end (§4). Contract 6 (schedule): an entry at or after the file's end is ignored and writes no line (§7). Contract 8 (trace): the table of what is computed from it is the measures of `harness/metrics.md`, written again the same day — the response to a keystroke and to an application's other outside events, a late cycle, a job's time by its `process_end` line; the header's example carries the run's two settings (§9). The dataset: `dataset/build.index.json` says what each file holds — its situation, level and shape, the application in front, its jobs and their tasks — written from the composer by `dataset/tools/index.py` and held to it by `make check`; no workload file changes for it. The same day, contract 4 (process table), a fault corrected: in the 432 files that hold an upgrade typed in an editor's built-in terminal and the module build it starts, the processes between the two carried the editor's close as their `t_depart`, so the upgrade's process ended at the file's end; they carry none now, as the same job's typed in a terminal application did (`dataset/tools/wlc/process_table.py`), and the manifest is made again.

Every change to a frozen contract lands here, dated, with the sub-task that made it.

- **2026-12-30 — the `sudo` of a typed upgrade starts with the upgrade (jioh 14.10).** Decided by 인지오. Contract 4 (process table): of a start typed in a terminal or an editor's built-in terminal, the terminal's host and its shell are open from the file's start, and the processes past the shell — the two `sudo` of `sudo apt upgrade` — start with the job and have no close of their own, as a mechanism's processes do. Before, the compiler listed them from the file's start, 68 to 141 seconds before `apt upgrade` in the files built and read, and to the file's end. What showed it: the snapshots written for the LLM conditions. The 932 files with an upgrade typed in a terminal and the 864 with one typed in an editor's terminal change, by the start of two processes and the `pid`s after them; the manifest is made again.
- **2026-12-29 — a listed process's end in the trace, a wrapper's end, and what the daemon's sub-task settled of the schedule (jioh 14.10).** Decided by 인지오 (`_dev/docs/spec/jioh/task-14.10-the-daemon.md`, decisions 4, 6, 7 as amended, 12, 14 and 16), the record's form 인지오's to decide (`_dev/docs/spec/jioh/task-14.2-the-contracts.md`, decision 19 as amended); 인경민 told by the memo `memos/2026-12-29-the-line-for-an-ended-process.md`. The trace (§9): a ninth runtime event, `{"event":"process_end", "t":…, "pid":…}`, one line for each listed process that ends, at the instant it has ended, after the `task_end` that brought it about and a process before its parent; the daemon reads this line and no other. The process list (§5): rule 5 gains that a listed process has not ended while a listed process below it has not — a parent waits for what it started, a wrapping shell with no thread of its own among them — design, by which a process's ancestors are in every snapshot it is in; rule 6 states that under the Linux default, the whole-app focus rule, the CachyOS catalogue, the combined rule and the ground truth the query points are those the file fixes; rule 7 names the line, and states that the daemon and the simulator take turns under the two LLM conditions alone. The schedule (§7): where a newer question went out before an older answer arrived, every answer is applied as it arrives but one that arrives after a later question's answer was applied, and an answer changes only the processes of its own snapshot — design; an entry carries no provenance; a process that starts at an entry's `t_us` has started, with its starting values, when the entry applies. The workload (§4): the ground-truth condition, and no other, reads `ground_truth`. The schedule's form, the process table and every existing line of the trace are unchanged. The daemon's record (§8) replaces the recognition log: per query point what happened and nothing that can be made again — no snapshot, no prompt, no answer, the store of answers named by key — with the clause that decided each element under a rule condition, and the times and the faults of each answer under an LLM condition (decision 12). The invocation (§11) is written anew: a run is one file under one condition at one setting; the five conditions that need no trace in one invocation, an LLM condition as a loop of steps the runner drives, a step given the schedule before it and the trace of the run under it and adding one entry (decisions 1 and 16); the six rules of mechanics of 2026-09-11 stand.
- **2026-12-27 — the files composed by one rule, and three timeline fields (jioh 14.9).** Decided by 인지오 (`_dev/docs/spec/jioh/task-14.9-the-eleven-shapes.md`). Contract 3 (timeline): the rule of `dataset/shapes.yaml` and `dataset/lists.yaml` writes every timeline, none is committed, and the variant recipes and an input window's `slice_of` are gone; new are a job's `after`, an editor's `prints` and a focus interval's `window_of` (§3). Contract 4 (workload): no field, no op and no channel is new. A file's name and place are new — `shapes-single/<situation>--<level>.workload.json` — and no file is kept: the manifest pins 5,618, together 1.86 TB, and one is written when it is asked for. Two typed jobs in one terminal application have a shell each under its one process, as the desktop record of two shows; a job started from its program's own window (Déjà Dup's "Back Up Now") has that process from the file's start; the two parts of one start hand off by `WAKE` and `WAIT` on `event:` channels of theirs.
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
- **2026-09-06 — protocol freeze (jioh 3.3).** Run file (3a), visible projection (3b), telemetry (4), config schedule (6), and the recognition log's envelope (7) move from draft to frozen by ratified decision; the proposal (5) stays draft until the driver-table contract lands (Phase 4). Fixed in the same step, so that two builders read one file the same way: 3b — one entry per canonical task instance, never folded; 4 — the five snapshot rules (name→count multiset; one snapshot per timestamp; `processes` sorted by name; the terminal snapshot is emitted; nothing else emits) and the example's first snapshot corrected from 59 s to t = 0; 6 — one entry per query point including `held` (from 3.2), ordering with tie-break, post-validation payload, validity on load, entries at or after the end ignored, stale-answer policy deferred to the daemon; 7 — non-LLM entry shape (`proposal.system` for every condition, optional `source`, top-level `seed`), `proposal: null` + `raw` for unparseable answers, `validation` mirrors schedule `provenance`, grading scope, latency for non-LLM and replay. Glossary: `frozen` no longer requires enforcing code as a precondition. Recorded choice for 3a: the run file keeps only `workload_id` of `meta`; a trace is tied to a build through the manifest and the simulator version in its header, not through the run file.
- **2026-09-08 — familiarity tier in `ground_truth` (jioh 5.2).** Contract 3's `ground_truth` segments may carry an optional `familiarity` integer (1–5), carried through compilation from the timeline's authored annotation only (`dataset/schema/workload.schema.json`; compiler + test). The three C5 artifacts' hashes change in `dataset/build.manifest.json`; every other artifact is byte-identical. Consumer: the harness's grader, which reports recognition accuracy split by tier (metrics doc, `harness/metrics.md`). Same date, §9: the two definitions deferred to the metric-definitions freeze now point at `harness/metrics.md` §6.1–6.2, and the `deadline` example names the chain head (`game.chain.1`), which is the task the rule emits for; the format is unchanged.
- **2026-09-07 — driver table and proposal (jioh 4.2).** New §10: the driver table becomes contract 9, format frozen — rows keyed by `(mode, background_wanted)`, per-row cap and default, one to four per-algorithm entries with `basis` and justification; two `role`s, prior and calibrated, one schema; the missing-entry rule for `llm_algo`; schema and lint in `daemon/driver-table/` and `daemon/tools/`. §6 proposal frozen: the read scope is applied before validation and the validator checks the composed configuration; under `llm_algo` the block is `{algorithm}`. Every protocol contract is now frozen.

