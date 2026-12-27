#!/usr/bin/env python3
"""The library entry `code-editor-build-output` from the campaign's pooled record (sub-task 14.8).

library_entry.py [--check], from anywhere: writes the entry into dataset/archetypes.yaml after `code-editor`, or in its
place where it stands; --check exits 1 where the library differs from what the record gives.
"""
import json
import pathlib
import sys
import textwrap

HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parents[5]
sys.path[:0] = [str(ROOT / "dataset" / "tools" / "meas" / "campaign"), str(ROOT / "dataset" / "tools")]
import fold_in  # noqa: E402

TAG, NAME = "meas-ci:interactive:2026-12-27", "code-editor-build-output"
d = json.loads((HERE / "results" / "pooled.json").read_text())["runs"]["code-terminal"]
play, idle = d["phases"]["play"], d["phases"]["idle"]
share = d["stability"]["quantities"]["play CPU share"]


def fill(text, n):
    return textwrap.fill(" ".join(text.split()), width=118, initial_indent=" " * n, subsequent_indent=" " * n,
                         break_long_words=False, break_on_hyphens=False)


def rng(v, nd):
    return f"{min(v):.{nd}f}–{max(v):.{nd}f}"


stats = [f"CPU share over the build mean {share['mean']:.4f} (+-{100 * share['half_width']:.1f} %), {rng(play['cpu_share'], 4)} over the repeats",
         f"wakes/s {rng(play['wakes_per_s'], 1)}; the build {rng(play['span_s'], 0)} s",
         f"with the terminal open and nothing running {rng(idle['cpu_share'], 4)}",
         "about 44 % of the CPU is the processes VS Code starts and ends to read the terminal's processes' CPU: some 35,000 a build in the three repeats read, `cpuUsage.sh` and the `cat` it runs once per process the most"]
scope = """One observation (sub-task 14.8): Visual Studio Code 1.138.0 (vendor .deb) in `code-editor`'s own state — the
TypeScript project sindresorhus/got at 64f21e2a open on source/index.ts, `--disable-gpu`, Xvfb 1280×800 — with
`make -j8` of linux-6.6's defconfig typed in its built-in terminal and its output printed there, from 1 s before Enter
to 1 s after make's exit. No key is typed after it. The application's process tree is pinned to one CPU of a
GitHub-hosted ubuntu-24.04 runner (4 vCPU AMD EPYC 7763, kernel 7.0.0-1020-azure), the terminal's shell and the build
to one other that shares no physical core with it, so the build prints at the rate of one CPU's work. 30 same-machine
repeats under the machine gate, all valid; the stability rule holds on all 52 values. Values are this software on this
machine, not desktop truth (9.5 D10)."""
notes = """The compiler reads the entry's recorded threads, the `threads` param, as `code-editor`'s (13.3 D1-D4, D8-D10):
one task per recorded thread, each its own stream from a seed-drawn pooled repeat, the recordings joined at quiescent
points, every wake off a keystroke's chain at its recorded time. The entry records one phase, the build's, and plays it
over its whole lifetime. The other params describe the pooled repeats and are not compiled. VS Code reads its terminal's
process tree while the terminal prints, at most once every 5 s (`childProcessMonitor.ts`, `InactiveThrottleDuration`,
tag 1.138.0): `which ps`, `ps`, then `cpuUsage.sh`, which runs `cat` on each process's `/proc/<pid>/stat`, waits a second
and does so again. One process of the tree, the terminal's host, starts them all; the script works through its list one
process at a time, so they are joined into one recorded thread of that host, `cpuUsage.sh`, runnable while any of them
is (docs/data-contracts.md §4: a thread of a process started mid-run names its nearest listed ancestor). Not carried:
typing while a build prints, which was not measured, so a file binds this entry only where no input window falls on it;
a job that prints less than a build, or whose process tree is another size."""
lines = [f"  {NAME}:", "    category_source: meas", "    pattern:", "      program:",
         "        - loop:                    # the pooled components; the recorded threads are compiled",
         "            - WAIT: timer", "            - RUN: event", "    params:", "      threads:",
         f'        {{entry: {NAME}, deliver: [renderer, 0, code, 0], sampling: per-task, source: "{TAG}"}}']
lines += fold_in.components_block(play, TAG, "components")
lines += ["    lifetime: segment-bound", "    binding_params: []", "    scalable: []", "    validation_stats:",
          "      referee: meas-ci", f'      run: "{fold_in.run_line(TAG, d)}"',
          "      stats: [" + (",\n" + " " * 14).join(json.dumps(x, ensure_ascii=False) for x in stats) + "]",
          "      scope: >-", fill(scope, 8), "    modeling_notes: >-", fill(notes, 6)]
new = "\n".join(lines) + "\n\n"
path = ROOT / "dataset" / "archetypes.yaml"
text = path.read_text()
at = text.find(f"\n  {NAME}:\n")
if at >= 0:
    start, end = at + 1, text.index("\n  mail-client:\n") + 1
else:
    start = end = text.index("\n  mail-client:\n") + 1
out = text[:start] + new + text[end:]
if "--check" in sys.argv[1:]:
    sys.exit(0 if out == text else 1)
path.write_text(out)
print(f"{path}: {NAME} written")
