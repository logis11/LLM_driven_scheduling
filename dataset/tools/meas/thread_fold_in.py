#!/usr/bin/env python3
"""Write the per-thread streams of a replayed entry from its raw release (13.3 spec, decisions 6, 8, 9, 10, 13;
changelog D1–D6, D11, D12).

thread_fold_in.py <raw-root> --out DIR [--entry code-editor] [--work DIR] [--report DIR] [--jobs N] [--check]

<raw-root>/<release>/… holds the entry's landings as its release assets unpack them, at any depth. Every pooled
repeat (the pool's own exclusions applied, ENTRIES below) becomes one file, `threads-<entry>-r<NN>.json.gz`, holding
each phase read — `idle` from its stated second, `driven` from its start — thread by thread:

  procs      [{pid, kind, rank, comm}]: the tree's processes as the phase's snapshots name them, `kind` and `rank` D1's,
             the kind by the entry's rule (`kind` in ENTRIES, D12: `chromium` or `comm`; the fold-in stops where repeats
             listing the same processes list different kinds)
             (a process none of whose threads run is still listed: it is a telemetry entry, decision 8 — but
             one the snapshots show with no command line, a zombie, is not, D11);
  threads    [{tid, key, proc, runs}]: every thread with at least one run (decision 8), `key` D1's match across
             repeats, `proc` an index into procs; each run is one stretch — the CPU between two voluntary blocks —
             [ready µs, t_in µs, cpu µs, from, sends]:
               ready   the instant it became runnable, µs from the phase's read start;
               t_in    its first schedule-in (the record's, for the checks against it);
               from    the thread index whose `WAKE` ends the block before it, where the pair is an edge (D5, D6); else
                       the outside kind the record names (`swapper`, `x`, `kernel`, `harness`, `other`), `interrupt`
                       for a wake the record gives to a thread of the tree through a pair the interrupt test does not
                       keep, `unread` for a wake from a thread's run that started before the read's start, or null
                       where the record shows no wake (a thread's first run in the capture, a block with no wakeup
                       row) — each of these is woken at `ready` (decision 9);
               sends   [[CPU offset µs into the run, thread index, run index]]: the edge `WAKE`s it makes, at the
                       recorded point in its run (decision 6);
  busy       [[start µs, end µs]]: the tree's runnable time merged; the gaps are D2's quiescent points;
  keystrokes (a phase typed into, TYPED) [{i, kind, sent, wake, seed, served, how, hops}]: each keystroke the stimulus sent inside the
             phase, `sent` its send and `wake` the X server's wake of the delivering thread that seeds its chain (the
             scored row's start, D3), `seed` and `served` [thread index, run index], `how` `served` (the record's chain
             reaches the input-serving thread), `placed` (D4 placed a hop) or `no seed`, `hops`
             [[sender, run, offset µs, receiver, run, receiver's WAIT offset µs, recorded|placed]];
  cycles     (a periodic entry's `play` phase, D22) [reference thread index, [run index, …]]: the runs of the
             reference thread that start a cycle, by the entry's rule (9.5 D75);
  events     (every phase without a keystroke stream, the launch's among them) [{kind, seed, served, how, hops}]:
             each injected event (D17) — a run the measurement's own input woke, `kind` its waker (`x`: the X server
             relaying `xdotool`'s keys, clicks and drags; `harness`: the driver's request, GIMP's through `script-fu`)
             — `seed` and `served` [thread index, run index], `how` `served` (the recorded chain reaches the
             input-serving thread), `placed` (D18: D4 placed a hop on the entry's `event_path`, the thread keys
             most served event chains take), `unserved` or `off path`, `hops` as a keystroke's.

The pair verdicts (D6) and the keystroke path (D4) are read over all the entry's repeats first, and every file
carries them as read. Written byte-stable (gzip without a timestamp, sorted keys); --check exits 1 when a file
differs from what the landings give. --work caches each landing's read; --report writes the pooled verdicts and the
fold-in's report (pairing, chains, quiescent waits) as JSON.
"""

import argparse
import collections
import glob
import gzip
import json
import os
import pickle
import random
import re
import sys

TOOLS = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))   # dataset/tools
if TOOLS not in sys.path:
    sys.path.insert(0, TOOLS)
from meas.desktop.launch_fold_in import encode  # noqa: E402
from meas.threads import pairs  # noqa: E402
from meas.threads.chains import common_path, event_chains, keystroke_chains, served_paths  # noqa: E402
from meas.threads.match import keys  # noqa: E402
from meas.threads.quiet import busy_stretches, next_quiescent  # noqa: E402
from meas.threads.read import operations, read_batch, read_launch, read_phase  # noqa: E402

def _landed(release, prefix):
    """The full landings of one application a release holds, as dataset/meas-releases.yaml lists them."""
    import yaml
    reg = yaml.safe_load(open(os.path.join(TOOLS, "..", "meas-releases.yaml")))["campaigns"]
    pat = re.compile(rf"^{re.escape(prefix)}-r(\d+)-full-\d+\.zip$")
    names = {a["name"] for rels in reg.values() for r in rels if r["release"] == release for a in r["assets"] if pat.match(a["name"])}
    return sorted(names, key=lambda n: int(pat.match(n).group(1)))


