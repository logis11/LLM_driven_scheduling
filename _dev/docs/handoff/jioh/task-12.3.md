# Handoff — task 12.3 The second RQ0 gate spec (2026-11-22) — the first pin committed, the final pin after 12.6

Spec `_dev/docs/spec/jioh/task-12.3-the-second-rq0-gate-spec.md` (decisions 1–23). Research folder `_dev/research/jioh/task-12.3-the-second-rq0-gate-spec/`. On `main`, not pushed: `99b4a259`.

## Where it stands

- **The first pin is `99b4a259`** (2026-11-22): `harness/experiments/rq0-second-gate.yaml`, SHA-256 `72ba5a70f056cd57805257b5cdc07dbf8e8424bfdfc2e8a8cccd445709411e82`, recorded in the harness changelog's entry "2026-11-21 — the second RQ0 gate spec at its first pin". Its driver table is pinned by its path alone, `daemon/driver-table/calibrated.yaml`; the lint accepts it, the runner and the evaluator refuse it.
- **Two readings settled in the session, both in the spec:**
  - The judging-set decision's "a file whose two rows no longer differ on its term" is applied from the table's bytes: the criterion's `label_pairs` maps each judging file to the file across its label-varying pair (the C2 pair's other half, or the C1 base and its C7 counterpart), and a judging file whose two rows compose byte-identical default configurations counts as not meeting g. On the prior table no pair does.
  - Statement `idle-class-files`'s re-entry sentence is kept, marked as the first gate's rule, not applied to this gate.
- **Also in the commit:** the data contracts' §10, §12 and §14 entry; the memo `docs/memos/2026-11-21-the-second-rq0-gate-spec.md`; the fixed simulator's integration gate re-shown; `tools/pin_diff.py`; suite 438 passed.

## Next — the final pin, after 12.6

1. Add `sha256` to `pins.driver_table`, the frozen calibrated table's (12.5).
2. A program's version string only where a defect fix moved it (`pins.simulator`, `pins.daemon`).
3. Guard exemptions guard evidence forces, each with its reason, appended after the c6-dual exemption; the C2 pair exemptions (statement `c2-pair-exemption`) on the `oracle` runs of each pair whose two rows compose one configuration on the frozen table, read off its bytes alone.
4. The lines 12.6's cost response sheds, in `shed_order`, each `not_run: {cost_evidence}`, its variant files or boot defaults removed from the lists.
5. A second harness changelog entry recording the spec's new SHA-256.
6. `python3 harness/tools/pin_diff.py --spec harness/experiments/rq0-second-gate.yaml`: exit 0, its C2 pair findings empty; anything outside the list is a deviation, entered in statement `deviations` with its changelog entry (decision 6).

## Facts worth not rediscovering

- 12.5's tuning-run record names the first pin's commit, `99b4a259`, and the SHA-256 above (decision 7).
- `pindiff.first_pin_commit` takes the oldest commit that added the spec (`git log --diff-filter=A`): the spec is never deleted and re-added.
- `harness/runner.yaml` (git-ignored) still names `simulator@0d323c84470a`; the spec pins `simulator@841dc81131cb`. The integration gate ran from a scratch copy; the runner reads the machine configuration's version against the pin.
- `label_pair_rows` and `pindiff.c2_pair_exemptions` read the same two rows (`evaluator.pair_rows`); both read the table's bytes, no score.
- The suite with `-m "not coreset_wide"` takes about 4 min; `test_second_gate.py` alone about 1.5 min.
