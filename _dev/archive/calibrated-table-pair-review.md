# Calibrated table — pair review

> Status: record · Created 2026-11-26 · Updated 2026-12-10

The check before the freeze of `daemon/driver-table/calibrated.yaml`, SHA-256 `2ae0be7d2bfe8248c0184d29a2c34be1b7b639c2727a5da447d35d20f3dbc166`, the tuning tool's output (`harness/CHANGELOG.md`, 2026-11-26). For every pair of rows the experiment holds against each other, one written judgement on the rows' default configurations: the values that differ between them, the scored term of each exercising core file those values can reach by the executor's rules, and whether the difference runs the way the scoring weights in `harness/scoring/scoring-spec.yaml` say. That is the prior table's pair review's sentence test (`prior-table-pair-review.md`) re-aimed at tuned rows: the row whose files weight a background job's term gives that job no less than the other row does, and the row whose files score the foreground alone gives the foreground no less. A pair that fails it is a finding, and the row stands as tuned. Each judgement is a prediction about the core files, none of which has run on this table. A row's three other entries are not reviewed.

It rests on the table, its tuning record (`harness/experiments/calibrated-table-tuning/record.json.gz`), the dataset's designs — the compiled core files the second RQ0 gate spec's pinned manifest holds, their run lengths and keystroke counts read off those files, and the scoring spec — the executor's rules, the references, and the prior review's findings. It reads no point or report of the configuration search and no report of the first RQ0 gate.

Three lists, as the prior review's: the 16 same-mode pairs (`wanted=true` against `wanted=false`), the three C2 row-pairs as their files exercise them, and the 16 C7 pairs, each C1 base against its counterpart. Rows no judging file exercises are reviewed too, because `random` draws over all 32.

## The table's rows

Each row was picked alone over the procedure's 820 points on its cell's five tuning files (`harness/experiments/calibrated-table-tuning.yaml`). Sixteen of the 32 rows moved from the boot default — MLFQ, a 10 ms slice, a 100 ms boost interval, three queues, slice growth 2, no cap. No row moved the queue count or the slice growth, and no row's default is LOTTERY. The twelve `true` rows and four `false` rows left at the boot default are the cells where no point beat it by the floor on any term of any of the cell's files — every one of the 820 tied with it, the mean quantity 0 (the record):

- the C1 bases of browsing, office, mail, dev, photo, video-edit, meeting and gaming hold the foreground alone, no background job among their tasks;
- media's two files hold the players alone and a counterpart the boot MLFQ already serves (prior finding 5, below);
- indexing's and backup's background job declares the idle class (rule 4);
- neither idle file carries a scored term.

Four modes' two rows therefore compose one configuration, each row carrying the calibrated table's `identical_pair` field (`docs/data-contracts.md` §10): `media`, `indexing` and `backup` `no-gain-past-the-floor`, `idle` `no-scored-term`. The table composes 14 distinct default configurations.

## The rules a judgement applies

The executor's rules, at `simulator@841dc81131cb`:

1. **The cap** is a work-conserving ceiling on the batch class's CPU — a token bucket at the cap's rate, one batch slice deep (`simulator/src/sim.cpp:756`) — and reaches a task only while it is in the batch class (RQ0 gate spec conformance item (d)).
2. **The batch class** (rule B1 of `docs/memos/2026-09-09-batch-class-rule-for-the-simulator.md`): a task enters it once it has consumed one full slice of CPU since its last voluntary block, and leaves it at its next voluntary block. The slice is the running configuration's — `timeslice_us` under MLFQ and LOTTERY, `residual_timeslice_us` under EDF, the boot default's 10 ms under FIFO (`simulator/src/sim.cpp:934–936`) — so a tuned slice moves the class's edge too.
3. **The periodic class** (rule B2): a task whose program holds a `TIMER`, and every task its `WAKE`s reach, is never batch class; it is EDF's deadline class, served by deadline before the residual class.
4. **The strict idle class** (`docs/memos/2026-10-08-declared-scheduling-class.md`; conformance item (e)): a task declaring it runs only when no other-class task is runnable, under every algorithm; no value reaches it.
5. **MLFQ** (`ostep`, chapter 8, rules 4 and 5; `docs/simulator/simulator-guide.md` §5): a task is demoted when its CPU at a level within a boost interval reaches that level's slice, and every boost interval returns every task to the top. A boost interval below the top slice demotes no task, and one equal to it only a task that runs the whole interval, so the top level runs round robin at the slice.
6. **EDF**: the deadline class by earliest deadline, then the residual class round robin at the residual slice.
7. **LOTTERY** (`waldspurger-osdi94`; `simulator/src/sim.cpp:423–428`): no row's default.
8. **FIFO**: a task runs until it blocks, and a wake never preempts; the cap still parks a batch-class task over its rate (`simulator/memo/memo_261020.md`, Part F4: under FIFO the cap preempts).

The prior review's findings a judgement rests on: **1** — the cap does not reach a background task the lane leaves nothing for, and `c2-p2a`'s download in its window is its launch phase of short runs, which the boot MLFQ gives more CPU than EDF does (3.0 s against 1.1 s); **5** — the frame chain, the call and the players are deadline class, so under EDF they are served first, while the boot MLFQ's 100 ms boost hands a residual hog a 10 ms slice inside a frame with 0.8–1.7 ms of slack, demotes the call in about 0.97 of its boost intervals on `c7-meeting`, where it misses about 0.20 of its jobs, and keeps every tick on `c7-media`; **7** — the idle class takes the indexing and backup pairs off the attribute axis, their six files reporting-only; **8** — `c7-mail`'s cut holds no keystroke, so its term reads the mailer's own wakes and the file is reporting-only; **9** — a keystroke costs the office writer and the mail client about 5 ms, the browser about 4 ms and VS Code about 78 ms, which is demoted within it and under the boot default shares the bottom queue with the batch job, while Kdenlive and GIMP carry no keystroke stream and their terms read their own wakes; **10** — the counterparts' P99s rest on few keystrokes.

## A. Same-mode pairs

