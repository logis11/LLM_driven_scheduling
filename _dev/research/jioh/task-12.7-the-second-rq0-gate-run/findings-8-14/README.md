# The calibrated table's pair review, findings 8 and 14, read on the traces

`docs/daemon/calibrated-table-pair-review.md` finding 8: on `c7-compile` the `compile/false` row's 0.9 LOTTERY share runs toward the DKMS jobs, against the file's only term, the editor's input latency. Finding 14: on `mail/false`, `photo/false`, `video-edit/false` and `render/false` a LOTTERY share of 0.9 improves the foreground's term on the tuning set, against the executor rules' reading; the cause not read. Read here on the tuning run's committed points file and on the second RQ0 gate run's traces (`runs/rq0-second-gate/`, `simulator@841dc81131cb`), 2026-11-29. Run every script from the repository root.

- `grid.py CELL ENTITY` — a cell's five tuning files, the foreground term's mean P99 over LOTTERY's slice × share grid with no cap, MLFQ's top slice at the boot default's other values, FIFO; from `harness/experiments/calibrated-table-tuning/points.csv.gz`.
- `lane.py TRACE FOREGROUND [SLICE_US]` — a run's lane time per kind of task (the foreground, tasks with a run of 100 ms or more between voluntary blocks, every other task) per 10 s window; the foreground's runs and how they end; its CPU received while batch class.
- `classes.py RUN_DIR FOREGROUND SLICE_US METRIC` — each task's CPU split by rule 2's class, the classes at each contested pick, the foreground's scored P99 from the run's records.

