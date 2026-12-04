# VS Code alone on the lane against its record (13.3 spec, decision 21; plan step 1.7)

`alone.py` compiles one pooled repeat's phase of a replayed entry whole — from its first quiescent point to its end (D2) — to its thread tasks, alone in the file, runs it in the simulator under the boot default (`harness/boot-defaults/ostep.json`: MLFQ, 3 queues, 10 ms slice, growth 2, boost every 100 ms) and reads the trace with the harness's reader and primitives. The record is the same repeat's stream: the application alone on its pinned CPU (decision 3). The summaries beside this file are its output, in the form D10 settled: `code-editor-r01-driven.json`, `code-editor-r30-driven.json`, `code-editor-r01-idle.json`.

## What the replay reproduces

| | repeat 1 driven | repeat 30 driven | repeat 1 idle |
|---|---|---|---|
| CPU, the file's and the trace's | 162,897,525 µs both | 170,443,360 µs both | 8,978,975 µs both |
| threads whose runs did not all complete | 0 | 0 | 0 |
| guards | 0 | 0 | 0 |
| keystrokes with a row | 1,567 of 1,567 marked | 1,736 of 1,736 | — |

The last run ends within 22 µs of the record's after 605 s.

## What differs, and why

The keystroke's latency to the input-serving thread's service (metrics doc §6.12): p99 48 ms in repeat 1 and 61 ms in repeat 30, against the record's 4.65 ms and 5.40 ms. Two causes were traced, in order:

1. **Lag held in threads never woken from outside**, while every recorded wake between two threads was a `WAKE`: the keystroke p99 was 97 ms and 115 ms. The main process's main thread ran 3.1–4.3 ms behind its record at the median throughout. D10 replays the wakes off a keystroke's chain at their recorded times; that thread's median lag is 0 since.
2. **The policy.** In the top 1 % of keystrokes the lane is never idle between the keystroke and the input-serving thread's line; the renderer's three `ThreadPoolForeg` threads hold 61 % of it and the input-serving thread's own earlier work 19 %. The record ran under Linux's scheduler. Under a 2 ms slice the keystroke p99 is 31 ms.

Neither cause is a fault of the replayed work, which matches the record to the microsecond. In the idle phase the runs wait p99 0.97 ms in the simulator against 0.62 ms in the record, and run behind their record by 0.24 ms at p99.

Two faults the check found were fixed before these runs: a hop placed partway into a run carried the keystroke on by a send earlier in that run (`dataset/tools/meas/threads/chains.py`; six keystrokes served before they were sent in repeat 1), and a derived file's window did not take its base's draw (9.18 spec, decision 1).

## The other typing applications (plan step 2)

The summaries `office-writer-*`, `web-browser-*` and `mail-client-*` beside this file: one repeat of each phase and one launch (D13), each alone on the lane under the boot default. Every one replays its record's CPU to the microsecond, with no guards and every thread's runs complete; the last run ends within 42 µs of the record's.

| | keystroke latency p99, record / simulator | wait p99, record / simulator |
|---|---|---|
| Writer, repeat 1 driven | 38 µs / 0 µs | 36 µs / 0 µs |
| Chrome, repeat 1 driven | 649 µs / 756 µs | 516 µs / 644 µs |
| Thunderbird, repeat 1 driven | 55 µs / 90 µs | 1.51 ms / 1.71 ms |
| Chrome, repeat 1 page loads | — | 3.42 ms / 12.7 ms |
| Thunderbird, repeat 1 sends | — | 1.85 ms / 2.55 ms |
| the three launches, repeat 1 | — | 0.58–2.73 ms / 2.1–9.0 ms |

Writer's main thread is alone on an idle lane in the simulator and runs at once; the record carries Linux's own wakeup latency on a CPU the runner's agent shares. Where many threads are runnable together — the launches, Chrome's page loads, Thunderbird's idle phase (repeat 9: 2.24 ms / 8.99 ms) — the waits are the policy's, MLFQ's 10 ms slice against Linux's scheduler, as in VS Code's tail.

## The operation applications and the `app_latency` rows (plan step 3)

The summaries `image-editor-*` and `video-editor-*` beside this file, and every summary above run again on the step's form: each replayed application's outside events but its keystrokes, and its input-serving thread's runs whose chain starts at a timer, are its `app_latency` rows on `app:` channels (changelog D17–D19); an operation's own processes are in its tree (D20). Every one replays its record's CPU to the microsecond, with no guards and every thread's runs complete; the last run ends within 42 µs of the record's but in Kdenlive's preview render, whose record's last run waited 3,002 µs for its CPU and ends 10 µs from it here. The keystroke rows are unchanged: VS Code's p99 47,549 µs and 61,384 µs, Chrome's 756 µs, Thunderbird's 90 µs, Writer's 0 µs.

