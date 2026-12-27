# Sub-task 14.8 — VS Code while `make -j8` runs in its built-in terminal: method (2026-12-27)

The editor's CPU while it draws a build's output, measured on GitHub-hosted runners under `../../../measurement-campaign-workflow.md` (spec `_dev/docs/spec/jioh/task-14.5-to-14.8-the-datasets-material.md`, decision 9; the job chosen with 인지오 on 2026-12-20, the build's CPU on 2026-12-27). The build itself is measured (`meas-ci:build:2026-09-18`); this campaign measures the editor alone. Amended only by a dated entry in §7. Tooling: `dataset/tools/meas/campaign/run.sh`, app `code-terminal`; workflow `.github/workflows/meas-interactive.yml`, trigger `.github/campaign.json`, loop family `interactive`.

## 1. Runs

- **Machine.** The AMD EPYC 7763 only (`machine_gate.sh`); a gated job is not a repeat.
- **Tag.** `meas-ci:interactive:<YYYY-MM-DD>`, the launch date of the first batch.
- **Repeat.** One job per index, identical work; an index is a draw, one the gate stops is not launched again.
- **The list.** The build phase's CPU share, by its per-repeat values, and every component's wake rate, gap mean and run mean in it, as the interactive campaign's idle phases are read (`../../../task-9.5-interactive-typing/campaign/method.md`). The idle phase is reported beside it.
- **Tolerance.** The workflow's 5 % of the mean, and 1 µs for the time tables where larger.
- **Validity.** The gate open; VS Code 1.138.0; every recorded return code zero; the shell on the job's CPU and `make` started there; no `make` left at the phase's end; the build's outputs one count across the repeats.

## 2. Inputs

- **The editor.** `code-editor`'s own state: VS Code 1.138.0, the TypeScript project `sindresorhus/got` at `64f21e2a`, `source/index.ts` open, the Explorer and the secondary side bar hidden, `--disable-gpu`, Xvfb at 1280 × 800.
- **The terminal.** Opened with Ctrl+`, its shell `bash` with VS Code's own init file, ten lines high.
- **The job.** linux-6.6 after `make defconfig`, the build campaign's corpus and the desktop record's; `cd /tmp/linux-6.6` and `make -j8` typed.

## 3. The CPUs

| CPU | What runs there |
|---|---|
| the measured CPU, the last | VS Code: every process but the terminal's shell and what is under it |
| the first CPU of another physical core | the shell and the build |
| the others | Xvfb, `perf`, the driver |

The shell is moved to its CPU before the command is typed, so `make` and every process under it start there. The build has one CPU, as in the build's own campaign, so its output comes at the rate that campaign's build runs at.

## 4. Phases

| Phase | Length | What |
|---|---|---|
| settle | 240 s | past `code`'s launch work, whose last episode ends about 205 s after the window (9.5 D83) |
| `idle` | 120 s | the terminal open, nothing running in it |
| `play` | the build's | from one second before Enter to one second after `make`'s exit |

## 5. Analysis rules

- **The tree.** VS Code's processes by the snapshots at the phase's two ends, the shell's subtree left out of both, and every task forked under them by the phase's fork rows. The fork rows bring in what no snapshot catches: while the terminal prints, VS Code runs its `cpuUsage.sh` with `ps`, `cat` and `sed` over the pids of the terminal's job. The desktop record holds the script in 15 of the 77 snapshots of the upgrade typed in the editor (`../../records/job-typed-upgrade-editor/`).
- **Form.** `dataset/tools/meas/campaign/analyze.py`'s reading of a phase with no input.
- **Also reported.** The build's length and outputs; the editor's CPU less its idle, beside the desktop record's.

## 6. Scope, written into the entry

Software drawing on Xvfb; one build, one terminal size; the build on one CPU, where a desktop's has several and prints faster; the desktop record's figure (about 7.6 % of one CPU, less idle) counts the threads alive in both its snapshots and so leaves `cpuUsage.sh` out.

## 7. Amendments

- 2026-12-27, the dry runs (Xeon 6975P-C, a 60 s phase; not repeats). Run 52051941484: the editor on the measured CPU alone, the build on CPU 0 alone, 5.7 % of one CPU by the snapshots' processes; the CPU of `cpuUsage.sh` and what it starts, about 1.5 % more, held by no snapshot. Adding §5's fork rows. Run 52052713910, with them: 8.64 % of one CPU over the build's first minute against 0.81 % idle, 7.8 % more.
- 2026-12-27, the first batch (run 52053315092, indices 1–35): five landings (17, 21, 22, 27, 33), all valid, each the whole build — 1,428–1,525 s, 4,368 outputs from 13 — with the editor at 6.4–6.9 % of one CPU over it, ±3.7 %, and 0.5–0.6 % idle by the snapshots. Nineteen component values fail the rule; the pool projects 19 repeats. Indices 36–100 launched.
- 2026-12-27, the second batch (run 52058161013, indices 36–100): 21 landings over the two (17, 21, 22, 27, 33, 36, 39, 40, 44, 50, 60, 64, 65, 69, 74, 75, 81, 95, 97, 98, 99), all valid. The editor takes 6.70 % of one CPU over the build, ±1.6 % (6.4–7.4 %), and 0.4–0.6 % idle. Two values fail the rule, the run means of the event wakes of the renderer's `Compositor` (±6.2 %, projection 31) and of its main thread (±5.9 %, projection 28). Indices 101–155 launched.
- 2026-12-27, complete: the third batch (run 52067678652, indices 101–155) landed 111, 119, 123, 124, 131, 134, 147, 149 and 155. 30 repeats over the three batches, all valid; the rule holds on all 52 values, the widest ±4.9 %, the run mean of the event wakes of the renderer's `Compositor`. The editor takes 6.73 % of one CPU over the build, ±1.5 % (6.4–7.6 %), against 0.5 % with the terminal open and nothing running (0.4–0.7 %); the build lasts 1,391–1,620 s. Results in `results/`.
