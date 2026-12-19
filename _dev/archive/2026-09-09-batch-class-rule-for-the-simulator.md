# The batch class — who the cap applies to, and the rule the simulator should use to decide it

> Status: memo · Created 2026-09-09 · Updated 2026-12-10
> Open — §7 item 5, the rules in the simulator's semantics notes, as the simulator's own record keeps it open (`simulator/memo/memo_261111.md` Part I item 6); owner 인경민. §7 item 6, the two unit tests, is done since 2026-11-11 (`simulator/tests/test_batch_class.py`; `simulator/memo/memo_261111.md` Part F2): the class is read through the cap's parks (`x_cap_park`), the plain task is batch class one slice into each burst, 10 ms at the boot default against this memo's 2 ms, and test (b) runs under FIFO. Rules B1 and B2 are in the simulator (`simulator/src/sim.cpp`, stage S); §7 item 3, `batch_bandwidth_cap` applied as a ceiling on the batch class while a non-batch task is runnable (the RQ0 gate spec's conformance item (d)), is in it since stage V (2026-10-20), its accounting window 인경민's decision D10, a token bucket of rate cap and depth one slice (`simulator/memo/memo_261020.md` Part F).
> From 인지오 to 인경민. Specifies the one behavioural rule the config schema promises but nobody has written yet: which tasks are in the **batch class** that `batch_bandwidth_cap` bounds. Comes out of the prior driver table's pair review (`docs/daemon/prior-table-pair-review.md`). Absorb into the simulator guide once implemented. No OS background assumed; the worked examples carry the argument.

## 1. The problem in plain words

Every configuration the simulator receives has three parts: an algorithm (MLFQ, EDF, LOTTERY, FIFO), that algorithm's params, and a number called `batch_bandwidth_cap`. The cap means:

> *While some task that is not batch wants the CPU, the batch-class tasks together may use at most this fraction of it.*

So a cap of 0.05 says "background work gets at most 5 % whenever the foreground has something to do", and a cap of 0.333 says "up to a third". Every row of the driver table sets this number, and the whole `background_wanted` attribute of the recognizer acts through it: the table gives wanted background a generous cap and unwanted background the floor, 0.05.

The cap only touches tasks in the **batch class**. And here is the gap: the config schema says the batch class "is determined behaviorally by the executor (observed CPU-bound behavior — the same evidence MLFQ demotion uses); the classification rule is identical across algorithms, frozen in the simulator's docs, and not configurable". The simulator's docs do not exist yet, so the rule is not written anywhere. This memo writes it.

Why it cannot be by name: the simulator never sees process names or the ground truth. That is deliberate — it is what makes the executor identical across every condition, so a difference between conditions can only come from the recognizer. The simulator sees each task's *behaviour*: when it runs, when it blocks, for how long. The class has to be read off that.

## 2. Why the rule matters: one wrong rule flips a whole file

Take the most obvious rule: *"a task that runs for a whole time slice (2 ms at the boot default) without stopping is batch."* Apply it to the game files.

| task in `c2-p2b` (a game plus a virus scan nobody asked for) | how it behaves | under the obvious rule |
|---|---|---|
| `clamscan` | runs 25 s of CPU without ever stopping | batch — correct |
| `game.chain.1 … 16`, the frame pipeline | one stage per frame, each running 0.2–2.2 ms then handing over; the head is a TIMER at 16.7 ms | the long stages **become batch** |
| `compositor` in `c1-gaming` (`gamescope`) | 6.7 ms of work every 16.7 ms tick | **batch** |

The driver table's `gaming / background_wanted: false` row caps the batch class at 0.05 to protect the frames from the scan. Under the obvious rule the frames themselves are in the batch class, so that cap throttles the game to 5 % of the CPU whenever anything else is runnable. The row built to protect the game would destroy it. The rule decides whether the whole experiment's central knob points the right way.

## 3. The rule

Two parts, both from behaviour the simulator already tracks.

**Rule B1 — entry and reset.** A task **enters the batch class** the moment it has consumed one full time slice of CPU since it last blocked voluntarily. It **leaves the batch class** at its next voluntary block. A voluntary block is a `WAIT` that has to wait, a `SLEEP`, or a `TIMER` that is not yet due — the task giving the CPU back on its own. Being preempted is not a voluntary block; the task stays in whatever class it was in.

"One full time slice" is the running configuration's `timeslice_us` (MLFQ, LOTTERY), or `residual_timeslice_us` under EDF; under FIFO, which has no slice, use the boot default's 2000 µs. This keeps the rule free of any number of its own.

**Rule B2 — the periodic class is never batch.** A task whose program contains a `TIMER`, and every task reachable from it by following `WAKE` targets (the frame chain), is in the **periodic class** and is never batch-class, however long its bursts are. The periodic class is exactly the set EDF treats as its deadline class, and exactly what the harness calls a chain, so the three definitions coincide.

Everything else follows from those two:

- The class is the same under every algorithm, because neither rule looks at the algorithm. Under MLFQ it is *not* the same thing as "being in the bottom queue" — MLFQ's queue level is that algorithm's own state; the class is the executor's.
- Under LOTTERY, `batch_share` is the ticket share of this same class; the non-batch class holds the remainder.
- Under EDF, the deadline class is the periodic class of B2; the residual class is everything else, batch or not.
- The starvation safety net is separate and unchanged: every runnable task, batch or not, makes progress within a bounded window regardless of the cap.

## 4. Worked examples, task by task

The boot slice is 2 ms throughout.

**A hog (`python3` in `c2-p1a`, `clamscan`, `ffmpeg`, a compiler child).** Runs until done, never blocks. Two ms after its first dispatch it enters the batch class and never leaves. With a 0.05 cap and an editor that has something to do, it gets 5 %. This is the case the cap was made for.

**A download (`c2-p2a`'s Steam download).** Its program is "run about 1 ms, sleep about 5.7 ms" 22 000 times — a chunk arrives, gets handled, the task waits for the network. It never reaches a full slice before it blocks, so under B1 it never enters the batch class. **The cap does not apply to it, in any row.** Its progress is decided by the algorithm alone: under EDF it runs in the residual class, in whatever time the frames leave; under MLFQ it stays in the top queue like an interactive task. We know this and accept it (§5); it is the price of deciding by behaviour, and no shipped scheduler would cap it either without someone naming it.

**A backup (`c2-p3b`'s `borg`).** "Run 3 ms, sleep 2 ms", repeated. Two ms into each burst it enters the class; 1 ms later it blocks and leaves. So it is batch for the last third of every burst — the cap bites, partially. Under `backup / wanted: true` (cap 0.2, LOTTERY share 0.2) that is what the row intends.

**The compositor and the frame chain.** The compositor is a TIMER task; the chain's head is a TIMER task and the stages are woken from it. All of them are periodic class under B2, never batch, whatever their burst length. The cap never touches a frame. In `c2-p2b` the 0.05 cap therefore lands on `clamscan` alone.

**An editor (`code`, `soffice.bin`, `kdenlive`).** In the coreset the editors' keystroke bursts are long — a median of 80–90 ms of CPU per keystroke, then hundreds of ms waiting for the next key. So under B1 an editor is non-batch at the instant a keystroke wakes it, becomes batch 2 ms into the burst, and leaves the class when it blocks for the next key. What this means:

- When the keystroke arrives, the editor is non-batch and runnable, so the cap bites on the hog and the editor gets the CPU quickly. The number the harness scores for editors is exactly this wait, `ready_wait` with cause `wake`, so the property that matters is protected.
- Later in the same burst the editor is batch too. If nothing non-batch is runnable at that moment, the cap is off and the editor and the hog share the CPU under the algorithm's ordinary rules. If a periodic task wakes (a renderer heartbeat, a media tick), the cap applies to the editor's burst tail for the microseconds that task runs. That slows burst completion slightly; it does not touch the wake-to-run wait.

**"While non-batch work is runnable."** The cap is not a permanent budget; it is a ceiling that applies only during the stretches when some non-batch task is runnable. A hog alone on the machine runs at 100 % under any cap. The moment an editor wakes, the ceiling is on until the editor blocks again.

## 5. What this settles for one judging file, and what it does not

The pair review found that in `c2-p2a` the `gaming / wanted: true` row's cap of 0.333 is inert — the download never enters the class — while in `c2-p2b` the `gaming / wanted: false` row's 0.05 cap acts on the CPU-bound scan. So p2 tests the attribute in one direction: misreading unwanted CPU work as wanted costs frames (p2b); misreading a wanted download as unwanted costs nothing (p2a). We decided to keep the file and state this rather than reshape the download or the cap: a cap-only mechanism can protect against unwanted CPU work but cannot favour wanted IO-shaped work, and that is a finding worth having. The conclusion holds under any classification rule, since a 1 ms chunk is shorter than every legal slice; B1 just makes it exact.

What the rule does *not* fix and is not meant to: it cannot tell an editor's long burst from a hog's within the burst. Nothing behavioural can; that is the whole reason the recognizer exists. The rule only makes sure the cap protects what the scoring measures (the wake-to-run wait, the frames) and lands on what the row means it for (work that never gives the CPU back).

## 6. Where this comes from

- **B1 is MLFQ's own evidence.** OSTEP ch. 8 (`ostep` in `docs/references.md`): rule 4a, a job that uses up its time slice is demoted; rule 4b, a job that gives up the CPU before the slice ends stays at its level. The config schema's sentence "the same evidence MLFQ demotion uses" is this pair of rules. Solaris's timesharing class (`illumos-ts`) is the same idea as a table: a priority for "quantum expired" and a priority for "returned from sleep".
- **B2 is the periodic task model.** Liu & Layland 1973 (`liu-jacm73`): periodic requests, each due before the next request. Our TIMER tasks are that model, and the harness's chain definition (metrics doc §3: the WAKE path from a TIMER head to its tail) is the closure that keeps a frame pipeline's stages together.
- **The split between "who is CPU-bound" and "who gets capped".** Shipped systems decide the first by behaviour (feedback queues) and the second by declaration (`SCHED_BATCH`, cgroup CPU quotas, `nice` — an admin or the program names the work). We fuse them because the executor may not see names; the recognizer's row is the declaration, at the level of the whole situation rather than per task. That is the design choice behind §5, and the paper will say so.

## 7. Action plan (simulator side)

1. **Implement B1 as executor state, per task, independent of the algorithm:** a counter of CPU consumed since the last voluntary block; the task is batch-class while the counter ≥ the running slice length; reset the counter to zero on every voluntary block (`WAIT` that blocks, `SLEEP`, `TIMER` not yet due). Preemption does not reset it. Use `timeslice_us` (MLFQ, LOTTERY), `residual_timeslice_us` (EDF), 2000 µs (FIFO).
2. **Implement B2 from the program:** at load, mark every task with a `TIMER` and every task reachable from one through `WAKE` targets as periodic class; periodic tasks are never batch-class. This is the same set EDF uses as its deadline class — compute it once.
3. **Apply the cap to the batch class only, and only while a non-batch task is runnable.** How you account the ceiling (the window over which "at most this fraction" is measured) is yours to design; write the window down in the simulator doc, since the harness reads only outcomes. Keep the starvation safety net independent of the cap.
4. **Keep the class identical across algorithms.** LOTTERY's `batch_share` splits tickets between this class and the rest; EDF's residual class contains batch and non-batch tasks alike; MLFQ's queue level is not the class.
5. **Write both rules into the simulator's semantics notes**, beside the switch rules from the 2026-09-08 memo, so the config schema's sentence "frozen in the simulator's docs" becomes true.
6. **Two unit tests that pin the rule:** (a) a task running 1 ms then sleeping 5.7 ms in a loop is never batch-class, however long it runs; (b) a TIMER head waking a two-stage chain whose stages run longer than a slice is never batch-class, while a plain task with the same bursts is batch-class 2 ms into each burst and non-batch again after it blocks.
7. **Optional diagnostic, no contract change:** emit `x_batch_class {t, task, in}` when a task enters or leaves the class. The harness ignores `x_` lines; a check tool beside it can then verify the rule against traces the way `check_mlfq_levels.py` does for switch windows.

## Correction (2026-10-17)

The statements below are corrected; rules B1 and B2 and the cap's meaning are unchanged.

- **§3, "The starvation safety net is separate and unchanged: every runnable task, batch or not, makes progress within a bounded window regardless of the cap."** and **§7 item 3, "Keep the starvation safety net independent of the cap."** The executor builds no starvation safety net (the declared-class memo, `2026-10-08-declared-scheduling-class.md` §2; 9.11 D7, D19). The harness's `starvation_floor` guard bounds every task's wait at 30 s, by design: a run in which any task waits longer fails it (`harness/guards/guard-spec.yaml`). The cap is unchanged — one configuration field, `null` or 0.05–0.95 (`docs/recognition-vocabulary.md` §2) — and is still to be enforced by the executor on the batch class; the simulator does not read it yet (`simulator/memo/memo_261010.md` Part A, item 4).
- **§2's table and §4–§5's worked examples** read the 2026-09 core set. On the rebuilt files (the 9.16 compiled-number audit, `_dev/research/jioh/task-9.16-exit-audits/compiled/report.md` §2.6): the boot slice is 10 ms, not 2 ms (`harness/boot-defaults/ostep.json`); `c2-p2b`'s background is the unattended upgrade, batch class over 92 % of its CPU, which the 0.05 cap reaches, in place of `clamscan`; `c2-p3b`'s is Déjà Dup, idle class, which no cap or share reaches (`daemon/driver-table/prior.yaml`, the header's idle rule), in place of `borg`; no core file has a compositor, and the chain's stages run 0.22–2.38 ms; `c2-p2a`'s download, measured SteamCMD, is batch class over 74 % of its whole program's CPU, but the part the file delivers under EDF is its launch phase of short runs, not batch class, so the cap does not act on it in the file, for the reason the pair review's finding 1 gives (`docs/daemon/prior-table-pair-review.md`) — §5's decision to keep the file and state the limit stands on that; a keystroke costs VS Code about 80 ms and LibreOffice Writer about 3 ms, and Kdenlive has no keystroke stream, so the wake-to-run wait is protected as §4 says. Rules B1 and B2 are unchanged.

## Correction (2026-11-19)

**§3, Rule B1's voluntary blocks**, and **§7 item 1's list**: a FORK that finds `fork_cap` reached and waits for a slot is a voluntary block too — the task gives the CPU back on its own, as at a WAIT on its children. The list was written before the spawn table and its FORK. The simulator resets the counter at the fork-slot wait since its stage AF (`simulator@841dc81131cb`); before, an orchestrator stayed in the batch class across its fork-slot waits — `make` in `c1-compile` and `c7-compile`, 17,004 and 5,639 of them in the RQ0 run's oracle runs (`_dev/research/jioh/task-11.2-the-degraded-oracle/cases.md`). Test (d) of `simulator/tests/test_batch_class.py` pins it. Rule B2 and the cap's meaning are unchanged.

## Correction (2026-12-10)

The statements below no longer hold, each read on the dataset as sub-task 13.3 corrected and blessed it, from sub-task 13.4's diagnostics (`_dev/docs/audit/jioh/2026-12-10-rule-b1-judged-again.md`); 인경민 is told what changed in the simulator and why by `docs/memos/2026-12-10-simulator-changes-by-jioh.md`. The cap's meaning is unchanged.

- **§3, Rule B1's reset, and §7 item 1's "reset the counter to zero on every voluntary block".** The counter also resets at every WAIT a task completes without blocking, its wake already pending on the channel or in the mailbox: a serving thread working through a backlog takes each request with its count starting again, CPU charged to the request it serves (`banga-osdi99`), and the batch class is a single request run past a slice. Before, such a thread stayed in the batch class across its requests: where a cap, LOTTERY or EDF acts, 1,190,087 of the core set's scored wakes and 2,132,260 of the tuning set's were parked by the cap on their own serving thread, nearly all Kdenlive's in the transcode files, against 2 and 0 since. In the simulator since stage AI (`simulator@1507d5c64b93`; `simulator/src/notes.md`, row AI).
- **§3, Rule B2, "A task whose program contains a `TIMER`", and §7 item 2.** A task with a WAIT on its own `cycle:` channel seeds the periodic class as a `TIMER` does, each cycle's job due at the next cycle start, the job the harness scores (`docs/harness/metrics.md` §6.2). The call and the two players replay their recorded cycle starts as such WAITs since the 13.3 correction (its changelog, D22): before, 31 of the 289 core and tuning files scored a job on a thread outside the periodic class, and under EDF the call's job waited behind the upgrade in 9,987 of the core set's cycles; since, none. In the simulator since stage AJ (the same version; `notes.md`, row AJ).
- **§4 and §5, the scored wait as `ready_wait` with cause `wake`.** The scored terms are `input_latency` and `app_latency`, each from the wake to the start of its service, the queue counted (metrics §6.12, §6.13). Where a class acts, 1,274,023 of the core set's scored wakes waited while a batch-class task held the lane, nearly all behind the file's background job.
- **§4, the burst's tail "does not touch the wake-to-run wait".** Under those terms a wake that reaches the serving thread during its own run waits for that run: where a class acts, 201 of the serving threads' requests run past the slice — VS Code's of 100–181 ms, Thunderbird's of about 110 ms and its send of 1.1 s, GIMP's filter of 1.1–3.1 s, Kdenlive's of 50–75 ms — and 114,042 of the core set's scored wakes were held by a serving thread in the batch class.
- **§4, the editors' keystroke bursts of "a median of 80–90 ms", and the 2026-10-17 correction's "a keystroke costs VS Code about 80 ms and LibreOffice Writer about 3 ms".** Those are the merged tree's figures. The input-serving threads' requests on the corrected files: VS Code's renderer main thread a median of 0.04–0.06 ms, a p99 of about 12 ms, at most 112–144 ms (`c1-dev`, `c1-compile`); Writer's a median of 0.04 ms, at most 3.3 ms (`c7-office`).
- **§6, "B1 is MLFQ's own evidence", and §1's quotation of the config schema, "the same evidence MLFQ demotion uses".** OSTEP's rule 4b keeps a job at its level when it gives up the CPU before its slice ends; a WAIT met at once gives nothing up, and the counter resets there too since stage AI. The evidence is a slice of CPU spent on one request (`banga-osdi99`) — MLFQ's for a thread that blocks between its requests. `docs/recognition-vocabulary.md` §2 states it so (its changelog, 2026-12-10).
- **§4, the compositor as a `TIMER` task.** The core set's desktop compositor, GNOME Shell, in `c1-idle` and `c7-idle` alone, compiles to WAITs on its outside events and to `WAIT_UNTIL`s, with no `TIMER` and no `cycle:` channel: no task of either file is in the periodic class. Neither file is scored.
- **§4, the download "never reaches a full slice before it blocks".** `c2-p2a`'s SteamCMD is in the batch class for 74.7 % of its 716.6 s of CPU, under `fixed` and `oracle`.
- **The 2026-10-17 correction's "no core file has a compositor"**: `c1-idle` and `c7-idle` have GNOME Shell. **Its "the wake-to-run wait is protected as §4 says"**: not as §4 says — the serving thread is in the batch class inside a single request run past the slice, and the cap parked one in one run, 5 times inside one 60 ms request; that request, the application's other threads in the batch class off the scored path, and LOTTERY leaving a non-batch serving thread undrawn until its recorded departure are stated limits handed to the third RQ0 gate spec (`_dev/TODO.md`, sub-task 13.5).

The changed rules are stated in the simulator, `simulator/src/sim.cpp` at `simulator@1507d5c64b93`, and in `simulator/src/notes.md`, rows AI and AJ.
