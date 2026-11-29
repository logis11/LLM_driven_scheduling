# 13.1 — The ground for asking again

Sub-task 13.1 of 인지오's Phase 13 (`_dev/docs/spec/jioh/phase-13-the-merged-foregrounds-and-the-rq0-gate-asked-again.md`, decisions 4 and 6), decided on 2026-11-29: the dated entry in `docs/rq0-run-record.md` recording the RQ0 gate asked a third time and the second gate's read-only configuration search superseded, the matching sentences in `docs/research-claims.md`, and the memo informing 인경민 and 박이안.

## Scope

- The run record's entry: where it sits, the route, what it is changed against in the second RQ0 gate spec's statement `failure-procedure`, its ground, its disclosure of the results already seen (decisions 1 to 5).
- `docs/research-claims.md`'s RQ0 passage (decision 6).
- The memo to 인경민 and 박이안 (decision 7).
- How the sub-task lands (decision 8).

Out of scope: the second gate's outputs kept through the audit and deleted on 인지오's word (Phase 13 spec, decision 8; sub-task 13.8); the second RQ0 gate spec `harness/experiments/rq0-second-gate.yaml`, pinned and not edited; the second gate's result memo `docs/memos/2026-11-29-the-second-rq0-gate-result.md`, whose 닫힘 section already points to this entry and memo; whether the judging set, K, g and N carry into the third RQ0 gate spec (decided in that spec's own session, Phase 13 spec, decision 6).

## Locked decisions

### 1. Where the entry sits

One entry, `### 2026-11-29 — the route change (sub-task 13.1)`, appended at the end of the second RQ0 gate run's section of `docs/rq0-run-record.md`, after `### 2026-11-29 — the merged foregrounds (a finding after the opening)`. The superseded configuration search is a bolded paragraph inside it, not an entry of its own. Nothing above it is edited, including the second gate's outcome bullet that states the search as owed. The record's opening paragraph adds the route change after the second gate's finding, and the header's `Updated` date moves.

### 2. The route

The RQ0 gate is asked a third time, on the dataset's foreground model once corrected: the audit, the correction and every set rebuilt, rule B1 judged again, the calibrated table tuned again, the third RQ0 gate pre-registered, run and read (Phase 13's scope).

### 3. What it is changed against

In the 12.2 route change entry's form, part by part, the second RQ0 gate spec's statement `failure-procedure`:

- **Crossed:** "no further gate on these 19 files".
- **Crossed:** "no re-tuning" — the calibrated table is tuned again by the committed tuning procedure, the tuning set's definition kept and its files rebuilt from the corrected library.
- **Superseded:** the read-only configuration search, on the same ground as the route (decision 4).
- **Kept:** the fail is final for this gate, the second verdict standing as run (fail, 9 of 19); link 1 of `docs/research-claims.md`'s chain reported as not shown on this dataset; the actual experiment does not open; the team's decision, the one the second gate's result memo records in its 닫힘 section.

### 4. The ground

On the affected judging files the second gate measured something other than link 1, in either direction; the entry claims no direction of the defect's effect on the verdict, and states that 5 of the 9 files that met g are among them. The files are stated as 12 with a false dependency the merge adds — VS Code's and Kdenlive's — and `c7-photo` with the batch-class share alone. The ground is the finding after the opening as measured, the audit (sub-task 13.2) still to come; if the audit places the cause outside the dataset, the phase is re-scoped (Phase 13 spec, decision 1) and a later entry records it.

### 5. The results already seen

The entry states that all 19 judging files' results under the calibrated table were seen, and that the defect was found after the opening. Beside that, the safeguards the Phase 13 spec locks, each by its content: the correction makes a split task visible as the measured process would be on a real machine (decision 9), resting on measurement of the real programs and not on any score; no score on the corrected model is read before the third RQ0 gate spec's first pin (the phase's invariant; decision 6); the tuning procedure is carried, changed only on evidence that reads no judging-file score, as a recorded deviation (decision 5). No counterfactual sentence on what would have been looked for had the gate passed.

### 6. `docs/research-claims.md`

In the same commit, one or two sentences after the RQ0 passage's "what comes after is the team's decision": the gate asked a third time, on the dataset's foreground model once corrected, citing the record's 2026-11-29 route change; the ground the merged foregrounds, a measured model defect; the second verdict standing as run; the configuration search superseded. The header's `Updated` date moves.

### 7. The memo

`docs/memos/2026-11-29-the-third-rq0-gate-asked.md`, in Korean, in the form of the 12.2 route change memo (`docs/memos/2026-11-21-the-route-change.md`), its header 닫힘 — nothing asked of either. It informs of the route, the superseded search and the second verdict standing. To 인경민: the simulator unchanged; rule B1 judged again after the correction (Phase 13 spec, decision 3); his earlier question on B1's intent, from the second gate's result memo, still welcome, feeding that judgement and blocking nothing. To 박이안: the correction splits tasks out of the merged foregrounds (Phase 13 spec, decision 9); what that changes in the files the daemon reads is stated when sub-task 13.3 decides the correction; nothing asked now, no daemon change known. `docs/README.md` gains its index row.

### 8. How the sub-task lands

Every edit is a doc on `main`, no worktree, in one `docs(jioh/phase-13): …` commit.