# entry -> its release and pool. `exclude`: the landings the pool leaves out, as (repeat, run id) — code's second copy
# of window 42 (9.5 D66, `pool_runs.py interactive/code --since 566 --exclude 42@36126168885`). `serve`: the
# input-serving thread's key (D1); the delivering thread is the one the X server wakes most in each repeat.
ENTRIES = {
    "code-editor": {"release": "meas-ci-2026-09-25", "source": "meas-ci:interactive:2026-09-25",
                    "assets": ["meas-interactive-code-windows-1-22.zip", "meas-interactive-code-windows-23-44.zip"],
                    "landing": "meas-interactive-code-r*-full", "exclude": {(42, "36126168885")}, "repeats": 44,
                    "phases": {"idle": 200.0, "driven": 0.0}, "serve": ("renderer", 0, "code", 0),
                    "kind": "chromium"},
    # 14.8, 14.9: VS Code with its built-in terminal open: idle, and while a build prints there with no key typed (14.8);
    # typed into, before the build and while it prints (14.9). `short`, the processes it starts and ends to read the
    # terminal's processes' CPU, joined under the script that starts most of them; the process that starts it, the
    # terminal's host, ranks first of its kind, since the extension host is the busier where the editor is typed into.
    # `deliver` named: while the build prints, the X server wakes the GPU process's compositor more often than the
    # thread the keys reach
    "code-editor-build-output": {"sources": [
        {"release": "meas-ci-interactive-2026-12-27", "source": "meas-ci:interactive:2026-12-27",
         "assets": _landed("meas-ci-interactive-2026-12-27", "meas-interactive-code-terminal"),
         "landing": "meas-interactive-code-terminal-r*-full", "repeats": 30, "phases": {"idle": 0.0, "play": 0.0}},
        {"release": "meas-ci-interactive-2026-12-27b", "source": "meas-ci:interactive:2026-12-27b",
         "assets": _landed("meas-ci-interactive-2026-12-27b", "meas-interactive-code-terminal-typed"),
         "landing": "meas-interactive-code-terminal-typed-r*-full",
         "repeats": len(_landed("meas-ci-interactive-2026-12-27b", "meas-interactive-code-terminal-typed")),
         "phases": {"driven": 0.0, "driven-build": 0.0}}],
                                 "deliver": ("main", 0, "code", 0), "serve": ("renderer", 0, "code", 0),
                                 "kind": "chromium", "short": "cpuUsage.sh"},
    # Writer's main thread delivers and serves its keystrokes (13.2's audit: one thread holds 99.97 % of each
    # keystroke window's CPU); the 14 pooled repeats of `pool-soffice` (9.5), every landing the release holds
    "office-writer": {"release": "meas-ci-2026-09-18", "source": "meas-ci:interactive:2026-09-18",
                      "assets": ["meas-interactive-six.zip"], "landing": "meas-interactive-soffice-r*-full",
                      "exclude": set(), "repeats": 14, "phases": {"idle": 0.0, "driven": 0.0},
                      "serve": ("soffice.bin", 0, "soffice.bin", 0), "kind": "comm",
                      # D13: the launch, the five warm relaunches `dataset/launch/launch-office-writer.json.gz` pools
                      "launch": {"release": "meas-ci-desktop-2026-10-04b", "source": "meas-ci:desktop:2026-10-04b",
                                 "assets": [f"meas-desktop-launch-soffice-r{r}.zip" for r in range(1, 6)],
                                 "landing": "meas-desktop-launch-soffice-r*-full", "repeats": 5}},
    # Chrome: the browser's main thread delivers — the X server wakes it first after every keystroke, where the GPU
    # process's compositor is the thread it wakes most — and the typed-into page's renderer main thread serves (13.2's
    # audit); the 38 pooled repeats of `pool-chrome` (9.8), the second copy of repeat 16 left out (run 35712250969)
    "web-browser": {"release": "meas-ci-2026-09-20", "source": "meas-ci:interactive:2026-09-20",
                    "assets": ["meas-interactive-chrome.zip"], "landing": "meas-interactive-chrome-r*-full",
                    "exclude": {(16, "35712250969")}, "repeats": 38,
                    "phases": {"idle": 0.0, "driven": 0.0, "op": 0.0},
                    "deliver": ("main:page.html", 0, "chrome", 0), "serve": ("renderer", 1, "chrome", 0),
                    "kind": "chromium",
                    "launch": {"release": "meas-ci-desktop-2026-10-04b", "source": "meas-ci:desktop:2026-10-04b",
                               "assets": [f"meas-desktop-launch-chrome-r{r}.zip" for r in range(1, 6)],
                               "landing": "meas-desktop-launch-chrome-r*-full", "repeats": 5}},
    # Thunderbird's main thread delivers and serves its keystrokes, as Writer's (the X server wakes it first after
    # every keystroke; 13.2's audit); the driven phase and the send from `pool-thunderbird-send`'s 8 repeats, the idle
    # phase from its 77 (9.7 D94; the library's validation_stats), repeat 29 left out as its release files it
    "mail-client": {"sources": [
        {"release": "meas-ci-2026-09-27", "source": "meas-ci:interactive:2026-09-27",
         "assets": ["meas-interactive-thunderbird-send-windows-1-8.zip"],
         "landing": "meas-interactive-thunderbird-send-r*-full", "repeats": 8, "phases": {"driven": 0.0, "op": 0.0}},
        {"releases": ["meas-ci-2026-09-18", "meas-ci-2026-09-28"], "source": "meas-ci:interactive:2026-09-19",
         "assets": {"meas-ci-2026-09-18": ["meas-interactive-six.zip"],
                    "meas-ci-2026-09-28": ["meas-interactive-thunderbird-send-windows-45-78.zip"]},
         "landing": "meas-interactive-thunderbird-send-r*-full", "repeats": 77, "phases": {"idle": 0.0}}],
                    "deliver": ("thunderbird-bin", 0, "thunderbird-bin", 0),
                    "serve": ("thunderbird-bin", 0, "thunderbird-bin", 0), "kind": "comm",
                    "launch": {"release": "meas-ci-desktop-2026-10-04b", "source": "meas-ci:desktop:2026-10-04b",
                               "assets": [f"meas-desktop-launch-thunderbird-send-r{r}.zip" for r in range(1, 6)],
                               "landing": "meas-desktop-launch-thunderbird-send-r*-full", "repeats": 5}},
    # GIMP's main thread delivers and serves the pointer events and runs the filter (13.2's audit: 99.96 % of the
    # filter's CPU; the X server wakes it alone); the filter's requests reach it through `script-fu`, the driver's
    # channel (decision 17); the 5 pooled repeats of `pool-gimp` (9.5), every landing the release holds
    "image-editor": {"release": "meas-ci-2026-09-18", "source": "meas-ci:interactive:2026-09-18",
                     "assets": ["meas-interactive-six.zip"], "landing": "meas-interactive-gimp-r*-full",
                     "exclude": set(), "repeats": 5, "phases": {"idle": 0.0, "driven": 0.0, "op": 0.0},
                     "deliver": ("gimp", 0, "gimp", 0), "serve": ("gimp", 0, "gimp", 0), "kind": "comm"},
    # Kdenlive: Qt's X-event reader `QXcbEventQueue` delivers, the GUI's main thread serves (13.2's audit: the reader
    # hands each event to the main thread); the preview render's `kdenlive_render`, a process of its own, from the
    # driver's log; the driven phase and the render from `pool-kdenlive`'s 20 repeats, the idle phase from its own
    # campaign's 16 (9.10 D146; the library's validation_stats)
    "video-editor": {"sources": [
        {"release": "meas-ci-2026-09-18", "source": "meas-ci:interactive:2026-09-18",
         "assets": ["meas-interactive-six.zip"], "landing": "meas-interactive-kdenlive-r*-full", "repeats": 20,
         "phases": {"driven": 0.0, "op": 0.0}},
        {"release": "meas-ci-interactive-2026-10-05", "source": "meas-ci:interactive:2026-10-05",
         "assets": [f"meas-interactive-kdenlive-r{r}-idle-{run}.zip" for r, run in (
             (1, 37273046929), (2, 37272192539), (3, 37272322853), (4, 37272322853), (5, 37272322853),
             (6, 37274147650), (7, 37275048679), (8, 37275048679), (9, 37276032133), (10, 37276032133),
             (11, 37276716093), (12, 37276104518), (13, 37276716093), (14, 37276032133), (15, 37276412197),
             (16, 37276412197))],
         "landing": "meas-interactive-kdenlive-r*-idle", "repeats": 16, "phases": {"idle": 0.0}}],
                     "deliver": ("kdenlive", 0, "QXcbEventQueue", 0), "serve": ("kdenlive", 0, "kdenlive", 0),
                     "kind": "comm",
                     "launch": {"release": "meas-ci-desktop-2026-10-05", "source": "meas-ci:desktop:2026-10-05",
                                "assets": [f"meas-desktop-launch-kdenlive-r{r}-full-{run}.zip" for r, run in (
                                    (1, 37272498504), (2, 37272194466), (3, 37272194466), (4, 37272194466),
                                    (5, 37272194466))],
                                "landing": "meas-desktop-launch-kdenlive-r*-full", "repeats": 5}},
    # the periodic entries (decision 15, D22): the reference thread's cycles marked by the campaign's own rule (9.5
    # D75: `each` its every wake, `frame` its runs of 1 ms or more, `silence` its first wake after 5 ms of silence;
    # D23: `timer-frame` the timer wake before each frame copy);
    # no input reaches them, so no input-serving thread; the delivering key the main process's main thread, which the
    # focus names (D9)
    "video-call": {"release": "meas-ci-2026-09-20", "source": "meas-ci:playback:2026-09-20",
                   "assets": ["meas-playback-webrtc.zip"], "landing": "meas-playback-webrtc-r*-full", "exclude": set(),
                   "repeats": 45, "phases": {"play": 0.0}, "deliver": ("main", 0, "chrome", 0), "kind": "chromium",
                   "cycle": {"key": ("utility:audio.mojom.AudioService", 0, "AudioWorkerThre", 0), "rule": "each"},
                   "launch": {"release": "meas-ci-desktop-2026-10-04b", "source": "meas-ci:desktop:2026-10-04b",
                              "assets": [f"meas-desktop-launch-webrtc-r{r}.zip" for r in range(1, 6)],
                              "landing": "meas-desktop-launch-webrtc-r*-full", "repeats": 5}},
    "video-player": {"release": "meas-ci-2026-09-18", "source": "meas-ci:playback:2026-09-18",
                     "assets": ["meas-playback-six.zip"], "landing": "meas-playback-mpv-video-r*-full", "exclude": set(),
                     "repeats": 24, "phases": {"play": 0.0}, "deliver": ("mpv", 0, "mpv", 0), "kind": "comm",
                     "cycle": {"key": ("mpv", 0, "vo", 0), "rule": "timer-frame"},
                     "launch": {"release": "meas-ci-desktop-2026-10-04b", "source": "meas-ci:desktop:2026-10-04b",
                                "assets": [f"meas-desktop-launch-mpv-video-r{r}.zip" for r in range(1, 6)],
                                "landing": "meas-desktop-launch-mpv-video-r*-full", "repeats": 5}},
    "audio-player": {"release": "meas-ci-2026-09-18", "source": "meas-ci:playback:2026-09-18",
                     "assets": ["meas-playback-six.zip"], "landing": "meas-playback-mpv-audio-r*-full", "exclude": set(),
                     "repeats": 31, "phases": {"play": 0.0}, "deliver": ("mpv", 0, "mpv", 0), "kind": "comm",
                     "cycle": {"key": ("mpv", 0, "ao", 0), "rule": "silence"},
                     "launch": {"release": "meas-ci-desktop-2026-10-04b", "source": "meas-ci:desktop:2026-10-04b",
                                "assets": [f"meas-desktop-launch-mpv-audio-r{r}.zip" for r in range(1, 6)],
                                "landing": "meas-desktop-launch-mpv-audio-r*-full", "repeats": 5}},
    # step 5, the desktop clients: each carries its one recorded phase over its lifetime (changelog D27); Element's
    # repeat 17 pooled from two runs (9.8 D24); GNOME Shell's processes named by the session census
    "chat-client": {"release": "meas-ci-desktop-2026-09-20", "source": "meas-ci:desktop:2026-09-20",
                    "assets": [f"meas-desktop-element-r{r}.zip" for r in range(1, 18)]
                    + ["meas-desktop-element-r17-run35597073549.zip"],
                    "landing": "meas-desktop-element-r*-full", "exclude": set(), "repeats": 18,
                    "phases": {"idle": 0.0}, "deliver": ("main", 0, "element-desktop", 0), "kind": "chromium",
                    "launch": {"release": "meas-ci-desktop-2026-10-04b", "source": "meas-ci:desktop:2026-10-04b",
                               "assets": [f"meas-desktop-launch-element-r{r}.zip" for r in range(1, 6)],
                               "landing": "meas-desktop-launch-element-r*-full", "repeats": 5}},
    "game-client": {"release": "meas-ci-desktop-2026-09-20", "source": "meas-ci:desktop:2026-09-20",
                    "assets": [f"meas-desktop-steam-r{r}.zip" for r in range(1, 13)],
                    "landing": "meas-desktop-steam-r*-full", "exclude": set(), "repeats": 12,
                    "phases": {"shown": 0.0}, "deliver": ("steam", 0, "steam", 0), "kind": "comm",
                    "launch": {"release": "meas-ci-desktop-2026-10-04b", "source": "meas-ci:desktop:2026-10-04b",
                               "assets": [f"meas-desktop-launch-steam-r{r}.zip" for r in range(1, 6)],
                               "landing": "meas-desktop-launch-steam-r*-full", "repeats": 5}},
    "compositor-shell": {"release": "meas-ci-session-2026-09-24", "source": "meas-ci:session:2026-09-24",
                         "assets": ["meas-session-session-r%d.zip" % r for r in (
                             47, 48, 49, 51, 58, 60, 61, 62, 63, 68, 69, 71, 72, 73, 74, 75, 76, 77, 79, 83, 85, 86, 87,
                             88)],
                         "landing": "meas-session-session-r*-full", "exclude": set(), "repeats": 24,
                         "phases": {"steady": 0.0}, "deliver": ("gnome-shell", 0, "gnome-shell", 0), "kind": "comm",
                         "census": "gnome-shell"},
}


