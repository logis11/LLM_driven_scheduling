#!/usr/bin/env python3
"""Write the per-thread streams of a replayed entry from its raw release (13.3 spec, decisions 6, 8, 9, 10, 13;
changelog D1–D6, D11, D12).

thread_fold_in.py <raw-root> --out DIR [--entry code-editor] [--work DIR] [--report DIR] [--check]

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
  keystrokes (driven) [{i, kind, sent, wake, seed, served, how, hops}]: each keystroke the stimulus sent inside the
             phase, `sent` its send and `wake` the X server's wake of the delivering thread that seeds its chain (the
             scored row's start, D3), `seed` and `served` [thread index, run index], `how` `served` (the record's chain
             reaches the input-serving thread), `placed` (D4 placed a hop) or `no seed`, `hops`
             [[sender, run, offset µs, receiver, run, receiver's WAIT offset µs, recorded|placed]].

The pair verdicts (D6) and the keystroke path (D4) are read over all the entry's repeats first, and every file
carries them as read. Written byte-stable (gzip without a timestamp, sorted keys); --check exits 1 when a file
differs from what the landings give. --work caches each landing's read; --report writes the pooled verdicts and the
fold-in's report (pairing, chains, quiescent waits) as JSON.
"""

import argparse
import collections
import glob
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
from meas.threads.chains import common_path, keystroke_chains, served_paths  # noqa: E402
from meas.threads.match import keys  # noqa: E402
from meas.threads.quiet import busy_stretches, next_quiescent  # noqa: E402
from meas.threads.read import read_phase  # noqa: E402

# entry -> its release and pool. `exclude`: the landings the pool leaves out, as (repeat, run id) — code's second copy
# of window 42 (9.5 D66, `pool_runs.py interactive/code --since 566 --exclude 42@36126168885`). `serve`: the
# input-serving thread's key (D1); the delivering thread is the one the X server wakes most in each repeat.
ENTRIES = {
    "code-editor": {"release": "meas-ci-2026-09-25", "source": "meas-ci:interactive:2026-09-25",
                    "assets": ["meas-interactive-code-windows-1-22.zip", "meas-interactive-code-windows-23-44.zip"],
                    "landing": "meas-interactive-code-r*-full", "exclude": {(42, "36126168885")}, "repeats": 44,
                    "phases": {"idle": 200.0, "driven": 0.0}, "serve": ("renderer", 0, "code", 0),
                    "kind": "chromium"},
}

QUIET_DRAWS = 20000   # instants drawn per phase to read the wait to a quiescent point (D2's overlap)


def landings(root, spec):
    """[(repeat, run id, path)] of the pooled landings, by repeat."""
    out = []
    for D in glob.glob(os.path.join(root, spec["release"], "**", spec["landing"]), recursive=True):
        rep = int(re.search(r"-r(\d+)-", os.path.basename(D)).group(1))
        run = os.path.basename(os.path.dirname(D))
        if (rep, run) in spec["exclude"]:
            continue
        out.append((rep, run, D))
    out.sort()
    reps = [r for r, _, _ in out]
    if len(set(reps)) != len(reps) or len(reps) != spec["repeats"]:
        raise SystemExit(f"{len(reps)} landings for {spec['repeats']} pooled repeats under {root}/{spec['release']} "
                         f"(repeats {sorted(collections.Counter(reps).items())})")
    return out


def read_landing(D, spec, work):
    """{phase: read_phase(...)} for the phases the landing holds, with the repeat's D1 keys, cached under work."""
    cache = os.path.join(work, re.sub(r"[^\w.-]", "_", os.path.relpath(D, "/")) + ".pkl") if work else None
    if cache and os.path.exists(cache):
        return pickle.load(open(cache, "rb"))
    phases = {}
    for phase, from_s in spec["phases"].items():
        if os.path.exists(os.path.join(D, f"perf.{phase}.timehist.txt.gz")):
            phases[phase] = read_phase(D, phase, from_s, spec["kind"])
    tkey, prank = keys(list(phases.values()))
    sent = [json.loads(l) for l in open(os.path.join(D, "replay.jsonl")) if l.strip()] \
        if os.path.exists(os.path.join(D, "replay.jsonl")) else []
    got = {"phases": phases, "tkey": tkey, "prank": prank, "sent": sent}
    if cache:
        os.makedirs(work, exist_ok=True)
        pickle.dump(got, open(cache, "wb"), protocol=pickle.HIGHEST_PROTOCOL)
    return got


