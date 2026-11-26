# The re-read under the widened exclusion — 2026-11-26

Sub-task 12.6, decisions 1–5 (`_dev/docs/spec/jioh/task-12.6-the-pre-run-smoke-and-the-cost-response.md`). Made before the smoke, from the tuning run's committed points file and waits alone (`harness/experiments/calibrated-table-tuning/`); no quantity opened to make it, no judging file's guard read.

## What forced it

Read from the points file's `out` column (`defaults_failing.py`): 10 of the 14 distinct default configurations of the table frozen at `a1faefc6` (SHA-256 `2ae0be7d…`), on 12 of its 32 rows, fail a guard or hold a wait over 30 s on tuning files of a cell other than their own. The cells they fail on are those of `c1-compile`, `c7-compile`, `c1-ml-train`, `c7-ml-train`, `c1-transcode` and `c7-transcode`, all judging files.

## The rule

The tuning procedure's out-of-pick rule (decision 15 there) widened from the cell's five files to the 150 scored tuning files: `pick.out_of_pick.scope: every-scored-file` in `harness/experiments/calibrated-table-tuning.yaml`, the change under `changes.after_freeze`. 754 of the 820 points survive (`survivors.py`): 474 of MLFQ's 534, all 48 of EDF's, all 232 of LOTTERY's, none of FIFO's 6.

## The re-read

`python3 harness/tools/tune.py --procedure harness/experiments/calibrated-table-tuning.yaml --read-only --points-dir harness/experiments/calibrated-table-tuning --write-table --out-dir harness/experiments/calibrated-table-tuning`

