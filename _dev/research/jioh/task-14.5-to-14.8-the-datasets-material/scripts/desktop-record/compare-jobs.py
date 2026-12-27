#!/usr/bin/env python3
"""Spec decision 4 for the jobs: each job's subtree in the desktop record set
against its subtree in the measurement record (sub-task 14.6).

The measurement side is one repeat's taskstats record (`meas-procs.py`): every
process of the job's subtree that exited while the listener ran, each with its
main thread's nice and policy. The desktop side is the union over the job's
snapshots of the subtree under the same root name: a snapshot holds only the
processes alive at its instant, so a short-lived process the measurement holds
may be missing from it; a name the desktop holds and the measurement does not
is a difference.

Per job and per process name: the count of processes on each side by (nice,
policy). Usage: compare-jobs.py (from the research directory) > records/compare/jobs.txt
"""
import collections
import glob
import importlib.util
import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))
spec = importlib.util.spec_from_file_location("mp", os.path.join(HERE, "meas-procs.py"))
mp = importlib.util.module_from_spec(spec)
spec.loader.exec_module(mp)

M = "sources/meas-jobs/"
JOBS = [
    # title, measurement taskstats, its root comm, desktop snapshots, their root name
    ("kernel build, make -j8 (meas-ci:build:2026-09-18, repeat 4)",
     M + "x-meas-build-r4/taskstats.build-j8-warm.tsv", "make",
     ["records/job-build-terminal-a.json", "records/job-build-terminal-b.json"], "make"),
    ("MNIST training, python main.py --save-model (meas-ci:background:2026-10-03, run 37091275421)",
     M + "x-meas-background-mnist-r1-full-37091275421/taskstats.mnist-train.tsv", "python",
     ["records/job-mnist-terminal-a.json", "records/job-mnist-terminal-b.json"], "python"),
    ("7z a -mmt8 (meas-ci:background:2026-09-19, repeat 1, warm)",
     M + "x-meas-background-7z-r1-full/taskstats.7z-mmt8-warm.tsv", "7z",
     ["records/job-archive-terminal-a.json", "records/job-archive-terminal-b.json"], "7z"),
    ("HandBrakeCLI (meas-ci:background:2026-10-03b, run 37109133562)",
     M + "x-meas-background-handbrake-r1-full-37109133562/taskstats.handbrake-transcode.tsv", "HandBrakeCLI",
     ["records/job-transcode-terminal-a.json", "records/job-transcode-terminal-b.json"], "HandBrakeCLI"),
    ("Kdenlive's export, kdenlive_render (meas-ci:background:2026-10-03c, run 37124818629)",
     M + "x-meas-background-kdenlive-r1-full-37124818629/taskstats.kdenlive-export.tsv", "kdenlive_render",
     ["records/app-kdenlive-as-harness.json"], "kdenlive_render"),
    ("Tracker's index (meas-ci:background:2026-10-02b, run 37077892756)",
     M + "x-meas-background-tracker-r1-full-37077892756/taskstats.tracker-index.tsv", "tracker-miner-f",
     sorted(glob.glob("records/job-index-unit-poll/*.json")), "tracker-miner-f"),
    ("Deja Dup's backup (meas-ci:background:2026-10-04, run 37177612398)",
     M + "x-meas-background-dejadup-r1-full-37177612398/taskstats.dejadup-incremental.tsv", "deja-dup",
     ["records/job-backup-monitor-a.json", "records/job-backup-monitor-b.json"], "deja-dup"),
    ("the unattended upgrade (meas-ci:background:2026-10-01, run 36847549673)",
     M + "x-meas-background-upgrade-r1-full-36847549673/taskstats.upgrade-install.tsv", "apt.systemd.dai",
     sorted(glob.glob("records/job-upgrade-timer-unit/*.json")), "apt.systemd.dai"),
    ("DKMS after the kernel (meas-ci:background:2026-10-02, run 36984969195)",
     M + "x-meas-background-dkms-r1-full-36984969195/taskstats.dkms-install.tsv", "dkms",
     sorted(glob.glob("records/job-module-build-timer-unit/*.json")), "dkms"),
    # 14.8: the jobs named for how their run starts
    ("the upgrade the user types (run 52050554341, repeat 24), the desktop's in a terminal",
     M + "x-meas-background-typed-upgrade-r24-full/taskstats.typed-upgrade.tsv", "apt",
     sorted(glob.glob("records/job-typed-upgrade-terminal/*.json")), "apt"),
    ("the module build after the user's upgrade (run 52050554341, repeat 24), the desktop's after one typed in a terminal",
     M + "x-meas-background-typed-kernel-r24-full/taskstats.typed-kernel.tsv", "dkms",
     sorted(glob.glob("records/job-typed-upgrade-terminal/*.json")), "dkms"),
    ("the same, the desktop's after one typed in an editor's terminal",
     M + "x-meas-background-typed-kernel-r24-full/taskstats.typed-kernel.tsv", "dkms",
     sorted(glob.glob("records/job-typed-upgrade-editor/*.json")), "dkms"),
    ("apt-daily (run 52059906936, repeat 122)",
     M + "x-meas-background-apt-daily-r122-full/taskstats.apt-daily.tsv", "apt.systemd.dai",
     sorted(glob.glob("records/job-apt-daily-unit/*.json")), "apt.systemd.dai"),
    ("\"Back Up Now\" (run 52050554341, repeat 5); the window's own process, open after the job, has no row",
     M + "x-meas-background-backup-now-r5-full/taskstats.backup-now.tsv", "duplicity",
     sorted(glob.glob("records/job-backup-now-button/*.json")), "duplicity"),
    ("snapd's refresh (run 52051106251, repeat 10); snapd, running after the job, has no row, its children's",
     M + "x-meas-background-snap-refresh-r10-full/taskstats.snap-refresh.tsv", "apparmor_parser",
     sorted(glob.glob("records/job-snap-refresh-poll/[0-9]*.json")), "apparmor_parser"),
]