| | CPU | `app_latency` rows (outside events + timer chains) | p99, record / simulator |
|---|---|---|---|
| GIMP, repeat 1 driven | 1,737,252 µs | 1,437 (970 + 467) | 61 µs / 0 µs |
| GIMP, repeat 1 unsharp masks | 141,520,351 µs | 245 (49 + 196) | 320 µs / 262 µs |
| Kdenlive, repeat 1 driven | 217,691,567 µs | 43,710 (1,506 + 42,204) | 55 µs / 77 µs |
| Kdenlive, repeat 1 preview renders | 300,756,805 µs | 389 (277 + 112) | 73 µs / 4,117 µs |
| Kdenlive, idle (file 21) and launch (repeat 1) | 13,039 µs; 2,159,513 µs | 179 (0 + 179); 190 (12 + 178) | 59 / 0 µs; 418 / 365 µs |
| VS Code, repeats 1 and 30 driven, repeat 1 idle | as above | 46,945; 38,607; 12,606 (timer chains) | 3,202 / 7,085; 3,294 / 7,365; 2,522 / 146 µs |
| Chrome, repeat 1 driven, idle, launch, page loads | 23,990,818 µs the page loads | 4,318; 4,306; 81; 43 | 236 / 212; 214 / 189; 268 / 3,533; 2,142 / 21,694 µs |
| Thunderbird, repeat 1 driven, sends, launch; repeat 9 idle | 120,185,239 µs the sends | 3,719; 30,624; 964; 247 | 528 / 440; 1,625 / 1,584; 1,235 / 2,326; 57 / 2,949 µs |
| Writer, repeat 1 driven, idle, launch | as above | 10,782; 212; 128 | 33 / 0; 42 / 0; 44 / 0 µs |

The record's row is the served run's `t_in` less the outside event's own wake, or for a timer's chain less the input-serving thread's own wake (D19); the simulator's is the row the harness reads from the trace. Where the input-serving thread is alone on an idle lane — GIMP's and Writer's main threads, Kdenlive's idle phase — the simulator serves it at once. Where it shares the lane with heavy work, the policy sets the tail: Kdenlive's GUI behind `kdenlive_render`'s 220 ms runs (the record's GUI is served inside the render's work in about 78 % of its wakes, 13.2's audit), Chrome's typed-into renderer behind the page load, the launches. The operation phases' CPU includes what D20 admits: Kdenlive's 27 renders, 94.6 % of its phase; one process each in Chrome (94 µs) and Thunderbird (7,998 µs).

The check found one fault, fixed before these runs: a keystroke's served run whose own chain starts at a timer took the timer's `app:` wait in place of the keystroke's `input:` one, and VS Code's keystroke rows paired with the wrong services (p99 10.3 s); the keystroke's wait now stands (`dataset/tools/wlc/threads.py`, `_event_marks`).

## The periodic applications and the `job` rows (plan step 4)

The summaries `video-call-*`, `video-player-*` and `audio-player-*` beside this file: each entry plays its one `play` phase, and each cycle of its reference thread — the call's `AudioWorkerThre`, mpv's `vo` and `ao` — is a `job` row on a `cycle:` channel, from its recorded start to the next (changelog D22, D23). Every one replays its record's CPU to the microsecond, with no guards and every thread's runs complete; the last run ends within 38 µs of the record's.

| | CPU | jobs | p50, record / simulator | p99, record / simulator | outlasting their cycle, record / simulator |
|---|---|---|---|---|---|
| The call, repeat 1 play | 113,511,561 µs | 47,999 | 88 / 82 µs | 2,480 / 10,022 µs | 0 / 1.0 % |
| The call, launch repeat 1 | 122,917,229 µs | — | | | |
| Video, repeat 1 play | 37,667,639 µs | 8,995 | 4,679 / 4,588 µs | 26,037 / 26,513 µs | 0.022 / 0.044 % |
| Video, launch repeat 1 | 3,616,733 µs | — | | | |
| Audio, repeat 1 play | 1,913,354 µs | 6,046 | 186 / 210 µs | 322 / 333 µs | 0 / 0 % |
| Audio, launch repeat 1 | 394,421 µs | — | | | |

