#!/usr/bin/env python3
"""Write the batch-loop tables of the compile and background entries from their pooled records.

batch_fold_in.py [--check]

`cpu-batch` (its `python3` program from 9.10's MNIST campaign, the run between voluntary blocks and the block per run from 11.3's re-measurement of it, its `kdenlive_render` program from 9.10's Kdenlive export campaign), `compiler-child` and `build-orchestrator` (9.6), `file-archiver`
(9.7), `package-upgrade` (9.10), `module-build-orchestrator` and `module-compiler-child` (9.10), `file-indexer`, `video-transcoder` and `incremental-backup` (9.10) carry the quantile tables, each one pooled table of the campaign's record: a program's runs between voluntary
blocks and the block after each run (9.6 D21, D22, D25; 9.7 D29), the object job's per-(role, step) CPU (9.6 D19,
D20), make's dispatch run. Each is written in the library's table form (distribution.yaml_table: the ten quantiles,
the extremes, the interval means), keeping the param's own sampling and source tag; `module-build-orchestrator`'s
`tail_work`, the tail's mean CPU over the landings, as its constant; nothing else in the entries is touched. --check exits 1 if dataset/archetypes.yaml differs from what the records give.
"""

import json
import os
import re
import statistics
import sys

TOOLS = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if TOOLS not in sys.path:
    sys.path.insert(0, TOOLS)
from meas.distribution import yaml_table  # noqa: E402
from meas.background import modbuild  # noqa: E402

RESEARCH = os.path.join("_dev", "research", "jioh")
POOLS = {"build": os.path.join(RESEARCH, "task-9.6-compile", "campaign", "results", "pooled.json"),
         "7z": os.path.join(RESEARCH, "task-9.7-background-io", "campaign", "results", "7z-pooled.json"),
         "upgrade": os.path.join(RESEARCH, "task-9.10-scenarios-timelines", "campaign", "upgrade", "results", "pooled.json"),
         "dkms": os.path.join(RESEARCH, "task-9.10-scenarios-timelines", "campaign", "dkms", "results", "pooled.json"),
         "tracker": os.path.join(RESEARCH, "task-9.10-scenarios-timelines", "campaign", "tracker", "results", "pooled.json"),
         # 11.3: the training run's two exception-carried values re-measured at 107 fresh repeats (meas-ci:background:2026-11-20)
         "mnist": os.path.join(RESEARCH, "task-11.3-the-re-measurement", "campaign", "results", "pooled.json"),
         "handbrake": os.path.join(RESEARCH, "task-9.10-scenarios-timelines", "campaign", "handbrake", "results", "pooled.json"),
         "kdenlive": os.path.join(RESEARCH, "task-9.10-scenarios-timelines", "campaign", "kdenlive", "results", "pooled.json"),
         "dejadup": os.path.join(RESEARCH, "task-9.10-scenarios-timelines", "campaign", "dejadup", "results", "pooled.json"),
         # 14.8: the jobs named for how their run starts (meas-ci:background:2026-12-27)
         **{a: os.path.join(RESEARCH, "task-14.5-to-14.8-the-datasets-material", "campaign", a, "results", "pooled.json")
            for a in ("typed-upgrade", "typed-kernel", "backup-now", "apt-daily", "snap-refresh")}}

# (archetype, param) -> (record, path to the pooled table)
# 9.6's cpu-batch programs have all left: tracker for file-indexer (9.10 D70), handbrakecli for video-transcoder (9.10 D97),
# ffmpeg for kdenlive_render (9.10 D105), clamscan bound nowhere since the unattended upgrade replaced it (9.10 D3, D45)
TABLES = {}
for _role, _steps in (("sh", 4), ("gcc", 3), ("cc1", 1), ("as", 1), ("fixdep", 1), ("rm", 1)):
    for _n in range(1, _steps + 1):
        TABLES[("compiler-child", f"{_role}_step_{_n}")] = (
            "build", ("phases", "build-j8-warm", "object_members", "step_cpu_us", f"{_role} {_n}/{_steps}"))
# 9.10 D85: `python3` re-measured as PyTorch's basic MNIST example; its two tables from 11.3's re-measurement's record
TABLES[("cpu-batch", "python3_run")] = ("mnist", ("runs", "mnist", "phases", "mnist-train", "all", "batch_run_us"))
TABLES[("cpu-batch", "python3_block")] = ("mnist", ("runs", "mnist", "phases", "mnist-train", "all", "batch_block_us"))
# 9.10 D105, D106: `kdenlive_render`, Kdenlive's export of the video-editor project, from the export campaign's record
TABLES[("cpu-batch", "kdenlive_render_run")] = ("kdenlive", ("runs", "kdenlive", "phases", "kdenlive-export", "all", "batch_run_us"))
TABLES[("cpu-batch", "kdenlive_render_block")] = ("kdenlive", ("runs", "kdenlive", "phases", "kdenlive-export", "all", "batch_block_us"))
TABLES[("build-orchestrator", "dispatch_overhead")] = ("build", ("phases", "build-j8-warm", "dispatch", "per_dispatch_us"))
for _aid, _app, _phase in (("file-archiver", "7z", "7z-mmt8-warm"),
                           ("package-upgrade", "upgrade", "upgrade-install"),
                           ("file-indexer", "tracker", "tracker-index"), ("video-transcoder", "handbrake", "handbrake-transcode"),
                           ("incremental-backup", "dejadup", "dejadup-incremental")):   # 9.10 D119: file-backup retired
    TABLES[(_aid, f"{_app}_run")] = (_app, ("runs", _app, "phases", _phase, "all", "batch_run_us"))
    TABLES[(_aid, f"{_app}_block")] = (_app, ("runs", _app, "phases", _phase, "all", "batch_block_us"))

