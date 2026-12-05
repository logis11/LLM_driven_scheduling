# 13.3 — the correction and the bless: decision changelog

Sub-task 13.3 of 인지오's Phase 13 (`_dev/docs/spec/jioh/task-13.3-the-correction-and-the-bless.md`; plan `_dev/docs/plan/jioh/task-13.3-the-correction-and-the-bless.md`). Each modelling decision made while building, numbered; each corrected entry's scope and notes cite these numbers.

The failing manifest checks (plan, Steps): from step 1 on, `make -C dataset test` fails only `test_manifest.py::test_manifest_pins_the_compile_inputs_by_content` and `test_generated.py::test_the_committed_manifests_pin_the_generator_and_record_each_cells_coordinates`, the committed manifests pinning the compile inputs as they were before the first change, until the bless rewrites them (plan step 12). Run on a compiled core set, `make -C harness test` fails until then the tests that pin the scoring spec by its SHA-256 (`test_search.py`, `test_tuning.py`) or read the sensitivity variants' and the tuning set's builds (`test_second_gate.py`, `test_tuning.py`), and `test_runner.py::test_the_pipeline_runs_a_handful_of_files_through_to_the_report`: the mock simulator (`mock-simulator@3`, `harness/tools/tests/mocks/simulator.py`) delivers no `WAKE` from one task to another off the game chain and pairs each wake with its target whatever its channel, so a replayed application's thread ends a wait behind and the stimulus guard reads a lost wake (`c1-photo`'s `photo-editor.t001`); the simulator itself reads the same file with no guard. A mock that walks a replayed thread's program with one mailbox per channel is left to step 12.

## D1 — A thread is matched across repeats by its kind, ties broken by CPU (2026-11-29, 인지오)

A file whose span outruns one pooled repeat continues in another (13.3 spec, decision 10), and each of its thread tasks and processes continues as the same one. Two repeats' threads are matched as follows:

1. A process's kind is its role read from its command line (`main`, `renderer`, `gpu`, `utility` with its sub-type, and a program path where one is named, such as `tsserver`).
2. Processes of one kind are paired in order of their CPU over the phase, the busiest with the busiest. Equal CPU falls back to creation order (pid).
3. Inside a paired process, threads of one comm are paired the same way, by their CPU over the phase, with equal CPU falling back to creation order (tid).

Ground: in VS Code's records (`meas-ci-2026-09-25`), process and thread ids differ in every repeat and names repeat inside one repeat. All 16 processes are named `code`. A renderer carries 4 `ThreadPoolForeg` threads, an extension host 3 `V8Worker` threads and 4 `libuv-worker` threads, and there are 4 extension-host processes (`--utility-sub-type=node.mojom.NodeService`) and 2 `tsserver` processes. The 4 extension hosts start together and their pid order races. Over repeats 1, 2, 3, 5, 11, 30 and 40, the busy host (about 26 s of CPU in the driven phase) is the fourth by pid in five repeats and the third in repeats 3 and 30. The snapshots' command lines are cut before the argument that would tell the hosts apart. Matching by creation order alone would pair the busy host with an idle one in those repeats. The kind, the role and comm together, is the identity the library already pools threads by (9.5 D67).

Known effect: threads of one comm with near-equal CPU change rank between repeats (3 of the 8 groups with two or more threads and at least 0.1 s of CPU over those seven repeats, among them an extension host's three `V8Worker` threads at about 2.9 s each). Such threads are paired by rank, and their behaviour is alike. The fold-in applies the rule to all 44 repeats and reports the pairing. A repeat where the rule does not hold comes back to 인지오.

## D2 — Recordings are joined at quiescent points (2026-11-29, 인지오)

A seam is where a thread task's replay passes from one recording to another. Seams fall at an input window's or focus window's start and end, at a span continuing in another repeat (13.3 spec, decision 10), and at an operation's start. Both sides of a seam are cut at a quiescent point, an instant when no thread of the tree is runnable:

- The entering recording starts at the first quiescent point at or after its seed-drawn offset. An operation's recording starts at its own recorded start, the driver's action.
- The leaving recording runs on past the seam until its busy stretch ends, and stops at the next quiescent point.

No event is added and none is dropped. Each thread's script is a contiguous span of its record on either side of the seam, so every `WAKE` between threads and every outside wake stays paired with the wait it ends.

Ground: VS Code's repeats 1 and 30 (`meas-ci-2026-09-25`). In the idle phase, read from 200 s, a thread of the tree is runnable for 1.3–1.5 % of the time, and the next quiescent point after a random instant is at most 0.7 ms away at p99 (0.13–0.15 s at most). In the driven phase a thread is runnable for 27–28 % of the time. The next quiescent point is 0 ms away at p50, 24–33 ms at p90, 0.54–0.68 s at p99 and 1.2–1.7 s at most. At an input window's end the leaving recording's last stretch is the program finishing its response to the last keystrokes, as it does after real typing stops.

Known effect: for the length of the leaving stretch, the two recordings' work overlaps. Over VS Code's 44 pooled repeats (`dataset/tools/meas/thread_fold_in.py`'s report, 20,000 seeded instants per phase), the wait to the next quiescent point in the driven phase is 0 ms at p50 in every repeat, 0.27–1.07 s at p99 and 0.64–2.16 s at most, over 1.7 s in 8 of the 43 driven repeats (3, 19, 31, 32, 33, 34, 40, 41), the longest repeat 33's. In the idle phase it is 0.27–1.1 ms at p99 and 0.12–0.19 s at most.

## D3 — A WAKE names its channel; the marks ride on it (2026-11-29, 인지오)

A `WAKE` carries the channel it is delivered on. A replayed thread's `WAIT` waits on the channel of the waker the record shows ending it, so only that waker ends it. The three marks the 13.3 spec's open items name follow from it:

- **A chain's end.** The hops of a keystroke's chain `WAKE` on the `input:` channel. The input-serving thread's `WAIT` for the keystroke is on its own `input:` channel. The metrics doc's §6.12 rule, the k-th `ready` line on an input channel serving the k-th keystroke, then gives the service start on that thread, measured from the keystroke's wake event on the delivering thread (13.3 spec, decision 14).
- **A cycle's start.** The reference thread's `TIMER`. Metrics doc §6.2 already starts job k when tick k is consumed.
- **A process.** Each task's `arrive` carries the process it belongs to. Telemetry has one entry per process (13.3 spec, decision 5).

Ground: today a `WAKE` is task-addressed. It ends its target's `WAIT` on any channel, and when the target is not blocked it goes to a mailbox that the next `WAIT` takes whatever its channel (`simulator/src/sim.cpp`, `deliver()` and the `WAIT` case). A split thread is woken by several sources in turn. In VS Code's repeat 1, the renderer main thread's sleeps were ended by its compositor thread 25,187 times, by timers 18,253 times, by its IO thread 12,864 times, by the TypeScript server 828 times and by the extension host 564 times (13.2's `model/foreground.md`). The record ends each wait from one source. Under contention a task-addressed `WAKE` could end a wait the record ends from another source, and so move the input-serving thread's service start, the scored value.

Cost: the simulator's `WAKE` and the run-file schema change (인경민's code, under the 13.3 spec's decision 20 sign-off).

## D4 — A hop the record does not show is placed on the entry's recorded path (2026-11-29, 인지오)

A keystroke's chain is followed through the scheduling record's wakeups, and a wakeup is recorded only when a blocked thread is woken. When a hop's receiver was already runnable or running, the message reached it but the record shows no hop. Such a hop is placed on the entry's keystroke path, the path most of its fully visible chains take:

- its `WAKE` (D3, on the `input:` channel) goes at the end of the sender's run;
- the receiver's `WAIT` for it goes just before the receiver's next run after that point.

The receiver's service of the keystroke then starts when it first gets the CPU after the message.

Ground: VS Code's repeats 1 and 30 (`meas-ci-2026-09-25`; the audit's `chain.py` rule for a chain). In repeat 1, 1,202 of the 1,231 fully visible chains (97.6 %) take the path `main/code` (the X server's receiver) → `renderer/Compositor` → `renderer/code` (the input-serving thread). The chain stops short in three ways:

| where the chain stops | repeat 1 | repeat 30 |
|---|---|---|
| before the renderer's main thread: it was already runnable when the Compositor passed the input on | 233 | 316 |
| before the Compositor: it was already runnable or running when the main process's main thread passed the input on | 97 | 149 |
| the renderer's main thread was blocked and was woken later from outside the chain | 6 | 3 |

That is 336 and 468 of 1,568 and 1,736 keystrokes. In the first case the renderer's main thread next got the CPU at p50 0.07–0.14 ms after the Compositor's run, at p90 4.4–5.8 ms, at p99 11.7–14.6 ms and at most 13.7–20 ms. These keystrokes arrive while the editor is busy, so they sit toward the latency tail the scored terms read. Leaving them unchained would bias the tail low.

Limits, stated in the entry's notes: where in the sender's run the message was posted is not recorded, and is taken as the run's end. Under contention, a receiver whose sender is late also holds the work it was otherwise woken for behind that `WAIT`. The fold-in reports each replayed entry's path and the share of chains it completes, over all repeats.

## D5 — A waker–wakee pair is a `WAKE` edge only above what timer interrupts alone give (2026-11-29, 인지오)

`perf sched` records as a wake's waker the task running on that CPU when the wakeup fired. A timer interrupt on a busy CPU is therefore recorded as a wake by whichever thread of the tree held the CPU. For each pair of a waker thread and a wakee thread in the tree, the observed wakes are compared with the count timer interrupts alone would give: the wakee's timer wakes times the waker's share of the lane's time. A pair standing clearly above that count, by a stated statistical test, is a `WAKE` edge (D3). The wakes of any other pair are outside timer wakes at their recorded time (13.3 spec, decision 9). The fold-in reports every pair's observed count, expected count and verdict.

Ground: VS Code's repeat 1 (`meas-ci-2026-09-25`).

- Thread 4066, an extension host's `code` thread, is woken by `swapper`, the timer on an idle CPU, in 99.1 % of its idle-phase wakes. In the driven phase it is woken by `swapper` in 73.3 % and by a thread of the tree in 26.7 %, against the tree's 26.9 % share of the lane.
- The renderer's main thread, the input-serving thread, has 23,155 estimated timer wakes. Its wakes by each waker, observed against expected:

| waker | observed | expected | ratio |
|---|---|---|---|
| renderer `Compositor` | 25,187 | 169 | 149 |
| renderer `Chrome_ChildIOT` | 12,864 | 37 | 350 |
| two `DedicatedWorker` threads | 952 and 367 | 97 and 10 | 9.8 and 35.5 |
| GPU process `VizCompositorTh` | 1,599 | 1,477 | 1.1 |
| TypeScript server main thread | 828 | 1,098 | 0.8 |
| extension host main thread | 564 | 720 | 0.8 |
| `ThreadPoolForeg` and `V8Worker` threads | 0.7–1.1 times expected | | |

The renderer's 828 sleeps ended by the TypeScript server, which the audit's open measurement 1 asks about, match the count timer interrupts alone give. Replayed at face value they would make the input-serving thread wait on the language server.

Limits, stated in the entry's notes: a pair kept as an edge still carries its share of interrupt wakes (the Compositor's about 169 of 25,187). The expected count assumes an interrupt lands independently of which thread runs.

