# 데이터셋 가이드북

> Status: draft · Created 2026-10-14 · Updated 2027-01-01

이 저장소의 workload dataset이 무엇으로 만들어졌고 그 재료를 왜 믿을 수 있는지를 다루는 두 권입니다. 한 권은 재료인 archetype library, 곧 프로그램 한 종류가 CPU를 어떻게 쓰는지를 규칙과 숫자로 적은 항목들을 설명합니다. 다른 한 권은 그 숫자들이 어떻게 근거를 얻고, 측정되고, 검증됐는지를 설명합니다. 권 번호는 2와 6입니다.

독자는 운영체제와 scheduling을 처음 접하는, 경험 있는 full-stack software engineer입니다. 설명은 한국어로 쓰고 기술 용어는 영어 그대로 둡니다. 이 저장소가 만든 용어와 OS·scheduling 용어는 처음 쓸 때 풀고, 참조하는 문서와 결정은 그 내용을 본문에 적습니다. 결정은 기록된 이유와 함께 적고, 기록된 이유가 없으면 그렇다고 적습니다. 두 권 모두 2027-01-01의 트리에 맞춰 고쳤습니다. 날짜를 붙여 적은 일과 수는 그날의 것입니다.

## 권 목록

| 권 | 제목 | 답하는 질문 |
|---|---|---|
| 2 | [Archetype library: 프로그램 한 종류를 scheduler의 눈으로 적기](02-the-archetype-library.md) | `archetypes.yaml`의 항목들은 각각 무엇을 어떻게 흉내 내고, 그 숫자들은 어디서 왔나. library의 32개 항목 가운데 25개를 다루고, 다루지 않는 일곱은 권의 머리에 이름을 적어 둠 |
| 6 | [근거, 측정, 검증: 숫자 하나가 믿을 수 있게 되는 길](06-grounding-measurement-verification.md) | 데이터셋의 숫자와 구조는 어떤 기준으로 근거를 얻고, 직접 잰 것은 어떻게 재고 확인했으며, 틀린 것은 어떻게 찾아내 고쳤나 |

2권을 먼저 읽습니다. 2권은 측정 방법을 숫자의 출처 표시를 읽을 수 있을 만큼만 설명하고, 자세한 것은 6권에 넘깁니다. 두 권 모두 기록이 스스로 밝힌 한계를 한 장에 모으고, 용어 정리로 끝납니다.

1권과 3권, 4권, 7권, 8권은 tag `docs-before-14.12`에 있습니다.

## 본문 안의 표시

개념을 설명한 직후에 인용 블록으로 붙습니다.

- **왜 이렇게 정했나.** 그 결정의 기록된 이유와 기록된 곳. 2권에서는 표시 뒤에 무엇에 대한 결정인지가 붙기도 합니다.
- **코드로.** 어디에 어떻게 구현되어 있고 그 코드가 무엇을 하는지.
- **열린 자리.** 아직 정해지지 않은 것과, 누가 정하는지 또는 무엇을 기다리는지. 6권에만 있습니다.

## 데이터셋의 다른 부분을 다루는 문서

아래 문서는 모두 영어입니다.

| 알고 싶은 것 | 문서 |
|---|---|
| 데이터셋이 실험에서 맡는 일 | [`docs/background-guide.md`](../../background-guide.md) |
| 어떤 파일들이 있고, 규칙 하나가 목록 둘에서 파일을 어떻게 지으며, 기록된 thread를 어떻게 재생하고, 무작위 값을 어떻게 뽑나. 이렇게 지은 파일의 한계 | [`docs/workload/building-plan.md`](../../workload/building-plan.md) |
| 항목 하나가 파일의 task가 되는 방법과 32개 항목 전부의 목록 | [`docs/workload/archetype-plan.md`](../../workload/archetype-plan.md) |
| 32개 항목을 각각 어떻게 쟀나 | [`docs/workload/measurement-overview.md`](../../workload/measurement-overview.md) |
| job을 기다리는 작업과 미뤄도 되는 작업으로 나누는 기준 | [`docs/workload/ground-truth-criteria.md`](../../workload/ground-truth-criteria.md) |
| timeline과 workload 파일의 field 하나하나 | [`docs/data-contracts.md`](../../data-contracts.md) |
| 파일을 짓고 확인하는 명령, manifest, CI, 트리의 규칙 | [`dataset/README.md`](../../../dataset/README.md) |

두 권은 library와 측정을 정한 결정들을 날짜와 함께 적습니다. 얼린 형식이 언제 어떻게 바뀌었는지는 [`docs/data-contracts.md`](../../data-contracts.md) §14, 변경 기록에 있습니다. 결정의 원래 기록은 `_dev/`에 있습니다. phase와 sub-task의 spec은 `_dev/docs/spec/jioh/`, 조사 기록과 changelog는 `_dev/research/jioh/`, 보관한 기록은 `_dev/archive/`입니다.