# 9.10 D52–D54: the module build's per-(kind, member, step) CPU, make's dispatch run and the serial tail's batch loop
_MB = ("runs", "dkms", "phases", "dkms-install", "module_build")
_MB_TYPED = ("runs", "typed-kernel", "phases", "typed-kernel", "module_build")   # 14.8: the build after the user's upgrade
for _suffix, _rec, _path in (("", "dkms", _MB), ("-typed", "typed-kernel", _MB_TYPED)):
    for _kind, _tree in modbuild.TREES.items():
        for _mid, _role, _n in modbuild.members(_tree):
            for _i in range(1, _n + 1):
                TABLES[(f"module-compiler-child{_suffix}", f"{_kind.replace('-', '_')}_{_mid}_step_{_i}")] = (
                    _rec, _path + ("steps", f"{_kind} {_mid} {_i}/{_n}"))
    TABLES[(f"module-build-orchestrator{_suffix}", "dispatch_overhead")] = (_rec, _path + ("dispatch_us",))
    TABLES[(f"module-build-orchestrator{_suffix}", "tail_run")] = (_rec, _path + ("tail_run_us",))
    TABLES[(f"module-build-orchestrator{_suffix}", "tail_block")] = (_rec, _path + ("tail_block_us",))
# 14.8: the upgrade the user types, the daily package-list update, the button's backup and the snap refresh
for _aid, _app in (("package-upgrade-typed", "typed-upgrade"), ("package-lists-update", "apt-daily"),
                   ("incremental-backup-button", "backup-now"), ("snap-refresh", "snap-refresh")):
    for _t in ("run", "block"):
        TABLES[(_aid, f"{_app.replace('-', '_')}_{_t}")] = (_app, ("runs", _app, "phases", _app, "all", f"batch_{_t}_us"))
# the tail's CPU budget (D54): the mean over the landings of the tail's CPU, every comm's summed, in µs
CONSTANTS = {("module-build-orchestrator", "tail_work"): ("dkms", _MB + ("tail_cpu_by_comm_ms",)),
             ("module-build-orchestrator-typed", "tail_work"): ("typed-kernel", _MB_TYPED + ("tail_cpu_by_comm_ms",))}


def tail_work_us(by_landing):
    return round(statistics.fmean(sum(ms.values()) for ms in by_landing.values()) * 1000)


CONSTANT_LINE = re.compile(r'^(\s*)\{dist: constant, value_us: [0-9.]+, sampling: (\S+), source: "([^"]+)"\}\s*$')

PARAM_LINE = re.compile(r'^(\s*)\{dist: quantiles, .*sampling: (\S+), source: "([^"]+)"\}\s*$')


def load_pools(repo_root):
    return {name: json.load(open(os.path.join(str(repo_root), path))) for name, path in POOLS.items()}


def rewrite(text, pools):
    lines = text.split("\n")
    archetype, written = None, set()
    for i, line in enumerate(lines):
        m = re.match(r"^  ([a-z0-9-]+):(?:\s+&[A-Za-z0-9_-]+)?\s*$", line)   # an entry, anchored or not (9.13 D4)
        if m:
            archetype = m.group(1)
            continue
        m = re.match(r"^\s+([a-z0-9_]+):\s*$", line)
        if m and (archetype, m.group(1)) in CONSTANTS:
            record, path = CONSTANTS[(archetype, m.group(1))]
            node = pools[record]
            for key in path:
                node = node[key]
            cm = CONSTANT_LINE.match(lines[i + 1])
            if not cm:
                raise SystemExit(f"{archetype}.{m.group(1)}: the line after the param is not a one-line constant")
            lines[i + 1] = (f'{cm.group(1)}{{dist: constant, value_us: {tail_work_us(node)}, sampling: {cm.group(2)}, '
                            f'source: "{cm.group(3)}"}}')
            written.add((archetype, m.group(1)))
            continue
        if not m or (archetype, m.group(1)) not in TABLES:
            continue
        record, path = TABLES[(archetype, m.group(1))]
        node = pools[record]
        for key in path:
            node = node[key]
        pm = PARAM_LINE.match(lines[i + 1])
        if not pm:
            raise SystemExit(f"{archetype}.{m.group(1)}: the line after the param is not a one-line quantiles table")
        lines[i + 1] = pm.group(1) + yaml_table(node["table"], pm.group(3), scale=1.0, sampling=pm.group(2))
        written.add((archetype, m.group(1)))
    missing = sorted((set(TABLES) | set(CONSTANTS)) - written)
    if missing:   # a table the library no longer holds is a failure, not a table skipped
        raise SystemExit(f"not in the library: {', '.join(f'{a}.{p}' for a, p in missing)}")
    return "\n".join(lines)


def main():
    repo = os.path.dirname(os.path.dirname(TOOLS))
    path = os.path.join(repo, "dataset", "archetypes.yaml")
    text = open(path).read()
    new = rewrite(text, load_pools(repo))
    if "--check" in sys.argv[1:]:
        sys.exit(0 if new == text else 1)
    open(path, "w").write(new)
    print(f"{path}: {len(TABLES)} batch tables and {len(CONSTANTS)} constant written")


if __name__ == "__main__":
    main()
