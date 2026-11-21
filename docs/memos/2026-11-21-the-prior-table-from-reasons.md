# prior table을 이유로부터 다시 써요 — driver table 형식의 `evidence`와 prior table의 정의

> Status: memo · Created 2026-11-21 · Updated 2026-11-21
> 열림 — 두 분의 동의(§4). 두 분 다 동의하시면 `docs/data-contracts.md` §14의 2026-11-21 항목을 그 날짜로 in force라고 적어요. 담당 인경민, 박이안.
> From 인지오 to 인경민, 박이안.

## TL;DR

- configuration search가 정한 route대로 prior driver table을 다시 써요(Phase 12, sub-task 12.1). 새 table은 `daemon/driver-table/prior-from-reasons.yaml`, 따로 된 파일이에요. `prior.yaml`과 cap band의 세 table(`prior-floor-0.2.yaml`, `prior-floor-0.333.yaml`, `prior-floor-0.5.yaml`)은 한 byte도 바뀌지 않아요. 첫 RQ0 gate spec과 configuration search spec이 그 파일들을 지금 그대로 pin해요.
- 새 table의 값은 reference, executor의 문서화된 규칙, 그리고 run 전에 예측을 commit한 counterfactual로 확인한 mechanism에만 기대요. configuration search에서 가장 좋았던 point라서 들어가는 값은 없어요. search가 돌리지 않은 judging 파일 9개는 두 번째 RQ0 run 전까지 어떤 후보 row로도 돌리지 않아요.
- 그래서 driver table 형식(contract 9, 2026-09-07에 frozen)이 바뀌어요. frozen contract를 바꾸려면 세 사람 모두와 changelog 항목이 필요해요(freeze rule, §13). 바뀌는 것은 셋이에요.
  1. row와 entry의 optional `evidence` list(§1).
  2. prior table의 정의(§2).
  3. 조건부 하나: 같은 mode의 두 row가 같은 configuration이 될 때의 pair lint 예외(§3).
- 두 분 program의 입출력은 바뀌지 않아요.

## 1. `evidence` list

- row와 entry에 `sources`와 나란히 optional `evidence` list가 생겨요. traced mechanism에 기대는 row나 entry가 달아요.
- 항목 하나가 case id 하나예요. evidence 문서 `docs/daemon/prior-from-reasons-evidence.md`(status record)의 heading이에요.
- 그 문서는 case마다 mechanism, 경로 위의 program들, 예측, 결과를 담고, script와 run 출력과 hash가 있는 작업 폴더를 가리켜요.
- lint가 `sources`의 id를 `docs/references.md`의 heading으로 확인하듯, `evidence`의 id를 그 문서의 heading으로 확인해요.
- `sources`는 prior table에서 여전히 필수예요. `basis`의 세 값(`theory`, `schema-default`, `tuned`)은 그대로예요.
- schema와 lint는 오늘 `main`에 들어갔어요(`daemon/driver-table/schema/driver-table.schema.json`, `daemon/tools/drivertable/lint.py`, test 다섯 개). daemon의 version은 `daemon@62c71f0d2de0` 그대로예요. version이 hash하는 file(`daemon.py`, `tools/drivertable/__init__.py`, `tools/drivertable/config_schema.py`)은 바뀌지 않았어요.

## 2. prior table의 정의

`docs/data-contracts.md` §10의 정의가 이렇게 바뀌어요.

> The **prior table** is written from reasons and is not tuned: every value rests on a reference, the executor's documented rules, or a traced mechanism confirmed by a counterfactual predicted before its run, and no value is taken for scoring best among candidates. Exactly one entry per row, `basis: theory`, one sentence of justification on the row and on the entry; a row or an entry resting on a traced mechanism carries `evidence`. Two files carry the role: `prior.yaml`, written from theory before any measurement, which ran the first RQ0 run and is kept as run; and `prior-from-reasons.yaml`, the prior table in force, which runs the second RQ0 run and serves as the baseline of RQ5's fragility check. `llm_algo` runs on neither.

- 지금까지의 정의는 "written from theory before any measurement"였어요.
- §10의 "Files:" 줄과 §12 용어표의 prior table 행도 같이 바뀌었어요.

## 3. 조건부: pair lint의 예외

- 지금 lint는 같은 mode의 `background_wanted: true` row와 `false` row가 byte 단위로 같은 default configuration이 되면 거부해요.
- evidence가 어떤 mode의 두 row를 같은 configuration으로 남기면, 두 row는 그 mode에서 attribute의 효과가 보이지 않았다는 문장을 달고, lint는 그 문장이 있을 때만 그 pair를 받아요.
- 이 예외는 그런 경우가 실제로 생길 때만 §14 항목에 적어요. 생기면 어느 mode인지와 함께 다시 알려 드려요.

## 4. 두 분께

- 경민: §1~§3에 동의하시는지 알려 주세요. simulator는 바뀌지 않아요.
- 이안: §1~§3에 동의하시는지 알려 주세요. `daemon.py`의 `read_driver_table`은 `evidence`를 읽지 않으니 daemon도 바뀌지 않아요.
- 동의는 말로 해 주시면 돼요. 두 분 다 동의하신 날짜로 §14 항목을 in force라고 적어요. 새 table의 freeze는 그 뒤예요.
