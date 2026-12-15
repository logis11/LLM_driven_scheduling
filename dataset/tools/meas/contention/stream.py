"""The recorded key times of a stream under dataset/meas/streams/, and its densest stretch."""

import json

SEG_GAP_S = 2.0   # probe/replay_stream.py's gap where the recording left the application


def key_times(path):
    t, seg, out = 0.0, None, []
    with open(path) as f:
        for ev in map(json.loads, f):
            if seg is not None:
                t += ev["gap_ms"] / 1000 if ev["gap_ms"] is not None and ev["seg"] == seg else SEG_GAP_S
            seg = ev["seg"]
            if ev["kind"] == "key":
                out.append(t)
    return out


def densest(times, seconds):
    """(start, keys) of the stretch of `seconds` holding the most keys, the earliest of equals."""
    best = (0.0, 0)
    for s in times:
        if s + seconds > times[-1] and best[1]:
            break
        n = sum(s <= t < s + seconds for t in times)
        if n > best[1]:
            best = (s, n)
    return best
