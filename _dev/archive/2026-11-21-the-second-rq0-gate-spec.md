# 두 번째 RQ0 gate spec — 가져가는 것, 빼거나 다시 정한 것, pass와 fail

> Status: memo · Created 2026-11-21 · Updated 2026-11-21
> 닫힘 — 두 분께 부탁하는 것은 없어요. spec은 `harness/experiments/rq0-second-gate.yaml`이에요.
> From 인지오 to 인경민, 박이안.

## TL;DR

- 두 번째 RQ0 gate spec을 첫 번째 spec(`harness/experiments/rq0-gate.yaml`) 옆에 따로 된 파일로 commit했어요. tuning run을 하나도 돌리기 전이에요. 이 commit이 spec의 first pin이에요.
- first pin에서 driver table은 path만 적어요(`daemon/driver-table/calibrated.yaml`). table이 아직 없어서예요. lint는 이 spec을 받고, runner는 돌리기를 거부해요.
- final pin은 pre-run smoke(sub-task 12.6) 뒤에 와요. 그때 고칠 수 있는 것은 넷뿐이에요.
  - calibrated table의 SHA-256
  - 결함을 고쳐서 바뀐 program version
  - guard evidence가 강제하는 guard exemption, 그 이유와 함께
  - 비용 때문에 뺀 reporting line
- `harness/tools/pin_diff.py`가 final pin을 first-pin commit과 비교해서, 이 넷 밖의 변경을 잡아요.

## 그대로 가져가는 것

- judging 파일 19개, K = 10, g = 0.5, N = 100, `random`의 reading(32 row에서 uniform하게 한 번 뽑기). 어떤 pin에서도, 어떤 deviation으로도 바뀌지 않아요.
- condition 셋(`fixed`, `random`, `oracle`), telemetry shape `focus`, primary boot default `ostep`, judging·reporting·variant 파일 목록, Layer-1 exclusion, `c6-dual`의 `provenance_share` exemption.
- reporting line: floor band, g band, headroom count, seed standard error, exclusion accuracy, Layer-1 headline, `random` beats `oracle`, venue factor, first segment의 길이, trace replay, input wake count, longest wait, bounding pair, chain scale 둘, carried half-width 둘, boot-default sweep의 point 열 개.
- 프로그램과 dataset은 지금 것이에요. `simulator@841dc81131cb`, 부호를 읽는 scorer, 두 번째 bless의 dataset과 variant 78개, `daemon@62c71f0d2de0`이에요.
- 첫 run과 계산이 다른 곳은 correction 셋이에요. 모두 `docs/rq0-run-record.md`의 Corrections에 있어요.
  - scorer의 부호(11.1)
  - fork-slot 대기(11.2, simulator의 stage AF)
  - `cpu-batch`의 `python3` re-measurement(11.3)
- prior table의 숫자는 둘이에요. 첫 verdict는 5 of 19예요. 고친 프로그램으로 읽은 post hoc reading은 4 of 19이고, verdict가 아니에요.

## 빼거나 다시 정한 것

- **cap band line을 뺐어요.**
  - 그 line은 verdict가 unwanted row들의 cap(설계값 0.05)에 얼마나 기대는지 읽었어요.
  - row마다 tune한 table에는 설계값 cap을 가진 row가 없어요.
  - 그래서 `prior-floor-*.yaml` table 셋의 pin과, 그 table들에 걸린 C2 pair guard exemption 넷도 빠졌어요.
- **prior table의 duplicate 구조를 적은 statement는 계산하는 line이 됐어요(`table_structure`).**
  - pin된 table의 bytes를 읽어요. 서로 다른 default configuration이 몇 개인지 적어요.
  - judging 파일마다, 그 파일의 scored segment가 가리키는 row와 같은 configuration을 만드는 row가 몇 개인지 적어요.
  - score는 읽지 않아요. prior table에 돌려 보면 첫 gate의 문장이 그대로 나와요. configuration은 8개, C7 파일 9개에서는 13 row예요.
- **re-measurement contingency를 좁혔어요.**
  - carried half-width line의 한 bound에서 verdict count가 primary의 count와 K = 10의 반대편에 떨어질 때만 발동해요.
  - 파일 하나가 g를 넘나들기만 하면 그 axis의 range로 보고해요.
  - 발동해도 table은 다시 tune하지 않아요.
