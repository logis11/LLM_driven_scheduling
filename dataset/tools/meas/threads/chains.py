"""Each keystroke's chain through the threads, with the hops the record does not show placed (changelog D3, D4), and
each injected event's (D17).

A keystroke's chain starts at its seed: the first stretch of the delivering thread (the thread of the tree the X
server wakes most) that the X server woke at or after the keystroke's send and before the next keystroke's. A stretch
joins the chain when a stretch already in it woke it, through a pair the interrupt test keeps as an edge (D5, D6),
before the next keystroke's send. The chain is served at the first stretch of the input-serving thread in it.

Where it is not, the entry's keystroke path — the sequence of thread keys most fully served chains take — places the
missing hops (D4): from the deepest path thread the chain reached, a hop to the next path thread is placed at the end
of the reaching stretch, its receiver's `WAIT` before the receiver's next run after that point; the walk continues
from there, through recorded sends where the receiver makes them, by placed hops where it does not, until the
input-serving thread is reached.

A hop is (sender tid, sender stretch index, CPU offset µs into it, receiver tid, receiver stretch index, CPU offset µs
into it at which the receiver's `WAIT` sits, recorded or placed); a recorded hop's receiver offset is 0, the stretch's
own opening wait.
"""

import bisect
import collections


def _next_run_after(stretches, t):
    """(index, CPU offset) of the receiver's first run starting at or after t: a later segment of the stretch running
    or preempted at t, or the next stretch."""
    starts = [s["t_in"] for s in stretches]
    j = bisect.bisect_right(starts, t) - 1
    if j >= 0 and stretches[j]["t_end"] > t:
        segs = stretches[j].get("segs")
        if segs:
            off = 0
            for a, b in segs:
                if a >= t:
                    return j, off
                off += b - a
        return (j + 1, 0) if j + 1 < len(stretches) else (None, None)
    return (j + 1, 0) if j + 1 < len(stretches) else (None, None)


def _place(th, chain, hops, tkey, serve, path):
    """D4: from the deepest path thread the chain reached, the hops to the input-serving thread placed along the path
    — through recorded sends where the receiver makes them, by placed hops where it does not. Returns
    (served (tid, stretch) or None, the path depths placed, `how` when nothing is served)."""
    keys_in = {tkey[t]: (t, j) for t, j in sorted(chain, key=lambda c: th[c[0]]["stretches"][c[1]]["t_in"])}
    depth = max((d for d, key in enumerate(path) if key in keys_in), default=None)
    if depth is None:
        return None, [], "off path"
    tid, j = keys_in[path[depth]]
    by_key = {tkey[t]: t for t in th}
    placed = []
    at = 0   # where in the current stretch the input reached it: a placed hop's WAIT offset, else its start
    for d in range(depth + 1, len(path)):
        rt = by_key.get(path[d])
        if rt is None:
            break
        st = th[tid]["stretches"][j]
        # a recorded send carries the input on only from the point it reached the sender (D4: the walk continues
        # from there): one earlier in the run went before the input was there to pass on
        nxt = next(((o, rj) for o, r, rj in st["sends"] if r == rt and o >= at), None)
        if nxt is not None:
            hops.append((tid, j, nxt[0], rt, nxt[1], 0, "recorded"))
            tid, j, at = rt, nxt[1], 0
            continue
        rj, roff = _next_run_after(th[rt]["stretches"], st["t_end"])
        if rj is None:
            break
        hops.append((tid, j, st["cpu"], rt, rj, roff, "placed"))
        placed.append(d)
        tid, j, at = rt, rj, roff
    return ((tid, j), placed, None) if tid == serve else (None, placed, "unserved")


def _walk(th, seed, e, edges, tkey, serve):
    """The recorded chain from a seed stretch: every stretch a stretch in it woke through an edge before e joins it.
    Returns (the chain's stretches, its hops, the first input-serving stretch in it or None)."""
    chain, hops, frontier = {seed}, [], [seed]
    served = None
    while frontier:
        tid, j = frontier.pop(0)
        if tid == serve:
            served = (tid, j) if served is None or j < served[1] else served
            continue
        for off, rt, rj in th[tid]["stretches"][j]["sends"]:
            if (tkey[tid], tkey[rt]) not in edges:
                continue
            if th[rt]["stretches"][rj]["ready"] >= e or (rt, rj) in chain:
                continue
            chain.add((rt, rj))
            hops.append((tid, j, off, rt, rj, 0, "recorded"))
            frontier.append((rt, rj))
    return chain, hops, served


