# 가이드북 시리즈

이 연구를 이해하는 데 필요한 배경을 가르치는 교과서 시리즈입니다.

연구는 언어 모델에게 데스크톱의 process tree와 명령줄, focus를 보여주면 사용자가 어떤 일을 기다리고 있는지 알아낼 수 있는지, 그리고 그 앎으로 Linux가 CPU를 더 잘 나누게 되는지를 묻습니다. 이 시리즈는 운영체제를 전혀 모르는 상태에서 시작해서, 그 질문이 왜 생기는지와 다른 연구자들이 비슷한 문제를 어떻게 다뤄왔는지까지 갑니다. 연구 자체가 무엇을 주장하고 어떻게 재는지는 아래의 "연구 자체를 다루는 문서"에 있습니다.

workload 데이터셋의 재료와 그 근거는 [데이터셋 가이드북](dataset/README.md) 두 권이 따로 다룹니다.

## 권 목록

| 권 | 제목 | 답하는 질문 | 상태 |
|---|---|---|---|
| 1 | [시스템과 scheduling](vol-01-systems-and-scheduling.md) | core 하나가 어떻게 여러 일을 동시에 하는 척하고, 다음에 실행할 일은 무엇을 보고 고르며, 지금 쓰는 OS들은 무엇을 하고 어디서 막혀 있나 | 완성 |
| 2 | [관련 연구 지형도](vol-02-related-work.md) | 이 연구와 나란히 놓이는 연구와 제품은 무엇을 시도했고 어디서 멈췄나 | 완성 |

1권을 먼저 읽습니다. 2권은 1권에서 배운 알고리즘과 용어를 이어서 씁니다. 각 장은 정리로 끝나고, 권의 마지막 장은 그 권에 나온 용어를 모은 것입니다.

2026년에 쓴 3권부터 6권은 tag `docs-before-14.12`에 있습니다.

## 본문 안의 표시

개념을 설명한 직후에 인용 블록으로 붙습니다. 1권은 첫째만 쓰고, 2권은 셋을 다 씁니다.

- **이 연구에서는.** 1권에서는 방금 배운 일반론이 이 연구에서 어떤 결정으로 나타났는지, 2권에서는 앞의 연구와 이 연구가 무엇이 같고 무엇이 다른지.
- **논문으로.** 그 내용이 논문의 어느 절에서 어떤 역할을 하는지.
- **확인한 방식.** 인용문을 어느 판본에서 언제 어디서 읽었는지. 1차 자료를 읽지 못한 자리는 **확인 필요**로 표시하기로 되어 있고, 2권에 그렇게 남은 자리는 없습니다.

## 연구 자체를 다루는 문서

아래 문서는 모두 영어입니다.

| 알고 싶은 것 | 문서 |
|---|---|
| 문제부터 실험과 주장까지 한 번에 | [`docs/background-guide.md`](../background-guide.md) |
| 무엇을 주장하고, 무엇이 나오면 주장에 불리하며, 무엇은 주장하지 않나 | [`docs/research-claims.md`](../research-claims.md) |
| 실험을 왜 이렇게 지었나. 왜 CPU가 하나이고, 왜 모델의 추론을 지연으로만 치며, 왜 모델과 규칙에 같은 목록을 보여주나 | [`docs/research-proposal.md`](../research-proposal.md) |
| 이 연구가 쓰는 말의 뜻 | [`docs/terminology.md`](../terminology.md) |
| 무엇을 재고, 잰 것을 어떻게 비교하고 보고하나 | [`docs/harness/metrics.md`](../harness/metrics.md) |
| 비교하는 조건들은 각각 무엇을 하나 | Linux의 기본값, CachyOS의 목록, 정답을 아는 조건은 [`docs/daemon/catalogue-and-ground-truth-conditions.md`](../daemon/catalogue-and-ground-truth-conditions.md), 직접 쓴 두 규칙은 [`docs/daemon/combined-rule.md`](../daemon/combined-rule.md), 언어 모델의 두 조건은 [`docs/daemon/llm-conditions.md`](../daemon/llm-conditions.md) |
| workload 파일이 어떻게 지어지나 | [`docs/workload/building-plan.md`](../workload/building-plan.md) |
| 시뮬레이터가 무엇을 해야 하나 | [`docs/simulator/simulator-guide.md`](../simulator/simulator-guide.md) |
| 프로그램들이 주고받는 파일의 형식 | [`docs/data-contracts.md`](../data-contracts.md) |

나머지는 [`docs/README.md`](../README.md)의 목록에서 찾습니다.