- prior table의 row에 기대는 문장은 첫 gate의 reading으로 남겨요. EDF 파일에서 두 row가 tie한다, cap axis가 inert하다 같은 문장이에요. calibrated table에 대해서는 주장하지 않는다고 표시했어요.
- idle-class work를 가진 파일 여섯(indexer와 backup 파일)이 executor의 idle 규칙이 바뀌면 judging set에 다시 들어온다는 문장은 첫 gate의 규칙으로 표시했어요. 이 gate에는 적용하지 않아요. 이 gate의 judging set은 어떤 pin에서도, 어떤 deviation으로도 바뀌지 않아요.
- **C2 pair guard의 조건부 exemption.** 한 C2 pair가 쓰는 두 row가 고정된 table에서 byte 단위로 같은 default configuration을 만들면, 그 pair의 `oracle` run에서 `c2_pair` guard를 exempt해요. final pin에서 table의 bytes만 보고 적어요. pair의 judging 쪽 파일은 19개에 그대로 남아요.
- **cost response.** 비용이 맞지 않으면 reporting line의 run을 통째로 빼요. criterion의 run 1,938개, reporting core 파일 32개, carried half-width line, N, reading rule은 건드리지 않아요. 빼는 순서는 chain scale, first segment의 길이, trace replay, venue factor, boot-default sweep이에요. 뺀 line은 spec에 남고, not run이라고 비용 근거와 함께 적혀요.

## pass와 fail

- **pass**는 primary boot default에서 judging 파일 19개 중 10개 이상이 g = 0.5를 넘는 것이에요. 그 reading 하나로 정해요.
  - 두 번째 verdict는 언제나 첫 verdict(fail, 5 of 19) 옆에 보고해요.
  - pass는 두 번째 물음의 pass예요. 첫 번째를 바꾸지 않아요.
- calibrated table에서 judging 파일의 두 row가 byte 단위로 같은 default configuration을 만들면, 그 파일은 19개에 남고 g를 넘지 못한 것으로 세요.
  - 두 row는 그 파일과 label이 다른 짝 파일(C2 pair의 다른 쪽, 또는 C1 base와 그 C7 counterpart)이 처음 갈라지는 segment의 label이에요.
  - criterion의 `label_pairs`가 짝을 적고, evaluator가 score를 보지 않고 table의 bytes만으로 정해요.
  - prior table에서는 그런 짝이 하나도 없어요.
- **fail**이면 이 gate는 거기서 끝나요.
  - 다시 tune하지 않고, 이 19개 파일로 gate를 또 묻지 않아요.
  - `docs/research-claims.md`의 link 1은 이 dataset에서 보이지 않았다고 보고해요. actual experiment는 열리지 않아요. 그다음은 셋이 같이 정해요.
  - 실패한 judging 파일마다 read-only configuration search로 분류만 해요. spread가 없는지, calibrated table이 놓친 spread인지예요. table에는 아무것도 쓰지 않아요.
- **`invalid`**(criterion이 읽는 run에서 exempt가 아닌 guard가 실패)는 blind reading에서 gap을 보지 않은 채로 다뤄요. 원인이 row의 configuration이면 그 row를 smoke의 규칙(12.6)으로 고치고, 그 row를 읽는 run을 모두 다시 돌린 뒤에 report를 열어요.

## data contracts

- `docs/data-contracts.md` §10의 문장 둘을 고쳤어요. prior table은 첫 RQ0 gate를 돌렸고, calibrated table은 두 번째 RQ0 gate와 보고하는 모든 결과를 돌려요. §12의 glossary row도 같이 고쳤어요.
- 형식, schema, lint, 프로그램은 그대로예요. §14의 2026-11-21 항목에 적었어요.

## 두 분께

- **경민**: 부탁할 것은 없어요.
  - simulator는 `simulator@841dc81131cb`(stage AF)로 pin했어요.
  - 2026-11-21에 integration gate의 unit과 replay part를 이 version에서 다시 돌렸어요. unit test 일곱이 통과하고, mutant 여섯이 모두 자기 test에서 실패해요. hand fixture 아홉은 header의 version만 빼고 gate 때와 같아요.
  - longest-wait line의 reopen 조건은 그대로예요. judging 파일의 run이 15초를 넘으면 verdict를 읽기 전에 executor-net 문제를 경민과 다시 열어요. `ostep-slice-100000us`는 빼고요.
- **이안**: 부탁할 것은 없어요.
  - 이안이 확인해 준 `random` reading과 N = 100은 바뀌지 않고 그대로 가요. telemetry set이 바뀔 때마다 32 row에서 uniform하게 한 번 뽑고, run마다 seed한 PRNG를 쓰고, latency는 0이에요.
  - daemon이 harness의 mock daemon과 byte 단위로 같은지는 calibrated table로 pre-run smoke(12.6)에서 다시 보여요.
