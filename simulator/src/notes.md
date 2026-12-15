# src/sim.cpp — build notes and conformance audit

> Working notes for the reference simulator in this directory. Records what `sim.cpp`
> currently implements, how it was verified, and where it stands against the repo's
> contract documents. Not a normative spec — the contracts under `docs/` win.

## 1. What this is

`sim.cpp` is a one-lane discrete-event scheduler simulator: a pure function
`(workload.json, config-schedule.json?) → JSONL trace`. It was carried from an
earlier snapshot (stage I: core + MLFQ + preemption + gen, with a hardcoded `main`
and no loader) to **stage R** (full instruction set, workload loader, config
schedule with policy handoff) and then **stage S** (EDF + LOTTERY — all four algorithms of
the frozen menu), **stage T** (children traced under their spawn_table id) and **stage U**
(config-switch semantics: MLFQ cold start, same-algorithm entries, drain), matching the
one-rung-at-a-time ladder in `../steps/`.

**2026-10-28 (Z — conformance (e), the strict idle class):** the loader reads `declared_class` (an
optional field — absent means `normal`, so the hand fixtures and the 2026-09-04 build carry no idle
task), and an idle task runs only when no non-idle task is runnable, a waking non-idle task
preempting a running idle one at once, under every algorithm (the 2026-10-08 declared-class memo §2).
A second band alongside V's cap: `idle_gate()` holds every runnable idle task out of the policy's
ready set while any non-idle task is runnable, giving them back — ordered by the algorithm — only
when none is. Ladder rung `steps/sim_z.cpp`; `src/sim == steps/sim_z`. Verified on the rebuilt build:
the no-idle files stay **byte-identical to `sim_y`** (`has_idle_` false → the band is a strict no-op,
so V/W/X/Y do not regress — checked on 7 files × {no schedule, mock-switch}); the 7 files that carry
an idle task (`c1-backup`, `c1-indexing`, `c2-p1b`, `c2-p2a-idle`, `c2-p3b`, `c7-backup`,
`c7-indexing`) all terminate with reruns byte-identical, and a trace replay finds **0 violations** of
"an idle task is Running while a non-idle task is Ready" — holding under MLFQ, FIFO, EDF and LOTTERY
(single-algorithm schedules) with 0 lane-lint violations. No starvation safety net (the memo's §2).
Detail: `../steps/README.md`, the z rows.

**2026-10-23 (Y — conformance (b), the TIMER skip rule):** a TIMER reached after ticks have passed
consumes the latest at once and skips the earlier ones, each a missed job with no work and a
`deadline` line `met: false` written after the late job's own (the 2026-10-07 memo; metrics §6.2).
It replaces K's backlog. `src/sim == steps/sim_y`: 200/200 on the 2026-09-04 build, 129/129 on the
rebuilt one. On the 2026-09-04 build the harness's guard messages go from 73,271 to 22, all of them
input left unconsumed at the run's end; `mock-media`, re-derived for the skip rule, now matches
line for line but for same-µs order. Detail: `../steps/README.md`, the y rows.

**2026-10-23 (X — conformance (a), with Q2):** a `ready` line at every completion of a blocking
primitive, at zero wait when it did not block — a WAIT met from a mailbox, a TIMER in backlog, tick 0
in the arrival step — and RUNs joined without a block are one occupancy: `boundary()` steps the
holder on its lane with no requeue and no pick, writing `x_run_cont`. A lone holder's slice expiry
writes no `run_end`/`run_start` pair (Q2). Closes §4 items 4 and 10. Ladder rung `steps/sim_x.cpp`;
`src/sim == steps/sim_x` 128/128. Verified against the contract rather than the previous binary
(every MLFQ trace changes): the harness hand fixtures line by line, conservation laws, and the
harness's own guards — lane violations 717,297 → 0 and guard messages 187,733 → 73,271 over 128
local runs, the rest being (b)'s and unconsumed input at the run's end. Fixed beside it: a task
that EXITs before its depart no longer writes a second `task_end`. Detail: `../steps/README.md`,
the x rows.

**2026-10-21 (W — spawn-table `WAKE` targets):** the loader resolves a `WAKE` target that names a
spawn-table entry, not only a top-level `arrive` id, and holds a wake that lands before the child's
birth. Without it the rebuilt build's compile files do not load at all (§4 item 13). The ladder rung
`steps/sim_w.cpp` followed on 2026-10-23 (인지오's answer, memo_261021 H3), so
`src/sim == steps/sim_<last>` holds again: 128/128 with `meta.sim` normalised. Negative control
120/120 byte-identical to the pre-W binary on the local build; positive control on two fixtures
built by the dataset's own `_object_job`/`_tree_job`. Status: `../memo/memo_261021.md` Part E.

**Ported 2026-10-20 (V — `batch_bandwidth_cap`):** the executor now applies the cap as a
work-conserving ceiling on the behavioural batch class (RQ0 conformance item (d)). The accounting
window is a token bucket, rate = cap and depth = one slice (decision D10, `../steps/README.md`).
`src/sim` equals `steps/sim_v` byte for byte on 96 coreset runs (24 files × 4 schedules) and 18
hand-workload runs, `meta.sim` normalised. Verification and the two defects found on the way:
`../steps/README.md`, the v rows; status `../memo/memo_261020.md` Part F.

**Ported 2026-10-10 (T + U):** `src/sim` equals `steps/sim_u` byte for byte after normalizing
`meta.sim`. The check covered 25 workloads (the 24 coreset files plus the harness
`mock-switch` run file) under 4 schedules each: none, the one-entry boot default, the
`mock-switch` schedule, and a 9-entry four-algorithm stress schedule. Result 100/100. The
pre-port binary differs on `c1-compile`, which serves as the positive control. Details:
`../memo/memo_261010.md` Part B.

Build:
```
g++ -std=c++17 -O2 -Wall -Wextra -o sim sim.cpp
./sim <workload.json> [<config-schedule.json>]      # trace → stdout (JSONL)
```
`sim.cpp` depends on `mini_json.hpp` (in this directory).

## 2. Stages implemented (A–AJ, CW)

| stage | feature |
|---|---|
| A–I | clock + event queue, Instr/Task/step, lane + dispatch, WAIT + wake, depart, timeslice + preemption + `gen`, Policy interface, Trace/Clock seam, MLFQ rules 1–5 (boost via `Clock::arm`) |
| J | `SLEEP` — relative wake (`now + N`) |
| K | `TIMER` + backlog — absolute grid (`t0 + k·P`), missed ticks consumed immediately |
| L | `LOOP` flattening — `LOOP_BEGIN/END` + back-jump; unbounded and bounded counts |
| M | channels + `WAKE` + mailbox — wake is channel-addressed; a wake with no waiter goes to a mailbox (never lost) |
| N | `FORK` / `spawn_table` / `fork_cap` — children born at runtime; `tasks_` is a `std::deque` so a grow does not dangle a held `Task&` |
| O | JSONL trace — 7 runtime events + `meta` header (data-contracts §9) |
| P | `deadline` events — one per periodic job, `due`/`met`/`slack_us` |
| Q | workload loader — `mini_json.hpp`, 2-pass forward-reference resolution, whole-file rejection on any violation |
| R | config schedule + `handoff()` — mid-run policy switch (e.g. MLFQ→FIFO→MLFQ) |
| S | EDF + LOTTERY behind a third seam, `TaskView` (executor-owned classes: B2 periodic, B1 batch); WAKE carries the waker's deadline down a chain; lottery PRNG seeded from the workload id; `Policy::start(params, cold)`; policy-timer epoch (fixes an R hang, §4 item 9) |
| T | a spawned child is traced under its `spawn_table` id, not a synthetic one (fixes §4 item 5) |
| U | config-switch semantics: U1 a switch into MLFQ is a cold start, U2 a same-algorithm entry leaves the holder and the queue order alone, U3 a switch out of MLFQ/EDF/LOTTERY drains until the lane is free |
| V | `batch_bandwidth_cap` enforced — conformance (d). Token bucket (D10: rate = cap, depth = one slice), `park`, the cap's own timer, one-way state transitions through `set_st` (fixes §4 item 1) |
| W | the loader resolves a `WAKE` target that names a **spawn-table entry**, not only a top-level `arrive` id — conformance item (i), see §4 item 13 (2026-10-21) |
| X | a `ready` line per completed blocking primitive, zero-wait ones included; RUN→RUN in one occupancy (`boundary()`, `x_run_cont`); a lone slice expiry keeps the lane with no `run_end` (Q2); a RUN ending at the µs of another decision is settled by its own Lane event — conformance (a) (2026-10-23; fixes §4 items 4 and 10) |
| Y | TIMER skip rule — conformance (b): the latest passed tick consumed at once, the earlier ones skipped, each a `deadline` line `met: false` (2026-10-23; replaces K's backlog) |
| Z | `declared_class` idle — conformance (e): an idle task runs only when no non-idle task is runnable, preempted at once when one wakes, under every algorithm; `idle_gate()`, a band alongside V's cap; the field is optional (absent = normal) so a file with no idle task is a strict no-op (2026-10-28) |
| AA | `WAIT children:<id>` — conformance (g): the orchestrator's wait completes when every child it spawned has ended (its `ready(wake)` at the last `task_end`), at once with a zero-wait line when none is live; not a channel, so nothing but the executor completes it; the loader refuses one naming another task and a run-file wake on that name. Fixes §4 item 14 (2026-11-11) |
| AB | (a)'s last case and the RUN-end drain (`../memo/memo_261023.md` H4, H5): a FORK that takes a free slot writes its zero-wait `ready(fork_slot)` line; a switch waiting on the drain applies at a RUN's end inside an occupancy as at a slice end, the incoming algorithm picking with the holder back in the ready set (2026-11-11) |
| AC | two mailboxes by origin — conformance (j): a `timer:` channel holds the first wake with no waiter and drops a later one with a `wake_drop` line; the k-th timer WAIT pairs with the k-th timer wake through a per-channel queue of fates, a dropped one's WAIT and the RUN after it passing with no block, work or line; `event:` queues with depth as `input:` does (2026-11-11) |
| AD | the End rule — data contracts §7: a schedule entry stamped at or after the workload's end, `T_end`, the latest time the run file writes, is never queued, so it applies nothing and writes no `config_applied` line; read by the stamp, so an entry stamped before the end that waits on the drain past it still applies; the boot entry always applies. Written by 인지오 (2026-11-13; `../memo/memo_261111.md` K1) |
| AE | the cap beside the idle class — `docs/recognition-vocabulary.md` §2 (2026-11-13): an idle-class task does not turn `batch_bandwidth_cap` on, so the ceiling applies while a non-batch task of a non-idle class is runnable. Before, a held idle task turned the cap on and the capped task kept it held, the lane free with both runnable. A file with no idle task is unchanged. Written by 인지오 (2026-11-13; `../memo/memo_261111.md` Part L) |
| AF | a fork-slot wait is a voluntary block — the batch-class memo's B1 (its 2026-11-19 correction): a FORK that finds `fork_cap` reached resets the task's CPU-since-block counter, as SLEEP, a TIMER not yet due and a WAIT that blocks do, so an orchestrator leaves the batch class at each wait for a slot as at its WAIT on its children. Before, it stayed in the class across the wait. Written by 인지오 (2026-11-19; `_dev/research/jioh/task-11.2-the-degraded-oracle/cases.md`) |
| AI | B1's counter resets at every WAIT a task completes, a wake already pending on the channel or in the mailbox included — a serving task working through a backlog takes each request with its count starting again, as a thread rebinding to each connection it serves is charged per activity (`banga-osdi99`); the batch class is a single request run past a slice. Before, a WAIT met at once left the counter, so a backlogged server stayed batch class. Written by 인지오 (2026-12-10; `_dev/docs/spec/jioh/task-13.4-rule-b1-judged-again.md` decision 8) |
| AJ | B2's periodic class seeded by a WAIT on the task's own `cycle:` channel, as by a TIMER: the k-th cycle start opens a job due at the (k+1)-th, the run file's next wake on that channel, the last start opening none — the job the harness scores (metrics §6.2; 13.3 changelog D22); the task's WAKEs carry that deadline down, and the closure through WAKE targets is TIMER's. The loader refuses a `cycle:` WAIT outside its own task and in a spawn-table entry. Before, the call's, `vo`'s and `ao`'s cycle threads were EDF's residual class. Written by 인지오 (2026-12-10; the same spec, decision 8) |
| CW | **branch `exp/cfs-weights`** (2026-12-15): the behavioural batch class B1, `batch_bandwidth_cap` (V, AE) and LOTTERY removed, AF's and AI's counter resets with them; the loader refuses a config carrying `batch_bandwidth_cap`. **CFS** added (`Cfs`): Linux's weighted fair policy — vruntime in exact integer arithmetic, slice = max(min_granularity, period·w/Σw) with period = max(sched_latency, nr·min_granularity), gentle sleeper placement at min_vruntime − sched_latency/2, wakeup preemption past wakeup_granularity scaled to the waker's weight. Weights (cgroup v2 cpu.weight, 1–10000, default 100) are keyed by the name a recognizer sees — the arrive's `name`, a replayed thread's process name from `processes`, a spawn-table entry's `name` — and a CFS→CFS entry is a reweight: the holder settled under the old weights and re-armed under the new. **Context-switch cost**: a holder other than the last one pays `context_switch_us` of lane time (schedule top-level field, default 5 µs, an assumption) before its RUN work; the policy is charged it, the RUN is not; the header carries it and `tools/trace_check.py` takes it out of each occupancy. Fixed beside it: at `boundary()` a task the idle band holds out could still preempt the holder, which was re-picked at once — a zero-length `run_end(preempt)`/`run_start` pair on `main` (8 912 on `c1-backup` under the boot default). Verified: at cost 0 under MLFQ/EDF/FIFO, all 129 coreset files × {boot, a 5-entry MLFQ/EDF/FIFO mix} are byte-identical to `main`'s `src/sim` but for the header and, in the 8 idle-carrying runs, exactly those pairs. The ladder (`../steps/`) is not extended: `src/sim` no longer equals its last rung |

## 3. Verification performed

**Stage S (2026-10-01)** — against `../steps/sim_s.cpp`, normalizing only `meta.sim`:

- **Regression**: with no schedule and with an MLFQ→FIFO schedule (no MLFQ re-entry), `sim_s`
  is byte-identical to `sim_r` on all 24 coreset files (48/48).
- **New paths**: mock-switch, EDF-only, LOTTERY-only (`batch_share` 0.15), and an 8-entry
  MLFQ→EDF→LOTTERY→FIFO→LOTTERY→LOTTERY→EDF→MLFQ schedule — all 24 files terminate, rerun
  byte-identical, and `src/sim` == `sim_s` (96/96).
- **Behaviour** (hand workloads): `edfheavy` (TIMER 16.7 ms, 12 ms burst, plus a hog) — EDF
  meets 599/599, MLFQ 0/250. `share2` (one periodic task + one hog, both always runnable) —
  the batch class gets 14.8% at `batch_share` 0.15 and 49.1% at 0.5. Seed control: changing
  only `meta.id` changes a LOTTERY trace.

The stage-R record below stands for R's own scope:

Golden reference: `../notes/sim_r.cpp` (the ladder's final rung), compiled and run
on the same inputs. Comparison normalizes only the `meta.sim` field
(`"src/sim"` vs `"notes/sim"`), the sole intentional difference.

- **All 24 coreset workloads** (`dataset/build/coreset-single/*.workload.json`) →
  **byte-identical** trace to `sim_r`, up to 1,522,416 lines (`c6-dual`).
- **Config-schedule path** — a real coreset workload run under a hand-written
  MLFQ→FIFO→MLFQ schedule → byte-identical to `sim_r`; 3 `config_applied` events,
  handoff exercised.
- **Determinism (non-negotiable 4)** — same input run twice → byte-identical
  (`c1-office`, `c1-compile`, `c1-gaming`).
- **Feature paths actually exercised** (not dead code): FORK (`c1-compile` spawns
  100 children, `report()` confirms), deadline (`c1-gaming` emits 4,482),
  MLFQ demote/boost, all five `ready` causes.
- Compiles clean under `-Wall -Wextra`.

## 4. Conformance audit against the contract docs

Checked against `docs/simulator/simulator-guide.md` (normative),
`docs/simulator/interpretation-contract.md` (normative), `docs/data-contracts.md §9`,
`dataset/schema/workload.schema.json`, and `docs/harness/metrics.md`. This audit is
independent of the `sim_r` comparison.

### Conforms (verified against the docs)

- **Non-negotiables (guide §2), all 7**: two inputs only; one lane; integer µs (no
  float in time arithmetic); zero runtime randomness / byte-identical reruns;
  `ground_truth` never reaches the core (loader reads `meta.id` + `events` only);
  the trace keys on `id` (`sid`), scheduling never branches on `name`; pinned vs
  emergent timing respected.
- **Instruction set (guide §4, schema §A10)**: all 8 ops present with the specified
  semantics — RUN demand preserved across preemption, TIMER backlog, FORK cap
  wait-for-slot, unbounded/bounded LOOP, channel WAKE, mailbox.
- **Trace (data-contracts §9)**: exactly the 8 event types (`meta` + `task_arrive`,
  `task_end`, `ready`, `run_start`, `run_end`, `deadline`, `config_applied`);
  diagnostics only under `x_`. Field-level: `ready.cause` covers all five enum
  values; `run_end.reason` ∈ {block,preempt,exit,depart} with `blocked_on` present
  only on `reason=block`; `deadline` carries `due`/`met`/`slack_us`;
  `config_applied` carries `index`/`algorithm`/`provenance`.
- **Config schedule (guide §3)**: first entry at `t_us:0` required (rejected
  otherwise); entries applied in order; same-µs tie-break puts ConfigApply first
  (§9.3 / decision D1); `condition`/`provenance` logged, never branched on; policy
  switch via `handoff()`.
- **Loader (guide §2.1)**: whole-file rejection on any violation (no repair/skip);
  2-pass forward-reference resolution; LOOP flattening.

### Gaps / divergences (against the docs)

1. ~~**`batch_bandwidth_cap` not enforced**~~ — **done in stage V (2026-10-20).** The loader
   reads the field (null → no ceiling) and the executor applies it to the batch class while a
   non-batch task is runnable. The accounting window the batch memo §7 item 3 left to this tree
   is D10: a token bucket, rate = cap, depth = one slice, so contiguous batch interference is
   bounded by the quantity the algorithm already imposes on everyone and no new constant is
   invented; the implied window is slice/cap. The two unit tests of the batch memo §7 item 6 are
   in `../tests/test_batch_class.py` (2026-11-11, black-box through `x_cap_park`; `make check`).
   Remaining in this area: the `x_batch_class` diagnostic (V emits `x_cap_park` instead, which
   records the throttle rather than the class; held back for the trace's cost, memo_261111 J), and
   checking that the rebuilt core set's batch tasks enter the class as §4 predicts. Two consequences need 인지오's confirmation, both in
   `../memo/memo_261020.md` Part F: under FIFO the cap must preempt, since a ceiling over a
   non-preemptive algorithm has no other lever; and a stretch that opens mid-occupancy leaves a
   debt rather than re-arming the holder, bounded by one grant (measured: one bucket depth).
2. ~~EDF and lottery policies not implemented~~ — **done in stage S.** Remaining:
   no executor starvation safety net (EDF's deadline class and FIFO have no horizon); no
   range clamping or cross-field rule 5 (`batch_share ≤ cap`) in the loader — like MLFQ, it
   trusts the composed config upstream. Under FIFO the B1 threshold uses the boot default's
   `timeslice_us` (10000) — the boot-default memo §5 already says to read the batch-class
   memo's "2000 µs" as 10000.
3. **TIMER `t0` conflict** — code sets `t0` at the *first TIMER execution*
   (`sim.cpp` timer_next init; decision D4), but `metrics.md §11 item 4` states
   `t0` = the task's *arrival time*. guide §9.2 lists this as an open question.
   The two coincide for any periodic task whose program starts with its TIMER, so no
   coreset trace is affected. *(Corrected 2026-10-01: 12 periodic tasks do arrive
   mid-run — `c3-evening`, `c4-compile` — but all are TIMER-first; the earlier "all
   arrive at t=0" was wrong.)* Guide §9.2 leaves the pick to the builder, so this is
   ours to pin, not a question for 인지오.
4. ~~**No `ready` line for a blocking primitive that completes without blocking**~~ — **fixed in X
   (2026-10-23)**, with item 10. The record as it stood —
   `metrics.md §11 item 1` assumes a `ready` line is emitted at *every* completion
   of a blocking primitive, "at zero wait when it did not block." The code does not:
   a backlog-consumed TIMER tick and a mailbox-satisfied WAIT just advance `pc`.
   Measured: `c1-gaming` emits 4,482 `deadline` but only 218 `ready(cause=timer_tick)`.
   If the harness counts jobs from `ready(timer_tick)` lines (§6.2 B3), this diverges.
5. ~~**`spawn_entry.id` ignored**~~ — **fixed in T (2026-10-10).** The loader dropped the
   spawn entry's `id`, and children were traced as `parent.N` (`build.1`). The harness
   `reader.py` registers them as `build.c1`. Children are now traced under the file's id.
6. **Loader does not re-check linter invariants** — id uniqueness, `spawn_table`
   present iff FORK, program ends in EXIT or has a `depart`, unbounded LOOP only in
   segment-bound tasks. These are linter invariants the JSON Schema does not enforce;
   the loader trusts the canonical (machine-generated) file. **Narrowed 2026-10-24:** an
   `arrive` with a `spawn_table` and no `fork_cap`, or a `fork_cap` below 1, is refused by
   name (`../memo/memo_261021.md` H2: a build with no parallelism cap is not a shape the
   contract has). Before, a missing cap died on the generic missing-key message and a cap of 0
   ran unbounded. The rebuild's 13 tables all carry 48.
7. ~~**No output-path / gzip / invocation handling**~~ — **done, conformance (h).** The flags,
   gzip on `.gz` and exit 0 only once written came on 2026-10-28 (`8dab1176`). On 2026-11-11:
   the header's `sim` is `simulator@<12 hex>`, the git blob hash of `sim.cpp` + `mini_json.hpp`,
   passed by `Makefile` (`make version` prints it for the runner's machine configuration, which
   cross-checks it against every trace); `--schedule` is required; and the binary takes exactly
   the three flags — a positional argument, an unknown or repeated flag is refused (exit 2). The
   positional form lives on in the last ladder rung, `../steps/sim_ae`, for hand runs.
8. **§9-open-question decisions not in the normative contract** — D1–D5 (tie-break,
   mailbox, depart, TIMER `t0`, policy switch) are recorded in `../notes/README.md`
   (untracked), but guide §9 wants them absorbed into the contract docs.

9. **Fixed in S — policy timers outlived a config apply.** Each MLFQ `start()` armed one more
   boost chain and none was cancelled; the chains kept each other alive past `arm()`'s stop
   rule. `sim_r` on `c1-compile` × mock-switch never terminates (measured: 24M lines,
   virtual t ≈ 45 h after 15 s). Fixed with a config epoch on `PolicyTimer`. Changes traces only
   for schedules that re-enter MLFQ.
10. ~~**Not fixed — a RUN→RUN boundary without a block breaks the occupancy record.**~~ **Fixed in X
   (2026-10-23)**: one occupancy, `x_run_cont` at each boundary, the zero-wait line inside it; the
   lone-holder slice expiry of Q2 goes with it. The record as it stood — When a
   RUN ends and the next instructions reach another RUN without blocking (WAKE, backlogged
   TIMER, mailbox-satisfied WAIT, FORK), `advance()` emits `ready cause=arrive`, gives up
   the lane **without a `run_end`**, and requeues the task. Boot MLFQ: 35,803 of 86,239
   `ready` lines in `c1-gaming` (41%), 43,098 of 175,443 in `c2-p2b`. metrics.md §6 expects a
   zero-wait `ready` with the real cause *inside* the task's own occupancy, and guide §5 says
   there is nothing to decide between events — so the holder should keep the lane. The
   trace-clarifications memo (2026-09-07) §4 already answers it: emit the line "with the task
   already running", no fake `run_end`/`run_start`. Not a question — owed implementation,
   and the top priority: the harness's `records.py` on unchanged `sim_r` traces raises 4,798
   guards on `c1-media` alone (no `ready(timer_tick)` for tick 0, so every job is paired one
   iteration late and reads as a miss). The fix also closes item 4 and changes every MLFQ
   baseline trace. Under LOTTERY it also means a re-draw at every RUN boundary.
11. **EDF collapses on the gaming files — because of how chain stages are classed.**
   `c1-gaming` under EDF meets 5 of 5,664 deadlines. *(Corrected 2026-10-01: this was first
   written up as "overload, not a bug". The overload is real — utilization 1.46 per the
   coreset guide — but the head's and the compositor's deadlines collapse only because S puts
   the 16 WAKE-driven chain stages in the deadline class; with that off, 7,372/7,372 are met.)*
   The docs disagree on that class (vocab §2 and the pair review vs batch-class memo B2), and
   it flips `c2-p2b`'s frames under EDF from 0% to 99.8% missed — asked of 인지오 in
   `../notes/note-for-jioh-edf-chain-stage-class.md`. **Answered 2026-10-10: deadline class,
   inherited deadline (head tick + one period) as implemented — no code change.** The EDF numbers
   must be re-measured once 인지오's dataset rework lands (`c1-gaming` loses the compositor;
   `c2-p2b`'s clamscan becomes unattended-upgrade).
12. **Fixed in S — EDF slice-boundary preemption.** A residual task preempted in the same µs
   as its slice end kept the fully used slice, so its next dispatch had horizon 0 (600
   zero-length occupancies on the boot-default memo's video/music/scan scenario). Now counted
   as a slice end. The status of everything above is recorded in `../memo/memo_261001.md`.
13. **Fixed in W — a `WAKE` naming a spawn-table entry rejected the whole file.** `compile_prog`
   resolved every target against the top-level `arrive` id table, so the rebuilt build's make
   jobs — six member processes waking each other by spawn-table id (9.6 D19), and the module
   build's trees of 6/6/8/10 (9.10 D53) — failed to load: `"WAKE target is not a top-level
   task: build.j1.gcc"`. It rejected `c1-compile`, `c7-compile` (both judging files),
   `c3-workday`, `c4-compile`, `c6-dual`, 8 compile variants and 188 generated files. Found by
   the 2026-10-10 dataset audit as blocker 1; relayed in the 2026-10-17 rebuild memo. It is
   **not** one of the eight `simulator-conformance` items. W resolves such a target to a
   negative slot that the child's birth fills, and **holds** a wake that arrives before the
   birth instead of dropping it — `fork_cap` is a multiple of six while the trees are 8 and 10
   members, so the cap splits a job and a job's root can wake a member not yet forked; dropping
   it deadlocks the job (measured: 6 of 13 and 10 of 19 tasks never end). Details and the
   negative/positive controls: `../memo/memo_261021.md` Part E.
   **Invisible on the local build** — the 2026-09-04 build predates the structure and its
   `c1-compile` has zero child WAKE targets, so this and the rebuild have to land together.

14. **Fixed in AA — a child's end could retry a FORK its parent was not waiting on.**
   `on_task_end` took a parent blocked with no channel (`wait_chan < 0`) to be waiting for a fork
   slot, but a parent blocked on SLEEP or TIMER has no channel either: a child ending then wrote a
   false `ready(fork_slot)`, re-stepped the parent from its SLEEP and pushed a second Unblock
   (hand workload `g-sleep`: HEAD writes the line at 1000 while the parent sleeps to 5000). It now
   asks why the parent blocked (`blocked_by`). No dataset file reaches it: an orchestrator runs
   only RUN and FORK before its children wait, and the module build's SLEEPs come after it, when
   no child is live (checked on `c1-compile`, `c3-workday`, `c7-compile`). Before AA that tail
   never ran at all.

### Deferred (cannot be settled from code alone)

> **Indexed in `../memo/memo_261021.md` Part B**, the single entry point for everything addressed to 인지오.

- ~~Gaps 3 and 4 are also the behaviour of the reference `sim_r`. Whether the code is
  wrong, or `metrics.md §11` describes the harness's *mock* rather than a hard
  requirement, or the harness in fact reads `deadline` lines — is a contract-reading
  question for 인지오, not decidable from the simulator source.~~

  **Both settled; nothing deferred here (corrected 2026-10-21).** This paragraph predates the
  RQ0 gate spec's `simulator-conformance` statement, which answers it:

  - **Gap 4 is conformance item (a)**, ratified as a requirement — "a ready line at every
    completion of a blocking primitive, at zero wait when it did not block, inside the occupancy
    after the run_start (metrics doc §11 item 1)". So `metrics.md` §11 item 1 is a hard
    requirement, not a description of the mock, and the code is the side that is wrong. Owed.
  - **Gap 3 is ours**, as gap 3's own last sentence says: guide §9.2 leaves the pick to the
    builder. It is on `_dev/TODO.md` under "Ours to decide" as TIMER t₀, D4.

## 5. Bottom line

The contract skeleton is satisfied, and byte-identical to the ladder's final rung across every
coreset workload, through AE (`steps/sim_ae`, 2026-11-13). The skeleton is the 7 non-negotiables,
the 8 instructions, the trace's events (`wake_drop` the eighth runtime event since (j)), the
config schedule, determinism, and the whole-file-rejecting loader. `src/sim` and the rung differ
only in the header's `sim` and the invocation `main()`.

The `simulator-conformance` statement of `harness/experiments/rq0-gate.yaml`, as of 2026-11-11:
**(a) through (j) are all done in the code.** Stage AB added (a)'s FORK case, AA added (g), the
version string and the refusal of positional arguments finished (h), and AC added (j). The
evidence is in `../memo/memo_261111.md`. Showing them to the gate is 인지오's 10.2: every hand
fixture replayed through the binary (`../tools/replay_fixtures.py` does the replay). The one
fixture line that was open there, `mock-guards`' schedule entry past the run's end (memo_261111
I1), is closed by stage AD, the data contracts' End rule (memo_261111 K1, 2026-11-13). The
regression baseline is now the 2026-10-31 build (51 files + 78 variants), with TODO 1.3's sanity
checks automated in `../tools/trace_check.py`.

Still ours: the TIMER `t0` ruling (§4 item 3) and the other "ours to decide" lines of TODO; the
diagnostics of TODO's backlog. The mailbox merge (D2) is closed, not implemented (memo_261111 I5,
K5); the unit tests are in `../tests/`.

The integration gate passed on 2026-11-14 on `simulator@0d323c84470a` (`docs/memos/2026-11-15-integration-gate-and-cold-smoke.md`,
by 인지오). `../tests/` gained the black-box tests for the conformance items no hand fixture shows —
`test_cap_ceiling.py` (d), `test_idle_class.py` (e), `test_edf_chain.py` (f), `test_spawn_children.py`
(i, g), `test_invocation.py` (h) — and `mutants.py`, the source with each behaviour's line taken out,
on which each behavioural test must fail (`make check`, `make mutants`). The RQ0 gate spec pins the
version: a change to `sim.cpp` or `mini_json.hpp` reruns the gate before the RQ0 run.