def chain_inputs(got, spec):
    """(sends µs from the read start, the delivering tid, the input-serving tid) of the driven phase, or None."""
    ph = got["phases"].get("driven")
    if ph is None or not got["sent"]:
        return None
    tkey = got["tkey"]
    xs = collections.Counter({t: sum(1 for s in th["stretches"] if s["waker"] == "x") for t, th in ph["threads"].items()})
    deliver = xs.most_common(1)[0][0]
    serve = next((t for t in ph["threads"] if tkey[t] == spec["serve"]), None)
    if serve is None:
        raise SystemExit(f"no thread keyed {spec['serve']} in the driven phase")
    t0 = ph["t0"] * 1e6
    sends = [(e, round(e["sent_us"] - t0)) for e in got["sent"] if ph["t0"] <= e["sent_us"] / 1e6 <= ph["t1"]]
    return sends, deliver, serve


def quiet_waits(busy, seed):
    """Waits µs from QUIET_DRAWS seeded instants to the next quiescent point (D2: the overlap a seam there costs)."""
    if not busy:
        return []
    rnd = random.Random(seed)
    return sorted(next_quiescent(busy, t) - t for t in (rnd.randrange(0, busy[-1][1]) for _ in range(QUIET_DRAWS)))


def pct(sorted_vals, q):
    return sorted_vals[min(len(sorted_vals) - 1, int(q * len(sorted_vals)))] if sorted_vals else None


def unlisted(ph):
    """D11: the processes not listed — an empty command line in the phase's snapshots and no thread that runs in
    it, a zombie (`linux-proc-pid-cmdline`): {pid: comm}."""
    running = {t["pid"] for t in ph["threads"].values()}
    return {p: info["comm"] for p, info in ph["procs"].items() if not info.get("cmd", "").strip() and p not in running}