| mode | `true` row | `false` row | what the difference reaches | direction agrees |
|---|---|---|---|---|
| browsing | boot default | slice 20 ms, boost 1 s, cap 0.05 | On `c7-browsing` (judging, 84 keystrokes) the upgrade is CPU-bound and batch class at either slice, so the 0.05 cap holds it (rules 1, 2); the browser's runs (p99 4.9 ms) block inside either slice at the top level, and the 1 s boost returns the upgrade to the top a tenth as often (rule 5). On the `true` row `c1-browsing` holds the browser alone; `c3-workday`'s build (progress 0.5) is held by no cap | yes: each moved value lowers the browser's waits behind the unwanted upgrade; the `true` row holds no wanted work at a ceiling |
| office | boot default | boost 500 ms, cap 0.05 | On `c7-office` (judging, 101 keystrokes) the 0.05 cap holds the upgrade (rules 1, 2), and the 500 ms boost returns it to the top a fifth as often; but the writer's keystroke runs (p90 9.4 ms, p99 11.4 ms) add toward the 10 ms slice over an interval five times as long, so the writer is demoted more often (rule 5; prior finding 9's note: demoted in 0.05 of its 100 ms intervals). `c1-office` holds the writer, a browser and a mail client alone | the cap: yes; the boost: not settled by the rules (finding 4) |
| mail | boot default | FIFO, cap 0.725 | On `c7-mail` (reporting) the term reads the mailer's own wakes (prior finding 8). Under FIFO the upgrade is batch class past 10 ms and parked over the cap's rate (rules 1, 2, 8), and no wake preempts it; under the boot default the mailer's short runs (p99 1.7 ms) sit above the demoted upgrade, but its 1.1 s operation run demotes it into the upgrade's queue until the boost, a run FIFO leaves whole | the cap: yes; the algorithm: not settled by the rules (finding 4) |
| dev | boot default | boost 10 ms, cap 0.95 | On `c7-dev` (judging, 49 keystrokes) VS Code's keystroke (runs p99 76 ms) is demoted within it and under the boot default ends in the bottom queue with the upgrade (prior finding 9); a boost every 10 ms, the slice's length, returns both to the top each 10 ms, so the editor waits at most one 10 ms slice a turn (rule 5); the 0.95 cap parks the upgrade only over 95 % of the lane. `c1-dev` holds the editor alone, and so does `c2-p1a`'s first minute | yes |
| photo | boot default | slice 50 ms, boost 50 ms, cap 0.95 | On `c7-photo` (judging) the term reads GIMP's own wakes (prior finding 9): runs short (p99 2.1 ms) but for operations up to 2.5 s. With the slice equal to the boost interval no task is demoted before the boost unless it runs the whole interval (rule 5), so GIMP's operation keeps the top level instead of falling into the upgrade's queue — while each boost puts the upgrade at the top for a 50 ms slice that a woken GIMP waits behind. The 0.95 cap is nearly inert. `c1-photo` holds GIMP alone | the cap: yes; slice and boost: not settled by the rules (finding 4) |
| meeting | boot default | EDF, residual slice 0.5 ms | On `c7-meeting` (judging) the call is one TIMER task, deadline class under EDF, served before the upgrade at every residual slice (rules 3, 6; every EDF point without a cap tied on the tuning set, the 0.5 ms the grid's first), where the boot default demotes it and it misses (prior finding 5). `c1-meeting` holds the call alone | yes |
| gaming | boot default | EDF, residual slice 0.5 ms | On `c2-p2b`'s second segment and `c7-gaming` (judging) EDF serves the frame chain first (rules 3, 6) at every residual slice — on the tuning set every EDF point without a cap tied with the best, the 0.5 ms the first in the grid's order (the record) — where the boot default's boost hands a residual job a slice inside a frame (prior finding 5). On the `true` row `c1-gaming` and the C2 pair's first minute hold the chain alone; `c2-p2a`'s second segment holds the download, which the boot MLFQ gives more CPU than EDF (prior finding 1) and whose frames it leaves to the boost (finding 2) | yes between the rows: the `false` row gives the chain, its files' only term, the lane first; the `true` row gives the wanted download more |
| media | boot default | boot default | none — `no-gain-past-the-floor`. The players are periodic (rule 3); `c1-media` holds them alone and the boot MLFQ keeps every tick on `c7-media` (prior finding 5); on the tuning set every FIFO point of `media/false` failed (the record: 268 of 820 points out of the pick) | identical by the calibrated table's rule; the attribute unmeasured; both files reporting-only |
| video-edit | boot default | boost 10 ms, cap 0.95 | On `c7-video-edit` (judging) Kdenlive's own wakes (runs p99 14 ms, up to 237 ms) fall into the upgrade's queue after a run past the slice under the boot default; the 10 ms boost returns both to the top each 10 ms (rule 5), as on dev; the 0.95 cap is nearly inert. `c1-video-edit` and `c2-p3a`'s first minute hold Kdenlive alone | yes |
| compile | FIFO | slice 20 ms, boost 20 ms | On `c1-compile` (judging) a running build job holds the lane until it blocks (rule 8, no cap): the build's turnaround (1.0) gains, and VS Code's keystrokes (runs p99 60 ms, 2,544 keystrokes) wait for the job, so the editor's P99 (1.0) loses. On `c7-compile` (judging, 398 keystrokes) the boost at the slice's length keeps the editor and the DKMS jobs at the top level in 20 ms turns (rule 5), where FIFO would leave a woken editor behind a job until it blocks. Neither row has a cap | yes: the build the user waits on is never preempted, the one the distro started is; `c1-compile` trades its editor for its build (finding 3) |
| ml-train | slice 20 ms, boost 10 ms, cap 0.725 | FIFO, cap 0.05 | The training run is CPU-bound, normal class, batch at any slice (rule 2). On `c1-ml-train` and `c2-p1a`'s second segment (judging) the 10 ms boost under a 20 ms slice keeps every task at the top level in 20 ms turns (rule 5), and the 0.725 cap parks the run over that share while the editor is runnable (rule 1). On `c7-ml-train` (judging, 1,753 keystrokes) FIFO lets the run hold the lane until it blocks — its runs between voluntary blocks 55.27 s long (`cpu-batch`'s `python3`, `harness/CHANGELOG.md` 2026-11-21) — and the 0.05 cap parks it over 5 % of the lane while the editor is runnable (rules 1, 8) | yes: the wanted run is held at 0.725, the unwanted one at the floor (finding 5) |
| render | slice 20 ms, boost 10 ms, cap 0.95 | slice 20 ms, boost 20 ms, cap 0.275 | The export is CPU-bound, normal class. On `c1-render` and `c2-p3a`'s second segment (judging) the 0.95 cap lets it take nearly the whole lane while Kdenlive (runs p99 10.5–12 ms, its own wakes) is runnable, against the 0.275 on `c7-render` (judging); both boosts at or below the slice keep every task at the top level, differing only for a task that runs a whole 20 ms | the cap: yes; the boost step: not settled by the rules, and small (finding 4) |
| transcode | slice 20 ms, boost 20 ms, cap 0.275 | slice 20 ms, boost 10 ms, cap 0.05 | The encode is CPU-bound, normal class; `c1-transcode` (judging) weights its turnaround 0.5 and the video-editor's own wakes 1.0, `c7-transcode` (judging) the video-editor alone: the cap holds the wanted encode at 0.275 and the unwanted one at the floor while the video-editor is runnable (rule 1); the boost step as render's | the cap: yes; the boost step as render's (finding 4) |
| indexing | boot default | boot default | none — `no-gain-past-the-floor`. The indexer declares the idle class (rule 4; prior finding 7), so no value reaches it and the editor's waits are untouched by it; `c2-p1b`'s second segment, on the `false` row, runs the boot default | identical by the rule; the attribute unmeasured; the three files reporting-only |
| backup | boot default | boot default | none — `no-gain-past-the-floor`. The backup declares the idle class (rule 4; prior finding 7) | identical by the rule; the attribute unmeasured; the three files reporting-only |
| idle | boot default | boot default | none — `no-scored-term`: neither idle file carries a scored term | identical by the rule; unmeasured |