- The table `daemon/driver-table/calibrated.yaml`, SHA-256 `c99e1f674c01e6aaee4c052e8bc4091cb39321e4ab9cb953a57070160bdee320`; re-read again from the committed copies to the same bytes; the daemon's lint clean.
- The procedure, SHA-256 `5502651b8b6f27d381fc72661cfb535f8052b8288d2116d7a3bbaf0b4c407236`.
- The re-read's record beside the copies: `record.json.gz` `fbb6703ffcce56b368aa8bfa266e5ddd2616e8ed5fdaa00b2ea231b3df99d800` over its uncompressed bytes, `record.md` `fbed87ed85602e073d4515d6da8bdb55f75ca5f09d2a57adb319c75ed21988b5`; the points file, the waits and the hash list unchanged.
- The first freeze reproduced: the procedure as it stood at `a1faefc6`, re-read from the same copies, gives `2ae0be7d2bfe8248c0184d29a2c34be1b7b639c2727a5da447d35d20f3dbc166`, the first freeze's bytes.
- 13 distinct default configurations; none fails a guard or holds a wait over 30 s on any scored tuning file.
- Identical pairs: `media`, `indexing` and `backup` `no-gain-past-the-floor`, `idle` `no-scored-term`, as before; `compile` newly `the-same-tuned-point` — both rows moved to `lottery-s100000-w0.9-cnone`.
- The judging files' count by the second RQ0 gate spec's own reader (`evaluator.label_pair_rows`, through the 12.5 pair review's `frame.py`): 2 of 19 on one configuration, `c1-compile` and `c7-compile`; 17 can still meet g against k = 10.

## Each changed row (decision 3)

All 12 rows whose default changed changed because their own earlier default is out of the pick under the widened exclusion; none changed through its tie set alone. A non-default entry changed when the earlier point is out, when the row's cap changed and the entry is read at the new cap, or — the same point — when its justification changed (every FIFO entry now names the failures on every scored file). Every row's FIFO entry is FIFO's schema default at the row's cap with the failure named. From `compare_tables.py --before <the table at a1faefc6> --after daemon/driver-table/calibrated.yaml`:

| row | what | before | after | the earlier point |
|---|---|---|---|---|
| browsing/true | FIFO entry | `fifo-cnone` | `fifo-cnone` | the same point; its justification changed |
| browsing/false | FIFO entry | `fifo-c0.05` | `fifo-c0.05` | the same point; its justification changed |
| office/true | FIFO entry | `fifo-cnone` | `fifo-cnone` | the same point; its justification changed |
| office/false | FIFO entry | `fifo-c0.05` | `fifo-c0.05` | the same point; its justification changed |
| mail/true | FIFO entry | `fifo-cnone` | `fifo-cnone` | the same point; its justification changed |
| mail/false | default | `fifo-c0.725` | `lottery-s100000-w0.9-cnone` | out: failed on 18 scored file(s) (tune-c1-compile, tune-c1-ml-train, tune-c1-transcode, tune-c7-compile, tune-c7-transcode) |
| mail/false | MLFQ entry | `mlfq-s100000-b100000-q3-x2-c0.725` | `mlfq-s50000-b200000-q3-x2-cnone` | out: failed on 13 scored file(s) (tune-c1-compile, tune-c1-ml-train, tune-c7-compile, tune-c7-ml-train) |
| mail/false | EDF entry | `edf-s100000-c0.725` | `edf-s100000-cnone` | survives: the row's cap changed, the entry read at the new cap |
| dev/true | FIFO entry | `fifo-cnone` | `fifo-cnone` | the same point; its justification changed |
| dev/false | default | `mlfq-s10000-b10000-q3-x2-c0.95` | `lottery-s100000-w0.01-cnone` | out: failed on 17 scored file(s) (tune-c1-compile, tune-c1-ml-train, tune-c1-transcode, tune-c7-compile, tune-c7-ml-train, tune-c7-transcode) |
| dev/false | EDF entry | `edf-s100000-c0.95` | `edf-s100000-cnone` | survives: the row's cap changed, the entry read at the new cap |
| dev/false | FIFO entry | `fifo-c0.95` | `fifo-cnone` | out: failed on 17 scored file(s) (tune-c1-compile, tune-c1-ml-train, tune-c1-transcode, tune-c7-compile, tune-c7-transcode) |
| photo/true | FIFO entry | `fifo-cnone` | `fifo-cnone` | the same point; its justification changed |
| photo/false | default | `mlfq-s50000-b50000-q3-x2-c0.95` | `lottery-s50000-w0.9-cnone` | out: failed on 15 scored file(s) (tune-c1-compile, tune-c1-ml-train, tune-c7-compile, tune-c7-ml-train, tune-c7-transcode) |
| photo/false | EDF entry | `edf-s100000-c0.95` | `edf-s100000-cnone` | survives: the row's cap changed, the entry read at the new cap |
| photo/false | FIFO entry | `fifo-c0.95` | `fifo-cnone` | out: failed on 17 scored file(s) (tune-c1-compile, tune-c1-ml-train, tune-c1-transcode, tune-c7-compile, tune-c7-transcode) |
| meeting/true | FIFO entry | `fifo-cnone` | `fifo-cnone` | the same point; its justification changed |
| meeting/false | MLFQ entry | `mlfq-s100000-b1000000-q3-x2-cnone` | `mlfq-s100000-b1000000-q3-x2-cnone` | the same point; its justification changed |
| meeting/false | FIFO entry | `fifo-cnone` | `fifo-cnone` | the same point; its justification changed |
| gaming/true | FIFO entry | `fifo-cnone` | `fifo-cnone` | the same point; its justification changed |
| gaming/false | MLFQ entry | `mlfq-s100000-b1000000-q3-x2-cnone` | `mlfq-s100000-b1000000-q3-x2-cnone` | the same point; its justification changed |
| gaming/false | FIFO entry | `fifo-cnone` | `fifo-cnone` | the same point; its justification changed |
| media/true | FIFO entry | `fifo-cnone` | `fifo-cnone` | the same point; its justification changed |
| media/false | FIFO entry | `fifo-cnone` | `fifo-cnone` | the same point; its justification changed |
| video-edit/true | FIFO entry | `fifo-cnone` | `fifo-cnone` | the same point; its justification changed |
| video-edit/false | default | `mlfq-s10000-b10000-q3-x2-c0.95` | `lottery-s100000-w0.9-cnone` | out: failed on 17 scored file(s) (tune-c1-compile, tune-c1-ml-train, tune-c1-transcode, tune-c7-compile, tune-c7-ml-train, tune-c7-transcode) |
| video-edit/false | EDF entry | `edf-s100000-c0.95` | `edf-s100000-cnone` | survives: the row's cap changed, the entry read at the new cap |
| video-edit/false | FIFO entry | `fifo-c0.95` | `fifo-cnone` | out: failed on 17 scored file(s) (tune-c1-compile, tune-c1-ml-train, tune-c1-transcode, tune-c7-compile, tune-c7-transcode) |
| compile/true | default | `fifo-cnone` | `lottery-s100000-w0.9-cnone` | out: failed on 20 scored file(s) (tune-c1-ml-train, tune-c1-transcode, tune-c7-ml-train, tune-c7-transcode) |
| compile/true | MLFQ entry | `mlfq-s100000-b100000-q3-x2-cnone` | `mlfq-s100000-b200000-q3-x2-cnone` | out: failed on 20 scored file(s) (tune-c1-ml-train, tune-c1-transcode, tune-c7-ml-train, tune-c7-transcode) |
| compile/false | default | `mlfq-s20000-b20000-q3-x2-cnone` | `lottery-s100000-w0.9-cnone` | out: failed on 20 scored file(s) (tune-c1-ml-train, tune-c1-transcode, tune-c7-ml-train, tune-c7-transcode) |
| compile/false | FIFO entry | `fifo-cnone` | `fifo-cnone` | the same point; its justification changed |
| ml-train/true | default | `mlfq-s20000-b10000-q3-x2-c0.725` | `mlfq-s100000-b5000000-q3-x2-c0.275` | out: failed on 11 scored file(s) (tune-c1-compile, tune-c1-transcode, tune-c7-compile) |
| ml-train/true | EDF entry | `edf-s100000-c0.725` | `edf-s100000-c0.275` | survives: the row's cap changed, the entry read at the new cap |
| ml-train/true | LOTTERY entry | `lottery-s10000-w0.2325-c0.725` | `lottery-s20000-w0.275-c0.275` | survives: the row's cap changed, the entry read at the new cap |
| ml-train/true | FIFO entry | `fifo-c0.725` | `fifo-c0.275` | out: failed on 18 scored file(s) (tune-c1-compile, tune-c1-ml-train, tune-c1-transcode, tune-c7-compile, tune-c7-transcode) |
| ml-train/false | default | `fifo-c0.05` | `mlfq-s100000-b5000000-q3-x2-c0.725` | out: failed on 18 scored file(s) (tune-c1-compile, tune-c1-transcode, tune-c7-compile, tune-c7-transcode) |
| ml-train/false | EDF entry | `edf-s100000-c0.05` | `edf-s100000-c0.725` | survives: the row's cap changed, the entry read at the new cap |
| ml-train/false | LOTTERY entry | `lottery-s50000-w0.01-c0.05` | `lottery-s50000-w0.15-c0.725` | survives: the row's cap changed, the entry read at the new cap |
| render/true | default | `mlfq-s20000-b10000-q3-x2-c0.95` | `lottery-s50000-w0.6775-cnone` | out: failed on 15 scored file(s) (tune-c1-compile, tune-c1-ml-train, tune-c1-transcode, tune-c7-compile, tune-c7-ml-train, tune-c7-transcode) |
| render/true | EDF entry | `edf-s100000-c0.95` | `edf-s100000-cnone` | survives: the row's cap changed, the entry read at the new cap |
| render/true | FIFO entry | `fifo-c0.95` | `fifo-cnone` | out: failed on 17 scored file(s) (tune-c1-compile, tune-c1-ml-train, tune-c1-transcode, tune-c7-compile, tune-c7-transcode) |
| render/false | default | `mlfq-s20000-b20000-q3-x2-c0.275` | `lottery-s100000-w0.9-c0.95` | out: failed on 11 scored file(s) (tune-c1-compile, tune-c7-compile, tune-c7-transcode) |
| render/false | EDF entry | `edf-s500-c0.275` | `edf-s100000-c0.95` | survives: the row's cap changed, the entry read at the new cap |
| render/false | FIFO entry | `fifo-c0.275` | `fifo-c0.95` | out: failed on 15 scored file(s) (tune-c1-compile, tune-c1-transcode, tune-c7-compile, tune-c7-transcode) |
| transcode/true | default | `mlfq-s20000-b20000-q3-x2-c0.275` | `mlfq-s50000-b200000-q3-x2-c0.275` | out: failed on 11 scored file(s) (tune-c1-compile, tune-c7-compile, tune-c7-transcode) |
| transcode/true | FIFO entry | `fifo-c0.275` | `fifo-c0.275` | the same point; its justification changed |
| transcode/false | default | `mlfq-s20000-b10000-q3-x2-c0.05` | `mlfq-s50000-b200000-q3-x2-c0.5` | out: failed on 10 scored file(s) (tune-c1-compile, tune-c7-compile) |
| transcode/false | EDF entry | `edf-s100000-c0.05` | `edf-s100000-c0.5` | survives: the row's cap changed, the entry read at the new cap |
| transcode/false | LOTTERY entry | `lottery-s100000-w0.01-c0.05` | `lottery-s100000-w0.01-c0.5` | survives: the row's cap changed, the entry read at the new cap |
| transcode/false | FIFO entry | `fifo-c0.05` | `fifo-c0.5` | out: failed on 18 scored file(s) (tune-c1-compile, tune-c1-transcode, tune-c7-compile, tune-c7-transcode) |
| indexing/true | FIFO entry | `fifo-cnone` | `fifo-cnone` | the same point; its justification changed |
| indexing/false | FIFO entry | `fifo-cnone` | `fifo-cnone` | the same point; its justification changed |
| backup/true | FIFO entry | `fifo-cnone` | `fifo-cnone` | the same point; its justification changed |
| backup/false | FIFO entry | `fifo-cnone` | `fifo-cnone` | the same point; its justification changed |

12 default(s) changed, 43 non-default entr(ies) changed.