def _full_landings(release, program, exclude=()):
    """The full landings of one batch program a release holds, as dataset/meas-releases.yaml lists them, the pool's
    exclusions left out."""
    import yaml
    reg = yaml.safe_load(open(os.path.join(TOOLS, "..", "meas-releases.yaml")))["campaigns"]
    pat = re.compile(rf"^meas-background-{re.escape(program)}-r(\d+)-full(?:-\d+)?\.zip$")
    names = {a["name"] for rels in reg.values() for r in rels if r["release"] == release for a in r["assets"]
             if pat.match(a["name"]) and int(pat.match(a["name"]).group(1)) not in exclude}
    return sorted(names, key=lambda n: int(pat.match(n).group(1)))


# step 6, the batch entries: each pooled repeat's job, one phase `job` read from the record's `job_phase` as the
# campaign reads its tree (D29); a wake between two threads of the job on an edge a WAKE, every other block a sleep of
# its recorded length (decision 9). SteamCMD's untraced install (D32); Déjà Dup's repeats 12 and 25 fetched no set
# (9.10 D121), SteamCMD's 21 ran unshaped, 23 was wrongly launched, 32's and 33's check phases failed (9.7 D27, D32,
# D33)
BATCH = {
    "video-transcoder": ("meas-ci-background-2026-10-03b", "meas-ci:background:2026-10-03b", "handbrake",
                         "handbrake-transcode", ()),
    "file-archiver": ("meas-ci-background-2026-09-19", "meas-ci:background:2026-09-19", "7z", "7z-mmt8-warm", ()),
    "cpu-batch-kdenlive_render": ("meas-ci-background-2026-10-03c", "meas-ci:background:2026-10-03c", "kdenlive",
                                  "kdenlive-export", ()),
    "incremental-backup": ("meas-ci-background-2026-10-04", "meas-ci:background:2026-10-04", "dejadup",
                           "dejadup-incremental", (12, 25)),
    "game-download": ("meas-ci-background-2026-09-19", "meas-ci:background:2026-09-19", "steamcmd",
                      "steam-fresh-untraced", (21, 23, 32, 33)),
    # 14.8: five landings started with less than 99 % of the set in the page cache (its campaign's method §8)
    "incremental-backup-button": ("meas-ci-background-2026-12-27", "meas-ci:background:2026-12-27", "backup-now",
                                  "backup-now", (40, 46, 48, 52, 55)),
    "snap-refresh": ("meas-ci-background-2026-12-27", "meas-ci:background:2026-12-27", "snap-refresh", "snap-refresh", ()),
}
for _entry, (_rel, _src, _prog, _phase, _ex) in BATCH.items():
    _assets = _full_landings(_rel, _prog, _ex)
    ENTRIES[_entry] = {"release": _rel, "source": _src, "assets": _assets, "landing": f"meas-background-{_prog}-r*-full",
                       "exclude": set(), "repeats": len(_assets), "phases": {"job": 0.0}, "job_phase": _phase,
                       "kind": "comm", "batch": True}

