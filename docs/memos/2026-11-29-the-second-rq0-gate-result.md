# 두 번째 RQ0 gate의 결과 — FAIL, 19개 중 9개

> Status: memo · Created 2026-11-29 · Updated 2026-11-29
> 열림 — 그다음에 무엇을 할지는 팀이 정해요(두 번째 RQ0 gate spec의 statement `failure-procedure`). run의 기록은 `docs/rq0-run-record.md`의 2026-11-29 section, report는 `harness/experiments/rq0-second-gate/`에 있어요.
> From 인지오 to 인경민, 박이안.

## 결과

- 두 번째 RQ0 gate spec(`harness/experiments/rq0-second-gate.yaml`)의 13,668 run을 calibrated table(`daemon/driver-table/calibrated.yaml`) 위에서 2026-11-27 18:45에 시작해서 2026-11-29 06:26에 끝냈어요(35시간 40분). 실패한 run도, 멈춤도 없었어요. `simulator@841dc81131cb`, `daemon@62c71f0d2de0`로 돌렸어요.
- report를 열기 전에 guard와 15초 이상의 wait부터 읽었어요. verdict이 읽는 1,938 run에서 걸린 것은 `c1-compile`의 build process가 LOTTERY configuration 아래에서 15.5–16.9초 기다린 `ready_done` wait 25개뿐이에요. 경민님이 2026-11-27에 답해 준 그 경우(net 없음, `docs/memos/2026-11-27-the-compile-wait-and-the-starvation-net.md`)라서 report를 열었어요.
- verdict은 **FAIL**이에요. judging 파일 19개 중 9개가 gap ≥ g = 0.5를 넘었고, 필요한 수는 K = 10이에요.
  - `c7-compile`은 gap이 0.754로 g를 넘지만, compile의 두 row가 같은 configuration이라 규칙대로 못 넘은 것으로 세요.
  - `c1-ml-train`은 0.462로 g 바로 아래예요.
- **최종**이에요. spread를 달고 다니는 측정값들을 구간의 양 끝에 두어도 둘 다 9개라서 re-measurement contingency는 발동하지 않았어요.
- g를 0.25로 낮추면 14개, 0.33이면 12개로 PASS예요. 사전 규칙대로 verdict은 g에 대한 범위로 보고해요.
- link 2(행동만 봐서는 안 보이는 차이가 있다)는 서 있어요. 19개 중 16개에 headroom이 있어요. 없는 셋은 `c2-p2a`, `c7-office`, `c7-photo`예요.
- 첫 gate와 비교하면 첫 gate의 최종 verdict은 19개 중 5개였어요. 같은 프로그램으로 읽은 post hoc reading으로는 4개였어요.

## 범위와 한계

- boot default의 top slice를 바꾸면 9개에서 11개 사이예요. 0.5, 0.7, 1.2, 2, 12, 20 ms에서 PASS, 5, 7, 30 ms에서 FAIL이에요. 100 ms는 guard가 실패해서 읽지 않아요.
- venue factor ×0.8에서 12개, ×1.25에서 11개로 PASS예요. 첫 segment 30초에서 10개로 PASS, 120초에서 9개예요.
- chain scale line은 chain을 키운 `c2-p2a`, `c2-p2b` 변형의 random seed에서 `starvation_floor`가 실패해서 읽지 않아요.
- trace replay는 일치하지 않아요. `c7-dev`가 replay에서 g 아래로 내려가요(1.221 → 0.463). compiled stream의 순서에 대한 위협으로 verdict 옆에 적어요.

## 인지오가 할 일

1. 12.8 docs sweep으로 Phase 12를 닫아요.
2. statement `failure-procedure`의 read-only configuration search는 다음 phase에서 따로 spec을 써서 해요. 실패한 judging 파일 하나하나를 calibrated table 위에서 첫 search의 finding으로 나눠요. 찾은 것은 table에 쓰지 않아요.

## 두 분께

- 이 gate는 이번 FAIL로 끝이에요. re-tuning도, 이 19개 파일에 대한 또 다른 gate도 없어요. 그다음에 무엇을 할지는 팀이 정할 일이에요.
- 정할 것 하나: gate가 FAIL이어도 실제 experiment를 팀의 결정으로 시작할지예요. 그렇게 하면 experiment의 기록에 다음을 적어요.
  - gate는 사전 등록대로 FAIL이에요(19개 중 9개, K = 10).
  - 하나 차이예요. g = 0.33에서는 PASS이고, boot default의 top slice 9개 중 6개에서도 PASS예요.
  - `c1-compile`과 `c7-compile`은 run 전부터 g를 넘을 수 없었어요(compile의 두 row가 같은 configuration). 그 둘을 빼면 17개 중 9개로 과반이에요. 하지만 spec은 그런 파일도 19개 안에 두고, 못 넘은 것으로 세요. K는 "19개의 과반"인데, 넘을 수 있는 파일의 수가 줄어도 같은 수로 남아요. 이것을 gate 설계의 한계로 적어요.
  - experiment의 결과는 통과한 gate 위에 서지 않아요. 그 한계를 안고 가요.
- 경민님: simulator를 바꾸면 version이 바뀌니까 알려 주세요.
- 이안님: 지금 부탁할 것은 없어요.
