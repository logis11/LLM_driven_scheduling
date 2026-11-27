#!/usr/bin/env python3
"""The blind reading of the second RQ0 gate run (12.7 spec, decisions 6 and 8): what is read of the finished run
before its report is opened. It reads `guards.csv`, `guards-manifest.json`, each run's schedule and its trace; never
`report.json`, `report.md`, `scores.csv`, `aggregates.csv`, the grades, the runner's verdict line or its exit code.
The first run's reading (`_dev/research/jioh/task-10.5-the-rq0-run/blind_reading.py`) carried, its wait check
replaced by every wait at or over 15 s with its start, end and the configurations in force (12.6's `band.py` and
`read_smoke.py`).

    python3 _dev/research/jioh/task-12.7-the-second-rq0-gate-run/blind_reading.py
        [--experiment-dir runs/rq0-second-gate] [--spec harness/experiments/rq0-second-gate.yaml] [--workers 6]

A run the criterion reads: on a judging file, the primary boot default's `fixed` run, the `oracle` run and every
`random` seed, under the pinned driver table. On those runs a finding is:

- a failed guard no exemption of the spec covers;
- a wait at or over 15 s, any of `wait_check.py`'s four kinds (`ready_done`, `ready_open`, `preempt_done`,
  `preempt_open`).

On a judging file's other runs, under a boot default the spec's `longest_wait` line does not leave out, a
`ready_done` wait past the line's `reopen_us` (its reopen condition) is a finding too.

The outcome (decision 8):

- **clear** — no finding;
- **answered** — every finding a `ready_done` wait of 15 s to 30 s, each listed with its file, run, task,
  configuration and seconds; settled by 인경민's answer of 2026-11-27, no net
  (`docs/memos/2026-11-27-the-compile-wait-and-the-starvation-net.md`), read by kind, not by file or configuration;
- **not clear** — any other finding: a wait in that band of another kind (goes to 인경민 anew), a wait over 30 s or
  a non-exempt failed guard (each with the 12.6 spec's decision 7 placement where it is a wait: whether the file's
  `fixed` run fails the same reading, and the configurations in force through it).

Every failed guard row and every wait at or over 15 s outside those findings is counted and listed for the record.
Writes into the record folder (`run/` beside this file) `blind-reading.json`, `blind-reading.md` and `waits.csv`
(every run's longest wait of each kind); exits 0 on clear or answered, 1 on not clear."""
import argparse
import collections
import concurrent.futures
import csv
import json
import pathlib
import sys
import time

HERE = pathlib.Path(__file__).resolve().parent
REPO = HERE.parents[3]
SMOKE = REPO / "_dev/research/jioh/task-12.6-the-pre-run-smoke-and-the-cost-response"
sys.path.insert(0, str(SMOKE))
sys.path.insert(0, str(REPO / "harness" / "tools"))
import band as bandmod  # noqa: E402
from read_smoke import applied, in_force  # noqa: E402
from harness import evaluator, manifests  # noqa: E402

BAND_US, NET_US = 15_000_000, 30_000_000
KINDS = ("ready_done", "ready_open", "preempt_done", "preempt_open")
IDENTITY = ("workload_id", "condition", "table", "seed", "boot_default", "telemetry")


def run_name(r):
    return (f"{r['workload_id']}/{r['condition']}" + (f"-{r['seed']}" if r["seed"] else "")
            + (f"+{r['boot_default']}" if r["boot_default"] else "")
            + (f"@{r['table'].partition('@')[2]}" if "@" in r["table"] else "") + f"~{r['telemetry']}")


def read_run(entry):
    waits, longest = bandmod.read(entry["trace"], entry["workload"], BAND_US)
    rows = []
    if waits:
        timeline = applied(entry["trace"], json.loads(pathlib.Path(entry["schedule"]).read_text()))
        rows = [{"length_us": w[0], "kind": w[1], "task": w[2], "start_us": w[3], "end_us": w[4],
                 "in_force": in_force(timeline, w[3], w[4])} for w in waits]
    return {**{k: entry[k] for k in IDENTITY}, "longest": longest, "waits": rows}


