"""Quiescent points (changelog D2): the instants no thread of the tree is runnable.

A thread is runnable from a stretch's `ready` to its end. The tree's busy stretches are the union of those intervals
over its threads; the gaps between them are quiescent. A seam's entering recording starts at the first quiescent
point at or after its drawn offset, and its leaving recording stops at the first at or after the seam.
"""

import bisect


def busy_stretches(phase):
    """Sorted, merged [(start µs, end µs)] of the tree's runnable time."""
    iv = sorted((s["ready"], s["t_end"]) for t in phase["threads"].values() for s in t["stretches"])
    merged = []
    for a, b in iv:
        if merged and a <= merged[-1][1]:
            if b > merged[-1][1]:
                merged[-1][1] = b
        else:
            merged.append([a, b])
    return [tuple(m) for m in merged]


def next_quiescent(busy, t, starts=None):
    """The first quiescent instant at or after t: t itself when no busy stretch holds it, else that stretch's end.
    `starts`: the stretches' starts, given by a caller that asks many times."""
    i = bisect.bisect_right(starts or [a for a, _ in busy], t) - 1
    if i >= 0 and busy[i][1] > t:
        return busy[i][1]
    return t
