# 세 번째 RQ0 gate spec을 첫 고정했어요

> Status: memo · Created 2026-12-11 · Updated 2026-12-11
> 닫힘 — 경민 님께 부탁하는 것은 없어요. spec은 `harness/experiments/rq0-third-gate.yaml`, 기록은 `docs/rq0-run-record.md`의 2026-12-11 항목이에요.
> From 인지오 to 인경민.

## 무엇을 묻는지

- 세 번째 RQ0 gate는 `docs/research-claims.md` chain의 link 1을 attribute 수준에서 읽어요. mode는 그대로 두고 attribute만 뒤집어요.
- criterion은 새 condition `oracle_attribute_flipped`를 `oracle`과 비교해요.
  - `oracle_attribute_flipped`는 query 시점마다 ground truth의 mode를 그대로 답하고, `background_wanted`만 반대로 답해요. 파일 하나에 run 하나이고 seed가 없어요.
  - ground truth에 `background_wanted`가 없으면 답하지 않고 fallback해요. `oracle`과 같아요.
- judging 파일의 두 row는 채점 segment의 row와, 같은 mode에서 attribute를 뒤집은 row예요. pinned table의 bytes에서 읽어요.
  - `c2-p1a`와 `c2-p3a`는 pair 건너편 파일의 row(`c2-p1b`의 indexing, `c2-p3b`의 backup)가 아니라, 자기 mode의 `false` row(ml-train, render)와 비교해요.

## 그대로인 것

- judging 파일 19개, K = 10, g = 0.5, gap 공식, no-headroom 규칙이에요.
- 두 row가 byte-identical한 configuration이면 그 파일은 19개에 남고 g를 넘지 못한 것으로 세요. K는 줄지 않아요.
- boot default sweep의 열 점, floor band, g band, headroom count, venue factor, 첫 segment 길이, trace replay, chain scale, carried half-width line 둘, bounding pair, table 구조, note 다섯이에요. 비교 대상만 `oracle_attribute_flipped`로 바뀌었어요.
- 첫 고정과 최종 고정, diff check, deviation 규칙, re-measurement contingency, `invalid` verdict 규칙도 두 번째 spec 그대로예요.

## 바뀐 것

- **`random`은 reporting line 하나로 남아요.** judging 파일 19개에서 primary boot default로 N = 100을 돌리고, 두 번째 gate의 criterion 그대로 읽어요. verdict은 이 line을 읽지 않아요. `random` run의 guard 실패는 이 line을 unavailable로 만들 뿐, verdict을 invalid로 만들지 않아요.
- **daemon.** 제가 daemon 주인으로서 `oracle_attribute_flipped`를 `daemon/daemon.py`와 harness의 mock daemon에 넣었어요. core 파일 51개에서 mock과 byte 단위로 같아요(816 run). version은 `daemon@5db07b22fe7e`예요. `docs/data-contracts.md` §12의 condition 행에도 넣었어요(§14, 2026-12-11).
- **scoring spec.** `c3-workday`의 mailer term이 `input_latency` 대신 `app_latency`를 읽어요. mailer의 segment에는 keystroke가 없고 outside event 607개만 있어서, 예전 term은 행을 하나도 읽지 못했어요. scoring spec lint에 이것을 잡는 check를 더했어요.
- **guard spec 1.5.** `oracle_attribute_flipped`는 `random`이 받는 guard를 모두 받아요. `c2_pair`는 적용하지 않아요. `c6-dual`의 `provenance_share` 면제가 이 condition까지 늘었어요.
- **새 reporting line.**
  - 뒤집은 row가 `oracle`보다 나은 파일
  - 뒤집은 arm의 점수를 `fixed`와 비교한 것
  - 두 row가 다른 judging 파일 수와 그중 g를 넘은 수
  - pair 파일 네 개의 첫 segment에서 그 mode의 두 row가 같은 configuration인지
  - report를 열기 전에 읽는 condition check: `oracle_attribute_flipped`의 모든 query가 mode는 맞고 attribute는 틀렸는지
  - input wake count에 condition마다 행 수와 censored 수를 더했어요.
- run은 모두 2,797개예요. core 파일 51개 × 세 condition(153), `random` 1,900, variant 78개 × 세 condition(234), sweep의 `fixed` 510이에요.

## simulator

- spec은 `simulator@1507d5c64b93`를 고정해요. 경민 님께 12월 10일 memo(`docs/memos/2026-12-10-simulator-changes-by-jioh.md`)로 알린 stage AI와 AJ가 들어간 version이에요. 두 stage의 test(`test_batch_class.py`의 (e), `test_cycle_class.py`)와 mutant 다섯이 conformance를 보이는 것에 더해졌어요.
- longest wait line의 reopen 조건도 그대로예요. judging 파일의 run에서 가장 긴 대기가 15 s를 넘으면, verdict을 읽기 전에 executor-net 질문을 경민 님과 다시 열어요. 100 ms boot default(`ostep-slice-100000us`)의 run은 빼요.

## 결과가 무엇으로 이어지는지

- **pass**: 실제 experiment를 다음 phase로 열어요. 보인 것은 정확히 "이 dataset과 freeze한 table에서, 세 번째로 물었을 때, attribute 수준의 link 1"이에요. 앞의 fail 둘, `random` line의 수, 모든 limit과 range를 옆에 적어요.
- **fail**: 이 gate에서 final이에요. re-tuning도, 이 19개 파일에 또 다른 gate도 없어요. attribute 수준의 link 1은 이 dataset에서 보이지 않았다고 보고하고, 실제 experiment는 열지 않아요. 그다음은 팀이 정해요. 두 번째 spec의 같은 조항을 한 번 넘었다는 것을 spec에 적었고, reopen 조항은 쓰지 않았어요.

## limit으로 적은 것

13.4에서 넘겨받은 것들이에요. 기록은 `_dev/docs/audit/jioh/2026-12-10-rule-b1-judged-again.md`예요.

- replay한 serving thread가 기록된 departure까지 돌고도, 채점하는 delivery 일부를 끝내 처리하지 못해요. Kdenlive의 transcode 파일들과 VS Code의 `tune-c7-compile` 파일들이에요.
- serving thread의 request 하나가 running slice를 넘으면 batch class에 들어가요. rule B1 자신의 경우예요.
- 채점하는 application의 다른 thread(`kdenlive_render`, VS Code의 worker)가 batch class에 있어요. 채점 경로 밖이에요.
- LOTTERY가 batch가 아닌 serving thread를 departure까지 한 번도 뽑지 않아요. 두 class 규칙 밖이에요.
- `c2-p1a@seg1-120s`는 채점 segment의 keystroke 4개로 editor의 `input_latency`를 채점해요.
- pair 파일 네 개의 첫 segment도 뒤집은 row로 돌아요. 뒤집은 arm의 비용과 `oracle`의 headroom이 gap 하나에 같이 들어가요.