def meas(path, root):
    procs = mp.processes(mp.read(path))
    kids = collections.defaultdict(list)
    for p in procs.values():
        kids[p["ppid"]].append(p["tgid"])
    c = collections.Counter()

    def walk(t):
        p = procs[t]
        for x in p["threads"]:
            if x["pid"] == t:
                c[(p["name"], (x["nice"], mp.POL.get(x["sched"], x["sched"])))] += 1
        for k in kids[t]:
            walk(k)

    for p in procs.values():
        if p["name"] == root and procs.get(p["ppid"], {"name": None})["name"] != root:
            walk(p["tgid"])
    return c


def desk(files, root):
    c = collections.Counter()
    seen = set()
    for f in files:
        P = json.load(open(f))["processes"]
        by = {p["pid"]: p for p in P}
        kids = collections.defaultdict(list)
        for p in P:
            kids[p["ppid"]].append(p["pid"])

        def walk(pid):
            p = by[pid]
            if (pid, p["name"]) not in seen:
                seen.add((pid, p["name"]))
                c[(p["name"], (str(p["nice"]), p["policy"]))] += 1
            for k in kids[pid]:
                walk(k)

        for p in P:
            if p["name"] == root and by.get(p["ppid"], {}).get("name") != root:
                walk(p["pid"])
    return c


def main():
    for title, mpath, mroot, dfiles, droot in JOBS:
        m, d = meas(mpath, mroot), desk(dfiles, droot)
        print(f"== {title}; desktop: {len(dfiles)} snapshot(s)")
        only_desk = []
        for n in sorted({k[0] for k in m} | {k[0] for k in d}):
            mv = {f"{a}/{b}": v for (k, (a, b)), v in m.items() if k == n}
            dv = {f"{a}/{b}": v for (k, (a, b)), v in d.items() if k == n}
            if dv and not mv:
                only_desk.append(n)
            print(f"   {n:<18} meas {mv or '-'}   desktop {dv or '-'}")
        print(f"   names the desktop alone holds: {only_desk or 'none'}")
        print()


if __name__ == "__main__":
    main()
