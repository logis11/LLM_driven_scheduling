#!/usr/bin/env python3
"""The library entry `code-editor-build-output` from two campaigns' pooled records: sub-task 14.8's, the build printing
and nothing typed, and this one's, the editor typed into (14.9 spec, decision 12). It takes the place of the entry
14.8's own writer made.

library_entry.py [--check], from anywhere: writes the entry into dataset/archetypes.yaml in its place; --check exits 1
where the library differs from what the records give.
"""
import json
import pathlib
import sys
import textwrap

HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parents[5]
RESEARCH = HERE.parents[2]
sys.path[:0] = [str(ROOT / "dataset" / "tools" / "meas" / "campaign"), str(ROOT / "dataset" / "tools")]
import fold_in  # noqa: E402

NAME = "code-editor-build-output"
QUIET_TAG, TYPED_TAG = "meas-ci:interactive:2026-12-27", "meas-ci:interactive:2026-12-27b"
quiet = json.loads((RESEARCH / "task-14.5-to-14.8-the-datasets-material" / "campaign" / "editor-terminal" / "results"
                    / "pooled.json").read_text())["runs"]["code-terminal"]
typed = json.loads((HERE / "results" / "pooled.json").read_text())["runs"]["code-terminal-typed"]
play, idle = quiet["phases"]["play"], quiet["phases"]["idle"]
driven, build = typed["phases"]["driven"], typed["phases"]["driven-build"]
share = quiet["stability"]["quantities"]["play CPU share"]
q = typed["stability"]["quantities"]
typed_share = q["driven-build CPU share"]
alone, beside = q["input_run mean, SWELL-KW (ms)"], q["input_run mean, SWELL-KW, a build printing (ms)"]
n, held = len(typed["repeats"]), sum(v["passes"] for v in q.values())


def fill(text, n):
    return textwrap.fill(" ".join(text.split()), width=118, initial_indent=" " * n, subsequent_indent=" " * n,
                         break_long_words=False, break_on_hyphens=False)


def rng(v, nd):
    return f"{min(v):.{nd}f}–{max(v):.{nd}f}"


stats = [
    f"nothing typed: CPU share over the build mean {share['mean']:.4f} (+-{100 * share['half_width']:.1f} %), {rng(play['cpu_share'], 4)} over the repeats; wakes/s {rng(play['wakes_per_s'], 1)}; the build {rng(play['span_s'], 0)} s",
    f"typed into: CPU share over the build mean {typed_share['mean']:.4f} (+-{100 * typed_share['half_width']:.1f} %), {rng(build['cpu_share'], 4)} over the repeats; wakes/s {rng(build['wakes_per_s'], 1)}; the build {rng(build['span_s'], 0)} s",
    f"typed into with the terminal open and nothing running {rng(driven['cpu_share'], 4)}; neither {rng(idle['cpu_share'], 4)}",
    f"mean run per input net of the idle rate {alone['mean']:.1f} ms (+-{100 * alone['half_width']:.1f} %), while the build prints {beside['mean']:.1f} ms (+-{100 * beside['half_width']:.1f} %), its printing among them",
    "nothing typed, about 44 % of the CPU is the processes VS Code starts and ends to read the terminal's processes' CPU: some 35,000 a build in the three repeats read, `cpuUsage.sh` and the `cat` it runs once per process the most"]
