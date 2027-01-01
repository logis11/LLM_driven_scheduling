# fixtures

Two reference fixtures of the simulator, kept here because the simulator's own check (`simulator/tests/test_spawn_children.py`, run by `make -C simulator/src check`) and its replay tool (`simulator/tools/replay_fixtures.py`) read them at this path. The harness's suite reads neither.

- `fix-object/`, `fix-tree/` — each a compiled `workload.json` built by the dataset's job builders as they were before the change of direction, the reference simulator's `reference-trace.jsonl` for it, and a `worked.md` that reads the trace. The schedule is the earlier direction's: one entry at t = 0 holding the configuration `harness/boot-defaults/ostep.json`.
- `fix-object/generate.py` is the program that wrote both. It does not run against the dataset as it stands: it reads a key of the library, `declared_class`, that no entry has, and stops before it writes either. The committed files are what is read.

The hand fixtures of the earlier harness, the `mock-*` folders, were removed when the harness was written again for the present direction (sub-task 14.11, 2026-12-31), and are at the tag `harness-before-14.11`.
