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
