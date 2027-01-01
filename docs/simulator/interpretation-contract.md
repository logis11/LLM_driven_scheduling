# Interpretation Contract — workload ⇄ simulator
> Status: normative · Created 2026-08-26 · Updated 2027-01-01

The contract between the workload dataset and the simulator: what each instruction and each channel of a canonical workload file means, and how the simulator turns the file into scheduled threads. The file's fields, the schedule and the trace are `../data-contracts.md` §4, §7 and §9. What the simulator must do as a whole is gathered in `simulator-guide.md`. The decision record of the grammar is `_dev/archive/2026-08-26-workload-generation-grill.md` (its decisions D10 to D16). The document as it stood before 2027-01-01, its section 6 on the game chain and its section 7 on lane scaling among it, is at the tag `docs-before-14.12`.

The simulator reads **canonical workload files only** — never timelines, never `archetypes.yaml`. How a file is composed and compiled is `../workload/building-plan.md`.

A **task** here is one program with an id: a thread of a listed process, or a child a program forks. A **listed process** is one with a record and a `pid` in the file's process table, and a **child started mid-run** a process whose start is an outcome of scheduling, which has neither (`../data-contracts.md` §4).

## 1. The simulated machine

- **One lane.** There is one CPU, and the scheduler answers "who holds the lane until the next event." CPU only; no GPU axis in any schema.
- **Virtual time**, discrete-event; integer microseconds throughout.
- **RNG-free simulator.** All randomness is resolved at compile time into the canonical file, and the simulator draws nothing. Same workload file and same schedule give the same run. `meta.sampled` records the seed and the library, `archetypes.yaml@<git blob hash>`, named by the hash of its content, so every concrete number traces to what it was drawn from.

## 2. The governing timing principle

> **Compile time resolves all randomness; run time resolves all timing that scheduling can influence.**

- **Exogenous times — pinned absolute in canonical:** the arrivals of listed processes and of top-level threads; segment-bound departs (the user closing an app); wake events — keystrokes, an application's other outside events, the starts of the cycles of a video, an audio player or a call, a hidden tab's own timer wakes; and the times of `WAIT_UNTIL`, a recorded thread's wakes from outside. These are user behaviour or the program's own measured timing; the scheduler cannot affect them.
- **Endogenous times — emergent at run time:** departs of finite tasks (the program reaches EXIT when the scheduler lets its work finish), spawn moments inside an orchestrator's fork loop, and every hand-off from one thread to another. These are scheduling outcomes; pinning them would make the workload open-loop and erase the difference between conditions that the experiment measures.

A pinned time is when a wake comes, not when its thread runs: a thread still at earlier work at the time of a `WAIT_UNTIL` or of a wake reaches the wait late, and goes on from there.

Every rule in this contract is an instance of this principle.

## 3. Event grammar — six primitives

Each task is a small program over six primitives, `RUN`, `SLEEP`, `TIMER`, `WAIT`, `WAKE` and `FORK` with `EXIT`; `WAIT_UNTIL` is a form of `WAIT`, and `LOOP` is control flow. The instructions are taken in order. Archetypes exist only at compile time: no instruction and no field of a file refers to one. A task's id can hold the same word as an entry of the library, as `snap-refresh.t000` does, and nothing is read from it.

| primitive | semantics |
|---|---|
| `RUN(duration)` | burn CPU for `duration` of lane time (may be preempted; duration is CPU demand, not wall time). What is left of it after a preemption is run when the task next holds the lane |
| `SLEEP(duration)` | voluntary relative wait; task not runnable until now+duration. A duration of 0 stands in files, where the recorded wake came before the recorded switch-out: it is a block all the same |
| `TIMER(period)` | absolute periodic wake on the grid t₀ + k·period, drift-free, t₀ the task's arrival. Reached after one or more ticks have passed, the task consumes the last passed tick at once and skips the earlier ones, each a missed job with no work. Its `deadline` lines are `../data-contracts.md` §9's |
| `WAIT(channel)` | block until a WAKE (or exogenous wake event) on `channel`. A wake that comes while the task is not blocked on its channel is held for it, by the channel's kind (below). `WAIT children:<id>` completes when every child the task spawned has ended, and without blocking, with a zero-wait `ready` line, when none is live at the WAIT (§5) |
| `WAIT_UNTIL(t)` | block until the absolute time `t`, or pass at once if `t` has passed: a `WAIT` on a channel of the task's own that nothing else names, ended by an exogenous wake at `t` — its lines a WAIT's, `ready(wake)` at `t`, or at once where the task reaches it later. In a top-level program only, outside a LOOP, its times in program order |
| `WAKE(target)` | make `target` runnable (waker–waiter edges). `target` is any task id of the file, a spawn-table child included. It ends the target's WAIT on any channel, or is held for the target's next WAIT. A wake sent to a child not yet forked is held and taken at its birth |
| `WAKE(target, channel)` | the WAKE names one of a top-level target's own `input:`, `event:` or `app:` channels, `<kind>:<target>` or `<kind>:<target>@<waker>`, and ends the target's WAIT on that channel alone; a target not waiting on it holds the wake there with depth, as an exogenous wake is held |
| `FORK` / `EXIT` | create the next child from the spawn table, waiting for a slot at `fork_cap` (§5) / terminate this task |

