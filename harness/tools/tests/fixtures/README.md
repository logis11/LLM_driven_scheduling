# fixtures

Two reference fixtures of the simulator, kept here because the simulator's own check reads them at this path (`simulator/tests/test_spawn_children.py`, run by `make -C simulator/src check`; `simulator/tools/replay_fixtures.py`). The harness's suite reads neither.

- `fix-object/`, `fix-tree/` — each a compiled `workload.json` built by the dataset's job builders as they were before the change of direction, the reference simulator's `reference-trace.jsonl` for it, and a `worked.md` that reads the trace; `fix-object/generate.py` rebuilds both.

The hand fixtures of the harness before sub-task 14.11 — the `mock-*` folders — are at the tag `harness-before-14.11`.
