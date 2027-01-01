# RQ0 gate를 세 번째로 물어요 — foreground model을 고친 뒤

> Status: memo · Created 2026-11-29 · Updated 2026-11-29
> 닫힘 — 두 분께 부탁하는 것은 없어요. 기록은 `docs/rq0-run-record.md`의 2026-11-29 route change 항목이에요.
> From 인지오 to 인경민, 박이안.

## 바뀐 것

- 두 번째 RQ0 verdict은 돌린 그대로 final이에요. fail이고, judging 파일 19개 중 9개가 g를 넘었어요(K = 10).
- 두 번째 gate 결과 memo(`docs/memos/2026-11-29-the-second-rq0-gate-result.md`)의 "닫힘"에서 실제 experiment는 시작하지 않고, foreground model을 고친 뒤 gate를 다시 묻는다고 했어요. 그 route를 기록했어요(Phase 13, `_dev/docs/spec/jioh/phase-13-the-merged-foregrounds-and-the-rq0-gate-asked-again.md`).
- 순서는 이래요.
  1. dataset의 foreground model을 audit해요. archetype마다 process tree를 합친 방식, 입력 하나의 run을 자르는 window 규칙, 지금의 채점 term에 비춘 rule B1, 그리고 core와 tuning 파일 전부의 trace 진단이에요.
  2. model을 고쳐요. 합쳐진 task에서 떼어 낸 task는 실제 machine에서 그 process가 보이는 그대로 보여요.
  3. 고친 library로 모든 set을 한 번 bless해요. core set과 variant 78개, tuning set, generate한 set 다섯 개예요.
  4. 고친 dataset에서 rule B1을 다시 판단해요.
  5. calibrated table을 다시 지은 tuning set에서, commit된 tuning 절차 그대로 다시 tune하고 freeze해요.
  6. 세 번째 RQ0 gate spec을 고정하고, 돌리고, 읽고, 기록해요. 첫 고정은 rebuild 뒤, tuning run이 점수를 내기 전이에요.
- 두 번째 gate spec의 `failure-procedure`가 fail 뒤에 하라고 한 read-only configuration search는 하지 않아요. 원인이 table이 아니라 dataset의 model에 있다는 것을 trace가 보여 줬기 때문이에요.

## 무엇을 넘어서는지

- `failure-procedure`는 "이 19개 파일에 또 다른 gate는 없다"와 "re-tuning은 없다"고 해요. 이번에 둘 다 넘어서고, 그것을 기록에 적었어요.
- 지키는 것도 적었어요. 두 번째 verdict은 final이에요. link 1은 이 dataset(두 번째 gate가 돌린 model)에서는 보이지 않았다고 보고해요. 실제 experiment는 열지 않아요.
- 근거는 merged foreground예요. 그 결함이 verdict을 어느 쪽으로 움직였는지는 주장하지 않아요. g를 넘은 9개 중 5개도 그 파일들이에요. 그 파일들에서 gate가 link 1이 아닌 다른 것을 쟀다는 것이 근거예요.
  - VS Code와 Kdenlive의 12개 파일: 합치기가 실제 machine에는 없는 의존을 더해요.
  - GIMP의 `c7-photo`: batch class 몫만 해당해요.
- 두 번째 gate의 결과 19개를 다 본 뒤이고, 결함도 report를 연 뒤에 찾았어요. 그래서 세 가지를 지켜요.
  - model을 고치는 것은 실제 program의 측정에 기대요. 점수가 아니에요.
  - 세 번째 gate spec의 첫 고정 전에는 고친 model의 점수를 읽지 않아요.
  - tuning 절차는 commit된 그대로예요. judging 파일의 점수를 읽지 않는 근거가 있을 때만 바꾸고, deviation으로 기록해요.
- audit에서 원인이 dataset 밖에 있다고 나오면 phase의 범위를 다시 정하고, 기록에 따로 적어요.

## 두 분께

- 경민님: 지금 부탁할 것은 없어요. simulator는 바뀌지 않아요. rule B1은 dataset을 고친 뒤에 다시 판단하고, 고친 dataset에서도 문제가 남을 때만 memo로 변경을 부탁드릴게요. 두 번째 gate 결과 memo의 "추가"에서 여쭌 것(이 파일들에서 batch class가 foreground를 담는 것이 simulator의 의도인지)은 여전히 열려 있어요. 답을 주시면 그 판단에 쓸게요. 답을 기다리느라 audit이나 model 수정이 멈추지는 않아요.
- 이안님: 지금 부탁할 것은 없어요. model을 고치면 합쳐진 foreground에서 task가 떨어져 나와요. 그래서 workload 파일이 바뀌어요. daemon이 읽는 것에서 무엇이 바뀌는지는 수정 방식을 정할 때(sub-task 13.3) 알려 드릴게요. 지금 알고 있는 daemon 변경은 없어요.