# the phases typed into, each with the log of what the driver sent in it (14.9: the second while a build prints)
TYPED = {"driven": "replay.jsonl", "driven-build": "replay-build.jsonl"}

QUIET_DRAWS = 20000
SILENCE_US = 5000   # 9.5 D75: an audio cycle's start, the first wake of `ao` after 5 ms of silence
FRAME_US = 1000     # 9.5 D75: a video cycle's start, each run of `vo` of 1 ms or more, its frame copy
LEAD_US = 5000      # D23: how far before its copy a frame's own timer wake is looked for


def cycle_runs(stretches, rule):
    """D22: the indices of the reference thread's stretches that start a cycle, by the entry's rule (9.5 D75)."""
    if rule == "each":
        return list(range(len(stretches)))
    if rule == "frame":
        return [j for j, s in enumerate(stretches) if s["cpu"] >= FRAME_US]
    if rule == "timer-frame":   # D23: the frame's own timer wake before its copy, within 5 ms, else the copy
        out = []
        for c in (j for j, s in enumerate(stretches) if s["cpu"] >= FRAME_US):
            j = c - 1
            while j >= 0 and stretches[c]["ready"] - stretches[j]["ready"] < LEAD_US and stretches[j]["waker"] != "swapper":
                j -= 1
            hit = j >= 0 and stretches[j]["waker"] == "swapper" and stretches[c]["ready"] - stretches[j]["ready"] < LEAD_US
            out.append(j if hit else c)
        return sorted(set(out))
    if rule == "silence":
        return [j for j, s in enumerate(stretches) if j == 0 or s["ready"] - stretches[j - 1]["t_end"] >= SILENCE_US]
    raise ValueError(f"no cycle rule {rule!r}")   # instants drawn per phase to read the wait to a quiescent point (D2's overlap)


def sources(spec):
    """The entry's pooled sources: its `sources` list, or the entry itself where it has one."""
    return spec["sources"] if "sources" in spec else [spec]


