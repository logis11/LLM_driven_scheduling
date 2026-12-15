#!/usr/bin/env python3
"""report.py <landing> — the headroom probe's jobs read together, under the rules of
_dev/docs/plan/jioh/linux-headroom-probe.md. <landing> holds one directory per job, as `gh run download` leaves them.

A key with no Event Timing entry painted within 16 ms, the browser's threshold; it enters at 16 ms. A job is read
against its own `alone` and `default`; a verdict is the five jobs' common one, or `mixed`."""

import collections
import json
import pathlib
import statistics
import sys

from run import percentile

FLOOR_MS, FLOOR_SHARE, RECOVERED = 1.0, 0.01, 0.5   # the plan's: metrics.md's two floors, and half (design)
LOWERED = ("nice19", "idle", "weight30")


def keys(r):
    v = [16.0 if k["paint"] is None else k["paint"] for k in r["latencies_ms"]]
    return {"p50": percentile(v, 0.5), "p95": percentile(v, 0.95), "p99": percentile(v, 0.99),
            "over": sum(x > 100 for x in v) / len(v)}


def background_cpu(r, name):
    return sum(v for k, v in r["cpu"]["cpu_s"].items() if k.startswith(f"probe-{name}-"))


def verdict_a(c, suffix=""):
    alone, default = c["alone"], c["default" + suffix]
    gap = default["p95"] - alone["p95"]
    if gap < FLOOR_MS:
        return "none", []
    back = [n for n in LOWERED if n + suffix in c and default["p95"] - c[n + suffix]["p95"] >= RECOVERED * gap]
    return ("clear" if default["over"] - alone["over"] >= FLOOR_SHARE and back else "small"), back


def common(verdicts):
    names = {v for v, _ in verdicts}
    back = set.intersection(*(set(b) for _, b in verdicts))
    if len(names) > 1 or (names == {"clear"} and not back):
        return "mixed: " + ", ".join(v for v, _ in verdicts)
    return names.pop() + (f" (in every job: {', '.join(n for n in LOWERED if n in back)})" if back else "")


def main():
    jobs = collections.defaultdict(list)
    for f in sorted(pathlib.Path(sys.argv[1]).glob("*/result.json")):
        r = json.loads(f.read_text())
        r["cpu_model"] = json.loads((f.parent / "spec.json").read_text())["cpu_model"]
        jobs[r["situation"], r["cpus"]].append(r)
    for (situation, cpus), runs in sorted(jobs.items()):
        print(f"\n## {situation}, {cpus} CPU(s): {len(runs)} job(s)")
        for r in runs:
            print(f"  r{r['repeat']}: {r['cpu_model']}, {r['kernel']}")
        per = [{x["condition"]: x for x in r["results"]} for r in runs]
        med = lambda f, n: statistics.median(f(p[n]) for p in per)   # noqa: E731
        if situation == "A":
            bad = [(r["repeat"], x["condition"]) for r in runs for x in r["results"]
                   if not x["matched"] or x["background_ran_throughout"] is False]
            print("  keys lost, or the build ended early:", bad or "none")
            read = [{n: keys(x) for n, x in p.items()} for p in per]
            print("  condition | P50 | P95 | P99 | over 100 ms | build CPU s  (medians over the jobs; P95 and share: min-max)")
            for n in per[0]:
                v = {m: [c[n][m] for c in read] for m in ("p50", "p95", "p99", "over")}
                print(f"  {n} | {statistics.median(v['p50']):.0f} | {statistics.median(v['p95']):.0f} ({min(v['p95']):.0f}-{max(v['p95']):.0f})"
                      f" | {statistics.median(v['p99']):.0f} | {statistics.median(v['over']):.1%} ({min(v['over']):.1%}-{max(v['over']):.1%})"
                      f" | {med(lambda x: background_cpu(x, 'build'), n):.0f}")
            print("  verdict, -j8:", common([verdict_a(c) for c in read]))
            if "default-jn" in read[0]:
                print("  verdict, -jn:", common([verdict_a(c, "-jn") for c in read]))
        else:
            print("  build rc other than 0:", [(r["repeat"], x["condition"]) for r in runs for x in r["results"] if x["build_rc"]] or "none")
            print("  condition | build s (median; min-max) | encode CPU s")
            for n in per[0]:
                v = [p[n]["build_s"] for p in per]
                print(f"  {n} | {statistics.median(v):.1f} ({min(v):.1f}-{max(v):.1f}) | {med(lambda x: background_cpu(x, 'encode'), n):.1f}")
            ok = [n for n in LOWERED if all(p[n]["build_s"] < min(p["default"]["build_s"], p["both19"]["build_s"]) for p in per)]
            print("  faster than both default and both19 in every job:", ", ".join(ok) or "none")


if __name__ == "__main__":
    main()
