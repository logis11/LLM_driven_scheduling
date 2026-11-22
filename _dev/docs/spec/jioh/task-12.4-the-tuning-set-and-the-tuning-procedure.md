# 12.4 — The tuning set and the tuning procedure

Sub-task 12.4 of 인지오's Phase 12 (`_dev/docs/spec/jioh/phase-12-the-calibrated-table-and-the-second-rq0-gate.md`, decisions 5 and 6, and decision 7's rule for an identical pair), decided on 2026-11-22: the driver table tuning set, a generated set of 160 files covering all 32 driver-table cells, and the tuning procedure, committed before any tuning run, by which the calibrated table (`docs/data-contracts.md` §10) is tuned per row.

## Scope

- The tuning set: what a tuning file is, how many a cell holds, its seeds, how it is built and scored (decisions 1 to 5).
- The objective a grid point is read by (decisions 6 and 7).
- The grid (decisions 8 to 10).
- The pick: the row's cap, its default and its four entries, ties, and the points left out (decisions 11 to 17).
- The identical pair: what the two rows state, its form in the table, and the contract change (decisions 18 to 20).
- What a tuning run is, what runs before the commit, what may change after it, who writes the table, and what the tuning record prints (decisions 21 to 25).
- The limits the procedure states (decision 26).

Out of scope: the tuning run, the freeze and the pair review (sub-task 12.5); the smoke of the frozen table and the cost response (sub-task 12.6); the second gate spec (sub-task 12.3), whose pins this sub-task leaves untouched.

## Locked decisions

### 1. A tuning file

A tuning file is its cell's C1 timeline (a `background_wanted: true` cell) or its cell's C7 counterpart recipe (a `false` cell) under a seed of its own. Its arrivals, its input window's margins and each operation's fraction of the window are the core file's. A length that depends on the seed is re-derived by the core file's own rule under the tuning file's seed. No timeline offset is drawn: the offsets that are a tuning file's own are the ones the compiler draws from its seed.

### 2. Five files per cell

Each cell holds five files, 160 in all. Its ground is `kalibera-ismm13`: repetition "must be done at the highest level that has random variation to avoid bias" (§3), in a tuning file the seed, and "We do not show counts of fewer than 5 executions as they could hardly be used to get the variance estimate right" (§11). The entry's `role` line in `docs/references.md` is extended to this use, on the quotations already verified there.

### 3. The seeds

Each mode has five seeds, each a keyed hash of the mode and the draw's index. Draw *i* of a mode's `true` cell is the C1 timeline under seed *i*; draw *i* of its `false` cell is the C7 counterpart recipe applied to that file, inheriting its seed.

### 4. How the set is built

The set is built under the generated layer's convention: a build product with a manifest of its own, not committed. No tuning artifact's hash appears in the core set's manifest or the variants manifest, and the tuning tool refuses a workload outside the tuning set's manifest.

### 5. A tuning file's terms

Each tuning file takes its core file's scored terms and weights verbatim, by a rule applied when the harness runs. The scoring spec gains no entry.

### 6. The objective

A grid point's reading on a tuning file is the configuration search's quantity (sub-task 11.4, `harness/experiments/rq0-config-search.yaml`, `reading`), carried whole: per scored term, the point's improvement over `fixed` divided by `fixed`'s value, signed, zero when the improvement is under the term's floor — 1,000 µs for latency-type terms, 0.01 for fraction-type terms (`docs/harness/metrics.md` §10) — weighted over the file's terms by the scoring spec's weights. The point is applied where the oracle applies its row, under the `focus` telemetry, `fixed` at the primary boot default. A row's objective is the mean of the quantity over its cell's five files.

### 7. A term whose value under `fixed` is 0

The division is read as its limit. A point that worsens such a term by the floor or more is out of the pick, listed with the term it worsened. A point that improves such a term by the floor or more ranks above every point with a finite quantity; such points are ordered among themselves by the term's raw value.

### 8. The grid's structure