Citation: `linux-perf-sched` (`docs/references.md`, verified 2026-11-29). `perf sched timehist -w` prints as the waker the task the sample was taken on, and the tracepoint records only the woken task. `perf sched record` captures `sched_waking`, which fires in the waking context. A wake across CPUs, such as the X server's from the harness's CPUs, keeps its waker, and the misattribution is specific to an interrupt on a busy CPU. `linux-sched-ttwu` grounds D4: a thread not asleep is not woken and no wakeup is recorded.

## D6 — D5's test: a local expectation and a majority rule (2026-11-29, 인지오)

This corrects D5's ground. D5 read the gap between interrupt pairs and real partners off the renderer's main thread alone and called the test's threshold insensitive. Over every pair of seven repeats it is not.

The test of D5 is stated as follows:

- **Expected** is computed per 1 s bin of the phase: the wakee's interrupt wakes in the bin (its `swapper` wakes / (1 − the lane share of the tree's other threads in the bin)) times the waker's lane share in the bin, summed over the bins.
- **A pair is an edge** when its observed wakes exceed twice the expected, with P(X ≥ observed | Poisson(expected)) < 10⁻⁶. More than half of its wakes are then estimated real, and the pair is judged whole by the majority. Any other pair's wakes are interrupt wakes.

Ground: VS Code's repeats 1, 2, 3, 5, 11, 30 and 40 (`meas-ci-2026-09-25`), idle from 200 s and driven.

- A whole-phase expectation under-counts the frame-clock threads' interrupt wakes: the renderer's `Compositor` and the GPU process's `VizCompositorTh` wake more often on their timers while the editor is busy. The TypeScript server → `Compositor` pair reads 1.68 times expected. In 1 s bins the same pairs read 1.00–1.25, while the real partners keep their margin (`Compositor` → the renderer's main thread 145 times expected).
- In 20 ms bins the estimate fails: plain interrupt pairs read 0.04–0.30 times expected, because a bin holds too few interrupt wakes.
- Of 3,175,875 wakes by threads of the tree, in 1 s bins:

| pair class | share of the wakes |
|---|---|
| pairs with under 5 expected, wakees that interrupts rarely wake | 55.8 % |
| pairs at 10 times expected or more | 41.3 % |
| pairs under 1.5 times expected | 2.45 % |
| pairs between 1.5 and 10 times expected (17 pairs) | 0.47 % |

- The pairs between 1.5 and 10 times expected read as real messages mixed with interrupts. Among them are `DedicatedWorker` → the renderer's main thread (4.59 times), the renderer's main thread → an extension host (2.63) and the renderer's `Chrome_ChildIOT` → `Compositor` (6.05). No pair on the keystroke path (D4) is among them.

The bin width and the majority rule are the dataset's judgement, with no outside reference. The fold-in reports every pair's observed count, expected count, ratio and verdict over all repeats, and lists the pairs between 1.5 and 3 times expected apart.

## D7 — A replayed thread's outside wakes are on its `event:` channel (2026-11-29, 인지오)

Every wake of a replayed thread that keeps its recorded time — from outside the tree (`swapper`, the X server, a kernel thread, the harness, any other task), through a pair the interrupt test does not keep (D5, D6), from a run before the read's start, or from another thread off a keystroke's chain (D10) — is an exogenous `wake` on the thread's `event:` channel. An `event:` channel holds every wake that finds no waiter, and the next `WAIT`s take them in turn (contract §3). Every recorded run, and every `WAKE` it makes, is replayed in every condition.

Ground: on a `timer:` channel a wake arriving while one is held is dropped, and its (`WAIT`, `RUN`) pair is passed without work (contract §3). A replayed run carries the `WAKE`s the record shows it making (13.3 spec, decision 6). In VS Code's repeat 1 driven phase, 26,117 of the 64,330 runs woken from outside make at least one `WAKE` (18,629 of the 46,057 woken by `swapper`). A dropped run's `WAKE`s would leave their receivers' `WAIT`s unanswered. In the record, an outside wake arrives before the run it woke has ended 628 times, all from the X server.

Known effect: a thread behind its record under contention takes its held wakes in turn and replays every run, where Linux would merge timer expiries that fire while the thread is still running. Each replayed entry's notes state the limit. `app_latency` (metrics doc §6.13) reads a replayed entry's outside wakes by its `event` rule.

## D8 — A keystroke the record shows no X wake for carries no row (2026-11-29, 인지오)

A keystroke whose send is followed by no X server wake of the delivering thread before the next keystroke's send has no wake event in the file, no chain mark and no `input_latency` row. The runs that served it stay in the threads' streams as recorded work. The k-th rule pairs the keystrokes that carry a row with the input-serving thread's `input:` services, in order.

Ground: a wakeup of a task that is not asleep emits no event (`linux-sched-ttwu`). The scored row starts at the X server's recorded wake of the delivering thread (D3). Over VS Code's 44 pooled repeats, 6 of 60,270 keystrokes have no such wake, at most one in a repeat (`dataset/tools/meas/thread_fold_in.py`'s report). In repeat 1's case, keystroke 83, the main process's main thread was already runnable, woken by its `Chrome_IOThread` 1.98 ms after the send, when the X server's wake would have come.

Known effect: the keystrokes left out arrived while the delivering thread was busy, so the rows lost lean toward the latency tail. The fold-in reports their count per repeat.

## D9 — The workload file lists the processes; the projection shows one entry per process (2026-11-29, 인지오)

The canonical file carries a top-level `processes` list. Each entry has an `id`, the `name` the records carry for the process, its `declared_class`, and its pinned `t_arrive` and, where pinned, `t_depart`. Every process of a replayed entry's tree is listed, including one whose threads never run in the replayed repeats. A thread task's `arrive` names its process by `process`, one of these ids. A `focus` interval of a replayed entry names a process, the one the X server delivers input to.

The visible projection has one entry per listed process, with its name, class, pinned times and focus intervals, and one entry per task without a `process`, as before. Thread tasks give no entries. The run file is unchanged: the simulator's loader keeps the events alone.

Ground: 13.3 spec, decision 5 (one telemetry entry per measured process, under the name the records carry; threads are not entries), decision 8 (a process whose threads never run is still an entry) and decision 23 (the focus names one process). A thread task's `name` is its thread's comm. In VS Code's repeat 1, the two zygotes and `gsettings` run no thread in either phase read.

Cost: a fifth top-level key in the workload file (contract 4) and the projection's rule (contract 4b). The schema, the linter, the compiler, the daemon's loader and the harness's mock daemon change in the same diff, under the 13.3 spec's decision 20 sign-off by 인경민 and 박이안.

## D10 — Off a keystroke's chain, a recorded wake between two threads keeps its recorded time (2026-11-29, 인지오)

A recorded wake from one thread of the tree to another is a `WAKE` at the recorded point in the waker's run only where it is a hop of a keystroke's chain (D3, D4). Every other recorded wake between two threads is an exogenous wake at its recorded time on the wakee's `event:` channel, as an outside wake is (D7). The 13.3 spec's decision 6 is amended to this.

Ground: VS Code alone on the lane, the driven phases of repeats 1 and 30 (`meas-ci-2026-09-25`), under the boot default (`alone/alone.py`, plan step 1.7). With every recorded wake a `WAKE`, the replay reproduces each thread's CPU and runs exactly, and the last run ends within 22 µs of the record's after 605 s. A keystroke's latency to the input-serving thread's service is p99 97 ms in repeat 1 and 115 ms in repeat 30, against the record's 4.65 ms and 5.40 ms.

- 39 of repeat 1's 103 threads are never woken from outside the tree in the phase, among them the main process's `Chrome_IOThread` and the GPU and renderer IO threads. A delay that reaches them is held: the main process's main thread, a keystroke's delivering thread, runs 3.1–4.3 ms behind its record at the median in every 100 s window, at most 190 ms. A keystroke waits until that thread reaches it.
- With the keystroke chains' hops alone as `WAKE`s, that thread's median lag is 0. The keystroke p99 is 48 ms and 61 ms, and the runs' lag p99 falls from 69 ms to 30 ms in repeat 1. The work replayed is unchanged.
- What remains is the policy. In the top 1 % of keystrokes the lane is never idle between the keystroke and the input-serving thread's line: the renderer's three `ThreadPoolForeg` threads hold 61 % of it and the input-serving thread's own earlier work 19 %. Under a 2 ms slice the keystroke p99 is 31 ms with the chains' hops alone as `WAKE`s and 107 ms with every edge one.

Known effect: off a keystroke's chain a delay no longer propagates from one thread to the next. A starved thread does not delay the threads its messages would wake. Each replayed entry's notes state the limit. The trade-off itself is a replay's known one: a closed model's arrivals depend on completions and an open model's do not, and a replay must judge which part of the time between events stays constant and which varies with the system it runs on (`mesnier-fast07`, for parallel applications' I/O). D10's choice between them rests on the check above.

