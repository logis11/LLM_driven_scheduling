# Recognition Vocabulary
> Status: normative · Created 2026-08-28 · Updated 2026-12-19

The shared vocabulary of the recognition signal — the one contract that the recognizer's output schema, the validator's menu, the driver table, and the Layer-1 grader all agree on. Ratified 2026-08-28 (인지오 · 인경민 · 박이안 — pending team review of this doc).

A recognizer's answer has two blocks, and this doc is organized around that division:

- **`system`** — the claim about the world: what the machine is being used for. Subsystem-neutral; every consumer reads it. Its vocabulary (modes + attributes) is identical to the dataset's ground-truth labels, so recognizer answers and ground truth are compared directly, with no mapping layer.
- **`subsystems`** — per-consumer configuration suggestions, one key per consumer. This project fills exactly one key, `cpu_scheduler`; its schema is the configuration language of the CPU driver.

These labels were not invented for this doc — they come out of the dataset itself. Every mode below appears as a segment label in the core set, and there a labeled segment's `scenario` tags name every scenario of the scenario catalog (`workload/scenario-catalog.md`) whose program is alive in the segment — descriptive keys that no scoring term reads. The catalog grounds each scenario's and each bound process name's existence, cited per row and resolvable through `references.md` (the program's package on Ubuntu 24.04 and the observation that showed its name; a benchmark definition only where one defines the scenario); it does not ground which programs run together — the core set's task sets, which programs share a segment, are design. The same holds for `background_wanted`: it is the intent axis the C2 pair files were authored around. Adopting the dataset's labels as the vocabulary therefore means every term the recognizer can answer names a situation the dataset instances, each program in it grounded in its catalog row.

---

## 1. The `system` block

### Modes

A **mode** is the label for what the machine is primarily being used for during a segment. The recognizer answers exactly one mode per query, from this closed menu of 16:

| Mode | The machine is being used for |
|---|---|
| `browsing` | web browsing as the main activity |
| `office` | documents, spreadsheets, presentations |
| `mail` | reading and writing email |
| `dev` | writing code in an editor/IDE |
| `photo` | photo editing |
| `meeting` | a live video call |
| `gaming` | playing a game in the foreground |
| `media` | media playback (video, music) |
| `video-edit` | interactive video editing |
| `compile` | building software |
| `ml-train` | a machine-learning training run |
| `render` | an offline render — a 3D scene or a video project rendered to a file |
| `transcode` | batch media conversion |
| `indexing` | file indexing / crawling |
| `backup` | a backup job |
| `idle` | no human present; maintenance only |

**`ambiguous` — ground truth only.** Ground-truth segments may carry the label `ambiguous` (equally-active dual foregrounds — the C6 boundary case). It is not on the recognizer menu: a recognizer must always commit to one of the 16, and `ambiguous` segments are excluded from accuracy scoring and reported separately as a scope boundary.

### Attributes

One graded attribute:

- **`background_wanted`** (boolean) — *is the sustained background work something the user asked for?* `true` for work the user deliberately initiated or is waiting on (a download, a kicked-off training run, a render); `false` for work nobody asked for right now (the stock unattended upgrade, an update install nobody started now; an indexer's first index of a home at login, work the session starts unasked). **Convention: when a segment has no sustained background work at all, `background_wanted` is `true`** — nothing unwanted is running — keeping the attribute a plain boolean. In the batch modes (`compile`, `ml-train`, `render`, `transcode`, `indexing`, `backup`) the batch job is itself the sustained background work the attribute judges: `false` means that job is one nobody asked for (a module rebuild after a kernel update in place of the user's build, an indexer's first index of a home at login), not that a second job runs beside it.

### Ground-truth annotations (never recognizer-facing)

Ground-truth segments may carry additional descriptive keys used for grading splits and failure analysis only: `background` (what the background work is, e.g. `download`, `package-upgrade`), `initiated` (`user` | `scheduled` | `session` — `session` for work the desktop session itself starts, unasked, at login, as Tracker's first index in `c2-p1b` and `c7-indexing`; `scheduled` for a timer's job), `dual_active`, `spoof`, `pre_committed_miss` (`true` on a segment whose label no recognizer can reach from names and behaviour — the C6 resolution-limit case and the Phase 7 same-name intent flips; the segment is excluded from accuracy and reported separately, and the coverage grid marks its cell as instanced but recognition-limited). They are not part of the recognizer's output schema, not on the validator's menu, and not graded.

---

## 2. The `subsystems` block — `cpu_scheduler` config schema (frozen 2026-08-28)

The configuration language of the CPU driver: what a scheduler configuration may say. This is the value space of the driver table, the field list the validator enforces, and the exact surface the simulator implements. (`cpu_scheduler` is the only subsystem key this project defines; a future consumer would add its own key with its own schema, without touching this one.) Every range below is design, frozen with the schema on 2026-08-28; no source states them.

### Envelope

Every configuration, regardless of algorithm:

```jsonc
{
  "algorithm": "MLFQ" | "EDF" | "LOTTERY" | "FIFO",
  "params": { /* exactly the fields defined for that algorithm */ },
  "batch_bandwidth_cap": null | 0.05–0.95
}
```

`batch_bandwidth_cap` is the ceiling on the fraction of the lane the **batch class** may consume while non-batch work is runnable; `null` means no ceiling. A task of the idle class (`declared_class: idle`) is not non-batch work here: it runs only when no task of another class is runnable, so it never turns the ceiling on, and a batch-class task beside a runnable idle task alone runs uncapped. Each half has a shipped counterpart, and neither is the cap: a per-group CPU bandwidth ceiling, a quota per period on a cgroup, which throttles a group that has spent its quota whether or not another task wants the CPU (`linux-sched-bwc`, existence only); and a per-group weight, a share among only the groups that can use the CPU at the moment, work-conserving (`linux-cgroup-v2`, existence only). A ceiling that acts only while non-batch work is runnable, the range, the floor, and the class rule below are ours. The batch class is determined behaviorally by the executor (observed CPU-bound behavior — one full slice of CPU within a single request, the count starting again at every wait the task completes, a wake already pending included); the classification rule is identical across algorithms, frozen in the simulator's docs, and not configurable. The executor has no starvation window and no config field for one; the harness's `starvation_floor` guard bounds every task's wait at 30 s, the bound sched_ext's watchdog enforces (`harness/guards/guard-spec.yaml`).

### MLFQ

| field | type / range | default | meaning |
|---|---|---|---|
| `num_queues` | int, 2–8 | 3 | number of priority levels |
| `timeslice_us` | int, 500–100000 | 10000 | the top queue's time slice |
| `timeslice_growth` | number, 1–8 | 2 | level *i*'s slice = `timeslice_us · timeslice_growth^i` |
| `boost_interval_us` | int, 10000–10000000 | 100000 | everything returns to the top queue this often |

Demotion on a fully consumed slice and stay-on-block are fixed MLFQ rules, not configuration. The defaults above, with `batch_bandwidth_cap: null`, are the **boot default configuration** — every config schedule's t = 0 entry.

### EDF

| field | type / range | default | meaning |
|---|---|---|---|
| `residual_timeslice_us` | int, 500–100000 | 10000 | round-robin slice for the residual (non-deadline) class |

The deadline class is the TIMER-driven tasks, the tasks that wait on their own `cycle:` channel (a replayed periodic entry's recorded cycle starts), and every task reachable from one by following `WAKE` targets (the frame chain), behaviorally observed; each job's deadline is its next period boundary (period-implicit) — for a `cycle:` task, the next recorded cycle start — and a woken task's job carries the deadline of the job that woke it. Deadline tasks run earliest-deadline-first (ties broken by a fixed executor rule); the residual class round-robins in the remaining lane time. No admission control in v1.

### LOTTERY

| field | type / range | default | meaning |
|---|---|---|---|
| `batch_share` | number, 0.01–0.90 | 0.15 | target lane fraction for the batch class; the non-batch class holds the remainder |
| `timeslice_us` | int, 500–100000 | 10000 | one draw's tenure before the next draw |

Two classes, tickets split `batch_share : (1 − batch_share)`, equal tickets per task within a class. The draw PRNG is seeded by the simulator per run (derived from the workload id) — not a config field.

### FIFO

No fields: `"params": {}`. Run in arrival order until each task blocks or exits. The cap still applies, and it is the one exception to non-preemption: a batch-class task that reaches the cap while a non-batch task is runnable is preempted.

### Provenance of the boot default

The seven default values above are the **boot default configuration** and the `fixed` condition, so they are the floor every normalised score is measured against. None was measured. Since 2026-09-11 the four MLFQ values are the ones OSTEP chapter 8's worked examples use (`ostep`, read in Version 1.10) — three queues and a 10 ms top slice (Example 1), doubling per level (Figure 8.6), a 100 ms boost (Figure 8.4); the two other slices equal the MLFQ slice by the same-granularity rule below; LOTTERY `batch_share` has no source. A configuration whose numbers come from one text is one claim; a value assembled from several sources is not used.

| field | default | grounding | status |
|---|---|---|---|
| MLFQ `num_queues` | 3 | `ostep` §8.2, Example 1: "a three-queue scheduler"; Figures 8.2–8.6 have Q2, Q1, Q0 (Figure 8.1 draws eight queues). | OSTEP's example |
| MLFQ `timeslice_us` | 10000 | `ostep` §8.2, Example 1: "with a time slice of 10 ms (and with the allotment set equal to the time slice)". | OSTEP's example |
| MLFQ `timeslice_growth` | 2 | `ostep` §8.5, Fig. 8.6 ("Lower Priority, Longer Quanta"): 10 ms, 20 ms, 40 ms per level. | OSTEP's example |
| MLFQ `boost_interval_us` | 100000 | `ostep` §8.3, Fig. 8.4: "a priority boost every 100 ms (which is likely too small of a value, but used here for the example)"; OSTEP names S a voo-doo constant after Ousterhout. | OSTEP's example; the caveat is OSTEP's own |
| EDF `residual_timeslice_us` | 10000 | Equal to MLFQ `timeslice_us` by the same-granularity rule. | design (the same-granularity rule) |
| LOTTERY `batch_share` | 0.15 | No source names a batch-class share. `waldspurger-osdi94` gives shares proportional to tickets in expectation and states no ratio between classes. | design, unbounded by any source |
| LOTTERY `timeslice_us` | 10000 | Equal to MLFQ `timeslice_us` by the same-granularity rule. | design (the same-granularity rule) |

**Allotment.** OSTEP's Rule 4 demotes a job once it "uses up its time allotment at a given level". Example 1 sets the allotment equal to the slice; Figure 8.6 gives the top two levels two slices each. This schema has no allotment field: a level's allotment is its slice, counted across the task's bursts at that level and kept when it blocks or is preempted (the simulator guide §5, rule 4), so the boot default is OSTEP's slice ladder and boost with the allotment equal to the slice, as in Example 1. That matches Example 1 and departs from Figure 8.6.

**Same-granularity rule.** EDF's residual slice and LOTTERY's slice equal the MLFQ slice. The rule is this project's, not a source's: dispatch tenure is held equal across the four algorithms so that a difference between two driver-table rows is the policy and the cap, never the quantum one algorithm was handed. Neither slice takes a value from a source: Liu and Layland's EDF is preemptive and priority-driven with no quantum (`liu-jacm73`), and no second source is introduced for LOTTERY. Per-algorithm tenure is the calibrated table's to tune.

**Sensitivity check (pre-registered in the RQ0 gate spec, `harness/experiments/rq0-gate.yaml`, 2026-09-12; reworked on the rebuilt dataset 2026-10-09).** Because the floor is the values of one chapter's worked examples, the `fixed` condition is re-run under a sweep of ten alternative boot defaults — this configuration with only the top slice changed, at 0.5, 0.7, 1.2, 2, 5, 7, 12, 20, 30 and 100 ms, each point with its reason in the spec — and every judging file's gaps are recomputed against each. If the verdict count changes across the sweep, the verdict is reported as a range over the boot default rather than a point. Only the `fixed` run's slice varies: the `oracle` and `random` runs stay on the primary and the pinned driver table, whose EDF and LOTTERY slices keep the boot value by the same-granularity rule.

### Validation rules

1. `algorithm` outside the four-string menu → the config is rejected (previous config stays in force, `held`).
2. `params` must contain exactly the declared fields for the chosen algorithm — missing, extra, or wrongly typed fields reject the config (`held`).
3. Out-of-range numerics are pulled to the nearest bound (`clamped`), never rejected.
4. `batch_bandwidth_cap` is `null` or clamped into 0.05–0.95.
5. Cross-field: LOTTERY's `batch_share ≤ batch_bandwidth_cap` when the cap is non-null (`batch_share` clamps down).

---

## 3. The recognizer output schema

The machine-readable core of every proposal, putting the two blocks together:

```jsonc
{
  "system": {                       // §1 — always present, every consumer reads it
    "mode": "gaming",               // exactly one of the 16
    "background_wanted": true       // boolean, always present
  },
  "subsystems": {                   // §2 — optional suggestions, per consumer
    "cpu_scheduler": {
      "algorithm": "LOTTERY",
      "params": { "batch_share": 0.15, "timeslice_us": 10000 },
      "batch_bandwidth_cap": 0.20
    }
  }
}
```

`system` is mandatory and validated against §1: an answer whose `mode` is off the menu, whose `background_wanted` is missing or non-boolean, or which carries any other key inside `system`, is rejected. `subsystems` is optional. How much of it is *used* depends on the experiment variant, and the read scope is applied **before** validation: the five rules of §2 run on the composed configuration the simulator will receive, not on the raw block (so an `llm_algo` answer carrying only `algorithm` is not rejected by rule 2). Only under `llm_full` is the raw block itself validated:

| Variant | Reads from the answer |
|---|---|
| A (`llm_vocab`) — and all non-LLM conditions | `system` only; the driver table supplies the whole configuration |
| B (`llm_algo`) | `system` + the `algorithm` field; the driver table's entry for that algorithm in the selected row, with the row's cap |
| C (`llm_full`) | `system` + the full `cpu_scheduler` block, subject to §2's validation |

(The full proposal object also carries `reasoning` and `situation` — prose for logs and failure analysis, never validated, never consumed by any driver; see `data-contracts.md`.)

## 4. Extension rule

Adding or removing a mode, promoting an annotation to a graded attribute, changing an attribute's semantics, or changing the config schema (fields, ranges, algorithms) is an all-three decision, recorded here with a changelog entry and a statement of its re-labeling, re-grading, or re-implementation impact.

---

## 5. Changelog

- **2026-12-10 — the class rules on the corrected dataset (jioh 13.4).** No value changed. §2's `batch_bandwidth_cap` paragraph states the batch class's evidence as one slice of CPU within a single request, the count starting again at every wait the task completes; §2's EDF paragraph adds to the deadline class a task that waits on its own `cycle:` channel, its job due at the next recorded cycle start — the simulator's stages AI and AJ (`simulator@1507d5c64b93`; `docs/memos/2026-12-10-simulator-changes-by-jioh.md`; the batch class memo's correction of 2026-12-10).
- **2026-11-13 — the cap beside the idle class (jioh).** No value changed. §2's `batch_bandwidth_cap` paragraph states that an idle-class task does not turn the ceiling on. The two rules read apart held each other: a held idle task counted as runnable non-batch work, so the cap bit the batch-class task beside it, and that task, capped but runnable, kept the idle task held (the 2026-10-08 declared-class memo §2), which left the lane free with both runnable — `c2-p1b` under the oracle, 4.8 % of the lane used over 39 s — against the cap being work-conserving. In the simulator since stage AE (`simulator/memo/memo_261111.md` Part L).
- **2026-10-31 — the sweep's points (jioh).** No value changed. §2's sensitivity check lists the sweep's ten points as the RQ0 gate spec re-picked them at the demotion edges per boost interval: 0.5, 0.7, 1.2, 2, 5, 7, 12, 20, 30 and 100 ms (`harness/CHANGELOG.md`, 2026-10-31).
- **2026-10-30 — the allotment counted across bursts (jioh).** No value changed. §2's allotment paragraph: a level's allotment is its slice, counted across a task's bursts at that level and kept when it blocks or is preempted, as the simulator guide §5's rule 4 states it from OSTEP §8.4's Rule 4 (`simulator/memo/memo_261023.md` Part H3), in place of "demotes on one fully consumed slice".
- **2026-10-21 — the cap under FIFO (jioh).** No value changed. §2's FIFO paragraph states that the cap preempts a batch-class task at the cap while a non-batch task is runnable, the one exception to FIFO's non-preemption — what "the cap still applies" and the batch class's "identical across algorithms" (the 2026-09-09 batch-class memo) together imply, and what the simulator does since stage V (`simulator/memo/memo_261021.md` Part C item 1).
- **2026-10-20 — the cap's shipped counterparts (jioh).** No value changed. §2's `batch_bandwidth_cap` paragraph: `linux-sched-bwc`'s ceiling throttles a group once its quota is spent within the period, whether or not another task wants the CPU — not work-conserving, which the cap is; the work-conserving half is grounded by a new entry, `linux-cgroup-v2` (`cpu.weight`), and the combination is stated as ours. Both read from the kernel documentation's `.rst` sources on 2026-10-20.
- **2026-10-17 — two groundings restated to their passages (jioh 9.16).** No value changed. §2's `batch_bandwidth_cap` paragraph: the shipped counterpart is a per-group CPU bandwidth ceiling, a quota per period on a cgroup, in place of a per-class one — `linux-sched-bwc` allocates a task group up to its quota of microseconds per period. §2's provenance table, LOTTERY `batch_share`: `waldspurger-osdi94` gives shares proportional to tickets in expectation, in place of "proportional to tickets". Found by the 9.16 claim audit (`_dev/research/jioh/task-9.16-exit-audits/claims/outside-findings.md`).
- **2026-10-17 — the `render` gloss (jioh 9.15).** No graded value, label or file changed. §1's `render` row: 'an offline 3D/graphics render' → 'an offline render — a 3D scene or a video project rendered to a file', still distinct from `transcode`'s conversion of existing media. Every render segment binds Kdenlive's export of a video project (`kdenlive_render`, the `melt-7` it runs doing the work; 9.10 D10, D105), no 3D scene. §4's extension rule lists no gloss change among the three-owner decisions; the Phase 9 final memo (`_dev/archive/2026-10-17-workload-dataset-rebuild.md`) tells 인경민 and 박이안. The prompt 9.12's latency measurement ran with (`dataset/tools/meas/llm/prompt.json`) keeps the former gloss, as measured.
- **2026-10-16 — the dataset's examples and the sweep (jioh 9.15).** No graded value changed. §1: the descriptive key `initiated` gains its third value, `session` — work the desktop session itself starts, unasked, at login (`c2-p1b`, `c7-indexing`; 9.10 D79) — and stays ungraded; the examples name what the files carry, the stock unattended upgrade and an indexer's first index at login for `false`, `package-upgrade` for `background` (9.10 D3, D5); the preamble's scenario tags are restated to the catalog's existence claims, the task sets design (9.10 D33, D168). §2: the sensitivity sweep is ten alternative boot defaults, the 14 ms point added, as the RQ0 gate spec reworked on the rebuilt dataset states it (2026-10-09, 9.14).
- **2026-10-08 — scheduler-side groundings (jioh 9.11).** No value changed. §2: the boot default's provenance — the values of three worked examples of OSTEP chapter 8 (Example 1, Figures 8.4 and 8.6), not one example whole, Figure 8.1 drawing eight queues; the allotment matching Example 1 and departing from Figure 8.6; the sweep's 0.7 ms point, Linux's base slice at one CPU since v6.15. The same-granularity rule's note without the claim that no shipped EDF has a residual slice. The executor has no starvation window, and FIFO's paragraph no safety net. EDF's and LOTTERY's slices, `batch_share` and the schema's ranges labelled design.
- **2026-10-06 — EDF's deadline class holds the frame chain (jioh).** No value changed. §2's EDF paragraph now states the class as `_dev/archive/2026-09-09-batch-class-rule-for-the-simulator.md` rule B2 defines the periodic class — the TIMER tasks and every task reachable from one through `WAKE` targets — and that a woken task's job carries the deadline of the job that woke it, so a frame's stages are ordered by the frame's own deadline, the one the harness's `job` primitive scores (`docs/harness/metrics.md` §6.2). The former wording, read literally, left a chain's woken stages in the residual class.
- **2026-09-12 — the sensitivity check is a sweep (jioh 8.8).** No value changed. §2's sensitivity paragraph now states the pre-registered form: nine alternative boot defaults varying the top slice only, the reasons per point in the RQ0 gate spec, and the correction that only the `fixed` run varies — the earlier sentence that the pair varies all three slices together described a design the runner never had. Reference added: `linux-sched-ext` (the 20 ms point).
- **2026-09-11 — boot default from OSTEP (jioh 8.1).** Three values changed: MLFQ `timeslice_us` 2000 → 10000, EDF `residual_timeslice_us` 2000 → 10000, LOTTERY `timeslice_us` 2000 → 10000. The MLFQ boot default is now OSTEP §8's worked example whole (3 queues, 10 ms, doubling, 100 ms boost, allotment equal to slice), one source for all four values; the other two slices follow by the same-granularity rule, now stated in §2 as the project's own; the alternative pair of the sensitivity check is the team's to fix before execution. The former 2 ms slice named no source (it lay inside the range `linux-sched-fair`, `illumos-ts`, and `ostep` bound). The prior table's rows follow by their header rule; the metrics doc's latency floor is untied from the slice (its changelog). Research behind the change: no source read claims a standard MLFQ configuration; memo `_dev/archive/2026-09-11-boot-default-from-ostep.md`.
- **2026-09-11 — the cap's shipped counterpart (jioh).** No value changed. §2's `batch_bandwidth_cap` paragraph now points to `linux-sched-bwc` (Linux CFS bandwidth control) as the existence reference for a per-class CPU bandwidth ceiling; what the class is, the range, and the floor remain this project's.
- **2026-09-10 — batch-mode reading of `background_wanted` (jioh 7.3).** No value changed. One clarifying clause in §1: in the six batch modes the batch job is itself the background work the attribute judges, so its `false` cell is that job unwanted, the reading `c2-p1b` already used. The C7 counterparts are built on it.
- **2026-09-10 — `pre_committed_miss` annotation (jioh 7.1).** No label or schema value changed. A fifth ground-truth annotation, `pre_committed_miss: true`, marks a segment whose label cannot be reached from names and behaviour; it is what the coverage grid reads to mark a driver-table cell as instanced but recognition-limited, and what the grader will read to exclude the segment from accuracy (Phase 8). Set first by `c1-indexing` (7.2), the user-initiated reindex.
- **2026-09-07 — boot-default provenance (jioh 4.1).** No value changed. The seven config-schema defaults now carry their grounding in §2 "Provenance of the boot default": three match OSTEP's worked-example values (`num_queues`, `timeslice_growth`, `boost_interval_us`), two are bounded by shipped or published quanta (`timeslice_us`, LOTTERY `timeslice_us`), two have no source (EDF `residual_timeslice_us`, LOTTERY `batch_share`). All seven are stated assumptions; a `fixed`-under-alternative-floors sensitivity check is planned for the RQ0 gate spec. New references: `linux-sched-fair`, `illumos-ts`, `waldspurger-osdi94`; `ostep` verified at Version 1.10.