scope = f"""One observation each of two campaigns (sub-tasks 14.8 and 14.9): Visual Studio Code 1.138.0 (vendor .deb) in
`code-editor`'s own state — the TypeScript project sindresorhus/got at 64f21e2a open on source/index.ts, `--disable-gpu`,
Xvfb 1280×800 — with `make -j8` of linux-6.6's defconfig typed in its built-in terminal and its output printed there,
from 1 s before Enter to 1 s after make's exit. In the first no key is typed after it (30 repeats, the stability rule
holds on all 52 values). In the second the editor is typed into, before the build and then through it, SWELL-KW's Word
condition, keys only, three of its 600 s windows a repeat ({n} repeats). Its values follow the typing density of the
windows, and the recorded input runs out before they settle: they are pooled with their half-widths stated, over all 55
usable windows while the build prints and 24 of them before it; {held} of the {len(q)} hold the tolerance. In five of the {n}, repeats 18, 33, 84, 139 and 344, a
process of the hosted runner's, `provjobd` and a number, wakes the editor's threads 28,566 to 98,050 times over the
build, at most 397 in the others; in the most woken it splits the renderer's main thread's work into runs of about
0.06 ms, some 0.4 % of one CPU. The application's process tree is pinned to one CPU of a
GitHub-hosted ubuntu-24.04 runner (4 vCPU AMD EPYC 7763, kernel {', '.join(sorted(set(quiet['kernel'].values()) | set(typed['kernel'].values())))}),
the terminal's shell and the build to one other that shares no physical core with it, so the build prints at the rate of
one CPU's work. Values are this software on this machine, not desktop truth (9.5 D10)."""
notes = """The compiler reads the entry's recorded threads, the `threads` param, as `code-editor`'s (13.3 D1-D4, D8-D10):
one task per recorded thread, each its own stream from a seed-drawn pooled repeat, the recordings joined at quiescent
points, every wake off a keystroke's chain at its recorded time. A file binds the entry where a build is typed in VS
Code's built-in terminal and names the build (`prints`). From one second before the build starts the editor replays one
recording of the build printing, once: `driven-build` while it is typed into, `play` while it is not. Where the focus
leaves and returns, the other recording is entered at the time passed since the build's start, as both print one build.
Before the recording and past its end it is typed into or idle with the terminal open, `driven` and `idle`. The
recording's times are the build's on a CPU of its own: a build that shares its CPU prints for longer than the editor
draws. The other params describe the pooled repeats and are not compiled. VS Code reads its terminal's process tree
while the terminal prints, at most once every 5 s (`childProcessMonitor.ts`, `InactiveThrottleDuration`, tag 1.138.0):
`which ps`, `ps`, then `cpuUsage.sh`, which runs `cat` on each process's `/proc/<pid>/stat`, waits a second and does so
again. One process of the tree, the terminal's host, starts them all; the script works through its list one process at a
time, so they are joined into one recorded thread of that host, `cpuUsage.sh`, runnable while any of them is
(docs/data-contracts.md §4: a thread of a process started mid-run names its nearest listed ancestor). Not carried: a job
that prints less than a build, or whose process tree is another size."""
pi = driven["per_input"]
lines = [f"  {NAME}:", "    category_source: meas", "    pattern:", "      program:",
         "        - loop:                    # the pooled components; the recorded threads are compiled",
         "            - WAIT: input", "            - RUN: event", "    params:", "      threads:",
         f'        {{entry: {NAME}, deliver: [main, 0, code, 0], serve: [renderer, 0, code, 0], sampling: per-task, source: "{TYPED_TAG}"}}',
         "      # the tree's CPU per keystroke by the window rule (9.5 D13), the terminal open and nothing running; not compiled",
         "      input_run:", "        " + fold_in.dist(pi["window"]["run_ms_minus_idle"], TYPED_TAG),
         "      stimulus:", '        {stream: swell-word-c1, kinds: [key], sampling: per-task, source: "swell-icmi14:word-c1"}',
         "      # while the build prints: nothing typed, then typed into"]
lines += fold_in.components_block(play, QUIET_TAG, "components")
lines += fold_in.components_block(build, TYPED_TAG, "focus_components")
lines += ["    lifetime: segment-bound", "    binding_params: []", "    scalable: []", "    validation_stats:",
          "      referee: meas-ci", f'      run: "{fold_in.run_line(QUIET_TAG, quiet)}; {fold_in.run_line(TYPED_TAG, typed)}"',
          "      stats: [" + (",\n" + " " * 14).join(json.dumps(x, ensure_ascii=False) for x in stats) + "]",
          "      scope: >-", fill(scope, 8), "    modeling_notes: >-", fill(notes, 6)]
new = "\n".join(lines) + "\n\n"
path = ROOT / "dataset" / "archetypes.yaml"
text = path.read_text()
start, end = text.index(f"\n  {NAME}:\n") + 1, text.index("\n  mail-client:\n") + 1
out = text[:start] + new + text[end:]
if "--check" in sys.argv[1:]:
    sys.exit(0 if out == text else 1)
path.write_text(out)
print(f"{path}: {NAME} written")
