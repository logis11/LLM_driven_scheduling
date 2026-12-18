#!/usr/bin/env python3
"""CFS and its weights (branch exp/cfs-weights) — black-box on the binary.

    python3 simulator/tests/test_cfs_weights.py [path/to/sim]      # default simulator/src/sim

(a) proportional share: three CPU-bound tasks weighted 100, 200 and 400, runnable over the whole
    window, receive lane time 1 : 2 : 4 (each within 1 % of the window of its exact share);
(b) the default weight: a task the config does not name weighs 100, so beside one weighted 300 it
    receives a quarter;
(c) a weight change is applied at the entry's instant with no algorithm switch: two tasks swap
    weights 100 / 900 halfway, and each half splits 1 : 9 the way that half's config says;
(d) the weight key of a replayed thread is its process's name, not its own: two threads of one
    process named in `processes` both take that process's weight;
(e) wakeup preemption: a task that sleeps 9 ms and runs 1 ms, beside a hog, is placed with the
    sleeper credit and preempts the hog at once — every wake reaches the lane within 0 µs;
(g) an entry that restates the defaults (every name at 100) changes nothing: the trace is the one the
    boot entry alone writes, but for that entry's config_applied line;
(f) refusals: weights on a non-CFS config, a weight outside [1, 10000], and the removed
    `batch_bandwidth_cap` field each make the simulator exit non-zero.
"""
import sys

import blackbox as bb

END = 700_000


def hog(tid, name=None, extra=None):
    e = {"op": "arrive", "t": 0, "id": tid, "name": name or tid, "depart": END,
         "program": [{"op": "RUN", "us": 10 * END}, {"op": "EXIT"}]}
    e.update(extra or {})
    return e


def cpu_between(trace, task, a, b):
    return sum(max(0, min(e, b) - max(s, a)) for t, s, e, _ in bb.occupancies(trace) if t == task)


def near(got, want, tol, what):
    assert abs(got - want) <= tol, f"{what}: {got} µs, expected {want} ± {tol}"


def test_share(sim):
    w = {"h1": 100, "h2": 200, "h4": 400}
    tr = bb.run(sim, "cfs-share", [hog(n) for n in w], [bb.entry("CFS", weights=w)])
    for n, x in w.items():
        near(bb.cpu(tr, n), END * x // 700, END // 100, f"{n} at weight {x}")
    return ", ".join(f"{n} {bb.cpu(tr, n)}" for n in w)


def test_default(sim):
    tr = bb.run(sim, "cfs-default", [hog("named"), hog("unnamed")], [bb.entry("CFS", weights={"named": 300})])
    near(bb.cpu(tr, "unnamed"), END // 4, END // 100, "the unnamed task")
    return f"named {bb.cpu(tr, 'named')}, unnamed {bb.cpu(tr, 'unnamed')}"


def test_reweight(sim):
    half = END // 2
    tr = bb.run(sim, "cfs-reweight", [hog("x"), hog("y")],
                [bb.entry("CFS", weights={"x": 100, "y": 900}),
                 bb.entry("CFS", t=half, provenance="unmodified", weights={"x": 900, "y": 100})])
    applied = [e for e in tr if e["event"] == "config_applied"]
    assert [e["t"] for e in applied] == [0, half], f"entries applied at {[e['t'] for e in applied]}"
    tol = END // 100
    near(cpu_between(tr, "x", 0, half), half // 10, tol, "x before the change")
    near(cpu_between(tr, "x", half, END), half * 9 // 10, tol, "x after the change")
    return (f"x {cpu_between(tr, 'x', 0, half)} then {cpu_between(tr, 'x', half, END)}; "
            f"y {cpu_between(tr, 'y', 0, half)} then {cpu_between(tr, 'y', half, END)}")


def test_process_key(sim):
    procs = {"processes": [{"id": "app", "name": "renderer", "declared_class": "normal", "t_arrive": 0}]}
    ev = [hog("t1", "worker-1", {"process": "app"}), hog("t2", "worker-2", {"process": "app"}), hog("other")]
    tr = bb.run(sim, "cfs-proc", ev, [bb.entry("CFS", weights={"renderer": 400, "worker-1": 1})], extra=procs)
    near(bb.cpu(tr, "t1"), END * 4 // 9, END // 100, "t1 (process renderer, 400)")
    near(bb.cpu(tr, "t2"), END * 4 // 9, END // 100, "t2 (process renderer, 400)")
    near(bb.cpu(tr, "other"), END // 9, END // 100, "other (default 100)")
    return f"t1 {bb.cpu(tr, 't1')}, t2 {bb.cpu(tr, 't2')}, other {bb.cpu(tr, 'other')}"


def test_wakeup(sim):
    ui = {"op": "arrive", "t": 0, "id": "ui", "name": "ui", "depart": END,
          "program": [{"op": "LOOP", "count": "unbounded",
                       "body": [{"op": "SLEEP", "us": 9000}, {"op": "RUN", "us": 1000}]}]}
    tr = bb.run(sim, "cfs-wake", [hog("hog"), ui], [bb.entry("CFS")])
    ready = [e["t"] for e in tr if e["event"] == "ready" and e["task"] == "ui" and e["cause"] == "sleep_end"]
    starts = sorted(s for t, s, _e, _r in bb.occupancies(tr) if t == "ui")
    late = [r for r in ready if r not in starts]
    assert len(ready) > 50, f"only {len(ready)} wakes"
    assert not late, f"{len(late)} of {len(ready)} wakes did not reach the lane at once, first {late[:3]}"
    return f"{len(ready)} wakes, every one dispatched at its ready line; hog {bb.cpu(tr, 'hog')}"


def refused(sim, entries):
    try:
        bb.run(sim, "cfs-refuse", [hog("a")], entries)
    except RuntimeError as e:
        return str(e)
    raise AssertionError(f"accepted {entries[0]['config']}")


def test_refusals(sim):
    out = [refused(sim, [bb.entry("MLFQ", weights={"a": 200})]),
           refused(sim, [bb.entry("CFS", weights={"a": 0})]),
           refused(sim, [bb.entry("CFS", weights={"a": 10001})])]
    cap = bb.entry("CFS"); cap["config"]["batch_bandwidth_cap"] = None
    out.append(refused(sim, [cap]))
    return f"{len(out)} refused"


def test_noop_reweight(sim):
    ev = [hog("x"), hog("y")]
    alone = bb.run(sim, "cfs-noop", ev, [bb.entry("CFS")])
    again = bb.run(sim, "cfs-noop", ev, [bb.entry("CFS"), bb.entry("CFS", t=123457, provenance="unmodified",
                                                                   weights={"x": 100, "y": 100})])
    strip = lambda tr: [e for e in bb.kept(tr) if e["event"] not in ("meta", "config_applied")]
    assert strip(alone) == strip(again), "a defaults-only entry changed the trace"
    return f"{len(strip(alone))} lines identical"


if __name__ == "__main__":
    sys.exit(bb.main([("a", test_share), ("b", test_default), ("c", test_reweight), ("d", test_process_key),
                      ("e", test_wakeup), ("f", test_refusals), ("g", test_noop_reweight)], sys.argv))