def landings(root, spec):
    """[(index, repeat, run id, path, source)] of the pooled landings — by source, then by repeat — the index the
    file's number, from 1; `source` the entry's spec with the landing's source and release over it."""
    out = []
    for src in sources(spec):
        found = []
        for rel in src["releases"] if "releases" in src else [src["release"]]:
            for D in glob.glob(os.path.join(root, rel, "**", src["landing"]), recursive=True):
                rep = int(re.search(r"-r(\d+)-", os.path.basename(D)).group(1))
                run = os.path.basename(os.path.dirname(D))
                if (rep, run) in src.get("exclude", ()):
                    continue
                found.append((rep, run, D, rel))
        found.sort()
        reps = [r for r, _, _, _ in found]
        # a repeat pooled from two runs (9.8 D24, Element's 17) is two landings, each its own run
        if len({(r, run) for r, run, _, _ in found}) != len(found) or len(reps) != src["repeats"]:
            raise SystemExit(f"{len(reps)} landings for {src['repeats']} pooled repeats of {src.get('source')} under {root} "
                             f"(repeats {sorted(collections.Counter(reps).items())})")
        out += [(rep, run, D, {**spec, **src, "release": rel}) for rep, run, D, rel in found]
    return [(i, *t) for i, t in enumerate(out, 1)]


def read_landing(D, spec, work):
    """{phase: read_phase(...)} for the phases the landing holds, with the repeat's D1 keys, cached under work."""
    cache = os.path.join(work, re.sub(r"[^\w.-]", "_", os.path.relpath(D, "/")) + ".pkl") if work else None
    if cache and os.path.exists(cache):
        try:
            with open(cache, "rb") as f:
                return pickle.load(f)
        except (EOFError, pickle.UnpicklingError, ValueError):   # a write cut off: the landing read again
            os.remove(cache)
    phases = {}
    if spec.get("is_launch"):   # D13: a launch landing, read as one phase over its own tree
        phases["launch"] = read_launch(D, spec["kind"])
    if spec.get("batch"):   # D29: the job, as its campaign reads the tree
        phases["job"] = read_batch(D, spec["job_phase"])
    for phase, from_s in ({} if spec.get("batch") else spec["phases"]).items():
        if os.path.exists(os.path.join(D, f"perf.{phase}.timehist.txt.gz")):
            # the short-lived processes are read where the phase's fork rows were recorded: those a job prints in
            forks = os.path.exists(os.path.join(D, f"perf.{phase}.forks.txt.gz"))
            phases[phase] = read_phase(D, phase, from_s, spec["kind"], spec.get("census"), spec.get("short") if forks else None)
    tkey, prank = keys(list(phases.values()), first=spec.get("short"))
    sent = {}
    for phase, log in TYPED.items():
        if os.path.exists(os.path.join(D, log)):
            lines = [l for l in open(os.path.join(D, log)) if l.strip()]
            if phase == "driven-build" and lines and not lines[-1].endswith("\n"):   # the replay stopped as it wrote
                lines.pop()
            sent[phase] = [json.loads(l) for l in lines]
    got = {"phases": phases, "tkey": tkey, "prank": prank, "sent": sent}
    if cache:
        os.makedirs(work, exist_ok=True)
        with open(cache + ".tmp", "wb") as f:   # whole or absent: written aside, then renamed into place
            pickle.dump(got, f, protocol=pickle.HIGHEST_PROTOCOL)
        os.replace(cache + ".tmp", cache)
    return got


def chain_inputs(got, spec, phase):
    """(sends µs from the read start, the delivering tid, the input-serving tid) of a phase typed into, or None."""
    ph = got["phases"].get(phase)
    sent = got["sent"] if isinstance(got["sent"], dict) else {"driven": got["sent"]}   # a read cached before 14.9
    if phase not in TYPED or ph is None or not sent.get(phase):
        return None
    tkey = got["tkey"]
    if spec.get("deliver"):   # an entry whose delivering thread is not the one the X server wakes most (Chrome's)
        deliver = next((t for t in ph["threads"] if tkey[t] == spec["deliver"]), None)
        if deliver is None:
            raise SystemExit(f"no thread keyed {spec['deliver']} in the {phase} phase")
    else:
        xs = collections.Counter({t: sum(1 for s in th["stretches"] if s["waker"] == "x") for t, th in ph["threads"].items()})
        deliver = xs.most_common(1)[0][0]
    serve = next((t for t in ph["threads"] if tkey[t] == spec["serve"]), None)
    if serve is None:
        raise SystemExit(f"no thread keyed {spec['serve']} in the {phase} phase")
    t0 = ph["t0"] * 1e6
    sends = [(e, round(e["sent_us"] - t0)) for e in sent[phase] if ph["t0"] <= e["sent_us"] / 1e6 <= ph["t1"]]
    return sends, deliver, serve


def quiet_waits(busy, seed):
    """Waits µs from QUIET_DRAWS seeded instants to the next quiescent point (D2: the overlap a seam there costs)."""
    if not busy:
        return []
    rnd = random.Random(seed)
    starts = [a for a, _ in busy]
    return sorted(next_quiescent(busy, t, starts) - t for t in (rnd.randrange(0, busy[-1][1]) for _ in range(QUIET_DRAWS)))


def pct(sorted_vals, q):
    return sorted_vals[min(len(sorted_vals) - 1, int(q * len(sorted_vals)))] if sorted_vals else None


def unlisted(ph):
    """D11: the processes not listed — an empty command line in the phase's snapshots and no thread that runs in
    it, a zombie (`linux-proc-pid-cmdline`): {pid: comm}."""
    running = {t["pid"] for t in ph["threads"].values()}
    return {p: info["comm"] for p, info in ph["procs"].items() if not info.get("cmd", "").strip() and p not in running}


def kind_check(reads):
    """D12: under the entry's kind rule, repeats whose phase lists the same processes (by comm, D11's unlisted left
    out) list the same kinds. reads: an iterable of (rep, phase name, read_phase(...)). Returns the failures, each
    (phase, repeats, kinds seen in some of them but not all)."""
    groups = collections.defaultdict(list)
    for rep, name, ph in reads:
        gone = unlisted(ph)
        listed = [p for pid, p in ph["procs"].items() if pid not in gone]
        groups[(name, tuple(sorted(collections.Counter(p["comm"] for p in listed).items())))].append(
            (rep, collections.Counter(p["kind"] for p in listed)))
    bad = []
    for (name, _), members in groups.items():
        if len({tuple(sorted(k.items())) for _, k in members}) > 1:
            every = set.intersection(*(set(k) for _, k in members))
            some = set.union(*(set(k) for _, k in members)) - every
            bad.append((name, sorted(r for r, _ in members), sorted(some)))
    return bad


def serve_of(ph, tkey, spec):
    """The phase's input-serving thread (the entry's `serve` key), or None where the phase holds none."""
    return next((t for t in ph["threads"] if tkey[t] == spec.get("serve")), None) if spec.get("serve") else None