def configuration(w):
    """The configuration in force through the whole wait, or every one in force during it with its seconds."""
    held = sorted(w["in_force"].items(), key=lambda x: -x[1])
    if len(held) == 1:
        return held[0][0]
    return ", ".join(f"{p} {us / 1e6:.1f} s" for p, us in held)


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--experiment-dir", default="runs/rq0-second-gate")
    ap.add_argument("--spec", default="harness/experiments/rq0-second-gate.yaml")
    ap.add_argument("--record", default=str(HERE / "run"))
    ap.add_argument("--workers", type=int, default=6)
    args = ap.parse_args()
    exp, record = (REPO / args.experiment_dir).resolve(), (REPO / args.record).resolve()
    record.mkdir(parents=True, exist_ok=True)
    spec, _paths, _axes = manifests.expand(evaluator.load_spec(REPO / args.spec), REPO)
    spec.setdefault("guard_exemptions", [])
    judging = set(spec["files"]["judging"])
    line = next((l for l in spec.get("reporting_lines") or [] if l["type"] == "longest_wait"), None)
    reopen_us = int(line["reopen_us"]) if line else None
    left_out = set(line.get("reopen_excluded_boot_defaults", [])) if line else set()

    def criterion_run(r):
        return r["workload_id"] in judging and r["boot_default"] == "" and "@" not in r["table"]

    def reopen_run(r):
        return (reopen_us is not None and r["workload_id"] in judging and not criterion_run(r)
                and r["boot_default"] not in left_out)

    # the guard table
    t0 = time.time()
    criterion_table = collections.defaultdict(collections.Counter)
    guard_findings, other_failed, criterion_runs = [], [], set()
    with open(exp / "guards.csv", newline="") as f:
        for r in csv.DictReader(f):
            on_criterion = criterion_run(r)
            if on_criterion:
                criterion_runs.add(run_name(r))
                criterion_table[(r["condition"], r["guard"])][r["result"]] += 1
            if r["result"] != "fail":
                continue
            reason = evaluator._exempt(spec, r)
            row = {"run": run_name(r), "workload_id": r["workload_id"], "guard": r["guard"], "value": r["value"],
                   "threshold": r["threshold"], "reason": r["reason"], "exempt": reason is not None}
            if on_criterion and reason is None:
                guard_findings.append(row)
            else:
                other_failed.append({**row, "criterion_run": on_criterion, "judging": r["workload_id"] in judging})

    # every wait at or over 15 s, on every trace
    runs = json.loads((exp / "guards-manifest.json").read_text())["runs"]
    read, t1 = [], time.time()
    with concurrent.futures.ProcessPoolExecutor(args.workers) as pool:
        for k, w in enumerate(pool.map(read_run, runs, chunksize=4), 1):
            read.append(w)
            if k % 1000 == 0:
                print(f"  waits: {k}/{len(runs)} traces, {time.time() - t1:.0f} s", file=sys.stderr, flush=True)
    read.sort(key=run_name)
    with open(record / "waits.csv", "w", newline="") as f:
        out = csv.writer(f, lineterminator="\n")
        out.writerow(list(IDENTITY) + [f"{k}_us" for k in KINDS])
        for w in read:
            out.writerow([w[k] for k in IDENTITY] + [w["longest"][k] for k in KINDS])
    fixed_longest = {w["workload_id"]: w["longest"] for w in read
                     if w["condition"] == "fixed" and criterion_run(w)}

    answered, not_clear_waits, other_waits = [], [], []
    for w in read:
        on_criterion, reopen = criterion_run(w), reopen_run(w)
        for x in w["waits"]:
            row = {"run": run_name(w), "workload_id": w["workload_id"], "task": x["task"], "kind": x["kind"],
                   "seconds": round(x["length_us"] / 1e6, 3), "start_us": x["start_us"], "end_us": x["end_us"],
                   "configuration": configuration(x), "in_force_us": x["in_force"],
                   "criterion_run": on_criterion}
            finding = on_criterion or (reopen and x["kind"] == "ready_done" and x["length_us"] > reopen_us)
            if not finding:
                other_waits.append(row)
            elif x["kind"] == "ready_done" and x["length_us"] <= NET_US:
                answered.append(row)
            else:
                if x["length_us"] > NET_US:
                    fx = fixed_longest.get(w["workload_id"])
                    over = [p for p, us in x["in_force"].items() if us > NET_US]
                    fixed_fails = fx is not None and fx[x["kind"]] > NET_US
                    row["placement"] = {"fixed_also_fails": fixed_fails, "held_over_30s": over,
                                        "a_rows_configuration": (not fixed_fails) and len(over) == 1}
                    row["leads_to"] = ("the 12.6 spec's decisions 6 and 7" if row["placement"]["a_rows_configuration"]
                                       else "a decision session")
                else:
                    row["leads_to"] = "인경민, anew: a kind his answer of 2026-11-27 did not cover"
                not_clear_waits.append(row)
    for g in guard_findings:
        g["leads_to"] = "a decision session, or the 12.6 spec's decisions 6 and 7 where a row's configuration causes it"

    outcome = "not clear" if (guard_findings or not_clear_waits) else ("answered" if answered else "clear")
    other_counts = collections.Counter((o["guard"], "exempt" if o["exempt"] else "not exempt") for o in other_failed)
    doc = {"experiment_dir": str(exp), "spec": str((REPO / args.spec).resolve()), "read": time.strftime("%Y-%m-%dT%H:%M:%S%z"),
           "runs": len(runs), "criterion_runs": len(criterion_runs), "outcome": outcome,
           "settlement": "docs/memos/2026-11-27-the-compile-wait-and-the-starvation-net.md" if outcome == "answered" else None,
           "guard_table_criterion_runs": [{"condition": c, "guard": g, **dict(n)}
                                          for (c, g), n in sorted(criterion_table.items())],
           "findings": {"guard_failures": guard_findings, "waits_not_clear": not_clear_waits,
                        "ready_done_15_30s": answered},
           "reopen_us": reopen_us, "reopen_left_out": sorted(left_out),
           "other_failed_guard_rows": {"counts": [{"guard": g, "exempt": e, "rows": n}
                                                  for (g, e), n in sorted(other_counts.items())],
                                       "rows": other_failed},
           "other_waits_15s_or_more": other_waits,
           "seconds": {"guards": round(t1 - t0, 1), "waits": round(time.time() - t1, 1)}}
    (record / "blind-reading.json").write_text(json.dumps(doc, indent=1, ensure_ascii=False) + "\n")

    # the Markdown summary
    md = ["# The blind reading", "", f"- read {doc['read']}: {len(runs)} runs, {len(criterion_runs)} the criterion reads",
          f"- **outcome: {outcome}**" + (f" — settled by `{doc['settlement']}`" if doc["settlement"] else ""),
          f"- findings: {len(guard_findings)} non-exempt failed guard(s) on the criterion's runs, "
          f"{len(not_clear_waits)} wait(s) not clear, {len(answered)} `ready_done` wait(s) of 15 s to 30 s",
          f"- outside the findings: {len(other_failed)} failed guard row(s), {len(other_waits)} wait(s) at or over 15 s",
          f"- seconds: guards {doc['seconds']['guards']}, waits {doc['seconds']['waits']}", ""]
    if guard_findings:
        md += ["## Failed guards on the criterion's runs, not exempt", "", "| run | guard | value | threshold | reason |",
               "|---|---|---|---|---|"]
        md += [f"| `{g['run']}` | {g['guard']} | {g['value']} | {g['threshold']} | {g['reason']} |" for g in guard_findings]
        md.append("")
    if not_clear_waits:
        md += ["## Waits not clear", "", "| run | task | kind | s | configuration | placement | leads to |",
               "|---|---|---|---|---|---|---|"]
        md += [f"| `{w['run']}` | `{w['task']}` | {w['kind']} | {w['seconds']:.1f} | {w['configuration']} | "
               f"{json.dumps(w.get('placement'))} | {w['leads_to']} |" for w in not_clear_waits]
        md.append("")
    if answered:
        grouped = collections.defaultdict(list)
        for w in answered:
            grouped[(w["workload_id"], w["task"], w["configuration"])].append(w)
        md += ["## `ready_done` waits of 15 s to 30 s (decision 8)", "",
               "| file | task | configuration | waits | runs | s |", "|---|---|---|---|---|---|"]
        for (wid, task, cfg), ws in sorted(grouped.items()):
            names = sorted({w["run"].split("/", 1)[1] for w in ws})
            shown = ", ".join(names[:6]) + (f", … ({len(names)} runs)" if len(names) > 6 else "")
            lo, hi = min(w["seconds"] for w in ws), max(w["seconds"] for w in ws)
            md.append(f"| `{wid}` | `{task}` | `{cfg}` | {len(ws)} | {shown} | "
                      f"{lo:.1f}" + (f"–{hi:.1f}" if hi > lo else "") + " |")
        md += ["", "Each wait with its run, start and end: `blind-reading.json`, `findings.ready_done_15_30s`.", ""]
    if other_failed:
        md += ["## Failed guard rows outside the findings", "", "| guard | exempt | rows | files |", "|---|---|---|---|"]
        for (g, e), n in sorted(other_counts.items()):
            files = sorted({o["workload_id"] for o in other_failed
                            if o["guard"] == g and ("exempt" if o["exempt"] else "not exempt") == e})
            md.append(f"| {g} | {e} | {n} | {', '.join(f'`{x}`' for x in files)} |")
        md.append("")
    if other_waits:
        kinds = collections.Counter((w["workload_id"], w["kind"], w["seconds"] > 30) for w in other_waits)
        md += ["## Waits at or over 15 s outside the findings", "", "| file | kind | over 30 s | waits |", "|---|---|---|---|"]
        md += [f"| `{wid}` | {k} | {o} | {n} |" for (wid, k, o), n in sorted(kinds.items())]
        md.append("")
    (record / "blind-reading.md").write_text("\n".join(md) + "\n")
    print("\n".join(md[:7]))
    return 0 if outcome != "not clear" else 1


if __name__ == "__main__":
    sys.exit(main())
