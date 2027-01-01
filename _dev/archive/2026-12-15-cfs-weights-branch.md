# The CFS weights branch: importance weights in place of the batch class, and whether they help

> Status: memo · Created 2026-12-15 · Updated 2026-12-15
> Branch `exp/cfs-weights` only, an experiment off `main` at `bde3dc44`. It changes no contract on `main`.

## What the branch changes

- **The batch class is gone.** The behavioural batch class (B1), `batch_bandwidth_cap` (stages V, AE) and LOTTERY (whose tickets were split by B1) are removed. The simulator refuses a config that carries the cap.
- **CFS is added** (`simulator/src/sim.cpp`, `Cfs`, stage CW), after Linux's completely fair scheduler:
  - vruntime in exact integer arithmetic;
  - slice = max(min_granularity, period · w / Σw), period = max(sched_latency, nr · min_granularity);
  - gentle sleeper placement at min_vruntime − sched_latency/2;
  - wakeup preemption past wakeup_granularity scaled to the waker's weight;
  - Linux's sysctl defaults: 6 ms, 0.75 ms, 1 ms.
- **The recognizer states importance as a number.** A weight per process name on the cgroup v2 `cpu.weight` scale: 1–10000, 100 the default (nice 0).
  - The key is the name a recognizer sees: the arrive's `name`, a replayed thread's process name, a spawn-table entry's `name`.
  - Only the weights change between schedule entries; the algorithm stays CFS.
  - A CFS→CFS entry is a reweight: the holder is settled under the old weights and re-armed under the new. An entry with the same weights and params changes nothing.
- **A context-switch cost.** A lane holder other than the last one pays `context_switch_us` of lane time (schedule field, default 5 µs) before its RUN work starts.
  - The default is an assumption, not a measurement; cache effects are not modelled.
  - The policy is charged the cost (slice and vruntime); the RUN's demand is not.
  - The trace header carries the value, and `simulator/tools/trace_check.py` takes it out of each occupancy by the same rule.
- **The daemon has no driver table.** Its conditions:
  - `fixed`: the boot default (`harness/boot-defaults/cfs.json`), every task at 100. The control.
  - `focus`: the focus holder's name at 932 (nice −10), the rest at 100. The foreground boost shipping desktops use.
  - `random`: a seeded nice draw per name.
  - `llm`: Claude reads the snapshot and answers a weight per name, through the Anthropic Python SDK with structured output. Every answer is kept in a record/replay store.
  - `oracle`: replays a searched weight file (below).

## A defect on `main`, fixed in two places

A task the idle band holds out could still preempt the lane holder. It happened on two paths:

- `boundary()` let an idle-parked task preempt.
- `maybe_preempt()` let a waking idle task preempt a non-idle holder before `idle_gate()` parked it.

Either way the policy picked the holder straight back. The trace got a zero-length `run_end(preempt)`/`run_start` pair, which the harness reads as a preemption, and a non-idle task was preempted by an idle one. Stage AK guards both paths.

- **Where.** The fix is on this branch and, separately, on branch `fix/idle-band-self-switch` off `main` (`be5c4138`, not merged).
- **Regression against `main`'s `src/sim`.** 129 coreset files × {boot default, an MLFQ/EDF/LOTTERY/MLFQ/FIFO mix}:
  - 248 of 258 runs are byte-identical.
  - The 10 others are the idle-carrying files. Each equals `main` on the harness's lines once the pairs are removed: `c1-backup` 8 913 pairs, `c7-backup` 7 771, `c2-p3b` 3 032.
- **Why not merged.** Merging changes the simulator version and the traces of the idle-carrying files, which pinned experiments read.

## Verification of the simulator change

- **Regression.** At a switch cost of 0, under MLFQ/EDF/FIFO, on all 129 coreset files × 2 schedules, traces equal `main`'s except the header and the self-switch pairs above.
- **Unit tests.** `make -C simulator/src check` passes, including:
  - `test_cfs_weights.py`: proportional share, the default weight, a reweight, the process key, wakeup preemption, the refusals, a no-op reweight.
  - `test_ctx_switch.py`: the cost's accounting and its agreement with `trace_check`.
  - `test_idle_class.py` e-held: stage AK.
- **Mutants.** Each new test fails on its mutant (`weights-ignored`, `switch-free`, `idle-held-preempts`).

## A search-based oracle (built, then set aside)

