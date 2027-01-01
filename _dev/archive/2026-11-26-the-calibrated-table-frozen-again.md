# calibrated table을 다시 읽고 다시 freeze했어요

> Status: memo · Created 2026-11-26 · Updated 2026-11-26
> 닫힘 — 두 분께 부탁하는 것은 없어요. 기록은 `harness/CHANGELOG.md`의 2026-11-26 항목들(widened exclusion으로 다시 읽고 다시 freeze, 두 번째 RQ0 gate spec의 deviation)이에요.
> From 인지오 to 인경민, 박이안.

## TL;DR

- calibrated table(`daemon/driver-table/calibrated.yaml`)이 freeze 뒤에 바뀌었고, 다시 freeze됐어요. 새 SHA-256은 `c99e1f674c01e6aaee4c052e8bc4091cb39321e4ab9cb953a57070160bdee320`이에요. 첫 freeze의 `2ae0be7d…`는 git의 `a1faefc6`에 그대로 있어요.
- 바뀐 이유는 tuning run이 기록한 guard 실패예요. 새로 돌린 run은 없고, judging 파일의 score도 guard도 읽지 않았어요.
- 32 row 중 12 row의 default가 바뀌었어요. `compile`의 두 row가 같은 configuration이 되어서, 두 번째 RQ0 gate의 judging 파일 19개 중 17개가 g를 넘을 수 있어요(k = 10).

## 왜 바뀌었나

- `random` condition은 telemetry set이 바뀔 때마다 32 row 중 하나를 뽑아요. 그래서 gate run에서는 모든 row의 default configuration이 모든 judging 파일에 올라가요. criterion이 읽는 run에서 wait가 30초를 넘으면 verdict가 무효예요.
- 첫 freeze의 distinct default configuration 14개 중 10개(12 row)가 자기 cell이 아닌 tuning 파일에서 guard에 실패하거나 30초 넘게 기다렸어요. compile, ml-train, transcode의 C1·C7 cell들이고, 모두 judging 파일이에요.
- 그래서 tuning procedure의 out-of-pick 규칙을 넓혔어요. 전에는 자기 cell의 파일 5개만 봤는데, 이제는 scored tuning 파일 150개 전부를 봐요. 그중 하나에서라도 실패한 point는 모든 row의 pick에서 빠져요. 820개 point 중 754개가 남아요(MLFQ 474/534, EDF 48/48, LOTTERY 232/232, FIFO 0/6).
- objective, floor, tie, entry 규칙은 그대로이고, 같은 tool이 commit된 points 파일과 waits 파일에서 table 전체를 다시 읽었어요. 예전 procedure로 다시 읽으면 첫 freeze의 byte가 그대로 나와요.

## 바뀐 row

- default가 바뀐 row는 12개예요. 모두 자기 예전 default가 다른 cell에서 실패했기 때문이에요.
  - `mail/false`, `dev/false`, `photo/false`, `video-edit/false`, `compile/true`, `compile/false`, `render/true`, `render/false` — LOTTERY가 됐어요.
  - `ml-train/true`, `ml-train/false`, `transcode/true`, `transcode/false` — MLFQ 그대로, slice·boost·cap이 바뀌었어요.
- 이제 distinct default configuration은 13개이고, 어느 것도 scored tuning 파일에서 실패하지 않아요.

## 두 row가 같은 configuration인 mode

- `media`, `indexing`, `backup` — `no-gain-past-the-floor`, `idle` — `no-scored-term`. 예전과 같아요.
- `compile`이 새로 생겼어요 — `the-same-tuned-point`. 두 row 모두 `lottery-s100000-w0.9-cnone`으로 움직였어요. `identical_pair` field를 달고 있고, lint를 통과해요.
- 두 번째 RQ0 gate spec 자신의 reader로 읽으면 `c1-compile`과 `c7-compile`이 g를 넘을 수 없어요. 나머지 17개는 넘을 수 있어서, table의 byte만으로 pass가 불가능해지지는 않아요.

## pair review

- `docs/daemon/calibrated-table-pair-review.md`에 날짜가 붙은 section을 더했어요. 바뀐 row가 있는 pair를 모두 다시 판단했어요. 예측이고, core 파일은 아직 이 table로 돌리지 않았어요.
- 발견:
  - 규칙이 방향을 정하는 값에서 sentence test에 실패한 pair가 여섯이에요. ml-train과 transcode는 원하는 job의 cap이 원하지 않는 job의 cap보다 낮아요(0.275 대 0.725, 0.275 대 0.5). render의 `false` row는 원하지 않는 export에 더 큰 share를 줘요. `mail/false`, `photo/false`, `video-edit/false`의 0.9 share는 batch class인 upgrade에 lane을 줘요. row는 tune된 그대로예요.
  - `compile`의 picked point는 tuning 파일 세 개에서 15초를 넘게 기다려요(최대 18.3초, build job의 process). 30초 out-of-pick 한계보다는 짧아요. 예전의 `ml-train/true` 23.4초는 없어졌어요.

## 그 밖에

- `docs/data-contracts.md` §10에 "scored best" 옆으로 한 문장이 들어갔어요: scored tuning 파일 어느 하나에서라도 guard에 실패하거나 30초 넘게 기다린 point는 모든 row의 pick에서 빠져요. §14에 항목이 있어요. format, schema, lint, daemon은 그대로예요.
- 두 번째 RQ0 gate spec(`harness/experiments/rq0-second-gate.yaml`)에 이 변경이 deviation으로 적혔어요. 아직 첫 pin이고, final pin은 pre-run smoke 뒤예요.

## 박이안께

- 모든 row의 FIFO entry가 그 row의 cap에서 FIFO의 schema default예요. FIFO의 point 6개가 모두 scored tuning 파일 어딘가에서 실패했기 때문이에요. 각 entry의 justification에 실패가 적혀 있어요.
- mapper가 만드는 configuration의 규칙은 그대로예요. table의 path도 같아요.
