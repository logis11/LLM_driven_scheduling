# The foreground model audit (sub-task 13.2)

> Status: record · Created 2026-11-29 · Updated 2026-11-29

Sub-task 13.2 of 인지오's Phase 13 (`_dev/docs/spec/jioh/task-13.2-the-audit.md`): the audit of the chain that produced the second RQ0 gate run's finding after the opening, "the merged foregrounds" (`docs/rq0-run-record.md`) — on 13 of the 19 judging files the scored term belongs to an application the dataset carries as one task, every process of its tree and all its threads merged into one event stream. Four strands: the dataset's model (every archetype of `dataset/archetypes.yaml`), rule B1, the calibrated table's pair review and the tuning procedure, and the trace diagnostics on every core and tuning file. The working analyses, their scripts and outputs are in `_dev/research/jioh/task-13.2-the-audit/`; this record is the consolidation. The audit runs on the current, merged model: no score on a corrected model exists or was read.

## Where the audit places the cause

**In the dataset, and in rule B1's grounds read against the current scored terms. Nothing outside both: the phase is not re-scoped** (13.2 spec, decision 9; Phase 13 spec, decision 1).

- **The merge** (the 9.5 interactive-typing slice's decision D14: an application's whole process tree, all threads, one task) is a defect for 16 of the library's entries, counting `cpu-batch`'s export binding and GIMP's plug-in rows: among them the three applications the finding names — VS Code and Kdenlive, and GIMP in its plug-in's rows — and the call (`video-call`), whose judging file `c7-meeting` the finding did not count.
- **The per-input window rule** (the same slice's decision D13: a keystroke's run is the whole tree's CPU from the keystroke to the next, less the idle rate) carries two defects the merge test does not see, found where the diagnostics showed values no merge verdict accounts for (13.2 spec, decision 8): each window's CPU is drawn independently of the replayed gap after it (W1), and a window's several bursts of the input-serving thread compile to one run (W2).
- **Rule B1's grounds**: its memo's protection of the foreground rests on two premises the current scored terms do not hold — the scored wait being `ready_wait` with cause `wake`, and a burst's tail being off the scored path — and on two that hold for the real input-serving threads and fail for the merged tasks. Three real foregrounds run long without a voluntary block, rule B1's own case: GIMP's filter, Thunderbird's send, Chrome's page load.

## The dataset's model, per archetype

Tests (13.2 spec): decision 1, for an archetype with an input-serving thread in a scored term — a merge is a defect where it puts into the scored path work the real input-serving thread does not wait for; decision 2, for every other — where the one stream differs from the measured tree in how much CPU it asks for at once or in when it blocks. Evidence: the campaigns' released per-thread scheduling records (`perf sched timehist` with tid, pid and waker; `dataset/meas-releases.yaml`), every asset's SHA-256 verified; one to five repeats per program; nothing measured anew (decision 3). Every carried campaign ran its program pinned to one CPU, the simulator's one lane, so "CPU at once" reads as threads runnable together on that CPU.

| archetype | test | verdict | basis |
|---|---|---|---|
| `code-editor` (VS Code) | 1, `input_latency` | **defect** | Of the 84–93 ms of tree CPU charged per keystroke, the renderer's main thread — the input-serving thread — does about 20 ms before it serves the next keystroke; the TypeScript server and the extension host are 36–40 %, the GPU process 24–27 %. The renderer is scheduled inside the language server's work in 95 % of its wakes that meet it and serves keystrokes inside it in 78.5 %. |
| `video-editor` (Kdenlive) | 1, `app_latency` | **defect** (the preview render) | The separate `kdenlive_render` process holds 94.7 % of the operation's CPU and its largest run in 131 of 131 windows; the GUI's main thread is served inside the render's work in about 78 % of its wakes, at a delay p50 0.05–0.16 ms. The scrub is near-faithful (the main thread 96.3 % of its CPU); the merge makes the render's and the X reader's wakes rows of the editor's term, queued behind runs they do not wait for. |
| `image-editor` (GIMP) | 1, `app_latency` | **faithful** for the input-serving thread; **defect** in the plug-in's rows | One GIMP thread does 99.96 % of the unsharp-mask filter's CPU (2.4 s, the largest run in 245 of 245 windows) and serves the pointer events. The merge makes the `script-fu` plug-in's wakes, about 28 per operation and the measurement's own driver channel, rows of `app_latency`, each queued behind the filter; measured, they were served inside it within 0.06 ms at p99. |
| `office-writer` (LibreOffice Writer) | 1, `input_latency` | **faithful** in its merge | One thread holds 99.97 % of each keystroke window's CPU. The window rule's defects W1 and W2 apply (below). |
| `mail-client` (Thunderbird) | 1, `input_latency`, `app_latency` | **defect**, small | About half of each keystroke window's CPU is the rendering threads' (WebRender, the compositor), which the main thread does not wait for (scheduled inside their work in 89–91 % of cases). The send's 1.1 s largest run is the main thread's own. |
| `web-browser` (Chrome) | 1, `input_latency` | **defect**, small | The GPU process's compositing is 28–31 % of each keystroke window and is not waited for (88–89 %); the renderer's main thread does 1.5 ms of the 4.3–4.6 ms charged. The page load's largest run is the renderer main thread's own. |
| `video-call` (WebRTC) | 2, the `voice` job miss rate (`c7-meeting` judging) | **defect** | The real audio thread stays on its 10 ms grid through every saturation episode. The merged periodic job carries the whole tree's CPU, 97 % of it other threads', mostly the renderer's thread pool: the call misses 5.67 % of its jobs alone on `c1-meeting` under every configuration, and 5.72 % on `c7-meeting` under `oracle` (the second gate's records). |
| `video-player` (mpv) | 2, the `video` job miss rate | **defect** | The merged job runs each cycle's CPU in one block at the tick (up to 16 ms); the real tree works in 8–10 stretches over the 33 ms cycle, two or more threads runnable in 56–57 % of its runnable time. |
| `audio-player` (mpv) | 2, the `music` job miss rate | **defect** in demand at once only | It blocks as the tree does; two or more threads runnable in 43–45 % of its runnable time. |
| `renderer-hidden` | 2, no scored term | faithful | No two threads of one renderer ever runnable together. |
| `chat-client` (Element) | 2, no scored term | **defect** | Two or more threads runnable in 40–41 % of its runnable time; the real busy stretches are chains of threads waking each other (p99 9.3–9.6 ms), the model's independent draws p99 0.87 ms; no real thread ran more than 5.2 ms, while the merged task's back-to-back wakes enter the batch class about once a minute. |
| `game-client` (Steam) | 2, no scored term | **defect** in demand at once only | Two or more threads runnable in 15 % of its steady phase; the launch replay serialized. |
| `game-task-chain` | — (the chain's frame term; `c2-p2a`, `c2-p2b`, `c7-gaming` judging) | **unsettled** | Valued from the literature (`lavd-ossna24`), not measured, and not a merge: the compiler splits it into 17 tasks. It runs the source's four parallel task workers one after another. No record exists; the project's runners cannot take one (no GPU; Proton runs with the Steam client). |
| `cpu-batch`, the `python3` binding (the training job) | 2, background terms only | faithful | One thread, one runnable 99.98 % of the span; 98.4 % of its CPU in runs past 100 ms, as the task's. |
| `cpu-batch`, the `kdenlive_render` binding (the export) | 2 | **defect** | Two or more threads runnable for 48 % of the span (mean 1.74); about 30 % of its CPU in threads blocking every 2–5 ms, which the one stream joins into runs of seconds. |
| `cpu-batch`, the `chrome` spoof (`c6-spoof`) | — | no verdict | One RUN by construction (9.6 D7); no measured tree. |
| `video-transcoder` (HandBrake) | 2 | **defect** | Two or more threads runnable for 94 % of the span (mean 2.6); 25 % of the CPU past a 100 ms slice per thread, against at least 99.7 % in the stream. |
| `file-archiver` (7-Zip) | 2 | **defect** | Four or more threads runnable for 97 % of the span (mean 5.3), short-blocking threads among them; the compiled task one 6 s RUN. |
| `compiler-child` | 2 | faithful | One runnable process per job; `cc1` past 10 ms 97.6 % measured, 97.7 % compiled. |
| `build-orchestrator` | 2 | faithful | The merged makes have two or more runnable 0.27 % of the time; unmodelled jobs under 3 % of the CPU, stated in the entry. |
| `module-build-orchestrator` | 2 | faithful in its merge | The makes and the tail (zstd, depmod) serial in the records; the fork cap's 7 jobs against the real 8 during the conftest tests stated and bounded by 9.10 D57. |
| `module-compiler-child` | 2 | faithful | One runnable member per job; `cc1` past 10 ms 95.0 % measured, 95.2 % compiled. |
| `package-upgrade` (the C7 files' background job) | 2, no scored term | faithful | A chain: one thread runnable 96 % of the job over nine pinned repeats; unpinned, two threads on a CPU at once 1.7 % of the time. |
| `file-indexer` (Tracker) | 2 | faithful | One dominant extractor thread; two or more runnable in 4.5–5.9 % of busy time. |
| `incremental-backup` (Déjà Dup) | 2 | **defect** | Two or more threads runnable in 89–90 % of busy time; the real threads run 47.6–48.0 % of their CPU past the 10 ms slice, the compiled task 98.1–98.5 %. Declared idle class, so no value reaches it in the current files. |
| `game-download-idle` and its base (SteamCMD) | 2 | **defect** | Two or more threads runnable in 93–94 % of busy time (mean 2.65), where the merged task asks for one. |
| `compositor-shell` (GNOME Shell) | 2, no scored term | **defect**, tiny in CPU | The main thread's wakes of its four JS helper threads are not carried; it compiles to timer-channel WAITs, no TIMER, so rule B2 does not mark it periodic. Only `c1-idle` and `c7-idle`, neither scored. |
| `audio-server`, `service-manager`, `message-bus` | 2 | faithful | One process of each merge wakes in the carried state; nothing couples. |

The per-archetype analyses: `model/foreground.md`, `model/playback-game.md`, `model/build-batch.md`, `model/services.md`.

### The window rule beyond the merge

- **W1 — the draw against the gap.** The compiler draws each keystroke's run from the pooled `input_run` table independently of the replayed gap to the next keystroke. Measured, a window's net CPU cannot exceed its gap on one CPU; compiled, it does for 29.8 % of VS Code's keystrokes over the core set (7,239 of 24,321), 8.0 % of Writer's, 4.0 % of Chrome's and 2.2 % of Thunderbird's (`diagnostics/`, the core set's compiled programs against their input wakes). Alone on a CPU the merged program queues on its own: `c1-dev`, VS Code with nothing else in the file, at a P99 of 3.3 s, all of it behind its own work — where the measured program, each run paired with its own gap, makes 1.4–2.5 % of keystrokes wait at all, at most 2.4 ms (`model/foreground.md`, `lindley.py`).
- **W2 — the bursts joined.** A window's CPU compiles to one run, where the input-serving thread blocks inside the window: VS Code's renderer inside 92–94 % of its keystroke windows; Writer's main thread runs p99 about 3 ms against the window's p99 11.4 ms and p99.9 62.2 ms. The joined run crosses the slice where the thread's own bursts mostly do not: Writer, faithful in its merge, is batch class for 8–18 % of its CPU on `c7-office` and its variants and 41–45 % on `c3-workday`.

### Open questions, each a new measurement (13.2 spec, decision 3: 인지오's decision)

None changes a verdict above; each bears on what 13.3's correction carries.

1. **VS Code**: whether the renderer's 828 sleeps the TypeScript server ends are synchronous waits for a reply (a syscall- or IPC-level trace).
2. **GIMP**: whether the main thread serves a pointer event arriving mid-filter (no pointer event was driven during the operation phase).
3. **Thunderbird**: whether the main thread's sleeps the compositor ends include waits for a keystroke's paint beside the frame clock.
4. **Chrome**: how the browser process's and the renderer compositor's CPU splits between delivering the input, which the main thread waits for, and producing frames (the wakeup chain's 24–35 % of the window a lower bound for delivery).
5. **The call**: what the renderer's thread pool computes (63 % of the call's CPU) and whether a video-frame deadline depends on it; whether the audio frame is ever late under contention.
6. **The players**: how much lateness mpv's decode-ahead and the audio server's buffer absorb.
7. **The game chain**: which of a Proton game's threads are runnable together per frame and what each waits for; no source verified.
8. **Off the venue**: the threads PyTorch, HandBrake/x264, melt, Tracker, Déjà Dup, SteamCMD, Element and Steam use with several CPUs; bearing only on a correction beyond the pinned venue the dataset claims.
9. **GNOME Shell**: how often its main thread wakes its helpers in a session in use (only the locked, blanked session was measured).

## Rule B1's grounds (`b1-reading.md`)

Rule B1, the executor's batch class rule (`docs/memos/2026-09-09-batch-class-rule-for-the-simulator.md` §3): a task enters the batch class after one full slice of CPU since its last voluntary block and leaves it at its next. In the simulator a WAIT whose wake is already pending passes without blocking and does not reset the count (`simulator/src/sim.cpp:1081-1087`).

| premise of the memo | status |
|---|---|
| An editor is non-batch at a keystroke's wake, having blocked after its burst (§4) | **Holds for the real input-serving threads** of VS Code, Kdenlive, Writer, Thunderbird and Chrome, which block after each burst (VS Code's renderer inside 92–94 % of keystroke windows, its longest stretch 158 ms); **fails for the merged tasks**, which are batch class for 76 % to 99 % of their CPU on the finding's files, and through W2. Depends on the correction. **Fails on the real program, rule B1's own case**, for GIMP's filter (2.2–2.6 s), Thunderbird's send (1.1 s, state-recorded) and Chrome's page load (stretches up to 239 ms). |
| The scored wait is `ready_wait` with cause `wake` (§4, §5) | **Fails on the scored terms, whatever the dataset**: since 2026-10-30 the terms are `input_latency` and `app_latency`, each from the wake to the start of its service, the queue counted (`docs/harness/metrics.md` §6.12, §6.13); the memo's correction of 2026-10-17, resting on Kdenlive having no keystroke stream, predates `app_latency`. |
| The burst's tail "does not touch the wake-to-run wait" (§4) | **Fails on the scored terms wherever a wake queues behind a burst**: under both terms the burst's completion is then on the scored path. How often a wake queues depends on the correction (W1, the merges). |
| The editors' bursts are 80–90 ms (§4; about 80 ms for VS Code, the 2026-10-17 correction) | **The merged tree's figure**: the real renderer does about 20 ms before serving the next keystroke. Depends on the correction. |
| It cannot tell an editor's long burst from a hog's within the burst (§5) | Holds as the rule's limit; on the finding's files the batch class holds the foreground and the background job together. |
| B1 is MLFQ's own evidence (§6, `ostep` ch. 8 rules 4a, 4b) | Holds. |
| A hog never blocks (§4) | Holds for `python3` and `cc1`; a compile job's short members are non-batch, thousands per build beside the batch-class editor on `c7-compile`. For HandBrake, 7-Zip and `kdenlive_render` the class rests on the merge: their real threads block every few milliseconds. |
| The download never reaches a slice (§4) | Fails for the real SteamCMD threads too (72–73 % of their CPU past the slice). |
| The compositor is a TIMER task, periodic under rule B2 (§4) | Fails on the current dataset: `compositor-shell` compiles to timer-channel WAITs; the 2026-10-17 correction's "no core file has a compositor" is contradicted by `c1-idle` and `c7-idle`. |
| Rule B2 keeps a periodic task's frame work out of the batch class | For the call, B2 keeps the merged renderer thread pool's runs, up to 267 ms, out of it; depends on the correction. |
| The fork-slot wait is a voluntary block (the 2026-11-19 correction) | Holds. |
| The batch class's members: LOTTERY picks uniformly over tasks within a class (`sim.cpp:425`) | A tree's share of picks depends on how many tasks it is, so the merges of HandBrake, 7-Zip and `kdenlive_render` set the background's share as well as its class. |

Handed to sub-task 13.4: the second and third premises fail on the scored terms whatever the dataset; the first and fourth are read again on the corrected dataset; GIMP's filter, Thunderbird's send and Chrome's page load are rule B1's own case on the real programs.

## The calibrated table's pair review and the tuning procedure (`pair-review-reading.md`)

The pair review's readings rest on three behaviours of the merged model: **M1**, each foreground's runs between voluntary blocks read off the merged task (VS Code's 60–120 ms keystroke runs, GIMP's and Kdenlive's operations, the mailer's operation run); **M2**, its run table a stated lower bound that leaves out a WAIT met from a pending wake, so a foreground whose wakes queue reads as mostly outside the batch class; **M3**, from both, the batch class read as the background job's, so a cap or LOTTERY share on it read as the background's. Findings 1, 3, 4, 7, 8, 9 and 14 rest on M1 to M3; findings 11 to 13 and 15 read the tuning set's scores, which carry the merged model; findings 2, 5, 6 and 10 rest on no foreground merge, finding 5 on `cpu-batch`'s `python3`, found faithful. Finding 14's "cause not read" is M3 failing: on the finding's files the foreground is in the batch class, so a 0.9 share and the long, never-preempted tenures run toward it (`_dev/research/jioh/task-12.7-the-second-rq0-gate-run/findings-8-14/README.md`).

What the corrected model is checked against: each foreground's runs between voluntary blocks against M1's figures; the share of each foreground's CPU in the batch class on the files the review judges by rule B1, against the 76 % to 99 % on the merged model; whether a cap or share on the batch class reaches the background job alone (M3).

**The tuning procedure** (sub-task 12.4, as 12.6 widened its out-of-pick rule), read on its structure, no score read: its objective, grid, pick, ties, out-of-pick rule and tuning set state no behaviour of the foreground or of the batch class; the grid's crossings rest on the executor's rules, where a value can act, not on whom. **It does not rely on the merge**, except through the tuning files it reads, which 13.3 rebuilds and 13.6 reads again. No evidence for a deviation under the Phase 13 spec's decision 5.

## The trace diagnostics (`diagnostics/`)

Per run and per scored latency term, inside its window: the share of the term's latency during which its own task held the lane, over all wakes and over the slowest tenth; the task's CPU and the share received in the batch class, rebuilt from the trace by rule B1 with the running configuration's slice and rule B2's periodic tasks (`diagnose.py`). Checked against the finding's figures before use: `c7-compile` 14 % and 43 % behind its own work under `fixed` and `oracle`, batch class 98 % and 84 %; `c7-photo` 69 % and 45 %, 97 % and 96 % — each the finding's.

- **The core set** (`core.csv`): the 51 base files and the 78 sensitivity variants under `fixed` and `oracle`, on the second gate run's traces (`runs/rq0-second-gate/`, `simulator@841dc81131cb`). Each variant follows its base file's foreground and pattern, its values moved by the venue factor or the corner.
- **The tuning set** (`tuning.csv`): the 160 tuning files under the boot default's point and the 80 of the 16 moved rows under the row's point, the tuning run's own runs re-run with their traces kept (`harness/experiments/audit-tuning-reruns.yaml`, `tools/rerun.py`; `harness/CHANGELOG.md`, 2026-11-29): 240 runs, every trace byte-identical to the hash the tuning run recorded, none failed. Each cell shows its core file's pattern; `tune-c1-compile`'s boot-default P99 726 s and `tune-c7-compile`'s 96.6 s are the findings-8-14 tables'.

**Every nonzero value traced to a cause** (13.2 spec, decision 8). Every scored latency term of the core and tuning sets is one of six foreground applications'; the files without one (the game chain's, the players', the call's, `c5-t4`, `c5-t5`, `c6-alias`, the idle pair) have neither diagnostic, and their archetypes' verdicts are above.

| foreground | files (core; their tuning cells and variants alike) | behind its own work, the range over both sets | batch class, the range over both sets | cause |
|---|---|---|---|---|
| VS Code, `editor` | `c1-compile`, `c1-dev`, `c1-indexing`, `c1-ml-train`, `c2-p1a`, `c2-p1b`, `c4-compile`, `c6-dual`, `c7-compile`, `c7-dev`, `c7-indexing`, `c7-ml-train` | 13 % to 100 % (100 % where it runs alone) | 38 % to 100 % | the merge (the language server's, extension host's and GPU process's work in each keystroke's run) and W1; the class through the merge and W2, rule B1's first premise failing on the merged task |
| Kdenlive, `editor` and `video-editor` | `c1-backup`, `c1-render`, `c1-transcode`, `c1-video-edit`, `c2-p3a`, `c2-p3b`, `c3-creation`, `c7-backup`, `c7-render`, `c7-transcode`, `c7-video-edit`, each placing the preview render | 30 % to 100 % | 3 % to 95 % | the merge: `kdenlive_render`'s work and wakes in the editor's one program and rows |
| GIMP, `photo-editor` | `c1-photo`, `c3-creation`, `c7-photo`, each placing the unsharp mask | 12 % to 100 % | 86 % to 99 % | the plug-in's rows queued behind the filter (the merge); the class the real filter thread's own 2.4 s run, rule B1's own case |
| Thunderbird, `mailer` | `c1-mail`, `c3-workday`, `c7-mail`, each placing the send | 65 % to 100 % | 58 % to 97 % | the class the real send's own 1.1 s run, rule B1's own case; the rendering threads' work merged before the main thread's wakes (the merge, small); W1 on the keystrokes |
| Writer, `writer` | `c1-office`, `c3-workday`, `c4-office`, `c7-office` | 0 % to 100 % | 0 % to 53 % | W1 and W2; the merge faithful |
| Chrome, `browser` | `c1-browsing`, `c3-evening`, `c3-workday`, `c6-fold`, `c6-spoof`, `c7-browsing`, each placing the page load | 0 % to 100 % | 4 % to 73 % | the GPU process's compositing in each keystroke's run (the merge, small) and W1; the class the page load's real renderer runs up to 239 ms, rule B1's own case, and W2 |

**The widening** (decision 8): W1 and W2 were found where values were left that the merge verdicts did not account for — VS Code's and Writer's queueing with nothing else on the lane, and Writer's batch-class share with its merge faithful. No other value is left without an audited cause.

## Beside the audit

- **The judging files the defects reach.** Beyond the finding's 13: `c7-meeting` (the call's merged periodic job, its misses alone 5.67 %); `c7-office` and `c7-browsing` (W1, W2; Chrome's small merge defect); `c2-p2a`, `c2-p2b` and `c7-gaming` rest on `game-task-chain`, unsettled. Each of the 19 judging files rests on a merge defect, a window-rule defect (W1, W2) or an unsettled verdict.
- **Two releases the records came from are not in `dataset/meas-releases.yaml`**: the upgrade probe's (checked against GitHub's digest) and `meas-ci-2026-09-14` (the unpinned D3 campaign). Neither tag is carried by the data, which the dataset linter checks.
- **What is kept on disk.** On 인지오's word, 2026-11-29, after the audit (Phase 13 spec, decision 8; 13.2 spec, decision 7): the second gate's outputs, `runs/rq0-second-gate/` and its cache, deleted, the `fixed` and `oracle` runs of the ten files the finding cites — `c1-compile`, `c7-compile`, `c7-mail`, `c7-photo`, `c7-video-edit`, `c7-render`, `c7-dev`, `c7-ml-train`, `c2-p1a`, `c7-transcode` — kept apart in `runs/rq0-second-gate-cited/`, each trace and records file checked against `harness/experiments/rq0-second-gate/runs.sha256.csv`; the tuning-set reruns, `runs/audit-tuning-reruns/` and its cache, deleted, each reproducible by `harness/tools/rerun.py` against the tuning run's hashes. Kept: the verified release archives under `_dev/research/jioh/task-13.2-the-audit/sources/` (git-ignored), about 6.3 GB, until sub-task 13.3's correction is decided.
