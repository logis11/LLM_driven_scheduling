# boot-defaults

> Since sub-task 14.11 (2026-12-31) the harness and the daemon read none of these files. The simulator's tests and `simulator/tools/replay_fixtures.py` read them, and `make -C harness lint` holds each to its schema. What follows describes their use before the change of direction.

A boot default is the configuration in force at t = 0 before any recognition has happened, the one the `fixed` condition keeps for the whole run, and the one the daemon retreats to on fallback. The runner hands the daemon one of these files by path on every invocation, and the daemon copies it verbatim into the schedule's first entry.

Files are named by content, never by role, so a file's name says what is in it and the per-experiment spec says what it is for.

## The files

- `cfs.json` (branch `exp/cfs-weights`) is CFS at Linux's sysctl defaults — 6 ms latency, 0.75 ms minimum granularity, 1 ms wakeup granularity — with no weights, so every task weighs 100: the weighted branch's control, the configuration the daemon keeps and reweights.
- `ostep.json` is the MLFQ primary of `main`: the values OSTEP chapter 8's worked examples use — three queues and a 10 ms top slice (Example 1), doubling per level (Figure 8.6), a 100 ms boost (Figure 8.4). (The cap field is gone with the batch class on this branch.) A test pins it to the daemon's config-schema defaults, so the two cannot drift apart.
- `ostep-slice-<µs>us.json`, ten files, are the same configuration with only the top slice changed: 500, 700, 1 200, 2 000, 5 000, 7 000, 12 000, 20 000, 30 000, and 100 000 µs. They are the points of the RQ0 gate spec's boot-default sensitivity sweep, and the reason for each point is written on the spec's sensitivity line (the 7 000, 12 000 and 30 000 µs points in place of 900, 3 000 and 14 000 µs since 2026-10-31, the threshold points re-picked at the demotion edges per boost interval). A test pins each to `ostep.json` with the one field swapped.

`schema/boot-default.schema.json` is the frozen configuration shape from the recognition vocabulary §2; `make lint` validates every file here against it.

## How the sweep is used

The runner runs `fixed` once under the primary and once under each alternative the experiment names, and nothing else changes: `oracle` and `random` run on the primary, and the driver table is pinned. The scorer re-scores every condition against each alternative `fixed` run, and the report prints the verdict count per boot default. Adding a point to a sweep is one file here and one line in the experiment spec; it never touches the daemon or the simulator.
