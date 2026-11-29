#!/usr/bin/env python3
"""The launch phase the group's entries carry (dataset/launch/launch-<entry>.json.gz, 9.10 D136, D138), read as the
merged task replays it and as its threads ran it (13.2 audit, model strand, playback-and-game group).

launch.py

Per entry and pooled repeat (each stream a list of [t_us from the phase start, run_us, thread index into `comms`,
channel]; a wake's run is its thread's CPU from that wake to its next voluntary block, 9.5 D21):

- the merged replay, alone on one CPU — what the compiler emits for a WAIT/RUN entry (each wake a WAIT, its run a
  RUN, in time order): the longest stretch it runs without a voluntary block, the stretches of 10 ms and 100 ms or
  more (the boot slice, the rows' longest slice: rule B1's entry), the share of wakes that queue behind the task's
  own earlier runs;
- the threads: the longest single wake (one thread's longest stretch between voluntary blocks in the record), and
  the comm it belongs to;
- for a periodic entry (`video-player`, `audio-player`, `video-call`, D138): the replay's CPU binned per cycle of
  the entry's period, the largest bin and the share of bins whose CPU exceeds the period.

Reads only the repository's dataset; no measurement. Run from the repository root with python3 -I.
"""
import gzip
import json
import pathlib

import yaml

ENTRIES = ["chat-client", "game-client", "renderer-hidden", "video-player", "audio-player", "video-call"]


def merged(stream):
    end, stretch, stretches, queued = None, 0, [], 0
    for t, run, _, _ in sorted(stream):
        if end is not None and t < end:
            queued += 1
            stretch += run
            end += run
        else:
            if stretch:
                stretches.append(stretch)
            stretch, end = run, t + run
    if stretch:
        stretches.append(stretch)
    return stretches, queued


def main():
    lib = yaml.safe_load(open("dataset/archetypes.yaml"))
    lib = lib.get("archetypes", lib)
    out = []
    for e in ENTRIES:
        d = json.load(gzip.open(f"dataset/launch/launch-{e}.json.gz", "rt"))
        period = lib[e]["params"].get("period", {}).get("value_us")
        for rep in d["repeats"]:
            for si, stream in enumerate(rep["streams"]):
                cpu = sum(x[1] for x in stream)
                st, q = merged(stream)
                top = max(stream, key=lambda x: x[1]) if stream else None
                r = {"entry": e, "repeat": rep["repeat"], "stream": si, "phase_s": rep["phase_us"] / 1e6,
                     "wakes": len(stream), "cpu_s": round(cpu / 1e6, 3),
                     "merged_longest_stretch_ms": round(max(st, default=0) / 1000, 1),
                     "merged_stretches_ge_10ms": sum(1 for s in st if s >= 10000),
                     "merged_stretches_ge_100ms": sum(1 for s in st if s >= 100000),
                     "merged_queued_share": round(q / len(stream), 3) if stream else None,
                     "thread_longest_wake_ms": round(top[1] / 1000, 1) if top else 0,
                     "thread_longest_wake_comm": rep["comms"][top[2]] if top else None,
                     "threads_wakes_ge_10ms": sum(1 for x in stream if x[1] >= 10000)}
                if period:
                    bins = {}
                    for t, run, _, _ in stream:
                        bins[t // period] = bins.get(t // period, 0) + run
                    r["cycle_bins"] = len(bins)
                    r["largest_cycle_cpu_ms"] = round(max(bins.values(), default=0) / 1000, 1)
                    r["cycles_cpu_over_period"] = sum(1 for v in bins.values() if v > period)
                out.append(r)
    for r in out:
        print(json.dumps(r))


if __name__ == "__main__":
    main()