def kind_check(reads):
    """D12: under the entry's kind rule, repeats whose phase lists the same processes (by comm, D11's unlisted left
    out) list the same kinds. reads: [(rep, phase name, read_phase(...))]. Returns the failures, each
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


def phase_doc(ph, tkey, prank, edges, chains=None, sends=None):
    th = ph["threads"]
    gone = unlisted(ph)
    pids = sorted((p for p in ph["procs"] if p not in gone), key=lambda p: prank.get(p, ("~", p)))
    pidx = {p: i for i, p in enumerate(pids)}
    tids = sorted(th, key=lambda t: tkey[t])
    tidx = {t: i for i, t in enumerate(tids)}
    threads = []
    for t in tids:
        runs = []
        for s in th[t]["stretches"]:
            w = s["waker"]
            if isinstance(w, int):
                frm = tidx[w] if w in tidx and (tkey[w], tkey[t]) in edges else "interrupt"
            else:
                frm = w
            out = [[o, tidx[rt], rj] for o, rt, rj in s["sends"] if (tkey[t], tkey[rt]) in edges]
            runs.append([s["ready"], s["t_in"], s["cpu"], frm, out])
        threads.append({"tid": t, "key": list(tkey[t]), "proc": pidx[th[t]["pid"]], "runs": runs})
    doc = {"span_us": round((ph["t1"] - ph["t0"]) * 1e6),
           "procs": [{"pid": p, "kind": ph["procs"][p]["kind"], "rank": prank.get(p, (None, None))[1],
                      "comm": ph["procs"][p]["comm"]} for p in pids],
           "threads": threads, "busy": [list(b) for b in busy_stretches(ph)]}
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
    return doc


def build(root, entry, work):
    spec = ENTRIES[entry]
    lands = landings(root, spec)
    # pass 1: the pair counts, pooled over every repeat and phase (D5, D6)
    obs, exp = collections.Counter(), collections.Counter()
    for rep, run, D in lands:
        got = read_landing(D, spec, work)
        for ph in got["phases"].values():
            o, e = pairs.counts(ph, got["tkey"])
            obs.update(o)
            exp.update(e)
        print(f"  r{rep:02d} read", file=sys.stderr, flush=True)
    verdicts = {}
    for pair, n in obs.items():
        lam = exp.get(pair, 0.0)
        p = pairs.poisson_sf(n, lam)
        verdicts[pair] = {"observed": n, "expected": round(lam, 3), "ratio": round(n / lam, 3) if lam else None,
                          "p": p, "edge": n > pairs.RATIO * lam and p < pairs.ALPHA}
    edges = {k for k, v in verdicts.items() if v["edge"]}
    bad = kind_check([(rep, name, ph) for rep, run, D in lands
                      for name, ph in read_landing(D, spec, work)["phases"].items()])
    if bad:   # D12: a tree where the declared rule does not give one kind per role comes back to 인지오
        raise SystemExit(f"{entry}: the {spec['kind']} kind rule does not hold: " + "; ".join(
            f"{name} phase, repeats {reps}: {kinds} not in every one" for name, reps, kinds in bad))
    # pass 2: the keystroke path, over every repeat's served chains (D4)
    paths = collections.Counter()
    for rep, run, D in lands:
        got = read_landing(D, spec, work)
        ci = chain_inputs(got, spec)
        if ci is None:
            continue
        sends, deliver, serve = ci
        ch = keystroke_chains(got["phases"]["driven"], [s for _, s in sends], edges, got["tkey"], deliver, serve)
        paths.update(served_paths(ch, got["tkey"]))
    path, share = common_path(paths)
    # pass 3: the chains with D4's placing, and the files
    docs, report = {}, {"entry": entry, "path": path, "path_share": round(share, 4), "repeats": {}}
    for rep, run, D in lands:
        got = read_landing(D, spec, work)
        tkey, prank = got["tkey"], got["prank"]
        phases, rrep = {}, {"run_id": run, "threads": {}, "odd": {}, "quiet_wait_ms": {}}
        ci = chain_inputs(got, spec)
        for name, ph in got["phases"].items():
            chains = sends = None
            if name == "driven" and ci is not None:
                sends, deliver, serve = ci
                chains = keystroke_chains(ph, [s for _, s in sends], edges, tkey, deliver, serve, path=path)
                for c in chains:
                    c["deliver"] = deliver
                rrep["deliver"] = list(tkey[deliver])
                rrep["chains"] = dict(collections.Counter(c["how"] for c in chains))
                rrep["placed_at_depth"] = {",".join(map(str, k)): v for k, v in collections.Counter(
                    tuple(c.get("placed", ())) for c in chains if c["how"] == "placed").items()}
            doc = phase_doc(ph, tkey, prank, edges, chains, sends[:-1] if sends else None)
            phases[name] = doc
            rrep["threads"][name] = len(doc["threads"])
            rrep["odd"][name] = ph["odd"]
            rrep.setdefault("unlisted", {})[name] = sorted(set(unlisted(ph).values()))   # D11
            w = quiet_waits([tuple(b) for b in doc["busy"]], rep)
            rrep["quiet_wait_ms"][name] = {"p50": pct(w, .5) / 1e3, "p99": pct(w, .99) / 1e3, "max": w[-1] / 1e3} if w else None
        docs[f"threads-{entry}-r{rep:02d}"] = {
            "entry": entry, "source": spec["source"], "release": spec["release"], "assets": spec["assets"],
            "landing": os.path.relpath(D, os.path.join(root, spec["release"])), "run_id": run, "repeat": rep,
            "read_from_s": {k: v for k, v in spec["phases"].items() if k in phases},
            "edges": {"rule": {"bin_us": pairs.BIN_US, "ratio": pairs.RATIO, "alpha": pairs.ALPHA},
                      "repeats": len(lands)},
            "path": [list(k) for k in path] if path else None, "phases": phases}
        report["repeats"][f"r{rep:02d}"] = rrep
    keysets = collections.Counter(tuple(t["key"]) for d in docs.values() for p in d["phases"].values() for t in p["threads"])
    report["keys"] = {"distinct": len(keysets), "in_every_repeat": sum(1 for n in keysets.values() if n >= len(lands))}
    report["pairs"] = {"total": len(verdicts), "edges": len(edges),
                       "wakes": sum(v["observed"] for v in verdicts.values()),
                       "wakes_in_edges": sum(v["observed"] for v in verdicts.values() if v["edge"])}
    return docs, verdicts, report


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("root")
    ap.add_argument("--entry", default="code-editor", choices=sorted(ENTRIES))
    ap.add_argument("--out", required=True)
    ap.add_argument("--work", default=None)
    ap.add_argument("--report", default=None)
    ap.add_argument("--check", action="store_true")
    a = ap.parse_args()
    docs, verdicts, report = build(a.root, a.entry, a.work)
    differ = []
    os.makedirs(a.out, exist_ok=True)
    for name, doc in sorted(docs.items()):
        path = os.path.join(a.out, f"{name}.json.gz")
        data = encode(doc)
        same = os.path.exists(path) and open(path, "rb").read() == data
        r = report["repeats"][name.rsplit("-", 1)[1]]
        print(f"{name}: threads {r['threads']}, chains {r.get('chains')}, {len(data)} bytes{'' if same else ' (differs)'}")
        if a.check:
            if not same:
                differ.append(name)
        else:
            open(path, "wb").write(data)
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
