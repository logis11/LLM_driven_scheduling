# 두 번째 RQ0 gate의 결과 — FAIL, 19개 중 9개

> Status: memo · Created 2026-11-29 · Updated 2026-11-29
> 닫힘 — 실제 experiment는 시작하지 않고, dataset의 foreground model을 고친 뒤 RQ0 gate를 다시 물어요(아래 "닫힘"). 두 분께 지금 부탁하는 것은 없어요. run의 기록은 `docs/rq0-run-record.md`의 2026-11-29 section, report는 `harness/experiments/rq0-second-gate/`에 있어요.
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

## 추가 (2026-11-29) — 합쳐진 foreground

report를 연 뒤에 run의 trace와 tuning run의 points 파일을 읽다가 찾은 것이에요. verdict은 그대로예요. `invalid-verdict`는 verdict이 읽는 run의 guard 실패만 다루고, 이건 거기에 해당하지 않아요. 기록은 `docs/rq0-run-record.md`의 2026-11-29 section 끝, 분석은 `_dev/research/jioh/task-12.7-the-second-rq0-gate-run/findings-8-14/`에 있어요.

- judging 파일 19개 중 13개의 주 채점 대상이, dataset이 process tree와 thread를 전부 task 하나로 합쳐서 싣는 앱이에요(9.5의 D14).
  - VS Code: `c1-compile`, `c7-compile`, `c1-ml-train`, `c7-ml-train`, `c2-p1a`, `c7-dev`
  - Kdenlive: `c1-render`, `c1-transcode`, `c2-p3a`, `c7-render`, `c7-transcode`, `c7-video-edit`
  - GIMP: `c7-photo`
  - g를 넘은 9개 중 5개가 여기 들어요.
- VS Code의 keystroke 하나는 다음 keystroke까지 tree 전체가 쓴 CPU예요(D13). language server가 매 keystroke마다 파일을 다시 검사하는 것까지 들어가서 중앙값이 77 ms예요(D25). 그래서 다음 keystroke는 그 검사가 끝나야 처리돼요. VS Code 문서는 extension과 language server를 renderer와 분리된 process에 둬요(`docs/references.md`에 추가).
- Kdenlive의 preview-render에서는 별도 process인 `kdenlive_render`가 CPU의 94.7 %를 써요. 그런데 editor task에 합쳐져 있어요.
- GIMP는 측정에서 UI를 받는 `gimp` thread 하나가 filter도 돌렸어요(CPU 하나에 묶인 환경, D21). 합치기가 만든 거짓 의존은 거의 없어요.
- 결과
  - foreground가 자기 일에 밀려서 몇 초씩 block하지 않아요. 그래서 batch class rule(B1)에 따라 CPU의 76–99 %를 batch class로 받아요.
  - `oracle`에서 채점 latency의 37–88 %가 자기 앞선 일 뒤에서 기다린 시간이에요. 어떤 configuration도 이 부분은 못 줄여요.
  - LOTTERY의 0.9 share와 100 ms tenure가 background가 아니라 foreground 쪽으로 가요. calibrated table pair review의 finding 8과 14, 그리고 compile의 두 row가 같은 configuration이 된 이유가 이거예요.
- B1 memo(2026-09-09)는 "editor는 burst 뒤에 block하고, 채점은 `ready_wait`"라는 전제로 editor가 보호된다고 봤어요. 이 파일들에서는 editor가 block하지 않고, 2026-10-30부터 채점은 queue를 세는 `input_latency`예요.
- 경민님께: B1과 executor에 대해 의견이 있으면 알려 주세요. 이 파일들에서 batch class가 foreground를 담는 것이 simulator의 의도인지가 질문이에요.
- 이안님께: daemon에 영향은 없어요. calibrated table의 몇 row가 이름이 말하는 이유와 다른 이유로 이기고 있다는 것만 알아 두세요.

## 닫힘 (2026-11-29)

- 열린 질문(gate가 FAIL이어도 실제 experiment를 시작할지)의 답은 "시작하지 않아요"예요. 위 "추가"의 합쳐진 foreground를 dataset의 model 결함으로 보고, Phase 13에서 foreground model을 고친 뒤 RQ0 gate를 세 번째로 물어요(`_dev/docs/spec/jioh/phase-13-the-merged-foregrounds-and-the-rq0-gate-asked-again.md`, decision 7).
- "인지오가 할 일" 2번의 read-only configuration search는 하지 않아요. 원인이 table이 아니라 dataset의 model에 있다는 것을 trace가 보여 줬기 때문이에요(같은 spec, decision 4). 그 근거는 `docs/rq0-run-record.md`의 route change entry에 적고, 두 분께 memo로 알려 드려요.
- 두 번째 verdict은 그대로예요. FAIL, 최종, 19개 중 9개예요.
