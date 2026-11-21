# The prior table from reasons — evidence

> Status: record · Created 2026-11-21 · Updated 2026-11-21

The traced mechanisms `daemon/driver-table/prior-from-reasons.yaml` rests on (sub-task 12.1, `_dev/docs/spec/jioh/task-12.1-the-table-rewrite.md`): each case's mechanism, the programs on the path, the prediction and the result. A row or an entry resting on a case names it in its `evidence` list by the id of the case's heading; the driver-table lint resolves every id against these headings (`docs/data-contracts.md` §10). The scripts, the run outputs and the hashes are in `_dev/research/jioh/task-12.1-the-table-rewrite/`.

## Cases

A run named in a case is `oracle` or `fixed` under the `focus` telemetry shape at the primary boot default (`harness/boot-defaults/ostep.json`), on `simulator@841dc81131cb` and `daemon@62c71f0d2de0`, the dataset's second bless (`dataset/build.manifest.json` SHA-256 `9f30ea8f3a991caeccb85a2c9640ddae40a9d84ccab46d17f81afff2d85807f3`, `dataset/build.variants.manifest.json` SHA-256 `3438be7f516fd485e37a76ed05cd3607f9330a54615b7d31e82daec01b7c85f2`), run by the working folder's `run.py` through the harness runner's own run. A table "with" a row's knob is `daemon/driver-table/prior.yaml` with that knob moved and nothing else. The first RQ0 run holds `fixed` and the first table's `oracle` on every allowed file; a confirmation on a file the configuration search did not run does not read them before its result is committed.

### `cap-parks-foreground`

**Rule.** On a row whose background job the scoring spec gives no term because it is unwanted, the row sets no cap where the foreground's scored wakes queue behind its own runs past one slice and the job keeps returning to the lane outside the batch class.

**Mechanism.** The cap is a ceiling on the batch class while a task outside it, and not idle, is runnable (`docs/data-contracts.md` §10; `docs/recognition-vocabulary.md` §2); a task is in the batch class from one full slice of CPU since its last voluntary block (the batch-class memo, rule B1); with the bucket empty the executor parks every runnable batch-class task (`simulator/src/sim.cpp`, `cap_gate`). A foreground whose scored wakes arrive while it runs a stretch past one slice is in the batch class at those wakes. A job whose runs begin outside the batch class — a run under one slice, then a short block, then another — is the task outside it that turns the ceiling on, and the park falls on the foreground. Read on `c7-dev` (`_dev/research/jioh/task-11.2-the-degraded-oracle/cases.md`, case 7): of the floor cap's 1,211 parks, 1,107 the editor's, the editor delivered 4.18 s of CPU against 5.47 s with no cap; and on `c7-video-edit` (case 9): 685 of the editor's 785 parks in the window's second half, where the upgrade's bursts are mostly under a millisecond. On the configuration search's points at the boot params (`harness/experiments/rq0-config-search/points.csv`) no cap gives the lowest P99 of the six caps on `c7-dev` (1,750.1 ms against 5,600.8 at 0.05), `c7-video-edit` (4,750.2 against 8,090.7) and `c7-compile` (58,431.3 against 87,359.9).

