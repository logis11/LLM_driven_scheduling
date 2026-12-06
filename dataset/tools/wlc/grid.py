"""Coverage-grid generator (task-2.4 spec §2; Phase 7 spec, decisions 1, 11).

Counts segments per driver-table cell — mode × background_wanted, the 32
rows of the driver table — across the five familiarity-tier columns, over
all core timelines. A segment's tier comes from its `familiarity:`
annotation when present; otherwise it defaults to the highest (most opaque)
tier among the names of the tasks alive in it. Segments whose mode is not
on the recognizer's menu (`ambiguous`) are reported outside the grid.
A segment annotated `pre_committed_miss: true` (recognition-vocabulary §1)
counts in its cell like any other and is marked, so the table shows which
cells are instanced but recognition-limited.

An empty cell is a coverage error (`coverage_errors`). The generated
artifact is committed and re-derived in CI — the paper's dataset-design
table cannot drift from the files. The empty-cell check is reported by
`derive.py` on every run and made fatal by its `--require-coverage` flag,
which the Makefile's `check` target adopts once the coreset is meant to
satisfy it (Phase 7, 7.3).
"""

import json
import pathlib

import yaml

from .units import parse_us

# The recognizer's closed menu, in recognition-vocabulary §1 order.
MODES = ("browsing", "office", "mail", "dev", "photo", "meeting", "gaming",
         "media", "video-edit", "compile", "ml-train", "render", "transcode",
         "indexing", "backup", "idle")
TIERS = ("t1", "t2", "t3", "t4", "t5")
MISS_KEY = "pre_committed_miss"

# Default name→tier lookup (C5 ladder, building-plan §3). Tiers 4–5 exist
# only via explicit annotation or invented names listed here by authoring.
# A name no timeline binds tags no segment; such names stay so that a tier-5
# draw avoids a real program's name (9.20 decision 7: a draw equal to a known
# name is redrawn, gen/cells.py `known_names`).
NAME_TIERS = {
    1: {"firefox", "blender", "chrome", "code", "make", "steam", "discord",
        "thunderbird", "thunderbird-bin", "spotify", "gimp", "kdenlive", "ffmpeg", "mpv",
        "python3", "rsync", "tar", "xz", "7z", "borg", "rclone", "zoom",
        "slack", "vlc", "game.exe", "transmission-daemon", "clamscan",
        "evince", "darktable", "ollama", "unattended-upgr",   # unattended-upgr: 9.10 D43
        "python",   # python: the training run's comm, python3's program and tier (9.10 D27, D84)
        "kdenlive_render",   # kdenlive_render: the export's comm, a new program at tier 1 (9.10 D106, D107)
        "deja-dup",   # deja-dup: the scheduled backup's comm, a new program at tier 1 (9.10 D120, D121)
        # 13.3 D42 (decision 24, 9.10 D27's rule): the replayed applications' processes the correction makes visible.
        # The same program's other processes, at its tier: Thunderbird's, Chrome's, GIMP's, Déjà Dup's
        "RDD Process", "WebExtensions", "crashhelper", "crashreporter", "Chroot Helper", "gfxtest",
        "thunderbird.lau", "dconf worker", "chrome_crashpad", "script-fu", "deja-dup-monito",
        # new programs whose names say what they are: SteamCMD, the common tools a launch script or a job runs,
        # GnuPG, snapd's own command
        "steamcmd", "sh", "bash", "sed", "grep", "awk", "cat", "cut", "head", "tail", "tr", "true", "which",
        "ls", "ln", "rm", "rmdir", "mkdir", "readlink", "realpath", "dirname", "basename", "uname", "id",
        "date", "chmod", "getent", "getopt", "lsof", "lspci", "ldd", "ldconfig.real", "ld-linux.so.2",
        "lsb_release", "xdg-user-dir", "xdg-user-dirs-u", "gpg", "gpg-agent", "gpgconf", "gpgsm", "snap"},
    2: {"soffice.bin", "gamescope", "wineserver", "steamwebhelper",
        "HandBrakeCLI", "freshclam", "gnome-shell", "Xorg", "pipewire",
        "systemd", "dbus-daemon", "element-desktop", "Troy.exe",
        # 13.3 D42: LibreOffice's other processes at soffice.bin's tier; `steamwebhelper.sh` cut to the comm limit
        "oosplash", "soffice", "osl_executeProc", "steamwebhelper."},
    3: {"tracker-miner-f", "cc1", "baloo_file", "updatedb", "ld", "cc1plus",
        "dkms", "Task worker thr", "dxvk-cs", "dxvk-submit", "winepulse_mainl",
        "winepulse_timer", "FAudio_AudioCli",
        # 13.3 D42: the Steam Runtime's container internals; the render's and the backup's opaque names of their own
        # trees, `melt-7` and `duplicity` (9.20 decision 6); snapd's internals
        "pv-adverb", "pv-locale-gen", "pv-try-setlocal", "srt-bwrap", "srt-logger", "steam-runtime-l",
        "steam-runtime-c", "steam-runtime-i", "steamsysinfo", "gldriverquery", "vulkandriverque",
        "i386-linux-gnu-", "x86_64-linux-gn", "run.sh", "setup.sh", "duplicity", "melt-7",
        "snap-confine", "snap-seccomp", "snap-update-ns", "snapctl", "desktop-launch", "gpu-2404-wrappe"},
}
_TIER_BY_NAME = {name: tier for tier, names in NAME_TIERS.items()
                 for name in names}