def phase_doc(ph, tkey, prank, edges, chains=None, sends=None, events=None, cycle=None, batch=False):
    """One phase's document. A batch job's run carries a sixth field (D29, decision 9): its block, µs from the end of
    the thread's previous run in the job — from the job's start for its first — to its `ready`."""
    th = ph["threads"]
    gone = unlisted(ph)
    pids = sorted((p for p in ph["procs"] if p not in gone), key=lambda p: prank.get(p, ("~", p)))
    pidx = {p: i for i, p in enumerate(pids)}
    tids = sorted(th, key=lambda t: tkey[t])
    tidx = {t: i for i, t in enumerate(tids)}
    threads = []
    for t in tids:
        runs = []
        prev_end = 0
        for s in th[t]["stretches"]:
            w = s["waker"]
            if isinstance(w, int):
                frm = tidx[w] if w in tidx and (tkey[w], tkey[t]) in edges else "interrupt"
            else:
                frm = w
            out = [[o, tidx[rt], rj] for o, rt, rj in s["sends"] if (tkey[t], tkey[rt]) in edges]
            runs.append([s["ready"], s["t_in"], s["cpu"], frm, out] + ([max(0, s["ready"] - prev_end)] if batch else []))
            prev_end = s["t_end"]
        threads.append({"tid": t, "key": list(tkey[t]), "proc": pidx[th[t]["pid"]], "runs": runs})
    doc = {"span_us": round((ph["t1"] - ph["t0"]) * 1e6),
           "procs": [{"pid": p, "kind": ph["procs"][p]["kind"], "rank": prank.get(p, (None, None))[1],
                      "comm": ph["procs"][p]["comm"]} for p in pids],
           "threads": threads, "busy": [list(b) for b in busy_stretches(ph)]}
    if batch:   # D31: the job's launched process's main thread, the thread its process ids and its focus name
        doc["batch"] = True
        doc["root"] = tidx[ph["root"]] if ph.get("root") in tidx else None
    if chains is not None:
        ks = []
        for (e, _st), c in zip(sends, chains):
            seed = c.get("seed")
            k = {"i": e.get("i"), "kind": e.get("kind", "key"), "sent": c["send"], "how": c["how"],
                 "wake": None, "seed": None, "served": None, "hops": []}
            if c["how"] != "no seed":
                k["seed"] = [tidx[c["deliver"]], seed]
                k["wake"] = th[c["deliver"]]["stretches"][seed]["ready"]
                if c.get("served"):
                    k["served"] = [tidx[c["served"][0]], c["served"][1]]
                k["hops"] = [[tidx[a], b, o, tidx[r], rj, ro, h] for a, b, o, r, rj, ro, h in c["hops"]]
            ks.append(k)
        doc["keystrokes"] = ks
    if cycle:   # D22: the reference thread's cycle starts, [thread index, [run index, …]]
        ref = next((t for t in tids if tkey[t] == tuple(cycle["key"])), None)
        if ref is None:
            raise SystemExit(f"no reference thread keyed {cycle['key']} in the phase")
        doc["cycles"] = [tidx[ref], cycle_runs(th[ref]["stretches"], cycle["rule"])]
    if events:   # a phase with none carries no list, so a stream with no injected event is as it was before D17
        doc["events"] = [{"kind": c["kind"], "seed": [tidx[c["seed"][0]], c["seed"][1]],
                          "served": [tidx[c["served"][0]], c["served"][1]] if c.get("served") else None,
                          **({"placed": c["placed"]} if c.get("placed") else {}),
                          "how": c["how"], "hops": [[tidx[a], b, o, tidx[r], rj, ro, h] for a, b, o, r, rj, ro, h in c["hops"]]}
                         for c in events]
    return doc


def _cache(job):
    """One landing read into the --work cache (a worker of --jobs)."""
    D, src, work = job
    read_landing(D, src, work)
    return D


def _pair_counts(got, _src):
    """Pass 1's counts of one repeat, phase by phase."""
    return [pairs.counts(ph, got["tkey"]) for ph in got["phases"].values()]


def _kind_views(i, got):
    """What D12's kind check reads of one repeat's phases: the processes and each thread's process."""
    return [(i, name, {"procs": ph["procs"], "threads": {t: {"pid": th["pid"]} for t, th in ph["threads"].items()}})
            for name, ph in got["phases"].items()]


def _kind_reads(lands, work):
    for i, _rep, _run, D, src in lands:
        yield from _kind_views(i, read_landing(D, src, work))


def _keystroke_paths(got, src, edges):
    """Pass 2's served paths of one repeat, over its phases typed into."""
    out = collections.Counter()
    for phase in TYPED:
        ci = chain_inputs(got, src, phase)
        if ci is not None:
            sends, deliver, serve = ci
            out.update(served_paths(keystroke_chains(got["phases"][phase], [s for _, s in sends], edges, got["tkey"], deliver, serve),
                                    got["tkey"]))
    return out


def _event_paths(got, src, edges):
    """Pass 2b's served event paths of one repeat, phase by phase."""
    return [served_paths(event_chains(ph, edges, got["tkey"], serve_of(ph, got["tkey"], src)), got["tkey"])
            for name, ph in got["phases"].items() if chain_inputs(got, src, name) is None]


