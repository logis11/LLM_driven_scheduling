# 13.2 — the audit: working analyses

The working files behind the audit record `_dev/docs/audit/jioh/2026-11-29-the-foreground-model-audit.md` (spec `_dev/docs/spec/jioh/task-13.2-the-audit.md`). The record is the consolidation and carries the final reading of each strand; the files here are the analyses as they were made.

- `model/` — the dataset's model, per archetype group: `foreground.md` (the six typing and operation applications), `playback-game.md` (the players, the call, the chat and game clients, the game chain), `build-batch.md` (the batch jobs and the build archetypes), `services.md` (the background services); each group's scripts and outputs in the folder of its name.
- `b1-reading.md` — rule B1's grounds read against the current scored terms, written before the model strand's verdicts; the record's B1 table states each premise's status with them.
- `pair-review-reading.md` — the calibrated table's pair review and the tuning procedure read against the merge.
- `diagnostics/` — `diagnose.py`, the trace diagnostics; `core.csv`, the 129 core files under `fixed` and `oracle` on `runs/rq0-second-gate/`; `tuning.csv`, the 240 tuning-set reruns on `runs/audit-tuning-reruns/` (`harness/experiments/audit-tuning-reruns.yaml`, `harness/tools/rerun.py`).

## `sources/` (local only, git-ignored)

The campaigns' released raw records the model strand read, each a GitHub release of this repository, downloaded with `gh release download <tag> -R logis11/LLM_driven_shceduling -p <asset>` into `sources/<release tag>/`, every asset's SHA-256 verified against `dataset/meas-releases.yaml` — but for `meas-ci-probes-2026-10-07` (the upgrade probe) and `meas-ci-2026-09-14` (the unpinned D3 campaign), which that registry does not list, checked against GitHub's reported digest. Releases: `meas-ci-2026-09-14`, `-09-18`, `-09-20`, `-09-25`, `-09-27`; `meas-ci-background-2026-09-19`, `-10-01`, `-10-02`, `-10-02b`, `-10-03`, `-10-03b`, `-10-03c`, `-10-04`, `-11-20`; `meas-ci-build-2026-09-18`; `meas-ci-desktop-2026-09-20`, `-10-05b`; `meas-ci-probes-2026-10-07`; `meas-ci-session-2026-09-24`. The archives are kept, their extracted members deleted; each group's `fetch.sh` or its analysis names the assets it read.