The record's job is the reference thread's cycle as the record runs it: from its start to its next `cycle:` wait. The simulator's is the row the harness reads from the trace. Where the reference thread's cycle is its own work on a quiet lane — mpv's — the simulator's jobs follow the record's. The call's audio worker shares the lane with the whole call's 113 s of CPU, and the policy sets its tail.

GIMP's, Writer's and Kdenlive's summaries are on the streams folded again where no switch-out state is recorded (D21): their CPU and their keystroke rows are unchanged; three `app_latency` counts move, the resumes folded into their runs — GIMP's unsharp masks 245 → 326 rows (p99 309 / 251 µs), Kdenlive's driven phase 43,710 → 43,008 (55 / 77 µs), its preview renders 389 → 248 (73 / 9,523 µs). Kdenlive's preview renders end their last run 2,571 µs past the record's: its last four render threads, ready at their recorded times, wait behind a fifth's 3.5 ms run that the record ran beside them.

The call's launch is the call opened in the running browser (D24): its CPU, 122,917,229 µs, is the one the desktop campaign measured for the repeat. Its threads continue into the play by their key, 68 of them and 17.6 % of its CPU: the launch's Chrome build names the call renderer's media pool `ThreadPoolPrese`, the play's `ThreadPoolForeg` (D26).

The check found three faults, fixed before these runs. The call's launch was read by the launch's own rule, which found Chrome's root thread alone, the browser's processes forked before the recording (D24). The call's browser process was `main` in the play and `main:page.html` in the launch, the play's snapshots cutting its command line at 120 characters (D24). The players the timelines name otherwise — the familiarity tiers' descriptive and opaque names, c6-alias's indexers' — read `mpv`, the replayed processes taking their recorded names (D25).

## The desktop clients (plan step 5)

The summaries `chat-client-*`, `game-client-*` and `compositor-shell-*` beside this file: each client plays its one recorded phase over its lifetime — Element's idle phase, Steam's shown phase, GNOME Shell's steady phase (changelog D27) — every wake at its recorded time, none on an input chain (decision 9, D10). Every one replays its record's CPU to the microsecond, with no guards and every thread's runs complete; the last run ends within 31 µs of the record's.

| | threads, processes | CPU | wait p99, record / simulator | wakes |
|---|---|---|---|---|
| Element, repeat 1 idle | 79, 7 | 604,456 µs | 580 / 3,605 µs | 7,286 |
| Element, launch repeat 1 | 96, 7 | 3,130,369 µs | 2,863 / 9,856 µs | 9,744 |
| Steam, repeat 1 shown | 50, 14 | 10,532,736 µs | 120 / 112 µs | 179,531 |
| Steam, launch repeat 1 | 415, 267 | 22,945,028 µs | 267 / 466 µs | 309,258 |
| GNOME Shell, repeat 1 steady | 7, 1 | 444,230 µs | 104 / 9,298 µs | 1,075 |

The record's wait is each run's `t_in` less its `ready`; the simulator's is the trace's `ready_wait` row. GNOME Shell's main thread runs up to tens of milliseconds from one wake and wakes its `JS Helper` threads inside the run (13.2's audit): the record's kernel runs a woken helper at once, the boot default's policy holds it behind the main thread's run, and its tail is the policy's. Steam's launch holds the installer's and the runtime's own processes, 267 in repeat 1, and runs alone on the lane in 0.77 s.

Steam's focus names the `steam` client process (D28). Element's names its browser process, GNOME Shell's its one process (decision 23).

## The batch jobs (plan step 6)

The summaries `cpu-batch-kdenlive_render-r01-job.json`, `video-transcoder-r01-job.json`, `file-archiver-r01-job.json`, `incremental-backup-r01-job.json` and `game-download-r01-job.json` beside this file: each job's repeat 1 compiled whole from its start (`total_work: whole`), one task per recorded thread, a wake from another thread of the job a hand-off, every other block a sleep of its recorded length, each thread exiting after its last run (changelog D29–D31) — SteamCMD's blocks waiting until their recorded time instead (D37) — alone on the lane under the boot default. Every one replays its record's CPU to the microsecond, with no guards, every thread exiting and as many waits as the record has runs; the job's instance rows (D31) carry its CPU as both demand and delivery.