## D11 — A process the snapshots show with no command line, none of whose threads runs, is not listed (2026-11-29, 인지오)

A process of a replayed tree whose command line the phase's snapshots show empty, and none of whose threads runs in the phase read, is not in the file's `processes` list (D9) and is not a telemetry entry. Decision 8's process whose threads never run is a live one: it has a command line.

Ground: `/proc/<pid>/cmdline` holds nothing for a zombie, a process that has exited and that its parent has not reaped (`linux-proc-pid-cmdline`). VS Code's tree holds `gsettings` in all 44 pooled repeats (`meas-ci-2026-09-25`), with an empty command line, one thread and 0.0 s of CPU in the snapshots, and no run in either phase read. No new process name becomes visible for VS Code, and no familiarity tier is placed (13.3 spec, decision 24).

## D12 — Each replayed entry declares how a process's kind is read (2026-11-30, 인지오)

D1's kind is read by the rule the entry declares in the fold-in's entry table (`dataset/tools/meas/thread_fold_in.py`, `kind`):

- `chromium` — D1's rule: Chromium's `--type=` with a utility's sub-type, else `main`, and the program named past the executable. VS Code takes it.
- `comm` — the process's comm. Writer, Thunderbird and every tree that is not Chromium's take it.

The fold-in stops where two repeats' phases list the same processes by comm, D11's unlisted left out, under different kinds. That tree comes back to 인지오.

Ground: the driven phase's snapshots of every pooled repeat. In LibreOffice Writer's 14 (`meas-ci-2026-09-18`), D1's rule gives `oosplash` and `soffice.bin` the same kind, `main:large.odt`, the opened document's name. In Thunderbird's 8 (`meas-ci-2026-09-27`), it gives `crashhelper` its first argument, the parent's pid, different in every repeat (`main:7158`, `main:7181`, …); `RDD Process` a build ID; and `WebExtensions` a preferences handle. In both records the set of comms is the same in every repeat, and each comm names one process. No reference on how programs name their processes is cited; the rule rests on these records. VS Code's 87 repeat-phases pass the check under `chromium`, and its streams are unchanged.

## D13 — A launch's threads continue into the steady state by their D1 key (2026-11-30, 인지오)

A replayed entry's launch phase is regenerated per thread from its launch landings, and its end is a seam (D2). The launch is the leaving recording and the steady repeat the entering one. Across the seam a launch thread continues as the same thread task as the steady thread with its D1 key, the kind by the entry's rule (D12) and the ranks inside a kind read over the launch's own CPU. A launch thread with no steady counterpart ends at the seam. A steady thread with no launch counterpart arrives at it. A process continues where any of its threads does. The fold-in reports, per entry and launch repeat, how many launch threads continue.

Ground: a span continuing in another repeat keeps each of its thread tasks and processes as the same one, matched by D1's key (13.3 spec, decision 10; D1). The launch and the steady repeat are two recordings of one program from different landings, the same case. The launch landings (`meas-ci:desktop:2026-10-04b`; Writer's repeat 1 read) hold the per-thread traces the steady read uses: `perf.launch.timehist.txt.gz`, `perf.launch.wakeups.txt.gz`, `perf.launch.forks.txt.gz` and the tree with each process's argv (`launch.tree.traced.json`). They hold no `snap.*.json` snapshots; the tree file stands in for them. Writer's launch starts short-lived children (`sh`, `sed`, `grep`, `gpg`, `gpgconf` among them), which are tasks and processes under decision 8 that arrive and leave.

Known effect: threads of one comm inside one kind are paired by rank, and a launch's ranking need not be the steady state's (D1's known effect). A launch repeat where most threads find no counterpart comes back to 인지오.

## D14 — A replayed thread's wake from outside is one step, `WAIT_UNTIL` (2026-11-30, 인지오)

A thread's wait for a wake from outside the tree, or for a recorded wake between two threads off a keystroke's chain (D7, D10), compiles to one program step, `WAIT_UNTIL(t)`: block until the absolute time t, or pass at once if t has passed. It replaces a `WAIT` on the thread's `event:` channel and a top-level wake at t. The k-th `WAIT_UNTIL` of a thread takes the k-th of its wake times in time order, the pairing the channel's mailbox gave. At a seam the leaving recording runs on past the entering one's start (D2), so a later run in the program can be woken earlier. The simulator reads it as a `WAIT` on a channel of the task's own that no file names, and writes its wake at t itself, queued with the file's wakes in the compiler's order (stage AH). The harness's reader reads it as the two-part form.

Ground: in `c6-dual` compiled on VS Code's streams, the 4,547,051 top-level wakes take 368 MB and their 4,534,673 `WAIT`s on `event:` channels 195 MB, 83 % of the 679 MB file, with 6.95 GB peak memory to compile and 6.35 GB to simulate on the 16 GB machine the RQ0 run used (`docs/rq0-run-record.md`). Each such channel is one thread's own, and each wake on it pairs with one `WAIT` in order, so the two parts carry one instant. The traces are byte-identical between the two forms for VS Code's repeat 1, driven (1,710,681 lines) and idle (301,970 lines); the three alone-on-the-lane summaries are unchanged but for the file's size (`alone/`).

Known effect: `c6-dual` on the same streams is 266 MB, 4.71 GB peak memory to compile (89 s) and 4.78 GB to simulate (24.5 s), its trace 3.82 GB as before. The whole corrected set's sizes are measured before the bless.

## D15 — An operation replays one recorded operation whole (2026-11-30, 인지오)

A replayed entry's operation — Chrome's page load, Thunderbird's send — replays one seed-drawn recorded operation of its name, a repeat's operation phase and one of its operations, from its trigger, the driver's action (D2), to its completion. Its length is that operation's own. The segment it falls in is cut around it and re-enters its own draw past it, at the next quiescent point (D2). No keystroke falls inside it. A later operation starts no earlier than the one before it ends. The compile report states each operation's window, as it did.

Ground: decision 6 keeps a keystroke with the response the campaign measured for it; an operation's work and its duration are one record in the same way. The operation phases hold, per repeat, 56 page loads (`meas-ci:interactive:2026-09-20`, 446–1,013 ms) and 25 sends (`meas-ci:interactive:2026-09-27`, 2.8–3.5 s), each with its trigger and completion in the driver's `ops.jsonl`. The pooled duration tables stay as stated statistics (decision 16).

## D16 — What the fold-in reads in the trees beyond VS Code's (2026-11-30, read while building)

- The harness's own processes the snapshots list beside the application (`bash`, `Xvfb`, the `python3` probes; `campaign/analyze.py`'s `HARNESS_COMMS`, whose rows its loader already drops) are not processes of the tree. VS Code's snapshots list none.
- A delivering thread named in the entry's table where the X server's most-woken thread is not it: in Chrome's repeat 1 the X server wakes the GPU process's `VizCompositorTh` most (945 times in the driven phase, its frame presentation) and the browser's main thread first after every one of the 153 keystrokes.
- Where the delivering thread serves its keystrokes itself — Writer's and Thunderbird's main threads, the X server waking them first after every keystroke (604 in Thunderbird's repeat 1), Writer's holding 99.97 % of each keystroke window's CPU (13.2's audit) — the keystroke's row is that thread's input line, under the application's instance id.
- An operation's transient processes, which the snapshots never see, are read from the driver's `ops.jsonl` lists (`campaign/analyze.py`'s `pid_roles`), their comm from the rows; one of whose threads none runs is not read.
- An entry pools several sources — Thunderbird's driven phase and send from `meas-ci:interactive:2026-09-27`, its idle phase from `meas-ci:interactive:2026-09-19` over two releases — its files numbered by source, then repeat, each beside its landing's own repeat number.
- The launch's tree is the launched process and every descendant by the fork rows (the desktop campaign's D135), every comm of it kept; a thread takes the comm it ends the launch with. Writer's launch repeat 1 reads 1,655.2 ms of CPU against the campaign's 1,655.4 ms.