def _stream(root, entry, D, src, work, i, rep, run, n_lands, edges, path, event_path):
    """Pass 3 for one repeat: (its file's bytes, its report, its thread keys). The read is let go before the file is
    encoded."""
    got = read_landing(D, src, work)
    tkey, prank = got["tkey"], got["prank"]
    phases, rrep = {}, {"run_id": run, "threads": {}, "odd": {}, "quiet_wait_ms": {}}
    typed = sum(chain_inputs(got, src, name) is not None for name in got["phases"])
    for name, ph in got["phases"].items():
        chains = sends = None
        ci = chain_inputs(got, src, name)
        if ci is not None:
            sends, deliver, serve = ci
            chains = keystroke_chains(ph, [s for _, s in sends], edges, tkey, deliver, serve, path=path)
            for c in chains:
                c["deliver"] = deliver
            of = rrep if typed == 1 else rrep.setdefault("typed", {}).setdefault(name, {})
            of["deliver"] = list(tkey[deliver])
            of["chains"] = dict(collections.Counter(c["how"] for c in chains))
            of["placed_at_depth"] = {",".join(map(str, k)): v for k, v in collections.Counter(
                tuple(c.get("placed", ())) for c in chains if c["how"] == "placed").items()}
        events = None if chains is not None else event_chains(ph, edges, tkey, serve_of(ph, tkey, src), event_path)
        if events is not None:
            rrep.setdefault("events", {})[name] = dict(collections.Counter(f"{c['kind']} {c['how']}" for c in events))
        doc = phase_doc(ph, tkey, prank, edges, chains, sends[:-1] if sends else None, events,
                        src.get("cycle") if name == "play" else None, batch=bool(src.get("batch")))
        if name == "op":   # each operation the driver completed: [trigger, done] µs from the read's start, its name
            t0 = ph["t0"] * 1e6
            doc["ops"] = [[round(o["trigger_us"] - t0), round(o["done_us"] - t0), o["op"]] for o in operations(D)
                          if o.get("rc") == 0 and o.get("done_us") and t0 <= o["trigger_us"]]
            rrep["ops"] = len(doc["ops"])
        phases[name] = doc
        rrep["threads"][name] = len(doc["threads"])
        rrep["odd"][name] = ph["odd"]
        rrep.setdefault("unlisted", {})[name] = sorted(set(unlisted(ph).values()))   # D11
        w = quiet_waits([tuple(b) for b in doc["busy"]], i)
        rrep["quiet_wait_ms"][name] = {"p50": pct(w, .5) / 1e3, "p99": pct(w, .99) / 1e3, "max": w[-1] / 1e3} if w else None
    got = ph = ci = chains = events = None   # the read let go before the file is encoded
    assets = src["assets"][src["release"]] if isinstance(src["assets"], dict) else src["assets"]
    doc = {
        "entry": entry, "source": src["source"], "release": src["release"], "assets": assets,
        "landing": os.path.relpath(D, os.path.join(root, src["release"])), "run_id": run, "repeat": i,
        "read_from_s": {k: v for k, v in src["phases"].items() if k in phases},
        "edges": {"rule": {"bin_us": pairs.BIN_US, "ratio": pairs.RATIO, "alpha": pairs.ALPHA},
                  "repeats": n_lands},
        "path": [list(k) for k in path] if path else None, "phases": phases,
        **({"event_path": [list(k) for k in event_path]} if event_path else {})}
    if rep != i:   # a pool of several sources: the landing's own repeat number beside the file's
        doc["source_repeat"] = rep
    keys = [tuple(t["key"]) for p in phases.values() for t in p["threads"]]
    return encode(doc), rrep, keys


def _cached(call):
    """One pass over one repeat, read from the --work cache (a worker of --jobs)."""
    pass_, (D, src, work), args = call
    return pass_(read_landing(D, src, work), src, *args)


def _pass(pass_, lands, work, args, jobs):
    """`pass_(got, src, *args)` for each repeat, in order; in `jobs` processes where the reads are cached. Each reads
    one repeat at a time, the read let go when it returns."""
    calls = [(pass_, (D, src, work), args) for _i, _rep, _run, D, src in lands]
    if jobs == 1 or not work:
        yield from map(_cached, calls)
        return
    import multiprocessing
    with multiprocessing.get_context("spawn").Pool(jobs, maxtasksperchild=1) as pool:
        yield from pool.imap(_cached, calls)


def _one_stream(call):
    return _stream(*call)


def _streams(calls, jobs):
    """Pass 3 for each repeat, in order, in `jobs` processes."""
    if jobs == 1:
        yield from map(_one_stream, calls)
        return
    import multiprocessing
    with multiprocessing.get_context("spawn").Pool(jobs, maxtasksperchild=1) as pool:
        yield from pool.imap(_one_stream, calls)


def build(root, entry, work, jobs=1):
    """Each pass reads one repeat at a time inside a function of its own, the read let go when it returns, so no
    process holds two reads at once."""
    spec = ENTRIES[entry]
    lands = landings(root, spec)
    if jobs > 1 and work:   # the landings read into the cache in parallel; the passes below read the cache
        import multiprocessing
        with multiprocessing.get_context("spawn").Pool(jobs, maxtasksperchild=1) as pool:
            for D in pool.imap_unordered(_cache, [(D, src, work) for _i, _rep, _run, D, src in lands]):
                print(f"  {os.path.basename(os.path.dirname(D))} cached", file=sys.stderr, flush=True)
    # pass 1: the pair counts, pooled over every repeat and phase (D5, D6)
    obs, exp = collections.Counter(), collections.Counter()
    for (i, _rep, _run, _D, _src), counts in zip(lands, _pass(_pair_counts, lands, work, (), jobs)):
        for o, e in counts:
            obs.update(o)
            exp.update(e)
        print(f"  r{i:02d} read", file=sys.stderr, flush=True)
    verdicts = {}
    for pair, n in obs.items():
        lam = exp.get(pair, 0.0)
        p = pairs.poisson_sf(n, lam)
        verdicts[pair] = {"observed": n, "expected": round(lam, 3), "ratio": round(n / lam, 3) if lam else None,
                          "p": p, "edge": n > pairs.RATIO * lam and p < pairs.ALPHA}
    edges = {k for k, v in verdicts.items() if v["edge"]}
    bad = kind_check(_kind_reads(lands, work))
    if bad:   # D12: a tree where the declared rule does not give one kind per role comes back to 인지오
        raise SystemExit(f"{entry}: the {spec['kind']} kind rule does not hold: " + "; ".join(
            f"{name} phase, repeats {reps}: {kinds} not in every one" for name, reps, kinds in bad))
    # pass 2: the keystroke path, over every repeat's served chains (D4)
    paths = collections.Counter()
    for served in _pass(_keystroke_paths, lands, work, (edges,), jobs):
        paths.update(served)
    path, share = common_path(paths)
    # pass 2b (D18): the event path, over every repeat's served event chains in the phases with no keystroke stream,
    # the launches' among them
    epaths = collections.Counter()
    for paths_of in _pass(_event_paths, lands, work, (edges,), jobs):
        for served in paths_of:
            epaths.update(served)
    for _i, got in launch_reads(root, spec, work):
        ph = got["phases"]["launch"]
        epaths.update(served_paths(event_chains(ph, edges, got["tkey"], serve_of(ph, got["tkey"], spec)), got["tkey"]))
    event_path, eshare = common_path(epaths)
    # pass 3: the chains with D4's placing, and the files
    docs, report = {}, {"entry": entry, "path": path, "path_share": round(share, 4), "event_path": event_path,
                        "event_path_share": round(eshare, 4), "repeats": {}}
    keysets = collections.Counter()
    streams = _streams([(root, entry, D, src, work, i, rep, run, len(lands), edges, path, event_path)
                        for i, rep, run, D, src in lands], jobs if work else 1)
    for (i, _rep, _run, _D, _src), (data, rrep, keys) in zip(lands, streams):
        keysets.update(keys)
        docs[f"threads-{entry}-r{i:02d}"] = data   # the file's bytes: one repeat's stream held at a time
        report["repeats"][f"r{i:02d}"] = rrep
    report["keys"] = {"distinct": len(keysets), "in_every_repeat": sum(1 for n in keysets.values() if n >= len(lands))}
    report["pairs"] = {"total": len(verdicts), "edges": len(edges),
                       "wakes": sum(v["observed"] for v in verdicts.values()),
                       "wakes_in_edges": sum(v["observed"] for v in verdicts.values() if v["edge"])}
    if spec.get("launch"):
        launch_docs(root, entry, spec, work, edges, set(keysets), docs, report, event_path)
    return docs, verdicts, report