| | threads, processes | CPU | hand-offs; sleeps | wait p99, record / simulator | the job's end, record / simulator |
|---|---|---|---|---|---|
| The Kdenlive export (`kdenlive_render`) | 14, 4 | 16,341,453 µs | 8,425; 114 | 2,991 / 10,060 µs | 16.469 / 16.389 s |
| HandBrake | 23, 1 | 3,023,757,604 µs | 745,945; 36 | 3,830 / 20,026 µs | 3,025.515 / 3,024.239 s |
| 7-Zip | 34, 1 | 5,181,149,251 µs | 1,222,951; 2,263 | 10,611 / 39,990 µs | 5,183.103 / 5,183.227 s |
| Déjà Dup | 116, 52 | 173,976,834 µs | 82,568; 640 | 3,980 / 10,670 µs | 174.904 / 174.865 s |
| SteamCMD | 90, 7 | 685,876,825 µs | 2,585,406; none, 2,628,400 waits until a recorded time | 1,250 / 3,963 µs | 761.154263 / 761.154159 s |

The record's end is its last switch-out, from its first schedule-in. On its one CPU the record spends the time past the job's CPU on processes outside the tree and idle; the replay, alone, only idle, every stretch of it ended by a recorded sleep:

- **The Kdenlive export and HandBrake.** The record's outside CPU, 77.4 ms and 226.4 ms, ran almost all while a thread of the job waited to run (71.4 ms, 225.4 ms): it delays the record, and the replay does not carry it. Of the record's idle, 50.1 ms and 1,531.1 ms, 7.4 ms and 1,050.3 ms lie in gaps under 10 µs between rows: `perf sched timehist` prints each row's time and its run in whole microseconds, the nanoseconds dropped (`docs/references.md`, `linux-perf-sched`), so a schedule-in read as a row's time less its run falls up to a microsecond off the row before. The record's idle less those gaps, with the outside CPU that ran while no thread of the job waited, is 48.6 ms and 481.8 ms; the replay idles 47.6 ms and 481.2 ms.
- **Déjà Dup and 7-Zip.** The replay idles 888.6 ms and 2,077.7 ms, against the record's 230.1 ms and 1,626.1 ms idle (72.2 ms and 1,444.8 ms of it in those gaps) and 697.4 ms and 327.1 ms outside. In the same stretches before each recorded wake that ends a replay idle, the record ran the job's own work, 664.0 ms and 1,974.1 ms, and was idle 135.1 ms and 103.4 ms: the replay ran that work earlier — its runs wait 0 µs at the median, the record's 1,513 µs and 3,622 µs — and the same sleeps then leave the lane empty. The policy places that work: under a 2 ms and a 100 ms slice (`harness/boot-defaults/ostep-slice-2000us.json`, `-100000us.json`) Déjà Dup idles 881.8 ms and 921.1 ms, 7-Zip, its eight workers sharing the lane, 2,563.8 ms and 127,369.6 ms, the CPU replayed to the microsecond under each.

- **SteamCMD.** Its blocks wait until their recorded ready from the job's start (D37); the job ends 104 µs before its record under the boot default, a 2 ms and a 100 ms slice alike: the record's last hand-off lands 84 µs after its recorded point in the waker's run, and its chain to the end waits 18 µs and 21 µs, of which the replay waits 19 µs. With the same blocks as sleeps of their recorded length (D29), the job ended at 876.232 s, 847.779 s under the 2 ms slice and 1,309.982 s under the 100 ms slice, every idle stretch of the replay ended by a recorded sleep — the record running the job's own work through 141.2 s of them, idle through 48.9 s. The replay fell behind its record at a steady rate, 4.0 s at the median within the record's first 50 s and 114.7 s by its end, `IOCP Thread` 0 carrying it: 2,625,037 runs, 99.2 % of them woken from outside the job, its waits from ready to schedule-in 63.8 s in the record and 182.8 s in the replay, each microsecond of the difference carried to the end by a sleep of fixed length (changelog D37).

The check found one fault, fixed before these runs: a block whose recorded wake falls before its recorded switch-out — the waker stamps `sched_waking` while the sleeping CPU, holding its runqueue lock, has yet to record its switch (`docs/references.md`, `linux-perf-sched`) — has a recorded length of 0, and was compiled as no block at all, its run joined to the one before. The thread blocked: the simulator's `SLEEP` ends the run and resets its CPU since its last block (`simulator/src/sim.cpp`, `Op::SLEEP`), as decision 9 asks of every block ended from outside. The blocks of length 0 are now `SLEEP 0` (`dataset/tools/wlc/threads.py`, `unroll_batch`): 60 in Déjà Dup's repeat 1 and 5 in the Kdenlive export's, which replayed 83,149 and 8,535 waits before; none in HandBrake's or 7-Zip's repeat 1, whose summaries were run before the fix on the same program. Over every registered repeat, 2,230 in Déjà Dup's 28, 121 in the Kdenlive export's 30, 3 in 7-Zip's 6, none in HandBrake's 5.