The grid is one fixed list of points, the same for every row, and every algorithm has points at every cap value. MLFQ: the cap, the slice and the boost interval crossed; the queue count and the slice growth each moved alone, at the schema default slice and boost interval, under each cap. EDF: the cap and the residual slice crossed. LOTTERY: the slice crossed with the (cap, share) pairs of decision 10. FIFO: the cap alone. The two crossings rest on the executor's rules: the cap reaches a task only while it is in the batch class, which a task enters after one full slice of CPU since its last voluntary block (`docs/memos/2026-09-09-batch-class-rule-for-the-simulator.md`; `docs/recognition-vocabulary.md` §2); a task is demoted when its CPU within a boost interval reaches the slice (`ostep`).

### 9. The values on each axis

One rule, a clause per kind of field. Every axis holds the schema's two bounds and the schema default. A time field is filled with the 1, 2 and 5 multiples of each decade inside its range. A fraction is filled in four equal steps between its bounds. An integer count takes every integer in its range. A multiplier takes the powers of two in its range.

| Axis | Values |
|---|---|
| Slice (MLFQ's top slice, EDF's residual slice, LOTTERY's slice) | 0.5, 1, 2, 5, 10, 20, 50, 100 ms |
| MLFQ boost interval | 10, 20, 50, 100, 200, 500 ms, 1, 2, 5, 10 s |
| Batch bandwidth cap | none, 0.05, 0.275, 0.5, 0.725, 0.95 |
| MLFQ queue count | 2, 3, 4, 5, 6, 7, 8 |
| MLFQ slice growth | 1, 2, 4, 8 |
| LOTTERY batch share | 0.01, 0.15, 0.2325, 0.455, 0.6775, 0.90 |

The schema's ranges are design (`docs/recognition-vocabulary.md` §2) and no source grounds a spacing; the rule is stated as design and arithmetic.

### 10. LOTTERY's batch share under the cap

At each cap LOTTERY takes every share on its axis under the cap, and the cap itself as the upper bound of the share's legal range there; under no cap and under 0.95 it takes all six. That is 29 (cap, share) pairs.

The grid holds 820 points: MLFQ 534 (480 crossed, 36 for the queue count, 18 for the slice growth), EDF 48, LOTTERY 232, FIFO 6. The boot default is one of them.

### 11. The row's cap, its default and its entries

The pick runs twice per row. Over the whole grid, the picked point gives the row's default algorithm, that algorithm's parameters and the row's cap. For each other algorithm, the picked point among its points at that cap gives its entry.

### 12. When two points tie

The best point is the one with the highest mean quantity. A point ties with it when the best does not beat it by the floor or more on any term of any of the cell's files. "Scored best" in `docs/data-contracts.md` §10 is read to the floor.

### 13. Which point is picked

Among the tied points, the one that differs from the boot default in the fewest values, the algorithm, the cap and each parameter counting one each; among those, the one with the highest mean quantity; if still equal, the first in the grid's order.

### 14. Where the tuning set gives no reason to move

An entry no point beats by the floor is its algorithm's schema default, marked `basis: schema-default`; an algorithm's schema default at a cap is composed as the mapper composes a missing entry (`docs/data-contracts.md` §10). A row where nothing moves is the boot default whole. The two idle cells carry no scored term, so both idle rows are the boot default.

### 15. Points out of the pick

A point whose run fails a guard of the pinned guard spec, or holds a wait over 30 s by any of the four readings of `simulator/tools/wait_check.py`, on any of the cell's five files is out of the pick for that row, listed with the file and what it failed.

### 16. An algorithm with no surviving point at the row's cap

Its entry is the algorithm's schema default at the row's cap, marked `basis: schema-default`; its justification states that every point of that algorithm at this cap failed on the tuning set and names the failure.

### 17. The boot default failing on a tuning file

The boot default is treated as any other point. Where its run fails `starvation_floor` or the stimulus check of `tick_count`, its term values still serve as the reference the quantity divides by, it is out of the pick under decision 15, and the row moves to the best surviving point; the record names the file and the failure. A failure of `determinism` or `utilisation_sanity` is a program defect (decision 22).

### 18. What the two rows of an identical pair state

A mode whose two rows compose byte-identical default configurations keeps the tuned values. Each of the two rows states that the attribute showed no effect on that mode on the tuning set, and which of three cases it is: no scored term — neither row's tuning files carry a term; no gain past the floor — on neither row does any point beat the boot default by the floor; the same tuned point — both rows moved, to the same configuration. The wording is fixed and written by the tool. Each row is picked alone: no rule reads the other row of its mode.

### 19. The statement's form in the table

An optional field on the row, allowed on a calibrated table only, its value one of decision 18's three cases. The lint passes an identical pair only when both rows carry the field with the same case, and fails a row that carries it when its pair is not identical. The sentence in the row's `justification` is written from the field.

### 20. The contract change

The idle pair makes the case of the Phase 12 spec's decision 7 certain before any run (decision 14), so the contract change — the driver table schema's field and the lint's rule, `docs/data-contracts.md` §10 — is asked of 인경민 and 박이안 in this sub-task, not in sub-task 12.5. One memo under `docs/memos/`, in Korean, goes out with the procedure's commit and asks their agreement; it states that the field is optional, appears on the calibrated table alone and changes nothing the mapper composes. The contract changelog entry is written as proposed and is in force when both agree. The tuning run does not wait; the freeze does. If either objects to the field, the fallback is a fixed sentence in the row's `justification`, which changes the lint and not the schema and needs the same agreement. The form of the identical-pair statement is the one part of the table's output open at the commit, and a change to the fallback is not a deviation.

### 21. A tuning run, and what runs before the commit

A tuning run is any run of a tuning file under a configuration other than the boot default. The procedure is a committed file the tuning tool executes, carrying its pins, its SHA-256 recorded in the harness changelog. Before the commit, the tool is tested on the harness's hand fixtures, and the 160 files run once under the boot default, read for guards and cost alone, their scores unopened. That smoke leads only to a program defect fix or a change to how the run is executed; it changes neither the set, the grid nor a rule.

### 22. What may change after the commit

A program defect is fixed, its version string moves, the procedure's pin moves by a harness changelog entry naming the defect, and every run the fixed program executes is redone under the unchanged procedure; the tuning record states both runs. Any other change is a deviation: made only on evidence that reads no point's quantity, by a harness changelog entry stating the change, its cause and that evidence; the tuning record lists every deviation. The tuning set, the grid, the objective and the pick rules never change once a quantity has been read.

### 23. Who writes the table

The calibrated table is the tool's output, byte for byte: every value, every `basis`, the identical-pair field and every justification sentence. Nothing is edited by hand before the freeze. The pair review (sub-task 12.5) reads the table and reports; a row it judges wrong by theory is recorded there as a finding and left as tuned. Re-reading the recorded points reproduces the table's bytes.

### 24. Traces

The traces are deleted as the run goes.

### 25. The tuning record

Beside each row's mean it prints the row's spread across its five draws. For each picked row it prints the longest wait on each of its five files and marks any over 15 s, the reopen condition of the second gate spec's longest-wait line (`harness/experiments/rq0-second-gate.yaml`, `reopen_us`).

### 26. The limits the procedure states

- The tuning set is a second sample of the same 32 designs.
- Each row is tuned alone: the objective does not read the second gate's gap between `oracle` and `random`.
- A row left at the boot default gives `random` no improvement on the draws that land on it, which lowers `random`'s mean at the gate.
- A row cannot combine a moved queue count or slice growth with a moved slice or boost interval.
- The spacing rule and the schema's ranges are design; no source grounds them.
- A non-default entry can be one that failed a guard on its own row's tuning files (decision 16); it is left to the RQ3 experiment spec's session, where `llm_algo` first runs.

## Invariants

- No file the second gate spec pins, directly or through a pinned manifest's inputs — the scoring spec, the guard spec, the core set's manifest and the variants manifest with the build inputs they record, the daemon's and the simulator's sources — changes. Work that turns out to need one stops and goes to 인지오 as a deviation to decide.
- No tuning run touches a core-set file or one of their variants.
- The procedure is committed before any tuning run; every choice it makes rests on a reference, the executor's documented rules, the scoring spec or arithmetic, and never on a reading of a core-set file.
- Each row is picked alone, and no value in the calibrated table is written by hand.