Rule 2 (the batch class, the pair review's "rules a judgement applies"): a task enters the batch class once it has consumed one full slice of CPU since its last voluntary block, and leaves it at its next voluntary block. LOTTERY (`simulator/src/sim.cpp`, the `Lottery` policy): when both a batch-class and a non-batch task are runnable, the draw picks the batch class with the share's probability, then a task uniformly within the class; a tenure is the slice; a wake never preempts.

## On the tuning set

The foreground term's mean P99 over each cell's five tuning files, the boot default `mlfq-s10000-b100000-q3-x2-cnone` against LOTTERY with no cap at the row's picked slice:

| cell | foreground | boot default | share 0.01 | share 0.455 | share 0.9 | FIFO |
|---|---|---|---|---|---|---|
| `tune-c7-compile`, slice 100 ms | `editor`, input latency | 96.5 s | 136.2 s | 18.1 s | 2.7 s | 2.0 s |
| `tune-c1-compile`, slice 100 ms | `editor`, input latency | 726.3 s | 848.7 s | 13.2 s | 3.3 s | — |
| `tune-c7-mail`, slice 100 ms | `mailer`, app latency | 1.60 s | 1.51 s | 1.51 s | 1.48 s | 1.48 s |
| `tune-c7-photo`, slice 50 ms | `photo-editor`, app latency | 2.64 s | 2.13 s | 1.91 s | 1.68 s | 1.70 s |
| `tune-c7-video-edit`, slice 100 ms | `editor`, app latency | 4.12 s | 2.10 s | 1.69 s | 1.51 s | 1.58 s |
| `tune-c7-render`, slice 100 ms | `editor`, app latency | 3.50 s | 2.91 s | 2.35 s | 1.93 s | 3.68 s |

Across the grid the P99 falls as the share rises and as the slice lengthens, with reversals of at most a few percent between neighbouring points on mail, photo and render (`grid.py`'s full tables).

## On the gate run's traces

`fixed` is the boot default; `oracle` applies the cell's row — on these files LOTTERY at share 0.9 and the row's slice (`render/false` with a 0.95 cap).

| file | foreground's P99, `fixed` → `oracle` | foreground's CPU, `fixed` / `oracle` | of it while batch class | foreground's runs, `fixed` → `oracle` (mean) | longest CPU between voluntary blocks, `oracle` |
|---|---|---|---|---|---|
| `c7-compile` | 58.7 s → 3.7 s; 136 of 398 keystrokes never served under `fixed`, none under `oracle` | 25.3 s / 39.1 s | 98 % / 84 % | 4,279 (5.9 ms) → 883 (44.3 ms) | 5.2 s |
| `c1-compile` | 236.1 s → 3.7 s | 253.6 s / 253.5 s | 99 % / 85 % | — | — |
| `c7-mail` | 1.55 s → 1.47 s | 1.9 s / 1.9 s | 97 % / 89 % | 452 (4.3 ms) → 87 (22.4 ms) | 1.8 s |
| `c7-photo` | 2.98 s → 3.54 s | 2.5 s / 2.5 s | 97 % / 96 % | 174 (14.6 ms) → 51 (49.9 ms) | 2.5 s |
| `c7-video-edit` | 4.75 s → 1.09 s | 11.7 s / 12.4 s | 84 % / 94 % | 1,638 (7.2 ms) → 143 (86.6 ms) | 11.7 s |
| `c7-render` | 5.75 s → 3.55 s | 4.0 s / 4.5 s | 76 % / 89 % | 809 (5.0 ms) → 61 (73.0 ms) | 3.9 s |

- **The foreground is batch class for most of its CPU**, under the boot default's 10 ms slice and under the rows' 50 and 100 ms slices alike: on each file it runs for seconds without a voluntary block, serving wakes that queued behind it. Both terms count that queueing: `input_latency` and `app_latency` run from the wake to the start of its service (`docs/harness/metrics.md` §6.12, §6.13).
- **The background is batch class too**: the upgrade 77 % to 92 % of its CPU, the render's `bulk` 85 % to 96 %, the build's long jobs. On `c7-compile` the build's 9,982 tasks hold, besides 351 jobs with a run of 100 ms or more, thousands of short ones that exit before a slice, non-batch.
- **Where the share acts.** The share decides only a pick with both classes runnable. On these files the foreground sits in the batch class there, so a share of 0.9 runs toward the foreground as much as toward the background job: on `c7-compile`, the batch class beside the build's short non-batch tasks; on the two-task files, a woken non-batch upgrade or render against the batch-class foreground.
- **The slice and the wake.** Under the boot default the foreground is demoted and preempted by every task woken into a higher queue — 1,694 of the editor's 4,279 runs on `c7-compile` end preempted, 730 of 1,638 on `c7-video-edit`; under LOTTERY a wake never preempts and a tenure lasts the slice — 50 of 883 and 11 of 143.
- **The editor's demand on the compile files.** About 100 ms of CPU per keystroke beside its own wakes: 39.1 s over `c7-compile`'s 225.5 s window, 17 % of the lane; 253.5 s over `c1-compile`'s 1,594.0 s, 16 %. Under the boot default `c7-compile`'s editor received 25.3 s, 11 % of the window, and 136 keystrokes stayed unserved.
- **`c7-photo` on the core file.** The `oracle` P99 is above `fixed`'s, 3.54 s against 2.98 s: the tuning set's improvement for `photo/false` (mean quantity 0.369) does not hold on the judging file, which has no headroom in the second gate (a term whose oracle is worse than `fixed` past the floor).

## The reading

Finding 8's and finding 14's prediction reads the batch class as the background job and the share as the background's. On these six files the foreground is batch class for 76 % to 99 % of its CPU, so the 0.9 share and the long, never-preempted tenures run toward the foreground; that is what the tuning set's scores and the gate's `oracle` runs show. On compile the margin is not narrow: the editor's P99 from 96.5 s to 2.7 s on the tuning set and from 58.7 s to 3.7 s on `c7-compile`. The mechanism holds whether the build is wanted or not, which is the compile pair's `the-same-tuned-point`.

## VS Code's per-keystroke run

`dataset/archetypes.yaml`, `code-editor`: `input_run` quantiles p1 … p99.9 of 12.6, 13.5, 15.3, 55.8, 79.7, 108.7, 179.4, 230.7, 550.6 and 1,179.7 ms, the maximum 3,040.4 ms, from `meas-ci:interactive:2026-09-25`; the input stream `swell-word-c1`, Word typing, no code-editing keystroke dataset with timestamps existing (9.5 D4).

- **What a keystroke's run is** (9.5 D13, the window rule; `_dev/research/jioh/task-9.5-interactive-typing/changelog.md`): all CPU of the application's process tree from a replayed input's send time until the next input, less the idle phase's CPU rate over that span, bounded below by zero. D13 states the consequence: non-timer work inside a long gap is charged to the preceding input.
- **Whose CPU** (9.5 D14): the task carries every process of the tree, all threads merged into one event stream — for VS Code the main, renderer, GPU and five utility processes.
- **Why 77 ms** (9.5 changelog, the values D19 → D25): `code-editor`'s median rose from 23.0 to 77.1 ms with a TypeScript project open, "the language server re-checking `index.ts` after each keystroke"; D19's run typed into a plain text file with no language server. The campaign ran pinned to one CPU (D21).
- **In the file**: the archetype's program is `WAIT input`, then `RUN` one drawn `input_run` — the next keystroke is served after the previous keystroke's whole-tree run ends.

## Rule B1's intent

`docs/memos/2026-09-09-batch-class-rule-for-the-simulator.md`, to 인경민; open (its §7 item 5, the rules in the simulator's semantics notes).

- **§4, the editor.** The memo reads an editor's keystroke burst as "a median of 80–90 ms of CPU per keystroke, then hundreds of ms waiting for the next key": non-batch at the wake, batch one slice into the burst, out at its block. Its argument that this is safe: "the number the harness scores for editors is exactly this wait, `ready_wait` with cause `wake`, so the property that matters is protected."
- **§5, the limit stated.** The rule "cannot tell an editor's long burst from a hog's within the burst. Nothing behavioural can; that is the whole reason the recognizer exists."
- **§6, the design choice.** Shipped systems decide who is CPU-bound by behaviour and who gets capped by declaration; the executor fuses them, the recognizer's row being the declaration at the level of the situation.
- **The correction of 2026-10-17** re-reads the examples on the rebuilt files and keeps "the wake-to-run wait is protected as §4 says".
- **The scored term since 2026-10-30** (`docs/harness/metrics.md` §6.12, added 2026-10-30): a typing task's term is `input_latency`, from the keystroke to the start of its service, counting the queueing `ready_wait` does not see — "a keystroke that queued while the task was behind in its program shows there as a zero wait".

On the compile files the editor falls behind its keystrokes (the tables above): it does not block between them, so under B1 it stays batch class, and the term counts the queue. §4's argument rests on the editor blocking after each burst and on the term being the wake-to-run wait; on these files neither holds.