def launch_reads(root, spec, work):
    """[(index, read_landing(...))] of the entry's pooled launch repeats, or none."""
    if not spec.get("launch"):
        return []
    lspec = {**spec["launch"], "kind": spec["kind"], "is_launch": True, "phases": {}}
    return [(i, read_landing(D, src, work)) for i, rep, run, D, src in landings(root, lspec)]


def launch_docs(root, entry, spec, work, edges, steady_keys, docs, report, event_path=None):
    """D13: each pooled launch repeat, `threads-<entry>-launch-r<NN>`, one phase `launch`, the D1 keys read over the
    launch's own CPU; the report says per repeat how many of its threads, and how much of its CPU, continue as a
    steady thread of the same key."""
    lspec = {**spec["launch"], "kind": spec["kind"], "is_launch": True, "phases": {}}
    lands = landings(root, lspec)
    reads = [(i, read_landing(D, src, work)) for i, rep, run, D, src in lands]
    bad = kind_check([(i, "launch", got["phases"]["launch"]) for i, got in reads])
    if bad:
        raise SystemExit(f"{entry}: the {spec['kind']} kind rule does not hold in the launch: {bad}")
    run_ids = {}
    stream = os.path.join(TOOLS, "..", "launch", f"launch-{entry}.json.gz")
    if os.path.exists(stream):   # the run ids the desktop pool recorded (meas/desktop/launch_fold_in.py)
        run_ids = {int(r["repeat"]): r["run_id"] for r in json.load(gzip.open(stream, "rt"))["repeats"]}
    report["launch"] = {}
    for (i, rep, run, D, src), (_i, got) in zip(lands, reads):
        ph, tkey, prank = got["phases"]["launch"], got["tkey"], got["prank"]
        events = event_chains(ph, edges, tkey, serve_of(ph, tkey, spec), event_path)
        doc = phase_doc(ph, tkey, prank, edges, events=events)
        cpu = {tuple(t["key"]): sum(r[2] for r in t["runs"]) for t in doc["threads"]}
        on = [k for k in cpu if k in steady_keys]
        report["launch"][f"r{i:02d}"] = {
            "threads": len(cpu), "continue": len(on),
            "cpu_continuing": round(sum(cpu[k] for k in on) / max(1, sum(cpu.values())), 4),
            "unlisted": sorted(set(unlisted(ph).values())),
            "events": dict(collections.Counter(f"{c['kind']} {c['how']}" for c in events))}
        docs[f"threads-{entry}-launch-r{i:02d}"] = encode({
            "entry": entry, "source": src["source"], "release": src["release"], "assets": src["assets"],
            "landing": os.path.relpath(D, os.path.join(root, src["release"])), "run_id": run_ids.get(rep, run),
            "repeat": i, "read_from_s": {"launch": 0.0}, "phases": {"launch": doc},
            **({"event_path": [list(k) for k in event_path]} if event_path else {})})


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("root")
    ap.add_argument("--entry", default="code-editor", choices=sorted(ENTRIES))
    ap.add_argument("--out", required=True)
    ap.add_argument("--work", default=None)
    ap.add_argument("--report", default=None)
    ap.add_argument("--check", action="store_true")
    ap.add_argument("--jobs", type=int, default=1, help="landings read into --work in parallel first")
    a = ap.parse_args()
    docs, verdicts, report = build(a.root, a.entry, a.work, a.jobs)
    differ = []
    os.makedirs(a.out, exist_ok=True)
    for name, data in sorted(docs.items()):   # build's docs: each file's bytes
        path = os.path.join(a.out, f"{name}.json.gz")
        same = os.path.exists(path) and open(path, "rb").read() == data
        r = report["launch" if "-launch-" in name else "repeats"][name.rsplit("-", 1)[1]]
        shown = f"continue {r['continue']} ({r['cpu_continuing']:.4f} of the CPU)" if "-launch-" in name \
            else f"chains {r.get('chains')}"
        print(f"{name}: threads {r['threads']}, {shown}, {len(data)} bytes{'' if same else ' (differs)'}")
        if a.check:
            if not same:
                differ.append(name)
        else:
            open(path, "wb").write(data)
    print(f"event path {report['event_path']} ({report['event_path_share']:.4f} of served event chains)")
    print(f"path {report['path']} ({report['path_share']:.4f} of served chains); pairs {report['pairs']}; "
          f"keys {report['keys']}")
    if a.report:
        os.makedirs(a.report, exist_ok=True)
        rows = [{"waker": list(k[0]), "wakee": list(k[1]), **v} for k, v in sorted(verdicts.items())]
        json.dump(rows, open(os.path.join(a.report, f"pairs-{a.entry}.json"), "w"), indent=1, sort_keys=True)
        json.dump(report, open(os.path.join(a.report, f"fold-in-{a.entry}.json"), "w"), indent=1, sort_keys=True)
    if a.check and differ:
        raise SystemExit(f"differ from the landings: {', '.join(differ)}")


if __name__ == "__main__":
    main()
