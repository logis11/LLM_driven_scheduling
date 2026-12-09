# Phase 13 — The merged foregrounds and the RQ0 gate asked again

Phase 13 of 인지오's section of `_dev/TODO.md`, decided on 2026-11-29: the dataset's model of the foreground applications corrected at its root, after the finding recorded in `docs/rq0-run-record.md` (the second RQ0 gate run's section, "the merged foregrounds, a finding after the opening") — 13 of the 19 judging files score an application the dataset carries as one task, every process of its tree and all its threads merged (the 9.5 interactive-typing slice's decision D14) — and the RQ0 gate asked again on the corrected model.

## Scope

- The ground for asking again, recorded before the audit.
- An audit of the chain that produced the finding.
- The dataset's model of the foreground corrected, and every set rebuilt.
- The executor's batch class rule judged again on the corrected model.
- The calibrated table tuned again; a third RQ0 gate pre-registered, run, read, recorded.

Out of scope: the second RQ0 gate spec's read-only configuration search (decision 4); the actual experiment.

## Locked decisions

### 1. The phase ends at the third gate's verdict

The phase runs through the audit, the dataset's correction and its rebuild, the calibrated table tuned again, the third RQ0 gate's pre-registration and run, and its verdict, record and memo. If the audit finds a problem outside the dataset, the phase is re-scoped.

### 2. The audit covers the chain that produced the finding

The dataset's model of the foreground — every archetype's merge of its tree (9.5 D14) and the per-input run's window rule (9.5 D13); the executor's batch class rule B1 read against the current scored terms (`input_latency`, `app_latency`); and, on every core and tuning file, the trace diagnostics: the share of the foreground's scored latency spent behind its own work and the share of its CPU received in the batch class. The audit widens only where the diagnostics show a new symptom.

### 3. The executor's change is in scope, after the dataset's correction

Rule B1 is judged again on the corrected dataset. Only if a problem remains there is a change asked of 인경민, by a memo and his agreement, and the phase waits on it. *Amended 2026-12-09 (13.4): 인지오 makes the change in the simulator, and a memo lets 인경민 know what changed and why.*

### 4. The second gate's configuration search is superseded

The read-only configuration search the second RQ0 gate spec's statement `failure-procedure` names on a fail is not run. It is recorded as superseded, with its ground — the cause placed upstream, in the dataset's model, by the trace evidence of the finding after the opening — in `docs/rq0-run-record.md`.

### 5. The tuning procedure is carried

The calibrated table is tuned again on the rebuilt tuning set by the committed tuning procedure (sub-task 12.4, as 12.6 widened its out-of-pick rule), and frozen. A change to the procedure is made only on evidence that reads no judging-file score, as a recorded deviation.

### 6. Asking again: the ground first, the pre-registration before any score

Early in the phase, before the audit, a route change entry in `docs/rq0-run-record.md` records asking the gate again against the second gate's statement `failure-procedure` — its clause that the fail is final and no further gate runs on these 19 files — with its ground, a measured model defect, and the second verdict standing as run; a memo informs 인경민 and 박이안. The third RQ0 gate spec's first pin is committed after the rebuild and before the tuning run produces a score. It reads link 1 of `docs/research-claims.md`'s chain at the attribute level: the mode held, the attribute flipped. Everything else in that spec is decided in its own session.

### 7. Phase 12 closes first

Phase 12's sub-task 12.8, its docs sweep, is done before Phase 13's work begins. The Backlog's hold-time item is restated to run after the third gate, on the corrected model. The result memo's open question — whether to start the experiment though the second gate failed — is closed, answered by this phase.

### 8. The second gate's outputs: kept through the audit

`runs/rq0-second-gate` and its cache stay on disk until the audit is done, and are deleted before the third run on 인지오's word; the traces and records of the runs the finding after the opening cites are kept apart.

### 9. Split tasks are visible as on a real machine

A task the correction splits out of a merged one is visible in telemetry as the measured process would be on a real machine.

### 10. Every set is rebuilt

The corrected library is blessed once over every set: the core set and its 78 sensitivity variants, the tuning set, and the five generated sets.

## Invariants

- No score on the corrected model is read before the third gate spec's first pin.
- The first and second RQ0 verdicts stand as run.
- Each deletion waits on 인지오's word.