# Names a compile-time constructor emits beside the bound task's own name
# (recognizer-visible like a spawned child): the chain constructor adds a
# `wineserver` member to every game-task-chain (archetypes.yaml).
CONSTRUCTOR_NAMES = {"game-task-chain": ("wineserver",)}


class GridError(Exception):
    """A segment the grid cannot place: a menu mode without the attribute,
    or a mode neither on the menu nor `ambiguous`."""


def cell_name(mode, wanted):
    return f"{mode}/{str(wanted).lower()}"


def shown_in(processes):
    """[(name, t_from, t_to or None)] of a compiled file's listed processes (13.3 D41): an entry over its pinned
    times, a child over its parent's."""
    by_id = {p["id"]: p for p in processes}
    out = []
    for p in processes:
        host = by_id[p["parent"]] if "parent" in p else p
        out.append((p["name"], host["t_arrive"], host.get("t_depart")))
    return out


def shown_tiers(canonical):
    """Per ground-truth segment of a compiled file, the tier of the most opaque replayed process name present in it
    (13.3 decision 24, D42); None where the segment carries its own `familiarity` or none is present."""
    shown = shown_in(canonical.get("processes") or [])
    out = []
    for seg in canonical["ground_truth"]:
        tiers = [_TIER_BY_NAME.get(n, 5) for n, a, b in shown
                 if a < seg["t_end"] and (b is None or b > seg["t_start"])]
        out.append(None if "familiarity" in seg or not tiers else max(tiers))
    return out


_DRAWN = {}


def drawn_processes(path, library):
    """`shown_in`'s form for a timeline's replayed tasks, from their seeded draws, named and timed as the compile
    lists them (13.3 D41, D42) — the processes a recognizer is shown, without compiling the threads."""
    from . import threads
    from .compiler import listed_process, named_processes, replay_spec
    from .timeline import Timeline
    path = pathlib.Path(path)
    key = (str(path.resolve()), path.read_bytes())
    if key not in _DRAWN:
        timeline = Timeline(path, library)
        listed = []
        for task in timeline.tasks:
            spec = replay_spec(library, task)
            if spec is None:
                continue
            iids = [task["id"]] if task["count"] == 1 else [f"{task['id']}.{n}" for n in range(1, task["count"] + 1)]
            for iid in iids:
                processes, focus = threads.instance_processes(timeline, task, iid, spec[0], spec[1])
                listed += [listed_process(p, "normal", task) for p in named_processes(processes, focus, task)]
        _DRAWN[key] = shown_in(listed)
    return _DRAWN[key]


def segment_tier(segment, tasks, shown=()):
    """The segment's `familiarity` annotation, or the most opaque tier among the names present: the tasks alive in
    it, an orchestrator's bound child, a constructor's and a chain's member names, and — 13.3 decision 24 (D42) —
    `shown`, the replayed applications' processes, `(name, t_from, t_to or None)`, alive in it."""
    if "familiarity" in segment:
        return segment["familiarity"]
    t_start, t_end = parse_us(segment["from"]), parse_us(segment["to"])
    tiers = [_TIER_BY_NAME.get(name, 5) for name, a, b in shown if a < t_end and (b is None or b > t_start)]
    for task in tasks:
        arrive = parse_us(task["arrive"])
        depart = parse_us(task["depart"]) if "depart" in task else None
        if arrive < t_end and (depart is None or depart > t_start):
            tiers.append(_TIER_BY_NAME.get(task["name"], 5))
            # an orchestrator's spawned children are recognizer-visible
            # processes too (e.g. make's cc1) — count their bound name
            child = (task.get("bind") or {}).get("child_name")
            if child:
                tiers.append(_TIER_BY_NAME.get(child, 5))
            for name in CONSTRUCTOR_NAMES.get(task.get("archetype"), ()):
                tiers.append(_TIER_BY_NAME.get(name, 5))
            for name in (task.get("bind") or {}).get("member_names", ()):   # 9.10 D26: bound member names
                tiers.append(_TIER_BY_NAME.get(name, 5))
    return max(tiers, default=1)


