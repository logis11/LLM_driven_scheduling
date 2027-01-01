# boot-defaults

Twelve scheduler configurations of the project's first direction, in which an LLM's reading chose a scheduler's configuration; a boot default was the one in force at t = 0, before any reading. No condition of today's experiment uses one: the runner and the daemon read none of these files, and the one scheduler the simulator is to model is EEVDF (`docs/data-contracts.md` §7). The folder is kept because the simulator's tree, which still holds the simulator before EEVDF, reads one of them at this path.

| File | What it holds |
|---|---|
| `ostep.json` | MLFQ at the values of the worked examples of OSTEP's chapter 8 (`ostep`, `docs/references.md`): three queues, a 10 ms top slice, each level's slice twice the one above it, a boost every 100 ms |
| `ostep-slice-<µs>us.json`, ten files | `ostep.json` with the top slice alone changed: 500, 700, 1200, 2000, 5000, 7000, 12000, 20000, 30000 and 100000 µs |
| `cfs.json` | CFS with a 6 ms latency, a 0.75 ms minimum granularity and a 1 ms wakeup granularity, and no weights |
| `schema/boot-default.schema.json` | the form of such a file: an algorithm, its parameters and, for CFS, weights by name. Its descriptions are of the first direction, and the document they cite, `recognition-vocabulary.md`, is at the tag `docs-before-14.12` |

Who reads them:

- `ostep.json`: the simulator's test `simulator/tests/test_spawn_children.py`, run by `make -C simulator/src check`, and its tool `simulator/tools/replay_fixtures.py`, each as the configuration of the one-entry schedule it runs the two reference fixtures under, those of `harness/tools/tests/fixtures/`.
- All twelve: `make -C harness lint`, which holds each to the schema.

Two programs of the first direction name files of the folder and no longer get as far as reading them: `bench/perf_eval.py`, `cfs.json` and `ostep.json`, which does not start against the present daemon; and `harness/tools/tests/fixtures/fix-object/generate.py`, `ostep.json`, which stops before it ([README](../tools/tests/fixtures/README.md)). The scripts under `_dev/research/` that name them are records of work done.

What the ten slices were for, with the reason for each, is in the specification of the first direction's gate, `harness/experiments/rq0-gate.yaml` at the tag `harness-before-14.11`.