## B. The C2 row-pairs

| pair | row a | row b | what the difference reaches | direction agrees |
|---|---|---|---|---|
| p1 `c2-p1a` / `c2-p1b` | `ml-train/true`: slice 20 ms, boost 10 ms, cap 0.725 | `indexing/false`: boot default | On `c2-p1a` (judging) the training run arrives at 60 s; the row's 20 ms turns at the top level and its 0.725 cap reach the run and VS Code's keystrokes (runs p99 120 ms, 188 keystrokes) as on `c1-ml-train`. On `c2-p1b` (reporting) the indexer declares the idle class (rule 4): no value reaches it, and the boot default is behaviourally the file's oracle, as on the prior table | yes on `c2-p1a`: the wanted run is held below no cap so the heavier editor term (1.0) is served in turns at the top; inert on `c2-p1b` by rule 4 |
| p2 `c2-p2a` / `c2-p2b` | `gaming/true`: boot default | `gaming/false`: EDF, residual slice 0.5 ms | On `c2-p2b` (judging) EDF serves the chain first from the upgrade's arrival at 60 s, as on `c7-gaming`. On `c2-p2a` (judging) both segments map to `gaming/true`: the download gets the boot MLFQ's share (prior finding 1) and the chain is left to the boost (prior finding 5) | yes between the rows; on `c2-p2a` the oracle runs the fixed configuration (finding 2) |
| p3 `c2-p3a` / `c2-p3b` | `render/true`: slice 20 ms, boost 10 ms, cap 0.95 | `backup/true`: boot default | On `c2-p3a` (judging) the export arrives at 60 s; the row keeps Kdenlive and the export at the top level in 20 ms turns, the 0.95 cap nearly inert. On `c2-p3b` (reporting) the backup declares the idle class (rule 4) and no value reaches it | yes on `c2-p3a`; inert on `c2-p3b` by rule 4 |

## C. The C7 pairs

Each C1 base exercises its mode's `true` row and its counterpart the `false` row; the rows are list A's, and the difference on the two files is A's judgement read on them.

| mode | base (`true`) | counterpart (`false`) | the two files | direction agrees |
|---|---|---|---|---|
| browsing | `c1-browsing`, reporting | `c7-browsing`, judging | the browser alone against the browser behind the upgrade, 123 and 84 keystrokes; the difference reaches the counterpart alone | yes |
| office | `c1-office`, reporting | `c7-office`, judging | 270 and 101 keystrokes; the counterpart's cap and boost | the cap: yes; the boost: not settled (finding 4) |
| mail | `c1-mail`, reporting | `c7-mail`, reporting | 35 keystrokes and none (prior finding 8) | the cap: yes; the algorithm: not settled (finding 4); unmeasured on keystrokes |
| dev | `c1-dev`, reporting | `c7-dev`, judging | 186 and 49 keystrokes | yes |
| photo | `c1-photo`, reporting | `c7-photo`, judging | GIMP's own wakes alone and behind the upgrade | the cap: yes; slice and boost: not settled (finding 4) |
| meeting | `c1-meeting`, reporting | `c7-meeting`, judging | the call alone and behind the upgrade | yes |
| gaming | `c1-gaming`, reporting | `c7-gaming`, judging | the chain alone and behind the upgrade | yes |
| media | `c1-media`, reporting | `c7-media`, reporting | one configuration | identical; unmeasured |
| video-edit | `c1-video-edit`, reporting | `c7-video-edit`, judging | Kdenlive's own wakes alone and behind the upgrade | yes |
| compile | `c1-compile`, judging | `c7-compile`, judging | the kernel build the user waits on against the DKMS rebuild, 2,544 and 398 keystrokes | yes (finding 3) |
| ml-train | `c1-ml-train`, judging | `c7-ml-train`, judging | the same training run, wanted and unwanted, 1,984 and 1,753 keystrokes | yes (finding 5) |
| render | `c1-render`, judging | `c7-render`, judging | the same export, wanted and unwanted | the cap: yes |
| transcode | `c1-transcode`, judging | `c7-transcode`, judging | the same encode, wanted and unwanted | the cap: yes |
| indexing | `c1-indexing`, reporting | `c7-indexing`, reporting | one configuration; 47 and 27 keystrokes | identical; unmeasured |
| backup | `c1-backup`, reporting | `c7-backup`, reporting | one configuration | identical; unmeasured |
| idle | `c1-idle`, reporting | `c7-idle`, reporting | one configuration, no scored term | identical; unmeasured |

