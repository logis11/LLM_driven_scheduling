# Sub-task 14.9 — VS Code typed into while `make -j8` prints in its built-in terminal: method (2026-12-27)

The editor's CPU while the user types in it and a build prints in its terminal, measured on GitHub-hosted runners under `../../../measurement-campaign-workflow.md` (spec `_dev/docs/spec/jioh/task-14.9-the-eleven-shapes.md`, decision 12). It is sub-task 14.8's editor campaign (`../../../task-14.5-to-14.8-the-datasets-material/campaign/editor-terminal/method.md`) with an input stream added; what is not stated here is as there. Amended only by a dated entry in §6. Tooling: `dataset/tools/meas/campaign/run.sh`, app `code-terminal-typed`; workflow `.github/workflows/meas-interactive.yml`, trigger `.github/campaign.json`, loop family `interactive`.

## 1. Runs

- **Machine.** The AMD EPYC 7763 only (`machine_gate.sh`); a gated job is not a repeat.
- **Tag.** `meas-ci:interactive:<YYYY-MM-DD>` with a letter, the launch date of the first batch.
- **Repeat.** One job per index: the same build, the input its own (§2). An index is a draw, one the gate stops is not launched again.
- **The list.** Of the phase typed into while the build prints: its CPU share, by its per-repeat values, and every component's wake rate, gap mean and run mean. Of both typed phases: the mean run per input, net of the idle rate, as `code`'s (`../../../task-9.5-interactive-typing/campaign/method.md`).
- **Tolerance.** The workflow's 5 % of the mean, and 1 µs for the time tables where larger.
- **Validity.** 14.8's, and every key of the stream sent in both typed phases up to the build's end.

## 2. Inputs

- **The editor, the terminal, the job.** 14.8's.
- **The stream.** SWELL-KW's Word condition, the keys only, as `code`'s: the 600 s windows of `dataset/meas/streams/`. Repeat k types the windows from the k-th usable one on, round and round: the first before the build, the next three, 1,800 s, while it prints. Windows 1 to 56 are usable but the 43rd, which records no event; two windows join with the replay's 2,000 ms gap.
- **The document.** `source/index.ts`, the caret at its end. Before the build it is restored to its committed text (`code`'s prelude, 9.5 D61), so both typed phases start from one state.

## 3. The CPUs

14.8's: VS Code on the measured CPU; the shell and the build on the first CPU of another physical core; Xvfb, `perf` and the driver on the others.

## 4. Phases

| Phase | Length | What |
|---|---|---|
| settle | 240 s | 14.8's |
| `idle` | 120 s | the terminal open, nothing running in it |
| `driven` | 600 s | the editor typed into, the terminal open, nothing running in it |
| `driven-build` | the build's | from one second before the build's Enter to one second after `make`'s exit; the editor has the keyboard focus back one second after Enter and is typed into to the end |

## 5. Scope, written into the entry

14.8's: software drawing on Xvfb; one build, one terminal size; the build on one CPU. The typing is SWELL-KW's timing, a fixed letter cycle; how a user types while a build prints was observed by no source read.

## 6. Amendments

- 2026-12-27, after the first batch's first ten repeats, all valid (run 52099740549). 25 of the list's 78 values hold the tolerance; the CPU share over the build stands at ±11.2 %, the mean run per input at ±9.6 % in both typed phases, and the wake rates that follow the keystrokes project to about 100 repeats. The spread follows the input: a window's typing density differs from the next one's. The recorded input holds 55 usable windows, so the values of the two typed phases are carried by the workflow's rule for recorded input that runs out first: pooled over every usable window it holds, their half-widths stated. Every usable window is typed at least once while the build prints, three a repeat. The second batch launches the indices whose windows no pooled repeat has typed, each start several times, an index and the ones 55, 110 … after it typing the same windows: a job lands on the EPYC 7763 about once in three. Every valid landing is pooled.
- 2026-12-27, at the end. 30 repeats landed in four runs (#693–#696), all valid and all pooled; 128 jobs, 98 stopped by the machine gate. All 55 usable windows are typed while the build prints — 28 once, 22 twice, five three to five times — and 24 of them before the build. 40 of the 78 values hold the tolerance. The CPU share over the build stands at ±7.4 %, the mean run per input at ±6.4 % before the build and ±5.8 % while it prints, the widest, the wake rate of the renderer's main thread, at ±28.8 %.
- 2026-12-27, what that width follows. The editor's CPU follows the input: over the 30 repeats its share and the keys a second correlate at 0.98. The renderer's main thread's wake rate does not (0.43): in repeats 18, 33, 84, 139 and 344 a process of the hosted runner's, named `provjobd` and a number, wakes the editor's threads 28,566 to 98,050 times over the build, against at most 397 in the other 25. The runs it starts in that thread are about 0.06 ms each, 0.4 % of one CPU in the most woken repeat. The five are pooled: their CPU follows the keys as the others' does, and without them windows 21 and 36 are typed by no repeat while the build prints. The entry's scope states it.