def event_chains(phase, edges, tkey, serve, path=None):
    """D17: each injected event of a phase with no keystroke stream — a stretch the measurement's own input woke
    (read.py's `injected`) — and its recorded chain to the input-serving thread, bounded by the next injected event
    as a keystroke's by the next keystroke; where the chain stops short, the hops the record does not show placed
    on the entry's event path as D4 places a keystroke's (D18). Returns [{seed: (tid, stretch), kind, hops, served,
    how}] in time order, `how` `served`, `placed`, `unserved` or `off path`."""
    th = phase["threads"]
    seeds = sorted(((st["ready"], tid, j) for tid, t in th.items() for j, st in enumerate(t["stretches"])
                    if st.get("injected")), key=lambda x: (x[0], x[1], x[2]))
    out = []
    for n, (ready, tid, j) in enumerate(seeds):
        e = seeds[n + 1][0] if n + 1 < len(seeds) else float("inf")
        if serve is None:
            out.append({"seed": (tid, j), "kind": th[tid]["stretches"][j]["waker"], "hops": [], "how": "unserved"})
            continue
        chain, hops, served = _walk(th, (tid, j), e, edges, tkey, serve)
        rec = {"seed": (tid, j), "kind": th[tid]["stretches"][j]["waker"], "hops": hops}
        if served is not None:
            rec.update(served=served, how="served")
        elif path:
            served, placed, how = _place(th, chain, hops, tkey, serve, path)
            rec.update(served=served, how="placed", placed=placed) if served is not None else rec.update(how=how)
        else:
            rec["how"] = "unserved"
        out.append(rec)
    return out


def keystroke_chains(phase, sends_t, edges, tkey, deliver, serve, path=None):
    """phase: read_phase output; sends_t: the keystrokes' send times, µs from the phase's read start; edges: the set
    of (waker key, wakee key) pairs kept as edges; deliver, serve: the delivering and input-serving threads' tids.
    Returns [{send, seed, served, hops, how}] per keystroke but the last, `how` one of `served` (the record's chain
    reaches the input-serving thread), `placed` (D4 placed a hop), `no seed`."""
    th = phase["threads"]
    starts = {tid: [s["ready"] for s in t["stretches"]] for tid, t in th.items()}
    out = []
    for i, s in enumerate(sends_t[:-1]):
        e = sends_t[i + 1]
        dst = th[deliver]["stretches"]
        k = bisect.bisect_left(starts[deliver], s)
        seed = next((j for j in range(k, len(dst)) if dst[j]["ready"] < e and dst[j]["waker"] == "x"), None)
        if seed is None or dst[seed]["ready"] >= e:
            out.append({"send": s, "how": "no seed"})
            continue
        chain, hops, served = _walk(th, (deliver, seed), e, edges, tkey, serve)
        rec = {"send": s, "seed": seed, "hops": hops}
        if served is not None:
            rec.update(served=served, how="served")
            out.append(rec)
            continue
        if not path:
            rec["how"] = "unserved"
            out.append(rec)
            continue
        served, placed, how = _place(th, chain, hops, tkey, serve, path)
        if served is not None:
            rec.update(served=served, how="placed", placed=placed)
        else:
            rec["how"] = how
        out.append(rec)
    return out


def served_paths(chains, tkey):
    """Counter of the thread-key sequences, seed to input-serving thread, the served chains of one phase take."""
    paths = collections.Counter()
    for c in chains:
        if c.get("how") != "served":
            continue
        back = {(rt, rj): (t, j) for t, j, _o, rt, rj, _ro, _h in c["hops"]}
        node, seq = c["served"], []
        while node in back:
            seq.append(tkey[node[0]])
            node = back[node]
        seq.append(tkey[node[0]])
        paths[tuple(reversed(seq))] += 1
    return paths


def common_path(paths):
    """The keystroke path from a Counter of served paths (pooled over phases and repeats): the sequence of thread
    keys most served chains take, and the share of served chains taking it."""
    if not paths:
        return None, 0.0
    best, n = paths.most_common(1)[0]
    return list(best), n / sum(paths.values())
