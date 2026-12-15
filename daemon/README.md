# daemon/

The recognition daemon: visible projection → telemetry → recognizer → validator → config, emitting config schedules and recognition logs (`docs/daemon/daemon-guide.md`). Tree owner: 박이안.

> **Branch `exp/cfs-weights`.** There is no driver table and no batch class here. The scheduler is CFS throughout (`simulator/src/sim.cpp`, stage CW). At each query point the recognizer states how much each running process matters: a weight per process name on the cgroup v2 `cpu.weight` scale (1–10000, 100 the default, nice 0). CFS shares the CPU in proportion to those weights. Only the weights change between schedule entries; the algorithm and its params stay the boot default's (`harness/boot-defaults/cfs.json`). Overview: `docs/memos/2026-12-15-cfs-weights-branch.md`.

```
daemon.py                         # the daemon
tools/
  schedconfig/config_schema.py    # the config schema: CFS / MLFQ / EDF / FIFO params, weight range, nice → weight
  tests/                          # make test
```

```sh
pip install -r tools/requirements.txt
make test      # the daemon's contract tests; the llm condition runs from a stub, no network
```

## `daemon.py`

```sh
python3 daemon.py --workload   /abs/…/c2-p1a.workload.json \
                  --condition  llm --telemetry focus \
                  --boot-default /abs/harness/boot-defaults/cfs.json \
                  --responses  /abs/…/responses.jsonl \
                  --out-schedule /abs/…/schedule.json \
                  --out-log      /abs/…/log.json
```

| condition | what it proposes at each query point |
|---|---|
| `fixed`  | nothing. The boot default alone, every task at 100: the control. |
| `random` | a seeded draw per name: a nice value uniform in [-20, 19], converted as cgroup v2 does (`--seed`). |
| `focus`  | the focus holder's name at 932 (nice -10), the rest at 100: the foreground boost shipping desktops use. Nothing under `--telemetry names`. |
| `llm`    | Claude reads the snapshot (names, counts, focus) and answers a weight per name and a one-sentence reading (structured output). |
| `oracle` | the weights a search found best for this file (`harness/tools/weight_oracle.py`, read with `--oracle FILE`). At each query point, a weight per running name chosen to maximise the file's scoring terms against `fixed`. It never reads the ground truth. |

- **Validator.** Names not running at the query point are dropped. Weights are rounded and clamped into [1, 10000]. Provenance is `unmodified`, `clamped`, or `fallback` when there is no answer.
- **The llm condition.** The default model is `claude-opus-5-5` (`--model`), at effort `medium` (`--effort`). Refusals fall back server-side (`fallbacks: "default"`); a final refusal or an unparsable answer falls back to the boot default. Every answer goes into the record/replay store (`--responses`, JSON lines keyed by the SHA-256 of model, effort and prompt), so a rerun is byte-identical with no network. `--offline` refuses a store miss. Credentials: `ant auth login`, or set `ANTHROPIC_API_KEY`.
- **Stamping.** Entries are stamped at their query point (`latency_us` 0, as on `main`). The model's real latency is logged, not simulated.
- `--context-switch-us N` writes the simulator's context-switch cost into the schedule. When absent, the simulator uses its own default (5 µs).

Every other flag is required. Nothing goes to standard output, and exit 0 means both files were written (`docs/data-contracts.md` §11).

**Not ported on this branch**: the harness's driver-table machinery (runner pins, tuning, row grading, the RQ0 gates) and the mock daemon still expect the `main` daemon's `--driver-table` interface.