- **Why search.** The ground truth carries no per-task "right weight", so `harness/tools/weight_oracle.py` searches for one instead of reading it.
- **Search space and method.** The search runs over the recognizer's own action space: a weight per running name at each query point. It uses coordinate descent on a nice grid.
- **Objective.** The scoring spec's terms as relative improvements over `fixed`.
- **Positive control.** The search starts at `fixed` with J = 0 exactly.
- **First result.** On `c2-p1a`: J 0.658 after 32 runs; harness scores fixed 0.50, focus 1.44, oracle 1.50.
- **Why set aside.** The team chose to evaluate without RQ0's judging (next section), so the oracle and `harness/tools/weight_run.py` remain in the branch unused.
- **Open question noted.** The scorer counts an oracle-worse term as share 1 for every condition, which inflates scores when weights trade one term for another.

## The standalone performance check

`bench/perf_eval.py` uses none of RQ0's judging: no scoring spec, no oracle normalisation, no K-of-N. The coreset files supply CPU usage patterns. Each condition is compared with `fixed` on metrics read from the trace alone:

- **Foreground delay.** The time a task holding the focus was runnable but off the lane, preemptions included (Linux's schedstat run_delay over the focus windows). This is the headline outside games. Wakeup preemption already serves a waking foreground task at once under CFS whatever the weights, so what weights change is the share under sustained contention.
- **Contended wakeup latency, p99.** Wakes where another task held the lane.
- **Deadline miss rate.** Over the periodic jobs.
- **Background CPU and turnaround.** For the tasks that never hold the focus.
- **Frame latency.** For multi-stage periodic chains (a game's frame pipeline), read from the programs. A frame runs from the head's tick to the last stage's completion; it is late past one period.

**Data and scope.**
- The local `dataset/build` is the 2026-10-31 release. It is not the current manifest's build: the 2026-12-08 rebuild on archetype library v0.3 is not published, and building it needs about 10 GB on a host with 22 GB free.
- The 44 core files of 20 MB or less were run. The 7 larger ones (c1-compile, c1-ml-train, c1-transcode, c4-compile, c6-dual, c7-ml-train, c7-transcode) were left out for memory.
- Every condition runs on the same data and simulator, so the comparison holds within the branch. It does not carry to `main`'s RQ0 numbers.

**LLM.**
- Model: Claude Haiku 5.5, effort medium.
- 47 distinct prompts over the 93 query points: 33 308 input and 13 594 output tokens, about $0.01.
- The answers are in `bench/results/2026-12-15/llm-responses.jsonl`. `perf_eval.py --responses … --offline` replays them with no API call.

### All 44 files: files improved against `fixed` (1 % band)

| condition | fg delay better | worse | contended p99 better | worse | miss rate better | worse |
|---|---|---|---|---|---|---|
| **llm (Haiku 5.5)** | **24** | 2 | **14** | 1 | 1 | 0 |
| focus | 22 | 3 | 12 | 3 | 1 | 0 |
| random (mean of 3 seeds) | 14 | 13 | 11 | 11 | 1 | 2 |
| MLFQ (`main`'s scheduler) | 11 | 19 | 0 | 24 | 0 | 6 |

- **No contention, no effect.** 18 files have no foreground delay under any condition: the foreground never contends, and weights cannot matter there.
- **Background cost.** Background CPU totals are unchanged. Turnaround of exiting background jobs rose 1–15 % in six files under `focus` (largest: `c7-video-edit`, 36.1 → 41.6 s).
- **Large foreground gains (fixed → focus → llm):**
  - `c2-p1a` 15.7 → 1.8 → 1.7 s
  - `c3-workday` 9.4 → 1.8 → 0.36 s
  - `c7-compile` 153 → 29 → 13 s
  - `c7-dev` 4.95 → 0.47 → 0.022 s
  - `c7-video-edit` 8.3 → 1.3 → 0.12 s
- **Where llm loses to focus: the render files.** The model read `kdenlive_render` as an export the user waits on and weighted it 800 beside the editor's 1000, as its prompt invites. Editor delay rises against `focus`, while the render's turnaround falls:
  - `c1-render`: 0.06 → 0.84 s editor delay; 23.7 → 23.5 s turnaround.
  - `c7-render`: 0.63 → 3.85 s editor delay; 25.2 → 23.1 s turnaround.
  - Whether that is right depends on whether the user wants the export: the question `background_wanted` asked.

### Games: end-to-end frame latency

Late frames (%, a frame longer than 16.7 ms):

| file | situation | fixed | focus | **llm** | random | MLFQ |
|---|---|---|---|---|---|---|
| c2-p2a | game + download | 27.2 | 28.7 | **0** | 12.0 | 27.7 |
| c2-p2b | game + download | 27.2 | 28.7 | **0** | 14.6 | 27.5 |
| c7-gaming | game | 99.6 | 99.0 | **0** | 100 | 100 |
| c4-gaming | game | 20.1 | 20.1 | **0** | 21.1 | 20.3 |
| c2-p2a-idle | game + idle-class download | 0.31 | 0.02 | **0** | 0.30 | 0.89 |
| c1-gaming | game | 0.25 | 0.31 | **0.03** | 0.20 | 0.33 |

Frame p99 (fixed → focus → llm):

| file | fixed | focus | llm |
|---|---|---|---|
| c2-p2a | 4.1 s | 2.2 s | 16.1 ms |
| c7-gaming | 124 ms | 115 ms | 15.1 ms |
| c4-gaming | 64 ms | 57 ms | 15.3 ms |

- **Why llm wins.** The game is a 17-stage chain:
  `Troy.exe` (60 fps timer) → `wineserver` → `Task worker` ×4 → `dxvk-cs` → `dxvk-submit` → `winepulse` ×2 → `FAudio` → `Troy.exe` ×6.
  - The chain needs 90–95 % of the CPU.
  - The LLM raised the chain's threads together, by their meaning (renderer, audio, workers), and lowered `steam` and the upgrader.
  - `focus` raised the focused thread's name alone, so the chain's other stages lost to the download.
- **The earlier metric understated this.** The focused thread's own wait was milliseconds in every condition; the frames were seconds behind.
- **Background cost.** Background CPU stayed within 1 % of `fixed` (c2-p2a 807 → 809 s).

### Where llm was worse than `fixed`, and why

- **c3-evening is overloaded and dropped from the frame comparison.** Its game chain needs 24.2 ms per 16.7 ms frame, 145 % of the single simulated CPU. No scheduler keeps up: every condition has 100 % late frames, and the foreground-delay comparison there (llm 12.9 → 20.5 s) sits inside that regime. A multi-core machine would not be in this state; this is the single-lane model's limit.
- **c3-evening, isolated by counterfactuals on the game segment (foreground delay of the focused thread):**

  | schedule | delay |
  |---|---|
  | fixed | 12.5 s |
  | llm as answered | 20.2 s |
  | every name at 1000 (fixed's ratios) | 12.5 s |
  | llm ÷ 10 (llm's ratios) | 18.5 s |
  | llm with `wineserver` 1000 | 12.6 s |
  | llm with `Task worker` 1000 | 20.4 s |
  | llm with the audio threads 1000 | 20.3 s |

  - **The cause is ratios, not scale.** Within the game, the model left `wineserver` at 100 while the chain around it ran at 800–1000. The chain stalled at that stage, its later `Troy.exe` stages ran late into the next frame, and the focused thread waited behind its own siblings: their lane time while it waited went from 7.4 to 15.2 s.
  - **A semantic miss, with mitigation.** Wine routes a game's system calls through `wineserver`, so it belongs to the game. In the three feasible game files the same answer cost nothing (`wineserver` at 1000 changes their results by under 10 %).
- **c6-fold.** 0.271 → 0.292 s. The llm answer equalled `focus`.

### Limits

- **Single CPU.** One simulated CPU.
- **Context-switch cost.** 5 µs, assumed.
- **Stale data.** The 2026-10-31 data, not the current build. The 7 largest core files are not run.
- **Name-keyed weights.** They cannot separate threads that share a name: the seven `Troy.exe` threads always weigh alike.
- **Metrics.** The metrics are this branch's own, not checked against `docs/harness/metrics.md`.
- **One model.** One model (Haiku 5.5), one effort, one prompt, one run; the prompt was written once and not tuned on these files.

## The harness on this branch

- **Per-file test results against `main`.** Run with memory caps.
  - **Same as `main`:** boot_defaults, check_mlfq_levels, evaluator, experiment_spec, guards, manifests, primitives, reader, records, scorer, third_gate, and the failures `main` also has (mock_simulator 1, row_pairs 1, scoring 3, second_gate 3).
  - **integration_gate:** 29 passed after its assertions were moved to the branch's schedules.
  - **Fail on the branch only:** grader, reruns, runner, search, tuning, mock_daemon. They read the deleted driver table and are not ported.
- **What replaces the runner.** `bench/perf_eval.py` (standalone) and `harness/tools/weight_run.py` (scorer-based).

## Reproducing

- **Build.** `make -C simulator/src sim`.
- **Data.** The 2026-10-31 coreset under `dataset/build/coreset-single`.
- **Core files.** `python3 bench/perf_eval.py --files all --max-mb 20 --responses bench/results/2026-12-15/llm-responses.jsonl --offline --model claude-haiku-5-5 --out OUT` reproduces `bench/results/2026-12-15/core-44/`.
- **Game files.** `--files c1-gaming,c2-p2a-idle,c2-p2a,c2-p2b,c3-evening,c4-gaming,c7-gaming` reproduces `games/`. The frame columns are in `runs.csv`.
- **New LLM answers.** Drop `--offline` and sign in with `ant auth login`, or set `ANTHROPIC_API_KEY`.