Known effect, until plan step 9 (decision 22): a launch's short-lived processes — Writer's `sh`, `sed`, `grep`, `gpg`, `uname` among 25 — are listed for the task's whole lifetime, so the daemon shows them while the application runs.

## D17 — A replayed application's outside events and its input-serving thread's timer wakes are its `app_latency` rows, on `app:` channels (2026-11-30, 인지오)

Decision 14 makes a row of `app_latency` run from the outside event — the pointer event, the timer — to the start of the input-serving thread's service of it, a wait at any hop of the recorded chain inside the row. For every replayed application:

- **An outside event is a run the measurement's own input woke** (`meas/threads/read.py`, `injected`): the X server's wake of a thread of the tree right after a harness process — `xdotool` — woke that X server thread, a pointer event or a key, the launcher's window activation among them; or a harness process's own wake of the driver's channel into the application (`campaign/analyze.py`'s `DRIVER_COMMS`: GIMP's `script-fu`), the driver's request. The X server's other wakes — right after a thread of the tree woke it, the replies to the application's own requests — keep their recorded times and are not rows, and so do a harness process's other wakes: the peers' answers to the application's own requests, the SMTP peer's (`probe/smtp_peer.py`) to Thunderbird's send and the local page server's (`python3 -m http.server`) to Chrome's page load.
- **In a phase with a keystroke stream the keystrokes are its outside events** (D3), their rows `input_latency`'s; elsewhere — the idle and operation phases, the pointer-driven phases, the launch — the fold-in writes each phase's injected events, each seeded where it lands and walked to the input-serving thread as a keystroke's chain is, bounded by the next injected event (`meas/threads/chains.py`, `event_chains`); where the recorded chain stops short, D18 places its hops.
- **The input-serving thread's runs a timer woke** (the waker `swapper`: an hrtimer's wake from hard interrupt on an idle CPU, `campaign/analyze.py`'s origin rule) are its outside events too, and so are those a timer reaches through other threads (D19). The other threads' own wakes are not rows.
- **The file marks them on a fifth channel kind, `app:`**, as a keystroke's chain on `input:`: the event's own wake an exogenous wake on `app:<serve>` where it falls on the input-serving thread and on `app:<seed>@in` where it falls on another, each recorded hop a `WAKE` on `app:<receiver>@<sender>`, the hop into the served run on `app:<serve>`. The channel holds a wake that finds its task busy with depth, so no recorded run is passed without its work. The harness serves the application's k-th `app:` wake, in time order, by the input-serving thread's k-th `app` line, the row under the application's instance id.

Ground: the campaign's pointer loop (`campaign/run.sh`, `pointer_loop`) logs no time for any event, so the scheduler's wakeup rows are the record of them. In GIMP's driven phase of repeat 2 the X server wakes the main thread 4,737 times, 933 of them right after `xdotool` woke it; in Kdenlive's of repeat 1 it wakes the X reader `QXcbEventQueue` 45,080 times, 1,506 of them so. The campaign's chain-origin walk (`campaign/analyze.py`, `load_origins`; timer wakes by origin, decisions 8 and 9) takes the X server as a relay and the measurement's own processes and the driver's channel as the input; this reading keeps its first hop. In Thunderbird's operation phase of repeat 1 the SMTP peer wakes Thunderbird's threads 903 times as the attachment goes up; in Chrome's of repeat 28 the page server wakes the network service's IO thread 57 times; both run as `python3`, the driver's comm, left out of the tree with the harness's other processes (D16). The `timer:` channel's one-wake mailbox, which passes a dropped wake's WAIT and RUN without work (the 2026-10-31 contract entry), would drop recorded runs of a thread that falls behind, so the rows take a channel that keeps them.

Read on the streams: GIMP's pointer events are served by the main thread itself, 933–1,062 a repeat, every one; in the operation phase 49 of each repeat's 101–103 driver requests reach the main thread, one a filter, the others `script-fu` reading the driver's bytes or its reply. GIMP alone on the lane, repeat 1 (`alone/`): the driven phase's 1,437 rows (970 events, 467 timer wakes) and the operation phase's 147 (49 requests, 98 timer wakes), the replayed CPU exact, no guard.

Known effect: in Chrome's operation phase the driver's page-load key (`n`) is served by the feed page's renderer, not by the entry's input-serving thread, the typed-into page's renderer; 125 of the 3,130 injected events of the 38 repeats reach the latter and carry a row. Chrome is scored on `input_latency`, and its `app_latency` rows are reported only.

## D18 — An injected event's hop the record does not show is placed on the entry's event path (2026-11-30, 인지오)

D4 applies to the injected events of D17. The entry's event path is the sequence of thread keys most of its served event chains take, read over every repeat's phases with no keystroke stream and its launches. Where an event's recorded chain stops short of the input-serving thread, the missing hops are placed along it as D4 places a keystroke's: a `WAKE` at the end of the sender's run, the receiver's `WAIT` before its next run after that point, the walk going on through recorded sends where the receiver makes them. An event whose chain reaches no thread of the path has no row.

Ground: in Kdenlive's driven phase of repeat 1, 1,506 X wakes of the X reader are injected; the reader wakes the GUI's main thread on 777 of them, and of the 729 others the main thread was running when the event came in 726 — the reader queues the event for a thread already awake, and nothing in the record shows the hand-over. Without placing, the rows would keep the events that found the main thread idle and leave out those that queue behind its work. The placed `WAIT` falls at the main thread's next run, where Qt may serve a queued event inside the run it is in: the same bound D4 states for a keystroke.

Known effect: an event the X server delivers straight to a thread already running — GIMP's main thread, which reads its own X connection — makes no wakeup and is not in the record at all; GIMP's rows hold only the pointer events that found its main thread blocked.

## D19 — A timer that reaches the input-serving thread through other threads is a row from the thread's own wake (2026-11-30, 인지오)

A run of the input-serving thread whose chain, walked back through the recorded wakes between threads, starts at a run a timer woke is a row of `app_latency`. Its wake is an exogenous wake on `app:<serve>` at the run's own recorded wake, and the hops before it keep their recorded times (D10). The row runs from the input-serving thread's wake to its service: the part the replay simulates, since under D10 the earlier hops replay at their recorded times whatever the policy.

Ground: walked back as the campaign's chain-origin walk walks a wake (`campaign/analyze.py`, `load_origins`; timer wakes by origin, decision 8), the input-serving thread's runs whose chain starts at a timer reach it through other threads in 247 of Thunderbird's 249 in the idle phase of repeat 9 (Gecko's `Timer` thread), 8,211 of VS Code's 12,606 in the idle phase of repeat 1 and 28,680 of its 46,934 in the driven phase, 3,294 of Chrome's 4,306 in its idle phase of repeat 1; Writer's and GIMP's main threads are woken by the timer directly. With those hops as `WAKE`s, D10's effect would return along every such chain: with every recorded wake between threads a `WAKE`, VS Code's keystroke p99 alone on the lane was 97 ms against 48 ms. The replay is unchanged by the rows: the thread's wait is a `WAIT` on `app:<serve>` with its wake at the time the `WAIT_UNTIL` held.

Known effect: a wait at a hop before the input-serving thread on a timer's chain is not in the row, as no delay propagates along the hops off a keystroke's or an injected event's chain (D10).

## D20 — An operation's processes the snapshots never see are read by the landing's own pattern, each ranked within its operation (2026-11-30, read while building)

