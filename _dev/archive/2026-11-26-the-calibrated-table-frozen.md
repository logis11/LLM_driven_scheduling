# calibrated table이 freeze됐어요

> Status: memo · Created 2026-11-26 · Updated 2026-11-26
> 닫힘 — 두 분께 부탁하는 것은 없어요. 기록은 `harness/CHANGELOG.md`의 2026-11-26 두 항목(tool이 쓴 그대로의 table, freeze)이에요.
> From 인지오 to 인경민, 박이안.

## TL;DR

- calibrated table(`daemon/driver-table/calibrated.yaml`)이 freeze됐어요. SHA-256은 `2ae0be7d2bfe8248c0184d29a2c34be1b7b639c2727a5da447d35d20f3dbc166`이에요.
- 이제 table은 sub-task 12.6의 규칙으로만 바뀌어요. guard 실패가 강제하는 변경만, guard 증거만 보고, freeze 뒤에 한 변경으로 기록해요.
- 두 row가 같은 configuration인 mode는 넷이에요. 두 번째 RQ0 gate의 judging 파일 19개 중 두 row가 같은 configuration인 파일은 없어요.

## table

- tuning procedure(`harness/experiments/calibrated-table-tuning.yaml`)로 row마다 따로 tune했어요. tuning set은 cell마다 파일 5개, 모두 160개예요.
- tuning run은 2026-11-24 10:25에 끝났어요. 45시간 30분 걸렸고, restart는 없었어요.
  - 첫 launch는 4분 만에 멈췄어요. tuning 파일 6개에 input-latency term이 읽을 keystroke가 없었어요. tuning set을 keyed redraw로 고쳐 8개 파일을 다시 만들고 다시 돌렸어요(`harness/CHANGELOG.md`의 2026-11-22 항목).
- 32 row 중 16 row가 boot default에서 움직였어요. 어느 row의 default도 LOTTERY가 아니에요.
- table, tuning record, points 파일, waits 파일, run마다의 trace hash는 commit돼 있어요(`harness/experiments/calibrated-table-tuning/`). commit된 파일에서 다시 읽으면 table과 byte 단위로 같아요.

## 두 row가 같은 configuration인 mode

- `identical_pair` field가 붙은 mode는 넷이에요. 22일에 동의해 주신 field예요(`docs/data-contracts.md` §14).
  - `media`, `indexing`, `backup` — `no-gain-past-the-floor`. 두 row 어느 쪽에서도 best point가 boot default를 floor 이상 이기지 않았어요.
  - `idle` — `no-scored-term`. 두 row의 tuning 파일 어느 쪽에도 scored term이 없어요.
- 두 번째 RQ0 gate spec 자신의 reader로 읽으면(`label_pairs`) judging 파일 19개 모두 두 row가 서로 달라요. 그래서 table의 byte만으로 pass가 불가능해지지는 않아요.

## pair review

- `docs/daemon/calibrated-table-pair-review.md`에 적었어요. pair 35개를 판단했어요. 예측이고, core 파일은 아직 이 table로 돌리지 않았어요.
- executor 규칙이 방향을 정하는 값에서는 sentence test에 실패한 pair가 없어요.
- 발견:
  - `c2-p2a`에서 oracle은 fixed와 같은 configuration이에요. 두 segment 모두 `gaming/true`에 매핑되고, 그 row가 boot default예요.
  - `compile/true`는 FIFO예요. `c1-compile`에서 build의 turnaround는 좋아지고 editor의 P99는 나빠질 거라고 예측해요.
  - 규칙만으로는 방향이 정해지지 않는 값이 다섯 개 있어요. 그 값들의 방향은 tuning set에만 기대요.

## 인경민께

- 고른 row의 tuning 파일에서 15초를 넘는 wait가 하나 있어요. 두 번째 RQ0 gate spec의 longest-wait line이 다시 여는 조건이에요.
  - `ml-train/true` row, `tune-c1-ml-train-5`에서 23.4초예요. training run(`hog`)이 preemption 뒤에 다시 돌기까지 기다린 시간이에요(`preempt_done`).
  - procedure의 30초 out-of-pick 한계보다는 짧아요.

## 박이안께

- table은 `daemon/driver-table/calibrated.yaml`에 있어요. row마다 entry가 넷이고, daemon의 lint를 통과해요.
- default가 아닌 entry 중 4개는 schema default예요. 그 row의 cap에서 그 algorithm의 point가 tuning set에서 모두 실패했기 때문이에요. justification에 실패가 적혀 있어요.
  - `media/false`, `ml-train/true`, `transcode/true`, `transcode/false`의 FIFO entry예요.
- mapper가 만드는 configuration은 그대로예요. `identical_pair` field는 daemon이 읽지 않아요.