`LOOP(count, body)` repeats its body `count` times, or, with `unbounded`, until the task's depart.

**What the files hold.** No file the rule gives holds a `TIMER` or a `LOOP` (`../data-contracts.md` §4); the compiler writes a `TIMER` for a periodic entry compiled from its tables, and a `LOOP` nowhere. A program that holds a `TIMER` begins with it, a LOOP's body counting, so that its first execution is the arrival (`dataset/tools/wlc/linter.py`, `lint_canonical`). A `RUN` of 0 is not written: a wake that cost no CPU is compiled to its wait alone, so two waits can stand with no `RUN` between them.

**Periodic work is never a loop of SLEEPs:** relative sleeps drift under delay, silently lowering demand exactly where the CPU is contended. A recorded application that plays waits for each cycle on its `cycle:` channel, ended by an exogenous wake at the cycle's recorded time; an entry compiled from its tables uses `TIMER`.

### The channels

A channel is a name a task waits on. Its kind, the word before the colon, says what a wake on it is and how a wake that finds the task not waiting is held.

| Channel | Who waits on it, and for what | What ends the wait | A wake that comes early |
|---|---|---|---|
| `input:<thread>` | the thread the X server wakes, for a keystroke; the thread that serves it, for the last hop of the keystroke's chain | the keystroke's wake event; a `WAKE` | held with depth |
| `input:<thread>@<waker>` | a thread between the two, for the hop from `<waker>` | a `WAKE` | held with depth |
| `app:<thread>` | the thread that serves input, for another outside event — a pointer event, a driver's request — that falls on it or reaches it at the last hop, or for a run of its own whose recorded chain starts at a timer | a wake event; a `WAKE` | held with depth |
| `app:<thread>@in` | another thread of the application, for an outside event that falls on it | a wake event | held with depth |
| `app:<thread>@<waker>` | a thread between that one and the serving thread, for the hop from `<waker>` | a `WAKE` | held with depth |
| `cycle:<thread>` | the reference thread of an application that plays, for the start of its next cycle: a video frame, an audio cycle | a wake event | held with depth |
| `timer:<task>` | a task compiled from its tables, for a wake of its own timer: in the files, a renderer of Chrome's hidden tabs | a wake event | one held, the first; a later one dropped |
| `event:<thread>@<waker>` | a thread of a job, for a hand-off from another thread of it; the two parts of one start, each for the other (§5) | a `WAKE` | held with depth |
| `event:<thread>` | a recorded application's thread, at its program's end | nothing: the depart removes the thread | — |
| `children:<task>` | an orchestrator, for its children (§5) | the end of the last child alive | — |
| `job:<child>` | a member of a build's job, for the member that wakes it (§5) | a `WAKE` that names no channel | held for its next WAIT |

**Held with depth:** each held wake completes one later WAIT on the channel, in arrival order. The WAIT completes at once, a zero wait, with its `ready(wake)` line (`../harness/metrics.md` §12, which states what the measures take as given of the trace).

**The `timer:` channel holds one, the first.** A timer wake that comes while one is already held is dropped, the simulator writing a `wake_drop` line at its arrival. The WAIT and the RUN compiled for it pass, without blocking, work or any line, when the program reaches them. The k-th of a task's timer wakes in the file is its k-th WAIT's on that channel, so which WAIT is the dropped wake's is known. The program's last WAIT is one more than the wakes, and nothing ends it.

For an entry compiled from its tables the compiler can also write an outside wake on `event:<task>`, held with depth like the others. Of such entries the hidden tabs' renderer alone has outside wakes in the files the rule gives, and all of them are its timer's.

## 4. Canonical format (the only simulator-facing format)

One closed type per file; the parser has zero case-splits. The JSON Schema is `dataset/schema/workload.schema.json`. Each field, with examples, is `../data-contracts.md` §4; this section says what the simulator does with it.

