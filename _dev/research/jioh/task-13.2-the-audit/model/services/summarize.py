"""Ranges over the repeats of every out-*.json this folder's readers wrote, the numbers services.md quotes.

Usage: python3 -I summarize.py
"""

import glob
import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))


def rng(vals):
    vals = [v for v in vals if v is not None]
    return f"{min(vals)}-{max(vals)}" if vals else "n/a"


def batch(prefix):
    fs = sorted(glob.glob(os.path.join(HERE, f"out-{prefix}-r*.json")))
    ds = [json.load(open(f)) for f in fs]
    if not ds:
        return
    print(f"== {prefix}: {len(ds)} repeats ({', '.join(os.path.basename(f)[len(prefix) + 5:-5] for f in fs)})")
    g = lambda *ks: [_get(d, ks) for d in ds]
    print("  tree CPU s", rng(g("tree_cpu_s")), "| span s", rng(g("job_span_s")), "| CPU/span", rng(g("cpu_over_span")),
          "| threads with CPU", rng(g("threads_with_cpu")), "| processes", rng(g("processes_with_cpu")))
    print("  runnable at once: share of span k=0", rng(g("concurrency", "share_of_span", "0")),
          "k=1", rng(g("concurrency", "share_of_span", "1")), "k=2", rng(g("concurrency", "share_of_span", "2")))
    print("  busy with 2+", rng(g("concurrency", "share_of_busy_with_2plus")), "3+",
          rng(g("concurrency", "share_of_busy_with_3plus")), "mean when busy",
          rng(g("concurrency", "mean_runnable_when_busy")), "max", rng(g("concurrency", "max_runnable")))
    print("  CPU while another tree thread waits", rng(g("cpu_share_while_another_tree_thread_waits")))
    for k in ("per_thread_runs", "tree_level_runs"):
        print(f"  {k}: n", rng(g(k, "n")), "mean ms", rng(g(k, "mean_ms")), "p50 ms", rng(g(k, "p50_ms")),
              "max ms", rng(g(k, "max_ms")), "past slice", rng(g(k, "share_cpu_past_slice")),
              "in runs >= slice", rng(g(k, "share_cpu_in_runs_ge_slice")))
    print("  top thread shares", [[t["comm"], t["share"]] for t in ds[0]["top_threads"][:3]], "(first repeat)")
    print("  CPU by exec", ds[0]["cpu_by_exec_top"], "(first repeat)")


def _get(d, ks):
    for k in ks:
        if d is None:
            return None
        d = d.get(k)
    return d


def steam():
    ds = [json.load(open(f)) for f in sorted(glob.glob(os.path.join(HERE, "out-steam-r*.json")))]
    for d in ds:
        print("== steam", d["dir"], json.dumps(d))


def session():
    fs = sorted(glob.glob(os.path.join(HERE, "out-session-r*.json")))
    print(f"== session: {len(fs)} repeats")
    for f in fs:
        d = json.load(open(f))
        g = d["entries"]["gnome-shell"]["kept"]
        c = g["coupling"]
        rem = sorted(c["remaining_ms_same_instance"])
        line = [os.path.basename(f), "shell wakes", g["wakes"], "cpu ms", g["cpu_ms"], "busy s", g["busy_s"],
                "2+ runnable share", g["share_busy_with_2plus_runnable"], "behind another shell thread",
                c["behind_same_instance_other_thread"], "median remaining ms", rem[len(rem) // 2] if rem else None,
                "max", rem[-1] if rem else None, "runs >= 10 ms", g["runs_ge_slice"],
                "main->helper wakes", d["entries"]["gnome-shell"]["wakes_between_threads_of_entry"].get(
                    "gnome-shell/gnome-shell -> gnome-shell/JS Helper")]
        print(" ", *line)
        for e in ("pipewire", "systemd", "dbus-daemon"):
            for lab in ("kept", "all"):
                x = d["entries"][e][lab]
                print("    ", e, lab, "wakes", x["wakes"], "cpu ms", x["cpu_ms"], "threads waking", list(x["threads"]),
                      "behind another instance", x["coupling"]["behind_other_instance"],
                      x["coupling"]["remaining_ms_other_instance"], "2+", x["share_busy_with_2plus_runnable"],
                      "max run ms", max((v["max_run_ms"] for v in x["threads"].values()), default=None))


if __name__ == "__main__":
    for p in ("upgrade", "tracker", "dejadup"):
        batch(p)
    for f in sorted(glob.glob(os.path.join(HERE, "out-upgrade-probe*.json"))):
        print("== probe", os.path.basename(f), json.dumps(json.load(open(f))))
    steam()
    session()
