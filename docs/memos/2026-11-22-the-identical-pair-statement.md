# calibrated table의 identical-pair 문장 — field 하나와 lint 규칙 하나, 동의 부탁

> Status: memo · Created 2026-11-22 · Updated 2026-11-22
> 닫힘 — 인경민과 박이안 두 분 모두 2026-11-22에 인지오에게 구두로 동의했어요. 아래 정정(2026-11-22)으로 고친 `no-gain-past-the-floor`의 뜻에 대한 동의예요. `docs/data-contracts.md` §14의 2026-11-22 entry는 in force예요.
> From 인지오 to 인경민, 박이안.

## TL;DR

- 지금 driver table lint는 한 mode의 두 row(`background_wanted` true와 false)가 byte 단위로 같은 default configuration을 만들면 bug로 보고 실패시켜요.
- calibrated table은 row마다 따로 tune해요(sub-task 12.4의 tuning procedure, `harness/experiments/calibrated-table-tuning.yaml`). 그래서 두 row가 같은 configuration에 닿을 수 있어요.
- idle의 두 row는 반드시 그래요. idle의 두 cell에는 scored term이 없어서 두 row 모두 boot default 그대로예요.
- 그래서 driver-table schema에 optional row field `identical_pair` 하나와, lint 규칙 하나를 제안해요. 두 분의 동의를 부탁해요.

## 무엇이 바뀌나

- **field.** row에 optional field `identical_pair`가 생겨요. calibrated table에서만 쓸 수 있어요. 값은 셋 중 하나예요.
  - `no-scored-term` — 두 row의 tuning 파일 어느 쪽에도 scored term이 없어요.
  - `no-gain-past-the-floor` — 두 row 어느 쪽에서도 boot default를 floor 이상 이기는 point가 없어요.
  - `the-same-tuned-point` — 두 row 모두 움직였고, 같은 configuration으로 갔어요.
- **문장.** row의 `justification`에 그 case의 문장이 들어가요. 문장은 고정이고 tuning tool이 field에서 써요. 손으로 쓰지 않아요.
- **lint.** 한 mode의 두 row가 byte 단위로 같은 default configuration을 만들면, 두 row가 같은 case의 field를 가질 때만 통과해요.
  - field가 없거나 두 row의 case가 다르면 지금처럼 실패해요.
  - pair가 같지 않은 row가 field를 가지면 실패해요.
  - prior table에서는 field 자체가 실패해요.

## 바뀌지 않는 것

- mapper가 만드는 configuration은 그대로예요. daemon은 이 field를 읽지 않아요.
- daemon의 source와 version은 그대로예요(`daemon@62c71f0d2de0`). 바뀌는 파일은 schema(`daemon/driver-table/schema/driver-table.schema.json`), lint(`daemon/tools/drivertable/lint.py`), test 다섯 개예요.
- simulator, prior table, `prior-floor-*.yaml` table 셋은 그대로예요.
- 두 번째 RQ0 gate spec(`harness/experiments/rq0-second-gate.yaml`)과 그 spec이 pin한 파일은 하나도 바뀌지 않아요.

## 언제

- Phase 12 spec은 이 case가 실제로 생길 때만 동의를 묻기로 했어요(decision 7). idle pair 때문에 run 전에 이미 확실해서, tuning procedure의 commit과 함께 지금 물어요.
- tuning run(sub-task 12.5)은 동의를 기다리지 않아요. calibrated table의 freeze가 기다려요.

## 반대하시면

- field 대신 row의 `justification`에 고정 문장만 넣는 방법이 있어요.
- 그러면 lint만 바뀌고 schema는 그대로예요. 이것도 같은 동의가 필요해요.
- table에서 이 부분은 tuning procedure의 commit 때 열려 있는 유일한 부분이에요. 그래서 fallback으로 바꿔도 deviation이 아니에요.

## 부탁

- 동의하시는지, 아니면 반대하시는지 알려 주세요. 반대하시면 fallback이 괜찮은지도 알려 주세요.
- 두 분 모두 동의하시면 §14의 entry를 in force로 바꿀게요.

## 정정 (2026-11-22)

- **`no-gain-past-the-floor`의 뜻.** "두 row 어느 쪽에서도 boot default를 floor 이상 이기는 point가 없어요"를 "두 row 어느 쪽에서도 best point가 boot default를 floor 이상 이기지 않아요"로 고쳐요. tuning run 전에 고쳤어요(sub-task 12.5의 spec, `_dev/docs/spec/jioh/task-12.5-the-tuning-run-and-the-freeze.md`, decision 4).
- **달라지는 것.** 처음 문장으로는 두 row가 모두 boot default에 머무는데 한 row에서 best가 아닌 point 하나가 어떤 term에서 boot default를 floor 이상 이기면, 세 case 어디에도 들지 않아서 tuning tool이 table을 쓰지 않고 멈춰요. 고친 문장으로는 세 case가 이 tuning set의 identical pair를 모두 덮어요.
- **그대로인 것.** case id 셋, field, lint 규칙, 다른 두 case의 뜻, fallback은 바뀌지 않아요. `docs/data-contracts.md`의 §10과 §14 entry도 같은 날 같은 문장으로 고쳤어요.
- **부탁.** 이미 동의해 주셨다면 고친 문장에 대해서도 한 번 더 확인해 주세요.