In the operation phase the fold-in admits, beside the processes the snapshots and the driver's `ops.jsonl` lists name (D16), every process whose comm matches the landing's own pattern (`report.json`'s `rx`), as the campaign's reader admits them (`campaign/analyze.py`, `load_rows`). Such a process, and each of its threads, takes the comm it ends the phase with, as a launch's thread does (D13): Kdenlive forks `kdenlive_render`, which first runs under its parent's comm. It is ranked among the processes of the operation it first runs in, after its kind's lasting processes (`meas/threads/match.py`): the k-th busiest of each operation takes one rank, so its threads keep one key in every operation that replays it (D1, D15).

Ground: the driver logs each operation's process list at its trigger, and Kdenlive starts its `kdenlive_render` after the trigger, one a render. Read without the pattern, repeat 1's operation phase held only the GUI's process: its 27 `kdenlive_render` processes, 94.6 % of the phase's CPU, were not in the tree. The pattern admits one process more in Chrome's repeat 1 (no CPU) and one in Thunderbird's (0.01 % of the phase's CPU), none in GIMP's. Ranked over the whole phase, the 27 renders would be 27 processes and some 1,400 thread keys.

Known effect, until plan step 9 (decision 22): the render's process is listed for the task's whole lifetime, as a launch's short-lived processes are (D16).

## D21 — Where no switch-out state is recorded, a resume after preemption is folded into its run (2026-11-30, read while building)

A stretch is the CPU between two voluntary blocks (D1). Where the record carries the switch-out state, the state ends a stretch. Where it carries none — the 2026-09-18 campaign's landings: Writer, GIMP, Kdenlive's driven phase and preview renders, and both mpv entries — a schedule-in with no wakeup event since the one before it is that run resumed after preemption, folded into it (`meas/threads/read.py`, `fold_resumes`), as the campaign's own reader folds it (`campaign/analyze.py`, `merge_resumes`; 9.5 D21, D39). Every other campaign the replay reads records the state.

Ground: read without the fold, each such resume was a run of its own, woken at its recorded time, so the replay stopped the thread where the runner's other processes had preempted it and held it until the record resumed it. Over repeats 1 and 2, 9,258 of the 14,735 runs of GIMP's unsharp-mask phases were such resumes, cutting the 2.4 s filter, rule B1's own case, into pieces no policy could join; 283,235 of 678,179 in Kdenlive's preview renders; 20,233 of 279,630 in its scrub; 78 of 48,366 in Writer's typing. The streams of the three entries are folded again and published anew.

## D22 — A replayed periodic entry's job is one cycle of its reference thread, from its recorded start to the next (2026-11-30, 인지오)

The call (`video-call`), `video-player` and `audio-player` replay their recorded threads. Each cycle start of the reference thread — `utility/AudioWorkerThre` each wake, `vo` each run of 1 ms or more (its frame copy), `ao` its first wake after 5 ms of silence, the campaign's own rule (9.5 D75) — waits on `cycle:<task>`, ended by an exogenous wake at its recorded time. Job k starts at the k-th cycle start and is due at the (k+1)-th, the deadline 9.5 D74 gives a playback job; it completes when the thread reaches its next `cycle:` wait, its own work of the cycle done (decision 15). What the thread waits for inside a cycle comes at its recorded time (D10). The entry plays its one `play` phase over its whole lifetime, as its job did. No input reaches these entries: they have no input-serving thread and no `app_latency` rows; the main process's main thread is the one the focus names (D9).

Ground: the reference threads' recorded cycle starts, repeat 1, against a fixed grid at their mean period — the call's 48,000 starts on 10,000.0 µs within −6 µs and +8 µs (p1, p99); `ao`'s 6,047 on 49,610.7 µs within −4.6 ms and +0.4 ms; `vo`'s 9,006 on 33,312.6 µs drifting −136 ms to +103 ms (−139 ms to +108 ms at the extremes), mpv timing its frames to the audio clock (`--video-sync=audio`). A `TIMER` grid would start `vo`'s jobs where the record shows no frame, while the runs inside each cycle replay at their recorded times; the recorded starts follow the record for all three.

## D23 — A video cycle starts at the frame's timer wake before its copy (2026-11-30, 인지오)

A cycle of `vo`, the video entry's reference thread (D22), starts at its last timer wake in the 5 ms before each frame copy (its run of 1 ms or more, 9.5 D75), or at the copy itself where it has none. A frame's preparation — the timer wake and the round trips to the X server that end in the copy's wake — and its copy are one job. The audio and the call's cycles keep D75's starts.

Ground: in repeat 1 `vo` wakes on its timer before 8,942 of its 9,006 copies, a median 1.14 ms before (p99 2.67 ms), and makes 8–10 short round trips to the X server, about 50 µs each, before the X server's reply wakes the copy. Started at the copy, a cycle holds the next frame's preparation at its end: the record's own jobs run p50 33.3 ms on a 33.3 ms period and 23.1 % outlast their cycle. Started at the timer wake, they run p50 4.7 ms (p90 22.2 ms, p99 28.9 ms, the tail `vo`'s small runs after the copy that mpv's core wakes) and none outlasts its cycle.

## D24 — The call's launch is the call opened in the running browser, and a launch's command lines are read at the snapshots' width (2026-11-30, 인지오)

The call's pooled launch is read as the desktop campaign reads it (9.10 D134): the call opened in a browser already launched and settled, from the `traced.call open` edge to the settle's end, over the threads `launch.seed.tsv` lists at the opening and their descendants. Every launch's command lines are read cut at 120 characters, the width the steady state's snapshots hold them at (`meas/probe/snapshot.py`), so a process has one D1 key in its launch and its steady state and its threads continue into it (D13).

Ground: the call's recording starts at the opening; the browser's processes forked before it and have no fork rows, so the launch's own rule finds Chrome's root thread alone (one thread, 589 ms of CPU in repeat 1), where the seed's rule finds 121 threads in 13 processes. The call's browser command line holds the fake media device's flags and runs past 120 characters: the play's snapshots hold it without its page and read the process as `main`, the launch's tree listing whole as `main:page.html`. Cut at 120 characters, every other pooled launch's processes — Chrome's, Thunderbird's, Writer's, Kdenlive's, both mpv entries' — read as before.

## D25 — A replayed task the timeline names otherwise than its record takes the name on its process (2026-11-30, read while building)

Where a timeline names a replayed task otherwise than the recorded name of the process its focus names, that process takes the timeline's name, and so does each of its threads recorded under the process's own comm; the threads the program names itself keep theirs. A task named as recorded compiles as before.

Ground: the familiarity tiers' descriptive and opaque names (c5-t4, c5-t5) and the name collision (c6-alias, 9.20 decision 8) are mpv's two instances under other names; replayed, both read `mpv`. A process launched under another name takes it at exec, its main thread with it, while mpv names its own threads (`vo`, `ao`, `demux`) after.

## D26 — The call's launch and its play keep the threads each Chrome build records (2026-12-01, 인지오)

The call's launch and its play are replayed as each recorded them, and the library states that they are two Chrome builds whose call renderer names its media thread pool otherwise, with the share of each launch's CPU that continues into the play.

Ground: the play is recorded under Google Chrome 152.0.7977.82 (`meas-ci:playback:2026-09-20`), the launch under Google Chrome 154.0.8037.57 (`meas-ci:desktop:2026-10-04b`). The call's renderer, `renderer#0` in both, runs its media work on `ThreadPoolForeg` threads in the play and on 21 `ThreadPoolPrese` threads in each launch, 79 % to 83 % of the launch's CPU. By the D1 key (D13), 68 threads continue, 16 % to 20 % of each launch's CPU; Chrome's own launch, under the same two builds, continues about 80 % of its CPU, its page load not running on that pool. No record names the two pools one pool.

## D27 — A desktop client plays its one recorded phase over its lifetime, read from the record as its campaign read it (2026-12-01, read while building)

An entry whose record carries one phase plays it over its whole lifetime, as a periodic entry plays `play` (D22): the chat client its idle phase, the game client its shown phase, GNOME Shell its steady phase — the phase each campaign carries (9.8's `CARRIED`, 9.9's `steady`). Each reads its processes as its campaign does: the chat client by the Chromium rule (D12), the game client and GNOME Shell by comm; GNOME Shell's from the session census, the instances its cgroup names (9.9's `analyze.py`), the session recording holding no snapshot. A repeat pooled from two runs (9.8 D24, the chat client's 17) is two landings.

Ground: the pooled tables of each entry were drawn over the instance's whole lifetime from that one phase. Steam's tree holds seven programs a Chromium command line reads as `main` — `steam`, two `srt-logger`, `srt-bwrap`, `pv-adverb`, `steam-runtime-launcher-service` and the helper's browser process — and its helper's forked processes keep the zygote's command line, so the Chromium rule names none of them apart; by comm each program is its own kind, the eight `steamwebhelper` processes ranked by their CPU (D1). The kinds hold over every repeat (D12's check).

## D28 — Steam's focus holder is the `steam` client process (2026-12-01, 인지오)

The focus the timelines put on the game client names the `steam` client process, its main thread the entry's delivering thread (13.3 spec, decision 23; D9). The record holds no input to Steam and names no window's creator.

Ground: in the shown phase two of the tree's processes hold an X connection, a thread the X server wakes — the `steam` client's `IPC:CSteamEngin`, about 4,660 times in repeat 1 (82 % of the X server's wakes into the tree), and the helper's `VizCompositorTh`, about 1,000 times, in the process the zygote launched with `--no-zygote-sandbox` forks; the X server never wakes the helper's browser process, which is started with `-steampid` naming the `steam` client. The timelines name the task `steam`, the client's comm, so its name stays (D25).

## D29 — In a batch entry, a recorded wake between two threads of the job is a `WAKE` (2026-12-02, 인지오)

In the batch entries — HandBrake (`video-transcoder`), 7-Zip (`file-archiver`), the Kdenlive export (`cpu-batch`'s `kdenlive_render` binding), Déjà Dup (`incremental-backup`), SteamCMD (`game-download` and `game-download-idle`) — every recorded wake from one thread of the job to another on a pair the interrupt test keeps (D5, D6) is a `WAKE` at the recorded point in the waker's run. Every other block of a thread — ended from outside the tree, through a pair the test does not keep, or with no wake recorded — is a sleep of its recorded length, from the thread's block (13.3 spec, decision 9). No step of a batch entry waits for an absolute time. D10 holds for the other replayed entries.

Ground: repeat 1 of each job, read as its campaign reads the job's tree (`meas/background/analyze.py`). The runs woken by another thread of the job are 8,425 of 8,540 in the Kdenlive export (99.0 % of its CPU), 82,735 of 83,209 in Déjà Dup (99.3 %), 745,950 of 745,982 in HandBrake (99.7 %), 1,223,502 of 1,225,215 in 7-Zip (99.8 %) and 2,524,369 of 4,723,273 in SteamCMD (91.0 %), whose other runs are woken mostly from the idle CPU (2,146,616). The interrupt test keeps 8,422 of the Kdenlive export's 8,425 such wakes, 1,223,422 of 7-Zip's 1,223,502 and 2,094,525 of SteamCMD's 2,524,342. D10 rested on a keystroke's latency, a term no batch entry carries; the decision 9 sentence for the batch entries and decision 10's replay from the job's start until its bound work is spent both keep the job's own time. The trade-off between a replay that keeps the record's dependencies and one that keeps its times is `mesnier-fast07`'s, whose synchronization time "can therefore vary based on the rates of progress of the nodes"; the choice rests on the alone-on-the-lane check of each job.

Known effect: the interrupt test estimates interrupt wakes from the wakes out of the idle CPU, which a job that saturates the CPU leaves few of (the Kdenlive export's 3 in repeat 1), so a timer interrupt that lands on a running thread of the job is read as that thread's `WAKE`, and a delay to that thread delays the wake.

## D30 — A batch job bound whole replays its drawn repeat whole; a design bound cuts it (2026-12-02, 인지오)

A file that binds a batch job's measured whole binds `total_work: whole`: the job replays its drawn repeat from its first run to its exit, the file's demand that repeat's own CPU total. A file that binds a design size — 7-Zip's 6 s burst, the generated sets' `span` — replays the drawn repeat from the job's start until that much of the job's CPU, summed over its threads, is spent, and every thread of the job exits there (13.3 spec, decision 10).

Ground: the bindings at the measured mean stand for the whole job (9.10 D17), the mean the tables' only way to state it. Each repeat's own total differs from the mean: the Kdenlive export 16.055–17.305 s against 16.545 s, HandBrake 2,863.5–3,023.8 s against 2,970.871 s, Déjà Dup 161.661–173.977 s against 165.668 s, SteamCMD 697–761 s against 727.170 s. Cut at the mean, HandBrake's repeat 1 would stop 53 s of CPU before its exit; continued in another repeat, a shorter job would take on the start of a second encode. 7-Zip's repeats run 4,882–5,283 s of CPU, longer than any file binding it.

Cost: the core and variant timelines binding a mean — `c1-render`, `c2-p3a`, `c1-transcode`, `c3-creation`, `c1-backup`, `c2-p2a` and the variants patching them — change their `total_work` to `whole`, compile inputs whose manifests the bless rewrites (plan step 12). A file's demand varies with its drawn repeat, by up to ±4 % (SteamCMD).

## D31 — A replayed batch job's terms are its instance's (2026-12-02, 인지오)

A replayed batch job's `turnaround`, `cpu_delivered`, `demand` and `completed` rows carry the job's instance id (metrics doc §6.3–§6.6). Its arrival is the job's; it completes when the last of its thread tasks exits — the drawn repeat's last thread at its recorded end, or every thread at a design bound's cut (D30); a thread still alive at the window's end leaves the job uncompleted, scored on the censored bound as before. `cpu_delivered` and `demand` are summed over its thread tasks. Each thread task of a batch job exits at its record's end. The scoring spec's entities — `batch`, `bulk`, `hog`, `download` — name the instance.

Ground: the rows of a replayed application's other terms carry its instance id (D17, D22). The job's span is its last thread's exit. Its launched process is not always the last to exit: Déjà Dup's job ends at `deja-dup`'s exit while an agent `gpg` lives on (9.10 D118), and SteamCMD's launched root is the `bash` wrapper that starts its binary. The jobs hold 14 (the Kdenlive export) to 116 (Déjà Dup) threads that run in repeat 1.

Cost: the metrics doc's lifetime terms, the harness's primitives, which group a job's thread tasks by their instance, and the compiler, under the 13.3 spec's decision 20 sign-off by 인경민 and 박이안.

## D32 — SteamCMD replays its untraced install (2026-12-02, 인지오)

`game-download` and `game-download-idle` replay each pooled repeat's `steam-fresh-untraced` phase: the same fresh install over the same shaped link as the `steam-fresh-shaped` phase the tables are read from, recorded by `perf sched record` without `perf trace`. The pooled tables stay the traced phase's, as stated statistics (13.3 spec, decision 16); the entry's notes say which phase the compiler reads.

Ground: the two phases of each landing run the same depot over the same `htb` root and `fq_codel` leaf at 121.0 Mbps (repeat 1's `tc` listings). Untraced against traced, the program's CPU total is 0.975 (95 % interval 0.970–0.981, 29 of 30 repeats below 1) and the duration 0.991 (0.988–0.995) (9.7 D15 (b), D36). The replay reads the schedule rows alone, which both phases hold: a network wait is a sleep of its recorded length (D29), and a whole binding is the repeat's own total (D30).

Known effect: the entry's tables and its compiled job describe two runs of the same install, the compiled one about 2.5 % less CPU.

## D33 — A generated placement scales a whole-bound job as a fraction of its drawn repeat (2026-12-02, 인지오)

Where a C1 file binds a replayed batch job `whole` (D30), a generated placement binds the share of the job its span gives it, by 9.19's decision 1 rule — the ratio of the span the job must be alive in to its C1 span: `whole` where the ratio is 1 or more, else that fraction of `whole` (`<fraction> whole`), the compiler cutting the drawn repeat when that fraction of its own CPU total, summed over its threads, is spent. The binding's source becomes `design` where it changed, as before.

Ground: the three C1 files D30 changes — `c1-render` (the Kdenlive export), `c1-backup` (Déjà Dup), `c1-transcode` (HandBrake) — each complete their job inside the file. Composed under the rule as it stood, the five generated sets bind the Kdenlive export 0.571–33.661 s against its repeats' 16.055–17.305 s, Déjà Dup 1.205–71.087 s against 161.661–173.977 s and HandBrake 1.248–73.648 s against 2,863.5–3,023.8 s; the Kdenlive export's 33.661 s, in the distractor and transition grids, where the job lives 118 s against its C1 span of 58 s, is more than any repeat of the job holds. The fraction keeps the work in proportion to the span against the job D30 makes it, with no copy of the measured mean. 7-Zip's `span` and `python3`'s tables are unchanged.

Cost: a binding form, a fraction of `whole`, in the timeline schema, the linter and the composer.

## D34 — A whole-bound job's segment ends by D78's arithmetic over its thread tasks (2026-12-02, 인지오)

A segment holding a batch job bound `whole` (D30) runs to the smallest whole second by which the job ends under every work-conserving policy: the job's arrival, plus its CPU, plus its blocks, plus the other tasks' CPU released after its arrival, as compiled under the file's seed (9.10 D78, D123), the job's CPU and blocks summed over its thread tasks (`dataset/tools/end_bound.py`). Iterated to the second that holds, the lengths are `c1-backup` 746 s, pair P3's segment 1 60–791 s in `c2-p3a` and `c2-p3b`, `c3-creation`'s segment 3 240–3,233 s and `c1-transcode` 4,836 s; the editor departs at each file's end, its input to 2 s before it, the preview render of `c1-backup` and `c1-transcode` at the window's middle (9.10 D96).

Ground: the arithmetic on the files as compiled. `c1-backup`: 2 s + Déjà Dup's 166.897 s of CPU + 297.446 s of blocks + the editor's 279.371 s = 745.714 s. `c2-p3b`: 60 s + 163.344 s + 292.329 s + 274.858 s = 790.531 s. `c3-creation`: 240 s + HandBrake's 2,987.294 s + 2.664 s + 2.710 s = 3,232.667 s. `c1-transcode`: 2 s + 3,023.758 s + 4.113 s + 1,806.065 s = 4,835.935 s. Every block of a batch job's thread task that no thread of the job ends is a sleep of its recorded length (D29), so the lane is idle before the job ends only while some thread task of the job sleeps, and the summed blocks bound that time under any order of the job's threads.

Known effect: Déjà Dup's 116 threads sleep side by side; their blocks sum to 297.4 s against the job's 162.5–174.9 s from first run to exit in its record, so the backup segments hold the job for about a quarter of their length, the editor alone after it. HandBrake's blocks are 2.7–4.1 s; its segments lengthen by its drawn repeat's CPU and the editor's CPU over the longer span.

Cost: four core files and the derived `c2-p3b`; the files' headers restate the bound; the counterparts' C (9.10 D78, "as compiled under the file's seed") becomes the drawn repeat's CPU total.

## D35 — `video-editor`'s driven state probed again over `c1-transcode`'s 4,832 s (2026-12-02, 인지오)

A third Kdenlive driven probe, `kdenlive` 14 of the `long-probe` family, as `kdenlive` 11 and 12 (9.10 D145, D150) but nine 600 s windows of the scripted pointer loop, 5,400 s of input: `c1-transcode` (D34) holds Kdenlive under input from 2 s to 4,834 s, 4,832 s, past the 4,800 s each earlier probe holds. Read on 9.10 D143's standard over 4,832 s. Where it fails, the question comes back.

Ground: 9.10 D143 asks for a long-phase probe at least the file's span long. The two probes read again (`span_probe.py`) reproduce 9.10 D153: averaged, CPU −2.8 % and wakes +4.8 % over 4,758 s, the same over 4,800 s. The other spans D34 moves are inside their probes and hold: `video-editor`'s idle state in `c3-creation`, 360.6 s to 3,233 s, 2,872.4 s of `kdenlive` 13's 2,890 s past the 240 s settle, CPU −0.3 % and wakes +2.9 % (worst +4.5 %, +3.8 %); the driven state in `c7-transcode`, 2 s to C − 2 s with C its drawn repeat's 3,023.758 s, 3,020 s of the two probes averaged, CPU −2.1 % and wakes +3.6 % (worst −3.8 %, +7.0 %). 9.15's K06 took a re-measurement for an idle probe 61 s short of `c3-creation`'s span.

Cost: one `meas-long-probe` run and a probe release; the method's §6 amended before the launch.

## D36 — `kdenlive` 14 opens its input where the driven repeats opened theirs (2026-12-02, 인지오)

`kdenlive` 14 (D35) runs a 30 s settle and a 120 s idle phase before its first driven window, as `kdenlive` 11 and 12 and every repeat of `meas-ci:interactive:2026-09-18`, the campaign `video-editor`'s driven values are read from. The long-probe trigger names a probe index's settle and idle phase under `opens`; `campaign/run.sh`'s `probe-driven` mode runs them in place of the application's own. A dry run of three 60 s windows on any machine model goes first, never read.

Ground: 9.10 D145, "each probe running its campaign's own phases up to the long one, so the long phase opens where every repeat's opened". 9.10 D146 set Kdenlive's settle to 240 s and its idle phase to 180 s in every mode of `run.sh`, re-measuring the idle phase alone; the driven repeats opened at 150 s. Run 46859949665, `kdenlive` 14's first launch, stopped at the machine gate (an Intel Xeon 6975P-C) and recorded `settle_s=240`, `idle_s=180`.

Cost: `run.sh`, `meas-long-probe.yml` and their test; the method's §6.

## D37 — SteamCMD's blocks end at their recorded time (2026-12-04, 인지오)

`game-download` and `game-download-idle` replay every block of a thread that no hand-off ends (D29) as a `WAIT_UNTIL` at the run's recorded ready, from the job's arrival (D14's step): a thread that reaches its block late finds its wake already there and runs on, one that reaches it early waits for it. The entry's `threads` binding states it, `blocks: recorded-time`; the other batch entries keep D29's sleeps of recorded length. A segment that holds such a job to its end takes D34's arithmetic from the latest of those times in place of the job's arrival (`dataset/tools/end_bound.py`).

Ground: SteamCMD's repeat 1 alone on the lane (decision 21), the check D29's choice rests on. Under D29 it replays its CPU to the microsecond, every thread exiting, and ends at 876.232 s against the record's 761.154 s under the boot default, 847.779 s under a 2 ms slice and 1,309.982 s under a 100 ms slice. Its runs fall behind the record's at a steady rate, 4.0 s at the median within the first 50 s of the record and 114.7 s by its end. `IOCP Thread` 0 carries it: 2,625,037 runs, 99.2 % of them woken from outside the job (2,062,682 from the idle CPU, 495,186 by interrupts), each about 19 µs of CPU before a block of 246 µs on average; its waits from ready to schedule-in sum to 63.8 s in the record and 182.8 s in the replay, and a sleep of fixed length carries each microsecond of the difference to the job's end. The record shows the link pacing the job: untraced against traced, the duration is 0.991 (0.988–0.995) under 0.975 of the CPU (D32). Under D37 the same repeat ends at 761.154 s under all three, 104 µs before the record: the record's last hand-off lands 84 µs after its recorded point in the waker's run, and its chain to the end waits 18 µs and 21 µs, of which the replay waits 19 µs. The trade-off is `mesnier-fast07`'s (D29), read on this job's check.

Known effect: a thread far behind catches up at once, where a real download stalls when its receive buffer fills; no source here gives that buffer, so no limit is set. Under the 100 ms slice one run waits 28.9 s and the job still ends on its record's time.

Cost: the compiler's `blocks` key, the archetype's binding, `end_bound.py`'s starting term and the contract's batch entry; their tests.

## D38 — The game chain fans out from wineserver to its four task workers and joins at `dxvk-cs` (2026-12-05, 인지오)

`game-task-chain`'s constructed members fan out and join. Wineserver wakes the four members after it, the timelines' four `Task worker thr`, at once. Each of them wakes the member after them, `dxvk-cs`, with a `WAKE` on `dxvk-cs`'s channel named for it, `event:<dxvk-cs>@<worker>`. `dxvk-cs` opens each iteration with one `WAIT` on each of the four channels and runs once all four wakes have come. From `dxvk-cs` on, each member wakes the next, the last waking no one. The archetype's `fan_width`, 4, states the fan (13.3 spec, decision 2). No value changes: the tasks, their names, their RUNs and the head's period are as before.

Ground: slide 16 of `lavd-ossna24` (process 7781), its arrows from waker to waiter labelled with the waiter's blocking call. The four `Task worker thr` threads wake `dxvk-cs` in `futex_wait` 10,438 (thread 7826), 9,404 (7828), 10,354 (7827) and 10,202 (7825) times, and `dxvk-cs` wakes `dxvk-submit` 30,970 times; no edge into the workers is drawn. Slide 11 is another process tree (process 6340): its `redDispatcher` threads around `wineserver` (5789), `epoll` from each thread to `wineserver` and `pipe_read` back, 85,900–183,350 wakes an edge. Min's LPC 2025 slides (2025-12-13; the held copy `_dev/research/jioh/task-9.4-gaming/sources/S1-min-lpc25/Steps_Towards_a_Gaming_Optimized_Schedule-lpc2025.pdf`, SHA-256 `e478aa85…`) redraw slide 11's trace on page 8, its pids the same, and add `futex_wait` chains among the `redDispatcher` threads, about 32,000 wakes each; the page's text says one high-level job needs many tasks to collaborate and that the most-woken tasks are "in the middle of the task chain". With one channel per worker, the k-th wake on each is that worker's k-th, so `dxvk-cs`'s k-th run follows the k-th run of every worker. The `event:` channel named for its waker is the form the batch jobs' hand-offs take (D29); the simulator, the workload schema and the linter admit it as written.

Checks (decision 21's static checks): the core set recompiled. The 8 files that bind the chain (`c1-gaming`, `c2-p2a`, `c2-p2a-idle`, `c2-p2b`, `c3-evening`, `c4-gaming`, `c6-dual`, `c7-gaming`) differ in the chain's wiring alone: with wineserver's, the workers' and `dxvk-cs`'s steps put back as they were and the library's pin with them, each is byte for byte its earlier file. The other 43 differ in the library's pin alone, and no report changed. `make -C dataset lint` is clean and `make -C dataset test` fails only the two manifest checks. `make -C harness test` fails the seven tests it failed before (the opening paragraph's; its pipeline test runs `c1-office`, `c1-photo` and `c7-mail`, none binding the chain) and passes the other 469. The test fixture `fx-game` (lane share 0.6, 30 s) alone on the lane in the simulator under each of the four algorithms: 1,800 frames, every member 1,800 runs, `dxvk-cs`'s k-th run ending after each worker's k-th, four `ready` lines a run; read by the harness, no guard, the chain 17 members ending at `game.chain.16`, the join's `ready_wait` rows of kind `edge`. The harness reader reads the 51 core files compiled before the change into the same 8 chains as before.

Known effect: the four workers are runnable together from wineserver's run on in every frame, by the wiring. The join's `ready_wait` rows carry channel kind `edge`, the kind of a wake on an `event:` channel named for its waker; the game's scored terms read `job` on the chain's head, its ticks and the tail's iteration ends.

Unsettled, carried to the third RQ0 gate spec as a stated limit (decision 2): which of the game's threads are runnable together within a frame, which neither slide 16, slide 11 nor the LPC 2025 slides give; the about 40,400 wakes into `dxvk-cs` from the four workers against its 30,970 out, which one wake from each worker a frame does not reproduce; and what wakes the workers, which slide 16 does not draw.

Cost: the compiler's chain constructor; the archetype's `fan_width` and notes and `sources.yaml`'s notes on `lavd-ossna24`; the interpretation contract's §6 and `WAKE` row; data-contracts §4's example and §14; the metrics doc §3 and §6.1; the harness reader's chains, breadth first over every `WAKE` target (metrics doc §3); their tests. Under the 13.3 spec's decision 20 sign-off by 인경민 and 박이안. The mock simulator (`mock-simulator@3`) wakes each stage of a chain once a tick, the join included; its per-channel mailboxes are left to step 12.

## D39 — Each set draws a replayed entry's repeats from its own side of the entry's pool (2026-12-05, 인지오)

A recorded repeat is one stream asset of the entry in `dataset/thread-streams.yaml`; a launch recording is an asset of its own, and a phase is drawn only from the assets that hold it. The core set's and the variants' manifests name, under `draws`, the assets each replayed entry replays in each artifact, read from the compile report's slices; a trace-replay variant's stream record, an entry still on tables (decision 18), names none. Their union is the core side of the entry's pool; the tuning side is the entry's other assets. A tuning file draws from the tuning side and a file of the five generated sets from the core side, each by decision 10's seed draw over the side's assets holding the phase (13.3 spec, decisions 11 and 12). A side with no asset holding a phase a draw needs stops the build, naming the entry and the phase; for the tuning set that is decision 11's entry with nothing left. The tuning manifest's `pools` states, for each entry the set draws, the assets on its side, their count per phase and the phases where fewer than five are left, whose draws share repeats at different offsets. Each tool checks its artifacts' draws against its side; the generated sets' manifests carry `draws` too.

Ground: decision 11 ("the core set and its variants draw first, by seed; the tuning set draws from what is left") and decision 12 ("each pool has two sides: the tuning set's, and everything else's"). The draw over a side is decision 10's seed draw; a C1 file replays one to ten distinct repeats of an entry.

The tuning-set tool, not built since the 13.3 changes began, follows them here. A replayed application's keystrokes are the wakes on its thread tasks' own `input:` channels, its term's entity its instance id (decision 14), so the keyed redraw (12.5) counts those. A replayed batch job's length figures are its thread tasks' (D31): CPU and blocks summed over them, the other tasks' runs released as `end_bound.py` releases them (D34), from the latest block ending at its recorded time where the job has one (D37); `end_bound.py`'s grouping of the job is its `members`. The counterparts `c7-transcode`, `c7-render` and `c7-backup` take `job-cpu` in place of `measured`, C their drawn repeat's CPU total (D30, D34), as the core recipes' C is the core seed's.

Remainders against the core set alone (assets holding the phase / touched by a core file / left; the phases under five marked): `audio-player` launch 5/1/4*, play 31/2/29; `chat-client` idle 18/1/17, launch 5/2/3*; `code-editor` driven 43/30/13, idle 44/31/13; `compositor-shell` steady 24/1/23; `cpu-batch-kdenlive_render` job 30/2/28; `file-archiver` job 6/1/5; `game-client` launch 5/1/4*, shown 12/2/10; `game-download` job 30/1/29; `image-editor` driven, idle and op 5/4/1* each; `incremental-backup` job 28/2/26; `mail-client` driven 8/2/6, idle 77/3/74, launch 5/1/4*, op 8/2/6; `office-writer` driven 14/10/4*, idle 14/10/4*, launch 5/1/4*; `video-call` launch 5/1/4*, play 45/1/44; `video-editor` driven 20/13/7, idle 16/14/2*, launch 5/1/4*, op 20/13/7; `video-player` launch 5/1/4*, play 24/2/22; `video-transcoder` job 5/2/3*; `web-browser` driven, idle and op 38/13/25 each, launch 5/1/4*. 117 of the 17 entries' 520 assets are on the core side. No phase is left empty.

Checks: `make -C dataset lint` is clean and `make -C dataset test` fails only the two manifest checks (636 passed). Against the core set's side, the variants' waiting on step 10: the tuning set builds whole, 160 files, no draw on the core side. Its statement: `image-editor` has one repeat left in each of its three phases, so the photo cell's ten files replay one repeat at different offsets; `office-writer` four in `driven`, `idle` and `launch`; `video-editor` two in `idle`; `video-transcoder` three; every replayed entry with launch recordings four in `launch`. Seven draws take a keyed redraw for a keystroke (12.5): browsing draws 1 and 2, office draws 1–5. The C7 backup counterparts run 162.936–165.187 s against the core file's 166.896 s. `transition-grid` builds whole, 480 files, every draw on the core side and every core-side repeat of each entry drawn. The other four generated sets' 1,082 timelines compile against the core side with no draw off it, but for 32 that place GIMP with no input window and no operation (the distractor grid's 15 photo distractors, the return grid's 15 two-second returns to photo, the flap set's two meeting-to-photo files): GIMP's `idle` phase holds no run in any of its five repeats, the placement compiles to no thread task, and the compile stops where the focus names the task, with the core-side restriction or without it. The focus naming one process of an application whatever runs is step 9's (decision 23); those four sets are built after it.

Unsettled until step 10: the variants' draws. The trace-replay set still names `web-browser` and `video-call`, which replay their threads, so the variants are not built and the committed variants manifest names no draws; the core side is the core set's alone until then, and the variants can only shorten the tuning side: a variant that draws `image-editor`'s one repeat left (`r01`) would leave its phases nothing, decision 11's question. The tools read both manifests and check at build, so the bless (step 12) holds decisions 11 and 12 over the final sides.

Cost: `wlc/threads.py`'s draws, the compiler's `pool`, `compile.py`, `variants.py`, `generate.py` and `tuning_set.py` and their manifests' `draws` and `pools`; `tuning-set.yaml`'s three counterpart rules; `end_bound.py`'s `members`; their tests. The core, variants, tuning and generated manifests change, compile inputs the bless rewrites.

## D40 — `c1-compile`, `c1-ml-train` and `c1-indexing` take the length their own rule gives beside the replayed editor (2026-12-05, 인지오)

The three core files whose job runs beside the replayed VS Code take the length their own rule gives under the corrected compile. `c1-compile` runs 1,717 s (1,594 s before) and `c1-ml-train` 1,982 s (1,612 s), each the smallest whole second by which its job ends under every work-conserving policy (9.10 D78's arithmetic, D90's form). `c1-indexing`'s index no longer ends inside its 60 s, so the file runs 69 s, the smallest whole second by which it does. In each the editor departs at the file's end and its input runs to 2 s before it; each header restates the bound. `c4-compile`, derived from `c1-compile`, takes its length. `c7-compile`, `c7-indexing` and `c7-ml-train` keep theirs, the job's CPU, their input a slice of the longer base window.

Ground: the arithmetic on the files as compiled — the job's arrival, plus its CPU and blocks (the build's spawn table with it), plus the other tasks' CPU released after the arrival as `end_bound.py` releases it (D34). As they stood, `c1-compile`'s build ended by 1,696.458 s, `c1-ml-train`'s run by 1,897.056 s and `c1-indexing`'s index by 66.650 s. Iterated to the second that holds: `c1-compile` 2 s + the build's 1,315.907 s of CPU + the editor's 398.999 s = 1,716.906 s; `c1-ml-train` 2 s + 1,389.885 s + 0.016 s of blocks + 589.677 s = 1,981.579 s; `c1-indexing` 2 s + 39.435 s + 6.065 s + 21.214 s = 68.713 s; at one second less each bound exceeds the length. D34 re-derived the four files holding a whole-bound batch job; these three hold a job bound to a measured total beside the same editor. The scoring spec scores a core file's job by its turnaround where it finishes under every row (9.14 decision 6), each C1 file sized so that it does (9.10 D78).

Checks: the core set recompiled. Seven files differ — the three, `c4-compile`, and the three C7 counterparts in their input's slice alone — and the other 44 are byte for byte as before; the three meet their bounds with 0.094 s, 0.421 s and 0.287 s to spare. The core side of every pool is unchanged, 117 repeats: the sixth repeat `c1-ml-train`'s longer editor replays is one another core file replays, so D39's remainders stand. The tuning set rebuilt: its indexing draws hold at least 69 s — 72, 69, 69, 72 and 75 s — draw 1 at its first keyed redraw, its first seed giving the editor no keystroke at the new length; its other 154 files and its statement of each entry's side are as before. `transition-grid` rebuilt: the 168 of its 480 files that place compile, ml-train or indexing change, every draw still on the core side. `make -C dataset lint` is clean and `make -C dataset test` fails only the two manifest checks (636 passed); `make -C harness test` fails the seven tests it failed before and passes the other 469.

Known effect: the generated sets bind a placed job's size to its span at its C1 file's rate (9.19 spec, decision 1), so their compile, ml-train and indexing placements bind smaller jobs than before.

Cost: the three timelines and their headers; the derived `c4-compile`, `c7-compile`, `c7-indexing` and `c7-ml-train`; the tuning set's and the generated sets' files built from them; the tests that state the lengths or the values scaled from them — `test_coreset.py`'s `c1-ml-train` base, `test_generated.py`'s build and run sizes over the C1 spans, its unscaled-value case moved from indexing to render (a 60 s C1 file), and the harness's mock-daemon test reading `c1-compile`'s terminal snapshot at its end; compile inputs the bless rewrites (plan step 12). The docs quoting the old lengths go to step 11: `docs/workload/building-plan.md`'s batch bases, `docs/data-contracts.md`'s projection example, `docs/workload/coreset-guide.md`'s compile, ml-train and indexing rows, and guidebook volume 04 (the batch files' lengths, §2.6's `end_bound.py` read, the `c1-compile`, `c1-ml-train` and `c4-compile` entries), volume 05 (9.20 D9's quoted lengths) and volume 08 (9.10 D141).