- **`meta`** — `id`, `derived_from`, `sampled` and `duration_us`. The simulator takes `id` and `duration_us`, the file's end: a run covers `[0, duration_us]`. The rest is where the file comes from, and is not read.
- **`ground_truth`** — one record per job: the `pid` of its first process, its entry of the lists and its label. Not read: the simulator's loader drops it.
- **`focus`** — which process holds the window focus over which pinned intervals, by `pid`. Not read: dropped with it.
- **`processes`** — the process table, one record per listed process, sorted by `pid`. The simulator takes `pid`, `ppid`, `nice`, `policy`, `t_arrive` and `t_depart`. A process's values and how it gets them are `../data-contracts.md` §7; when it has ended is §5 there, rule 5. A listed process may have no thread, and is held for the values it gives its children and for its end.
- **`events`** — flat timestamped list with a **closed op set of two**, sorted by `t`, then arrivals before wakes, then by id:
  - `{t, op: arrive, id, name, process, program, depart?, spawn_table?, fork_cap?}` — a task comes into existence carrying its fully resolved program. `id` is its identity, unique in the file, spawn-table children included; `name` is the thread's name, which no rule here reads. `process` is the `pid` of the listed process it belongs to, whose nice value and policy it carries; for a thread of a child started mid-run it is the nearest listed ancestor's. `depart` is present **iff** the task is segment-bound (§5). An orchestrator carries its `spawn_table` and `fork_cap` (§5).
  - `{t, op: wake, target, channel}` — an exogenous wake at a pinned time, on an `input:`, `app:`, `cycle:` or `timer:` channel of §3's table. `target` is the task that waits on the channel.

A recorded application, and a recorded job, is one task for each of its recorded threads; a job compiled from its tables is one task, with a spawn table where it is a build. No thread arrives before its process, and one can arrive after it: `backup-now`, the backup started by a button, has its process from the file's start and its threads at the press. Such a process has not ended before its threads have come and gone.

## 5. Lifetime classes

| class | depart | how it ends |
|---|---|---|
| `segment-bound` | pinned in the arrive event | exogenous — user closes it |
| `finite` | none | program reaches EXIT; time is a scheduling outcome |
| `spawned` | none | created at run time via FORK; ends via EXIT |

No program runs out of instructions. A segment-bound program ends blocked — in the files, on a WAIT nothing ends — and its pinned depart removes it; a finite or spawned task ends with EXIT. The compiler builds every program so, and the canonical lint checks each program's last step against its lifetime class (`dataset/tools/wlc/linter.py`, `lint_canonical`).

**FORK semantics:** an orchestrator's program carries a pre-sampled, ordered **spawn table** — one fully resolved child program per entry, every draw already made (e.g. the kernel build's `make`: 17,448 entries, 2,908 object jobs of six processes each — `sh`, `gcc`, `cc1`, `as`, `fixdep`, `rm`). At run time the fork/wait-for-slot loop consumes the table in order, at most `fork_cap` of the orchestrator's children alive at once. The cap is a binding-time parameter: the build's `parallelism_cap` times six, the members of an object job — 48, eight jobs in flight as in `make -j8`. *Which* children exist and *what they do* is compile-time; *when* each arrives is emergent. A spawn-table entry names no process: a child follows the listed process of the task that spawns it.

**The members of a job** wake one another. The job's first member runs at once; every other waits on its own `job:` channel until the member above it in the job's tree wakes it, and a member whose work is done waits there again until the first member ends the job. The module build's jobs have 6, 8 or 10 members under the same cap of 48, so the cap can part a job, and a member can be woken before it is forked; §3's `WAKE` row says what then happens.

**After its last FORK** an orchestrator waits on `children:<id>`, `<id>` its own. That WAIT completes when every child the orchestrator spawned has ended, and without blocking, with a zero-wait `ready` line, when none is live at the WAIT. `make` then exits. The module build runs its serial tail first, `RUN`s and `SLEEP`s, and exits after it.

**The two parts of one start.** An `apt upgrade` that brings a kernel, and the module build it starts, are two tasks. The module build's arrival is pinned no later than the upgrade can be done, and its first step is a WAIT on `event:<build>@<upgrade>`. The upgrade, its own work done, wakes it there and waits on `event:<upgrade>@<build>`; the build wakes the upgrade at its end, and the upgrade exits (`dataset/tools/wlc/compiler.py`, `_join_parts`). So the build's work starts at an emergent time, and the upgrade's process outlives it.

**Sampling granularity** (compile-side, for an entry compiled from its tables, per archetype field): *per-instance* (one draw per spawned task — spawn-table entries), *per-task* (one draw reused across iterations), *per-iteration, only when bounded* (each draw written out in the program). An entry that replays its recorded threads draws which recorded repeat is played and from where in it, and takes its runs and waits from the record.

## 6. Scope

This contract is the workload file and its execution semantics only. The simulator's second input, the schedule of nice values and policies, and how a value acts on a thread, are `../data-contracts.md` §7; the trace is §9 there; the command line is §11.
