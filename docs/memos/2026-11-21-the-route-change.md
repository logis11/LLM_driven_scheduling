# route가 바뀌어요 — calibrated table과 두 번째 RQ0 gate

> Status: memo · Created 2026-11-21 · Updated 2026-11-21
> 닫힘 — 두 분께 부탁하는 것은 없어요. 기록은 `docs/rq0-run-record.md`의 2026-11-21 route change 항목이에요.
> From 인지오 to 인경민, 박이안.

## 바뀐 것

- 첫 RQ0 verdict는 돌린 그대로 final이에요. fail이고, judging 파일 19개 중 5개가 g를 넘었어요(K = 10).
- configuration search 결과 memo(`docs/memos/2026-11-21-configuration-search-result.md`)에서 driver table을 다시 쓰고, 어떻게 쓸지는 Phase 12 spec에서 정한다고 했어요. 그게 정해졌어요.
- driver table을 calibrated table(`docs/data-contracts.md` §10)로 다시 써요.
  - 새로 generate하는 tuning set에서 row마다 tune해요. tuning set은 driver table의 32 cell을 모두 덮고, core set과 그 variant 파일과는 겹치지 않아요.
  - tuning 절차는 tuning run을 하나라도 돌리기 전에 commit해요.
  - 이 gate를 위해 table은 한 번만 tune해요.
- 두 번째 RQ0 gate spec은 첫 번째(`harness/experiments/rq0-gate.yaml`) 옆에 따로 된 파일이고, tuning run 전에 고정해요. 첫 gate의 judging 파일 19개와 criterion을 그대로 가져가요. K = 10 of 19, g = 0.5, N = 100 seed, `random`은 32 row에서 uniform하게 한 번 뽑기예요.
- 그 table로 두 번째 RQ0 gate를 돌려요.

## 거둬들인 것

- 오늘 `main`에 proposed로 들어갔던 driver table 형식 변경(sub-task 12.1)을 거둬들였어요(`fad870ba`).
  - `docs/data-contracts.md` §14의 2026-11-21 항목은 그 자리에 두고, withdrawn, never in force라고 적었어요. §10과 §12의 glossary row는 그 항목 전의 문장으로 돌렸어요.
  - schema의 `evidence` list와 lint는 그 전으로 돌렸어요. daemon은 `daemon@62c71f0d2de0` 그대로예요.
  - 그 변경에 동의를 부탁하던 memo는 보내지 않은 채 지웠어요. 두 분이 동의할 것은 없어요.

## 두 분께

- 경민: 부탁할 것은 없어요. simulator는 바뀌지 않아요.
- 이안: 부탁할 것은 없어요. calibrated table은 row마다 entry 넷, algorithm마다 하나씩이 다 있어요. `llm_algo`가 읽는 entry예요.
- 미리 알려 드릴 것이 하나 있어요. 한 mode의 두 row(`background_wanted` true와 false)가 tune한 결과 같은 default configuration이 되면, 지금 lint는 그 pair를 bug로 보고 거부해요. 그 경우가 생기면 두 row에 tuning set에서 그 attribute가 그 mode에 효과가 없었다고 적고, lint가 그 문장이 있을 때만 그 pair를 받도록 바꿔요. contract 변경이라 그때 두 분께 동의를 부탁드릴게요(sub-task 12.5). 생기지 않으면 부탁할 것도 없어요.
