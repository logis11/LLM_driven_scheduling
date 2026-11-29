# 13.2 — The audit

Sub-task 13.2 of 인지오's Phase 13 (`_dev/docs/spec/jioh/phase-13-the-merged-foregrounds-and-the-rq0-gate-asked-again.md`, decisions 1 and 2), decided on 2026-11-29: the audit of the chain that produced the second RQ0 gate run's finding after the opening, "the merged foregrounds" (`docs/rq0-run-record.md`) — the dataset's model of the foreground, the executor's batch class rule B1, the calibrated table's pair review, and the trace diagnostics on every core and tuning file.

## Scope

- The dataset's model of the foreground: every archetype's merge of its tree into one task (the 9.5 interactive-typing slice's decision D14) and the per-input run's window rule (its decision D13) (decisions 1 to 3).
- Rule B1 — the executor's batch class rule, a task that runs a long stretch without a voluntary block moved to the batch class — read against the current scored terms (decision 4).
- The calibrated table's pair review, `docs/daemon/calibrated-table-pair-review.md` (decision 5).
- The trace diagnostics on every core and tuning file: the share of the foreground's scored latency spent behind its own work, and the share of its CPU received in the batch class (decisions 6 to 8).
- What re-scopes the phase (decision 9).
- Where the audit's result is recorded and how the sub-task lands (decisions 10, 11).

Out of scope: the dataset's correction and the bless (sub-task 13.3); rule B1's verdict and any memo to 인경민 (13.4); any change to the calibrated table or to the tuning procedure (13.6); the deletion of the second gate's outputs (13.8, on 인지오's word).

## Locked decisions

### 1. The test for a foreground archetype: faithfulness to the real input-serving thread

A merge is a defect where it puts into the scored path work that the real program's input-serving thread does not wait for, judged from measurement of the real program. Where the merged stream matches what the real input-serving thread does — GIMP's one thread doing the unsharp-mask filter and serving the pointer events, if the evidence confirms it — the dataset is not at fault, and the symptom goes to the rule B1 strand (decision 4). The window rule (D13) is judged by the same test: the work charged to an input against the work the input-serving thread does before it serves the next.

### 2. The test for an archetype with no input-serving thread: demand and parallelism

A background, service or playback archetype's merge is a defect where the one stream differs from the measured tree in how much CPU it asks for at once or in when it blocks. Every archetype in `dataset/archetypes.yaml` is audited, under decision 1 or this one; each is given a verdict, faithful or a defect, with the real structure behind it.

### 3. The evidence: the released records first, a measurement inside the audit where they fall short

The tests are run first on the measurement campaigns' released per-thread scheduling records (`dataset/meas-releases.yaml`). Where they cannot settle an archetype's test, the audit names the open question and a new measurement to settle it is decided then; that measurement runs inside 13.2, and the archetype's verdict waits on it. Whether the same campaign also takes the values 13.3's correction needs is decided when the campaign is decided.

### 4. Rule B1: a reading of its grounds, no verdict

Each premise rule B1's memo (`docs/memos/2026-09-09-batch-class-rule-for-the-simulator.md` §4) rests on is read against the current scored terms (`input_latency`, `app_latency`) and against what the real programs do, and recorded as holding, failing, or depending on the dataset's correction. A real non-blocking foreground found under decision 1 is recorded as rule B1's own case. No verdict on a change; that is 13.4's (Phase 13 spec, decision 3).

### 5. The calibrated table's pair review

Every finding of the pair review is read for whether it rests on a behaviour of the merged model — which one, and the dataset property it depends on — and handed to 13.3 as what the corrected model is checked against. The strand also judges whether the committed tuning procedure itself (sub-task 12.4, as 12.6 widened its out-of-pick rule) relies on the merge; if it does, that is recorded as evidence for a deviation under the Phase 13 spec's decision 5, resting on the procedure's structure and on no judging-file score. No change to the table.

### 6. The files diagnosed

Every core file — the 51 base files and the 78 sensitivity variants — on their traces from the second gate run under `runs/rq0-second-gate/`, and every one of the 160 tuning files.

### 7. The tuning files' runs

The 160 tuning files are run on the current dataset under `oracle`, the boot default and each configuration the calibrated table picks, by an experiment spec committed before the runs, pinned to the current bless and the simulator's commit. Their traces are kept until the audit is done and deleted on 인지오's word.

### 8. A new symptom: a value no audited cause accounts for

Every file whose foreground shows a nonzero value on either diagnostic has that value traced to a cause from the other strands: a merge found a defect, a merge found faithful, a premise of rule B1 read as failing, or a pair-review reading resting on the merge. A symptom is new where no audited cause accounts for it, and the audit widens there (Phase 13 spec, decision 2). No numeric threshold.

### 9. What re-scopes the phase

A problem outside both the dataset and rule B1 re-scopes the phase (Phase 13 spec, decision 1): the scored terms' definitions, the simulator's executor beyond rule B1, the daemon, or the harness's measurement. Rule B1's own failures go to 13.4.

### 10. Where the result is recorded

An audit record under `_dev/docs/audit/jioh/`, in the form of the dataset audit before 9.15 (`2026-10-10-dataset-audit-before-9.15.md`): per archetype, the merge's verdict and the real structure behind it with any open measurement question; the rule B1 reading; the pair review reading; every diagnosed file's values traced to a cause. The working analyses under `_dev/research/jioh/task-13.2-the-audit/`. One dated entry in `docs/rq0-run-record.md`, stating where the audit placed the cause and pointing to the audit record — closing the audit the 13.1 route change entry names as to come.

### 11. How the sub-task lands

On `main`, as 11.4's configuration search spec and 12.7's run tooling did.

## Invariants

- No score on the corrected model is read; the audit runs on the current, merged model.
- Each deletion — the tuning files' traces, the second gate's outputs — waits on 인지오's word.