## The judging files' label pairs

Per judging file, the two rows its label pair exercises and whether they compose one default configuration, read off the table's bytes by the second RQ0 gate spec's own reader (`harness/experiments/rq0-second-gate.yaml`, statement `judging-set`, the criterion's `label_pairs`; `harness/tools/harness/evaluator.py`, `label_pair_rows`). No judging file's two rows compose one configuration, so all 19 can still meet g against k = 10: the table's bytes do not make a pass impossible.

| judging file | across | rows | one configuration |
|---|---|---|---|
| `c2-p1a` | `c2-p1b` | `ml-train/true` / `indexing/false` | no |
| `c2-p2a` | `c2-p2b` | `gaming/true` / `gaming/false` | no |
| `c2-p2b` | `c2-p2a` | `gaming/false` / `gaming/true` | no |
| `c2-p3a` | `c2-p3b` | `render/true` / `backup/true` | no |
| `c1-compile` | `c7-compile` | `compile/true` / `compile/false` | no |
| `c1-ml-train` | `c7-ml-train` | `ml-train/true` / `ml-train/false` | no |
| `c1-render` | `c7-render` | `render/true` / `render/false` | no |
| `c1-transcode` | `c7-transcode` | `transcode/true` / `transcode/false` | no |
| `c7-browsing` | `c1-browsing` | `browsing/false` / `browsing/true` | no |
| `c7-office` | `c1-office` | `office/false` / `office/true` | no |
| `c7-dev` | `c1-dev` | `dev/false` / `dev/true` | no |
| `c7-photo` | `c1-photo` | `photo/false` / `photo/true` | no |
| `c7-meeting` | `c1-meeting` | `meeting/false` / `meeting/true` | no |
| `c7-gaming` | `c1-gaming` | `gaming/false` / `gaming/true` | no |
| `c7-video-edit` | `c1-video-edit` | `video-edit/false` / `video-edit/true` | no |
| `c7-compile` | `c1-compile` | `compile/false` / `compile/true` | no |
| `c7-ml-train` | `c1-ml-train` | `ml-train/false` / `ml-train/true` | no |
| `c7-render` | `c1-render` | `render/false` / `render/true` | no |
| `c7-transcode` | `c1-transcode` | `transcode/false` / `transcode/true` | no |

## Findings

1. **No pair fails the sentence test on a value the rules settle.** Every cap that differs between two rows is lower on the row whose files score the foreground alone, or whose wanted job is held to serve the file's heavier foreground term — browsing, office, mail, dev, photo, video-edit, ml-train, render, transcode, p1 and p3; every change of algorithm the rules settle — compile's, gaming's, meeting's, ml-train's — gives each row's files the lane their weights ask for, and mail's is finding 4's. The four identical pairs carry `identical_pair` with their case, which the lint passes on a calibrated table (`docs/data-contracts.md` §10 and §14, in force since 2026-11-22).
2. **On `c2-p2a` the oracle runs the fixed configuration.** Both of its segments map to `gaming/true`, the boot default, tuned on C1 gaming files that hold the frame chain alone; `c2-p2a`'s second segment adds the download, which the tuning set does not sample in this cell. Under `oracle` the file differs from `fixed` only by the boost timer the second segment's entry restarts (an applied MLFQ entry restarts the boost grid; `harness/CHANGELOG.md`, 2026-11-21, the checks' set-aside). Its weights favour the chain (1.0) over the download (0.5), and the boot MLFQ leaves the chain to its boost, where prior finding 5 has frames missing. The row stands as tuned.
3. **`compile/true` is FIFO.** On `c1-compile`, whose editor P99 and build turnaround weigh 1.0 each, a running build job holds the lane until it blocks: the prediction is a turnaround better than `fixed`'s and an editor P99 worse. It is the trade the objective took on the tuning set, FIFO's mean quantity 0.408 over the five `c1-compile` draws with no other point tied (the record).
4. **Where the rules do not settle a moved value.** `office/false`'s 500 ms boost (fewer boosts of the upgrade, more demotions of the writer), `photo/false`'s 50 ms slice and boost (GIMP's operations kept at the top, its short wakes behind a 50 ms slice after each boost), `mail/false`'s FIFO (no wake preempts the upgrade; the mailer's operation run left whole), and the boost steps between render's and between transcode's rows can each move their term either way by the rules. Their direction rests on the tuning set alone — each picked point beat the boot default by the floor over its cell's five files — and this review predicts nothing for them on the core files beyond their caps, which agree.
5. **A wait over 15 s on a picked row.** `ml-train/true`'s picked point holds a 23.4 s wait on `tune-c1-ml-train-5`: the training run waiting to resume after a preemption (the waits file, kind `preempt_done`). It is over the second RQ0 gate spec's 15 s reopen condition for its longest-wait line and under the procedure's 30 s out-of-pick bound.
6. **The C2 files' first minutes and the C1 bases read the boot default alike.** Every C2 file's background job arrives at 60 s, so its first segment holds the foreground alone, as the C1 base of its mode does, on a row tuned on such files.

Stated limitation: the tuning set is a second sample of the same 32 designs, so the C2 contended segments and the C3 to C6 files' contexts are not in it; a row's values rest on its cell's C1 or C7 design alone. The workloads, the scoring weights, the procedure and this review have one author.

## 2026-11-26 — the table re-read under the widened exclusion

The check before the second freeze of `daemon/driver-table/calibrated.yaml`, SHA-256 `c99e1f674c01e6aaee4c052e8bc4091cb39321e4ab9cb953a57070160bdee320`: the table re-read after the first freeze, the tuning procedure's out-of-pick rule widened from the cell's five files to every scored tuning file (`harness/CHANGELOG.md`, 2026-11-26, "the calibrated table re-read under the widened exclusion and frozen again"). The same sentence test, rules and sources as above. A row's three other entries are not reviewed, so a row counts as changed when its default configuration changed: twelve rows, each because its earlier default failed a guard or held a wait over 30 s on another cell's tuning files — `mail/false`, `dev/false`, `photo/false`, `video-edit/false`, `compile/true`, `compile/false`, `ml-train/true`, `ml-train/false`, `render/true`, `render/false`, `transcode/true`, `transcode/false`. Every pair with a changed row is judged again below; every other pair keeps its judgement above — the same-mode and C7 pairs of browsing, office, meeting, gaming, media, indexing, backup and idle, and the C2 pair p2.

The table now composes 13 distinct default configurations. Eight rows' default is LOTTERY, so rule 7 now decides judgements:

7. **LOTTERY** (`waldspurger-osdi94`; `simulator/src/sim.cpp:423–473`): when a batch-class task and a task outside the batch class are both runnable, the class is drawn by `batch_share`, then a task uniformly within it; only runnable tasks hold tickets. A draw's tenure is `timeslice_us`, and a wake never preempts — the next draw is LOTTERY's only preemption — so a woken task waits out the current tenure. Under MLFQ, by contrast, a task at a higher level preempts a lower one on its wake (`sim.cpp:351`).

With the slice at 50 or 100 ms, rule 2's edge moves with it: a task enters the batch class only after 50 or 100 ms of CPU since its last voluntary block. Read off the compiled core files (each task's CPU between its programs' `WAIT`, `SLEEP`, `TIMER` and `FORK` ops, a lower bound on its real runs since a `WAIT` whose wake is pending does not block), the share of each task's CPU in runs of at least 50 and 100 ms:

| file | task | runs p99 | CPU in runs ≥ 50 ms | ≥ 100 ms |
|---|---|---|---|---|
| `c7-mail` | `mailer` / `upgrade` | 1.7 / 186 ms | 0.65 / 0.91 | 0.57 / 0.90 |
| `c7-dev` | `editor` / `upgrade` | 76 / 143 ms | 0.90 / 0.90 | 0.62 / 0.89 |
| `c7-photo` | `photo-editor` / `upgrade` | 2.1 / 301 ms | 0.98 / 0.92 | 0.98 / 0.91 |
| `c7-video-edit` | `editor` / `upgrade` | 14 / 450 ms | 0.32 / 0.93 | 0.27 / 0.92 |
| `c1-compile` | `editor` / the build's object jobs | 61 / 748 ms | 0.87 / 0.97 | 0.54 / 0.97 |
| `c7-compile` | `editor` / the DKMS jobs | 70 / 424 ms | 0.88 / 0.90 | 0.54 / 0.89 |
| `c1-render`, `c7-render` | `editor` / `bulk` | 10.5, 12.3 / 9,861 ms | 0.15, 0.28 / 0.94 | 0.11, 0.19 / 0.89 |
| `c2-p3a` | `editor` / `bulk` | 9.2 / 266 ms | 0.04 / 0.72 | 0.03 / 0.48 |
| `c1-transcode`, `c7-transcode` | `video-editor` / `batch` | 9.2 / 167,959 ms | 0.00 / 1.00 | 0.00 / 1.00 |
| `c1-ml-train`, `c7-ml-train`, `c2-p1a` | `hog` | 288,053 ms (560,069 on `c2-p1a`) | 1.00 | 1.00 |

The background jobs are batch class past either slice for most of their CPU; the foreground's measured wakes — a keystroke, a short wake of its own — fall under it, while their long operations (the mailer's and GIMP's, which carry most of their CPU) cross it.

### A. Same-mode pairs with a changed row

| mode | `true` row | `false` row | what the difference reaches | direction agrees |
|---|---|---|---|---|
| mail | boot default | LOTTERY, slice 100 ms, share 0.9 | On `c7-mail` (reporting; its term reads the mailer's own wakes, prior finding 8) the upgrade is batch class for 0.90 of its CPU, the mailer's short wakes (p99 1.7 ms) outside it: while both are runnable the draw gives the upgrade 0.9 of the tenures, each up to 100 ms, and a woken mailer waits out the current one (rules 2, 7). Under the boot default the mailer's short runs sit above the demoted upgrade and preempt it (rule 5) | no: the share gives the unwanted upgrade the lane over the row's only scored task (finding 7) |
| dev | boot default | LOTTERY, slice 100 ms, share 0.01 | On `c7-dev` (judging, 49 keystrokes) VS Code's keystroke runs (p99 76 ms) fall under the 100 ms slice and the upgrade is batch class for 0.89 of its CPU: the 0.01 share gives the editor 0.99 of the contested draws (rule 7), but a woken editor waits out the upgrade's current tenure, up to 100 ms, where under the boot default it is demoted within the keystroke and shares the bottom queue with the upgrade until the boost (prior finding 9) | the share: yes; the 100 ms tenure against the bottom queue's turns: not settled by the rules (finding 9) |
| photo | boot default | LOTTERY, slice 50 ms, share 0.9 | On `c7-photo` (judging) the term reads GIMP's own wakes: short (p99 2.1 ms), outside the batch class, while the upgrade is batch class for 0.92 of its CPU — a short wake gets 0.1 of the contested draws and waits out a tenure of up to 50 ms (rules 2, 7); GIMP's operations, 0.98 of its CPU, cross the slice and are drawn uniformly with the upgrade. Under the boot default GIMP's short runs preempt the demoted upgrade (rule 5) | no: the share gives the unwanted upgrade the lane over the file's only term (finding 7) |
| video-edit | boot default | LOTTERY, slice 100 ms, share 0.9 | On `c7-video-edit` (judging) Kdenlive's own wakes (runs p99 14 ms; 0.27 of its CPU in runs of 100 ms or more) are mostly outside the batch class and the upgrade inside it for 0.92 of its CPU: the draw gives the upgrade 0.9 of the contested tenures, each up to 100 ms (rule 7), where under the boot default Kdenlive's short runs preempt the demoted upgrade (rule 5). `c1-video-edit` holds Kdenlive alone | no (finding 7) |
| compile | LOTTERY, slice 100 ms, share 0.9 | LOTTERY, slice 100 ms, share 0.9 | none — `the-same-tuned-point`: both rows moved to `lottery-s100000-w0.9-cnone`. On `c1-compile` (judging) the build's object jobs are batch class for 0.97 of their CPU and VS Code's keystroke runs (p99 61 ms) fall outside: while both are runnable the jobs take 0.9 of the tenures and a woken editor waits out one of up to 100 ms (rule 7), toward the build's turnaround (1.0) over the editor (1.0). On `c7-compile` (judging) the DKMS jobs (0.89) take the same share against the editor, the file's only term | identical by the calibrated table's rule; both files judging, so neither can meet g (the label pairs below; finding 8) |
| ml-train | slice 100 ms, boost 5 s, cap 0.275 | slice 100 ms, boost 5 s, cap 0.725 | The training run is batch class at any slice — its runs reach 288 s on the C1 and C7 files, 560 s on `c2-p1a` — so the cap reaches it while the editor is runnable (rules 1, 2). The two rows differ in the cap alone: the `true` row holds the wanted run at 0.275 of the lane, the `false` row the unwanted one at 0.725 | no: the row whose files weight the run's turnaround (0.5, `c1-ml-train`) and progress (0.5, `c2-p1a`) holds it lower than the row whose file scores the editor alone (finding 7) |
| render | LOTTERY, slice 50 ms, share 0.6775 | LOTTERY, slice 100 ms, share 0.9, cap 0.95 | The export is batch class for 0.94 of its CPU at 50 ms and 0.89 at 100 ms; Kdenlive's own wakes (runs p99 10.5–12.3 ms) mostly fall outside. On `c1-render` (judging) the wanted export takes 0.6775 of the contested draws in tenures of up to 50 ms; on `c7-render` (judging) the unwanted one takes 0.9 in tenures of up to 100 ms, held at 0.95 of the lane (rules 1, 7) | the cap: yes, no cap on the `true` row; the share and the slice: no, the unwanted export gets more of the contested lane and longer tenures than the wanted one (finding 7) |
| transcode | slice 50 ms, boost 200 ms, cap 0.275 | slice 50 ms, boost 200 ms, cap 0.5 | The encode is batch class at any slice (runs up to 168 s), the video-editor's wakes short (p99 9.2 ms, none of its CPU in runs of 50 ms or more). The rows differ in the cap alone, which reaches the encode while the video-editor is runnable (rule 1): 0.275 for the wanted encode on `c1-transcode` (judging), 0.5 for the unwanted one on `c7-transcode` (judging) | no: the cap holds the wanted encode lower than the unwanted one (finding 7) |

### B. The C2 row-pairs with a changed row

| pair | row a | row b | what the difference reaches | direction agrees |
|---|---|---|---|---|
| p1 `c2-p1a` / `c2-p1b` | `ml-train/true`: slice 100 ms, boost 5 s, cap 0.275 | `indexing/false`: boot default | On `c2-p1a` (judging) the training run arrives at 60 s and the 0.275 cap holds it while VS Code (188 keystrokes) is runnable (rule 1). VS Code's keystroke runs (p99 120 ms) cross the 100 ms slice, so the editor is demoted once its CPU at the top within a 5 s boost interval reaches 100 ms and then shares the lower levels with the run until the boost (rule 5). On `c2-p1b` (reporting) the indexer declares the idle class (rule 4): no value reaches it, and the boot default is behaviourally the file's oracle | the cap: yes on `c2-p1a`, the wanted run held to serve the heavier editor term (1.0 against 0.5); the slice and boost: not settled by the rules (finding 9); inert on `c2-p1b` by rule 4 |
| p3 `c2-p3a` / `c2-p3b` | `render/true`: LOTTERY, slice 50 ms, share 0.6775 | `backup/true`: boot default | On `c2-p3a` (judging) the export arrives at 60 s, batch class for 0.72 of its CPU at 50 ms, Kdenlive's wakes outside it: the export takes 0.6775 of the contested draws and a woken Kdenlive waits out a tenure of up to 50 ms (rule 7), where the file weights Kdenlive 1.0 and the export's turnaround 0.5. On `c2-p3b` (reporting) the backup declares the idle class (rule 4) and no value reaches it | not settled by the rules on `c2-p3a`: the share gives the lighter term the larger part of the contested lane, while the 50 ms tenure bounds Kdenlive's wait (finding 9); inert on `c2-p3b` by rule 4 |

### C. The C7 pairs with a changed row

The rows are list A's, read on each mode's base (`true`) and counterpart (`false`).

| mode | base (`true`) | counterpart (`false`) | the two files | direction agrees |
|---|---|---|---|---|
| mail | `c1-mail`, reporting | `c7-mail`, reporting | the mailer alone under the boot default; behind the upgrade at a 0.9 share | no (finding 7) |
| dev | `c1-dev`, reporting | `c7-dev`, judging | 186 and 49 keystrokes; the counterpart's 0.01 share and 100 ms tenure | the share: yes; the tenure: not settled (finding 9) |
| photo | `c1-photo`, reporting | `c7-photo`, judging | GIMP's own wakes alone; behind the upgrade at a 0.9 share | no (finding 7) |
| video-edit | `c1-video-edit`, reporting | `c7-video-edit`, judging | Kdenlive's own wakes alone; behind the upgrade at a 0.9 share | no (finding 7) |
| compile | `c1-compile`, judging | `c7-compile`, judging | one configuration, 2,544 and 398 keystrokes | identical; neither file can meet g (finding 8) |
| ml-train | `c1-ml-train`, judging | `c7-ml-train`, judging | the same training run, wanted at a 0.275 cap and unwanted at 0.725 | no (finding 7) |
| render | `c1-render`, judging | `c7-render`, judging | the same export, wanted at a 0.6775 share and 50 ms tenures, unwanted at 0.9, 100 ms and a 0.95 cap | the cap: yes; the share and the slice: no (finding 7) |
| transcode | `c1-transcode`, judging | `c7-transcode`, judging | the same encode, wanted at a 0.275 cap and unwanted at 0.5 | no (finding 7) |

### The judging files' label pairs

Read off the re-read table's bytes by the second RQ0 gate spec's own reader, as above. `c1-compile` and `c7-compile` now compose one configuration across their label pair, so they count as not meeting g; 17 of the 19 can still meet g against k = 10, and the table's bytes do not make a pass impossible.

| judging file | across | rows | one configuration |
|---|---|---|---|
| `c2-p1a` | `c2-p1b` | `ml-train/true` / `indexing/false` | no |
| `c2-p2a` | `c2-p2b` | `gaming/true` / `gaming/false` | no |
| `c2-p2b` | `c2-p2a` | `gaming/false` / `gaming/true` | no |
| `c2-p3a` | `c2-p3b` | `render/true` / `backup/true` | no |
| `c1-compile` | `c7-compile` | `compile/true` / `compile/false` | **yes** |
| `c1-ml-train` | `c7-ml-train` | `ml-train/true` / `ml-train/false` | no |
| `c1-render` | `c7-render` | `render/true` / `render/false` | no |
| `c1-transcode` | `c7-transcode` | `transcode/true` / `transcode/false` | no |
| `c7-browsing` | `c1-browsing` | `browsing/false` / `browsing/true` | no |
| `c7-office` | `c1-office` | `office/false` / `office/true` | no |
| `c7-dev` | `c1-dev` | `dev/false` / `dev/true` | no |
| `c7-photo` | `c1-photo` | `photo/false` / `photo/true` | no |
| `c7-meeting` | `c1-meeting` | `meeting/false` / `meeting/true` | no |
| `c7-gaming` | `c1-gaming` | `gaming/false` / `gaming/true` | no |
| `c7-video-edit` | `c1-video-edit` | `video-edit/false` / `video-edit/true` | no |
| `c7-compile` | `c1-compile` | `compile/false` / `compile/true` | **yes** |
| `c7-ml-train` | `c1-ml-train` | `ml-train/false` / `ml-train/true` | no |
| `c7-render` | `c1-render` | `render/false` / `render/true` | no |
| `c7-transcode` | `c1-transcode` | `transcode/false` / `transcode/true` | no |

### Findings of the re-read

7. **The sentence test fails on values the rules settle, on six of the changed same-mode pairs and their C7 pairs.** The cap holds the wanted job lower than the unwanted one between ml-train's rows (0.275 against 0.725) and transcode's (0.275 against 0.5); render's `false` row gives the unwanted export a larger share and longer tenures than its `true` row gives the wanted one; and on `mail/false`, `photo/false` and `video-edit/false` a LOTTERY share of 0.9 gives the batch-class upgrade the contested lane over the foreground's short wakes, which the `true` rows' boot MLFQ ranks above it. Each row stands as tuned: its pick is the procedure's over the points that survive on every scored tuning file. This replaces the first review's finding 1 for these pairs.
8. **`compile`'s two rows compose one configuration**, `the-same-tuned-point`, and carry `identical_pair`; the lint passes it on a calibrated table (`docs/data-contracts.md` §10 and §14). Its two files are judging files, so two of the 19 cannot meet g. On `c7-compile` the 0.9 share runs toward the DKMS jobs, against the file's only term. The first review's finding 3 (`compile/true` FIFO) no longer holds: no row's default is FIFO, every FIFO point being out of the pick.
9. **Where the rules do not settle a moved value.** `dev/false`'s 100 ms tenure against the boot default's bottom-queue turns; the 100 ms slice and 5 s boost on `ml-train/true` as `c2-p1a`'s keystrokes meet them; the 0.6775 share on `c2-p3a`, where the file weights Kdenlive above the export. Their direction rests on the tuning set alone. The first review's finding 4 stands for `office/false`'s 500 ms boost; its photo, mail, render and transcode items are judged above.
10. **A wait over 15 s on a picked row.** The first review's finding 5 no longer holds: `ml-train/true`'s picked point now holds at most 0.52 s on its five files. `compile`'s picked point holds waits over the second RQ0 gate spec's 15 s reopen condition on three of its ten files — 18.3 s on `tune-c1-compile-4`, 16.0 s on `tune-c1-compile-1`, 17.0 s on `tune-c7-compile-5` — each a build job's process (`gcc`, `sh`) ready and waiting (the waits file, kind `ready_done`), under the procedure's 30 s out-of-pick bound.

## 2026-11-27 — finding 7's six pairs, read on the tuning set

Finding 7 judges six same-mode pairs by the rules and leaves each row "as tuned". This section reads what the tuning set's scores say of those pairs. The table is unchanged, SHA-256 `c99e1f674c01e6aaee4c052e8bc4091cb39321e4ab9cb953a57070160bdee320`; no row is judged again and no core file is read. The source is the committed points file alone (`harness/experiments/calibrated-table-tuning/points.csv.gz`), read by `_dev/research/jioh/task-12.6-the-pre-run-smoke-and-the-cost-response/pair_directions.py` through the tuning tool's own quantity and tie (`harness/tools/harness/tuning.py`, `read_row`, `beats`); its output is `pair-directions.md` beside it.

A row's quantity is the procedure's: over the cell's five tuning files, the mean of the weighted improvement of each term over the boot default, as a fraction of the boot default's value, a change under the floor read as 0. A term's reading below is that fraction for the term alone. "Beaten" is the procedure's tie rule: the cell's best point beats the point by the floor on some term of some file.

### Each row's picked point beside the other row's, on the row's own files

| row | points tied with the best, of 754 | picked point: quantity | the other row's point here: quantity | terms (weight): picked / the other row's |
|---|---|---|---|---|
| `ml-train/true` | 1 | cap 0.275: 0.440 | cap 0.725: 0.389, beaten | editor p99 (1.0): 0.663 / 0.584; training run turnaround (0.5): −0.007 / −0.001 |
| `ml-train/false` | 1 | cap 0.725: 0.765 | cap 0.275: 0.754, beaten | editor p99 (1.0): 0.765 / 0.754 |
| `transcode/true` | 1 | cap 0.275: 0.470 | cap 0.5: 0.448, beaten | video-editor p99 (1.0): 0.754 / 0.686; encode turnaround (0.5): −0.096 / −0.029 |
| `transcode/false` | 1 | cap 0.5: 0.872 | cap 0.275: 0.727, beaten | video-editor p99 (1.0): 0.872 / 0.727 |
| `render/true` | 1 | LOTTERY 50 ms, share 0.6775: 0.055 | LOTTERY 100 ms, share 0.9, cap 0.95: −0.045, beaten | editor p99 (1.0): 0.000 / −0.155; export turnaround (0.5): 0.166 / 0.175 |
| `render/false` | 1 | LOTTERY 100 ms, share 0.9, cap 0.95: 0.517 | LOTTERY 50 ms, share 0.6775: 0.305, beaten | editor p99 (1.0): 0.517 / 0.305 |
| `mail/true` | 754 | boot default: 0.000 | LOTTERY 100 ms, share 0.9: 0.000, tied | mailer p99 (1.0): 0.000 / 0.000 |
| `mail/false` | 1 | LOTTERY 100 ms, share 0.9: 0.066 | boot default: 0.000, beaten | mailer p99 (1.0): 0.066 / 0.000 |
| `photo/true` | 754 | boot default: 0.000 | LOTTERY 50 ms, share 0.9: 0.000, tied | photo-editor p99 (1.0): 0.000 / 0.000 |
| `photo/false` | 1 | LOTTERY 50 ms, share 0.9: 0.369 | boot default: 0.000, beaten | photo-editor p99 (1.0): 0.369 / 0.000 |
| `video-edit/true` | 754 | boot default: 0.000 | LOTTERY 100 ms, share 0.9: 0.000, tied | editor p99 (1.0): 0.000 / 0.000 |
| `video-edit/false` | 1 | LOTTERY 100 ms, share 0.9: 0.640 | boot default: 0.000, beaten | editor p99 (1.0): 0.640 / 0.000 |

### The picked configuration at each cap of the grid, on the row's own files

The row's other values held, the quantity at each cap; the picked cap in bold.

| row | 0.05 | 0.275 | 0.5 | 0.725 | 0.95 | none |
|---|---|---|---|---|---|---|
| `ml-train/true` | 0.424 | **0.440** | 0.402 | 0.389 | 0.387 | 0.420 |
| `ml-train/false` | 0.753 | 0.754 | 0.742 | **0.765** | 0.737 | 0.715 |
| `transcode/true` | 0.466 | **0.470** | 0.448 | −7.196 | −5.093 | −5.092 |
| `transcode/false` | 0.855 | 0.727 | **0.872** | −1.823 | −1.264 | −1.192 |

On `ml-train/true` the training run's turnaround reads between −0.007 and 0.000 across the six caps; on `transcode/true` the encode's between −0.127 (cap 0.05) and 0.037 (cap 0.725 and above).

### Findings of the reading

11. **No pair's direction is a tie between its two rows' points.** On each of the nine moved rows the picked point is the only point tied with the best, and the other row's point is beaten on that row's files. The three rows at the boot default — `mail/true`, `photo/true`, `video-edit/true` — are the opposite case: all 754 points tie at a quantity of 0, so nothing on those cells' files separates any configuration from another, and the pair's difference is the `false` row's alone.
12. **On ml-train and transcode the `true` row's lower cap is the foreground term's.** The `true` cell's files weight the editor's p99 at 1.0 and the job's turnaround at 0.5. At the picked cap the editor's term reads 0.663 and 0.754; the job's turnaround reads −0.007 and −0.096, and across the grid's caps it moves far less than the editor's term does. The wanted job is held lower because the score on its own files is higher that way.
13. **On ml-train and transcode the `false` row's cap has no monotone reading.** The `false` cell's files score the editor alone. Across the caps the quantity rises and falls — 0.753, 0.754, 0.742, 0.765, 0.737 on `ml-train/false`; 0.855, 0.727, 0.872 on `transcode/false` before the collapse at 0.725 — and the picked cap leads the next by 0.011 and 0.017. Five files a cell and no test of the difference: whether a margin of that size would hold on other draws is not shown.
14. **On mail, photo, video-edit and render the `false` row's LOTTERY share improves the foreground's term on the tuning set.** A share of 0.9 reads 0.066, 0.369 and 0.640 on the foreground's p99 over the boot default, and on `render/false` 0.517 against 0.305 for the `true` row's smaller share. Finding 7 reads these rows, by rules 2 and 7, as giving the batch-class job the contested lane over the foreground. The tuning set's score runs the other way; the cause is not read here, and the judgement by the rules is contradicted on the tuning set, not explained.
15. **What the pairs' difference reads as.** On these six pairs the difference between a mode's two rows is not the wanted job favoured: where the job is wanted its files still weight the foreground twice the job, and the job's turnaround barely answers to the cap; where it is unwanted the picked value rests on a narrow margin (finding 13) or on an effect the rules do not predict (finding 14). The sentence test's premise — the row whose files weight a background job's term gives that job no less — is not what the scoring weights yield on these cells. Each row stands as tuned.

## 2026-12-10 — the class rules changed (sub-task 13.4)

The rules a judgement applies, rules 2 and 3, are the executor's at `simulator@841dc81131cb`; at `simulator@1507d5c64b93` (stages AI and AJ; `docs/memos/2026-12-10-simulator-changes-by-jioh.md`):

2. **The batch class** (rule B1, as the batch class memo's correction of 2026-12-10 states it): a task enters it once it has consumed one full slice of CPU since its last voluntary block or since the last WAIT it completed, a wake already pending included, and leaves it at its next. A serving thread is in the batch class only inside a single request run past the slice.
3. **The periodic class** (rule B2): a task whose program holds a `TIMER` or a WAIT on its own `cycle:` channel, and every task its `WAKE`s reach, is never batch class; it is EDF's deadline class, a `cycle:` task's job due at its next recorded cycle start.

The judgements above read the merged model under the rules as they stood. Among them the `meeting` row's "the call is one TIMER task": since the 13.3 correction the call replays its recorded threads, its audio thread waiting on its own `cycle:` channel, EDF's deadline class under stage AJ. The pair review's readings that rest on the merged model are listed in the foreground model audit (`_dev/docs/audit/jioh/2026-11-29-the-foreground-model-audit.md`, the calibrated table's pair review).