**Property.** Read from the compiled files of allowed files (`props.py`):
- *F*: more than 1 % of the foreground's scored wakes — the wakes its scored latency term reads (`harness/scoring/scoring-spec.yaml`) — arrive while it runs a stretch begun more than one slice before with no voluntary block since, the task alone on the lane and every wake served at once (`behind_own_run`). 1 % is the tail the term's P99 is read from.
- *S*: a job beside it, not idle, spends more than 1 % of its CPU outside the batch class — the first slice of each of its runs between voluntary blocks. The jobs fall at 0.0001 to 0.0003 (the training run, HandBrake, the spoofed miner) and at 0.036 to 0.108 (the upgrade, the builds, Kdenlive's export), so any threshold from 0.03 % to 3.6 % sorts them the same.

**Rows** (F, then S, on each row's allowed files): `dev` / `false` (`c7-dev`: 0.49, 0.108), `video-edit` / `false` (`c7-video-edit`: 0.82, 0.082), `photo` / `false` (`c7-photo`: 0.047, 0.082), `mail` / `false` (`c7-mail`: 0.74, 0.101), `compile` / `false` (`c7-compile`: 0.30, 0.107), `render` / `false` (`c7-render`: 0.60, 0.036).

**Prediction** (committed before its run). File `c7-video-edit@venue-x0.8` (F 0.60, S 0.086), a file the configuration search did not run, row `video-edit` / `false`. Run: `oracle` under the table with `video-edit` / `false`'s `batch_bandwidth_cap` null (`run.py c7-video-edit@venue-x0.8 cap-none --table daemon/driver-table/prior.yaml --set 'video-edit/false.batch_bandwidth_cap=null'`). Against: `oracle` under `prior.yaml`, the row's cap 0.05 (`run.py c7-video-edit@venue-x0.8 cap-0.05 --table daemon/driver-table/prior.yaml`). Term: the editor's `app_latency` P99. Predicted: lower under no cap by at least 1,000 µs.

**Result.**

### `cap-parks-job`

**Rule.** On a row whose background job the scoring spec gives no term because it is unwanted, the row sets the floor, 0.05, where its foreground's scored wakes do not queue behind its own runs past one slice or the job stays in the batch class whenever it runs: the cap's parks then fall on the job alone, at the foreground's wakes, and the lowest ceiling the schema allows (`daemon/driver-table/schema/driver-table.schema.json`, 0.05 to 0.95) leaves the job the least of the lane while the foreground is runnable.

**Mechanism.** As `cap-parks-foreground`'s: with no foreground stretch past one slice, or with no job runnable outside the batch class, no park falls on the foreground; a park falls on the job when the foreground, outside the batch class, is runnable at its wake. The bucket fills only while a task outside the batch class is runnable, at the cap's rate, to the depth of one slice, and drains by the batch-class CPU delivered in that time (`simulator/src/sim.cpp`, `settle_cap`). Read on `c7-transcode` (`cases.md`, case 15): HandBrake beside Kdenlive, the floor's video-editor app latency P99 1,500.32 ms against 11,127.96 with no cap; on the search's points at the boot params the floor and 0.2 give 1,500.3 ms, the lowest of the six caps.

**Property.** F does not hold, or S does not hold (as `cap-parks-foreground` reads them); a scored periodic task is in the deadline class and never in the batch class (the batch-class memo, rule B2), and an idle-class job never turns the ceiling on (`docs/recognition-vocabulary.md` §2, 2026-11-13).

**Rows**: `browsing` / `false` (`c6-spoof`: F 0.0, S 0.0003; the browser's keystrokes on `c1-browsing`: F 0.0), `office` / `false` (the writer's keystrokes on `c1-office`, `c4-office`, `c3-workday`: F 0.0), `transcode` / `false` (`c7-transcode`: F 0.17, S 0.0003), `ml-train` / `false` (`c7-ml-train`: F 0.26, S 0.0001), `indexing` / `false` and `backup` / `false` (an idle-class job), `idle` / `false` (no scored foreground), `gaming` / `false`, `media` / `false`, `meeting` / `false` (deadline-class scored tasks).

**Prediction** (committed before its run). File `c6-spoof`, a file the configuration search did not run, its second segment, from 20 s, on row `browsing` / `false`: the spoofed miner, one 30 s run, in the batch class from its first slice. At each 100 ms boost MLFQ puts every task back in the top queue (`ostep` ch. 8, rule 5) and the miner, holding the lane, runs on in it for up to its 10 ms slice; a waking browser at the same level does not preempt it (`simulator/src/sim.cpp`, `Mlfq::preempts`). With no cap a keystroke arriving then waits out the rest of that slice; at the floor the miner is parked at the wake. Of the file's 123 keystrokes 56 fall after 20 s, about one in ten of them in such a slice. Run: `oracle` under `prior.yaml`, `browsing` / `false`'s cap 0.05 (`run.py c6-spoof cap-0.05 --table daemon/driver-table/prior.yaml`). Against: `oracle` under the table with `browsing` / `false`'s `batch_bandwidth_cap` null (`run.py c6-spoof cap-none --table daemon/driver-table/prior.yaml --set 'browsing/false.batch_bandwidth_cap=null'`). Term: the browser's `input_latency` P99. Predicted: lower at the floor by at least 1,000 µs.

**Result.**

## Freeze