def _new_cell(mode, wanted):
    return {"mode": mode, "background_wanted": wanted,
            "tiers": {t: 0 for t in TIERS}, "segments": 0, MISS_KEY: 0}


def build_grid(timelines_dir, library=None):
    """The core set's grid. With `library`, each segment's tier counts the names its replayed tasks' processes show
    (`drawn_processes`, 13.3 D42); without, the timeline's names alone."""
    cells = {(m, w): _new_cell(m, w) for m in MODES for w in (True, False)}
    outside, files, total = [], {}, 0
    for path in sorted(pathlib.Path(timelines_dir).glob(
            "**/*.timeline.yaml")):
        data = yaml.safe_load(path.read_text())
        wid = data["meta"]["id"]
        rows = []
        shown = drawn_processes(path, library) if library is not None else ()
        for index, segment in enumerate(data["segments"]):
            total += 1
            mode = segment["mode"]
            attributes = segment.get("attributes") or {}
            tier = segment_tier(segment, data["tasks"], shown)
            row = {"mode": mode, "tier": tier,
                   "scenario": segment.get("scenario", [])}
            if mode == "ambiguous":
                outside.append({"file": wid, "segment": index, "mode": mode,
                                "tier": tier})
            elif mode not in MODES:
                raise GridError(f"{wid} segment {index}: mode {mode!r} is "
                                "neither on the menu nor 'ambiguous'")
            else:
                if "background_wanted" not in attributes:
                    raise GridError(f"{wid} segment {index}: a menu-mode "
                                    "segment needs background_wanted")
                wanted = bool(attributes["background_wanted"])
                miss = bool(attributes.get(MISS_KEY, False))
                cell = cells[(mode, wanted)]
                cell["tiers"][f"t{tier}"] += 1
                cell["segments"] += 1
                cell[MISS_KEY] += miss
                row["background_wanted"] = wanted
                if miss:
                    row[MISS_KEY] = True
            rows.append(row)
        files[wid] = rows
    cell_list = list(cells.values())
    empty = sorted(cell_name(c["mode"], c["background_wanted"])
                   for c in cell_list if c["segments"] == 0)
    return {"segments_total": total, "cells": cell_list,
            "empty_cells": empty, "outside": outside, "per_file": files}


def coverage_errors(coverage):
    """The all-cells requirement (Phase 7 spec, decision 11): one error
    naming every empty cell, or none."""
    empty = coverage["empty_cells"]
    if not empty:
        return []
    return [f"coverage: {len(empty)} empty driver-table cell(s) — "
            + ", ".join(empty)]


def render(coverage):
    lines = [f"{'cell':<18}" + "".join(f"{t:>4}" for t in TIERS)
             + f"{'segs':>6}{'miss':>6}"]
    for cell in coverage["cells"]:
        name = cell_name(cell["mode"], cell["background_wanted"])
        if cell["segments"]:
            counts = "".join(f"{cell['tiers'][t]:>4}" for t in TIERS)
            lines.append(f"{name:<18}{counts}{cell['segments']:>6}"
                         f"{cell[MISS_KEY]:>6}")
        else:
            lines.append(f"{name:<18}" + f"{'-':>4}" * len(TIERS)
                         + f"{0:>6}{0:>6}   (empty)")
    for entry in coverage["outside"]:
        lines.append(f"outside the grid: {entry['mode']} ×1 "
                     f"({entry['file']}, tier {entry['tier']})")
    on_grid = sum(c["segments"] for c in coverage["cells"])
    lines.append(f"total segments: {coverage['segments_total']} "
                 f"({on_grid} on the grid, {len(coverage['outside'])} outside)")
    empty = coverage["empty_cells"]
    lines.append(f"empty cells: {len(empty)}"
                 + (" — " + ", ".join(empty) if empty else ""))
    return "\n".join(lines)


def write(timelines_dir, out_path, check=False, library=None):
    try:
        coverage = build_grid(timelines_dir, library)
    except GridError as error:
        return [str(error)]
    content = (json.dumps(coverage, indent=2, sort_keys=True) + "\n").encode()
    out_path = pathlib.Path(out_path)
    if check:
        if not out_path.exists() or out_path.read_bytes() != content:
            return ["coverage-grid.json differs from the timelines "
                    "(grid drift)"]
        return []
    out_path.write_bytes(content)
    return []
