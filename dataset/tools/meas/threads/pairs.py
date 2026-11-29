"""The interrupt test of waker–wakee pairs (changelog D5, D6).

`perf sched` names as a wake's waker the task the sample was taken on (`linux-perf-sched`), so an interrupt on a busy
CPU reads as a wake by whichever thread of the tree held it. For each pair (waker key, wakee key; D1), pooled over
the repeats and phases given:

  observed — the wakee's wakes the record gives to the waker;
  expected — what interrupts alone give, per BIN_US bin of each phase: the wakee's interrupt wakes in the bin had none
             landed on a busy CPU (its `swapper` wakes / (1 − the lane share of the tree's other threads)) times the
             waker's lane share in the bin, summed (D6: a whole-phase rate under-counts the frame clocks, which wake
             more while the program is busy).

A pair is an edge when observed > RATIO × expected and P(X ≥ observed | Poisson(expected)) < ALPHA: more than half
of its wakes are then estimated real, and the pair is judged whole by the majority (D6). Every other pair's wakes are
interrupt wakes.
"""

import collections
import math

BIN_US = 1_000_000
RATIO = 2.0
ALPHA = 1e-6
BUSY_CAP = 0.95   # a bin the other threads fill is read as 95 % busy, so its estimate stays finite


def poisson_sf(k, lam):
    """P(X >= k) for X ~ Poisson(lam)."""
    if k <= 0:
        return 1.0
    if lam <= 0:
        return 0.0
    if k < lam:
        return 1.0 - poisson_cdf(k - 1, lam)
    # past the mode the terms fall, so the tail is summed relative to its first term, in log space (the first term
    # alone may be below the smallest double)
    first = -lam + k * math.log(lam) - math.lgamma(k + 1)
    rel, total, i = 0.0, 1.0, k
    while True:
        i += 1
        rel += math.log(lam) - math.log(i)
        if rel < -40.0:   # e^-40 ≈ 4e-18 of the first term
            break
        total += math.exp(rel)
    return min(1.0, math.exp(first + math.log(total)))


def poisson_cdf(k, lam):
    term, total = -lam, 0.0
    for i in range(0, k + 1):
        if i:
            term += math.log(lam) - math.log(i)
        total += math.exp(term)
    return min(1.0, total)


def _spread(acc, t_in, t_end, cpu, nb):
    """Add `cpu` µs to acc over the bins [t_in, t_end) covers, in proportion to the overlap."""
    a, b = max(0, t_in), max(t_in + 1, t_end)
    i, j = min(nb - 1, a // BIN_US), min(nb - 1, (b - 1) // BIN_US)
    if i == j:
        acc[i] += cpu
        return
    span = b - a
    for k in range(i, j + 1):
        lo, hi = max(a, k * BIN_US), min(b, (k + 1) * BIN_US)
        acc[k] += cpu * (hi - lo) / span


def counts(phase, tkey):
    """(observed, expected) Counters keyed by (waker key, wakee key) for one read phase."""
    th = phase["threads"]
    nb = int((phase["t1"] - phase["t0"]) * 1e6) // BIN_US + 1
    share, swapper = {}, {}
    for tid, t in th.items():
        cpu, sw = [0.0] * nb, [0] * nb
        for s in t["stretches"]:
            _spread(cpu, s["t_in"], s["t_end"], s["cpu"], nb)
            if s["waker"] == "swapper":
                sw[min(nb - 1, max(0, s["ready"]) // BIN_US)] += 1
        share[tid] = [c / BIN_US for c in cpu]
        swapper[tid] = sw
    busy = [sum(share[t][b] for t in th) for b in range(nb)]
    obs, exp = collections.Counter(), collections.Counter()
    for tid, t in th.items():
        for s in t["stretches"]:
            w = s["waker"]
            if isinstance(w, int) and w in tkey and w != tid:
                obs[(tkey[w], tkey[tid])] += 1
        for b in range(nb):
            n = swapper[tid][b]
            if not n:
                continue
            interrupts = n / (1 - min(BUSY_CAP, busy[b] - share[tid][b]))
            for w in th:
                if w != tid and share[w][b]:
                    exp[(tkey[w], tkey[tid])] += interrupts * share[w][b]
    return obs, exp


def verdicts(phases_with_keys):
    """[(phase, tkey)] -> {(waker key, wakee key): {observed, expected, ratio, p, edge}} over every observed pair."""
    obs, exp = collections.Counter(), collections.Counter()
    for phase, tkey in phases_with_keys:
        o, e = counts(phase, tkey)
        obs.update(o)
        exp.update(e)
    out = {}
    for pair, n in obs.items():
        lam = exp.get(pair, 0.0)
        p = poisson_sf(n, lam)
        out[pair] = {"observed": n, "expected": round(lam, 2), "ratio": round(n / lam, 3) if lam else None, "p": p,
                     "edge": n > RATIO * lam and p < ALPHA}
    return out
