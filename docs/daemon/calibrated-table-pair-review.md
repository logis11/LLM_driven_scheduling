# Calibrated table — pair review

> Status: record · Created 2026-11-26 · Updated 2026-11-26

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
