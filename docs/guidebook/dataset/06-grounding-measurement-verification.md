# 6권 · 근거, 측정, 검증: 숫자 하나가 믿을 수 있게 되는 길

> Status: draft · Created 2026-10-14 · Updated 2027-01-01

**데이터셋의 숫자와 구조는 어떤 기준으로 근거를 얻고, 우리가 직접 잰 것은 어떻게 재고 확인했으며, 틀린 것은 어떻게 찾아내 고쳤나.**

---

이 데이터셋은 세 겹으로 되어 있습니다. 맨 아래에는 `dataset/archetypes.yaml`, 곧 **archetype library**가 있습니다. archetype은 "어떤 종류의 프로그램이 CPU를 어떻게 쓰는가"를 규칙과 숫자로 적어 둔 항목입니다(예: `office-writer`는 LibreOffice Writer에 사람이 타이핑할 때의 행동). 그 위에 **규칙(rule)**이 있습니다. `dataset/lists.yaml`은 응용과 job(build, 내보내기, 업그레이드 같은 무거운 작업)의 목록이고, `dataset/shapes.yaml`은 그 목록으로 파일을 짓는 규칙입니다. 규칙은 "앞에 있는 응용 하나(또는 없음)와 그 뒤의 job들"의 조합마다 **timeline**, 곧 어떤 프로그램이 언제 시작해 어떤 archetype으로 사는지를 적은 각본을 짓습니다. 손으로 쓴 timeline은 없습니다. 맨 위에서 **compile**(이 저장소의 `wlc` 컴파일러가 timeline과 library를 읽어 무작위성을 모두 풀어 낸 실행 가능한 workload 파일을 만드는 단계)이 일어나고, 그 결과물이 simulator와 harness가 먹는 workload 파일입니다. 파일에는 job마다 **라벨**이 붙습니다. 사용자의 행동이 시작한 run이면 기다리는 작업(`waited for`), service나 timer 같은 장치가 시작한 run이면 미뤄도 되는 작업(`can be put off`)이고, 사람이 아니라 compiler가 시작 방식에서 읽어 적습니다. 2권이 archetype 하나하나가 무엇이고 어떤 값을 갖는지를 설명한다면, 이 권은 그 값들 **밑에 깔린 바닥**을 설명합니다.

바닥이란 이런 질문들입니다. `package-upgrade`라는 archetype이 CPU를 26.385초 쓴다고 적혀 있는데, 그 26.385는 어디서 왔습니까. Chrome 창에 숨은 탭이 넷이라는 수는 누가 정했습니까. 어떤 숫자는 논문에서, 어떤 숫자는 제품 문서와 공개 데이터에서, 어떤 숫자는 우리가 GitHub의 CI runner 위에서 직접 잰 측정에서, 어떤 숫자는 "출처 없음, 우리가 정한 설계값"이라는 꼬리표와 함께 왔습니다. 이 권은 그 네 가지 길이 각각 어떤 규칙으로 운영되는지, 누가 그 규칙을 정했고 왜 그렇게 정했는지를 다룹니다.

이 권의 이야기에는 날짜가 있습니다. 2026-09-13, 데이터셋의 출처를 원문(primary text)과 하나하나 대조한 검증에서 심각한 오류들이 나왔습니다. 대표적으로, 컴파일러 프로세스 수의 근거로 쓰던 "2,430개 프로세스"가 Linux kernel build의 숫자가 아니라 DynamoRio라는 다른 프로젝트의 build 숫자였습니다. 이 발견들(`_dev/archive/2026-09-13-critical-findings.md`, 이하 critical findings memo)이 Phase 9, 곧 데이터셋 재건축의 방아쇠가 되었습니다. Phase 9는 검증 기준을 새로 세우고(2026-09-13), 측정 도구를 고치고, 영역별 연구 조각(research slice) 아홉 개로 모든 값을 다시 찾거나 다시 재었으며, 그 뒤에도 여러 번의 검토와 감사로 틀린 곳을 찾아 고쳤습니다. 이 권은 그 과정을 "숫자 하나가 믿을 수 있게 되는 길"로 따라갑니다.

Phase 9는 2026-10-18에 끝났습니다. 이 권에서 날짜를 붙여 적은 일은 그날의 이력이고, "지금"은 2027-01-01의 tree입니다. 그 사이에 데이터셋은 세 가지를 더 얻었고, 이 권은 그것을 장으로 다루지 않습니다. 프로세스의 이름과 명령줄과 부모와 nice 값은 설치된 Ubuntu 데스크톱을 기록한 것에서 오고(프로세스 표, `docs/data-contracts.md` §4), entry 32개 가운데 17개는 측정에서 기록된 thread를 파일에서 그대로 재생하며(`docs/workload/building-plan.md`), 파일 안의 job은 그 시작을 세우는 참고문헌이 있어야 들어옵니다(`docs/workload/ground-truth-criteria.md`). 아직 정해지지 않은 자리는 "열린 자리"로 표시했습니다.

---

## 목차

1. [1장 · 왜 근거인가: 데스크톱에 대한 주장과 숫자의 책임](#1장--왜-근거인가-데스크톱에-대한-주장과-숫자의-책임)
2. [2장 · 인용 장치: `references.md`, `sources.yaml`, `source` 태그](#2장--인용-장치-referencesmd-sourcesyaml-source-태그)
3. [3장 · 검증 기준: Phase 9의 다섯 결정](#3장--검증-기준-phase-9의-다섯-결정)
4. [4장 · 2026-09-13 검증과 critical findings](#4장--2026-09-13-검증과-critical-findings)
5. [5장 · 검증을 저장하고 도구를 고치다: 9.1과 9.3](#5장--검증을-저장하고-도구를-고치다-91과-93)
6. [6장 · 우리가 직접 잰다: CI runner 위의 측정 캠페인](#6장--우리가-직접-잰다-ci-runner-위의-측정-캠페인)
7. [7장 · 몇 번 재야 충분한가: stability rule과 멈춤 규칙](#7장--몇-번-재야-충분한가-stability-rule과-멈춤-규칙)
8. [8장 · 측정이 측정을 망치지 않았나: 검사와 대조군](#8장--측정이-측정을-망치지-않았나-검사와-대조군)
9. [9장 · 원자료와 기록: release, 기록 문서, 재현](#9장--원자료와-기록-release-기록-문서-재현)
10. [10장 · 측정값 하나를 끝까지: `package-upgrade`의 26.385초](#10장--측정값-하나를-끝까지-package-upgrade의-26385초)
11. [11장 · runner가 볼 수 없는 것](#11장--runner가-볼-수-없는-것)
12. [12장 · 연구 조각을 연구로 읽기: 9.5부터 9.12까지](#12장--연구-조각을-연구로-읽기-95부터-912까지)
13. [13장 · 그 뒤의 검토와 감사](#13장--그-뒤의-검토와-감사)
14. [14장 · 기록이 스스로 밝힌 한계](#14장--기록이-스스로-밝힌-한계)
15. [15장 · 용어 정리](#15장--용어-정리)

---

# 1장 · 왜 근거인가: 데스크톱에 대한 주장과 숫자의 책임

이 장은 "왜 이 연구는 숫자 하나하나의 출처에 이렇게까지 집착하는가"라는 질문에 답합니다. 이 질문이 있는 이유는 간단합니다. 이 연구의 결론은 모두 데이터셋 위에서 나오기 때문에, 데이터셋의 숫자가 흔들리면 결론이 같이 흔들립니다. 먼저 이 데이터셋이 받치는 주장이 무엇인지 보고, 근거 없는 숫자가 실제로 어떤 사고를 냈는지 보고, 마지막으로 숫자가 근거를 얻는 네 가지 길을 한눈에 정리합니다.

## 1.1 이 데이터셋이 받치는 주장

이 연구의 주장은 `docs/research-claims.md`에 이렇게 적혀 있습니다.

> A language model that is shown a desktop's process tree, its command lines and the focus tells which work the user is waiting for, and with that Linux divides the CPU better.

LLM에게 데스크톱의 프로세스 트리와 명령줄과 focus(어느 창이 입력을 받고 있는가)를 보여 주면, 사용자가 무엇을 기다리는지 알아내고, 그것으로 Linux가 CPU를 더 잘 나눈다는 주장입니다. LLM의 답은 프로세스마다의 **nice 값**(보통 프로세스들 사이에서 CPU 몫의 상대적 무게를 정하는 -20부터 19까지의 값)이고, 그 값을 받아 CPU를 나누는 것은 Linux의 **scheduler**(여러 프로그램이 CPU 하나를 나눠 쓸 때 다음에 누가 CPU를 받을지 정하는 운영체제 부품)입니다. 웹 개발자에게 익숙한 비유로 말하면 event loop가 다음에 어떤 callback을 돌릴지 고르는 규칙과 비슷한 자리입니다.

데이터셋은 이 주장에 두 가지를 댑니다.

- **LLM과 규칙이 보는 것.** 프로세스의 이름, 명령줄, 부모, focus, 그리고 채점에 쓰는 job의 라벨입니다. 이것을 받치는 것은 측정의 정밀도가 아니라 설치된 데스크톱의 기록과, job의 시작을 세우는 참고문헌입니다.
- **결과로 재는 것.** 키 입력이 처리되기까지의 기다림, 늦은 cycle의 수, job이 끝나기까지의 시간입니다(`docs/harness/metrics.md`). 이 값들은 프로그램이 한 번 깨어나 CPU를 연속으로 쓰는 덩어리(**burst**)와 깨어남 사이의 간격(**gap**)이 어떻게 생겼는지에 곧바로 달려 있습니다. 그래서 여기서는 측정 캠페인이 하중을 받습니다.

이 권의 대부분은 둘째 것의 이야기입니다. 2026-09-20에 쓴 데이터셋 타당성 검토 memo(`_dev/archive/2026-09-20-dataset-validity-review.md`)가 그 한계를 한마디로 적었습니다. 측정 장치가 보장하는 것은 "precision on one configuration", 곧 하나의 구성 위에서의 정밀도이며, 대표성(representativeness)이 아닙니다. 재현성(reproducibility)과 대표성은 다른 성질이고 다른 문장으로 주장해야 한다고 memo는 권합니다. 이 말은 6장과 11장에서 다시 나옵니다.

> **왜 이렇게 정했나.** 2026-09-20 memo는 "Assessment only; nothing in the repository was changed"라고 스스로를 규정합니다. 즉 결정이 아니라 판정이고, 그때의 주장에 대어 쓴 것입니다. 다만 그 판정 가운데 stability ledger를 공개하라, 파일의 수요를 어떻게 정했는지 밝혀라, 측정 장소가 결과의 범위를 묶는다는 세 권고는 뒤의 기록들에서 형태를 얻었습니다. 13장에서 하나씩 봅니다.

## 1.2 근거 없는 숫자는 연구를 어떻게 약하게 하는가

추상적으로 말하기보다 실제로 있었던 일 두 가지를 보겠습니다.

**첫째, 2,430.** Phase 9 이전의 `build-orchestrator` archetype(빌드 도구 `make`가 컴파일러 자식 프로세스들을 띄우는 모습을 흉내 내는 항목)은 자식 프로세스 기본값으로 2,430을 들고 있었고, 그 근거는 `ocallahan-atc17`, 곧 O'Callahan 등이 USENIX ATC '17에 낸 record-and-replay 논문의 §4.3이었습니다. 저장소의 여러 문서는 이 숫자를 "Linux kernel build의 프로세스 수"라고 적었습니다. 2026-09-13에 원문을 읽어 보니 논문은 이렇게 말합니다.

> "make builds DynamoRio [8] (version 6.1.0) with make -j8 (-j8 omitted when restricting to a single core). This tests potentially-parallel execution of many short-lived processes." (§4.1)

> "Also, make forks and execs 2430 processes, mostly short-lived. (The next most prolific workload is sambatest with 89.)" (§4.3)

인용문 자체는 정확했지만, 그 숫자가 무엇의 숫자인지가 틀렸습니다. kernel build가 아니라 DynamoRio build였습니다. 그리고 이 프로젝트가 같은 일을 직접 잰 kernel build(`meas-ci:cli:3`, linux-6.6 defconfig, `make -j8`, 5회 반복)는 compiler 계열 프로세스를 중앙값 11,883개 만들었습니다(critical findings memo A1). 같은 "빌드"라도 다섯 배 가까이 차이 나는 숫자에 엉뚱한 이름표를 붙이고 있었던 셈입니다.

**둘째, 16.7 ms.** 당시 library에 있던 게임 archetype `game-task-chain`의 `frame_period`(게임 한 frame의 주기)는 16,667 µs였고, 출처 태그는 LAVD 발표(Changwoo Min, Open Source Summit North America 2024)의 슬라이드였습니다. 2026-09-13에 30장의 슬라이드를 텍스트와 그림까지 다 확인해 보니 16.7 ms, frame budget, 60 fps 목표를 말하는 슬라이드는 없었습니다. 60 FPS / 16.5 ms라는 표시는 slide 29의 benchmark screenshot에만, 설명 없이 나옵니다. 유일한 시간 예산은 slide 27의 "targeted latency (e.g., 15 msec)"였는데, 이것은 scheduler의 스케줄링 창이지 frame 주기가 아닙니다(critical findings memo A2). 이 숫자는 모든 게임 파일의 박자와 부하 크기를 정하는 값이었습니다. 이 archetype은 지금 library에 없지만(4.4절), 사례로서는 그대로 쓸모가 있습니다.

두 사례에서 배우는 것은, 출처 태그가 붙어 있다고 근거가 있는 것은 아니라는 점입니다. 태그는 "이 숫자를 저 문서가 말한다"는 주장일 뿐이고, 그 주장 자체도 검증해야 합니다. 이것이 3장에서 볼 Phase 9 결정 1, 검증 기준의 출발점입니다.

이 저장소의 `CLAUDE.md`도 같은 원칙을 규칙으로 적어 두었습니다. "Never write a citation that isn't verified against a primary source — unverified entries are marked, not invented." 원문과 대조하지 않은 인용은 쓰지 않으며, 확인되지 않은 항목은 지어내지 않고 표시만 한다는 뜻입니다.

## 1.3 숫자가 근거를 얻는 네 가지 길

데이터셋의 숫자 하나는 다음 네 길 중 하나로 근거를 얻습니다.

```
                       숫자 하나 (예: 26.385 s, 9.1 s, count: 4)
                                       │
       ┌───────────────┬───────────────┼────────────────┬─────────────────────────┐
       ▼               ▼               ▼                ▼
  scholarly       deployed-system    measurement        label (출처 없음)
  학술 문헌         배포된 소프트웨어의    우리 자신의 측정       design / convention /
  (논문, 학회)       문서·소스·데이터      meas-ci 캠페인       arithmetic
       │               │               │                │
       ▼               ▼               ▼                ▼
  docs/references.md에 항목 + (값을 끌어오면) dataset/sources.yaml에 등록
  값 옆에는 source: "<id>" 또는 "<id>:<locator>"          값 옆에는 label 하나
```

- **scholarly**(학술 문헌): 동료 심사 논문이나 보관된 preprint입니다. 인용 규칙상 경험적, 행동적, 통계적 주장을 받칠 수 있습니다(단, 그 항목의 역할 범위 안에서).
- **deployed-system**(배포된 시스템): 제품 문서, 소스 코드, 공개 데이터처럼 실제로 배포된 소프트웨어의 자료입니다. 원래 규칙은 "존재 주장만" 받칠 수 있다는 것이었고, 9.12 D112가 그 시스템이 문서로 밝힌 자기 설계와 자기 보고 수치까지 넓혔습니다(2.3절). 발표 슬라이드, 학회 초록, 뉴스 기사는 9.12 D113 이후 따로 한 type(talk, conference abstract or news report)이고, 역시 각주 등급이며 그 주장과 숫자는 발표자나 기자의 보고로만 적습니다. 바로 위에서 본 LAVD 발표(`lavd-ossna24`)가 이 type이고, 지금 데이터의 어떤 값도 받치지 않습니다. 그림에서는 deployed-system 칸에 함께 둡니다.
- **measurement**(측정): 이 프로젝트가 GitHub Actions의 runner 위에서 직접 잰 값입니다. 출처 id는 `meas-ci`이고, 어느 캠페인인지를 locator로 붙입니다(`meas-ci:background:2026-10-01`).
- **label**: 어떤 출처도 말하지 않는 값은 출처 태그 없이 무엇인지를 밝히는 꼬리표를 답니다. 지금 lint가 받는 꼬리표는 `design`(우리가 고른 설계값), `convention`(관례), `arithmetic`(다른 값에서 계산한 값) 셋이고, 데이터에 실제로 붙어 있는 것은 `convention` 하나입니다(build의 `-j8`; 2.6절).

이 네 길의 비율이 데이터셋의 성격을 말해 줍니다. 2027-01-01에 tree를 세어 보면 `archetypes.yaml` 안에서 `source`를 단 객체는 552개이고, 그 가운데 547개(99.1 %)가 `meas-ci`, 나머지 5개가 `swell-icmi14`(재생하는 키 입력의 출처)입니다(python으로 `source` 키를 가진 dict를 모두 센 결과입니다). 다른 id는 없습니다. 이 library의 거의 모든 숫자가 문헌이 아니라 우리 자신의 측정에서 왔다는 뜻입니다. Phase 9 이전에는 반대였습니다. 그 이유가 3장과 12장의 이야기입니다.

## 1.4 이 권의 길잡이

- 2장은 인용 장치 자체를 봅니다: 두 장부(`docs/references.md`와 `dataset/sources.yaml`), 태그 문법, 꼬리표, 그리고 그것을 지키는 lint.
- 3장은 Phase 9의 다섯 결정, 곧 무엇이 "검증되었다"는 말인지를 정한 규칙을 봅니다.
- 4장과 5장은 그 규칙을 낳은 2026-09-13 검증과, 검증 기록을 저장하고 측정 도구를 고친 9.1과 9.3을 봅니다.
- 6장부터 10장은 우리 자신의 측정, `meas-ci` 캠페인을 처음부터 끝까지 봅니다. 10장에서는 측정값 하나를 job에서 `archetypes.yaml`의 태그까지 손으로 따라갑니다.
- 11장은 runner가 볼 수 없는 것, 12장은 연구 조각들이 각자 어떻게 찾고 무엇을 들고 인지오에게 왔는지를 봅니다.
- 13장은 그 뒤의 검토와 감사를 보고, 14장은 기록이 스스로 밝힌 한계를 한곳에 모읍니다.

---

# 2장 · 인용 장치: `references.md`, `sources.yaml`, `source` 태그

이 장은 "숫자 옆에 붙은 `source: "meas-ci:background:2026-10-01"` 같은 글자는 정확히 무엇이고, 어디로 연결되며, 누가 그것을 지키는가"라는 질문에 답합니다. 이 질문이 있는 이유는, 1장에서 본 것처럼 태그가 붙어 있다는 사실과 근거가 있다는 사실은 다르기 때문입니다. 태그가 무엇을 약속하는지 정확히 알아야 그 약속이 지켜졌는지 검사할 수 있습니다.

## 2.1 두 장부: 사람이 읽는 장부와 기계가 읽는 장부

인용 정보는 두 파일에 나뉘어 있습니다.

| 파일 | 누가 읽나 | 무엇을 갖나 |
|---|---|---|
| `docs/references.md` | 사람(그리고 논문의 bibliography) | 인용 문자열(`cite`), 역할(`role`), 상태(`status`), URL, 접근 날짜, 고정한 버전. 프로젝트 전체의 출처 id 하나하나에 한 항목. |
| `dataset/sources.yaml` | 기계(데이터셋 linter) | 데이터셋이 값이나 구조를 끌어오는 출처만. 항목마다 `type`, 선택적 `locator_pattern`, `notes`. |

`references.md`의 첫 문단은 이 관계를 이렇게 적습니다. 이 파일이 "every citation string and every citation-constituent field (`url`, `accessed`, `pinned_version`)"를 소유하고, yaml registry는 "machine/derivation fields only"를 가지며 "must be a subset of this index"라고. 즉 `sources.yaml`의 모든 id는 `references.md`에 항목이 있어야 하고(이것을 **subset lint**라 부릅니다), 반대로 `references.md`에만 있고 `sources.yaml`에 없는 항목은 "paper-only references", 곧 논문 본문에서만 인용하고 데이터셋 값에는 쓰지 않는 출처입니다.

웹 개발의 비유를 들자면, `references.md`는 사람이 읽는 의존성 설명서이고 `sources.yaml`은 빌드가 실제로 해석(resolve)하는 의존성 목록입니다. 빌드는 목록에 없는 패키지를 import하면 실패하고, 목록의 패키지가 설명서에 없어도 실패합니다.

tree를 세어 보면 다음과 같습니다(2027-01-01, `grep -c '^### '`와 python으로 센 값).

- `docs/references.md`: `### ` 제목 238개. 섹션별로 scholarly 41개, deployed-system 154개, talk·학회 초록·뉴스 6개, measurement 3개(`meas-ci`, `meas-local`, `meas-pending`), "Related work only (never in the yaml registry)" 34개입니다.
- `dataset/sources.yaml`: 35개 id. `type`별로 scholarly 9개, deployed-system 23개, talk·학회 초록·뉴스 1개(`lavd-ossna24`), measurement 2개.

> **왜 이렇게 정했나.** 두 장부의 분업은 2026-08-26의 workload 생성 grill 결정 D5("Citation ownership flipped", `_dev/archive/2026-08-26-workload-generation-grill.md`)이며 Phase 1 spec decision 1로 이어졌습니다. 기록된 이유는 "`cite` was unlintable presentation — dropped from the yaml"입니다. 인용 문자열은 사람용 표현이라 기계가 검사할 수 없으니 yaml에서 빼고, 기계가 검사할 수 있는 필드만 yaml에 남겼다는 뜻입니다. 같은 날 D4는 "notes split"을 정했습니다. registry의 `notes`는 출처가 무엇을 성립시키는지와 그 범위의 한계만 적고, 우리가 그 위에 얹은 모델링은 archetype 쪽 `modeling_notes`에 적는다는 규칙입니다. 그 결과 `sources.yaml` 머리말에는 "A source tag justifies values and described structure, never field names"라는 문장이 있습니다. 출처는 값과 구조를 정당화할 뿐, 우리가 지은 필드 이름까지 정당화하지는 않습니다.

`dhakal-chi18` 항목은 한때 `references.md`에 두 번 있었고 역할 문장이 서로 달랐습니다("stimulus of the 9.5 campaign's stimulus-sensitivity check only"와 "Role C, typing study … Paper-only after Phase 9"). 2026-10-10 감사가 이 중복을 지적했고, 9.15의 `references.md` 정리(2026-10-16)가 둘을 한 항목으로 합쳤습니다. 지금 그 항목은 데이터(136M Keystrokes 데이터셋)를 cite에 함께 싣고, 역할 줄은 "the alternative stream of the 9.5 campaign's stimulus-sensitivity check only (follow-ups spec decision 11) … It grounds no archetype value"라고 적습니다(8.3절).

## 2.2 id를 만드는 규칙

`references.md`의 "Id-minting rule"은 id 하나가 무엇의 이름인지를 정합니다. 핵심 문장은 "Entry unit: one citable artifact — the thing that gets exactly one citation, one URL, one accessed date"입니다. 인용 한 번, URL 하나, 접근 날짜 하나가 붙는 단위 하나가 항목 하나입니다. 그래서 논문과 슬라이드와 저장소를 가진 프로젝트는 항목을 여러 개 갖습니다.

`type`에 따라 id 모양이 정해집니다.

- **scholarly** → `<label>-<venue><yy>`. label은 제1저자의 성(surname), 또는 모두가 시스템 이름으로 아는 경우 그 이름입니다(`cpsmark-tbench23`, `ghost-sosp21`). arXiv에만 있는 글은 venue 자리에 `arxiv`를 씁니다(`focal-arxiv26`). arXiv 번호 자체를 id로 쓰는 것은 금지입니다. 번호는 인용 문자열 안에 둡니다.
- **deployed-system** → 프로젝트 이름, 연도 없음. 최신성은 `pinned_version`이 담습니다(`interbench`, `rt-app`, `steam-downloads`).
- **talk, conference abstract or news report**(발표, 학회 초록, 뉴스 기사) → `<label>-<venue><yy>`. label은 발표자나 글쓴이의 성, 또는 시스템 이름입니다(`lavd-ossna24`, `corbet-lwn24`). 그 주장은 발표자나 기자의 것으로 적고, 그것이 담은 숫자는 날짜와 함께 그 보고로만 적습니다.
- **measurement** → `meas-ci`, 그리고 어느 캠페인인지를 locator로 붙입니다: `meas-ci:<workflow>:<campaign>`. campaign은 그 캠페인 첫 batch를 띄운 날짜(`YYYY-MM-DD`)이고, 같은 workflow로 같은 날 두 번째 캠페인을 띄우면 글자를 붙입니다(`YYYY-MM-DDb`). 한 캠페인은 여러 run에 걸칠 수 있고, 각 반복의 run id는 pooled record에 남으며, 원자료는 release 하나입니다(2026-09-18부터 2026-09-20까지의 9.5 캠페인들은 release를 나눠 쓰고, 그 가운데 하나는 release 둘에 걸칩니다; 데이터가 인용하는 캠페인마다 그 release는 `dataset/meas-releases.yaml`이 적습니다, 9.1절). run 번호 하나로 된 태그(`meas-ci:<workflow>:<run>`)는 이 형식 이전의, run 하나짜리 캠페인을 가리킵니다. 이름이 붙은 개인 기계에서의 측정은 `meas-local`이고, locator는 `meas-local:<machine>-<subject>:<date>`입니다. 그 원자료는 기계의 hostname을 지운 release 하나이고, 숫자마다 기계의 사양과 반복 사이의 퍼짐을 함께 적습니다.

규칙 끝에는 "Contributor recipe"가 있습니다. (1) 이 규칙을 읽고 id를 만든다, (2) `references.md`에 항목을 넣는다, (3) 데이터셋이 그 출처에서 값이나 구조를 끌어올 때만 `dataset/sources.yaml`에 넣는다. 이 저장소의 `CLAUDE.md` "Citations" 항목도 같은 순서를 적어 두었습니다.

> **왜 이렇게 정했나.** id 규칙은 2026-08-26 grill D1(Phase 1 decision 2)입니다. 기록은 단위와 형식을 정하고, arXiv 번호에 대해서는 "(they live in the citation fields)"라고 그 번호가 있을 자리만 적습니다. 금지의 이유는 따로 적혀 있지 않습니다. 기록된 이유는 없습니다. `meas-ci`의 locator가 run 번호에서 캠페인 날짜로 바뀐 것은 9.5 D27(2026-09-18)이며, 이유는 이렇게 기록되어 있습니다. 9.5 D26과 9.6 D11 이후 캠페인 하나는 "first batch, repeats added one at a time, retries after the machine gate"로 여러 run에 걸치므로, run 번호 하나로는 캠페인을 가리킬 수 없다는 것입니다.

위의 talk type과 `meas-local` 형식은 2026-10-09에 9.12(관련 연구 서술 조각)가 인지오의 결정으로 더했습니다. 9.12 D110은 노트북 측정을 위한 `meas-local:<machine>-<subject>:<date>` 형식을(그 첫 항목 `meas-local:m1pro-llm:2026-10-08`), 9.12 D113은 발표·학회 초록·뉴스 기사를 위한 type을 만들었고(기록은 이것을 "a fifth type"이라 부릅니다), D113은 `lavd-ossna24`와 `corbet-lwn24`를 이 type으로 옮겼습니다. 두 결정은 9.15의 `references.md` 정리(2026-10-16)에서 규칙 문단에 반영되었고, 그때 scholarly의 예도 `lavd-ossna24`에서 `ghost-sosp21`로 바뀌었습니다. 기계가 읽는 `dataset/sources.yaml`은 2026-10-17에 따라왔습니다(9.15, 인지오의 답에 따라). `lavd-ossna24`의 `type`은 `references.md`의 type 이름 그대로 "talk, conference abstract or news report"이고, 머리말의 규칙은 `type` 값으로 id 규칙의 type들(scholarly, deployed-system, talk, conference abstract or news report, measurement)을 적고, 각 type의 등급은 등급 규칙(2.3절)의 문장을 줄여 옮깁니다. 각주에 함께 적는 URL, accessed date, pinned version과 괄호 속 예는 빠졌습니다. 등급 규칙에는 measurement의 등급이 없어서 머리말도 적지 않습니다. 그 전의 머리말은 type 셋(scholarly, deployed-system, measurement)과 deployed-system의 "existence claims only"를 적었습니다. linter는 `type` 값을 검사하지 않고, `sources.yaml`은 어느 manifest의 입력도 아니어서 이 변경으로 다시 bless한 manifest는 없습니다.

## 2.3 인용 등급 규칙과 상태 표시

id 규칙 바로 아래에 "Citation-tier rule"이 있습니다.

- **scholarly** → 번호 붙은 참고문헌. "May support empirical, behavioral, and statistical claims within its stated role."
- **deployed-system** → URL, 접근 날짜, 고정 버전을 단 각주. "Supports existence claims ("this scenario/setting/category exists in shipped software"); the system's own documented design or behaviour, stated as that source's at its pinned version or accessed date ("the kernel's documentation states …"); and a figure the source publishes, stated as its report with the date read, the window and how it is computed. Never a behavioural or statistical claim stated as the paper's own or as a population's."
- **talk, conference abstract or news report** → URL과 접근 날짜를 단 각주. "Its claims are stated as the speaker's or reporter's, never as the paper's own; a number it carries is stated only as its report, with its date."
- 항목의 `role:` 줄이 그 항목이 받칠 수 있는 주장을 말하며, 역할 밖으로 인용하지 않습니다.

**존재 주장(existence claim)**이란 "배포된 소프트웨어에 이런 시나리오, 설정, 범주가 있다"는 주장입니다. 예를 들어 `kdenlive`(Ubuntu 24.04가 싣는 Kdenlive 23.08.5)는 "Kdenlive의 render 대화상자는 `kdenlive_render`를 띄워 내보낸다"를 받칠 수 있지만, "사용자들이 영상을 이렇게 내보낸다"는 받칠 수 없습니다.

상태 표시(status legend)는 세 가지입니다. `verified`(원문과 대조해 좌표를 확인함, 날짜 포함), `to-pin`(식별은 확실하나 정확한 URL이나 버전을 제출 전에 고정해야 함), `provisional`(식별이 불완전함 — 해결 전에는 인용하지 말 것). tree를 세어 보면(2027-01-01) `status:` 줄은 `verified`로 시작하는 것이 235개(그 가운데 `verified-in-vetting` 4개), "in use" 2개(`meas-ci`, `meas-local`), `sentinel` 1개(`meas-pending`)이고, `to-pin`이나 `provisional`로 시작하는 줄은 없습니다.

deployed-system 등급의 넓힘은 9.12 D112(2026-10-09, 인지오의 결정)입니다. 존재 주장 외에 (i) 그 시스템이 문서로 밝힌 자기 설계나 동작을 그 버전의 것으로 밝혀 적는 것, (ii) 그 출처가 자기 보고로 발표한 수치를 날짜·창·계산법과 함께 그 출처의 보고로 적는 것을 허용합니다. 단 행동이나 통계에 대한 주장을 논문 자신의 것이나 모집단의 것으로 적는 일은 여전히 안 됩니다. 이유로 기록된 것은, 9.12의 여러 결정이 이미 deployed-system 출처로 존재 이상의 문장(sched_ext의 무결성, scx_lavd의 메커니즘, Linux에서 class를 누가 정하는지 등)을 받치고 있었다는 사실입니다. 9.15의 `references.md` 정리(2026-10-16)가 위의 규칙 문단과 해당 항목들의 역할 줄을 이 결정에 맞췄습니다.

## 2.4 `sources.yaml`의 35개 id

`sources.yaml`의 35개 id를 지금 데이터가 쓰는 방식으로 묶으면 셋입니다(2027-01-01). 값의 태그는 세 파일에 있습니다. `archetypes.yaml`의 `source`, `lists.yaml`의 `bind_source`(job이 묶는 값), `shapes.yaml`의 `count_source`와 `rate_source`(탭 수와 동작의 빈도)입니다. 마지막 열은 YAML로 읽어 센 횟수입니다.

**값을 받치는 id 여덟.**

| id | type | `locator_pattern` | 무엇을 받치나 | 태그 횟수 |
|---|---|---|---|---|
| `meas-ci` | measurement | `^[a-z0-9_-]+:(\d+\|\d{4}-\d{2}-\d{2}[a-z]?)$` | library의 값, job의 CPU 총량과 개수, 숨은 renderer의 수 | 547 (library), 25 (lists), 1 (shapes) |
| `swell-icmi14` | scholarly | `^(word\|outlook\|ie)-c[0-9]+$` | 타이핑 entry 다섯의 키 입력 흐름, Chrome의 page load 빈도 | 5 (library), 1 (shapes) |
| `pytorch-examples` | deployed-system | — | 학습 job이 무엇인가 | 2 (lists) |
| `kdenlive` | deployed-system | — | 내보내기 job이 무엇인가 | 1 (lists) |
| `glam` | deployed-system | — | 브라우저 창의 탭 다섯 개(Firefox client마다의 최댓값의 중앙값 4.67을 이 프로젝트가 반올림) | 1 (shapes) |
| `karagiannis-www09`, `mark-chi16` | scholarly | — | Thunderbird의 메일 보내기 빈도(두 연구를 이은 추정) | 1, 1 (shapes) |
| `lafreniere-uwtr09` | scholarly | — | GIMP의 unsharp mask 빈도(상한을 값으로 씀) | 1 (shapes) |

`shapes.yaml`의 `stay: 9.1s`(job을 시작한 창에 focus가 머무는 시간)도 `swell-icmi14`에서 왔지만, 태그 칸이 아니라 주석이 그것을 적습니다.

**job의 시작을 세우는 id 열둘.** `gnu-make`, `linux-admin-readme`, `7zip`, `handbrake`, `kdenlive-manual`, `apt`, `dkms`, `unattended-upgrades`, `deja-dup`, `tracker-miners`, `snapd`, `snap-docs`. 모두 deployed-system이고 `locator_pattern`이 없습니다. 이 id들은 숫자를 받치지 않습니다. `lists.yaml`의 `references`에 들어가, job이 그렇게 시작된다는 사실(명령의 설명서, 단추의 문서, timer의 unit 파일)을 받칩니다. `pytorch-examples`와 `kdenlive`도 `references`에 함께 나옵니다. `apt`, `unattended-upgrades`, `deja-dup`은 `shapes.yaml`의 `apart`에도 나와, 두 job이 동시에 돌지 못하게 막는 장치(예: dpkg의 잠금)를 받칩니다. 라벨이 시작에서 어떻게 따라 나오는지는 `docs/workload/ground-truth-criteria.md`가 정합니다.

**지금 데이터의 태그도 시작의 근거도 아닌 id 열다섯.** `lavd-ossna24`, `ocallahan-atc17`, `coetzee-arxiv12`, `cpsmark-tbench23`, `pcmark10`, `sysmark30`, `steam-downloads`, `steamos-refresh`, `gonzalez-chi04`, `linux-sched-h`, `feral-gamemode`, `tuned`, `systemd-oomd`, `kalibera-ismm13`, 그리고 sentinel `meas-pending`입니다. 이 가운데 `ocallahan-atc17`과 `coetzee-arxiv12`는 `compiler-child`의 `modeling_notes`에 이름으로 나오고, PCMark 10과 CpsMark+는 archetype의 scope와 notes 문장 안에서 측정 입력의 근거로 나오며, `linux-sched-h`는 이름 길이 한도(15자)의 근거로 `linter.py`의 주석에 있습니다. 문장 속 언급은 태그가 아니므로 위의 세기에 들어가지 않습니다.

이 상태가 된 경위는 이렇습니다. Phase 9 이전의 library는 interbench, LAVD, 작업 전환 연구 같은 문헌에서 값을 끌어왔습니다. Phase 9의 연구 조각들이 archetype을 하나씩 측정 기반으로 바꾸면서(12장), 그 문헌들은 값을 받치는 자리에서 물러나 존재 주장이나 논문 본문의 맥락으로만 남았습니다. 2026-10-10 감사가 "`dataset/sources.yaml`: 18 of 23 ids ground nothing"이라고 적었고, 9.15가 2026-10-16에 아무 데이터 파일도 인용하지 않는 열한 개를 뺐습니다. 그 뒤로 늘어난 것은 대부분 파일의 내용을 받치는 출처입니다. job의 시작을 세우는 열둘이 2026-12-20과 2026-12-27에, 동작의 빈도를 주는 셋이 2026-12-28에 들어왔습니다.

`ocallahan-atc17`의 두 문장은 2026-09-13 검증(4장)이 틀렸다고 밝힌 자리였습니다. 지금 `sources.yaml`의 notes는 "The workload is a `make -j8` build of DynamoRio 6.1.0 (sec-4.1), not a Linux kernel build. Grounds only that a parallel `make` build forks and execs many processes, mostly short-lived"라고 적고, `references.md`의 같은 항목 role 줄도 "of a `make -j8` build of DynamoRio 6.1.0 (§4.1), not a kernel build"라고 적습니다. 이 id에서 온 값은 데이터셋에 없으므로 이 잘못은 compile 결과와 상관이 없습니다. 2027-01-01에는 같은 논문의 기계가 role 줄에 더해졌습니다. 물리 코어 넷, hardware thread 여덟의 노트북에서 `make -j8`로 지었다는 것이고, build의 job 상한 8이 기대는 관례의 공개된 예 하나로 씁니다. 논문은 왜 8인지도, 사용자가 몇을 쓰는지도 말하지 않으므로 그 값의 꼬리표는 여전히 `convention`입니다(`docs/workload/archetype-plan.md`).

## 2.5 태그의 문법: `<id>`와 `<id>:<locator>`

값 옆의 태그는 두 모양 중 하나입니다. `<id>` 또는 `<id>:<locator>`. **locator**는 출처 안의 위치입니다. 논문이면 절(`sec-4.3`)이나 표(`table-4`), 슬라이드면 장 번호(`s13`), 데이터셋이면 그 안의 파일(`word-c1`), 측정이면 workflow와 캠페인(`background:2026-10-01`)입니다.

registry 항목에 `locator_pattern`이 있으면 linter는 locator가 그 정규식에 맞는지 검사하고, 없으면 locator를 붙이는 것 자체가 오류입니다. 몇 가지 예를 보겠습니다.

- `source: "swell-icmi14:word-c1"` — SWELL-KW 데이터셋의 Word, 조건 c1 기록. 패턴 `^(word|outlook|ie)-c[0-9]+$`에 맞습니다.
- `count_source: [glam, "meas-ci:desktop:2026-10-04"]` — 태그 둘의 목록. `glam`은 locator 없는 bare id이고, 이 항목에는 패턴이 없으므로 locator를 붙이면 오류입니다.
- `source: "meas-ci:interactive:2026-09-18"` — workflow `interactive`, 2026-09-18에 첫 batch를 띄운 캠페인.

> **코드로.** 태그 검사는 `dataset/tools/wlc/linter.py`의 `_check_tag`가 합니다. 태그를 정규식 `([a-z0-9-]+)(?::(.+))?`로 id와 locator로 가르고, id가 registry에 없으면 "source id … not in registry", locator가 있는데 패턴이 없으면 "has a locator but … declares no pattern", 패턴에 맞지 않으면 "locator … violates … pattern"을 돌려줍니다. `meas-ci`의 패턴 `^[a-z0-9_-]+:(\d+|\d{4}-\d{2}-\d{2}[a-z]?)$`는 run 번호 형식(옛 `cli:3`)과 날짜 형식(`background:2026-10-02b`)을 둘 다 받습니다.

## 2.6 꼬리표: 출처가 말하지 않는 값

Phase 9 결정 1(3장)은 "A value no source states carries no source tag and is labelled for what it is: convention, arithmetic, placeholder, or design"이라고 정했습니다. 출처가 없는 값은 태그를 달지 않고, 무엇인지를 꼬리표로 밝힌다는 뜻입니다. 네 꼬리표의 뜻은 이렇습니다.

- **design**: 실험을 위해 우리가 고른 값. 예: 첫 job이 시작하기 전의 60 s(`shapes.yaml`의 `lead_in`), job이 없는 파일의 길이 600 s(`alone`).
- **convention**: 분야의 관례를 따른 값. 예: build의 `-j8`(`lists.yaml`의 `parallelism_cap`). hardware thread 여덟 개짜리 데스크톱에 적용한 `nproc` 규칙입니다(9.6 D4). 같은 짝을 보이는 공개된 예로 `ocallahan-atc17`이 있습니다(2.4절).
- **arithmetic**: 다른 값에서 계산한 값.
- **placeholder**: 측정을 기다리며 임시로 넣은 값. 지금의 규칙에는 이 꼬리표가 없습니다. 측정을 기다리는 값은 `meas-pending` 태그를 달고, `make lint`의 freeze가 그것을 거부하므로 데이터셋에 들어가지 않습니다(아래 "왜 이렇게 정했나"와 2.7절).

이 꼬리표가 어디에 붙을 수 있는지는 층마다 다릅니다.

1. **library(`archetypes.yaml`)**: 모든 숫자 파라미터는 반드시 registry 태그를 가져야 합니다. `lint_repo`의 `_check_param`은 태그가 없으면 "numeric param without source tag"를 냅니다. 따라서 library 안에는 꼬리표 자리가 없고, "이 값의 해석은 우리 것"이라는 말은 `modeling_notes`의 문장으로 들어갑니다. 예를 들어 `code-editor`의 키 입력 흐름은 `swell-icmi14:word-c1`을 달고, notes에 "Word streams drive this editor as the nearest recording: no code-editing keystroke dataset with timestamps exists"라고 적혀 있습니다. 키 입력의 시각은 출처가 말하고, Word의 기록으로 코드 편집기를 구동한 선택은 우리 것입니다.
2. **파일이 묶는 값(`lists.yaml`, `shapes.yaml`)**: job의 `bind_source`는 `bind`의 키를 그대로 따라가고, 응용의 `count_source`는 그 개수를 따라갑니다. 항목 하나는 태그 하나, 태그 목록, 또는 꼬리표 하나입니다. lint가 받는 꼬리표는 `BOUND_LABELS = ("design", "convention", "arithmetic")` 셋이고, 꼬리표는 혼자 서야 합니다(목록 안에 꼬리표를 섞으면 오류). 지금 쓰이는 꼬리표는 `convention` 하나뿐이며, `-j8`에 다섯 번 나옵니다. 규칙의 설계값(`lead_in`, `alone`)은 이 칸이 아니라 `shapes.yaml`의 주석이 "design"이라고 적습니다.

> **왜 이렇게 정했나.** 파일이 묶는 값에 출처나 꼬리표를 다는 규칙은 9.10 D32(2026-10-01)입니다. 기록된 이유는 provenance 주장이 library만 덮고 있었고 timeline이 묶는 값에는 출처 칸이 없었다는 것(critical findings memo B7)입니다. 9.10은 내용을 정하고 필드와 lint는 9.13에 넘겼는데, 9.13의 spec이 그것을 받지 않아(넘긴 일이 빠진 것) 2026-10-10 감사가 "Timeline bound values carry no source field"(감사의 A2)를 발견할 때까지 만들어지지 않았고, 9.18(2026-10-11)이 필드와 lint를 실제로 넣었습니다. 파일을 규칙이 짓게 된 뒤로 그 칸은 timeline이 아니라 `lists.yaml`과 `shapes.yaml`에 있습니다. 꼬리표 목록이 셋인 것은 9.10 D32가 "a label (design, convention, arithmetic)"이라고 셋만 적었기 때문이고 `linter.py`의 주석도 그 결정을 가리킵니다. Phase 9 결정 1의 넷째 꼬리표 placeholder에 대해서는 인지오가 2026-10-16에 정했습니다(9.15 작업 목록 W-0750). 측정을 기다리는 값은 `meas-pending`을 달고, freeze가 그것을 거부하며, placeholder 꼬리표는 두지 않습니다. 이를 위해 freeze 검사는 library의 파라미터뿐 아니라 파일이 묶는 값에도 걸립니다(`lint_bound_sources(…, freeze=True)`).

## 2.7 linter가 지키는 것, 지키지 못하는 것

`make -C dataset lint`는 `dataset/tools/lint.py --freeze`를 부르고, 그것은 네 가지 검사를 돌립니다.

| 검사 | 함수 | 무엇을 보나 |
|---|---|---|
| repo lint | `lint_repo` (`wlc/linter.py`) | `sources.yaml`의 모든 id가 `references.md`의 `### \`id\`` 제목으로 있는가(subset lint); 모든 archetype이 필수 필드 8개(`category_source`, `pattern`, `params`, `lifetime`, `binding_params`, `scalable`, `validation_stats`, `modeling_notes`)를 갖는가; `declared_class`를 단 entry가 없는가(프로세스의 nice 값과 policy는 프로세스 표의 것); 모든 파라미터가 태그를 갖고 그 태그가 registry와 locator 패턴을 통과하는가; quantile 표가 열 개의 단조 증가 값과 min/max/구간 평균을 일관되게 갖는가 |
| bound-source lint | `lint_bound_sources` | `lists.yaml`의 각 job의 `bind_source`가 `bind` 키를, `shapes.yaml`의 `count_source`가 개수를 빠짐없이, 넘치지 않게 덮는가; 각 항목이 태그, 태그 목록, 또는 꼬리표 하나인가 |
| 규칙의 검사 | `lint.py`의 `run` | `shapes.yaml`에서 함께 둘 수 없는 job 쌍의 `references`가 `references.md`에 있는가; 동작의 `rate_source`가 registry에 있는가; 규칙이 목록에서 상황들을 지어 낼 수 있는가(`Composer(…).situations()`) |
| release-map lint | `lint_releases` (`wlc/linter.py`) | `archetypes.yaml`, `lists.yaml`, `shapes.yaml`이 담은 `meas-ci:<workflow>:<campaign>` 태그마다 `dataset/meas-releases.yaml`에 그 캠페인의 release가 있는가; 항목마다 release 태그, GitHub release 주소, asset마다 이름과 SHA-256이 있는가 |

`meas-pending`, 곧 측정을 기다리는 임시값 표시는 "schema freeze" 이후에는 거부됩니다. `make lint`가 `lint.py --freeze`를 돌리므로(9.23 D13, 2026-10-15) lint 자체가 이것을 거부하고("meas-pending after freeze"), library의 파라미터뿐 아니라 파일이 묶는 값에 달린 `meas-pending`도 거부합니다. `dataset/tools/tests/test_lint.py`도 `freeze=True`로 돌립니다. `dataset/README.md`의 "No `meas-pending`"이라는 규칙이 이렇게 지켜집니다.

linter가 지키지 못하는 것도 분명히 알아야 합니다. linter는 **형식**을 검사합니다. 태그가 registry에 있는지, locator가 패턴에 맞는지, 칸이 비지 않았는지. 그러나 그 태그가 **올바른 근거인지**는 검사하지 못합니다. 9.18이 이 lint를 만들며 9.16의 감사에 넘긴 말이 그대로입니다. "the lint checks form, not that each tag is the right ground". 그래서 "이 태그가 정말 이 값을 말하는가"는 사람이 원문을 읽는 검증, 곧 3장과 4장의 일입니다. 1장의 2,430 사례도 형식으로는 완벽한 태그였습니다.

## 2.8 한 값의 출처를 손으로 따라가기

`dataset/lists.yaml`을 열어 보면 터미널에서 친 PyTorch 학습 job이 이렇게 적혀 있습니다(몇 줄만 옮깁니다).

```yaml
  - id: train-terminal
    program: python
    library: [cpu-batch]
    bind_program: python3
    measurement: "meas-ci:background:2026-10-03, meas-ci:background:2026-11-20"
    bind: {total_work: 1389.885s, program: python3}
    bind_source: {total_work: "meas-ci:background:2026-10-03", program: [pytorch-examples, "meas-ci:background:2026-10-03"]}
    references: [pytorch-examples]
```

손으로 따라가면 다음과 같습니다.

1. `total_work: 1389.885s`는 이 학습 작업이 쓰는 CPU 시간 총량입니다. 출처는 `meas-ci:background:2026-10-03`입니다. 편집기의 터미널에서 친 같은 학습(`train-editor`)도 같은 값을 묶습니다.
2. `sources.yaml`에서 `meas-ci`를 찾으면 type `measurement`, locator 패턴, 그리고 notes가 있습니다. notes는 "A measured value is this software on this machine: a GitHub-hosted ubuntu-24.04 runner, pinned to one CPU of the AMD EPYC 7763 only (machine gate) … never desktop truth"라고 이 출처가 무엇을 성립시키고 무엇을 성립시키지 않는지 적습니다.
3. `references.md`의 `meas-ci` 항목은 role을 "a measured value is this software on this machine — a GitHub-hosted ubuntu-24.04 runner, pinned to one CPU of the AMD EPYC 7763 only (the machine gate), its runner spec written into the archetype's scope — never desktop truth"로 시작하고, status 줄에서 캠페인을 어떻게 돌리고 언제 멈추는지는 `_dev/research/jioh/measurement-campaign-workflow.md`라고 가리킵니다.
4. locator `background:2026-10-03`은 workflow `meas-background.yml`로 2026-10-03에 띄운 캠페인입니다. `_dev/research/jioh/measurement-campaign-record.md`의 "9.10 — `cpu-batch`'s `python3`, PyTorch's basic MNIST example" 절에 이 캠페인의 반복 횟수, 값, 반폭이 있습니다. CPU 총량은 6회 반복의 평균 1,389.885 s, 95 % 반폭 ±4.04 %입니다(반복별 1,293.8–1,455.8 s).
5. 원자료는 GitHub release `meas-ci-background-2026-10-03`에 있습니다. `dataset/meas-releases.yaml`이 이 캠페인 태그를 그 release의 주소와 asset마다의 SHA-256에 잇습니다(9.1절).
6. `program: python3`에는 태그가 두 개 붙어 있습니다. `pytorch-examples`는 "무엇을 돌렸는가"(PyTorch examples 저장소의 Basic MNIST Example, 커밋 `acc295dc…`)의 존재 근거이고, `meas-ci:background:2026-10-03`은 그 프로그램을 잰 캠페인입니다. `references.md`의 `pytorch-examples` 역할 줄은 "Identifies the measurement's job; existence only, no claim that desktop users train MNIST or how often anyone trains"라고 범위를 못박습니다.
7. `references: [pytorch-examples]`는 숫자가 아니라 시작의 근거입니다. README가 적은 명령 `python main.py`를 사용자가 친다는 시작을 세우고, 라벨 "기다리는 작업"은 그 시작에서 따라 나옵니다.

이렇게 하나의 숫자는 job 목록 → registry → 인용 항목 → 캠페인 기록 → 원자료까지 끊기지 않고 이어져야 합니다. 10장에서는 같은 길을 반대 방향, 곧 측정 job에서 출발해 따라갑니다.

## 2.9 `grounding-sources.md`: 어떤 출처가 어떤 주장을 받칠 수 있나

`docs/workload/grounding-sources.md`는 출처를 **역할(role)** A–D로 나눕니다. 역할이란 "이 출처는 어떤 종류의 근거를 제공하는가"입니다. A, B, C는 `references.md`의 role 줄이 쓰는 글자이고, 넷째 D는 거기서 measurement라는 type입니다. 지금의 데이터에 대면 네 역할은 이렇습니다.

| 역할 | 무엇의 근거인가 | 지금 데이터에서 하는 일 |
|---|---|---|
| A | 존재: 프로그램, 명령, run을 시작하는 장치, 쓰임의 종류가 있다는 것. 얼마나 흔한지는 말하지 않음 | job의 시작을 세우는 출처들(2.4절). PCMark 10과 CpsMark+는 측정한 동작의 종류와 설정을 고른 근거로 scope에 나옴. 프로세스의 이름과 부모는 우리가 설치된 시스템을 기록한 것 |
| B | 프로그램이 하는 일의 구조와 그것을 적는 형식: 그 일을 관찰한 논문(병렬 build가 짧게 사는 프로세스를 많이 띄운다는 `ocallahan-atc17`), 그 형식을 먼저 쓴 도구(`rt-app`) | 값을 받치지 않음. library의 값은 모두 측정(D) |
| C | 사람의 행동: 입력의 시각, focus가 머무는 시간, 동작을 되풀이하는 빈도 | 재생하는 키 입력(`swell-icmi14`), focus가 머무는 9.1 s(`swell-icmi14`), 세 동작의 빈도(`swell-icmi14`, `karagiannis-www09`와 `mark-chi16`, `lafreniere-uwtr09`), 탭의 수(`glam`) |
| D | 우리 자신의 측정, "this software on this machine" | archetype 32개의 모든 CPU 값(`meas-ci`) |

네 역할 밖의 출처는 없고, 출처가 없는 값은 꼬리표나 주석으로 design이나 convention이라고 적습니다(2.6절). 두 출처를 이어 계산한 값(Thunderbird의 보내기 빈도)은 어느 쪽의 것도 아니므로 추정이라고 적습니다.

이 분류와 함께 기억할 것이 둘 있습니다.

- **부정적 결과(the negative result).** "No public trace was found that gives a desktop's process tree with names over time." 이름이 붙은 데스크톱 process tree를 시간에 따라 담은 공개 trace를 찾지 못했다는 발견을 결과로 진술하고, 가장 가까운 자료마다 무엇이 빠졌는지를 적습니다. 이 문장은 9.10 D35가 좁힌 것입니다. BEHACOM은 자연스러운 사용에서 분 단위로 전경 실행 파일 이름을 공개하고, DARPA OpTC는 Windows 10 기업 endpoint의 process 생성 사건을 담기 때문입니다.
- **"얼마나 자주"는 존재 주장이 아니다.** "얼마나 자주, 얼마나 많이, 사용자가 어떻게"를 말하는 문장은 사람을 관찰한 scholarly 출처나, 벤더가 자기 사용자에 대해 낸 수치를 그 벤더의 보고로 인용하는 것이 있어야 합니다. "프로그램이 어떻게 행동하는가"를 말하는 문장은 우리 자신의 측정이 있어야 합니다.

## 2.10 첫 심사의 기록

`_dev/archive/source-vetting.md`는 데이터셋을 처음 만들 때(2026-08-25) 후보 출처 약 20개를 심사한 기록입니다. rev. 2(2026-08-25)에서 CpsMark+를 "CONDITIONALLY USABLE"에서 "USABLE"로 올렸고, rev. 3(2026-08-26)에서 인용 오류 몇 개(작업 전환 연구의 저자, Gloria Mark 수치의 진짜 출처, kernel build 관련 arXiv 논문 두 편의 정체)를 고쳤습니다. 끝에는 출처별 판정표(Summary Verdict Table)가 있습니다. 그때 심사한 출처 가운데 지금 데이터셋의 값을 받치는 것은 SWELL-KW 하나입니다.

이 문서는 **기록(record)**입니다. 즉 그 시점에 무엇을 근거로 무엇을 판정했는지를 남기는 것이 목적이고, 나중에 틀린 것으로 밝혀져도 원문을 고치지 않습니다. 그래서 이 문서를 인용할 때는 "2026-08-25의 심사가 이렇게 판정했다"로 인용해야지, "이것이 사실이다"로 인용하면 안 됩니다.

실제로 2026-09-13 검증은 이 기록의 여러 문장이 원문과 다르다는 것을 밝혔습니다. 대표적인 것만 적습니다.

| 심사 기록이 적은 것 | 2026-09-13 검증의 판정 |
|---|---|
| interbench Compile 부하가 "heavy make -j4"로 compiler-child를 교차 확인 | CONTRADICTED (K1 C-interbench-9): Compile은 한 프로세스 안의 스레드 셋(Burn+Write+Read)이고 프로세스를 하나도 fork하지 않음 |
| LAVD "16.7 ms frame budget / 15 ms targeted latency" | NOT IN SOURCE (K2 C-lavd-9) |
| kernel build가 2,430개의 짧은 프로세스를 fork/exec | MISATTRIBUTED (K1 C-ocallahan-1): DynamoRio 6.1.0 build |
| SWELL-KW "request/registration required" | CONTRADICTED (K4 C-swell-1) |
| ananicy 카탈로그 "audio nice −11" | MISATTRIBUTED (K3 C-ananicy-rules-2): 고정 시점의 `Player-Audio`는 nice −4 |
| Game Mode "updates/notifications deferred" | MISATTRIBUTED, CONTRADICTED (K3 C-gamemode-5): Xbox Support 문서에만 있음 |
| schbench가 percentile 20/50/75/90/95/99/99.5/99.9를 보고 | CONTRADICTED (K1 C-schbench-1): 어떤 버전도 그 집합을 RPS와 함께 찍지 않음 |

이 표는 심사 기록이 가치 없다는 뜻이 아닙니다. 심사 기록은 "어디를 읽어야 하는가"의 지도로 쓸모가 있었고, 바로 그 지도를 원문과 하나하나 대조한 것이 2026-09-13 검증입니다. 차이는 방법에 있습니다. 첫 심사는 저장소가 이미 가진 설명을 들고 원문을 읽었고, 2026-09-13 검증은 저장소의 설명을 감춘 채 원문을 읽었습니다. 그 방법의 차이가 3장의 결정 1이 되었습니다.

기록의 원문은 그대로 두고, 9.15가 끝에 "## Correction (2026-10-17)" 절을 덧붙였습니다. 그 절은 고친 줄마다 줄 번호를 이름 짓고 그날의 사실을 적습니다(예: "**Line 70** (kernel build): O'Callahan et al.'s 2,430 mostly short-lived processes are a `make -j8` build of DynamoRio 6.1.0, not a kernel build").

---

# 3장 · 검증 기준: Phase 9의 다섯 결정

이 장은 "이 데이터셋에서 '검증되었다'는 말은 정확히 무엇을 뜻하는가"라는 질문에 답합니다. 이 질문이 필요한 이유는, 2026-09-13 이전에도 `references.md`의 거의 모든 항목이 `verified`라고 적혀 있었는데 그 가운데 상당수가 원문과 달랐기 때문입니다(4장). "검증"이라는 낱말이 아무 절차도 약속하지 않으면, 상태 표시는 장식이 됩니다. Phase 9는 그 낱말에 절차를 붙였습니다.

## 3.1 Phase 9가 시작된 날

2026-09-13, 인지오는 critical findings memo와 같은 날의 검증 결과를 받고 Phase 9 spec 세션을 열었습니다. 그 결과가 `_dev/docs/spec/jioh/phase-9-workload-dataset-rebuild.md`입니다. spec의 목표 문장은 이렇습니다. "Resolve what the workload dataset and everything built on it rest on, rebuild the dataset, and return the project to the state Phase 8 ended in: the RQ0 gate spec committed and ready for the RQ0 run." 데이터셋과 그 위에 지은 모든 것이 무엇에 기대고 있는지 해결하고, 데이터셋을 다시 짓고, Phase 8이 끝났던 상태 — 첫 실험(RQ0, 연구 질문 0번의 실험)의 판정 규칙을 미리 고정한 문서인 **RQ0 gate spec**이 커밋되어 실험을 돌릴 준비가 된 상태 — 로 돌아가는 것이 목표입니다.

spec의 범위(Scope)는 다음과 같습니다.

- critical findings memo의 findings.
- memo에 없지만 같은 날의 확인에서 나온 여섯 가지 발견(4.5절).
- 데이터셋이 출처에서 가져온 모든 주장, 특히 그전에 원문과 대조한 적이 없는 registry 항목 열두 개(`pcmark10`, `sysmark30`, `sysmark25`, `procyon`, `gamemode-docs`, `steam-downloads`, `dkms-man`, `dkms-debian`, `zhang-chb15`, `gonzalez-chi04`, `mark-chi05`, `focal-arxiv26`).
- 모든 `meas-ci` 값을, 원자료 release와 그 값을 만든 방법에 대고.
- 2026-09-13 검증이 찾은 모든 것.
- 네 무리의 산출물: 데이터셋 자체, 데이터셋을 소비하는 것(prior driver table, scoring spec, guard spec, RQ0 gate spec, demand window 규칙), 데이터셋 밖의 인용(관련 연구 서술, harness 상수 등), 팀 memo.

그리고 spec은 열 개의 결정을 고정했습니다(9와 10은 2026-10-11에 추가). 이 권의 주제는 1번부터 5번이며, 6번부터 8번은 뒤의 장들이 기대는 틀이라 짧게 함께 봅니다.

> **왜 이렇게 정했나.** spec에는 각 결정의 이유를 적는 칸이 없고, 2026-09-13 spec 세션의 archive도 `_dev/archive/`에 없습니다(그 폴더의 가장 최근 archive는 2026-09-11의 Phase 7 것입니다). 따라서 결정 1부터 5까지 각각에 대해 **기록된 이유는 없습니다**. 이 장에서는 결정 옆에, 같은 날의 critical findings memo가 기록한 발견 가운데 그 결정이 금지하는 일의 실제 예를 나란히 놓습니다. 그것은 "이 예가 결정의 이유였다"는 주장이 아니라 "결정이 막는 실패가 실제로 이런 모습이었다"는 설명입니다.

## 3.2 결정 1 — 검증 기준

spec 원문은 이렇습니다.

> "A claim taken from a source is verified when it is recorded with the verbatim passage, its locator, and the copy read (URL or commit, version, date), and the check covers the whole claim the repository makes — its object, unit, statistic, scope and population. The source is read independently, without the repository's description of the claim, before the reading is compared with the repository's wording. A claim whose passage is not found is unverified. A value no source states carries no source tag and is labelled for what it is: convention, arithmetic, placeholder, or design."

이 문단에는 요소가 일곱 개 있습니다. 하나씩 풀고, 각각이 실제로 무엇을 잡아냈는지 예를 붙입니다.

**(1) 원문 그대로의 구절(verbatim passage).** 요약이나 기억이 아니라 출처의 문장을 그대로 기록합니다. 1장의 DynamoRio 인용이 그 예입니다. 요약했다면 "kernel build"라는 오해가 그대로 살아남았을 것입니다.

**(2) 위치(locator).** 절, 쪽, 슬라이드, 표 번호. 위치가 있어야 다른 사람이 같은 구절을 찾을 수 있습니다. 2026-09-13 검증은 `ocallahan-atc17`의 경우 "§4.3 has the workload description"이라는 저장소의 전제도 틀렸다고 밝혔습니다. 작업 부하 설명은 §4.1 "Workloads"에 있고, §4.3은 "Observations"이며 2,430이라는 수만 담고 있었습니다(R03 C-ocallahan-3).

**(3) 읽은 사본(copy read): URL 또는 커밋, 버전, 날짜.** 같은 논문도 판본이 여러 개이고, 같은 저장소도 커밋마다 내용이 다릅니다. 예를 들어 interbench는 master 커밋 `e612a65c`와 태그 v0.31 사이에 부하 기본값이 다릅니다(`references.md`의 `interbench` 항목: "its load defaults differ from tag v0.31"). 사본을 적지 않으면 "검증했다"가 무엇을 검증한 것인지 알 수 없습니다. 2026-09-13 검증의 read 문서는 맨 앞에 "Copies used" 표를 두고 URL, 판본, 날짜, 로컬 경로, SHA-256을 적습니다.

**(4) 주장 전체를 덮는다: 대상, 단위, 통계량, 범위, 모집단.** 이것이 결정 1의 핵심입니다. 숫자 하나가 맞아도 그 숫자에 붙은 다섯 가지 속성 중 하나가 틀리면 주장은 틀린 것입니다.

| 속성 | 뜻 | 2026-09-13에 잡힌 예 |
|---|---|---|
| 대상(object) | 그 숫자가 무엇의 숫자인가 | 2,430은 kernel build가 아니라 DynamoRio build의 프로세스 수(A1) |
| 단위(unit) | 무엇당, 어떤 단위인가 | González & Mark의 "~3 min"은 작업(task)당이 아니라 사건(event)당(K4 C-gonzalez-3) |
| 통계량(statistic) | 평균인가 중앙값인가 위치 모수인가 | Roeser의 158 ms는 로그 척도의 위치(중앙값에 해당)인데 저장소는 평균으로 저장하고 평균으로 샘플링함(A3, 영향 약 6 %) |
| 범위(scope) | 어떤 조건에서 성립하나 | Coetzee의 "enormous number of short-lived processes"는 `cp`, `mkdir` 같은 프로세스이고 컴파일러를 말하지 않음(A4) |
| 모집단(population) | 누구/무엇의 집합에서 나왔나 | Dhakal의 238.66 ms는 168,960명이 외운 문장을 옮겨 친 결과의 "참가자별 평균의 평균"인데, 저장소는 이것을 한 사용자 입력 흐름의 평균으로 씀(A3); LAVD의 "~300 tasks"는 게임 하나가 아니라 시스템 전체의 task 수(K2 C-lavd-1) |

**(5) 독립적으로 읽는다.** "The source is read independently, without the repository's description of the claim, before the reading is compared with the repository's wording." 출처를 읽는 사람은 저장소가 그 출처에 대해 뭐라고 적었는지 모르는 상태에서 읽고, 그다음에 비교합니다. 이것이 왜 중요한지는 소프트웨어 엔지니어에게 익숙한 비유로 설명할 수 있습니다. 테스트의 기대값을 구현 코드를 보고 적으면, 구현의 버그가 기대값에 그대로 복사됩니다(snapshot test를 처음 찍을 때 버그까지 같이 찍히는 것과 같습니다). 저장소의 설명을 들고 원문을 읽으면, 원문에서 그 설명과 닮은 문장을 찾게 됩니다. 2026-09-13 검증은 이것을 구조로 막았습니다. 읽는 사람(reader)에게는 `topics.md`의 **중립 주제(neutral topic)**만 주었습니다. 예를 들어 `ocallahan-atc17`에 대한 주제는 "in the paper's section describing its benchmark workloads, what the kernel-build workload builds and how it is configured; any stated count of processes forked/exec'd by make …"였고, 저장소의 숫자 2,430은 주지 않았습니다.

**(6) 찾지 못하면 미검증이다.** "A claim whose passage is not found is unverified." 구절을 못 찾았다고 "아마 맞을 것"으로 두지 않습니다. 예를 들어 `zhang-chb15`(Computers in Human Behavior 2015, 작업 전환 연구)는 사본에 닿을 수 없어(닫힌 접근, ScienceDirect 403, Elsevier API 429) 검증에서 UNVERIFIABLE이 되었고, 9.10 D1(2026-10-01)이 "a reference or a work of literature whose copy is technically unreachable or paywalled is dropped"라는 규칙으로 데이터셋과 `references.md`에서 뺐습니다.

**(7) 출처가 말하지 않는 값은 꼬리표를 단다.** 2.6절에서 본 그대로입니다. 이 요소가 막는 실패의 예는 critical findings memo B2입니다. `compiler-child.disk_wait`의 `sigma_log: 0.8`은 측정 이전에 넣은 임시값이었는데, 중앙값만 측정값으로 바뀌면서 태그가 `meas-ci:cli:3`로 바뀌었고, 그 결과 측정되지 않은 퍼짐(spread)이 측정 태그를 달고 있었습니다(커밋 이력 `df2c5f5` → `349423b` → `8416025`).

결정 1은 꼬리표를 넷(convention, arithmetic, placeholder, design)으로 적었지만, lint는 셋을 받습니다(`BOUND_LABELS = ("design", "convention", "arithmetic")`, `dataset/tools/wlc/linter.py`). 파일이 묶는 값에 대해서는 9.10 D32가 결정 1보다 뒤의 결정이고, D32는 셋만 적었습니다(2.6절). 측정을 기다리는 값은 `meas-pending` 태그를 달며, `make lint`의 freeze가 그것을 거부하므로 데이터셋에 들어올 수 없습니다(인지오의 결정, 2026-10-16). 지금 library에도, 파일이 묶는 값에도 `meas-pending`은 하나도 없습니다.

## 3.3 결정 2 — archetype 안에서 montage 금지

> "All numbers of one archetype come from one observation: one study population, one trace, or one measurement run. Several documents about the same observation count as one source; one document mixing different traces does not. Our own measurement run counts as one observation. Research looks for one observation that covers the whole archetype first; where none exists, the archetype comes to 인지오 as a decision."

**montage**는 영화에서 서로 다른 장면을 이어 붙여 하나의 흐름처럼 보이게 하는 편집입니다. 이 결정이 금지하는 것은, 한 archetype의 숫자들을 서로 다른 관찰에서 가져와 하나의 프로그램처럼 보이게 이어 붙이는 일입니다.

왜 이어 붙이면 안 되는지는 예로 보는 것이 가장 빠릅니다. Phase 9 이전의 `desktop-interactive` archetype이 그런 montage였습니다. critical findings memo B5에 따르면, 이 archetype의 입력 간격(키 입력 사이의 시간)은 타이핑 연구(Dhakal, Roeser)에서 왔고, 입력마다 쓰는 CPU는 interbench의 X 부하에서 왔습니다. 그런데 interbench의 X 부하는 "an idle gui where a window is grabbed and then dragged across the screen", 곧 창 하나를 잡아 화면 위로 끌고 가는 동작이며, interbench는 이것을 1 ms 조각으로 0 %에서 100 %까지 올라가는 결정적 경사(ramp)로 구현합니다(`interbench.c`의 `emulate_x`, 커밋 `e612a65c`). 타이핑 간격과 창 끌기 CPU 비용을 이어 붙인 결과, `burst_fraction`이 `uniform(0, 1)`이라 burst(입력 하나에 깨어나 CPU를 연속으로 쓰는 덩어리)의 기댓값이 간격의 절반이 되었고, 초점을 받은 편집기가 CPU를 약 50 % 쓰는 workload가 되었습니다(`c1-compile`의 `code` task가 56 s 초점 구간 동안 28,470,806 µs의 CPU 수요). 실제 편집기보다 훨씬 무거운 부하이고, 초점을 받은 상호작용 task를 가진 모든 파일이 그것을 물려받았습니다. 그리고 그 입력 간격 자체도 Roeser의 혼합 분포 모양에 Dhakal의 전체 평균을 맞춰 닫은 것이었으니(A3), 서로 다른 두 모집단의 이어 붙이기였습니다.

결정 2는 이렇게 막습니다. 한 archetype의 숫자는 하나의 관찰에서 와야 합니다. 같은 관찰에 대한 여러 문서(논문과 그 논문의 데이터셋, 발표와 그 녹화)는 하나로 셉니다. 반대로 한 문서 안에 서로 다른 trace가 섞여 있으면 하나로 세지 않습니다. 그리고 **우리 자신의 측정 run도 하나의 관찰로 셉니다** — 이 한 문장이 Phase 9의 방향을 바꿨습니다. 문헌에서 한 관찰로 archetype 전체를 덮을 수 없으면, 우리가 그 프로그램을 직접 재면 하나의 관찰이 되기 때문입니다. 12장에서 보듯 9.5부터 9.10까지의 조각들은 거의 모두 이 길을 택했습니다.

"one document mixing different traces does not"의 실제 적용은 9.4 D1(2026-09-13)에 있습니다. LAVD 슬라이드 12–17장은 이름 없는 게임 하나에 대한 관찰처럼 보이지만, 9.4의 검색은 슬라이드의 그림들이 적어도 세 개의 프로세스 트리(`Troy.exe` tgid 7781, `GameThread` + `redDispatcher1–7` tgid 6340, `Umask: 0022` 스레드 tgid 4727)에서 나왔고 본문은 12–14장이 어느 것에서 나왔는지 말하지 않는다는 것을 찾았습니다. 그래서 이것을 "한 관찰"로 받아들이는 일은 결정 2의 기본값이 아니라 **인지오의 결정**으로 기록되었습니다("`game-task-chain` keeps `lavd-ossna24` as its one source under phase decision 2, by 인지오's decision").

## 3.4 결정 3 — 그 규칙을 timeline에 적용하기

> "Timeline content presented as how real desktops behave — task sets, co-occurrence, order, counts, typical durations, process names — follows decision 2, one observation per situation. The experiment's own interventions and calibration sizes — label flips, injections, renames, file length, `lane_share` — are labelled as design and carry no source tag."

timeline은 archetype과 다른 종류의 주장을 합니다. "이 프로그램이 이렇게 행동한다"가 아니라 "이런 프로그램들이 함께, 이 순서로, 이만큼 오래 돈다"입니다. 결정 3은 timeline 내용을 둘로 나눕니다.

- **현실 주장으로 제시된 내용**: 어떤 프로그램들이 함께 도는가(task set), 동시 출현(co-occurrence), 순서, 개수, 전형적 지속 시간, 프로세스 이름. 이것은 결정 2처럼 "상황 하나당 관찰 하나"를 따라야 합니다.
- **실험 자체의 개입과 크기**: 파일 길이처럼 실험이 정하는 것. 이것은 현실 주장이 아니므로 design 꼬리표를 달고 출처 태그를 달지 않습니다.

이 결정이 부른 것은 검색이었습니다. 9.10(시나리오와 timeline 조각)은 네 부류의 출처를 찾았고 "no observation of which programs run together on Linux desktops"를 얻었습니다(가장 가까운 후보는 SWELL-KW로, Windows 7 실험실에서 2012년에 기록된 것이며 Outlook, Word, IE가 근무 시간의 63.4 % 동안 함께 열려 있었습니다). 결정 3이 "현실 주장이면 관찰이 있어야 한다"고 했고 관찰이 없었으므로, 어떤 프로그램이 얼마나 자주 함께 도는가는 데이터셋이 말하지 않는 것이 되었습니다.

그래서 지금의 규칙은 다른 질문에 기댑니다. "얼마나 흔한가"가 아니라 "그런 시작이 있는가, 그리고 함께 돌 수 있는가"입니다(`_dev/docs/spec/jioh/task-14.9-the-eleven-shapes.md`, 결정 4와 5). 목록의 job은 저마다 그 시작을 세우는 참고문헌을 갖고, 두 시작이 서로를 막지 않으면 함께 파일에 들어갑니다. 막는 장치가 있는 쌍은 그 장치의 참고문헌과 함께 빠집니다. 규칙이 허락하는 조합은 모두 파일이 되고, 손으로 고른 것은 없습니다. 조합이 얼마나 자주 일어나는지를 말하지 않는다는 것은 한계로 진술합니다(14장). 시각과 길이 가운데 출처가 있는 것(focus가 머무는 9.1 s, 동작의 빈도)은 출처를 달고, 없는 것(첫 job 앞의 60 s, 둘째 job의 시작 시점, job 없는 파일의 600 s)은 design입니다.

## 3.5 결정 4 — 연구가 빈자리를 채운다

> "Where the current sources do not ground a value or a structure, the phase researches new grounding rather than leaving the gap empty. A slice declares that no single observation exists only after a search log covering four classes — peer-reviewed and preprint literature; primary project and vendor documentation and source code; public traces and datasets; whether our own measurement can observe it — with the terms, venues and results recorded, and then brings 인지오 the nearest candidates with what each covers and does not."

이 결정은 두 가지를 정합니다. 첫째, 근거가 없는 자리를 비워 두거나 대충 메우지 않고 새로 찾습니다. 둘째, "관찰이 없다"고 선언하려면 **네 부류(four classes)**의 검색을 마친 기록이 있어야 합니다.

| 부류 | 각 조각의 기록 파일 | 무엇을 찾나 |
|---|---|---|
| S1 — 동료 심사 문헌과 preprint | `search/S1-literature.md` | 논문의 측정, 표, 그림 |
| S2 — 프로젝트와 벤더의 1차 문서, 소스 코드 | `search/S2-project-docs.md` | 매뉴얼, 소스의 상수, 기본 설정 |
| S3 — 공개 trace와 데이터셋 | `search/S3-traces-datasets.md` | 버그 리포트의 측정, 공개 trace, 로그 |
| S4 — 우리 측정이 관찰할 수 있는가 | `search/S4-ci-observability.md` | runner 위에서 그 프로그램을 돌리고 볼 수 있는가 |

검색 기록에는 검색어, 찾아본 곳(venue), 결과가 적혀야 하고, 그 끝에 "가장 가까운 후보들과 각 후보가 덮는 것과 덮지 않는 것"을 들고 인지오에게 옵니다. 각 조각 폴더의 `search/candidates.md`가 그 정리이며, 후보 id는 부류를 따라 `S1-xx`, `S2-xx`, `S3-xx`, `S4-xx`로 붙습니다. 12장에서 조각마다 이 기록을 봅니다.

S4라는 부류가 있다는 점이 결정 2와 맞물립니다. 문헌, 문서, 공개 trace 어디에도 한 관찰이 없을 때, "우리가 직접 잴 수 있는가"가 네 번째 질문으로 항상 남습니다. 그래서 Phase 9의 검색 결과는 대부분 "기존 관찰 없음 → 우리 측정으로"였습니다.

## 3.6 결정 5 — 측정 장소

> "Our own measurement runs on CI runners only. What a runner cannot observe comes from literature or public traces, or to 인지오 as a decision. This is a stated limitation."

우리 측정은 CI runner(GitHub Actions가 빌려주는 가상 머신)에서만 합니다. runner가 볼 수 없는 것은 문헌이나 공개 trace에서 오거나, 인지오의 결정이 됩니다. 그리고 이것은 숨기지 않고 밝히는 한계입니다.

이 결정의 실제 의미는 6장과 11장에서 길게 보지만, 미리 요점만 적으면 이렇습니다. runner에는 화면 주사율(display refresh)도, GPU도, 소리 장치도, 사람도 없습니다. 그래서 측정된 값은 `measurement-overview.md` §11의 말대로 "this software on this machine", 이 소프트웨어가 이 기계에서 보인 행동이지 "desktop truth"가 아닙니다. 대신 누구나 같은 workflow를 다시 돌릴 수 있고, 원자료가 공개됩니다.

결정 5를 어떻게 적용했는지는 9.5 D3(2026-09-14)에 이유와 함께 기록되어 있습니다. 상호작용 프로그램 여섯 개의 값을 runner 측정 캠페인에서 가져오기로 하면서, 기록된 이유는 "인지오 judges values measured on 100–664 MHz machines two decades ago unable to back a current application"과 "the search found no newer per-input observation of a Linux editor, office suite, mail client, browser, image editor or video editor"였습니다. 문헌에 있는 Linux 데스크톱 측정은 20년 전 100–664 MHz 기계의 것이라 지금의 프로그램을 받칠 수 없다고 판단했고, 더 새로운 관찰은 찾지 못했다는 것입니다. 같은 날 9.5 D10은 runner에서 잰 절대값을 "convention informed by measurement"(측정으로 정보를 얻은 관례)라는 낮은 등급으로 두지 않고 "a source claim whose source is the run"으로 올렸습니다. 기록된 이유는 "the values are observations of that software on that machine, the only current Linux observations obtainable"이며, 낮은 등급으로 두면 "no interactive archetype would meet decision 2"라는 것이었습니다.

결정 5와 함께 적어 둘 한계가 하나 있습니다. CPU의 값이 오는 장소는 하나입니다. entry 32개의 모든 값이 GitHub runner의 AMD EPYC 7763 코어 하나에서 왔습니다. 그러나 파일은 두 기록을 잇습니다. 프로세스의 이름, 부모, 명령줄, nice 값과 policy는 arm64 Ubuntu 24.04를 설치한 데스크톱에서 기록한 것이고, 그 프로세스의 thread가 쓰는 CPU는 x86-64 runner에서 잰 것입니다(`docs/data-contracts.md` §4; `_dev/docs/spec/jioh/task-14.5-to-14.8-the-datasets-material.md`, 결정 3, 5, 7). 프로그램마다 두 기록의 프로세스 트리를 견준 결과는 `lists.yaml`의 `compared`에 있습니다(`confirmed`, `differs`, `not compared`).

## 3.7 결정 6–8: 일의 구조, 팀 소통, 끝내는 조건

나머지 결정 가운데 이 권과 닿는 것을 요약합니다.

- **결정 6, 구조.** 먼저 2026-09-13 검증 기록을 저장소에 저장하고(9.1) 측정 도구를 고치며(9.3, `meas-ci:names:2` run을 그 artifact가 2026-12-09에 만료되기 전에 보존하는 일 포함), 그다음 영역별 연구-결정 조각을 병렬로 돌리고(9.4부터 9.12), 그다음 데이터셋을 한 번 다시 짓고(9.13), 소비자 쪽을 한 번 다시 고치고(9.14), 마지막으로 문서를 한 번 정리합니다(9.15).
- **결정 7, 팀 소통.** 시작할 때 무엇이 바뀌고 무엇이 그대로인지 알리는 heads-up memo(9.2, `_dev/archive/2026-09-13-dataset-rebuild-heads-up.md`), 끝날 때 실제 변경을 담은 최종 memo.
- **결정 8, 끝내는 조건(exit criteria).** "Every finding is resolved"로 시작하며, 세 가지 감사 — 주장 감사, 측정 감사, compile된 숫자 감사 — 를 최종 상태에서 다시 돌려 아무것도 미해결로 남지 않아야 Phase 9가 끝난다고 정합니다. 측정에 대한 조건은 "every measured value reproduces from the released raw data and describes what its method measured"입니다. 이것이 9.16이고, 2026-10-17에 시작해 2026-10-18에 끝났습니다. 기록은 `_dev/research/jioh/task-9.16-exit-audits/`에 있습니다.

spec 끝의 "Open items"는 "The format and location of the verification records, and whether source copies are kept"(→ 9.1), "How the measurement tools are fixed"(→ 9.3), "Each archetype's and each timeline's values and structure"(→ 각 조각)를 하위 작업의 spec 세션에 남겼습니다. 다음 두 장이 그 첫 두 자리를 채운 이야기입니다.

---

# 4장 · 2026-09-13 검증과 critical findings

이 장은 "2026-09-13에 무엇을 어떻게 확인했고, 무엇이 틀렸다고 나왔으며, 그것이 각각 무엇을 바꿨는가"라는 질문에 답합니다. 이 질문이 중요한 이유는, Phase 9의 모든 결정이 이 검증을 출발점으로 삼기 때문입니다. 9.4부터 9.12까지의 연구 조각은 각자의 할 일 목록(scope card)을 이 검증 기록에서 뽑았습니다(`research-slice-workflow.md` stage 1).

## 4.1 검증 세션의 구조

검증은 저장소 커밋 `e3d3c9a`를 대상으로 했습니다. 다섯 부분으로 되어 있고, 그 결과는 9.1이 `_dev/research/jioh/2026-09-13-verification/`에 저장했습니다(5장).

```
 (1) 주장 목록                 (2) 독립 읽기                (3) 비교
 claims.md ───────────┐      inputs/R01–R11             compare/K1–K5
  저장소가 외부 출처에서   │      (읽는 이가 받은 것:         (읽기 결과 ↔ 저장소 문장,
  가져온 모든 주장,       ├────▶  bib 항목 + 중립 주제만) ──▶  위치마다 판정)
  위치와 원문 그대로       │      reads/R01–R11
 topics.md (중립 주제) ────┘      (사본, 원문 구절, 판정)
 bib.md (서지)

 (4) 측정 감사                                 (5) compile된 숫자 감사
 meas-report.md + meas/                         compiled-numbers-report.md + 스크립트
  dataset/meas/summary.json을 release            결정 문서들의 숫자 진술을
  meas-ci-2026-08-28에서 재현, 방법 감사,            실제 build에 대고 HOLDS / STALE / WRONG /
  meas-ci 파라미터마다 M / D / C / X 분류             UNCHECKABLE 판정
```

**(1) 주장 목록(claim inventory), `claims.md`.** 저장소가 외부 출처에서 가져온 모든 주장을 위치(`file:line`)와 원문 그대로 모은 목록입니다. 첫머리가 스스로를 "Read-only inventory; nothing fetched from the web; no claim judged"라고 규정합니다. 판정은 이 파일에서 하지 않습니다. Part 1은 출처별 주장(`C-<source>-<n>` 형식의 id), Part 2(a)는 `archetypes.yaml`의 모든 숫자와 그 태그, Part 2(b)는 timeline의 숫자, Part 3은 시나리오 태그, Part 4는 출처별 개수입니다. Part 4의 합계는 "177 (176 distinct + 1 cross-reference)", 경계선(borderline, 저장소가 출처에 대해 주장하는 것인지 불분명한 문장) 29개입니다. Part 2(a)는 45개 숫자 행 가운데 17개에 FLAG(외부 태그가 붙어 있으나 의심되는 값)를 달았습니다(interbench 6, `dhakal-chi18` 태그 6, `lavd-ossna24` 5). Part 2(b)의 결론은 짧습니다. "0 numbers in timelines justified by an external (non-meas) citation; 1 number justified by a meas-ci citation." 당시 timeline의 숫자 가운데 외부 문헌으로 정당화된 것은 하나도 없었다는 뜻입니다.

**(2) 독립 읽기(independent read), `reads/R01–R11`.** 출처를 열한 묶음으로 나눠 읽는 이(reader)마다 하나씩 맡겼습니다. 읽는 이가 받은 것은 `inputs/R01–R11`, 곧 서지 항목과 `topics.md`의 중립 주제뿐이며, 저장소의 숫자나 문장은 받지 않았습니다. 각 read 문서는 "Copies used" 표(URL 또는 커밋, 판본, 날짜, 로컬 경로, SHA-256)로 시작하고, 주제마다 원문 구절과 위치, 그리고 판정을 적습니다. read의 판정 어휘는 `FOUND`(찾음), `PARTIAL`(일부), `NOT FOUND`(못 찾음), `PREMISE NOT IN SOURCE`(주제의 전제 자체가 출처에 없음), `COPY UNREACHABLE`(사본에 닿지 못함)입니다.

| read | 출처 |
|---|---|
| R01 | interbench, rt-app, hackbench, schbench, stress-ng, kernel build |
| R02 | `lavd-ossna24`, `corbet-lwn24`, scx |
| R03 | `ocallahan-atc17`, `coetzee-arxiv12`, `schedcp-mlsys25` |
| R04 | `cpsmark-tbench23` |
| R05 | `pcmark10`, `sysmark30`, `sysmark25`, `procyon` |
| R06 | `ananicy-rules`, ananicy |
| R07 | `gamemode-docs`, `steam-downloads`, `dkms-man`, `dkms-debian` |
| R08 | `dhakal-chi18`, `roeser-rw24` |
| R09 | `dubroy-chi10`, `chang-chi21`, `mozilla-testpilot10`, `singervine-slate10` |
| R10 | `zhang-chb15`, `gonzalez-chi04`, `mark-chi05`, `mark-chi08`, `mark-chi14`, `czerwinski-chi04`, `mark-gallup06`, `swell-icmi14` |
| R11 | `focal-arxiv26`, `videogui-arxiv24`, 출처 없이 적힌 일반 주장 C-plain-1–9 |

이 표는 2026-09-13에 읽은 것의 기록입니다. 그 가운데 `zhang-chb15`는 2026-10-01(9.10 D1)에, `dkms-man`, `dkms-debian`, `dubroy-chi10`, `chang-chi21`, `mozilla-testpilot10`, `singervine-slate10`은 2026-10-16(9.15)에 `references.md`를 떠났습니다. 같은 날 참고문헌 전용 항목 `mark-chi08`, `mark-chi14`, `mark-gallup06`, `videogui-arxiv24`도 `references.md`를 떠났습니다. 9.10 D169가 이 항목들을 9.15에 넘기며, 본문이 인용하는 항목은 판정에 맞게 고쳐 남기고 나머지는 빼도록 정했습니다.

**(3) 비교(comparison), `compare/K1–K5`.** 읽기 결과를 저장소의 문장과 위치마다 맞대어 판정했습니다. K1은 R01과 R03, K2는 R02와 R04, K3은 R06과 R07, K4는 R08, R09, R10(그리고 DOI 아홉 개에 대한 Crossref 기록), K5는 R05와 R11을 비교합니다. 비교자는 읽기 결과만 믿지 않고 필요하면 원문을 다시 열었습니다(예: K1은 `interbench.c`의 `periodic_schedule()` 378–457행, `emulate_compile` 770–797행을 직접 열었습니다). README는 비교 단계에서 바로잡은 입력 오류 세 가지도 적어 둡니다. R11이 C-plain-9를 엉뚱한 도구에 대해 답한 것(K5가 다시 판정), R01이 C-hackbench-2에 붙인 "premise" 판정(K1이 정정), `claims.md`에서 자리를 잘못 잡은 C-plain-7 한 줄(K5가 지적).

**(4) 측정 감사(measurement audit), `meas-report.md`.** 그때의 측정 요약 `dataset/meas/summary.json`(Phase 2의 요약; 9.15가 2026-10-16에 지웠고(커밋 `37c2e233`), 그 앞의 커밋에서 읽을 수 있습니다)을 원자료 release `meas-ci-2026-08-28`에서 다시 만들어 보고(재현 결과: `out_cli3.json`이 `summary.json`과 바이트 단위로 같았습니다, 1,083개 leaf field), 측정 방법을 감사하고, `meas-ci` 태그를 단 파라미터마다 M(measured, 재현됨), D(derived, 산술 확인), C(convention 또는 placeholder), X(불일치)로 분류했습니다. X 항목이 X1부터 X16까지 열여섯 개입니다(4.6절).

**(5) compile된 숫자 감사(compiled-number audit), `compiled-numbers-report.md`.** 그때의 데이터셋을 소비하던 문서와 memo에 적힌 "compile된 파일이 이렇다"는 숫자 진술을 실제 build에 대고 판정했습니다. 판정 어휘는 `HOLDS`(성립), `STALE`(낡았으나 결론은 성립), `WRONG`(틀림), `UNCHECKABLE`(확인 불가)입니다. 판정받은 문서와 파일들은 지금 tree에 없습니다. 데이터셋에 남은 결과는 하나입니다. "일괄 작업은 끝나도록 크기를 맞췄다"는 진술이 틀린 것으로 나왔고, 9.10 D17이 일괄 작업을 측정된 전체로 묶게 했습니다(10.2절).

## 4.2 판정 어휘

비교 단계의 판정 어휘는 일곱 개입니다. 이 어휘는 뒤의 연구 조각들이 scope card에서 그대로 씁니다.

| 판정 | 뜻 |
|---|---|
| `SUPPORTED` | 출처가 그 주장을 그대로 받침 |
| `WORDING-FIX` | 내용은 맞으나 표현을 출처에 맞게 고쳐야 함 |
| `MISATTRIBUTED` | 출처가 말하는 내용이지만 다른 대상, 다른 출처, 다른 위치의 것임 |
| `CONTRADICTED` | 출처가 반대를 말함 |
| `NOT IN SOURCE` | 출처에 그런 내용이 없음 |
| `OURS-UNDER-SOURCE-TAG` | 우리가 만든 값이나 해석인데 출처 태그를 달고 있음 |
| `UNVERIFIABLE` | 사본에 닿지 못해 확인할 수 없음 |

`OURS-UNDER-SOURCE-TAG`가 특히 중요합니다. 이것은 거짓말이 아니라 표시의 실패입니다. 예를 들어 interbench의 video 부하 상수는 소스에서 `VIDEO_INTERVAL 1000000/60` = 16666 µs인데 저장소는 16,667/6,667 µs를 interbench 태그로 들고 있었습니다(K1 C-interbench-2). 1 µs 차이는 사소하지만, 반올림을 우리가 했다면 그것은 우리 산술이고 태그는 그렇게 말해야 합니다. 3장의 결정 1이 "label it for what it is"라고 한 이유가 이런 사례들입니다(기록된 이유가 아니라 결정이 다루는 사례라는 뜻입니다).

## 4.3 주장 하나를 끝까지 따라가기: C-ocallahan-1

검증이 실제로 어떻게 돌아갔는지, 1장의 2,430을 처음부터 끝까지 따라가 보겠습니다.

**주장 목록.** `claims.md`는 이 주장이 저장소의 열 군데 넘게 있다고 기록했습니다: `sources.yaml:70-72`, `references.md:107`, `archetypes.yaml:202-204, :247-248`, `archetype-plan.md:53`, `building-plan.md:61`, `source-vetting.md:70, :95, :123`, `scenario-catalog.md:22`. 

**중립 주제.** 읽는 이(R03)가 받은 주제는 이랬습니다. "C-ocallahan-1: in the paper's section describing its benchmark workloads, what the kernel-build workload builds and how it is configured; any stated count of processes forked/exec'd by make and any characterization of their lifetimes; the next workload listed and its count." 저장소의 2,430은 주지 않았습니다.

**독립 읽기.** R03은 USENIX ATC '17 proceedings PDF(SHA-256 `589ec379…`), arXiv:1705.05937v1, 그 전신인 arXiv:1610.02144v1을 모두 내려받아 읽었습니다. 판정은 `PREMISE NOT IN SOURCE`였습니다. "The paper has no kernel-build workload. Its build workload, named *make*, builds **DynamoRio 6.1.0** with `make -j8`." 그리고 검색 방법까지 적었습니다. 세 판본 전체에서 `lifetime`, `short-lived`, `kernel`, `build`, `compil`, `vmlinux`, `defconfig` 등을 grep했고, "`kernel` hits never refer to building a kernel"이었습니다.

**비교.** K1은 R03의 결과를 원문 텍스트로 다시 확인한 뒤 위치마다 판정했습니다. `sources.yaml:70-72`와 `references.md:107`과 `archetypes.yaml:247-248`(기본값 2,430)은 `MISATTRIBUTED`, `archetypes.yaml`의 `category_source` 태그와 "kernel-build literature"라는 표현은 `WORDING-FIX`("the source … names neither compilers nor a behaviour category"), `source-vetting.md:70`의 "next workload: 89"는 `WORDING-FIX`("89 belongs to the 'next most prolific workload' (sambatest)"). 그리고 영향 범위를 적었습니다. 이 오귀속은 구조 태그, 문서의 기본값, 카탈로그 한 행에 닿을 뿐 "not a compiled number"였습니다. 당시 어느 timeline도 2,430을 쓰지 않았기 때문입니다(`c1-compile` 100, `c6-dual` 85, `c3-workday` 4,200).

이 한 사례에서 결정 1의 모든 요소가 보입니다. 원문 구절, 위치(§4.1과 §4.3의 구분), 사본(세 판본과 SHA-256), 대상(무엇의 숫자인가), 독립 읽기(중립 주제), 그리고 비교.

## 4.4 critical findings memo의 발견들과, 각각이 바꾼 것

critical findings memo(`_dev/archive/2026-09-13-critical-findings.md`, Status: memo, Created/Updated 2026-09-13)는 "Findings from checking `dataset/archetypes.yaml` and its grounding documents against the primary sources and against the compiler, measurement summary and raw measurement release"이며, "Nothing in the repository was changed; resolution is left to the owners of each file"라고 스스로를 규정합니다. 요약표에는 A1–A5(원문이 저장소의 설명과 모순), B1–B7(데이터셋과 도구), C(측정을 반영한 뒤 남은 낡은 문장), D(원문과 대조하지 않은 출처)가 있습니다.

Phase 9 spec과 2026-10-10 감사는 이 memo의 발견을 "13"개로 셉니다("The 13 findings in `_dev/archive/2026-09-13-critical-findings.md`", "the 13 + 6 critical findings"). memo의 요약표에는 A1–A5 다섯, B1–B7 일곱, C 하나, D 하나로 열네 행이 있는데, 13은 A1–A5, B1–B7, C입니다. D는 원문과 대조하지 못한 출처의 목록이지 발견이 아닙니다(인지오의 답, 2026-10-16; 9.15 작업 목록 W-0749). 그래서 memo의 내용은 "발견 열셋과 읽지 못한 출처의 목록 하나"입니다. 이 권은 열네 행을 모두 다룹니다.

아래 표는 각 발견이 무엇이었고, 그 뒤 어떤 결정이 그것을 다뤘는지입니다. 오른쪽 열은 그 주제를 실제로 바꾼 기록을 날짜 순서로 적은 것이며, 자세한 값은 archetype library를 다루는 2권이 다룹니다.

| 발견 | 무엇이 틀렸나 | 그 뒤 무엇이 바뀌었나 |
|---|---|---|
| A1 | `ocallahan-atc17`의 2,430은 DynamoRio build | 9.6이 kernel build를 직접 재어(`meas-ci:build:2026-09-18`) `build-orchestrator`가 측정된 build 전체를 묶게 됨: object job 2,908개, `parallelism_cap` 8(9.10 D18). 카탈로그의 2,430 출처 줄은 9.10 D33이 뺌. `sources.yaml`과 `references.md`의 문장은 DynamoRio build로 고쳐짐(2.4절). `compiler-child`의 `modeling_notes`는 2026-10-17에 같은 내용으로 고쳐짐 |
| A2 | 16.7 ms frame budget이 LAVD 슬라이드에 없음 | 9.4 D2: `frame_period` 16,667 µs는 그대로, 태그를 `lavd-ossna24` → `steamos-refresh`로, design으로 표시. LAVD registry notes에 "The slides state no frame period or frame budget" 추가. 이 값을 가진 `game-task-chain`은 2026-12-20에 library를 떠남: 측정되지 않은 유일한 entry였고, 게임의 process tree와 명령줄을 기록할 길이 없음(14.5–14.8 spec 결정 12) |
| A3 | Roeser의 158 ms는 로그 척도 위치인데 평균으로 저장·샘플; 논문 자신의 pause 성분(≈253 ms)은 안 쓰고 Dhakal의 평균으로 닫음 | 9.5가 `desktop-interactive`를 응용 프로그램별 측정 archetype으로 대체(9.5 D2, D19). 타이핑 자극은 SWELL-KW 기록을 재생(9.5 D4). `dhakal-chi18`과 `roeser-rw24`는 "Paper-only after Phase 9"(역할 줄 2026-09-14 정정) |
| A4 | Coetzee의 짧은 프로세스는 `cp`, `mkdir` | `compiler-child`가 측정값으로 바뀌면서 `coetzee-arxiv12`가 받치는 값이 없어짐. 그 항목의 `modeling_notes`에는 "coetzee-arxiv12 sec-9 corroborates"가 2026-10-16까지 남았고, 2026-10-17에 9.15의 재빌드가 Coetzee는 리눅스 커널 빌드의 짧게 사는 많은 프로세스를 `cp`와 `mkdir`을 예로 수 없이 말한다고 고쳐 적음. `coetzee-arxiv12`는 지금 아무 값도 받치지 않음 |
| A5 | `ananicy-rules`의 `type`은 처방(prescription)이지 행동 분류가 아님; 수확 규칙이 고르지 않게 적용됨 | entry의 `category_source`가 측정(`meas`)이 됨. 지금은 32개 모두. `ananicy-rules`는 `sources.yaml`에 없음. 그 카탈로그는 근거가 아니라 비교 대상: daemon의 일곱 조건 가운데 `catalogue`가 CachyOS의 카탈로그를 ananicy-cpp가 주는 대로 적용함(`daemon/README.md`) |
| B1 | `game-task-chain`의 두 파라미터는 컴파일러가 읽지 않음; tail 파라미터는 슬라이드 태그를 단 placeholder; `n_tasks: 300`은 개수를 archetype 안에 둠 | 9.4 D3, D7이 tail 파라미터를 지우고 읽히지 않던 두 파라미터를 정리. entry 자체가 지금 library에 없음(A2의 행) |
| B2 | `compiler-child.disk_wait`의 `sigma_log: 0.8`은 측정 태그를 단 placeholder | 9.6이 `compiler-child`를 단계별 CPU 표로 다시 측정, `disk_wait` 파라미터가 사라짐 |
| B3 | 측정된 동시 실행은 compiler 계열 16개, archetype의 상한은 8 — 단위가 다름 | 9.6 D2: 단위를 "make job 하나 = 역할별 프로세스 사슬"로. job 하나가 여섯 프로세스(`sh`, `gcc`, `cc1`, `as`, `fixdep`, `rm`)이므로 상한 8 job은 compile된 파일에서 `fork_cap` 48 |
| B4 | 끝없는 loop에 선언한 `per-iteration` 샘플링이 `per-task`로 compile됨; 측정 퍼짐은 프로세스 사이의 퍼짐 | 해당 항목 셋(`background-crawler`, `electron-comms`, `system-daemon`)이 모두 은퇴(9.7 D5, 9.8 D25, 9.9 D26)하고, 측정 항목은 스레드 종류별 component가 측정된 gap 표에서 wake마다 gap을 뽑는 형식으로 바뀜(9.5 D16, D17) |
| B5 | `desktop-interactive`의 burst가 입력 간격의 절반 → 편집기가 CPU 약 50 % | 9.5가 편집기, 워드프로세서 등을 실제 프로그램으로 측정. 입력 하나당 CPU(`input_run`)가 측정값(예: LibreOffice Writer 중앙값 3.23 ms) |
| B6 | `gnome-shell`, `Xorg`, `pipewire`가 서버 데몬 값의 `system-daemon`에 묶임; `wineserver`가 1,225 s를 잠 | 9.9가 `system-daemon`을 넷으로 나눠 유휴 Ubuntu 데스크톱 세션에서 측정, `xorg` 은퇴(9.9 D26). `wineserver`는 9.4 D4가 게임 chain의 구성원으로 옮겼고, chain과 함께 library를 떠남 |
| B7 | 작은 틈들: linter가 `category_source`의 값이 아닌 존재만 검사; timeline `count`에 출처 칸 없음; `background-crawler`는 어디에도 묶이지 않음; "2.4×" 모호; CpsMark+ Table 4 오용; `electron-comms` 심판 판정의 근거 부족; schbench/hackbench archetype은 만들어진 적 없음; privacy-scrub 도구가 저장소에 없음 | 묶는 값의 출처 칸: 9.10 D32 → 9.18의 필드와 lint, 지금은 `lists.yaml`의 `bind_source`와 `shapes.yaml`의 `count_source`(2.6절). `background-crawler` 은퇴(9.7 D5). Table 4는 9.10 D34/D170이 "CC module's best graphics-card configuration performing 1.77 times its base configuration"으로 역할을 다시 씀. `electron-comms`는 9.8이 넷으로 나눠 측정. privacy-scrub 도구의 약속은 거두어짐(인지오의 결정, 2026-10-16): 문서는 그 약속을 빼고, 실제 데스크톱 검증은 밝혀 둔 한계로 남음(11.3절) |
| C | 측정 반영 후 남은 낡은 문장(`references.md:280`의 "reserved (no runs yet)", `archetype-plan`의 `meas-pending`, `building-plan`의 "1 s" sampler, coreset-guide의 "~5.7 ms", README의 `wanted`) | 대부분 9.15의 문서 정리로 넘어감. `references.md`의 `meas-ci` 항목은 지금 "status: in use …"로 바뀌어 있음 |
| D | `chang-chi21`(ACM 403), `cpsmark-tbench23`(ScienceDirect 거부)를 원문과 대조하지 못했는데 둘 다 `verified` | 같은 검증의 R09가 `chang-chi21`을, R04가 `cpsmark-tbench23`을 다른 사본(Wayback 보관본 등)으로 읽음. 9.10 D1이 두 사본이 2026-10-01에도 닿는 것을 확인하고 유지. `chang-chi21`은 그 뒤 아무 값도 받치지 않고 본문도 인용하지 않아 9.15(2026-10-16)에서 registry와 `references.md`를 떠남(9.10 D34, 9.12 D102) |

이 표에서 눈에 띄는 패턴이 있습니다. 문헌 값을 고친 경우보다, 문헌 값을 **측정으로 대체한** 경우가 훨씬 많습니다. 결정 2(montage 금지)와 결정 5(runner 측정)가 합쳐진 결과입니다. 문헌 하나로 archetype 전체를 덮을 수 없으면 직접 재는 쪽이 한 관찰을 얻는 유일한 길이었습니다.

## 4.5 memo에 없던 여섯 가지

Phase 9 spec의 Scope는 memo 밖의 발견 여섯 개를 따로 적었습니다. 같은 날의 확인에서 나왔지만 memo에는 들어가지 않은 것들입니다.

1. **interbench의 Compile 부하는 프로세스를 하나도 fork하지 않는다.** K1 C-interbench-9는 `CONTRADICTED`였습니다. `archetype-plan.md:53`은 interbench의 Compile("heavy make -j4")이 compiler-child를 교차 확인한다고 적었는데, 원문의 Compile은 Burn, Write, Read 스레드 셋을 한 프로세스 안에서 돌릴 뿐입니다. 이것은 "이름이 같다고 같은 것을 말하는 것이 아니다"의 좋은 예입니다.
2. **"~5.7 ms" download sleep은 어떤 판본의 `archetypes.yaml`과도 맞지 않는다.** compile된 숫자 감사는 `network-bulk.net_wait`이 커밋 `8416025`(2026-08-28) 이후 16,700 µs였으므로 "~5.7 ms"는 한 번도 compile된 적이 없다고 확인했습니다. compile된 `c2-p2a` download의 SLEEP 중앙값은 16,712 µs, 평균 18,954 µs였습니다. 출처 없는 숫자가 문서(coreset guide)에만 떠돌던 경우입니다.
3. **Roeser의 Table 3은 archetype이 "convention"이라 부른 퍼짐을 보고한다.** Table 3에는 fluent 퍼짐 0.29가 두 과제 모두에 있었습니다(R08). 즉 관례라고 적었던 값 일부는 실제로 출처에 있었습니다. 표시가 틀린 방향이 "출처가 있는데 없다고 함"인 드문 예입니다.
4. **LAVD 슬라이드 12장과 16장의 wineserver.** 슬라이드 12장은 wine을 시스템 task로 셉니다. wineserver를 중심에 둔 그래프는 11장의 것이고(게임 process 하나의 dispatcher thread들과 함께), 16장에서 wineserver는 게임 본체 `Troy.exe`, `explorer.exe`와 잇는 곁가지 고리입니다(K2 C-lavd-4 `MISATTRIBUTED`). 9.4 D4가 wineserver를 chain의 구성원으로 넣고 260 µs(`lavd-ossna24:s13`)를 주었습니다. 그 chain은 지금 library에 없습니다.
5. **CpsMark+는 "time-shared compositions"를 반박한다.** `archetype-plan.md:69`는 창작 프로그램이 시간을 나눠 쓰는 조합이라는 주장에 `cpsmark-tbench23:table-4`를 달았는데, Table 4는 작업별 하드웨어 민감도(GPU/CPU/저장장치) 표입니다. 그리고 K2 C-cpsmark-6은 저장소가 인용한 "1.77×"가 Table 4가 아니라 Table 5의 CC 모듈 수치라고 `MISATTRIBUTED` 판정했습니다.
6. **`chang-chi21`의 세부.** K4는 "~8 %가 10개 넘는 탭을 열었다"는 `SUPPORTED`(정확히는 MTurk가 아닌 참가자 중 7.8 %), "Article 149"는 `UNVERIFIABLE`, "fatter modern tail"(현대의 탭 분포 꼬리가 더 두껍다)은 우리 해석(`OURS`)으로 판정했습니다. `chang-chi21`은 어떤 값도 받치지 않게 되었고, 9.15(2026-10-16)에서 registry와 `references.md`를 떠났습니다.

## 4.6 측정 감사의 X 항목

측정 감사(`meas-report.md`)는 Phase 2의 측정 캠페인(2026-08-28의 `cli:3`, `gui:2`, `names:1`)을 재현하고 방법을 들여다봤습니다. 그 결과 X(불일치)로 분류된 열여섯 항목 가운데 데이터셋에 가장 크게 닿은 것들을 적습니다.

- **X1 compiler "child"는 compiler 계열 프로세스였다.** build 하나에 약 11.9k개 = gcc 약 2,990 + cc1 2,970 + as 2,950 + fixdep 2,890 + 기타 약 110, 번역 단위 하나에 약 네 개. cc1이 compiler CPU의 99 %를 쓰는데, "child 하나의 CPU"를 넷으로 나눠 계산했으니 cc1 하나의 CPU가 약 4배 작게 잡혔습니다. heads-up memo는 이것을 이렇게 요약했습니다: "compiler 'child'가 cc1 하나가 아니라 번역 단위당 process 네 개쯤(gcc·cc1·as·fixdep)이라 cc1 하나의 CPU가 약 4배 작게 잡혔어요."
- **X2 `disk_wait` 3,600 µs는 disk 대기를 잰 값이 아니었다.** cold build와 warm build의 수명 중앙값 차이(103,397 − 99,801 = 3,596 µs)였고, 그 차이는 warm build 자체의 퍼짐(76.9–105.7 ms) 안에 있었습니다.
- **X3 voluntary context switch를 main thread만 셌다.** **context switch**(CPU가 한 스레드에서 다른 스레드로 넘어가는 일; 스레드가 스스로 잠들어 넘기면 voluntary, 빼앗기면 nonvoluntary)를 `/proc/<pid>/status`에서 읽었는데, 커널은 그 값을 main thread 것만 보여 줍니다(`fs/proc/array.c` v6.17). 반면 CPU 시간은 모든 스레드를 합한 값이었습니다. 그래서 "wake 하나당 CPU"가 다중 스레드 프로그램에서 부풀었습니다.
- **X4–X7 workflow가 그 단계 이름이 말하는 행동을 만들지 않았다.** Element Desktop은 renderer 프로세스를 하나도 띄우지 않았고(X4), Chromium의 파일 탭 10개는 약 0.35 s 안에 renderer가 종료되었으며(X6), tracker는 300 s 동안 색인을 하지 않았습니다(X7, miner가 쓴 CPU 30–250 ms).
- **X8, X9 샘플링 단위.** `per-iteration`으로 선언한 퍼짐이 실제로는 프로세스 사이, 반복 사이의 퍼짐이었고(X8), 데몬 burst 값은 51개 중 CPU tick이 0이 아닌 29개에서만 계산되었습니다(X9).
- **X11 network-bulk의 "runner 링크를 포화시킨다"는 측정된 적이 없다.** download는 0.6–4.7 s였고 처리량은 기록되지 않았습니다.
- **X12 `dispatch_overhead`는 비율의 평균을 `median_us`로 저장했다.**
- **X14 이름 검증이 주장보다 약했다.** `tracker-miner-fs-3`은 **comm**(커널이 프로세스마다 저장하는 실행 파일 이름, 최대 15자)으로 한 번도 관찰되지 않았습니다(잘린 `tracker-miner-f`로만 보임). 카탈로그 이름 자체가 관찰되지 않았는데 `runtime` 등급을 준 경우가 있었습니다.
- **X16 `tar -cf /dev/null`은 파일 내용을 읽지 않는다.** GNU tar는 출력이 `/dev/null`이면 내용을 읽지 않으므로(`file_dumpable_p`, `dev_null_output`), "read stream"의 duty라던 값이 사실 읽기를 하지 않은 단계의 값이었습니다.

이 항목들은 두 갈래로 처리되었습니다. 도구가 실제로 일어난 일에 대해 틀린 숫자를 내는 결함(X1, X3, X5, X9, X12, X14)은 9.3이 고쳤고, 도구가 재지 않는 양이나 단계가 행동을 만들지 않는 설계 결함(X2, X4, X6, X7, X8, X11, X16)은 연구 조각으로 넘겨졌습니다(5장).

## 4.7 이 검증이 남긴 방법

2026-09-13 검증의 결과물 가운데 가장 오래 남은 것은 개별 판정보다 **방법**입니다. 그 뒤의 모든 연구 조각이 같은 모양을 따랐습니다.

- 주제를 중립적으로 만들어 저장소의 숫자를 감춘다(`topics.md` → 각 조각의 `search/input.md`).
- 사본을 내려받아 SHA-256과 함께 기록한다(각 조각의 `sources/`, gitignored).
- 원문 구절을 위치와 함께 적는다(각 조각의 `search/S1–S4`).
- 판정 어휘를 고정한다(scope card가 그대로 씀). 9.11의 scope card는 여기에 `NOT READ`("an item 9.1 never read against its source")를 더했습니다. 9.1의 주장 목록이 `docs/memos/`, `harness/`, `docs/harness/`를 건너뛰었기 때문입니다.

---

# 5장 · 검증을 저장하고 도구를 고치다: 9.1과 9.3

이 장은 "2026-09-13 검증의 결과물은 어디에 어떻게 남았고, 측정 도구의 결함은 어떻게 고쳤는가"라는 질문에 답합니다. Phase 9 spec decision 6은 연구 조각을 시작하기 전에 이 두 일을 먼저 하도록 정했습니다. 연구 조각이 검증 기록에서 할 일 목록을 뽑아야 하고, 고친 도구로 다시 재야 하기 때문입니다. 실행 순서는 TODO에 "9.1 ∥ 9.2 ∥ 9.3 first → 9.4–9.12 in parallel, after 9.1 and 9.3"로 적혀 있습니다.

## 5.1 9.1: 검증 기록을 저장소에 남기기

9.1의 spec(`_dev/docs/spec/jioh/task-9.1-verification-records.md`)은 phase spec이 남긴 열린 자리("The format and location of the verification records, and whether source copies are kept")를 여섯 결정으로 채웠습니다.

1. **위치.** 기록은 `_dev/research/jioh/2026-09-13-verification/`에 둡니다. 기록된 이유: "`_dev/research/jioh/` is the space for research files, and later research gets its own dated sibling folders." 연구 파일의 자리가 이미 있고, 나중 연구는 날짜를 붙인 형제 폴더를 갖는다는 것입니다. 실제로 9.3의 재분석은 `2026-09-13-meas-reanalysis/`라는 형제 폴더에 들어갔습니다.
2. **커밋하는 것.** 텍스트 기록과 감사 스크립트, 그 스크립트의 텍스트 출력과 작업 데이터.
3. **로컬에만 두는 것.** 출처 사본(PDF, 저장소 clone 등)과 원자료 측정 데이터는 같은 폴더 안에 두되 gitignore합니다. 기록된 이유는 없습니다.
4. **names:2 artifact.** 단 하나의 예외로, `meas-ci:names:2`(Actions run 34466009254)의 artifact 사본은 기록과 함께 커밋합니다. 이 run의 artifact는 어떤 release에도 없었고 2026-12-09에 만료되기 때문입니다(이 만료 날짜는 phase spec decision 6에 적혀 있습니다). 영구 보존 장소는 9.3에 맡겼습니다.
5. **경로 외에는 고치지 않고 옮긴다.** 2026-09-13 세션의 임시 폴더를 가리키던 경로만 새 폴더의 경로로 바꾸고, "passages, locators, verdicts and the known input errors that the comparisons already correct stay as they were." 비교 단계에서 이미 바로잡은 입력 오류까지 그대로 둡니다. 기록은 기록이기 때문입니다.
6. **색인.** 폴더에 짧은 색인을 둡니다. 커밋된 기록마다 무엇을 다루는지, gitignore된 로컬 폴더마다 어디서 왔는지. 그것이 폴더의 `README.md`이며, 4.1절의 구조도는 그 README를 따른 것입니다.

> **코드로.** 폴더에는 기록 문서(`claims.md`, `topics.md`, `bib.md`, `inputs/`, `reads/`, `compare/`, `meas-report.md`, `compiled-numbers-report.md`)와 함께 compile된 숫자 감사의 스크립트들(`analyze.py`, `extra.py`, `deliverable.py`, `pairs.py`, `mlfq_media.py`, `misc_checks.py`, `dump.py`)과 출력(`analysis.txt`, `single.txt`, `single_f.txt`, `native_f.txt`)이 있습니다. README는 "The scripts read the repository at its absolute path on the home machine"이라고 적습니다. 즉 이 스크립트들은 다른 기계에서 그대로 돌지 않습니다. `r01_xsim.py`와 `xsim.py`는 interbench의 `periodic_schedule()`과 `emulate_x()`를 이상적인 기계에서 흉내 낸 모델이고, R01이 그것을 인용합니다. 로컬 전용(gitignored)은 `sources/`(읽은 원본 사본), `meas/release/`(release `meas-ci-2026-08-28`의 zip 넷), 그것을 푼 폴더들, Linux v6.17의 `fs/proc/array.c`와 GNU tar의 `create.c`입니다.

## 5.2 9.3: 측정 도구를 고치고 한 번만 다시 분석하기

9.3의 spec(`_dev/docs/spec/jioh/task-9.3-measurement-tools.md`)은 측정 감사의 결함(`meas-report.md`의 #1–#16)을 다룹니다. 일곱 결정의 요지는 이렇습니다.

**결정 1, names:2를 release에.** names:2 artifact를 release `meas-ci-2026-08-28`의 asset으로 더하고, 같은 편집에서 release의 제목과 설명을 바로잡습니다. 요약은 cli:1이 아니라 cli:3에서 나왔고, names:2가 더해졌으며, cli:1은 `system-daemon`이 인용한다는 것. "Publishing is confirmed with 인지오 first." 공개 release를 바꾸는 일이므로 먼저 인지오의 확인을 받습니다. 지금 이 release의 제목은 "meas-ci raw data: cli:3, gui:2, names:1, names:2"입니다(`gh release list`로 확인).

**결정 2, 고치는 결함.** 기준은 "Where a tool reports a wrong number for what actually ran, it is fixed", 곧 실제로 돈 것에 대해 틀린 숫자를 보고하는 도구는 고칩니다.

| 도구 | 결함 | 고친 내용 |
|---|---|---|
| `proc_sampler.py` | #3 voluntary context switch를 main thread만 셈 | `--ctxt`일 때 `/proc/<pid>/task/<tid>/status`에서 스레드마다 `tctxt` {tid: [voluntary, nonvoluntary]}를 함께 기록; `analyze.py`가 있으면 스레드별 증분을 합산 |
| `verify_names.py` | #14 검증 등급 논리와 15자 comm 잘림 | `runtime` 등급은 카탈로그 이름 자체가 관찰될 때만(comm이 15자로 자른 이름과 같거나 argv0의 basename이 이름과 같음); `/sbin/`도 binary로 셈; snap stub 스크립트는 binary가 아님; binary 없는 패키지는 `package-no-binary` |
| `analyze.py` | #1 compiler 계열을 compiler child로 취급 | child는 `cc1`(`CHILD_NAMES`), 계열은 따로 보고 |
| `analyze.py` | #5 Chromium renderer 집합 | 자기 `lifecycle.log` 줄에 `--type=renderer`가 있는 pid만 |
| `analyze.py` | #9 fit이 0 값을 버림 | 0은 log fit에서 빼되 조용히 버리지 않음: `n_nonpositive`, `median_all_us`를 함께 보고 |
| `analyze.py` | #12 `dispatch_overhead`의 나눗수 | `make`의 CPU를 `make` 자신이 fork한 수로 나눔 |

**결정 3, 넘기는 결함.** 어떤 도구도 재지 않는 양 — I/O 대기(#2), wake마다의 분포(#8), 네트워크 처리량(#11) — 과, 단계 이름이 말하는 행동을 만들지 못한 workflow 설정 — Element의 renderer 없음(#4), 탭이 로드되지 않음(#6), tracker가 색인하지 않음(#7), `tar -cf /dev/null`이 내용을 읽지 않음(#16) — 은 여기서 고치지 않고, 현재 도구의 알려진 한계로 기록해 연구 조각에 넘깁니다. 이유는 결정의 구분 자체에 있습니다. 고칠 수 있는 것은 "계산이 틀린 것"이고, 넘기는 것은 "애초에 재지 않았거나 잘못된 것을 잰 것"이라 계산을 고쳐서는 해결되지 않습니다.

**결정 4, 한 번의 재분석, 새 CI run 없음.** "The fixed analyzer is run once on the raw data of release `meas-ci-2026-08-28`. No new measurement runs."

**결정 5, 재분석의 위치.** 출력은 `_dev/research/jioh/<date>-meas-reanalysis/`에 두며 "`dataset/` is unchanged." 고친 요약이 데이터셋에 들어가지 않는다는 뜻입니다. 데이터셋의 값은 연구 조각들이 정합니다.

**결정 6, 완료 확인.** "Every fixed number agrees with the audit's independent computation where one exists; every field no fix touches is byte-identical to the current `dataset/meas/summary.json`. The `proc_sampler.py` and `verify_names.py` fixes each pass a test on a constructed case." 고친 숫자는 감사가 독립적으로 계산한 값과 일치해야 하고, 고치지 않은 필드는 바이트까지 그대로여야 합니다. 리팩터링 후 회귀 테스트를 돌리는 것과 같은 생각입니다. 바꾸려던 것만 바뀌고 나머지는 하나도 바뀌지 않았음을 보입니다.

**결정 7, 한계 기록.** 재분석 폴더의 색인은 넘긴 한계마다 영향받는 파라미터와 담당 조각을 적습니다.

### 결과

재분석 폴더(`_dev/research/jioh/2026-09-13-meas-reanalysis/`)의 `comparison.md`는 `compare.py`가 만들며, 완료 확인이 실패하면 0이 아닌 값으로 끝납니다. 완료 확인의 결과는 두 줄입니다.

- "Untouched fields: 735 of 1083; all byte-identical."
- "Audit agreement: 78 of 78 figures agree."

그리고 값이 움직인 필드들입니다. 대표적인 것만 적습니다.

| 필드 | 고친 결함 | 전 | 후 | 비 |
|---|---|---|---|---|
| `compiler_lifetime_median_us` (중앙값) | #1 | 99,801 | 840,515 | 8.42× |
| `compiler_children` (중앙값) | #1 | 11,883 | 2,964 | 0.25× |
| `compiler_cpu_mean_us` (중앙값) | #1 | 89,997 | 358,103 | 3.98× |
| `compiler_life_mean_us` (중앙값) | #1 | 625,335 | 1,225,528 | 1.96× |
| `make_dispatch_us` (중앙값) | #12 | 234 | 474 | 2.03× |
| `fork_rate_hz` (중앙값) | #12 | 24.2 | 11.9 | 0.49× |
| `chromium/procs` | #5 | 50 | 3 | 0.06× |
| `daemons/work/p90_us` | #9 | 280 | 333 | 1.19× |

읽는 법을 하나 덧붙입니다. `compiler_children`이 11,883에서 2,964로 줄어든 것은 프로세스가 줄었다는 뜻이 아니라, "child"를 cc1 하나로 정의하니 cc1의 개수가 그만큼이라는 뜻입니다. 같은 build에서 compiler 계열 프로세스의 총수는 별도 필드 `compiler_family_exits`로 11,883(11,835–11,914)이 남았습니다. 그리고 cc1 하나의 CPU는 약 4배, 수명은 약 8배로 커졌습니다. 1장과 4장에서 본 "cc1 하나의 CPU가 약 4배 작게 잡혔다"가 숫자로 확인된 것입니다.

이 움직인 값에 기대던 archetype 파라미터는 `compiler-child`의 `cpu_burst`, `cpu_tail`, `disk_wait`, `build-orchestrator`의 `dispatch_overhead`, `system-daemon`의 `wake_burst`, 그리고 유휴 Chromium renderer에 대한 notes였습니다. 결정 5에 따라 이 값들은 데이터셋에 넣지 않았습니다. 대신 9.6(컴파일), 9.8(브라우저와 통신), 9.9(데몬과 세션)이 같은 대상을 고친 도구와 새 방법(한 CPU에 고정, 같은 CPU 모델만)으로 처음부터 다시 쟀습니다. 9.3의 재분석은 "어디가 얼마나 틀렸었나"를 보여 주는 기록이고, 데이터셋의 값은 그 뒤의 새 캠페인들에서 왔습니다.

넘겨진 한계 표(README의 "Known limitations of the current tools")는 각 한계와 그 담당 조각을 적습니다. 예를 들어 "No instrument measures I/O wait (#2)"는 9.6과 9.7, "Element starts no renderer process (#4)"는 9.8, "The tracker miner never indexes the corpus (#7)"는 9.7, 그리고 "names:1 and names:2 were produced by the pre-fix level logic"은 9.10에 넘겨졌습니다.

`dataset/meas/summary.json`은 9.3 결정 5대로 바뀌지 않았고, 데이터셋의 어떤 값도 이 파일에서 오지 않았습니다. 2026-10-10 감사가 "`dataset/meas/summary.json` orphaned pre-rebuild analysis"라고 적었고, 인지오가 2026-10-16에 지우기로 정했습니다(9.15 작업 목록 W-0784). 어떤 도구도 이 파일을 읽지 않았고(개발 이력의 비교 스크립트 하나만), 어느 manifest의 입력도 아니었습니다. 파일은 9.15의 rebuild 커밋 `37c2e233`(2026-10-16)에서 지워졌고, 그 앞의 커밋에서 읽을 수 있습니다. `dataset/README.md`의 `meas/` 줄은 이제 `names/`와 `streams/`만 적습니다. 이 파일을 인용하는 memo들은 그 시점의 기록으로 그대로 둡니다.

## 5.3 같은 시기의 팀 소통: heads-up memo

9.2는 9.1, 9.3과 나란히 진행되었고, 그 결과가 `_dev/archive/2026-09-13-dataset-rebuild-heads-up.md`(한국어)입니다. 이 memo는 검증 결과를 팀의 언어로 옮겼습니다. 측정 쪽으로는 "compiler 'child'가 … cc1 하나의 CPU가 약 4배 작게 잡혔어요. `disk_wait`은 disk 대기를 잰 값이 아니고, voluntary context switch는 main thread만 셌어요."라고 썼고, 무엇이 바뀌고(archetype 값, timeline 구성, 측정 도구, 데이터셋 위의 결정들) 무엇이 그대로인지(프로그램들의 입출력 형식)를 알렸습니다.

---

# 6장 · 우리가 직접 잰다: CI runner 위의 측정 캠페인

이 장은 "`meas-ci`란 무엇이고, 측정 job 하나는 무엇을 왜 하며, 그 결과가 어떻게 숫자가 되는가"라는 질문에 답합니다. 1.3절에서 본 것처럼 library 숫자의 99 %가 `meas-ci`에서 왔으므로, 이 장치를 이해하는 것이 곧 데이터셋 대부분의 근거를 이해하는 것입니다.

## 6.1 `meas-ci`의 내력

**`meas-ci`**는 이 프로젝트가 GitHub Actions의 hosted runner 위에서 실제 프로그램을 돌리며 scheduler 수준의 행동을 잰 측정이고, 동시에 그 측정을 가리키는 출처 id입니다. **campaign**(캠페인)은 한 측정의 모든 반복을 묶은 단위이며, `meas-ci:<workflow>:<첫 batch를 띄운 날짜>`로 태그됩니다.

이 장치는 두 단계를 거쳐 지금 모양이 되었습니다.

**Phase 2(2026-08-28)의 첫 캠페인.** 2026-08-26의 grill D6은 "meas-ci adopted with the trust-scoping package"를 정했습니다. 원문은 "CI-runner measurement supports structural/shape claims only (fork structure, counts, lifetime shapes, periods, heartbeat rates, comm strings); machine-relative absolutes … are recorded with the runner spec and rank as 'convention informed by measurement', never desktop truth. Each workflow runs N times and reports spread. Framing: characterization of software behavior, never desktop-performance measurement." CI 측정은 구조와 모양에 대한 주장만 받치고, 기계에 따라 달라지는 절대값은 runner 사양과 함께 기록하되 "측정으로 정보를 얻은 관례" 등급으로 둔다는 것입니다. 같은 날 D8은 팀원의 실제 데스크톱에서 재는 "meas-live"를 연구에서 뺐습니다. 기록된 이유는 "No teammate Linux desktops known; a standing 'validate later' conditional would leave published results provisional"입니다. 이에 따라 task 2.6(`_dev/docs/spec/jioh/task-2.6-meas-ci.md`)이 두 보조 도구(netlink proc event로 프로세스 생성·종료를 잡는 tracer와 1 s 주기의 `/proc` sampler), "artifacts only, CI never writes to the repo", "N=5 matrix, dispatch-only", run 번호 태그(`meas-ci:<workflow>:<run>`)를 정했습니다. CLI workflow는 kernel defconfig build(`make -j8`)와 같은 소스 트리 위의 `tar`/`xz`, `rsync`, `updatedb`, `clamscan`, 그리고 kernel 소스 download를 `network-bulk` 측정으로 겸했고, GUI workflow는 Xvfb 위의 Chromium과 Element Desktop을, names workflow는 ubuntu/fedora/archlinux 컨테이너에서 프로세스 이름을 확인했습니다. 그 결과가 release `meas-ci-2026-08-28`과 `dataset/meas/summary.json`입니다(뒤의 것은 9.15가 2026-10-16에 지웠습니다, 5.2절).

**Phase 9의 다시 짓기.** 4장과 5장에서 본 감사가 이 첫 캠페인의 결함을 드러냈고, Phase 9의 연구 조각들은 측정 방법을 크게 바꿨습니다. 가장 큰 변화 넷을 순서대로 적습니다.

1. **runner의 절대값을 출처 주장으로**(9.5 D10, 2026-09-14). 위의 "convention informed by measurement" 등급을 버리고, 측정값을 "a source claim whose source is the run (`meas-ci:<workflow>:<run>`) and whose scope and population are the recorded runner spec and the pinned application version"으로 올렸습니다. 이유는 3.6절에서 본 대로입니다.
2. **CPU 하나에 고정**(9.5 follow-ups spec decision 2–3, 2026-09-16; 9.5 D21). "The observation is the application on one CPU. A measured archetype's observation is the application's process tree pinned to one CPU, matching the simulator's single lane." simulator는 CPU 하나(lane 하나)를 흉내 내는데, 4 vCPU runner에서 재면 프로그램의 스레드들이 병렬로 돌아 버리기 때문입니다(9.5 D21의 WHY가 가리키는 H1).
3. **CPU 모델 하나만**(9.6 D10–D11, 2026-09-18). machine gate로 AMD EPYC 7763이 아닌 runner는 아무것도 재지 않고 끝냅니다(6.2절).
4. **반복을 규칙이 정할 때까지**(9.6 D10–D11, 9.5 D26, D29, D30). "N=5" 대신, 모든 값이 정밀도 기준을 만족할 때까지 한 번씩 반복을 더합니다(7장). 그래서 캠페인이 여러 run에 걸치게 되었고, 태그가 run 번호에서 캠페인 날짜로 바뀌었습니다(9.5 D27).

2026-09-19에는 이 규칙들을 모든 캠페인이 공유하는 문서로 묶었습니다. `_dev/research/jioh/measurement-campaign-workflow.md`이며, 첫 줄이 "How a domain slice obtains the values its archetypes carry from a measurement on a GitHub-hosted runner: one CPU model, repeats added until the stability rule holds"입니다. 이 장과 7장은 대부분 이 문서를 풀어 쓴 것입니다.

## 6.2 무대: "이 소프트웨어, 이 기계"

workflow 문서의 첫 절 "What a measured value is"는 측정값이 무엇인지를 이렇게 정합니다.

- **This software on this machine** (9.5 D10): "one observation, pinned to one CPU of a 4-vCPU `ubuntu-24.04` runner (9.5 D21), its runner spec written into the archetype's scope."
- **One CPU model: the AMD EPYC 7763.** "A hosted runner guarantees a shape, not a processor; each job is an independent draw from several models, and one core of another model differs by a different factor per program (9.6: a Xeon Platinum 8573C ran `cc1` at 0.72× and `fixdep` at 0.50× the EPYC's time). … A job on any other model measures nothing."

무대를 구체적으로 그리면 이렇습니다.

```
 GitHub-hosted runner  (ubuntu-24.04, 4 vCPU; kernel은 캠페인의 날짜에 따라 다름)
 ┌──────────────────────────────────────────────────────────────────────────┐
 │  CPU 0, 1, 2  (harness CPUs)                 CPU 3  (measured CPU)        │
 │  ─────────────────────────────               ───────────────────────────  │
 │  perf sched record (전체 CPU를 기록)             측정 대상 프로그램의 process tree │
 │  taskstats listener                           (taskset으로 고정; 자식과 스레드도  │
 │  Xvfb (가상 X 서버, 1280×800)                    상속)                       │
 │  xdotool로 키 입력 재생, 스크린샷                 runner 자신의 agent 프로세스가    │
 │  page server, SMTP peer, Matrix homeserver     이 CPU를 함께 씀(scope에 명시)   │
 │  setup: 설치, 데이터 내려받기, 캐시 데우기                                         │
 └──────────────────────────────────────────────────────────────────────────┘
   CPU 모델이 AMD EPYC 7763이 아니면: machine_gate가 report에 gate=wrong-machine을 쓰고
   설치도 측정도 하기 전에 exit 0  →  "반복"이 아님
```

runner의 kernel은 GitHub이 바꾸므로 캠페인마다 다르고, 각 entry의 scope가 자기 것을 적습니다. 세 시기가 있습니다.

| 캠페인 | kernel | transparent huge pages |
|---|---|---|
| 2026-09-18부터 2026-10-05까지의 값 | `6.17.0-1022-azure` | `always`(image의 기본값) |
| 11.3의 재측정 `meas-ci:background:2026-11-20` | `7.0.0-1017-azure` | image의 기본값은 `madvise`; job이 재기 전에 `always`를 씀 |
| `meas-ci:background:2026-12-27` | `7.0.0-1020-azure` | job이 `always`를 씀 |
| `meas-ci:interactive:2026-12-27`, `meas-ci:interactive:2026-12-27b` | `7.0.0-1020-azure` | 캠페인의 기록이 적지 않음. `campaign/run.sh`는 이 설정을 바꾸지 않음 |

**transparent huge pages**는 커널이 작은 메모리 쪽 여럿을 큰 쪽 하나로 묶는 기능이고, 데스크톱 kernel의 기본값은 `madvise`(프로그램이 청할 때만)입니다. 이 설정이 값을 얼마나 바꾸는지는 학습 job 하나에서만 쟀습니다(CPU 1.144배, 9.10 D88). kernel이 바뀐 뒤에는 이전 kernel에서 잰 entry 둘을 다시 돌려 견주었습니다. 무인 업그레이드의 CPU는 −0.3 %(95 % 구간 −4.3 – +3.8 %), Déjà Dup의 백업은 −0.6 %(−1.4 – +0.2 %)로 차이가 보이지 않았습니다(`measurement-campaign-record.md`, 14.8의 절). 반면 GIMP의 unsharp mask는 `7.0.0-1017-azure`에서 반복 평균 2,823–2,861 ms로 이전의 2,342–2,396 ms보다 길었고, 그래서 그 반복들은 묶지 않고 증거로만 남겼습니다.

몇 가지 낱말을 풀어 둡니다.

- **vCPU**: 가상 머신에 할당된 가상 CPU 하나. runner는 4개를 갖습니다(`gh-hosted-runners`: "processor 4, memory 16 GB, storage (SSD) 14 GB").
- **pin(고정)**: 프로세스가 특정 CPU에서만 돌도록 제한하는 것. `taskset -c 3 <cmd>`처럼 씁니다. 자식 프로세스와 스레드는 이 제한을 물려받습니다.
- **Xvfb**: 실제 화면 없이 메모리 안에서 도는 X 서버. GUI 프로그램을 화면 없는 runner에서 띄울 수 있게 해 주지만, 화면 주사율(vsync)도 GPU도 없습니다.
- **`perf sched record`**: Linux의 `perf` 도구로 scheduler 사건(누가 언제 CPU에 올라가고 내려갔는지, 누가 누구를 깨웠는지)을 기록하는 명령. 이 캠페인들은 `-k CLOCK_MONOTONIC`으로 단조 시계를 쓰고, 기록을 `perf sched timehist`로 읽습니다.
- **taskstats**: 프로세스(정확히는 스레드)가 끝날 때 커널이 넘겨주는 회계 기록(user/system CPU, 경과 시간, 부모, comm, block I/O 지연, nice, scheduling policy 등)을 netlink로 받는 장치. `dataset/tools/meas/build/taskstats_listen.c`가 받습니다. 9.6 D3의 기록된 이유는 "Each process's CPU is observed twice, as summed run times and as exit accounting, so the instruments check each other and the tracing overhead, unquantified in any source, is bounded from the comparison"입니다. 두 장치가 같은 CPU를 서로 다른 방식으로 세므로 서로를 검산합니다.

> **왜 이렇게 정했나.** 한 CPU 모델만 받는 규칙은 9.6 D10(2026-09-18)에서 왔습니다. 9.6의 첫 다섯 반복이 EPYC 7763 네 번과 Intel Xeon Platinum 8573C 한 번에 떨어졌는데, `cc1` 프로세스당 CPU가 Xeon에서 269 ms, EPYC에서 358–392 ms였습니다. 기록은 이 차이를 "GitHub-hosted runners guarantee the shape, never the processor"라고 적고, 근거로 RunsOn의 30일 표본(같은 `ubuntu-24.04` 라벨에 Xeon 6973P-C와 Platinum 8573C가 섞이고 Passmark 단일 스레드 중앙값이 26 % 차이)을 듭니다. EPYC 7763을 고른 이유는 "the most frequent model in the project's recorded draws: 26 of 56 jobs"입니다. 이 선택이 문헌의 권고를 거스른다는 것도 기록되어 있습니다. `maricq-osdi18`은 공유 환경에서 "run many more repetitions, run on many different VMs and at different times"를 권하는데, 이 프로젝트는 비교 가능성을 위해 한 모델을 붙잡았고, 그래서 "every value is one CPU model's over one period, a stated limitation of the library's precision"이라고 적었습니다.

> **코드로.** `dataset/tools/meas/machine_gate.sh`는 `/proc/cpuinfo`의 첫 `model name`을 읽어 원하는 부분 문자열(`EPYC 7763`)을 포함하는지 봅니다. 각 family의 `run.sh`는 `runner_spec.py > spec.json` 직후 이것을 source해, 다른 모델이면 `gate=wrong-machine`과 `machine.model`을 report에 쓰고 exit 0으로 끝냅니다. job이 "실패"가 아니라 "성공적으로 아무것도 안 함"으로 끝나는 것이 요점입니다. `dataset/tools/meas/pin.sh`는 측정 대상을 마지막 CPU(`MEAS_CPU`)에, harness를 나머지(`MEAS_HARNESS_CPUS`)에 고정하는 함수(`pin_load`, `pin_harness`, `pin_self_harness`)를 줍니다.

## 6.3 workflow와 trigger 파일

측정 job은 `.github/workflows/meas-*.yml`로 정의되며, 각 workflow는 대응하는 trigger 파일이 바뀌는 push로 시작됩니다. push로 시작하는 측정 workflow는 모두 `jioh/dataset-rebuild` 브랜치(Phase 9가 일한 곳)의 push를 받고, `meas-background.yml`과 `meas-interactive.yml`은 `main`의 push도 받습니다. Phase 9 뒤에 값을 담은 캠페인은 이 둘에서 돌았습니다.

| workflow | trigger 파일 | 무엇을 재나 | 처음 쓴 조각 |
|---|---|---|---|
| `meas-interactive.yml` | `.github/campaign.json` | 상호작용 프로그램(LibreOffice Writer, VS Code, Thunderbird, Chrome, GIMP, Kdenlive); 14.8과 14.9의 `code-terminal`, `code-terminal-typed`(내장 터미널에 build가 출력하는 동안의 VS Code) | 9.5 |
| `meas-playback.yml` | `.github/campaign.json` | 재생과 통화(mpv 비디오, mpv 오디오, WebRTC 통화) | 9.5 |
| `meas-build.yml` | `.github/campaign-build.json` | kernel build와 일괄 프로그램 | 9.6 |
| `meas-background.yml` | `.github/campaign-background.json` | borg, 7-Zip, SteamCMD; 9.10의 upgrade, dkms, tracker, mnist, handbrake, kdenlive export, dejadup; 14.8의 typed-upgrade, typed-kernel, backup-now, apt-daily, snap-refresh | 9.7, 9.10, 14.8 |
| `meas-desktop.yml` | `.github/campaign-desktop.json` | 숨은/보이는 Chrome renderer, Element, Steam client; 9.10의 chrome-tabs, launch | 9.8, 9.10 |
| `meas-session.yml` | `.github/campaign-session.json` | 유휴 Ubuntu 데스크톱 세션의 GNOME Shell, PipeWire, systemd, dbus | 9.9 |
| `meas-costs.yml` | `.github/campaign-costs.json` | 커널 context switch 비용, LLM 구조화 응답 지연(archetype 아님) | 9.12 |
| `meas-long-probe.yml` | `.github/campaign-long-probe.json` | 긴 단계 탐침(launch 작업이 끝나는가, 되풀이되는가) | 9.5 |
| `meas-probe.yml` | (push) | runner가 무엇을 돌리고 볼 수 있는가 — "Never a measurement" | 9.5 |
| `meas-names.yml` | (dispatch) | 세 배포판 컨테이너에서 프로세스 이름 확인 | Phase 2 |
| `meas-sched.yml` | (push) | runner 커널의 scheduler 설정값 읽기 — "A configuration read, not a workload measurement" | 9.11 |

trigger 파일은 실행할 프로그램, 반복 번호(모든 프로그램에 같은 목록이거나 프로그램별 목록), CPU 모델, 모드(`dry`, `probe`, `full` 등)를 담습니다. 예를 들어 지금 `campaign-background.json`은 `"mode": "full"`, `"cpu_model": "EPYC 7763"`, `"apps": ["apt-daily"]`, `"repeats": {"apt-daily": [191, …, 250]}`, `"attempt": 302`입니다. 마지막으로 바꾼 것은 14.8의 캠페인이 `apt-daily`의 반복을 더한 push입니다(`62dd79b6`, 2026-12-27). workflow 문서는 "nothing else [starts runs]"라고 못박고, "The workflows have no concurrency group: a new push never cancels a run in flight"라고 덧붙입니다. 새 push가 진행 중인 측정을 취소하지 않습니다.

웹 개발의 CI matrix와 같은 구조입니다. plan job이 trigger 파일을 읽어 `(app, repeat)` 조합의 matrix를 만들고, run job이 조합마다 runner 하나를 받아 `run.sh <app> <repeat> <mode>`를 실행하고, 결과 폴더를 `meas-<family>-<app>-r<k>-<mode>`라는 이름의 artifact로 올립니다. 조합 하나가 runner 하나이므로 각 반복은 **새 runner 위의 독립된 job**입니다. 이것이 7장의 "반복의 단위"가 됩니다.

## 6.4 도구 상자 `dataset/tools/meas/`

`dataset/tools/meas/README.md`가 이 폴더의 지도입니다. 하위 폴더와 맨 위 도구마다 그 캠페인 family, 단계(run, analysis, pool, fold-in), 입구를 적고, 각 도구가 무엇을 하는지는 그 도구의 docstring이나 머리 주석에 맡깁니다(이 권을 쓰며 각 파일 머리를 읽었습니다). 공용 도구와 family 폴더를 나눠 정리합니다.

| 파일/폴더 | 역할 |
|---|---|
| `machine_gate.sh`, `pin.sh`, `phase.sh` | CPU 모델 확인, CPU 고정, 단계의 시작과 끝 기록 |
| `runner_spec.py` | runner 사양을 `spec.json`으로 기록. docstring: "Record the runner spec: a measured value is a source claim scoped to the runner this record describes, not a downgrade to convention (9.5 D10, D26)." 측정값은 runner로 범위를 정한 출처 주장입니다(6.1절) |
| `stability.py` | 모든 캠페인이 공유하는 stability rule(7장): `TOLERANCE = 0.05`, t 배수 `t975`, `stability`, `ratio_stability` |
| `stopping.py` | 멈춤 규칙을 관찰된 퍼짐에서 모의실험(9.5 D88) |
| `distribution.py` | 측정 분포를 표로 만드는 방법: 열 개 분위수 p1…p99.9, 최솟값과 최댓값, 열한 구간의 평균 |
| `stability_ledger.py` | library 전체의 stability ledger: 허용 오차를 통과한 값, 예외마다 담은 값, 가장 넓은 반폭(7.5절) |
| `burstiness.py` | 측정 wake 흐름과 표에서 compile된 흐름의 몰림 정도(dispersion) 비교(8.5절) |
| `windows.py` | 단계를 시간 창으로 나눠 읽기 |
| `control.py`, `control_report.py` | 추적 없는 대조군(untraced control) |
| `batch_fold_in.py` | 컴파일과 백그라운드 항목의 batch-loop 표를 pooled record에서 `archetypes.yaml`로; `--check` |
| `thread_fold_in.py`, `threads/` | 재생하는 entry의 기록된 thread를 원자료 release에서 stream 파일로(13.3): 반복마다 thread를 맞추고, 누가 누구를 깨웠는지의 사슬을 잇고, 이어 붙일 조용한 지점을 찾음; `--check` |
| `corrected.py` | 13.3이 고친 entry마다 scope와 notes가 적는 문장의 원본 |
| `verify_names.py`, `proc_sampler.py`, `analyze.py` | Phase 2의 이름 검증, `/proc` sampler, 분석기(9.3이 고침) |
| `campaign/` | 9.5 family(와 14.8, 14.9의 VS Code 캠페인): `run.sh`, `analyze.py`, `pool.py`, `fold_in.py`, `control.py`, `build_windows.py`, `slices.py`, `span_probe.py`, `wake_check.py` 등 |
| `build/` | 9.6: `run.sh`, `analyze.py`, `pool.py`, `shapes.py`, `taskstats_listen.c`, `train.py`, `clamav_db.sh` |
| `background/` | 9.7, 9.10: `run.sh`, `analyze.py`, `pool.py`, `nettrace.py`, `fileset.py`, `hippocamp.py`, `kdenlive_export.py`, `dejadup_*.py`, `upgrade-layer.txt`, `inputs.json`. 14.8: `started-jobs.sh`(시작 방식으로 이름 지은 다섯 job), `mechanisms.sh`(장치의 조사, 측정 아님), `backup_now_run.py`, `snap_refresh_run.py`, `modbuild.py` |
| `desktop/` | 9.8, 9.10: `run.sh`, `analyze.py`, `pool.py`, `fold_in.py`, `tabs.py`, `launch*.py`, `within_run.py` 등 |
| `session/` | 9.9: `run.sh`, `analyze.py`, `pool.py`, `fold_in.py`, `causes.py`, `census.py`, `upgrade_probe.py` 등 |
| `costs/`, `llm/` | 9.12의 costs 캠페인 |
| `loop/` | 개발 기계에서 캠페인을 돌리는 반복 도구: `launch.py`, `status.py`, `pool_runs.py`, `watch.py`, `cut_windows.sh` |
| `probe/` | runner 탐침과 입력 재생: `replay_stream.py`, `swell_streams.py`, `aalto_streams.py`, `appdefs.sh`, `feed.html`, `webrtc-loopback.html` 등 |
| `sched/` | 9.11: `classes.py`(스레드마다 scheduling policy와 nice 기록), `tunables.sh` |

데이터셋을 build하는 데 이 도구들을 돌릴 필요는 없습니다. 측정을 다시 하거나, pooled record에서 값을 다시 만들거나, 원자료에서 thread의 stream을 다시 만들 때 필요합니다. compile은 도구가 이미 쓴 결과, 곧 `archetypes.yaml`과 release에서 받은 stream을 읽습니다.

이 README는 9.15에서 생겼습니다. 인지오가 2026-10-16에 쓰기로 정했고(9.15 작업 목록 W-0751), docstring이 말하지 않는 것을 주장하지 않는 지도로 쓰였습니다.

## 6.5 job 하나가 하는 일

family마다 세부는 다르지만, job 하나의 뼈대는 같습니다. `background/run.sh`의 머리 주석이 가장 간결하게 적습니다. "Every measured phase is one command pinned to the measured CPU (pin.sh, phase.sh MEAS_PIN=load), observed over the whole phase from the harness CPUs by `perf sched record -a` — with the exec rows that name each process's program — and a taskstats listener registered on the measured CPU. … Setup — the set fetched, extracted and verified, warmed, changed and restored, the older build staged — runs on the harness CPUs."

```
 1. spec.json 기록 (runner_spec.py)
 2. machine gate  ── 다른 모델 → gate=wrong-machine, exit 0 (끝)
 3. 설치와 준비 (harness CPU)       예: apt 패키지, 입력 데이터 내려받고 SHA-256 확인, 캐시 데우기
 4. 계측기 준비                      taskstats listener 컴파일, kernel.task_delayacct=1 등
 5. (settle)                       launch 작업이 끝날 때까지 기다림 — 프로그램마다 설계값
 6. 측정 단계들 (measured CPU)        phase.sh가 경계를 기록; perf sched record가 전체를 기록
 7. 결과 정리, report.json            반환 코드, 버전, 확인값
 8. artifact 업로드                  meas-<family>-<app>-r<k>-<mode>
```

**settle**(가라앉히기)은 프로그램을 띄운 뒤 측정을 시작하기 전까지 기다리는 시간입니다. workflow 문서는 "Steady behaviour starts after launch"라고 정하고, 이유를 9.5 D34에서 가져옵니다. 30 s settle로는 Chrome, Thunderbird, WebRTC 통화, VS Code가 launch나 ramp-up 작업을 측정 단계 안으로 가져왔고, 그 작업이 모든 반복에서 같은 지점에 "up to 20 times the steady CPU"로 나타났습니다. 그래서 settle은 프로그램마다 trace를 보고 정하며 design 꼬리표를 답니다. trace만으로 launch 작업과 되풀이되는 행동을 구분할 수 없으면 먼저 **long-phase probe**(긴 단계 탐침: settle과 아주 긴 측정 단계 하나만 돌려 보는 run, 반복이 아님)를 돌립니다(9.5 D35). 일화가 멈추면 settle을 그만큼 잡고, 되풀이되면 단계를 늘려 그 일화를 담습니다. 그 결과 `measurement-overview.md` §4가 적은 값들이 나왔습니다: "Chrome settles 420 s, Thunderbird 390 s, the call 210 s, Kdenlive 240 s before a 180 s idle phase", 그리고 VS Code의 유휴 단계는 시작에서 200 s 뒤부터 읽습니다.

## 6.6 trace가 숫자가 되는 방법: wake, run, gap, component, table

측정 단계의 trace는 "어느 스레드가 언제 CPU에 올라가 얼마나 있다 내려갔고, 누가 깨웠는가"의 긴 목록입니다. 이것을 데이터셋에 담는 길은 둘입니다.

- **기록된 thread를 그대로.** entry 18개가 측정에서 기록된 thread를 담고(`cpu-batch`는 `kdenlive_render`만), 파일은 그 가운데 17개를 재생합니다. 나머지 하나인 `compositor-shell`은 어느 파일에도 없습니다. thread 하나가 task 하나가 되고, 그 깨어남의 시각과 CPU가 기록한 반복의 것입니다(누가 누구를 깨웠는지를 어디까지 따르는지는 8.5절)(13.3; `dataset/tools/wlc/threads.py`). 이 entry들도 아래의 표를 갖지만, 표는 묶은 반복들을 기술하는 통계일 뿐 compile되지 않습니다(`_dev/docs/spec/jioh/task-13.3-the-correction-and-the-bless.md`, 결정 16).
- **표에서 뽑기.** 나머지 entry는 아래의 표에서 compiler가 값을 뽑아 흐름을 만듭니다. 파일에 들어가는 것 가운데는 `renderer-hidden`, `cpu-batch`의 `python3`, kernel build의 둘(`build-orchestrator`, `compiler-child`), 모듈 build의 넷, 패키지 일의 셋(`package-upgrade`, `package-upgrade-typed`, `package-lists-update`), `file-indexer`가 그렇습니다.

어느 길이든 stability rule(7장)이 읽는 값은 표의 값입니다. trace를 그 숫자로 바꾸는 정의가 workflow 문서와 `measurement-overview.md` §5에 있습니다.

- **wake**(깨어남): "A schedule-in preceded by a wakeup event for that thread since its last sleep; a resume after preemption is folded into the wake it continues." 스레드가 잠들었다가 누군가에게 깨워져 CPU에 올라가는 것이 wake 하나입니다. **schedule-in**은 스레드가 CPU를 받는 순간입니다. **preemption**(선점)은 스레드가 스스로 잠들지 않았는데 scheduler가 CPU를 빼앗아 다른 스레드에 주는 것입니다. 선점당했다가 다시 올라가는 것은 새 wake가 아니라 이전 wake의 연장으로 셉니다. 웹으로 비유하면, `await`에서 잠들었다 깨어나는 것이 wake이고, 같은 callback이 time slice 때문에 잠시 밀렸다 이어지는 것은 같은 실행의 연속입니다.
- **run**: wake 하나의 CPU 시간. 선점으로 끊긴 조각들은 합칩니다.
- **gap**: 한 component의 연속된 wake 사이 시간. 9.5 D71 이후로 gap은 component의 모든 스레드를 합친 wake 시각들 위에서 재고, 관찰 구간을 고리처럼 이어 마지막 wake의 gap이 첫 wake로 넘어가게 합니다. 그래서 "the gaps sum to the span, one per wake, so the rate a gap table implies is the rate measured." gap 표가 암시하는 wake 빈도가 측정된 빈도와 정확히 같아집니다.
- **component**: 한 프로세스 역할 안의 스레드 이름(comm) 하나(예: `gpu/Chrome_ChildIOT`, `pid1/systemd`). `chat-client`에서는 9.8 desktop slice의 규칙대로 tree의 프로세스들을 가로지른 comm 하나입니다. 9.5 D67은 "a component is identified by its process role and comm together"로 정했습니다. component마다 wake는 그 wake 사슬이 시작한 곳에 따라 둘로 나뉩니다(2026-10-31). 응용 tree의 스레드가 깨운 wake는 그 스레드 자신의 마지막 wake가 시작한 곳을 물려받고, X server가 전달한 wake도 같은 식으로 거슬러 올라갑니다. 사슬이 timer interrupt(유휴 CPU에서 돈 wakeup)에서 시작하면 **timer part**이고, 그 밖(측정의 입력 재생, 다른 프로세스, kernel thread)에서 시작하면 **event part**(`channel: event`)입니다. channel마다 따로, component는 wake 빈도가 큰 순서로 단계 wake의 95 %를 덮을 때까지 고르고, 나머지는 그 channel의 **residual**(나머지) 하나로 묶습니다.
- **table**(표): "the ten pooled quantiles p1 … p99.9, the sample's minimum and maximum, and the measured mean of the samples in each of the eleven intervals they bound". 열 개의 분위수(p1, p5, p10, p25, p50, p75, p90, p95, p99, p99.9), 최솟값과 최댓값, 그리고 그 열두 값이 나누는 열한 구간 각각의 실제 평균. 구간 평균을 함께 들고 다니므로 표에서 뽑은 값의 평균이 표본의 평균과 같아집니다(`distribution.py`의 docstring: "so a table's mean is the sample's mean").

entry의 종류에 따라 담는 것이 다릅니다.

- **타이핑 entry**(`office-writer`, `code-editor`, `code-editor-build-output`, `mail-client`, `web-browser`): component들과 함께 **per-input run**(입력 하나당 run)을 담습니다. 9.5 D13의 "window rule"에 따라 "all run time of the process tree until the next input minus the idle rate", 곧 한 입력에서 다음 입력까지 process tree 전체가 쓴 CPU에서 유휴 상태의 기본 소비를 뺀 값입니다. 음수는 0으로 자릅니다(9.5 D13). 유휴 속도보다 조용한 창은 입력의 일을 갖지 않습니다.
- **operation**: 벤치마크가 정의한 무거운 동작(GIMP의 unsharp mask, Kdenlive의 preview render, Chrome의 page load, Thunderbird의 send)은 지속 시간 표, 측정한 조작마다 가장 큰 run의 표와 그 channel(창마다 시작하는 순간 한 번 싣는 run, timer-wakes-by-origin spec 결정 17), 그리고 그 run들을 뺀 자기 component들을 담습니다.
- **재생과 통화 entry**: 매체의 주기마다 periodic job 하나 — 주기(`period`)와 주기당 CPU(`cycle_run`)(9.5 D75).
- **build, 일괄, 백그라운드 entry**: "runs between voluntary blocks and the block after each run", 곧 스스로 잠들기 전까지 연속으로 쓴 CPU 덩어리와, 그 뒤 잠들어 있던 시간의 표(9.6 D21, D22, D25; 9.7 D29). **voluntary block**은 스레드가 I/O나 다른 사건을 기다리며 스스로 CPU를 내려놓는 것입니다.

## 6.7 family마다 무엇을, 왜 재나

각 family의 job이 무엇을 돌리고 왜 그렇게 했는지 요점만 적습니다. 숫자와 항목별 세부는 archetype library를 다루는 2권이 다룹니다.

**interactive (9.5, 14.8, 14.9).** 실제 프로그램을 stock 빌드와 기본 설정으로 띄워 유휴(idle) 단계, 기록된 사람 입력을 재생하는 구동(driven) 단계, 두 번째 자극의 구동 단계(driven-alt), 그리고 operation 단계를 잽니다. 재생하는 입력은 SWELL-KW 기록입니다. 9.5 D4의 이유는 "25 participants × ~3 h, per-keystroke timestamps with the focused application, free composition, pauses retained"이고, 코드 편집 키 입력 데이터셋은 찾지 못했다는 것입니다(S3 "Not found"). 키만 재생하고 클릭과 스크롤은 빼는데(9.5 D28, D65, D72, D79), 그 이유는 첫 같은-기계 반복들에서 기록의 클릭과 드래그가 76쪽 문서 안에서 타이핑 위치를 옮겨(72–75쪽) `input_run` 퍼짐이 ±44 %가 되었기 때문입니다. 그 퍼짐은 프로그램의 것이 아니라 재생 설계의 것이었습니다. 또 입력 기록이 Windows에서 2012년에 만들어졌다는 점은 이렇게 정리됩니다. "Stimulus timing may come from any platform, the response only from Linux"(`measurement-overview.md` §4). 입력의 시각은 어느 플랫폼의 것이어도 되지만, 그 입력에 대한 프로그램의 반응은 Linux에서 잰 것만 씁니다. 14.8과 14.9는 같은 workflow로 VS Code의 내장 터미널에 `make -j8`이 출력하는 동안의 VS Code를 쟀습니다(`code-editor-build-output`). 한 번은 아무 키도 치지 않고(`meas-ci:interactive:2026-12-27`), 한 번은 Word 기록을 치면서(`meas-ci:interactive:2026-12-27b`) 쟀고, build는 물리 코어를 나누지 않는 다른 CPU에 두었습니다.

**playback (9.5).** mpv로 1280×720 30 fps 비디오와 같은 파일의 오디오를 재생하고, Chrome 안에서 가짜 카메라와 마이크로 loopback WebRTC 통화를 돌립니다. 9.5 D75 이후 각 entry는 매체 주기마다 periodic job 하나로 담깁니다(예: 통화는 10 ms 오디오 프레임마다 job 하나, 주기 10.001 ms).

**build (9.6).** linux-6.6 defconfig를 warm 상태에서 `make -j8`로 빌드하는 것이 주 단계이고, cold build(`make clean`, `sync`, `vm.drop_caches=3` 후), `-j1` build(불변성 점검), DKMS(커널이 바뀔 때 외부 커널 모듈을 다시 빌드하는 장치) 모듈 빌드, 그리고 일괄 프로그램들(`clamscan`, `ffmpeg`, `HandBrakeCLI`, `python3 train.py`, tracker)이 함께 돌았습니다. `-j8`의 근거는 "design: the eight-thread desktop"(9.6 D4)입니다.

**background (9.7, 9.10, 11.3, 14.8).** 9.7은 borg와 7-Zip이 Matt Mahoney의 10 GB 압축 벤치마크 세트(79,431 파일)를 읽게 했고, SteamCMD가 게임 서버 depot을 속도를 조절한 링크로 내려받게 했습니다. 이 가운데 지금 library에 남은 것은 7-Zip의 `file-archiver`입니다. 9.10은 같은 workflow로 무인 업그레이드, DKMS 자동 설치, Tracker의 첫 색인, PyTorch MNIST 학습, HandBrake 변환, Kdenlive 내보내기, Déjà Dup 증분 백업을 쟀습니다. 9.10의 일곱 백그라운드 캠페인은 같은 chroot(디렉터리 하나를 새 루트 파일시스템처럼 쓰는 격리 환경)를 공유합니다. 영어 Ubuntu 24.04 설치의 기본 층(1,445 패키지, `upgrade-layer.txt`)을 Ubuntu의 snapshot 서비스에서 특정 시점의 archive로 만든 것입니다. 시점을 고정하는 이유는 "그날 설치될 업데이트"까지 재현 가능하게 하기 위해서입니다(10장). 11.3(2026-11-20)은 같은 workflow와 9.10 MNIST 캠페인의 방법 그대로(runner가 바뀌어 생긴 차이는 6.2절) PyTorch MNIST 학습을 새 반복 107회로 다시 재어, `cpu-batch`의 `python3`의 두 값(voluntary block 사이의 run, run마다의 block)을 바꿨습니다(`meas-ci:background:2026-11-20`).

14.8(`meas-ci:background:2026-12-27`)은 시작 방식으로 이름 지은 job 다섯을 더했습니다. 같은 일이라도 사용자가 시킨 것과 장치가 시작한 것은 도는 프로그램이 다르기 때문입니다. 사용자가 시작하는 쪽이 셋입니다. 친 `apt upgrade`(`package-upgrade-typed`, CPU 총량 24.110 s), 새 kernel을 가져오는 친 업그레이드 뒤의 모듈 build(`module-build-orchestrator-typed`와 `module-compiler-child-typed`, 223.497 s), Déjà Dup의 "Back Up Now" 단추(`incremental-backup-button`, 214.400 s)입니다. 장치가 시작하는 쪽이 둘입니다. `apt-daily.timer`의 패키지 목록 갱신(`package-lists-update`, 8.617 s)과 snapd의 snap 갱신(`snap-refresh`, 8.645 s)입니다. 같은 kernel에서 견주면 친 업그레이드는 무인 업그레이드보다 CPU를 8.4 % 덜 쓰고, 단추의 백업은 자동 백업보다 30.2 % 더 씁니다.

**desktop (9.8, 9.10).** 백그라운드 탭의 숨은 Chrome renderer, 보이는 창의 renderer, 로그인한 Element Desktop(로컬 Synapse homeserver 상대), 로그아웃 상태로 창을 보인 Steam client를 쟀고, 9.10이 Chrome 다섯 탭의 renderer 개수 세기(`chrome-tabs`, perf 없음)와 열 개 프로그램의 launch 단계 기록(`launch-*`)을 더했습니다. library에 남은 것은 `renderer-hidden`과 `chat-client`입니다.

**session (9.9).** `ubuntu-desktop-minimal`의 GNOME 세션을 GDM 자동 로그인으로 띄우고, 사람이 없는 상태로 300 s 유휴 지연이 지나 화면이 잠기고 꺼진 "terminal idle state"에서, 네 entry의 프로세스만 측정 CPU에 두고 1,800 s를 쟀습니다(9.9 D9). 이 네 entry(`compositor-shell`, `audio-server`, `service-manager`, `message-bus`)는 library에 있지만 지금 어떤 파일에서도 일을 하지 않습니다. 파일은 세션의 103개 프로세스를 프로세스 표에 나열하고 thread를 주지 않습니다. 다만 세션의 프로세스가 job의 첫 프로세스이면 그 파일에서는 그 job의 일을 합니다. 색인 job이 든 파일의 Tracker miner와 snap 갱신이 든 파일의 `snapd`가 그렇습니다(`docs/data-contracts.md` §4). 나머지에 일을 주지 않는 것은 사용 중인 세션의 상태를 runner에서 볼 수 없기 때문입니다(9.10 D28; 11.1절).

**costs (9.12).** archetype이 아니라 논문 본문(관련 연구와 제안서의 커널 비용, LLM 응답 지연 문장)을 위해, 데이터셋과 같은 기계에서 context switch 비용과 공정 class의 다음 task 고르기(pick) 비용, 그리고 3B와 8B 모델의 구조화 응답 지연을 쟀습니다(`meas-ci:costs:2026-10-08`). 이유는 9.12 D31에 "Literature gives switch costs only on 2007–2021 machines … nothing for the pick … The dataset's values are this machine's"로 기록되어 있습니다.

**탐침들.** `meas-probe.yml`은 캠페인을 설계하기 전에 runner가 무엇을 할 수 있는지 봅니다(perf, tracefs, uinput, 소리 장치, 각 프로그램이 Xvfb에서 뜨는지, xdotool 재생 정밀도 — p99 1.24 ms). `meas-long-probe.yml`은 settle을 정하는 긴 단계 탐침입니다. `meas-sched.yml`은 9.11 D2를 위해 runner 커널의 EEVDF(Linux의 현재 기본 공정 scheduler) base slice를 CPU 수별로 읽었습니다(release `meas-ci-sched-2026-10-07`). 그리고 9.11의 class census(release `meas-ci-probes-2026-10-07b`)는 모든 측정 대상에서 스레드마다 scheduling policy와 nice를 2 s마다 읽었습니다(12.8절).

## 6.8 이름 검증: `dataset/meas/names/`

파일의 프로세스 표는 프로세스 이름과 명령줄을 담고, LLM과 규칙들이 그것을 읽습니다. 지금 그 이름과 명령줄은 설치된 Ubuntu 데스크톱의 기록에서 오고(`dataset/desktop-map.yaml`), 대응하는 프로세스가 없으면 측정이 기록한 명령줄이 들어갑니다. thread의 이름은 측정이 기록한 comm입니다(`dataset/README.md`, "A process's name and command line are the desktop record's"). 그 전에는 이름이 실제 Linux에서 그 모양으로 나타나는지를 컨테이너에서 따로 확인했고, 그것이 이름 검증입니다. `dataset/meas/names/`에는 두 번의 run 결과가 있습니다.

- `names/names-{ubuntu,fedora,arch}.json`: Phase 2의 `meas-ci:names:1`(run 33067225138). 이름 22개.
- `names/run-2/names-{ubuntu,fedora,arch}.json`: `meas-ci:names:2`(run 34466009254), Phase 7에서 `dkms`를 더해 이름 23개. 이 run의 artifact는 release에 없었고 9.1이 기록과 함께 커밋, 9.3이 release `meas-ci-2026-08-28`에 asset으로 더했습니다.

각 파일은 `distro`, `not_attempted`, `results`를 갖고, `results`의 이름마다 `binaries`, `level`, `observed`, `package`, `note`가 있습니다. **level**은 `runtime`(실행해서 그 이름이 실제로 관찰됨), `binary-only`(패키지에 실행 파일은 있으나 실행해 보지 않음 — 컨테이너에서 띄울 수 없는 데스크톱 데몬 등), `package-not-found` 등입니다. tree를 세어 보면 run 2의 Ubuntu 표는 `runtime` 11, `binary-only` 11, `package-not-found` 1이고, run 1의 Ubuntu 표는 `runtime` 14, `binary-only` 7, `package-not-found` 1입니다.

이 표에는 두 가지 주의가 있습니다. 첫째, 9.3 README가 적은 대로 "names:1 and names:2 were produced by the pre-fix level logic". 두 표 모두 X14의 결함(카탈로그 이름 자체를 보지 않고 `runtime`을 줌)이 고쳐지기 전의 논리로 만들어졌습니다. 둘째, 표에 있는 이름들(`clamscan`, `borg`, `tracker-miner-fs-3`, `gamescope`, `python3` 등)은 Phase 9 이전 timeline의 이름이고, 지금 파일에 나오는 이름의 상당수는 이 표에 없습니다. 두 표는 이력이며 어떤 도구도 읽지 않습니다(인지오의 결정, 2026-10-16; 9.15 작업 목록 W-0738).

## 6.9 입력 창: `dataset/meas/streams/`

`dataset/meas/streams/`는 측정 캠페인이 재생한 입력 기록의 **창(window)**들입니다. wake 흐름이 아니라 사람 입력의 흐름입니다. 반복 하나가 창 하나를 재생합니다.

- `word-r1` … `word-r57`(56개; `word-r43` 없음), `outlook-r1` … `outlook-r8`, `ie-r1` … `ie-r38`: SWELL-KW의 Word, Outlook, Internet Explorer 기록에서 자른 600 s 창들.
- `aalto-r1` … `aalto-r78`: 136M Keystrokes 데이터에서 자른 창들(자극 민감도 점검용, 8.3절).
- `windows.json`, `aalto-windows.json`: 창마다 출처 파일, 사건 수, 키 수, 포인터 수, 길이를 적은 색인.

`windows.json`의 `rule`은 "D12: c1 for word and ie, c2+c3 for outlook; participant order; 2000 ms per segment/file boundary; 600 s windows"입니다. Word와 IE는 조건 c1(중립)에서, Outlook은 조건 c2와 c3(방해 조건)에서 자르고(SWELL-KW의 Outlook 키 입력은 방해 조건에만 있기 때문, 9.5 D12), 참가자 순서대로 이어 붙이며, 파일 경계마다 2,000 ms를 두고, 600 s씩 자릅니다. 각 줄은 `{gap_ms, seg, kind, x, y, button, wheel}`입니다. `word-r43`이 없는 것은 workflow 문서의 "An empty window is not committed" 때문이며, 9.5 D99가 "the recording holds 57 windows, 56 with input"이라고 적은 것과 맞습니다.

이 창들과 별개로 `dataset/stimulus/`에는 같은 SWELL-KW에서 만든 자극 흐름(`swell-word-c1.jsonl` 등)이 있고, `dataset/launch/`에는 entry 아홉의 launch 단계 흐름이 있습니다. 둘 다 compiler의 입력으로 manifest에 고정되어 있지만, 규칙이 짓는 파일에서는 쓰이지 않습니다. 타이핑 entry 다섯은 모두 기록된 구동 단계를 키 입력과 반응을 함께 재생하므로 자극을 따로 읽지 않고(`compiler.py`의 `_compile_instance`는 재생하는 entry를 먼저 돌려보냅니다), launch는 0 s 뒤에 시작하는 task만 재생하는데 모든 응용이 0 s에 열려 있습니다(`compose.py`).

---

# 7장 · 몇 번 재야 충분한가: stability rule과 멈춤 규칙

이 장은 "측정을 몇 번 반복해야 그 평균을 믿을 수 있고, 언제 멈추며, 멈춘다는 행위 자체가 무엇을 왜곡하는가"라는 질문에 답합니다. 이 질문이 있는 이유는, 같은 프로그램을 같은 runner 모델에서 돌려도 결과가 매번 조금씩 다르기 때문입니다. 반복을 많이 하면 평균이 안정되지만, 반복은 runner 시간을 씁니다(한 반복에 수 분에서 수 시간). 그래서 "충분함"의 기준이 필요하고, 그 기준이 **stability rule**입니다.

## 7.1 반복, landing, 캠페인

- **repeat(반복)**: "one full job on a fresh runner"(`measurement-overview.md` §3). 새 runner 위에서 측정 절차 전체를 한 번 돈 것. 같은 job 안에서 측정 단계를 여러 번 도는 것은 반복이 아닙니다.
- **landing(착지)**: 반복 번호 하나를 띄운 job이 올바른 CPU 모델을 뽑아 측정을 마치고 artifact를 올린 것. machine gate에 걸린 job은 "gated"이고 반복이 아닙니다. 한 번호가 여러 번 착지하면(예: 한 push가 두 run을 띄운 경우) 9.8 D24에 따라 "every landing of it … is pooled once per landing, keyed `<index>@<run id>`"입니다.
- **pool(묶음)**: 같은 캠페인의 모든 유효한 반복을 모아 값을 계산하는 것. 결과가 **pooled record**(기계가 읽는 `pooled.json`과 사람이 읽는 `results.md`)이며 각 조각의 `campaign/` 폴더에 들어갑니다.

반복의 단위를 "새 runner 위의 job 하나"로 잡은 이유는 workflow 문서에 `kalibera-ismm13`의 인용으로 적혀 있습니다. "repetition 'must be done at the highest level that has random variation to avoid bias' (§3) — here the job, one full protocol on a fresh runner." 무작위 변동이 들어오는 가장 높은 층에서 반복해야 치우침이 없다는 것입니다. runner마다 디스크, 이웃 가상 머신, 커널의 상태가 다르므로, 같은 runner 안에서 단계를 여러 번 도는 것으로는 그 변동을 보지 못합니다.

## 7.2 규칙의 구성

stability rule은 한 문장으로 이렇습니다. "for every value the fold-in carries — a rate or share by its per-repeat values, a table by its mean as the table carries it, count-weighted over the repeats (the ratio estimator's half-width, `cochran-st77`) — the 95 % confidence half-width is at most 5 % of it or 1 µs, whichever is larger, over at least five same-machine repeats"(`measurement-campaign-record.md`의 Campaigns 절). 여기서 **fold-in**은 pooled record의 값을 `archetypes.yaml`에 써 넣는 단계입니다. 구성 요소를 표로 풀면 다음과 같습니다(`measurement-overview.md` §6의 표를 바탕으로, 근거 열은 workflow 문서의 문장).

| 요소 | 내용 | 근거 |
|---|---|---|
| CPU 모델 하나 | AMD EPYC 7763만. 다른 모델을 뽑은 job은 약 20 s 안에, 설치 전에 멈추며 반복이 아님 | `maricq-osdi18`; 9.6의 측정(Xeon이 `cc1` 0.72×, `fixdep` 0.50×) |
| 반복의 층 | 구간은 독립된 반복들 위에서, 한 run 안의 표본들 위에서는 절대 아님 | `kalibera-ismm13` §3, §9.3 |
| 어떤 값을 | fold-in이 담는 모든 값. component마다 따로, residual 포함. component들의 평균으로 뭉뚱그리지 않음 | 설계(9.5 D30, 9.6 D23, 9.8 D17) |
| 기준 | 95 % t 반폭이 평균의 5 % 이하, 시간 값이면 1 µs가 더 클 때 1 µs | 5 %는 설계: 보고하는 가장 작은 효과의 절반. 1 µs는 trace의 해상도 |
| 최소 | 같은 기계 반복 최소 다섯 | `kalibera-ismm13` §11 |
| 추가와 멈춤 | 한 번씩(또는 pool의 예측치까지 한 batch) 더하며, 매번 규칙을 읽고, 모든 값이 통과하면 멈춤. 상한 없음(9.5 D33, 반복 수에 상한을 두지 않는다는 결정) | `kalibera-ismm13` §11; `georges-oopsla07` §4.3(정한 정밀도까지 run을 더함) |
| 멈춤이 보장하는 것 | 처음 통과한 지점에서 멈추면 그때의 반폭은 낙관적 | `chow-aoms65` |

몇 낱말을 풀어 둡니다.

- **95 % 신뢰구간의 반폭(half-width)**: 반복들의 평균 m, 표준편차 s, 반복 수 k가 있을 때 반폭은 t(k−1)·s/√k이고, 구간은 m ± 반폭입니다. 이 프로젝트는 반폭을 평균에 대한 비율로 읽습니다(예: ±3.78 %).
- **t 배수**: 반복 수가 적을 때는 정규분포의 1.96 대신 Student t 분포의 97.5 % 점을 씁니다. `stability.py`의 `t975(k)`가 그 값을 k−1 자유도로 계산합니다(9.6 D35 이후 20회가 넘는 반복에서도 정확히 계산).
- **tolerance(허용 오차)**: 반폭이 넘지 말아야 할 선, 여기서는 5 %.

> **왜 이렇게 정했나.** 5 %라는 선은 "this project's design"이라고 workflow 문서가 분명히 적습니다. 방법의 출처인 Kalibera와 Jones는 허용 오차를 처방하지 않습니다. 그들의 "within 1%, 1.5%, 2.5% or 5% of the mean"(§11)은 자기 플랫폼의 DaCapo 결과 표의 열일 뿐이고, §12는 "it is essential that experimenters do not use our dimensioning results at face value but apply our method to their systems"라고 말합니다. 그래서 이 프로젝트는 5 %에 자기 근거를 붙였습니다. "The 5 % is half the smallest effect a slice reports as a comparison of carried values (9.6, half of the 10 % `-j8` against `-j1` difference)." 9.6이 보고하는 비교 가운데 가장 작은 효과(`-j8`과 `-j1` build의 약 10 % 차이)의 절반이면, 그 효과는 측정 오차에 묻히지 않는다는 생각입니다. 처음(9.5 D26, 2026-09-18)에는 9.5의 자극 민감도 점검의 +10 %가 근거였는데, 9.5 D81(2026-09-27)이 그 점검을 자기 구간으로 읽기로 하면서 허용 오차의 근거에서 빠졌습니다. 1 µs 바닥(floor)의 근거는 "the trace's resolution, `perf sched timehist` printing whole microseconds"입니다. 측정 장치가 마이크로초 단위로만 찍으므로, 그보다 작은 차이는 볼 수 없습니다. 몇 µs짜리 값(예: `file-archiver`의 block per run)은 5 %가 아니라 이 바닥으로 통과합니다.

## 7.3 비율과 표를 서로 다르게 읽는 이유

규칙은 값의 종류에 따라 반폭을 다르게 계산합니다.

**비율이나 몫(rate, share)은 반복별 값으로.** 예: 초당 wake 수, CPU 점유율. 반복마다 값 하나가 나오므로, 그 k개 값의 평균과 표준편차로 반폭을 냅니다. 근거는 Kalibera의 §9.3입니다. "the multi-level interval is the same as if we had used a single-level interval for the means of all data from all but the highest level."

**표(table)는 표가 담는 평균으로, 개수 가중으로.** 예: gap 표, run 표, 입력당 run 표. 9.5 D78(2026-09-26) 이후 표는 "every repeat's samples pooled, so its mean is their sum over their count"로 읽습니다. 표는 모든 반복의 표본을 한데 모은 것이므로, 표가 담는 평균은 반복별 평균의 평균이 아니라 전체 합을 전체 개수로 나눈 값입니다. 그러면 표본이 많은 반복이 평균에 더 큰 몫을 갖습니다. 이 평균의 불확실성은 반복을 cluster(묶음)로 보는 표본조사의 비율 추정량(ratio estimator)으로 계산합니다. 근거는 `cochran-st77` §9A.1의 "a ratio estimate in which Mᵢ is taken as the auxiliary variate xᵢ"와 식 (6.13)이며, 유한 모집단 보정 f = 0(반복이 끝없는 job 모집단에서 뽑혔다고 봄)과 정규 대신 t 배수를 쓰는 것은 이 프로젝트의 선택입니다.

비유를 들면 이렇습니다. 여러 날의 서버 로그에서 "요청당 평균 지연"을 낼 때, 날마다의 평균 지연을 평균하면 요청이 적은 날이 과대 대표됩니다. 전체 요청의 지연 합을 전체 요청 수로 나누는 것이 "표가 담는 평균"이고, 그 불확실성은 "날"을 단위로 퍼짐을 재야 합니다. 같은 날의 요청들은 서로 독립이 아니기 때문입니다.

> **코드로.** `stability.py`의 `stability(values_by_repeat, abs_floor, min_k, keep_zero)`가 비율과 몫을, `ratio_stability`가 표를 처리합니다. 각 family의 `pool.py`가 이 함수들을 불러 캠페인의 목록 전체에 규칙을 적용하고, 값마다 "지금의 퍼짐이라면 몇 번의 반복에서 통과할지"(projection, 예측치)를 함께 출력합니다. 10장의 `package-upgrade` 결과표에 이 예측치(`needed at this spread`)가 보입니다.

## 7.4 첫 실행 전에 정하는 것, 반복을 더하는 방법

workflow 문서의 "Before the first run" 절은 캠페인을 띄우기 전에 조각의 method 문서와 changelog에 적어 둘 네 가지를 정합니다.

1. **목록(the list)**: fold-in이 담을 모든 값.
2. **그 조각이 보고하는 가장 작은 효과**: 허용 오차의 근거.
3. **첫 batch와 그 근거**: 최소 다섯. 9.6은 여섯(앞선 같은-모델 반복들의 퍼짐에서 모든 중앙값이 처음 통과하는 수), 9.5는 창 1–5.
4. **반복이 무엇인가**: 같은 작업(빌드, 스크립트 상호작용, 재생)이면 다음 반복 번호, 기록된 입력이 이끄는 작업이면 다음 입력 창. 입력의 한계와 거기서 무슨 일이 일어나는지도 미리 적습니다.

결과를 보기 전에 무엇을 재고 무엇으로 판단할지 적어 두는 것은 실험의 사전 등록(pre-registration)과 같은 생각입니다. 결과를 보고 기준을 바꾸는 일을 막습니다.

반복을 더하는 방법은 이렇습니다. "Repeats are added one at a time until every value on the list holds." 다만 9.7 D26(인지오의 결정)에 따라 "a slice may add a batch up to the pool's own projection, then continue one at a time, the rule read after each". pool이 "지금의 퍼짐이면 아홉 번이면 된다"고 예측하면 한꺼번에 아홉까지 채우고, 그다음부터는 하나씩 더합니다. 상한은 없습니다(9.5 D33). 기록된 이유는 Kalibera §11의 "the required and optimum numbers of repetitions depend on the platform, VM, and benchmark"와, Georges의 "30 runs"가 예시일 뿐이라는 읽기입니다. 대신 9.5 D33은 "A value that does not converge because of how it is observed or analysed comes to 인지오 as a design question … instead of more repeats"라고 정했습니다. 수렴하지 않는 원인이 재는 방식에 있으면 반복을 늘려도 소용없으니 설계를 바꾸라는 것입니다(6.7절의 키만 재생하기가 그 예).

기록된 입력이 먼저 바닥나는 경우도 있습니다. SWELL-KW의 Outlook 기록은 창이 여덟 개뿐이고, IE 기록은 38개, Word 기록은 57개(입력이 있는 것은 56개)입니다. 그때는 "the values of the phases that replay it pool every window it holds and state their half-widths"(9.5 D32), 곧 기록의 모든 창을 다 쓰고 반폭을 밝힙니다. 입력보다 앞에 도는 단계(유휴 단계)의 값은 그 단계만 도는 반복을 더해 계속 채웁니다. `mail-client`의 유휴 단계가 77회 반복이 된 것이 이 때문입니다.

## 7.5 다섯 가지 예외

모든 값이 5 % 안에 들어오지는 않습니다. workflow 문서와 `measurement-overview.md` §7은 허용 오차 대신 반폭을 밝혀 담는 다섯 가지 예외를 정합니다. 앞의 넷은 "taken per value by 인지오's decision, after the value is seen failing", 곧 값이 실패하는 것을 본 뒤 값마다 인지오가 결정합니다. 다섯 번째는 기록의 길이에서 따라 나옵니다.

| 예외 | 언제 | 예 | 처음 정한 결정 |
|---|---|---|---|
| 퍼짐이 기계를 따름(machine spread) | 값이 프로그램이 아니라 runner의 디스크나 속도, 네트워크를 따라 움직임: 예를 들어 한 반복 안의 모든 스레드 run이 함께 움직이고 wake 빈도는 약 1 % 안에 머묾 | `cpu-batch`의 `python3`의 run between blocks(±5.89 %, 107회; 그 전 캠페인의 6회로는 ±27.3 %; runner의 `khugepaged`); `module-build-orchestrator`의 tail block per run(±8.35 %; dkms의 진행 loop와 runner의 디스크); `renderer-hidden`의 두 run 평균(±18.1 %, ±11.4 %); `chat-client`의 두 run 평균(±7.7 %, ±7.2 %); `video-editor` 구동 단계의 `kdenlive` run 평균(±5.4 %); `package-lists-update`의 block per run(±9.43 %)과 `snap-refresh`의 두 값(±16.65 %, ±23.82 %; 네트워크와 서버) | 9.6 D29 (2026-09-20); 9.8 D17, D18 |
| 세션마다 다름(between sessions) | 한 긴 run 안에서 단계 길이의 창을 밀어 보면 반복 사이보다 훨씬 덜 움직임 | `code-editor`의 `utility/libuv-worker`(한 run 안 ±10.6 %, 반복 사이 ±38.9 %); `renderer-hidden`의 조용한 스레드 `Chrome_ChildIOT`, `Compositor`, `PerfettoTrace`(±6.5–17.6 %); `service-manager`의 pid 1이 사건으로 깨는 부분의 run 평균(±6.6 %); `message-bus`의 system bus가 사건으로 깨는 부분(wake 빈도 ±10.3 %) | 9.5 D57 (2026-09-20) |
| 드문 component(sparse) | 한 단계에 몇 번만 깨어나 퍼짐이 개수 자체의 퍼짐 | `renderer-hidden`의 residual(단계마다 renderer당 5.0–7.2 wake; run 평균 ±61.3 %) | 9.8 D27; 9.9 D33 |
| run 안의 드문 사건(rare event) | 한 반복이 0번, 1번, 2번 잡는 사건이 component 평균을 끌고 감 | Chrome의 `MemoryInfra` heavy pass(유휴 단계 22,800 s에 8번, 약 47분에 한 번) | 9.5 D64 |
| 기록이 바닥남(recording runs out) | 기록된 입력을 재생하는 단계인데 기록에 다음 창이 없음 | `mail-client`의 입력과 send(Outlook 8창; SWELL-KW 아래 입력당 평균 ±10.4 %); `web-browser`의 입력당 평균(38창, ±5.9 %); `code-editor-build-output`의 타이핑하는 쪽(쓸 수 있는 창 55개; 값 78개 중 40개만 허용 오차 안, 가장 넓은 것 ±28.8 %) | 9.5 D32, D46 |

예외로 담은 값에는 공통의 단서가 붙습니다. "No reported result may rest on a difference in such a value smaller than its stated half-width." 반폭이 ±15 %인 값으로는 15 %보다 작은 차이를 결과로 주장할 수 없습니다. 그리고 machine-spread 예외는 "only for a value that carries none of the effects the slice reports"입니다. 조각이 보고하는 효과가 기대는 값에는 쓸 수 없습니다.

이 다섯 밖에 한 자리가 더 있습니다. `image-editor`의 unsharp mask 단계에서 `gimp` thread가 사건으로 깨는 부분의 세 값(wake 빈도 ±5.40 %, gap 평균 ±5.38 %, run 평균 ±15.95 %)은 다섯 반복에서 규칙을 통과하지 못했는데, runner의 kernel이 바뀌어 반복을 더할 수 없었습니다(6.2절). 그래서 측정 장소의 한계로 보고, 기록이 바닥난 값처럼 반폭을 밝혀 담았습니다(`_dev/docs/spec/jioh/timer-wakes-by-origin.md`, 결정 18).

library 전체의 셈이 **stability ledger**입니다(`dataset/tools/meas/stability_ledger.py`). 2027-01-01에 읽은 것으로는 entry 32개의 pooled record에서 값 640개 가운데 544개가 허용 오차를 통과했고, 93개가 예외로 담겼습니다(기록이 바닥남 41, 세션마다 다름 36, 기계 10, 드문 component 6). 남은 3개는 바로 위의 `image-editor`의 값으로, 도구에 그 자리의 이름이 없어 미해결로 찍힙니다. 드문 사건 1개는 규칙 밖에서 따로 셉니다. 가장 넓은 반폭은 `renderer-hidden`의 residual run 평균 ±61.3 %입니다. 도구는 `code-editor-build-output`을 타이핑하지 않은 쪽의 기록(`code-terminal`)에서만 읽으므로, 타이핑한 쪽의 값 78개는 이 셈에 들어 있지 않습니다.

> **왜 이렇게 정했나.** machine-spread 예외의 이유는 9.6 D29에 있습니다. 네 값의 퍼짐이 runner의 디스크를 따르는데, machine gate는 CPU 모델만 잡고 디스크는 잡지 않으며(매번 같은 이름의 150 GB "Virtual Disk"), 반복을 늘려도 좁아지지 않았습니다(`tracker`는 6회에 ±11 %, 14회에 ±15 %). 그 값들이 job 시간에서 차지하는 몫도 함께 기록되었습니다(`clamscan` 2.4 %, `tracker` 4 %, `python3` 0.01 %). 이것은 9.6의 캠페인 때의 값들이고, 지금 library가 이 예외로 담는 값은 위 표의 것들입니다. between-sessions 예외의 이유는 9.5 D57의 세 가지 발견입니다. 분석 탓이 아님(모든 반복에 같은 스레드), 단계의 위치 탓이 아님(긴 탐침 위에서 창을 밀어도 반복 사이만큼 움직이지 않음), 그리고 그 component가 단계 wake에서 차지하는 무게. 이 셋을 먼저 확인한 뒤에야 예외로 담습니다.

예외로 담은 값을 반복 수를 미리 정해 다시 잴 수도 있습니다. 그렇게 한 것이 하나 있습니다. `cpu-batch`의 `python3`의 두 block 값은 9.10 캠페인의 6회로는 반폭이 ±27.3 %와 ±10.8 %였고, 11.3이 띄우기 전에 정한 107회로 다시 재어(`meas-ci:background:2026-11-20`) 55.27 s ±5.89 %와 403.96 µs ±2.15 %가 되었습니다. 반복 수를 결과가 고르지 않았으므로 7.6절의 낙관이 없는 반폭입니다. 퍼짐이 기계를 따르는 것은 그대로라 library는 두 값 모두 이 예외로 적습니다. 다만 block per run은 이제 허용 오차 안이므로, 위의 셈에서는 통과한 값으로 셉니다.

## 7.6 처음 통과한 곳에서 멈추면 반폭이 낙관적이 되는 이유

이 절은 이 권에서 가장 미묘한 이야기입니다. 웹 엔지니어에게 가장 가까운 비유는 A/B 테스트의 "peeking"입니다. 실험을 돌리면서 매일 p값을 보다가 처음 유의해지는 날 멈추면, 거짓 양성이 명목상의 5 %보다 많아집니다. 멈추는 날을 결과가 골랐기 때문입니다.

stability rule도 같은 구조입니다. 반복을 하나씩 더하며 매번 반폭을 계산하고, **처음으로** 5 % 안에 들어온 순간 멈춥니다. 그런데 반폭은 표본 표준편차로 계산하므로 우연에 따라 흔들립니다. 우연히 표준편차가 작게 나온 순간에 반폭이 5 % 안으로 들어오기 쉽고, 바로 그 순간에 멈춥니다. 따라서 멈춘 시점의 반폭은 그 값의 진짜 불확실성보다 작게 나오는 경향이 있습니다. 반복 수가 그 반복 수가 만들어 낸 추정치에 의해 골라졌기 때문입니다.

이것을 수학으로 다룬 것이 Chow와 Robbins(1965, `chow-aoms65`)입니다. 이 규칙은 그들의 식 (3), "N = smallest k ≥ 1 such that v_k ≤ (d²k)/a_k²"와 같은 모양입니다. 그들의 정리는 폭 d가 0으로 갈 때만 명목 수준에 도달한다고 말하고(점근적), 유한한 경우에 대해서는 Starr의 계산을 전합니다. 정규 모집단에서 t 규칙을 쓰면 "for α = .95 the lower bound … is about .929". 95 % 구간이라고 말해도 실제로 참값을 덮을 확률이 최저 약 92.9 %까지 내려갈 수 있다는 뜻입니다.

이 문제는 기록에 세 단계로 남아 있습니다.

1. **발견(2026-09-24).** `measurement-campaign-record.md`의 "What the half-widths do and do not claim" 단락(자체 검토 중에 적음, "no decision taken")입니다. "the value that stopped an application sat at the boundary by construction: `soffice` 4.93 %, `mpv-audio` 4.93 %, `kdenlive` 4.94 %, `webrtc` 4.95 %, `mpv-video` 4.98 %, `thunderbird-send` 5.00 %, `gimp` 4.59 %." 멈추게 한 값은 구조상 경계에 앉아 있었습니다. 같은 단락은 라이브러리 전체에서 규칙을 읽는 133개 값 가운데 7개만 반폭이 4.5 % 이상이고 나머지는 여유 있게 통과했다는 것, "Stopping at the first crossing cannot bias a mean, so the values themselves stand; it does make the stated precision of that one value per application optimistic"라는 것, 그리고 미리 정한 반복 수로 다시 재면 "about three hours for `webrtc`, `mpv-video` and `mpv-audio` … about a day for `chrome` and `code`"가 든다는 것을 적었습니다.
2. **결정(2026-09-28, 9.5 D88).** 다시 재지 않고, 멈춤을 모의실험해 그 크기를 밝히기로 했습니다. `dataset/tools/meas/stopping.py`가 entry마다 규칙을 읽는 값 가운데 가장 넓은 것의 반복별 변동계수로 반복을 뽑아(정규와 로그정규, 각 4,000번의 캠페인), 규칙대로 멈추게 하고, 멈춘 평균의 치우침과 멈춘 구간이 참값을 덮는 비율을 셉니다. 결과는 "coverage 91.3–92.7 %, 91.3–91.4 %, 92.1–92.4 %; bias −0.09 to +0.20 %"(`office-writer`, `video-editor`, `audio-player`)였고, "Stopping at the first crossing cannot bias a mean"이 0.2 % 안에서 성립함을 확인했습니다. 이 단서는 해당 entry의 scope 문장에 들어갔습니다(`fold_in.py`의 `STOPPING_STATED`). 예를 들어 `office-writer`의 scope에는 "The repeat count is the rule's first pass (D88): simulated at the spread of the widest value … the rule's stated 95 % interval covers the true mean in about 91–93 % of campaigns and the stopped mean leans by at most 0.2 %"라고 적혀 있습니다.
3. **읽은 것(9.16, 2026-10-17).** `_dev/TODO.md`의 9.16 줄은 "from 9.5's self-review: the measurement audit reads how each campaign's repeat count was chosen, the stopping rule being what makes the binding value's half-width optimistic"라고 적었습니다. 여기서 **binding value**는 캠페인을 멈추게 한 값, 곧 멈춘 순간 기준선에 가장 가까웠던 값입니다. 9.16의 측정 감사가 캠페인마다 반복 수가 어떻게 정해졌는지 읽었습니다(`_dev/research/jioh/task-9.16-exit-audits/meas/class-repeat-counts.md`). 멈춤이 binding value의 반폭을 낙관적으로 만드는 곳은 pool 다섯입니다. 기준선에서 반 point 안(반폭 4.5 % 이상)에 든 9.5의 pool 넷, 곧 `office-writer` 14회, `video-editor`의 driven 단계 20회, `mail-client`의 유휴 단계 77회, `audio-player` 31회(멈추게 한 값을 지금은 담지 않으므로 보수적인 셈)와, 선 아래에서 약하게 `video-editor`의 유휴 단계 16회입니다. 앞의 넷은 모두 scope 문장에 그것을 적습니다. 9.5 밖 캠페인이 규칙으로 담은 값은 어느 것도 4.5 %에 이르지 않고(가장 높은 것이 session의 ±4.48 %), 그 첫 통과와 projection 묶음 멈춤이 구간을 약하게 낙관적으로 만들지만 `stopping.py`로 모의실험하지는 않았습니다. 반복 수가 첫 통과로 정해지지 않은 곳도 넷입니다. `web-browser`와 키만 쓰는 `mail-client`는 녹화가 끝나서 멈췄고, `code-editor`는 Word 녹화의 57개 창보다 먼저 44에서 멈췄으며(9.5 D99), `incremental-backup`은 반복 수를 미리 정했습니다. 감사는 `video-editor`의 committed 멈춤 기록이 도구의 지금 계산과 맞지 않는 것도 찾았습니다(도구가 유휴 pool만 읽게 되어 있었음). `stopping.py`가 두 pool을 모두 읽도록 고쳐 기록을 다시 만들었고, 값은 그대로입니다. 가장 넓은 값은 driven 단계 `kdenlive` run 평균의 ±5.00 %(20회), 덮는 비율 91.35 %·91.4 %입니다(커밋 `17f28d7f`; 9.16 기록 `logs/D.md`).

> **왜 이렇게 정했나.** 9.5 D88이 다시 재지 않고 단서를 다는 쪽을 고른 기록된 이유는 "taken before 9.13 on the question the self-review left to 9.14 and 9.16 — the count is chosen by the estimate it produces"입니다. 9.13의 재건축 전에 이 질문에 답을 내야 했다는 것입니다. 그리고 9.14 decision 3은 "The stated-precision caveats of 9.5 D88 are carried, not re-measured"로 이 선택을 확정했습니다.

## 7.7 이 규칙에 붙는 단서들

workflow 문서는 규칙을 인용할 때마다 따라다녀야 할 단서 둘을 적습니다.

- `maricq-osdi18`은 "nonparametric intervals of the median 'unless normality can be demonstrated'"(§2)를 권합니다. 이 규칙의 구간은 t 구간입니다. 이 프로젝트는 그 권고를 따르지 않았고, 그것을 밝힙니다.
- `cochran-st77`의 비율 분산은 대표본 결과입니다. "the large-sample results may be used if the sample size exceeds 30 and is also large enough so that the coefficients of variation of x̄ and ȳ are both less than 10%"(§6.3), 그리고 조건이 맞지 않으면 "the formula for v(R̂) tends to give values that are too low"(§6.5). 캠페인의 반복 수는 5부터 45입니다(workflow 문서; `measurement-overview.md`는 `mail-client`의 77과 11.3 재측정 캠페인(`cpu-batch`의 `python3`)의 107을 넣어 "5 to 107"로 적습니다). 대부분 30보다 작으므로, 표의 반폭도 낮게 나올 수 있습니다.

`references.md`의 방법 문헌 항목들은 이런 단서를 항목 안에 적어 둡니다. 예를 들어 `kalibera-ismm13`의 role 줄은 "Its §11 precision figures … are the columns of its Table 6 for DaCapo on its platform P1, not a prescribed tolerance"라고 적고, `georges-oopsla07`은 "its machine variation is across different hardware platforms (§6.2.1), nothing on machines of one nominal type"이라고 적습니다. 문헌을 인용할 때 그 문헌이 말하지 않는 범위까지 함께 들고 다니는 것이 결정 1의 "whole claim"을 지키는 방식입니다.

## 7.8 기계 뽑기의 비용

CPU 모델 하나만 받는 규칙의 비용은 버려지는 job입니다. `measurement-campaign-record.md`의 "Machine draws" 절은 캠페인마다 job 수와 EPYC 7763을 뽑은 비율을 적습니다. 몇 개만 옮깁니다. 9.6 build 28 job 중 14(50.0 %), 9.5의 2026-09-18/19 캠페인 252 job 중 144 착지(57.1 %), 9.7 145 job 중 78(53.8 %), 9.8 105 job 중 60(57.1 %), 9.9 42 job 중 24(57.1 %), 무인 업그레이드 15 중 9(60.0 %), DKMS 37 중 26(70.3 %), Tracker 38 중 18(47.4 %), MNIST 8 중 6(75.0 %), costs 96 중 30(31.3 %). 뒤로 갈수록 이 모델은 드물어졌습니다. 11.3의 재측정은 680 중 107(15.7 %), 14.8의 다섯 job은 620 중 117(18.9 %), 14.8의 VS Code는 155 중 30(19.4 %), 14.9는 128 중 30(23.4 %)입니다. 다른 모델에 걸린 job은 약 20 s 만에 설치 없이 끝나므로, 비용은 runner 시간보다 기다림(다시 띄우고 기다리는 시간)에 있습니다. 그래서 `loop/watch.py`가 걸린 창을 자동으로 다시 띄웁니다.

---

# 8장 · 측정이 측정을 망치지 않았나: 검사와 대조군

이 장은 "잰 값이 정말 그 프로그램의 행동인가, 아니면 측정 장치나 재생 장치나 분석이 만든 것인가"라는 질문에 답합니다. stability rule(7장)은 값이 **정밀한지**를 말할 뿐, 그 값이 **무엇을 잰 것인지**는 말하지 않습니다. 반복할 때마다 똑같이 틀리는 측정도 정밀합니다. 그래서 캠페인들은 여러 겹의 검사와 대조군을 두었습니다. `measurement-overview.md` §8이 그 목록입니다.

## 8.1 반복마다의 유효성 검사

반복 하나가 pool에 들어가기 전에 유효성(validity) 검사를 통과해야 합니다. workflow 문서의 loop 4단계가 목록입니다.

- gate가 EPYC 7763에서 열렸는가.
- 모든 단계가 있는가(어느 반복에 빠진 단계는 pool이 버립니다).
- 재생이 창의 모든 사건을 보냈는가(`replay.jsonl`을 `windows.json`에 대어), 모든 operation이 끝났는가(`n_ok`, `n_failed`).
- 0이 아닌 반환 코드는 모두 설명되는가(예: `perf record`의 130은 SIGINT로 멈춘 것, `freshclam`의 2는 시스템 서비스가 잠금을 쥔 것).
- 입력이 어디에 떨어지는지가 중요한 곳은 스크린샷.
- settle이 있는 곳은 안정 단계의 10 s 조각별 CPU 윤곽(launch 작업이 섞이지 않았는가).
- 측정 tree에 harness 프로세스가 없는가(`gate=harness-in-tree`, 9.8 D14).
- 속도를 조절한 네트워크 단계면 바이트가 실제로 조절기를 지났는가(9.7 D27, `gate=no-vf`).
- family 고유의 검사(9.8 D13: renderer 수가 job의 최소 이상인가, page server가 답하는가, 채팅 client가 homeserver에 닿았는가).

실패한 반복은 이유와 함께 빠지고(`pool_runs.py --exclude K --exclude-why TEXT`), 규칙과 예측치와 모든 값은 나머지로 다시 읽습니다(9.5 D47). 실제로 빠진 예를 보면 검사가 무엇을 막는지 알 수 있습니다.

- `file-backup`(borg)의 반복 3: 3.70 GB archive 대신 12,108 B 파일을 받아 빈 트리 위에서 단계가 돌았습니다.
- `incremental-backup`(Déjà Dup)의 반복 12와 25: mattmahoney.net이 12 KB 페이지를 돌려줬습니다(입력 세트를 못 받음).
- `game-download`(SteamCMD)의 반복 21(조절되지 않은 링크), 23(잘못 띄움), 32(`FAILED (No Connection)`), 33(잘린 `perf.data`).
- `mail-client`의 창 29: Outlook 창이 잘리지 않은 채 떠 있었습니다(9.5 D47).

이런 반복이 pool에 섞였다면 stability rule은 퍼짐이 커진 것만 보았을 것이고, 무엇이 잘못됐는지는 말해 주지 못했을 것입니다. 유효성 검사는 "이 반복이 그 측정을 한 것이 맞는가"를 먼저 묻습니다.

## 8.2 추적 없는 대조군: perf 자체가 값을 바꾸는가

모든 측정 단계는 `perf sched record` 아래에서 돌았습니다. 그런데 기록하는 행위 자체가 프로그램을 느리게 하지 않을까요? 2026-09-26의 9.5–9.9 검토가 이 질문을 던졌고, 2026-09-27 grill이 그 방법을 `_dev/docs/spec/jioh/task-9.5-untraced-control.md`로 정했습니다. spec의 첫 문단이 목적을 적습니다. "whether `perf sched record` over a measured phase moves the values the archetypes carry."

**방법.** 대조 job 하나가 측정 단계를 두 번 돕니다. 한 번은 캠페인과 똑같이 `perf sched record` 아래에서(traced), 한 번은 perf 없이(untraced). 두 번 모두 `/proc`(스레드마다 `schedstat`의 run 시간과 switch 수, `status`)를 읽습니다. job마다 값 하나당 비율(untraced ÷ traced)이 하나 나옵니다. 대상은 9.5의 아홉 응용, 9.8의 네 주체, 9.9의 세션으로 열네 주체이고, "Every archetype is controlled on itself"(decision 2)입니다. 주체마다 대조 job 여섯, 순서마다 셋씩(traced 먼저 셋, untraced 먼저 셋)이며, 반복별 비율의 95 % t 구간이 1을 빼면 차이로 읽습니다. 차이가 나면 그 archetype의 `modeling_notes`에 한계로 적고, **담은 값은 바꾸지 않습니다**. traced 값이 캠페인 전체와 같은 조건에서 잰 값이기 때문입니다. 원자료는 release 하나(`meas-ci-control-2026-09-27`)로 공개했습니다.

**결과.** `measurement-overview.md` §8의 요약은 "Where a difference is resolved, a wake rate's ratio, untraced over traced, lies in 0.97–1.04, and a run mean's in 0.72–0.98: tracing lengthens some threads' runs"입니다. 차이가 해결된 곳에서 wake 빈도는 거의 그대로(0.97–1.04)이고, run 평균은 추적이 없을 때 최대 28 % 짧았습니다. 예를 들어 `code-editor`의 `utility/libuv-worker` run 평균 비율은 0.716(0.639–0.792), `audio-player`의 재생 CPU 점유율은 0.860(0.834–0.886), `video-call`은 0.952(0.934–0.971)였습니다. 세 slice 합쳐 148 job 중 87이 착지했고(84가 pool에 들어감) 61이 gate에 걸렸습니다(`measurement-campaign-record.md`). 대조군은 2026-09-27에 entry들이 담고 있던 단계만 돌렸고, 그 뒤로 다시 돌린 기록은 없습니다. 그래서 그 뒤에 잰 네 묶음은 대조군을 거치지 않았습니다. launch 단계(지금 아홉 entry), `renderer-hidden`의 지금 안정 단계(`meas-ci:desktop:2026-10-05b`, Chrome 154), `video-editor`의 유휴 단계(`meas-ci:interactive:2026-10-05`), `code-editor-build-output`(2026-12-27의 두 캠페인)입니다. `renderer-hidden`이 적은 비율은 Chrome 153의 이전 안정 단계에서 읽은 것입니다(`measurement-overview.md` §8).

다른 캠페인들은 다른 방식의 교차 확인을 가졌습니다. build 캠페인은 perf가 센 CPU와 taskstats가 센 CPU를 비교했습니다(`cc1`에서 약 1.005–1.01). SteamCMD download는 socket 추적의 비용을 따로 쟀습니다(추적 없을 때 CPU 0.975). 둘 다 "같은 양을 두 장치로 재서 장치의 영향을 경계 짓는다"는 같은 생각입니다.

> **왜 이렇게 정했나.** "No carried value changes"의 기록된 이유는 spec decision 2의 구조에 있습니다. 차이를 각 archetype의 limitation으로 적는다는 것입니다. 또 spec은 대조군의 traced run을 pool에 넣지 않는다고 정했습니다("The traced runs stay out of the pools"). 대조군은 측정의 일부가 아니라 측정에 대한 측정이기 때문입니다. 대조 결과는 각 entry의 notes에 들어갔고, 그 과정에서 대조가 비율을 읽지 못한 component(실행 중 시작하고 끝나는 스레드)는 9.5 D92가 따로 밝혔습니다.

## 8.3 자극 민감도 점검: 다른 사람의 타이핑이었다면

타이핑 entry 넷(`office-writer`, `code-editor`, `mail-client`, `web-browser`)은 SWELL-KW 기록을 재생합니다(다섯째인 `code-editor-build-output`도 그렇지만, 뒤에 잰 것이라 이 점검에는 들어 있지 않습니다). 그런데 SWELL-KW는 2012년 Windows 실험실의 25명입니다. 다른 사람들의 다른 타이핑이었다면 값이 얼마나 달라졌을까요? 9.5 follow-ups spec decision 11은 이것을 사전 등록된 점검으로 정했습니다. "The 136M Keystrokes data is replayed as a second phase for the four typing-driven applications … The archetypes carry SWELL-KW whatever the result … a large difference is a stated limitation of D6, not a re-decision."

즉 각 반복이 `driven-alt` 단계에서 136M Keystrokes(`dhakal-chi18`, 168,960명이 외운 문장을 옮겨 친 기록)에서 자른 창을 함께 재생하고, 두 자극 아래의 입력당 run 평균을 비교합니다. 결과가 어떻든 archetype은 SWELL-KW 값을 담으며, 큰 차이는 한계로 밝힐 뿐 결정을 다시 하지 않습니다. 결과를 보고 자극을 바꾸는 일을 미리 막아 둔 것입니다.

9.5 D81(2026-09-27)은 이 점검을 반복별로 읽기로 했습니다. 각 반복의 136M 아래 평균을 같은 반복의 SWELL-KW 아래 평균으로 나누고, 그 비율들의 95 % t 구간이 1을 빼면 차이입니다. 결과는 `measurement-campaign-record.md`에 있습니다.

| entry | 비율 (136M ÷ SWELL-KW) | 95 % 구간 | 읽기 |
|---|---|---|---|
| `office-writer` | 1.123 | 1.045–1.200 | 차이 |
| `web-browser` | 1.338 | 1.284–1.392 | 차이 |
| `code-editor` | 1.029 | 0.968–1.090 | 해결 안 됨 |
| `mail-client` | 0.909 | 0.824–0.994 | 차이(pooled 중앙값은 반대 방향 +8 %) |

이 비율들은 각 entry의 scope에 한 문장씩 들어 있습니다. 이 점검이 말하는 것은 "자극이 바뀌면 값이 10–34 % 바뀔 수 있다"이고, 이것은 파일의 입력 자극(SWELL-KW 하나)이 갖는 한계의 크기입니다.

> **왜 이렇게 정했나.** 9.5 D81이 점검을 반복별로 읽기로 한 이유는 "as 9.7 D36 reads a check — a comparison against ±5 % precision misses a shift every repeat shares"입니다. 모든 반복이 같은 방향으로 함께 움직이는 차이는, 두 값의 반폭을 각각 5 %와 비교하는 방식으로는 놓칠 수 있다는 것입니다. 짝을 지은 비교(paired comparison)가 그 차이를 잡습니다.

## 8.4 시간 창과 긴 탐침: 평균이 숨기는 것

archetype이 담는 값은 단계 전체의 평균입니다. 그런데 단계 안에서 일이 고르게 일어나지 않으면, 평균은 그 사실을 숨깁니다. 2026-09-28의 검토가 이것을 지적했고, 그 결과 `dataset/tools/meas/windows.py`가 모든 담은 단계를 시간 창(100 s, 짧은 단계는 20 s)으로 나눠 component마다 wake 빈도, run 평균, CPU를 읽게 되었습니다(9.5 D85, D87; 9.8 D34; 9.9 D42). 값은 바꾸지 않고, 단계의 일부에서만 일하는 것이 보이면 scope에 적습니다. 예를 들어 `web-browser`의 page load 56회 가운데 반복마다 첫 번째가 739 ms와 CPU 545 ms로 나머지 55회 평균(485 ms, 341 ms)보다 무거웠고, 그 사실이 scope에 적혀 있습니다(9.5 D87).

파일은 측정 단계보다 긴 시간 동안 프로그램을 붙잡아 둡니다. 측정 단계는 대개 10분인데, 파일의 길이는 74 s에서 22,840 s, 중앙값 2,237 s입니다(`dataset/build.manifest.json`). 재생하는 entry는 기록 하나가 끝나면 다른 반복의 기록으로 이어 갑니다(`dataset/tools/wlc/threads.py`). 그렇게 이어 붙인 10분들이 그 긴 시간의 프로그램과 같을까요? 9.10은 이것을 **span probe**(측정 단계보다 긴 탐침)로 확인했습니다(9.10 D143–D154, release `meas-ci-probes-2026-10-05`). 탐침은 반복이 아니며 어떤 값도 바꾸지 않습니다. 탐침의 길이는 그때의 파일이 프로그램을 붙잡던 시간이고, 읽은 것은 entry에 대한 사실로 남아 scope에 적혀 있습니다.

- `code-editor`는 12,068 s를 읽었습니다. 매 창 전에 파일을 되돌리면 입력당 run 평균이 9.5의 같은 창 대비 1.00(0.97–1.03)이었고, 되돌리지 않은 첫 탐침에서는 줄 하나가 계속 길어지며 값이 올라갔습니다. 두 탐침 모두에서 VS Code의 extension host가 창 2–4개 동안 창당 최대 400 s의 CPU를 쓰는 일화가 있었는데, 그 일화는 담지 않고 scope에 밝혔습니다.
- `renderer-hidden`은 3,600 s를 읽었습니다. 첫 몇 분의 가라앉음이 지나면 600 s 창의 wake가 어디에 놓아도 탐침 수준의 3.7 % 안, CPU는 −7.8 %에서 +10.4 % 사이였습니다. 이 탐침 때문에 안정 단계를 뒤로 옮겨 다시 쟀습니다(9.10 D152).
- `video-editor`의 유휴 단계는 Kdenlive의 launch 꼬리 뒤에서 다시 쟀고(9.10 D146, `meas-ci:interactive:2026-10-05`), 180 s 단계를 2,872.4 s의 탐침에 대면 모든 반복이 받는 자리에서 CPU −0.3 %, wake +2.9 %, 가장 나쁜 자리에서 +4.5 %와 +3.8 %였습니다(release `meas-ci-probes-2026-10-17`). 포인터로 구동하는 단계는 4,832 s의 탐침에 대어 CPU −0.4 %, wake −0.5 %였습니다(13.3 D35; release `meas-ci-probes-2026-12-02`).
- `office-writer`의 유휴 단계는 1,429 s를 읽었습니다. wake는 탐침 수준의 0.1 % 안이었고, CPU는 120 s 단계가 수준보다 7.5 % 낮게 읽힙니다.

## 8.5 compile이 측정을 재현하는가, 그리고 재현하지 못하는 것

측정이 파일이 된 뒤에는, 파일의 흐름이 측정과 같은 성질을 갖는지가 문제입니다. 답은 6.6절의 두 길에서 다릅니다.

**기록된 thread를 재생하는 entry.** thread마다 깨어난 시각과 CPU를 기록한 반복에서 그대로 가져오므로, 한 프로그램 안에서는 깨어남의 순서도 thread들이 함께 깨어나는 것도 기록의 것입니다(13.3; `dataset/tools/wlc/threads.py`). 프로그램끼리는 서로 독립으로 뽑으므로 두 프로그램이 함께 깨어나던 것은 없습니다. 한 thread가 늦게 돌았을 때 그 늦음이 다음 thread로 번지는지는 응용과 job이 다릅니다(`docs/workload/building-plan.md` §6).

- **응용.** 키 입력이 지나가는 길과 포인터나 operation의 사건이 지나가는 길만 원인을 따라 재생합니다. 그 길에서는 앞의 thread가 늦으면 다음 thread도 늦게 깨어납니다. 나머지 깨어남은 누가 깨웠든 기록된 시각에 옵니다. 바깥에서 온 것(네트워크의 답 등)도, 같은 프로그램의 다른 thread가 깨운 것도 그렇습니다. 그래서 그 길 밖에서는 답을 청한 thread가 늦어도 답은 늦지 않고, 늦은 thread가 깨울 다른 thread도 늦지 않습니다(13.3 spec 결정 9; 13.3 D10). 한 반복이 끝나면 아무 thread도 돌고 있지 않은 지점에서 다른 반복으로 잇습니다.
- **재생하는 job 여덟.** job 안의 한 thread가 다른 thread를 깨운 것은 원인을 따라 재생합니다. 그 밖의 block은 기록된 길이만큼의 잠이라, thread가 늦으면 그 뒤의 일도 그만큼 밀립니다. 예외는 단추로 시작한 백업과 snap 갱신입니다. 이 둘에서는 바깥에서 끝난 block이 job의 시작부터 잰 기록된 시각에 끝나므로, 늦음이 거기서 끊깁니다. 이어 붙이는 일은 없습니다. 반복 하나가 job 하나입니다.

> **왜 이렇게 정했나.** 표에서 뽑던 때의 형식을 13.2의 감사(`_dev/docs/audit/jioh/2026-11-29-the-foreground-model-audit.md`)가 entry마다 판정했습니다. 프로그램의 thread를 하나로 합친 것이 여러 entry에서 결함이었습니다. 예를 들어 `code-editor`는 키 하나에 tree 전체의 CPU 84–93 ms를 물리고 있었는데, 입력을 처리하는 thread가 쓰는 것은 약 20 ms였습니다. 13.3이 그 답입니다. scheduling의 단위를 thread로 두고(결정 4), 기록을 그대로 재생합니다(결정 6).

**표에서 뽑는 entry.** `renderer-hidden`과 나머지 일괄 작업들(6.6절)이 그렇습니다. 테스트(`dataset/tools/tests/test_measured_fidelity.py` 등)가 확인하는 것은 이렇습니다. 표에서 뽑은 값의 평균이 표의 평균과 같은가, component마다 gap 표가 암시하는 wake 빈도가 측정 빈도와 2 % 안인가, 그리고 compile된 흐름이 담은 wake 빈도를 "within 5 % or four standard errors of the count (`feller-ipta50`)"로 맞추는가. 표준오차는 Feller의 갱신 과정(recurrent event) 정리에서 옵니다(9.5 D86).

지켜지지 않는 것은 순서입니다. compiler는 gap과 run을 표에서 **독립적으로** 뽑으므로(9.5 D77), 빈도와 분포는 유지되지만 실제로 어떤 순서로 왔는지(몰려서 오는지)와 함께 깨어나는 것은 유지되지 않습니다. `dataset/tools/meas/burstiness.py`가 그 크기를 잽니다. 1 ms, 10 ms, 100 ms, 1 s 구간마다 wake 수를 세어 분산을 평균으로 나눈 값(dispersion; Poisson 흐름이면 1, 몰리면 1보다 큼)을 측정 흐름과 compile된 흐름에서 각각 구하고 그 비를 봅니다. `renderer-hidden`은 1–100 ms에서 측정이 1.26–1.44배 더 몰려 있습니다(2026-10-17에 읽음). 측정에서 숨은 renderer 열둘은 process를 넘어 함께 깨는데(9.8 D15), Chrome 파일의 renderer task 넷은 각자 독립적으로 compile됩니다. 일괄 작업은 단계의 순서를 잃습니다. 예를 들어 무인 업그레이드에서 `localedef`의 긴 run들은 실제로는 한 덩어리로 돌지만 파일에서는 job 여기저기에 흩어집니다(10.9절).

## 8.6 빌드 혼합

**빌드 혼합.** 어떤 프로그램은 버전을 고정할 수 없었습니다. Google의 Chrome 저장소는 현재 버전만 내주므로 `web-browser`의 38회 반복은 152(29회)와 153(9회)이 섞였습니다. 9.5 D69는 "the application build is pinned where it can be, recorded and stated where it cannot"으로 정했고, 9.5 D93은 두 빌드를 값마다 비교해 page load의 값 하나가 다르다는 것을 밝혔습니다. wake를 시작한 곳에 따라 나눈 뒤(2026-10-31) 다시 읽은 것이 지금 scope에 있습니다. 담은 값 102개 중 101개는 152 반복들의 퍼짐 안 1.54 표준편차 이내에서 같았고, page load의 `gpu/VizCompositorTh`가 사건으로 깨는 부분의 run 평균 하나만 −17.0 %(−2.62 표준편차) 달랐습니다. 그 값은 두 빌드를 합친 값으로 담고, 차이는 scope에 밝혔습니다. `renderer-hidden`은 Chrome 154에서 다시 쟀으므로, 한 브라우저의 두 entry가 서로 다른 빌드의 것이라는 점도 그 scope에 적혀 있습니다.

---

# 9장 · 원자료와 기록: release, 기록 문서, 재현

이 장은 "측정의 원자료는 어디에 있고, 측정의 기록은 어떤 문서들에 나뉘어 있으며, 값을 다시 만들어 보려면 무엇을 하면 되는가"라는 질문에 답합니다. Phase 9의 결정 8(끝내는 조건)이 "every measured value reproduces from the released raw data"를 요구했으므로, 이 경로가 열려 있는지가 값의 신뢰를 정합니다.

## 9.1 왜 release인가

측정 job의 결과는 GitHub Actions의 artifact로 올라갑니다. 그런데 artifact는 기한이 지나면 사라집니다. GitHub 문서는 "By default, checks, workflow runs, commit statuses, and the artifacts and log files generated by workflows are retained for 90 days before they are automatically deleted"라고 적고(`gh-artifact-retention`, 2026-10-16에 읽음), 9.10 D174 등 여러 기록이 같은 기한을 적으며, phase spec decision 6은 `meas-ci:names:2` run의 artifact가 2026-12-09에 만료된다는 것을 Phase 9의 첫 일 가운데 하나로 꼽았습니다. 그래서 캠페인의 원자료는 GitHub **release**(저장소에 태그와 함께 붙는 영구 파일 묶음)로 옮깁니다. id 규칙과 workflow 문서는 이것을 "The raw records of a campaign are one release"라는 규칙으로 적습니다. 다만 2026-09-18부터 2026-09-20까지의 9.5 캠페인들은 release를 나눠 쓰고(예: `meas-ci-2026-09-18`이 세 캠페인의 자료를 담고, `meas-ci:interactive:2026-09-19`는 `meas-ci-2026-09-18`과 `meas-ci-2026-09-28`에 걸침), id 규칙도 이제 그렇게 적습니다.

release를 만드는 것은 바깥으로 공개되는 일이므로, workflow 문서의 loop 7단계는 "the raw records are released (outward-facing: ask first)"라고 적습니다. 실제로 여러 기록이 "by 인지오's decision"이나 "released on 인지오's go-ahead"로 release를 남깁니다(예: 9.12 D54의 `meas-ci-costs-2026-10-08`). release는 앞으로도 손으로 만듭니다(인지오의 결정, 2026-10-16; 9.15 작업 목록 W-0732). 모든 `meas-*` workflow는 `actions/upload-artifact`에서 끝나고, 캠페인을 pool할 때, artifact가 90일에 지워지기 전에 release를 만듭니다.

데이터가 인용하는 캠페인과 그 release를 잇는 기계용 지도가 `dataset/meas-releases.yaml`입니다(9.15, 2026-10-16). 캠페인 태그마다 그 원자료를 담은 release의 태그, 주소, asset마다의 이름과 SHA-256(GitHub API의 `digest`)을 적습니다. 지금(2027-01-01) 지도에는 캠페인 27개, release 26개, asset 항목 776개가 있습니다. asset 하나(`meas-ci-2026-09-18`의 한 zip)는 두 캠페인 아래에 모두 적혀 있어 서로 다른 asset은 775개입니다. `make lint`의 release-map lint(2.7절)가 지도에 없는 캠페인 태그를 실패시키므로, release가 없는 태그는 데이터에 들어올 수 없습니다. 이 지도는 manifest의 입력이 아닙니다.

release에는 착지한 반복만이 아니라 gate에 걸린 job의 report도 들어갑니다. 9.7 D37("the pooled records carry the jobs the gates stopped")의 취지이며, 예를 들어 `meas-ci-background-2026-10-02b`(Tracker)는 "18 pooled + 3 dry + 12 unpooled landings + 32 gated reports"를 담습니다. 무엇을 버렸는지도 공개된다는 뜻입니다.

## 9.2 release 목록

2027-01-01에 `gh release list`로 확인한 release는 65개이고 세 종류입니다. 측정의 원자료가 40개(`meas-ci-*` 39개, `meas-local-*` 1개)로 아래 표의 것들이고, 기록된 thread의 stream이 22개(`threads-*`), 이전 데이터셋의 compile된 build가 3개(`dataset-build-2026-10-26`, `-2026-10-31`, `-2026-11-21`)입니다. 표의 제목은 release에 붙은 것에서 날짜를 줄인 것이고, "담은 것"은 기록 문서들에서 옮겼습니다.

| release | 제목 | 담은 것 |
|---|---|---|
| `meas-ci-2026-08-28` | meas-ci raw data: cli:3, gui:2, names:1, names:2 | Phase 2의 첫 캠페인(지금 어떤 값도 받치지 않음); 9.3이 names:2를 더함 |
| `meas-ci-2026-09-14` | meas-ci raw data: interactive:3, playback:3 (9.5 campaign) | 9.5 D3의 첫 캠페인(4 vCPU, 고정 없음); 9.5 D21의 wake 정의 점검의 데이터 |
| `meas-ci-2026-09-16` | 9.5 follow-up campaign (single-core) | 9.5 D25의 한 CPU 캠페인; D26이 대체(여러 CPU 모델이 섞임) |
| `meas-ci-build-2026-09-18` | 9.6 compile campaign (single-core) | `build-orchestrator`, `compiler-child`, `cpu-batch`(9.6 프로그램들) |
| `meas-ci-background-2026-09-19` | 9.7 background and IO campaign (single-core) | `file-archiver`(그리고 지금 library에 없는 `file-backup`과 SteamCMD의 `game-download`); 9.7 D41의 Valve 통계 snapshot asset |
| `meas-ci-desktop-2026-09-20` | 9.8 browser and comms campaign (single-core) | `chat-client`, `renderer-hidden`의 이전 값(뒤에 `-10-05b`로 대체); 지금 library에 없는 `renderer-visible`, `game-client` |
| `meas-ci-session-2026-09-24` | 9.9 daemons and session campaign (single-core) | `compositor-shell`, `audio-server`, `service-manager`, `message-bus` |
| `meas-ci-2026-09-18` | 9.5 same-machine repeats, the six (single-core) | `office-writer`, `image-editor`, `video-editor`, `video-player`, `audio-player`; `mail-client`의 첫 유휴 반복 43개 |
| `meas-ci-2026-09-20` | 9.5 same-machine repeats, the three re-measured (single-core) | `web-browser`, `video-call` |
| `meas-ci-2026-09-25` | 9.5 code re-measured keys only (single-core) | `code-editor` |
| `meas-ci-2026-09-27` | 9.5 thunderbird-send re-measured keys only (single-core) | `mail-client`의 입력과 send |
| `meas-ci-control-2026-09-27` | the untraced control of 9.5, 9.8 and 9.9 (single-core) | 추적 없는 대조군(8.2절) |
| `meas-ci-2026-09-28` | 9.5 thunderbird-send idle-only repeats added (single-core) | `mail-client`의 유휴 반복 34개 추가 |
| `meas-ci-background-2026-10-01` | 9.10 unattended-upgrade campaign (single-core) | `package-upgrade` |
| `meas-ci-background-2026-10-02` | 9.10 DKMS campaign (single-core) | `module-build-orchestrator`, `module-compiler-child` |
| `meas-ci-background-2026-10-02b` | 9.10 Tracker campaign (single-core) | `file-indexer` |
| `meas-ci-background-2026-10-03` | 9.10 MNIST training campaign (single-core) | `cpu-batch`의 `python3`(CPU 총량) |
| `meas-ci-background-2026-10-03b` | 9.10 HandBrakeCLI transcode campaign (single-core) | `video-transcoder` |
| `meas-ci-background-2026-10-03c` | 9.10 Kdenlive export campaign (single-core) | `cpu-batch`의 `kdenlive_render` |
| `meas-ci-background-2026-10-04` | 9.10 Déjà Dup backup campaign (single-core) | `incremental-backup` |
| `meas-ci-desktop-2026-10-04` | 9.10 Chrome tab-set campaign | `renderer-hidden`의 `count: 4` |
| `meas-ci-desktop-2026-10-04b` | 9.10 launch campaign | 열 entry의 launch 단계; `dataset/launch/`의 아홉 흐름 가운데 일곱이 여기서 옴. 지금 어떤 파일도 읽지 않음(6.9절) |
| `meas-ci-interactive-2026-10-05` | 9.10 Kdenlive idle campaign | `video-editor`의 유휴 단계 |
| `meas-ci-desktop-2026-10-05` | 9.10 Kdenlive launch re-trace | `launch-video-editor` 흐름 |
| `meas-ci-desktop-2026-10-05b` | 9.10 hidden-renderer campaign | `renderer-hidden`의 지금 값과 그 launch |
| `meas-ci-probes-2026-10-05` | 9.10 span probes | 긴 탐침(8.4절) |
| `meas-ci-probes-2026-10-07` | 9.10 upgrade probe | 세션 옆의 무인 업그레이드 탐침 |
| `meas-ci-sched-2026-10-07` | 9.11 runner read of the scheduler tunables | runner 커널의 base slice 읽기 |
| `meas-ci-probes-2026-10-07b` | 9.11 class census | 모든 측정 대상의 scheduling class 조사 |
| `meas-ci-costs-2026-10-08` | 9.12 kernel-cost and LLM-latency campaign | 본문용 커널 비용과 LLM 지연(archetype 아님) |
| `meas-local-m1pro-llm-2026-10-08` | meas-local:m1pro-llm:2026-10-08 — raw records | 인지오의 M1 Pro 노트북 관찰(`meas-ci` 아님, 9.12 D110) |
| `meas-ci-probes-2026-10-17` | 9.15 Kdenlive idle span probe | `video-editor` 유휴 단계의 긴 탐침(8.4절) |
| `meas-ci-probes-2026-09-20` | 9.5 long-phase probes | settle을 정한 9.5의 긴 단계 탐침(`thunderbird-send`, `chrome`, `code`, `webrtc`; 6.5절) |
| `meas-ci-probes-2026-09-23` | 9.9 session long-phase probes | `service-manager`와 `message-bus` scope의 run 안 흩어짐을 읽은 9.9 session 캠페인의 긴 단계 탐침 36, 41, 44(세 탐침을 release로 낸다는 9.16 D5에 따라 2026-10-17에 공개) |
| `meas-ci-interactive-2026-10-31` | GIMP repeats on the runners' new kernel, not pooled | 새 kernel에서 돈 GIMP 반복 8–13; 묶지 않고 `image-editor`의 한계(7.5절)의 증거로 |
| `meas-ci-background-2026-11-20` | 11.3 MNIST training re-measurement (single-core) | `cpu-batch`의 `python3`의 두 block 값 |
| `meas-ci-probes-2026-12-02` | 13.3 Kdenlive driven span probe | `video-editor` 구동 단계의 긴 탐침(8.4절) |
| `meas-ci-background-2026-12-27` | 14.8 five jobs named for how their run starts (single-core) | `package-upgrade-typed`, `module-build-orchestrator-typed`, `module-compiler-child-typed`, `incremental-backup-button`, `package-lists-update`, `snap-refresh` |
| `meas-ci-interactive-2026-12-27` | 14.8 VS Code while make -j8 prints in its built-in terminal | `code-editor-build-output`, 키를 치지 않는 쪽 |
| `meas-ci-interactive-2026-12-27b` | 14.9 VS Code typed into while make -j8 prints in its built-in terminal | `code-editor-build-output`, 치는 쪽 |

이름에 주의할 점이 있습니다. 2026-09-24의 session campaign release는 `meas-ci-session-2026-09-24`입니다. 이름이 `meas-ci-2026-09-24`인 release는 없습니다. 다만 `meas-ci-2026-09-18`과 `meas-ci-2026-09-20`은 2026-09-24에 공개되었습니다(9.5 D70의 fold-in 때). 그리고 release 이름의 날짜는 캠페인 태그의 날짜와 같은 규칙(첫 batch를 띄운 날)을 따르므로, 공개된 날과 다를 수 있습니다.

**`threads-*` release는 다른 종류입니다.** 원자료가 아니라 원자료에서 만든 것이기 때문입니다. `thread_fold_in.py`가 위 표의 release에서 반복마다 thread별 stream을 만들고, 그 파일을 entry마다 release 하나로 냅니다. `dataset/thread-streams.yaml`이 그 등록부입니다. entry 18개(`cpu-batch`는 `kdenlive_render`만)마다 stream이 있는 release, 원자료의 캠페인 태그, asset마다의 SHA-256과 크기를 적고, `dataset/tools/fetch_streams.py`가 내려받아 해시를 확인합니다. 등록부가 가리키는 release는 18개입니다. 나머지 넷은 새 판으로 바뀐 것 둘(`code-editor-build-output`과 `kdenlive_render`의 첫 판)과 library를 떠난 entry의 것 둘(`game-client`, `game-download`)입니다.

2026-10-10 감사는 데이터 공개에 대해 네 가지를 적었습니다. "no release URL/asset hash beside values (only replay streams carry release+asset); no LICENSE; SWELL-derived `dataset/stimulus/` is CC-BY-NC-SA; releases made manually (workflows end at upload-artifact)." 값 옆에 release URL과 asset 해시가 없고(replay 흐름만 가짐), LICENSE가 없으며, SWELL에서 파생한 자극 흐름은 CC-BY-NC-SA 4.0이고, release는 손으로 만든다는 것입니다. 9.15가 넷을 모두 다뤘습니다.

- **LICENSE.** 9.15 spec decision 12(2026-10-14)대로 두 파일이 생겼습니다. 저장소 맨 위의 `LICENSE`는 코드를 MIT로, `dataset/LICENSE`는 데이터셋의 데이터(code가 아닌 `dataset/`의 파일, compile된 `dataset/build/`, 측정 release의 asset)를 CC-BY-NC-SA-4.0으로 둡니다. 저작권자는 두 파일에 적혀 있습니다. `dataset/LICENSE`는 자극 흐름과 SWELL-KW 입력 창의 출처로 SWELL-KW(Koldijk et al., 2014, DANS, CC-BY-NC-SA-4.0)를 밝히고, 136M Keystrokes에서 자른 `aalto-*` 창은 이 licence에 들지 않고 그 출처의 조건(비상업적 연구, 저자 표시)으로 배포된다고 적습니다(인지오의 결정, 2026-10-16).
- **값 옆의 release 주소와 해시.** 캠페인 단위의 기계용 지도 `dataset/meas-releases.yaml`과 그 lint로 정했습니다(9.1절; 인지오의 결정, 2026-10-16). 사람용 요약은 `measurement-overview.md` §9의 release 표입니다.
- **손으로 만드는 release.** 그대로 손으로 만들고, 문서가 그렇게 말합니다(9.1절).
- **compile된 데이터셋의 공개.** 파일들은 공개하지 않습니다. 모두 합쳐 1.86 TB라 build도 파일을 남기지 않고, 필요한 파일만 저장소와 `threads-*` release에서 다시 만들어 commit된 manifest의 해시에 댑니다(`make files`; `dataset/README.md`, "The compiled dataset").

`dataset/README.md`는 이것을 "Licence and data availability" 절에 적습니다.

> **열린 자리.** 2026-10-16에는 논문을 제출할 때 저장소의 태그와 compile된 build의 snapshot을 DOI를 발급하는 데이터 저장소에 올리기로 했습니다(인지오의 결정; 9.15 작업 목록 W-0733). 그때의 build는 몇 GB였습니다. 1.86 TB가 된 지금도 그 결정이 유효한지, 대신 무엇을 올릴지는 기록에 없습니다. 인지오가 정합니다.

## 9.3 기록이 나뉘어 있는 곳

측정 하나의 이야기는 여러 문서에 나뉘어 있습니다. 어디에 무엇이 있는지를 한 표로 정리합니다.

| 문서 | 무엇이 있나 | 상태 |
|---|---|---|
| `_dev/research/jioh/measurement-campaign-workflow.md` | 모든 캠페인이 따르는 규칙: 측정값의 정의, stability rule, 예외, 첫 실행 전 할 일, 도구, loop | 2026-09-19 고정, 2026-09-24까지 개정 |
| `_dev/research/jioh/measurement-campaign-record.md` | 캠페인마다 반복 수, 규칙이 덮는 값, 가장 넓은 반폭, 무엇이 멈추게 했나, 기계 뽑기; 2026-09-24의 반폭 단서; 대조군 결과 | 14.9까지 기록 |
| 각 조각의 `campaign/method.md` | 그 캠페인의 설계(목록, 첫 batch, 단계, 입력), 날짜를 단 개정 | 캠페인마다 |
| 각 조각의 `campaign/results/` | `pooled.json`, `results.md`(pool이 쓴 그대로) | 캠페인마다 |
| 각 조각의 `campaign/machine-draws.md` | job마다 뽑힌 CPU 모델 | 캠페인마다 |
| 각 조각의 `changelog.md` | 측정에 관한 결정(설계, 예외, 반복 추가, fold-in, release) | 조각마다 |
| `dataset/archetypes.yaml`의 entry | `validation_stats`(`referee`, `run`, `stats`, `scope`), `modeling_notes` | 지금 값 |
| `docs/workload/measurement-overview.md` | 사람을 위한 요약: 원칙, 측정 archetype, 파이프라인, 정의, 규칙, 예외, 검사, 캠페인과 release, 문헌, 주장의 범위 | 지금의 library |

`measurement-campaign-record.md`의 첫 문단은 각 행을 어떻게 다시 만드는지까지 적습니다. "Each row regenerates with `dataset/tools/meas/loop/pool_runs.py <family>/<app> --since 10`"이고, 캠페인마다 `--since` 값(그 캠페인의 첫 run 번호)과 제외할 반복이 이어집니다(예: `chrome`: `--since 438 --exclude 16@35712250969`). 즉 이 기록은 결과의 사본이 아니라 결과를 다시 계산하는 명령의 목록이기도 합니다.

이 기록을 읽을 때 하나를 알아 두십시오. 맨 앞 Campaigns 표는 태그 18개만 싣습니다. 9.10의 나머지 캠페인(Tracker, MNIST, HandBrake, Kdenlive export, Déjà Dup, Chrome 탭, launch, Kdenlive 유휴, 숨은 renderer)은 본문 절에만 있습니다. 데이터가 인용하는 캠페인 전부의 목록은 `dataset/meas-releases.yaml`입니다.

## 9.4 다시 만들어 보는 길

측정값이 원자료에서 다시 나오는지는 네 층에서 확인할 수 있습니다.

**1. 원자료 → pooled record.** release의 asset을 내려받아 `pool_runs.py`(또는 family의 `pool.py`)를 돌리면 `pooled.json`이 다시 나옵니다. 이 단계의 재현은 테스트에 들어 있지 않고, 9.16의 측정 감사(2026-10-17)가 release를 내려받아 직접 해 보았습니다(`_dev/research/jioh/task-9.16-exit-audits/meas/repro-table.md`). TODO 9.16 줄이 구체적인 경우를 적었습니다. 예: "from 9.5 (D75): the three periodic pools' `cycle` blocks reproduce from releases `meas-ci-2026-09-18` and `meas-ci-2026-09-20` with `pool.py` at `cc51eb8`", "from 9.9 (D26, D47): reproduction from release `meas-ci-session-2026-09-24` with the tooling of 9.9 D47", "from 9.5 (D94, D97): `mail-client`'s 77-repeat idle pool reproduces from releases `meas-ci-2026-09-18` and `meas-ci-2026-09-28` at `0aa25ac`". 도구가 그 뒤에 바뀌었을 수 있으므로 커밋까지 고정해 둔 것이고, 셋 모두 그 커밋의 도구로 기록과 같게 재현되었습니다. 감사 전체로는 60행에서, 재현하지 않은 행(`meas/repro-findings.md`)을 data 묶음(커밋 `17f28d7f`)이 고친 뒤 모든 값이 release에서 재현됩니다. session entry의 run 안 흩어짐은 9.16 D5(release가 없던 session 캠페인의 긴 단계 탐침 셋을 release로 낸다는 결정)가 공개한 release `meas-ci-probes-2026-09-23`에서 재현됩니다(9.16 기록 `README.md`; 9.2절).

**2. pooled record → `archetypes.yaml`.** 이 단계는 테스트가 매번 확인합니다.

- `test_meas.py::test_the_fold_in_regenerates_the_nine_entries_from_the_pooled_records` — 9.5의 아홉 entry.
- `test_meas_desktop.py::test_the_fold_in_regenerates_the_library_s_entries_from_the_pooled_record` — 9.8과 9.10의 desktop entry.
- `test_meas_session.py::test_the_fold_in_regenerates_the_four_entries_from_the_pooled_record` — 9.9의 넷.
- `test_measured_fidelity.py::test_the_batch_tables_regenerate_from_the_pooled_records` — 컴파일과 백그라운드 entry의 batch-loop 표(`batch_fold_in.py --check`와 같은 일).

**3. 원자료 → 기록된 thread의 stream.** 재생하는 entry에서는 이 층이 파일에 실제로 들어가는 것입니다. `thread_fold_in.py`가 원자료 release에서 stream을 만들고, `thread-streams.yaml`이 그 SHA-256을 고정하며, `fetch_streams.py`가 내려받을 때마다 대조합니다. 원자료에서 stream이 다시 나오는지는 `thread_fold_in.py --check`가 봅니다.

**4. 규칙, 목록, library, stream → compile된 workload.** 같은 입력은 바이트까지 같은 파일을 냅니다. manifest(`dataset/build.manifest.json`)가 입력과 5,618개 파일의 해시를 고정합니다. `make check`는 입력이 manifest를 만들 때의 것인지를 보고, `make check-files`는 입력의 해시로 뽑은 파일 몇을 다시 compile해 댑니다. CI는 push마다 그렇게 뽑은 12개를 compile합니다(`.github/workflows/dataset.yml`).

---

# 10장 · 측정값 하나를 끝까지: `package-upgrade`의 26.385초

이 장은 2.8절의 길을 반대 방향으로 걷습니다. 측정 job 하나에서 출발해, 그 숫자가 `archetypes.yaml`의 태그와 job 목록(`lists.yaml`)의 `bind_source`에 이르기까지를 한 단계씩 따라갑니다. 질문은 "이 숫자 하나가 근거를 얻기까지 정확히 무엇이 일어났는가"입니다.

## 10.1 왜 이 값을 골랐나

`package-upgrade`는 Ubuntu 24.04가 기본으로 켜 두는 무인 업그레이드(`unattended-upgrades`)의 설치 단계를 담은 archetype입니다. 이 값을 고른 이유는 셋입니다. 첫째, 하중이 큽니다. CPU 총량 26.385 s를 묶는 것은 job 목록의 `upgrade` 하나이지만, 데이터셋의 파일 5,618개 가운데 896개가 그 job을 담습니다(`dataset/build.index.json`에서 셈). 둘째, 캠페인이 작습니다(9회 반복). 셋째, 결정부터 compile까지 모든 단계의 기록이 한 날(2026-10-01)에 몰려 있어 따라가기 쉽습니다.

## 10.2 왜 이것을 재게 되었나: 결정들

**9.10 D3, 바꿀 대상.** 이전의 C7 파일들은 원하지 않는 작업으로 `clamscan`(ClamAV의 바이러스 검사)을 넣었습니다. 9.10 D3(2026-10-01)은 이것을 Ubuntu 24.04의 stock 무인 업그레이드로 바꾸고, 그것을 runner 캠페인으로 재기로 했습니다. 기록된 이유는 이렇습니다. ClamAV 문서 스스로 "designed especially for e-mail scanning on mail gateways", "ClamAV is not a traditional anti-virus or endpoint security suite"라고 하고, 어떤 ClamAV 패키지도 예약 검사를 싣지 않으며(2026-09-13 검증의 C-plain-2도 `CONTRADICTED`였습니다), Debian popcon에서 ClamTk의 정기 사용은 0.11 %입니다. 반면 `unattended-upgrades`는 Ubuntu 24.04.5.1 데스크톱의 기본 층에 있고, 기본으로 켜져 있으며, 매일 06:00에 최대 60분 지연으로 돕니다. 결정 3이 말한 "현실 주장이면 관찰이 있어야 한다"를 따라, 존재가 확인되는 stock 작업으로 바꾼 것입니다.

**9.10 D36, 어떤 날의 업그레이드인가.** 업그레이드의 일의 양은 그날 설치될 업데이트에 달렸습니다. D36은 "one real day's security updates"를 재기로 하고 2026-07-27을 골랐습니다. 그날은 glibc 2.39-0ubuntu8.7 → 8.8, 바이너리 넷(`libc-bin`, `libc6`, `libc6-dbg`, `locales`)이었습니다. 기록된 이유는 한 해(2025-10-01 – 2026-09-30) 동안 기본 층의 1,488개 바이너리에 대한 일별 업데이트 조사(S3-58)입니다. 아무것도 없는 날이 222일(61 %), 커널이 아닌 업데이트가 있는 날이 125일(34 %)로 그 중앙값이 소스 패키지 둘, 바이너리 넷, 새 커널이 있는 날이 18일(5 %)이었습니다. 바이너리 넷은 125일의 중앙값이고, 그런 날 여덟 가운데 2026-07-27이 가장 최근이었습니다.

**9.10 D37, D38, 상태와 경계.** 매 반복은 영어 기본 설치의 기본 층(1,445개 바이너리)을 2026-07-27T00:00Z 시점의 archive로 chroot 안에 짓고, 2026-07-28T00:00Z의 archive에 대해 내려받기 단계(`apt.systemd.daily update`)를 돌린 뒤, 설치 단계(`apt.systemd.daily install`)만 측정 CPU에서 잽니다. 영어 설치는 design입니다. dry run(run 36843481310)이 보여 준 것 때문에 unit의 `apt-helper wait-online` 단계는 빼고 밝혔습니다. chroot 안에서는 `systemctl is-active`가 세 네트워크 관리자 모두에 성공을 답해 대기 프로그램 셋이 다 돌았고, 그중 하나가 30 s를 기다려 56 s 단계의 27 s를 CPU 없이 채웠기 때문입니다. 온라인 데스크톱은 그 상태에 있지 않습니다.

**9.10 D39, D40, 형식과 이름.** 측정된 job은 916개의 짧은 프로세스가 이어지는 포화된 사슬이었으므로, entry는 `cpu-batch`의 batch-loop 형식을 따르되 프로세스 tree 전체에서 "voluntary block 사이의 run"과 "그 뒤의 block"을 모읍니다(D39). task의 이름은 `/usr/bin/unattended-upgrade`의 comm인 `unattended-upgr`(15자로 잘림)이고, entry id는 `package-upgrade`입니다(D40). CPU의 대부분(76 %)은 `locale-gen`이 18개 영어 locale을 컴파일하는 `localedef`의 것이지만, 이름은 tree 전체를 대표합니다.

**9.10 D17, 통째로.** 일괄 작업은 측정된 전체를 돌리고, 파일 길이가 그에 맞춥니다. 그래서 `total_work`는 측정된 CPU 총량 그 자체입니다.

## 10.3 방법 문서: 띄우기 전에 정한 것

캠페인을 띄우기 전에 `_dev/research/jioh/task-9.10-scenarios-timelines/campaign/upgrade/method.md`(2026-10-01)가 7.4절의 네 가지를 정했습니다.

- **목록**: `upgrade-install` 단계의 run between voluntary blocks와 block per run(각각 표가 담는 평균으로, 비율 추정량), 그리고 CPU 총량(반복별 값으로). 프로세스 수는 보고만 하고 담지 않습니다.
- **허용 오차**: workflow의 5 %, 시간 표에는 1 µs. "this campaign reports no comparison of carried values, so the 5 % rests on the workflow's ground alone."
- **첫 batch**: 반복 1–5, 규칙의 최소. dry run은 job 하나라 퍼짐을 예측할 수 없기 때문입니다.
- **유효성**: gate가 EPYC 7763에서 열림; 모든 반환 코드 0(perf record의 130 제외); 층이 빠지거나 넘치는 패키지 없이 지어짐; 내려받기가 패키지 넷을 받음; 설치가 넷을 8.7 → 8.8로 바꾸고 로그에 "All upgrades installed"; 모든 반복에서 같은 변경 집합; chroot에 `/run/systemd/system` 없음.

## 10.4 trigger와 workflow

campaign은 `.github/campaign-background.json`의 `apps`에 `upgrade`를, `repeats`에 번호들을, `cpu_model`에 `EPYC 7763`을, `mode`에 `full`을 써서 push하면 시작됩니다(`loop/launch.py`가 파일을 쓰고 커밋하고 push합니다). `meas-background.yml`의 plan job이 이를 읽어 `(upgrade, k)`의 matrix를 만들고, run job마다 새 runner에서 `bash dataset/tools/meas/background/run.sh upgrade <k> full`을 돕니다(제한 시간 330분, 동시 최대 5).

## 10.5 job 하나의 안

`background/run.sh`의 `upgrade` 부분이 하는 일을 순서대로 적습니다(파일의 주석과 코드에서).

1. `spec.json` 기록, machine gate. 다른 모델이면 여기서 끝.
2. harness CPU에서 `mmdebstrap`을 설치하고, `upgrade-layer.txt`의 1,445개 패키지로 chroot를 짓습니다. archive는 `http://snapshot.ubuntu.com/ubuntu`의 `20260727T000000Z` 시점입니다. 층의 SHA-256(`b137960b…`), 빠진 패키지 수, 넘친 패키지 수를 기록합니다.
3. chroot의 `/run`은 runner의 것이 아닌 새 tmpfs입니다. 주석의 이유: "with /run/systemd/system absent the packages' scripts cannot reach the runner's systemd, and ischroot holds, as on any chroot." 패키지 스크립트가 runner 자신의 systemd를 건드리지 못하게 하는 것입니다.
4. harness CPU에서 `apt.systemd.daily update`를 `20260728T000000Z`의 archive에 대해 돌립니다.
5. 측정 단계: `phase upgrade-install -- sudo taskset -c "$MEAS_CPU" chroot "$r" … /usr/lib/apt/apt.systemd.daily install`. 이 명령 전체가 측정 CPU에 고정되고, `perf sched record -a`가 harness CPU에서 전체를 기록하며, taskstats listener가 측정 CPU에 등록됩니다.
6. 결과: 받은 수(4), 바뀐 수(4), 변경 집합의 SHA-256, "All upgrades installed" 여부 등을 `report`에 씁니다. `pooled.json`의 `also.state`에 반복마다 `'downloaded': '4', 'changed': '4', 'changed_sha256': '2c64508e…', 'uu.all_installed': '1'`이 남아 있습니다.
7. artifact `meas-background-upgrade-r<k>-full`을 올립니다.

## 10.6 기계 뽑기

`campaign/upgrade/machine-draws.md`는 job마다 무엇을 뽑았는지 적습니다. 요약은 "Full mode, runs #100–#105: 15 jobs, 9 drew the EPYC 7763 and landed (60 %), 6 were stopped by the machine gate — AMD EPYC 9V45 2, AMD EPYC 9V74 2, Intel Xeon Platinum 8370C 1, Intel Xeon Platinum 8573C 1"입니다. 표를 보면 반복 4는 run #100(9V45), #101(9V74), #102(9V74), #103(8573C)에서 네 번 걸린 뒤 #104에서 착지했습니다. workflow 문서의 loop 2단계는 같은 작업에서 gate에 걸린 job을 "the next index (identical work)"로 다시 띄우라고 하지만, batch가 이미 이름 붙인 번호는 예외입니다. "a batch's gated indices … are relaunched together in one push (2026-09-20 and 2026-09-25, 인지오's decisions): they are the indices the batch already named, and every one of them has to land for the batch." 반복 4는 첫 batch(1–5)가 이름 붙인 번호이므로 같은 번호로 착지할 때까지 다시 띄워졌습니다.

## 10.7 pool과 규칙

`background/pool.py`를 `--cpu-model "EPYC 7763"`으로 돌리면 아홉 반복의 `pooled.json`과 `results.md`가 나옵니다. 9.10 D45의 기록대로, 첫 batch(반복 1–5)에서 block per run은 통과했지만 run between voluntary blocks(±6.31 %)와 CPU 총량(±7.72 %)은 통과하지 못했고, pool이 아홉을 예측했습니다. 9.7 D26에 따라 반복 6–9를 한 batch로 더했고(run #105), 아홉에서 규칙이 섰습니다. `results/results.md`의 stability 표(8,303행 근처)는 이렇습니다.

| quantity | repeats | mean | cv | 95 % half-width | leave-one-out | needed at this spread | passes |
|---|---|---|---|---|---|---|---|
| upgrade-install run between voluntary blocks (µs) | 9 | 1797.7576 | 4.0% | ±3.1% | 1.0% | 6 | yes |
| upgrade-install block per run (µs) | 9 | 8.8975 | 7.8% | ±6.0% | 1.7% | 5 | yes |
| upgrade-install CPU total (µs) | 9 | 26384689.8889 | 4.9% | ±3.8% | 1.3% | 7 | yes |

block per run은 ±6.0 %로 5 %를 넘지만 통과입니다. 반폭의 절대값이 ±0.53 µs로 1 µs 바닥 안이기 때문입니다(7.2절). "leave-one-out"은 반복 하나를 뺐을 때 평균이 가장 크게 움직이는 정도이고, "needed at this spread"는 지금의 퍼짐이면 몇 번에서 통과했을지입니다. CPU 총량은 일곱 번이면 통과했을 퍼짐인데 아홉에서 멈춘 것은, batch를 예측치까지 한꺼번에 채웠기 때문입니다.

`pooled.json`은 같은 결과를 기계가 읽는 형태로 담습니다. 맨 위에 `tag: meas-ci:background:2026-10-01`과 `machine: EPYC 7763`, 그리고 `runs.upgrade` 아래에 `repeats: [1, …, 9]`, 반복마다 `cpu_model`(모두 "AMD EPYC 7763 64-Core Processor"), `kernel`(모두 `6.17.0-1022-azure`), `run_id`(예: 반복 1은 `36847549673`, 반복 2와 3은 `36847096521`, 반복 4는 `36848289469`, 6–9는 `36851095354`)가 있고, `stability` 아래에 위 표의 숫자들이 있습니다.

반복별 CPU 총량을 펼쳐 보면(9.14 reads R2) 25.559, 25.247, 25.563, 27.245, 29.155, 25.724, 25.413, 26.174, 27.381 s이고 평균이 26.385 s입니다. 기록은 여기서 한 가지를 더 밝힙니다. "repeats 4, 5 and 9 ran 6–14 % above the mean of the other six in identical work, `unattended-upgrade`'s own Python 21–50 % above them (repeats 4 and 5)." 같은 CPU 모델, 같은 작업인데 반복마다 6–14 % 차이가 있었고, 규칙은 아홉에서 그것을 흡수했습니다. 이것이 한 CPU 모델만 받아도 남는 퍼짐의 크기입니다.

## 10.8 기록과 release

결과는 세 곳에 남습니다.

- `measurement-campaign-record.md`의 "9.10 — `package-upgrade`" 절: 반복 1–9, 유효성, 15 job 중 9 착지와 걸린 모델, 첫 batch가 실패해 아홉으로 늘린 경위, 세 값의 표, 함께 보고한 것들(916 프로세스, 단계 동안 CPU 0.990–0.994, `localedef` 72.8–76.5 %, taskstats/perf 0.980–0.982).
- `task-9.10-scenarios-timelines/changelog.md`의 D45: 위 내용과 함께 release, fold-in, 다시 묶은 열한 파일, compile 결과(100개 artifact 중 24개가 바뀜, 파일별 demand 변화).
- GitHub release `meas-ci-background-2026-10-01`(2026-10-01T12:20:45Z 공개): D45의 "published on 인지오's go-ahead".

## 10.9 fold-in: `archetypes.yaml`에 들어가기

`batch_fold_in.py`가 `pooled.json`의 두 표를 읽어 `package-upgrade` entry의 `params`에 씁니다. 표는 6.6절의 형식(열 개 분위수, 최솟값, 최댓값, 열한 구간 평균)이고, 태그는 캠페인입니다.

```yaml
      upgrade_run:
        {dist: quantiles, p: [4, 4, 4, 4, 7, 60, 313, 707, 3863, 1041069], min: 3, max: 2667594,
         means: [3.404, 4, 4, 4, 4.932, 30.891, 149.47, 581.806, 1366.482, 62863.079, 1115870.066],
         sampling: per-iteration, source: "meas-ci:background:2026-10-01"}
```

이 표를 읽는 법을 하나 적어 두면, run의 중앙값(p50)은 7 µs밖에 안 되지만 p99.9는 1,041,069 µs(약 1 s)이고 최댓값은 2.67 s입니다. 짧은 프로세스 수백 개의 짧은 run 사이에 `localedef`의 긴 run이 섞여 있기 때문입니다. 그래서 평균(마지막 구간 평균 1,115,870 µs가 크게 끌어올림)이 1,798 µs가 됩니다. 이 극단을 버리지 않고 구간 평균으로 들고 다니는 것이 "a table's mean is the sample's mean"의 의미입니다.

entry의 `validation_stats`는 출처를 사람이 읽을 수 있게 펼칩니다.

- `referee: meas-ci`
- `run: "background:2026-10-01; repeats [1-9]; runs 36847096521, 36847549673, 36848289469, 36851095354"`
- `stats`: 세 값과 반폭, 반복별 범위, 프로세스 수, 반복 4, 5, 9의 차이.
- `scope`: "One observation (phase decision 2; 9.10 D3, D36-D38): the stock Ubuntu 24.04 unattended upgrade's install stage … Pinned to one CPU of a GitHub-hosted ubuntu-24.04 runner (4 vCPU AMD EPYC 7763, kernel 6.17.0-1022-azure), the rest of the machine idealised; the runner's agent processes share the measured CPU outside the process tree; no desktop session. … 9 same-machine repeats under the machine gate; the stability rule holds on all three values. Values are this software on this machine, not desktop truth (9.5 D10)."

`modeling_notes`는 우리가 그 위에 얹은 것을 밝힙니다. 예: "The stages' order and the process count are not carried: the loop draws runs independently, so the `localedef` runs … fall anywhere in the job rather than in one 20 s stretch." 실제 job에서는 `localedef`가 한 덩어리로 몰려 도는데, batch loop는 run을 독립적으로 뽑으므로 그 순서가 흩어진다는 것입니다(8.5절의 순서 위협과 같은 종류입니다). 또 "Another day's pending set is another job"이라고, 이 값이 2026-07-27이라는 하루의 업그레이드라는 범위를 적습니다.

**CPU 총량은 entry에 없습니다.** `package-upgrade`의 `binding_params`는 `[total_work]`이고, 개수나 총량 같은 binding 값은 library가 담지 않습니다(`archetypes.yaml` 머리말: "Counts never carry values here"). 그래서 26.385 s는 다음 단계, job 목록으로 갑니다.

## 10.10 job 목록과 파일

`dataset/lists.yaml`의 `upgrade` 항목이 이 값을 묶습니다.

```yaml
  - id: upgrade
    program: unattended-upgrade
    library: [package-upgrade]
    measurement: "meas-ci:background:2026-10-01"
    bind: {total_work: 26.385s}
    bind_source: {total_work: "meas-ci:background:2026-10-01"}
    start: {by: mechanism, mechanism: "apt-daily-upgrade.timer, whose service runs apt.systemd.daily install and unattended-upgrade"}
    references: [apt, unattended-upgrades]
```

µs 단위 평균 26,384,689.89를 밀리초까지 반올림한 것이 26.385 s입니다. `lint_bound_sources`가 `bind_source`의 형식을 확인합니다(2.7절). 항목에는 숫자 말고 시작도 있습니다. timer가 시작하는 run이므로(`by: mechanism`) compiler는 이 job에 "미뤄도 되는 작업"이라는 라벨을 씁니다. 사용자가 친 `apt upgrade`는 따로 잰 다른 archetype(`package-upgrade-typed`)이고 다른 라벨을 받습니다.

이 값은 파일의 모양에도 들어갑니다. 첫 job은 60 s에 시작하고, 둘째 job은 첫 job의 CPU 총량의 절반이 지나면 시작합니다. 모듈 build가 뒤따르지 않는 `upgrade`가 첫 job이면 둘째는 그 13.2 s쯤 뒤입니다. 시작한 작업은 자기 CPU 총량만큼의 시간이 지나기 전에는 끝날 수 없으므로(CPU가 하나이므로), 어떤 조건 아래에서도 두 job이 겹칩니다. 파일의 길이도 이 총량에서 나옵니다. 파일 안의 모든 일을 더해, 어떤 조건에서도 마지막 job이 그 안에 끝나는 길이를 compiler가 계산하고, compile한 파일마다 다시 확인합니다(`_dev/docs/spec/jioh/task-14.9-the-eleven-shapes.md`, 결정 9와 10). 측정값 하나가 실험 설계의 길이를 정하는 사례입니다.

그다음은 compile입니다. 같은 입력은 같은 바이트를 내고, `dataset/build.manifest.json`이 그 해시를 고정합니다(9.4절).

## 10.11 이 숫자가 주장하는 것과 주장하지 않는 것

정리하면, 26.385라는 숫자는 다음을 주장합니다. "2026-07-27의 glibc 보안 업데이트를 영어 기본 층의 chroot에 설치하는 stock 무인 업그레이드의 설치 단계는, GitHub-hosted runner의 AMD EPYC 7763 CPU 하나에 고정되었을 때, 아홉 번의 독립된 측정에서 평균 26.385 s(95 % 반폭 ±3.78 %)의 CPU를 썼다."

그리고 다음은 주장하지 않습니다.

- 데스크톱에서 업그레이드가 얼마나 걸리는가(다른 CPU, 다른 날의 업데이트, init이 있는 실제 시스템).
- 다른 날의 업그레이드(아무것도 없는 날은 `unattended-upgrade` 혼자 몇 초, 커널이 오는 날은 커널과 initramfs가 더해짐 — `modeling_notes`).
- 업그레이드가 쓰는 nice 19의 일을 낮은 우선순위로 다룬 것(9.11 D20: `apt-check`와 `dpkg`의 nice 19 일이 pool CPU의 2.67 %). 이 프로세스들은 실행 중에 시작되는 자식이라 프로세스 표에 없고, 이 몫도 job의 프로세스가 가진 값으로 돕니다.
- 그 단계 순서(위의 `modeling_notes`).

이 목록이 결정 1의 "whole claim — object, unit, statistic, scope and population"을 측정값에 적용한 모습입니다. 대상은 무인 업그레이드의 설치 단계, 단위는 CPU µs, 통계량은 아홉 반복의 평균(반복별 값의 t 구간), 범위는 그날의 업데이트와 chroot와 runner, 모집단은 EPYC 7763 runner의 job들입니다.

---

# 11장 · runner가 볼 수 없는 것

이 장은 "결정 5가 'stated limitation'이라 부른 그 한계는 구체적으로 무엇이고, runner가 볼 수 없는 것은 각각 어디서 왔는가"라는 질문에 답합니다. 6장부터 10장이 "무엇을 쟀는가"였다면, 이 장은 "무엇을 재지 못했는가"입니다. 이 질문은 결과가 말할 수 있는 범위를 정합니다.

## 11.1 장소의 목록

`measurement-overview.md` §11은 측정값이 무엇을 주장하는지 한 문단으로 적습니다. "Every measured value is this software on this machine: a GitHub-hosted runner, one pinned AMD EPYC 7763 core shared with the runner's own agent, no GPU, no display refresh, no sound device, no human, one CPU model over some fourteen weeks and three kernels (§8). The machine is x86-64. The values are not desktop truth. The precision stated is precision on that configuration — reproducibility, a separate property from representativeness. No value was checked against a desktop in use." 디스플레이는 그 아래 항목들이 따로 적습니다(응용은 Xvfb의 X11 client로, 세션은 Wayland 세션에서 잼).

항목별로 풀면 이렇습니다.

| runner에 없는 것 | 그 결과 | 기록 |
|---|---|---|
| 실제 화면과 주사율(vsync) | Chromium은 vsync 없이 기본 60 Hz 타이머로 compositor를 돌림: 60 Hz의 주기는 있으나 실제 화면의 위상은 없음. Qt Quick의 threaded render loop는 software rasteriser가 주지 않는 blocking buffer swap에 맞춰 돌아 렌더링 경로의 wake 빈도가 과대 | 9.5 D24 |
| GPU | `--disable-gpu`로 래스터화와 합성을 CPU 스레드가 하므로, 그 스레드들의 run 길이가 GPU 데스크톱보다 길게 잡힘. 얼마나 긴지는 어떤 출처도 말하지 않음 | 9.5 D24 ("by an amount no source states") |
| 소리 장치 | mpv는 `--ao=null`로, 오디오 서버를 거치지 않음. Azure 커널에 `CONFIG_SND`가 없음 | 9.5 D11; 9.9 D8 |
| 사람 | 입력은 기록을 재생한 것(SWELL-KW 키만, 포인터 없음). GIMP와 Kdenlive는 관찰된 입력이 없어 스크립트로 만든 포인터 반복(design) | 9.5 D4, D5, D28; `measurement-overview.md` §4 |
| 여러 CPU, 다른 CPU 모델 | 한 CPU에 고정, 한 모델(EPYC 7763), 한 기간 | 9.5 D21; 9.6 D10 |
| 데스크톱의 디스플레이 서버 | 응용 entry는 Xvfb의 X11 client로 잼(예: Kdenlive의 `QXcbEventQueue`, mpv `--vo=x11`), 세션 entry는 Wayland 세션에서 잼; Wayland 데스크톱에서 각 프로그램이 어떻게 도는지는 관찰하지 않음 | 9.10 D172 (D28의 X11 문장을 다시 씀) |
| 실시간 우선순위 부여 | 헤드리스 runner에서 RTKit(데스크톱 프로그램에 실시간 우선순위를 나눠 주는 서비스)이나 세션에 실시간 스레드를 청하는 프로그램은 venue가 주는 만큼만 받음: 통화의 오디오 worker도 NORMAL nice 0("no RTKit in the venue"). 파일에서도 값은 프로세스마다 하나이고, 자기 프로세스와 policy가 다른 thread는 자기 값을 갖지 않음 | 9.11 class census (`classes/audit.md`); 14.5–14.8 spec 결정 19 |
| 사용 중인 데스크톱 세션 | 세션은 "terminal idle state"(화면이 잠기고 꺼짐)에서만 잼; 사용 중이거나 막 떠난 데스크톱은 덮지 않음. 그래서 파일은 세션의 103개 프로세스를 나열하되, job의 첫 프로세스인 것(Tracker의 miner, `snapd`) 말고는 일을 주지 않음 | 9.9 D9 ("a desktop in use or just left is not covered"); 9.10 D28 |

> **왜 이렇게 정했나.** 9.5 D24의 장소 문장들은 9.5 follow-ups spec decision 12에서 왔습니다. "No archetype value changes: under phase decision 2 no literature figure is folded into a measured archetype." 디스플레이와 GPU의 효과를 문헌에서 찾아 값에 곱하지 않고, 오차의 **방향**만 출처와 함께 적는다는 것입니다. 검색 기록(`search/S8-display-gpu.md`)은 "no measurement in any class of a Linux desktop application's CPU-side wakes with and without a real display or GPU"를 찾았습니다. 값에 곱할 숫자가 어디에도 없었던 것입니다.

## 11.2 runner가 볼 수 없어서 다른 데서 온 것

결정 5는 "What a runner cannot observe comes from literature or public traces, or to 인지오 as a decision"이라고 했습니다. 실제로 어디서 왔는지 항목별로 봅니다.

**프로세스의 이름, 부모, 명령줄, nice 값.** runner에서는 프로그램을 측정 장치의 script가 띄우므로, 부모도 명령줄도 데스크톱의 것이 아닙니다. 그래서 설치된 Ubuntu 24.04 데스크톱에서 각 시작을 실제로 해 보고 기계 전체의 프로세스 트리를 기록했습니다. 이 기록이 `docs/data-contracts.md` §4의 프로세스 표가 됩니다. 데스크톱은 arm64이고 측정은 x86-64라는 이음매가 여기서 생깁니다(3.6절).

**사람의 입력 간격.** 9.5의 S4 기록은 "Not observable on a runner: human inter-arrival is replay input, not a measurement"라고 적습니다. 사람의 타이핑 시각은 runner가 만들 수 없으므로 공개 데이터(SWELL-KW)를 재생합니다(user-side 값은 어느 플랫폼에서 와도 된다는 규칙, 6.7절).

**focus가 머무는 시간과 동작의 빈도.** 사용자가 job을 시작하러 간 창에 focus가 머무는 9.1 s는 SWELL-KW의 focus 기록의 중앙값입니다. 앞의 응용이 쓰는 무거운 동작의 빈도는 셋입니다. Chrome의 page load는 사용 시간당 163.2번(SWELL-KW의 기록에서 셈), Thunderbird의 보내기는 5.3번(하루 메일 수와 하루 메일 시간을 서로 다른 두 연구에서 가져와 나눈 추정), GIMP의 unsharp mask는 3.7번(사용 기록이 주는 상한을 값으로 씀)입니다(`dataset/shapes.yaml`; 14.9 spec 결정 11과 16). 셋 다 실험실이나 다른 모집단의 값이고, Kdenlive의 preview render는 빈도를 찾지 못해 파일에 없습니다.

**어떤 job이 어떻게 시작되는가.** 사용자의 행동이나 장치가 정말 그 job을 시작하는지는 명령의 설명서, 단추의 문서, timer의 unit 파일로 세웁니다(`docs/workload/ground-truth-criteria.md` §4). **얼마나 자주 함께 도는가**는 9.10의 검색이 네 부류에서 찾지 못했습니다. "Which applications run together on Linux desktops at population scale, and for how long each stays open"(`search/candidates.md`의 "Not found across classes"). 데이터셋은 그것을 말하지 않습니다(3.4절).

**탭 수.** 사용자가 탭을 몇 개 여는가는 runner가 볼 수 없습니다. 9.10 D15는 Mozilla의 공개 telemetry(GLAM, `glam`)에서 Linux Firefox의 "median per-client peak of concurrent tabs 4.67, so five tabs"를 가져왔습니다. 4.67은 client마다 동시에 연 탭의 최댓값을 모아 낸 중앙값이고, 다섯은 이 프로젝트가 그것을 반올림한 것입니다. 그 다섯 탭이 Chrome에서 몇 개의 renderer가 되는지는 runner에서 직접 셌습니다(`meas-ci:desktop:2026-10-04`, 숨은 renderer 4개). 사용자 쪽 값은 공개 데이터에서, 프로그램 쪽 값은 Linux 측정에서 온 조합이며, `references.md`의 `glam` 항목은 "A user-side value from Firefox, not Chromium … the median of a per-client peak errs high for a random instant (D15's stated choice)"라는 한계를 함께 적습니다.

**어디서도 오지 않은 것.** 게임과 Steam은 데이터셋에 없습니다. 게임은 GPU가 없는 runner에서도 데스크톱 기록에서도 볼 수 없고, Steam의 client는 arm64 데스크톱에 설치할 수 없습니다(14.5–14.8 spec 결정 12와 13). 또 하나는 데스크톱의 cgroup slice입니다. 실제 Ubuntu 데스크톱에서 Tracker는 `background.slice`에, 응용은 `app.slice`에 놓이고, 9.11 D16은 그 무게(CPUWeight 30 대 100)로 색인기가 편집기와 함께 바쁠 때 약 23 %의 CPU를 받는다고 읽었습니다. 실험의 Linux 기본값은 묶음(grouping)이 없는 Linux라 이 몫이 나타나지 않습니다(`docs/data-contracts.md` §7).

## 11.3 fidelity map: 무엇이 얼마나 현실에 가까운가

2026-10-10 감사의 auditor D(real-world fidelity)는 차원마다 현실에 얼마나 가까운지를 등급으로 매겼습니다. 등급 낱말은 FAITHFUL(충실), PROXY(대리 — 같은 것은 아니나 그것을 대신하는 측정), STYLISED(양식화 — 일부 성질만 보존), DESIGN(설계), UNGROUNDED(근거 없음)입니다. 감사 문서의 표를 옮깁니다.

| 차원 | 등급 | 틈 |
|---|---|---|
| CPU behaviour, 27 measured kinds | PROXY, strong | one pinned vCPU of an EPYC 7763 Azure VM under Xvfb, no GPU/refresh/sound, under perf; measured venue effects 0.72–0.98 tracing, ×1.144 huge pages, Xeon vs EPYC 0.50–0.72× |
| wake timing structure | STYLISED | rate/gap/run tables within 2 %; order and co-waking lost |
| input stimulus | PROXY, large | SWELL-KW 2012 Windows lab, keys only, 15.6 ms quantised; Word stream drives both LibreOffice and VS Code; no pointer input; none for GIMP/Kdenlive and six other modes |
| task mix per scenario | DESIGN | 9.10 D2 |
| co-occurrence / order | DESIGN / UNGROUNDED | no Linux-desktop co-occurrence observation found in four source classes |
| durations | DESIGN | compressed event time; 60 s interactive files; counterparts 26.385 s |
| process population | PROXY (names faithful) | 1–26 tasks per file vs ~300 system-wide; stand-ins (SteamCMD, WebRTC loopback, Element, mpv); X11 under Xvfb; no RT threads |
| hardware / scale | PROXY → DESIGN | one server vCPU measured, one lane simulated; "eight-thread desktop" by convention |
| scheduling classes | FAITHFUL class / DESIGN rule | read from source + /proc; strict idle = 0 % vs `background.slice` ~23 % |

(원래 표의 게임 행은 그 entry가 library에 없으므로 뺐습니다.) 이 표는 2026-10-10의 데이터셋을 읽은 것이고, 그 뒤 등급을 다시 매긴 사람은 없습니다. 등급은 그대로 두고, 틈 가운데 바뀐 것만 적습니다.

| 차원 | 그 뒤 바뀐 것 |
|---|---|
| CPU behaviour | 측정한 종류가 32개 entry로 늘어남. 장소의 한계는 그대로 |
| wake timing structure | 재생하는 entry에서는 프로그램 안의 순서와 함께 깨어남이 기록의 것이고, 늦음은 응용의 경우 입력과 operation의 길에서만 번짐. 표에서 뽑는 entry와 프로그램 사이에서는 여전히 잃음(8.5절) |
| task mix, co-occurrence | 조합을 사람이 고르지 않고 규칙이 짓고, job의 시작마다 참고문헌이 있음. 얼마나 자주 일어나는지는 여전히 모름 |
| durations | job이 측정된 전체로 돌고 파일은 마지막 job이 끝날 때까지. 파일의 중앙값 2,237 s |
| process population | 파일마다 세션의 103개 프로세스가 표에 있고, 응용 하나가 thread 수십에서 수백 개. 예를 들어 VS Code를 앞에 두고 다른 응용을 모두 연 파일(`code--open`)은 프로세스 151개와 thread 303개 |
| scheduling classes | 프로세스의 nice 값과 policy가 데스크톱 기록의 것으로 표에 있음. 묶음이 없는 Linux라 `background.slice`의 몫은 나타나지 않음 |

같은 감사는 결론을 이렇게 적었습니다. "At the individual program: more faithfully measured than any desktop-scheduler workload the repository cites (27 of 28 kinds on the real program, 5–77 repeats, raw traces released). Above the individual program: task mix, co-occurrence, order, durations, core count, display/GPU/audio path and the human are designed, proxied or absent."

이 문단이 이 권 전체의 결론에 가깝습니다. 프로그램 하나하나의 수준에서는 이 데이터셋이 매우 단단하게 측정되어 있습니다. 그 위의 수준, 곧 무엇이 얼마나 자주 함께 도는가, 몇 개의 코어인가, 화면과 GPU와 소리와 사람은 설계이거나 대리이거나 없습니다. 그래서 결과가 말할 수 있는 것은 "실제 프로그램의 행동으로 지은, CPU 하나를 나누는 이 상황들에서"까지입니다. 그런 상황이 얼마나 자주 오는지, 여러 코어와 GPU가 있는 데스크톱에서 얼마나 큰지, 살아 있는 사용자가 무엇을 느끼는지는 말하지 않습니다.

2026-09-20 memo §5는 이 한계를 두 가지 방식으로 다룰 수 있다고 적었습니다. "Either carry that scoping into the paper, or run one bounded comparison against a real desktop with a display and a GPU and report the offset, which converts the limitation from unbounded to measured." 인지오가 2026-10-16에 앞의 길을 골랐습니다(9.15 작업 목록 W-0753). 범위를 논문에 싣고, 무엇을 주장하지 않는지는 `docs/research-claims.md`가 적습니다. 실제 데스크톱과의 비교는 하지 않았습니다.

---

# 12장 · 연구 조각을 연구로 읽기: 9.5부터 9.12까지

이 장은 "Phase 9의 연구 조각(research slice)은 각각 어떻게 찾았고, 무엇을 찾았으며, 무엇을 들고 인지오에게 왔는가"라는 질문에 답합니다. 결과로 나온 archetype 값들은 archetype library를 다루는 2권이 다루므로, 이 장은 **과정으로서의 연구**에 집중합니다. 조각마다 같은 틀로 적습니다: 무엇을 맡았나, 네 부류의 검색이 무엇을 찾았고 무엇을 못 찾았나, 그래서 무엇이 인지오의 결정으로 왔나. 조각은 9.4부터 아홉이었습니다. 게이밍을 맡은 9.4는 여기서 다루지 않습니다. 그것이 만든 유일한 archetype이 지금 library에 없기 때문이고, 기록은 `_dev/research/jioh/task-9.4-gaming/`에 있습니다.

## 12.1 조각이 일하는 방식

`_dev/research/jioh/research-slice-workflow.md`(2026-09-13, 9.4를 시작하며 고정)가 모든 조각의 틀입니다.

**경계.** "A domain slice (9.4–9.9) owns the archetypes of its domain: every parameter of each archetype, its bindings, its modeling notes, and the tags on its values." timeline 내용(task set, 동시 출현, 순서, 개수, 프로세스 이름, 시나리오 구조)은 어느 영역을 그리든 9.10의 것입니다. archetype 안에 있던 개수는 영역 조각의 결정으로 archetype을 떠나고, 그 뒤 timeline이 담는 숫자는 9.10이 정합니다. registry 항목은 그것이 받치는 주장을 따라갑니다.

**네 단계.**

1. **Scope card.** 2026-09-13 검증 기록(`claims.md`, `topics.md`, memo의 발견)에서 그 조각의 할 일 목록을 뽑습니다. 항목마다 현재 값, 현재 태그, 검증 판정, 그리고 종류(source claim, convention, arithmetic, placeholder, design). "인지오 reviews the card before any search."
2. **Search.** 항목마다 결정 4의 네 부류. 읽는 이는 `topics.md`처럼 중립적인 주제만 받고 저장소의 현재 값은 받지 않습니다. 읽기마다 사본(URL 또는 커밋, 판본, 날짜, 로컬 경로), 원문 구절과 위치, 항목 목록에 대한 덮음(coverage) 진술을 적습니다. 검색 기록은 검색어, 장소, 결과를 적습니다. 출처 사본은 9.1의 결정대로 로컬에만, gitignore.
3. **Decision session.** "Items are brought to 인지오 one at a time in chat with their candidates, each candidate's coverage, and a recommendation with its reference." 결정은 내려지는 대로 적용합니다. `archetypes.yaml` 수정, 데이터셋 다시 compile, changelog 항목과 함께 커밋. "The changelog is the slice's decision record; no task spec is written."
4. **Hand-off.** changelog가 9.10, 9.13, 9.14, 9.15로의 인터페이스이고(항목마다 "Hands to …"), 검색 기록과 읽기와 changelog가 9.16 exit audit으로의 인터페이스입니다.

**기록.** 조각마다 `_dev/research/jioh/task-<N.M>-<domain>/` 폴더에 `scope-card.md`, `search/`(`input.md`, `S1-literature.md`, `S2-project-docs.md`, `S3-traces-datasets.md`, `S4-ci-observability.md`, `candidates.md`), `sources/`(gitignored), `changelog.md`, 측정을 한 조각은 `campaign/`이 있습니다. 공개 문서(`docs/`, `dataset/README.md`)에는 Phase 9의 고친 이력을 쓰지 않습니다. "They describe the final state; 9.15 brings them there."

조각의 changelog에 적힌 결정 수를 세면(`grep -c '^## D'`) 9.4가 10(D9가 두 번 적혀 있어 실제로는 D1–D9), 9.5가 99, 9.6이 38, 9.7이 41, 9.8이 38, 9.9가 48, 9.10이 174(D1–D174), 9.11이 34, 9.12가 116입니다. 9.10은 2026-10-01부터 2026-10-07까지 일주일 만에 174개입니다.

## 12.2 9.5 상호작용과 타이핑

**맡은 것.** `desktop-interactive`(편집기, 워드프로세서 등 모든 상호작용 프로그램을 한 entry로), 그리고 경계 판단으로 `audio-playback`, `video-playback`.

**찾은 것.** 입력 간격에 대해 S1과 S3는 많은 타이핑 데이터를 찾았습니다(136M Keystrokes, Roeser의 OSF 데이터, How-We-Type, CMU 비밀번호, KeyRecs, SWELL-KW 등). 그 가운데 응용 프로그램 이름과 함께 자유 작문의 키 입력 시각을 담은 것은 SWELL-KW였습니다. 입력 하나당 CPU에 대해서는 문헌에 Linux 관찰이 있었지만 2000–2006년의 300–664 MHz 기계였고(Flautner, Tsafrir/Etsion), 100 MHz 관찰(Endo)은 Windows NT와 BSD/OS 위였습니다. S4는 runner가 아홉 프로그램을 Xvfb에서 띄우고 재생하고 perf로 기록할 수 있음을 탐침으로 확인했습니다(`meas-probe.yml`, 재생 오차 p99 1.24 ms).

**인지오의 결정으로 온 것(골라서).**

- **D2.** `desktop-interactive`를 응용 프로그램마다 나눔.
- **D3.** 값은 runner 측정 캠페인에서. 이유는 3.6절("unable to back a current application").
- **D4.** 재생하는 타이핑은 SWELL-KW.
- **D10.** runner의 절대값을 출처 주장으로(6.1절).
- **D26–D30.** 같은 기계 반복, 최소 다섯, 모든 담는 값에 규칙.
- **D28, D65, D72, D79.** 키만 재생(7.4절).
- **D57.** between-sessions 예외(7.5절).
- **D81, D82.** 자극 민감도 점검을 반복별로, 추적 없는 대조군(8.2–8.3절).
- **D88.** 멈춤의 낙관성을 모의실험하고 단서로(7.6절).

이 조각은 99개의 결정으로 가장 길었습니다. 그 이유의 상당 부분은 측정 방법 자체를 이 조각이 처음 만들었기 때문입니다. CPU 하나 고정과 wake의 정의(D21), 같은 기계 반복(D26), 태그 형식(D27), 반복 최소(D29), 규칙이 덮는 값(D30), settle(D34, D35), 표의 평균(D71, D78) — 이 결정들이 workflow 문서로 모여 다른 조각들의 공통 규칙이 되었습니다. 결과로 아홉 개의 측정 archetype(`office-writer`, `code-editor`, `mail-client`, `web-browser`, `image-editor`, `video-editor`, `video-player`, `audio-player`, `video-call`)이 세 개의 montage entry를 대체했습니다(D19, 뒤에 D70으로 다시 생성). TODO의 9.5 줄은 "real-desktop validation a stated limitation"으로 끝납니다.

## 12.3 9.6 컴파일

**맡은 것.** `compiler-child`, `build-orchestrator`, `cpu-batch`.

**찾은 것.** S1과 S3는 build의 숫자를 여럿 찾았습니다. rr 논문(DynamoRio, 2,430), Antfarm(ATC '06, bash 빌드의 프로세스 생성 815/748), Gouicem 등(ATC '20, 80코어 kernel build의 단계 구조), MOSBENCH의 gmake, Brendan Gregg의 1초짜리 `perf sched` 기록, Debian과 Fedora의 kernel 빌드 로그, kcbench, Phoronix 결과 등입니다. 그러나 어느 것도 "CPU 하나에 고정된 kernel build에서 역할별 프로세스의 CPU와 wake"를 주지 않았습니다. S4는 runner에서 linux-6.6 defconfig를 `perf sched record`와 taskstats로 잴 수 있음을 확인했고, RunsOn의 표본에서 같은 runner 라벨에 CPU 모델이 섞인다는 것도 찾았습니다(S4-19).

**인지오의 결정으로 온 것(골라서).**

- **D1.** 9.5의 두 규칙(CPU 하나 고정, 반응 쪽 값은 Linux 관찰에서만)을 모든 결정에. 1990년대 UNIX 수명 연구, Windows XP 안티바이러스 연구, 2006년 Antfarm, 1999·2006년 LKML 글은 후보가 아니라 맥락.
- **D2.** 단위는 make job 하나 = 역할별 프로세스 사슬(4.4절 B3).
- **D3.** 관찰은 perf sched와 taskstats를 함께(6.2절).
- **D4.** `-j8`과 `parallelism_cap` 기본값 8: 8 thread 데스크톱에 적용한 `nproc` 규칙("Label: convention, grounds cited for the choice").
- **D10, D11.** CPU 모델 하나, machine gate, 규칙이 반복 수를 정함(6.2절, 7장). 이 두 결정이 그 뒤 모든 캠페인의 틀이 되었습니다.
- **D12–D16.** Tracker의 전체 재색인을 별도 entry로 뺐다가(D12–D15) 같은 날 되돌렸습니다(D16). 포화도를 프로세스 수명이 아니라 job 동안으로 다시 계산하자 재색인도 포화된 일괄 작업이었기 때문입니다. 기록은 D12의 숫자가 harness의 멈춤 규칙(상태 질의 세 번)에서 온 인공물이었다고 적습니다. 결정이 틀렸을 때 그것을 지우지 않고 "withdrawn"으로 남기는 기록 방식의 예입니다.
- **D29.** machine-spread 예외(7.5절).

## 12.4 9.7 백그라운드와 IO

**맡은 것.** `io-stream`, `network-bulk`, `background-crawler`.

**찾은 것.** S1과 S3는 rsync와 cp의 비교(LWN 2010), Gregg의 `tar` off-CPU 분석, 압축 도구 비교, borgbase의 borg/restic 벤치마크, restic과 borg의 issue들, GNOME LocalSearch와 KDE Baloo의 버그 리포트, Valve의 Steam download 통계, Linux Steam의 content log, ClamAV 검사 요약 등을 찾았습니다. 모두 특정 프로그램의 특정 상태에 대한 단편이고, 어느 것도 entry 전체를 한 관찰로 덮지 않았습니다. 그리고 결정적으로, 묶인 프로그램들(borg, 7z, Steam download, Thunderbird send)의 문서화된 구조가 Phase 2가 잰 프로그램들(rsync, wget)과 달랐습니다.

**인지오의 결정으로 온 것(골라서).**

- **D1.** `io-stream`과 `network-bulk`를 묶인 프로그램마다 나눔. 이유: "the bound programs' documented structure differs from the programs `meas-ci:cli:3` measured"(borg는 한 프로세스, 7-Zip은 기본 다중 스레드, Steam은 암호화된 1 MB chunk와 여러 연결 등).
- **D2.** 새 캠페인, perf sched와 taskstats에 socket 호출의 `perf trace`를 더함. `strace`는 호출마다 tracee를 멈추므로 받아들이지 않음.
- **D4.** Steam download는 SteamCMD로 관찰, `steam`은 그것에 stated approximation으로 묶음.
- **D5.** `background-crawler` 은퇴. 이유: 어떤 timeline도 묶지 않았고, 값은 색인하지 않은 miner의 관리 wake에 `updatedb`의 duty를 곱한 것이었으며(X7), 일상적 색인기의 주기를 담은 관찰이 없음.
- **D7, D10, D11.** 입력과 링크: Mahoney의 10 GB 세트, Valve 통계의 바이트 가중 중앙값 121.0 Mbps, `fq_codel`.
- **D26.** pool의 예측치까지 batch로 더하기(인지오의 결정, 7.4절).
- **D36.** 캠페인 자신의 점검은 허용 오차가 아니라 자기 반복별 비율의 구간으로 읽음(9.5 D81이 같은 방식을 받음).

그 뒤 9.10이 이 조각의 `file-backup`(borg)을 Déjà Dup(`incremental-backup`)으로 바꿨고, Steam은 데이터셋에서 빠졌습니다(11.2절). 지금 library에 남은 9.7의 entry는 `file-archiver`입니다.

## 12.5 9.8 브라우저와 통신

**맡은 것.** `electron-comms`(Chrome renderer, Steam helper, Discord, Zoom, Thunderbird를 한 entry로 묶고 있었음; 125개 task).

**찾은 것.** `candidates.md`의 요약이 정확합니다. "None is a per-wake distribution; none is a pinned single-core run." Slack/Discord/Skype 통화의 1 Hz CPU 측정(Ubuntu 22.04), renderer 재사용 임계(Debian 8, Chromium 53), Chrome의 Windows 현장 데이터, Chromium issue들의 유휴 renderer 읽기, Zoom과 Discord 포럼의 유휴 CPU, Element의 병리적 상태, Steam client의 유휴 전력 등이 있었지만 모두 산문 읽기나 병리 상태였습니다.

**인지오의 결정으로 온 것(골라서).**

- **D1.** `electron-comms`를 묶인 프로그램마다 나눔. 이유는 측정 감사의 X4: 그 entry의 두 값은 관찰된 어떤 프로세스도 기술하지 않았음(Element 주 프로세스와 helper 사이의 기하 중심).
- **D2.** Chrome renderer는 browser task에 합치지 않고 자기 entry를 가짐. 이유: "the number of independently schedulable entities is a first-order property of a scheduling workload".
- **D6.** Steam 계정은 쓰지 않음("No account is used, and none may be"), 근거로 Steam Subscriber Agreement §4.C와 §1.C(사본의 SHA-256까지 기록). client는 로그아웃 상태로 측정.
- **D17, D18.** run 평균의 machine-spread 예외를 class 단위로(7.5절).
- **D24.** 모든 착지를 `<index>@<run id>`로(7.1절).
- **D27.** renderer residual을 sparse component로.

## 12.6 9.9 데몬과 세션

**맡은 것.** `system-daemon`(systemd 계열, dbus, cron 등 서버 데몬의 값으로 `gnome-shell`, `Xorg`, `pipewire`까지 묶고 있었음).

**찾은 것.** `candidates.md`: "None is a per-wake distribution; none is a pinned single-core run; none holds a system service and a session process of one idle desktop in per-process rows." Intel의 2013년 PowerTOP 백서, OLS 논문들, 포럼의 PowerTOP 출력, 버그 리포트의 병리 상태 등이 있었습니다.

**인지오의 결정으로 온 것(골라서).**

- **D1.** 시스템 서비스와 세션 프로세스를 나눔. 이유: "the two populations differ in every class searched"(서비스는 타이머와 사건으로 깨고, Mutter의 frame clock은 화면이 꺼지면 IDLE, PipeWire는 유휴 node가 멈추면 멈춤 등).
- **D8, D9.** Ubuntu 데스크톱 세션 하나를 runner에서 새로 측정, 사람이 없는 "terminal idle state"에서.
- **D27.** wake마다 원인을 trace를 따라 추적하고, 관찰한 데스크톱 밖의 원인(데스크톱 manifest에 없는 패키지, harness)에서 온 wake는 component에서 뺌. 예: pid 1의 wakeup 행 7,943개 중 54.4 %가 runner 이미지에 있던 `php-fpm8.3`(10.001 s마다)이었습니다. 이것을 빼지 않았다면 `service-manager`의 wake 빈도는 runner의 PHP 설치를 잰 것이 되었을 것입니다. 이 결정의 "Hands to 9.16"은 "9.5–9.8 ran beside the same `php-fpm` and workflow loops"입니다. 다른 캠페인들도 같은 runner의 같은 배경 위에서 돌았고, 그 release의 wakeup 행으로 같은 원인 조사를 할 수 있다는 것입니다. 이 조사는 TODO의 9.16 줄에 옮겨지지 않았고, 9.16의 기록(`_dev/research/jioh/task-9.16-exit-audits/`)에도 없습니다. Phase 9가 끝난 뒤 2026-10-20에 따로 했습니다(`_dev/research/jioh/php-fpm-census/`). 9.5–9.8의 모든 campaign에서 실린 값의 repeat마다 wake를 `causes.py`의 규칙대로 거슬러 올라갔습니다. 이 campaign들에는 cgroup 기록이 없어서, 측정한 tree 밖의 깨운 쪽은 command 이름을 desktop manifest와 대조해 나눴습니다. test 상대로 띄운 `python3` peer, 곧 메일 보내기 operation의 SMTP server(`aiosmtpd`, 9.5 D31)와 page-load operation의 local page server(9.5 D22)는 network 반대편의 대역이라 바깥으로 세지 않고 따로 셌습니다. 바깥으로 세면 두 operation의 component wake rate가 2–81 % 줄어듭니다(가장 큰 것은 메일 보내기의 `Socket Thread`, −81 %). 결과: 2억 3,200만 wake 중 0.17 %(393,031개)가 관찰한 desktop 밖의 원인으로 거슬러 올라갔고, 대부분은 interrupt가 들어온 순간 돌고 있던 runner process(runner agent, `perf`, Azure VM daemon)가 이름으로 찍힌 것입니다. `php-fpm`은 모두 합쳐 1,984개였습니다. 이 wake를 빼도 허용 오차 ±5 %를 넘게 움직이는 실린 값은 없고, CPU 합 값(cycle 일, 입력당 run, build step, batch run과 block)은 SteamCMD의 block per run(+0.42 %, 반폭 ±9.67 %) 말고는 0.25 % 넘게 움직이지 않습니다. 이 CPU 합 값들은 처음에 상한(bound)만 구했다가, SteamCMD의 block 값에서 상한이 모자란 것이 드러나 2026-10-21에 다시 계산했습니다. 자기 반폭보다 더 움직이는 값은 일곱입니다. component 값 다섯(`mail-client`의 `gmain`, `WebExtensions/IPC I/O Child`, `WebExtensions/JS Watchdog`, `office-writer`의 `soffice.bin`, `video-editor` preview-render 작업의 `kdenlive_render`; 0.10–0.95 %)과, `audio-player`(+0.121 %, 반폭 ±0.023 %)와 `video-call`(+0.073 %, 반폭 ±0.003 %)의 period입니다. 앞의 넷은 그 component 자신의 고정 timer wake가 runner process 이름으로 찍힌 것이고(`gmain`은 77 repeat 모두에서 정확히 150번 깹니다), `kdenlive_render`는 작업 driver의 `pgrep` wake 6개를 거쳐 render 자신의 일이 따라 빠진 것이며, 두 period는 빠지는 cycle이 49.6 ms와 10 ms의 박자 위에 있어 프로그램 자신의 timer wake가 interrupt가 찾은 runner process 이름으로 찍힌 것이라, 빼는 쪽이 틀립니다(2026-10-21 인지오의 결정). D27이 session에서 찾은 것(한 원인이 모든 repeat의 같은 자리에서 같은 wake를 일으킴)을 담은 9.5–9.8 component는 없습니다. 값은 실린 그대로 둡니다. 2026-10-21에 같은 방법으로 두 가지를 더 보았습니다. 첫째, 9.9 자신이 session entry에서 뺀 wake 18,678개입니다. 8,987개는 바깥 원인 자신의 wakeup 행이 깨운 것이고, 나머지는 그 행에서 25 ms 안에 pid 1이 system bus로 넘긴 것이나 kernel 대기에서 돌아온 것, 또는 100.2 ms 뒤 WirePlumber의 timer로 이어진 것이었습니다. 행 하나가 물려준 wake는 22개를 넘지 않아 `kdenlive_render` 같은 부풀림이 없고, 이것들은 D27이 빼려던 간접 wake이므로 9.9의 값은 실린 그대로입니다. 둘째, 같은 runner image에서 돈 9.10의 campaign들(`video-editor`의 idle phase, `renderer-hidden`, launch phase 10개, background job 7개)입니다. 규칙을 글자대로 적용하면 1,187만 wake의 1.02 %가 바깥으로 가고, 세 곳에서 값이 반폭보다 크게 움직입니다. `renderer-hidden`의 `HangWatcher`(−0.083 %)는 repeat마다 정확히 720번 깨는 자기 timer의 wake입니다. launch stream 셋(`audio-player`의 CPU −6.76 %, `chat-client`의 CPU −9.55 %와 wake −5.32 %, `office-writer`의 wake −3.01 %)은 phase가 exec에서 시작해 fork가 잘리면서, harness의 `taskset` subshell 행이 앱의 start-up 전체에 원인으로 물려 내려간 것입니다. Tracker index와 Déjà Dup backup의 batch 값(index의 CPU 합 −15.6 %, backup의 block per run +1,907 % 등)은 harness가 `dbus-run-session`으로 연 session의 desktop service(gvfs, portal, dconf, GNOME Online Accounts)를 거쳐 job 자신의 일에 원인이 물려 내려간 것입니다. 그 service는 D27의 정의대로 자기 package로 분류합니다(넷 모두 desktop manifest에 있음; 2026-10-21 인지오의 결정). 그렇게 읽으면 batch 값은 0.41 % 넘게 움직이지 않습니다. launch phase는 exec 2초 전부터 읽어, census의 launch 규칙(측정 대상을 `run.sh`가 띄운 것은 그 프로그램의 도착)이 phase 시작에 잘린 fork를 보게 합니다(2026-10-21 인지오의 결정). 그렇게 읽으면 어느 launch도 repeat의 wake 0.22 %, CPU 0.10 % 넘게 움직이지 않고, 반폭보다 크게 움직이는 값은 `HangWatcher`의 0.08 %뿐이어서 값은 실린 그대로입니다. chain rule에는 멈추는 지점이 없어 바쁜 프로그램에서는 바깥 행 하나가 job 전체를 가져갈 수 있습니다. 규칙은 그대로 두고, 이 한계와 새로 쓸 때의 확인(바깥 wake를 direct와 물려받은 것으로 나눠 긴 물려받기를 읽음)을 규칙의 구현 `dataset/tools/meas/session/causes.py`의 docstring에 적었습니다(2026-10-21 인지오의 결정).
- **D32 → D47.** sysstat의 수집기를 데스크톱 밖으로 뺐다가(D32, 2026-09-25) 다시 데스크톱의 것으로 되돌렸습니다(D47, 2026-10-01). 데스크톱 이미지(`casper/minimal.squashfs`)가 `sysstat.service`를 켜 둔다는 것을 ISO를 직접 읽어 확인했기 때문입니다.

## 12.7 9.10 시나리오와 timeline

**맡은 것.** timeline의 모든 현실 주장(task set, 동시 출현, 순서, 개수, 프로세스 이름, 시나리오 구조)과 시나리오 카탈로그, 그리고 timeline이 묶는 일괄 작업의 크기. 이 조각이 지은 timeline들은 지금 규칙이 짓는 파일로 바뀌었지만, 일괄 작업의 선택과 크기, 탭 수, "찾지 못했다"는 발견은 그대로 쓰입니다.

**찾은 것과 못 찾은 것.** `search/candidates.md`의 "Not found across classes"가 이 조각의 핵심 발견입니다. 몇 줄을 옮깁니다. "Which applications run together on Linux desktops at population scale, and for how long each stays open", "A Linux focus log at sub-minute resolution from real users", "A Proton game's full thread inventory in normal play", "The share of Linux desktop sessions on X11 against Wayland", "An unasked anti-virus scan, transcode, render or training run on a desktop", "The sizes of transcodes, renders, ML runs, local compiles and archives users start themselves". 가장 가까운 것은 SWELL-KW(Windows 실험실)와 BEHACOM(분 단위 전경 프로그램, 12명 중 4명이 Linux)이었습니다.

**인지오의 결정으로 온 것(골라서).**

- **D1.** 닿을 수 없거나 유료인 문헌은 뺌(`zhang-chb15`; 3.2절).
- **D2, D29, D31.** task set, arc의 순서, 보정 크기는 design(3.4절).
- **D3, D4, D5, D8, D10, D11, D12.** 일괄 작업을 실제로 존재하는 stock 작업이나 정의된 작업으로 바꾸고 각각 runner에서 측정: 무인 업그레이드(10장), NVIDIA 모듈의 DKMS 자동 설치, Tracker의 첫 색인(HippoCamp 데이터셋의 `Bei` 트리, 875 파일, 40,662,407,070 B를 `~/Documents`로), Déjà Dup의 예약 증분 백업, Kdenlive 내보내기, CpsMark+가 정의한 HandBrake 변환, PyTorch MNIST 예제.
- **D15, D16.** 탭 수는 GLAM에서, renderer 수는 측정에서; 브라우저 창은 하나, `renderer-visible` entry는 library에서 빠짐.
- **D17.** 일괄 작업은 측정된 전체로, 파일 길이가 따라감.
- **D32.** timeline의 bound value에 출처나 꼬리표(2.6절).
- **D33, D34, D35.** 카탈로그는 데이터셋이 묶는 것만, 각 줄이 성립하는 존재 주장으로; registry 항목의 정리; naturalistic generator의 근거와 "부정적 결과"를 출처에 맞게 다시 진술.
- **D143–D158.** span probe(8.4절).
- **D172.** X11/Wayland 문장(11.1절).

이 조각은 7개의 백그라운드 캠페인, Chrome 탭 캠페인, launch 캠페인, Kdenlive 유휴 캠페인, 숨은 renderer 캠페인, span probe, 세션 옆 업그레이드 탐침을 돌렸습니다(9.2절의 release 표). 결정 수가 많은 이유는 timeline 하나하나가 여러 entry와 크기를 묶고, 각 크기를 측정으로 바꿀 때마다 파일 길이와 짝과 판정이 따라 움직였기 때문입니다.

> **열린 자리.** 9.10의 검색이 동시 출현과 전환 빈도의 Linux 관찰을 찾지 못한 결과, 자연스러운 생성기(naturalistic generator, 실제 사용 분포에서 timeline을 뽑는 것)는 backlog에 남았습니다. 당시 TODO의 backlog 줄: "its prerequisite is a source for Linux-desktop co-occurrence and transition frequency, which 9.10's search did not find." 지금 backlog의 그 항목은 shape와 조합이 실제 desktop에서 얼마나 자주 나타나는지를 알려 줄 출처를 기다립니다. 그 출처가 나타나기 전에는 시작되지 않습니다.

## 12.8 9.11 scheduler 쪽 상수 — 데이터셋에 닿는 부분

**맡은 것.** harness와 simulator 쪽의 상수와 그 근거. 대부분 데이터셋 밖입니다. 이 조각의 scope card는 판정 어휘에 `NOT READ`를 더했습니다. 2026-09-13 검증의 주장 목록이 `docs/memos/`, `harness/`, `docs/harness/`를 읽지 않았기 때문입니다.

**데이터셋에 닿은 조사: 프로그램이 스스로 정한 scheduling class.** 백그라운드 프로그램 가운데는 자기 우선순위를 스스로 낮추는 것이 있고, Linux는 그대로 따릅니다. Tracker(LocalSearch)는 시작할 때마다 자기 스레드에 `SCHED_IDLE`, nice 19, idle I/O class를 걸고(`tracker-main.c`), Déjà Dup의 예약 백업은 `chrt --idle 0`과 `ionice -c3` 아래에서 돕니다. **SCHED_IDLE**은 Linux의 scheduling policy 가운데 하나로, 다른 일이 있으면 거의 CPU를 받지 못하는 가장 낮은 것입니다(커널 무게 3, nice 0의 1,024에 비해).

9.11 D4(2026-10-07)는 측정 entry마다 실제로 관찰된 policy와 nice를 읽게 했고, 그 결과가 `_dev/research/jioh/task-9.11-scheduler-constants/classes/audit.md`입니다. 두 부분입니다. 첫째, taskstats를 남긴 build와 background family는 release의 zip에서 `ac_sched`와 `ac_nice`를 HTTP range read로 읽었습니다. 둘째, perf 텍스트만 남긴 나머지 family는 class census(2026-10-07)로 새로 조사했습니다. 주체마다 dry job 하나에서 `dataset/tools/meas/sched/classes.py`가 job 내내 2 s마다 모든 스레드의 policy, 실시간 우선순위, nice를 `/proc/<pid>/task/<tid>/stat`에서 읽었습니다(원자료 release `meas-ci-probes-2026-10-07b`). "A declared class is configuration, not timing, so one job per subject and no machine gate." 결과: `file-indexer`(Tracker의 68개 스레드 모두 IDLE)와 `incremental-backup`(`deja-dup`, `duplicity`, `gpg`)만 idle class의 일을 담고, 나머지 측정 entry는 모두 NORMAL nice 0이었습니다. 몇 가지 예외(업그레이드의 nice 19 `apt-check`/`dpkg`, Mesa의 `disk$0` 스레드)는 notes와 한계로 남았습니다.

**지금 이 값은 library에 있지 않습니다.** 9.13은 이것을 `declared_class`라는 필드로 library와 task에 적었지만, 14.7이 그 필드를 없앴고 lint는 그것을 단 entry를 거부합니다. 프로세스의 nice 값과 policy는 데스크톱 기록에서 읽어 프로세스 표에, 부모와 다를 때만 적습니다(14.5–14.8 spec 결정 19). 같은 프로그램이라도 시작에 따라 값이 다릅니다. Déjà Dup의 예약 백업은 `SCHED_IDLE`이고 단추로 시작한 백업은 아닙니다(`lists.yaml`의 `own_values`). class census는 측정 쪽의 기록으로 남습니다.

## 12.9 9.12 관련 연구 서술 — 데이터셋에 닿는 부분

**맡은 것.** `docs/related-work.md`, `docs/research-proposal.md`의 출처 문장들과 그 registry 항목. 데이터셋 밖입니다. 이 조각은 D1–D53 뒤에 자기 결정을 다시 감사해(D55–D116) 많은 결정을 고쳤습니다.

**데이터셋에 닿은 결정.**

- **costs 캠페인(D31, D50, D55).** 본문의 커널 비용과 LLM 지연 문장을 위해 데이터셋과 같은 기계에서 쟀습니다(`meas-ci:costs:2026-10-08`, 6.7절). 이 캠페인도 stability rule을 따랐고, 규칙 밖으로 나간 네 값(측정 CPU의 유휴 switch 빈도와 `schedule()` 빈도, 유휴 경로 pick 중앙값, newidle 평균)은 D55에서 인지오의 결정으로 목록에서 빠져 관찰 범위로만 남았습니다. 이유: "the workflow's exception … requires the exception be taken per value by 인지오 with stated half-width, range, repeat count and projection; no stated quantity rests on them." 예외를 쓰지 않고 목록에서 빼는 것이 더 정직했다는 판단입니다.
- **D106.** `cpu-batch`의 `python3` 묶음을 설명하는 글은 그것을 실제 학습 run(PyTorch의 기본 MNIST 예제, CPU)이라고 부르되, 데스크톱 사용자가 MNIST를 학습한다고 주장하지 않는다. `references.md`의 `pytorch-examples` 항목이 이미 그렇게 적습니다(2.8절).
- **D102.** 9.10이 넘긴 질문, 곧 `sources.yaml`을 떠나는 항목 가운데 본문이 아직 인용하는 것이 무엇인가에 답했습니다.
- **D110, D112, D113.** `meas-local` 형식, deployed-system 등급의 확장, 발표와 뉴스 type(2.2–2.3절). 셋 모두 9.15(2026-10-16)에서 `references.md`에 반영되었습니다.

---

# 13장 · 그 뒤의 검토와 감사

이 장은 "2026-09-13 검증 뒤에도 틀린 것을 찾아내는 일은 어떻게 계속되었나"라는 질문에 답합니다. 검증은 한 번의 사건이 아니었습니다. 연구 조각들이 일하는 동안과 끝난 뒤에 네 번의 큰 검토가 있었고, 각각이 무엇을 확인했고, 무엇을 찾았고, 무엇을 바꿨는지를 날짜 순서로 봅니다.

```
2026-09-13  검증과 critical findings  ──▶ Phase 9 시작
2026-09-20  데이터셋 타당성 검토 memo    ──▶ 두 주장의 범위, ledger, demand window, venue
2026-09-26  9.5–9.9 검토              ──▶ 추적 없는 대조군, 순서 위협, 반복별 점검 읽기
2026-09-28  9.5–9.9 검토와 coverage sweep ─▶ 시간 창, web-browser의 renderer, 기록과 코드의 불일치 정리
2026-10-10/11 9.15 전 데이터셋 감사        ──▶ class A 결함 넷, fidelity map, 문서 낡음
2026-10-17/18 9.16 exit audits          ──▶ 세 감사를 최종 상태에서 다시, 찾은 것의 수정(`_dev/research/jioh/task-9.16-exit-audits/`)
```

## 13.1 2026-09-20: 데이터셋 타당성 검토 memo

**무엇을 확인했나.** `_dev/archive/2026-09-20-dataset-validity-review.md`는 `dataset/archetypes.yaml`, 그 근거 문서들, 그리고 9.5의 측정 방법을 그때 연구가 세운 두 주장에 대어 읽었습니다. 하나는 이름을 읽어 상황을 알아낸다는 주장(recognition claim), 다른 하나는 그에 맞춘 설정이 scheduling 결과를 바꾼다는 주장(scheduling-benefit claim)입니다. "Assessment only; nothing in the repository was changed."

**무엇을 찾았나.** 판정은 "sound for the recognition claim, bounded for the scheduling-benefit claim"이었고, 다섯 가지 진술이 있습니다.

1. 인식기는 시간이 아니라 정체를 읽으므로, 인식 주장은 compile의 결정성이 받친다.
2. 측정 장치가 성립시키는 것은 한 구성에서의 정밀도이지 대표성이 아니다. 재현성과 대표성은 다른 문장으로 주장해야 한다.
3. **stability ledger를 공개하라.** "Carry that to the whole library and report the summary: how many quantities met the tolerance, how many are carried under a stated exception, and the largest half-width carried. It is the evidence no comparable workload suite reports, and without it the stability rule reads as decoration."
4. **demand window를 범위 결정으로 진술하라.** "Below contention no scheduling policy differs, so the regime is the right one to measure in — but it is chosen, not found."
5. **이득 주장의 경계.** 값은 hosted runner, Xvfb, 화면 주사율 없음, GPU 없음, 소리 장치 없음, 한 코어에 고정, 사람 없음의 값이며 데스크톱의 진실이 아니다. 논문에 이 범위를 담거나, 실제 데스크톱과 한 번 비교해 오프셋을 보고하라.

그리고 "Untouched"로, segment 구성(어떤 응용이 언제, 얼마나 오래, 무엇 옆에서 도는가)은 평균에서 지은 것이며 이 검토가 건드리지 않았다고 적었습니다.

**무엇이 바뀌었나.** 1번은 그때의 주장에 대한 것이고, 나머지는 데이터셋에 이렇게 남았습니다.

- 2번, 정밀도와 대표성의 구분은 `measurement-overview.md` §11의 문장이 되었습니다(11.1절).
- 3번의 ledger는 `measurement-campaign-record.md`(캠페인마다 규칙이 덮는 값, 가장 넓은 반폭, 예외)와 각 entry의 scope 문장(9.5 D76, 2026-09-26: "the nine scopes state the stability rule and the values it was not held to")에 담겼고, 라이브러리 전체의 셈은 `stability_ledger.py`가 합니다(7.5절).
- 4번의 demand window는 2026-10-09에 gate에서 은퇴했습니다(9.14 decision 4). 지금 compiler는 파일마다 수요를 계산해 manifest에 적을 뿐, 어떤 파일도 그것으로 실패시키지 않습니다. 이유는 모든 job을 측정된 그대로 통째로 묶기 때문입니다(9.10 D17). 수요는 측정에서 따라 나오고, 그것을 창 안에 맞추려면 측정된 길이를 구부려야 합니다. `dataset/README.md`의 "Demand is reported, not held" 규칙이 이것을 이유와 함께 적습니다.
- 5번의 경계는 각 entry의 scope와 `measurement-overview.md` §11에 들어갔고, 2026-10-16에 인지오가 그 범위를 논문에 싣기로 정했습니다. 실제 데스크톱 비교는 열지 않습니다(11.3절).
- "Untouched"의 구성 문제는 backlog의 naturalistic set으로 이어집니다. 실제 사용에서 어떤 상황이 얼마나 자주 오는지를 알려 줄 출처를 기다리는 자리입니다.

memo 자체의 원문은 바뀌지 않았습니다.

## 13.2 2026-09-26: 9.5–9.9 검토

**무엇을 확인했나.** 9.5부터 9.9까지 측정을 마친 다섯 조각을 한꺼번에 검토했습니다. 이 검토의 독립된 보고서는 저장소에 없고, 그것이 정한 일들이 결정 기록과 TODO 줄에 남아 있습니다.

**무엇을 찾았고 무엇이 바뀌었나.**

- **perf 자체의 영향을 잰 적이 없다.** → 추적 없는 대조군(8.2절). spec은 "The method of the untraced control set by the 2026-09-26 review of 9.5–9.9"로 시작합니다(2026-09-27 grill, 실행은 2026-09-27에 끝남, release `meas-ci-control-2026-09-27`).
- **compile된 wake 흐름은 gap의 순서와 함께 깨어남을 재현하지 않는다.** → 처음에는 타당성 위협으로 진술했고(`burstiness.py`로 잰 숫자, 2026-09-27), 13.3이 기록된 thread를 그대로 재생하는 것으로 답했습니다. 표에서 뽑는 entry에는 그대로 남습니다(8.5절).
- **캠페인 자신의 점검을 ±5 % 정밀도와 비교하면 모든 반복이 공유하는 차이를 놓친다.** → 9.5 D81이 자극 민감도 점검을 반복별 비율의 구간으로 읽게 바꿈(8.3절). 9.7 D36도 같은 방식.

## 13.3 2026-09-28: 9.5–9.9 검토와 coverage sweep

**무엇을 확인했나.** 두 가지입니다. 하나는 측정의 내용에 대한 검토, 다른 하나는 조각들의 changelog가 말하는 "덮음"의 주장(이 값은 이렇게 되어 있다, 이 테스트가 이것을 지킨다)을 코드, library, 기록에 대어 하나하나 읽은 **coverage sweep**입니다.

**무엇을 찾았고 무엇이 바뀌었나.**

- 담은 단계를 시간 창으로 읽지 않았다 → `windows.py`와 9.5 D85, D87, 9.8 D34, 9.9 D42(8.4절).
- `web-browser`가 자기 run의 renderer를 빼고 있었다 → 9.5 D84: "`web-browser` carries every renderer of its run." 기록된 이유는 9.5 D14가 다른 archetype이 소유한 것만 빼도록 했는데, renderer entry들은 사람 없는 페이지를 기술하므로 쓰고 있는 페이지는 어느 entry도 기술하지 않았다는 것입니다. 그 결과 입력당 CPU 평균이 1.671 ms에서 4.274 ms로, 자극 민감도 비율이 1.160에서 1.338로 바뀌었습니다. renderer가 키 하나의 CPU의 59 %를 썼기 때문입니다.
- coverage sweep은 조각마다 한 결정으로 정리되었습니다(9.5 D89, 9.6 D37, 9.7 D38, 9.8 D36, 9.9 D43). 예를 들어 9.5 D89는 이런 것들을 바로잡았습니다. 아홉 scope가 4 vCPU 기계만 적고 "the application's process tree pinned to one of its CPUs, which the runner's own agent processes share"를 적지 않았던 것, 입력당 run의 window rule이 낳는 결과(긴 간격 안의 자동 저장이 그 앞의 입력에 청구됨)를 적지 않았던 것, `mpv-video` 반복 9의 gap 수를 segment 수로 잘못 센 것 등. 9.5 D89는 "this entry changes no carried value"였습니다. 숨긴 값이나 발견이 있는 것은 따로 결정했습니다(9.5 D90–D95, 9.7 D39, 9.8 D37–D38, 9.9 D44). TODO 9.16 줄은 이것을 "its nine findings closed …, none handed here; 9.5–9.9 are closed, and a later review of them is this audit's"로 요약합니다.

## 13.4 2026-10-10/11: 9.15 전 데이터셋 감사

**무엇을 확인했나.** `_dev/docs/audit/jioh/2026-10-10-dataset-audit-before-9.15.md`(Status: record, Created 2026-10-10, Updated 2026-10-11)는 9.13의 재건축과 9.14의 소비자 재작업이 끝난 뒤, 9.15의 문서 정리에 들어가기 전에 한 감사입니다. "Five independent auditors on `jioh/dataset-rebuild` at `fe19be86`: A consumer consistency, B provenance, C build reliability, D real-world fidelity, E external review." 다섯 감사자의 보고서는 작업 파일이라 남기지 않았고, 이 통합본이 기록입니다. "re-verified"로 표시된 항목은 조정 세션이 감사자와 독립적으로 재현한 것입니다.

**네 질문과 답.**

| 질문 | 답(요지) |
|---|---|
| core set이 RQ0 run에 준비되었나? | 데이터셋 쪽은 준비됨(모든 artifact, pin, schema 검사, class 필드, 항이 해석되고 이 기계에서 바이트까지 재현됨). run은 데이터셋 밖에서 막힘: HEAD의 simulator가 다시 지은 파일 다섯(판정 둘)을 거부하고, 사전 등록된 executor 적합성 항목 여섯 중 넷이 미구현 |
| 전문적 연구에 맞나? | "Major revision, not reject." 값 단위의 출처, 결정성, pin 규율은 분야의 수준 이상. 심사자가 거부할 이유: 공개 문서가 데이터와 다른 데이터셋을 진술함; C7 counterpart가 "one-diff pair"라는 말보다 약함; 게임 archetype의 숫자가 발표 슬라이드에 기댐; timeline bound value에 출처 칸이 없음; 원자료의 공개가 진술되지 않음 |
| build는 얼마나 믿을 만한가? | 이 기계에서 정확히 재현됨. 그러나 CI가 이 manifest를 compile한 적이 없음(main에는 재건축 전 manifest); `make check`가 디스크의 `build/`를 해시하지 않음; variants manifest는 어떤 workflow도 drift 검사하지 않음; manifest가 입력 약 75개 중 둘만 고정 |
| 실제 사용에 얼마나 가까운가? | 11.3절의 인용 |

**class A 결함(인지오의 결정이 필요한 것).** 여기서 A1–A4는 이 감사가 붙인 번호이며, critical findings memo의 A1–A5와 다른 것입니다.

- **감사의 A1, C7 counterpart의 키 입력 조각.** counterpart의 키 입력이 기준 파일의 처음 26.385 s가 아니었습니다(re-verified). 컴파일러가 자극의 시작 위치를 창 길이로 뽑는데, counterpart의 창(22.385 s)과 기준의 창(56 s)이 달라 같은 seed가 다른 위치를 냈습니다. 예: browsing은 기준의 [0, 26.385 s)에 입력 wake 90개, counterpart에 29개, 공유하는 시각 0. 9.10 D41은 "its base's first C seconds"라고 결정했는데 그것은 task와 도착과 떠남에 대해서만 테스트되었고, 키 입력 조각은 아무도 결정하지 않았습니다. 선택지 (ii)를 권고했습니다.
- **감사의 A2, timeline bound value에 출처 칸이 없음.** 9.10 D32가 결정했고 "the field and the lint are 9.13's"였는데, 만들어지지 않았습니다. 근거는 `bound-values.md`에만 있었습니다.
- **감사의 A3, 게임 chain이 발표 슬라이드에 기댐.** "`game-task-chain` paces 8 of 51 files (3 judging: c2-p2a, c2-p2b, c7-gaming) on a talk deck."
- **감사의 A4, build gate의 구멍.** 9.14 이후 CI가 이 manifest를 compile한 적이 없고, `make check`가 `build/`를 해시하지 않는 등.

**확인된 것("Sound, and verified").** "129/129 artifacts match both manifests; 5 gate pins equal current bytes; 129/129 schema-valid; 863 arrive + 189,484 spawn records all carry `declared_class`, idle in exactly the 7 predicted files; 19 judging / 32 reporting / 78 variants; dataset lint clean; harness suite 279 passed"; 재현 "`make check` 1517 s exit 0 …; `variants.py --check` 2098 s exit 0 (78); `replay_fold_in.py --check` 14 s exit 0 (6 streams byte-identical from landings); `batch_fold_in.py --check` exit 0"; 출처 "29 entries, 28 measured on own campaigns with version, runner, instrument, repeats, stability rule; 6,953 leaf numerics 96.6 % measured; 312 tagged objects 97.4 % `meas-ci`; the 13 + 6 critical findings each resolved against a primary read; session/build entries regenerate byte-for-byte".

**9.15 줄에 없던 문서 낡음.** TIMER backlog 문장(interpretation contract), 낡은 사전 등록 숫자("25 judging, K = 13" 등), `dataset/README.md`의 demand window 규칙, `measurement-overview.md`의 release 표, `references.md`의 `dhakal-chi18` 중복과 상태 줄들, `sources.yaml`의 아무것도 받치지 않는 id와 `ocallahan-atc17` note, `archetypes.yaml:1`의 "(v0.1)", 고아가 된 `dataset/meas/summary.json`, 데이터 공개(release URL과 해시, LICENSE, CC-BY-NC-SA, 손으로 만드는 release), 파일보다 오래 사는 일괄 작업의 manifest `demand`("c2-p1a 14.5 lanes, c2-p2a 9.4"). 이것들은 2026-10-11에 9.15 줄에 합쳐졌습니다.

**무엇이 바뀌었나.**

- 감사의 A2는 9.18이 묶는 값의 출처 칸과 `lint_bound_sources`로 실행했고, 지금은 `lists.yaml`과 `shapes.yaml`에 걸립니다(2.6절).
- 감사의 A4는 9.18(build gate)과 9.22(build 시간)로 실행했습니다. 그 뒤 build는 파일을 남기지 않는 모양으로 다시 바뀌었습니다(9.4절).
- 감사의 A1과 A3이 가리키던 파일과 entry는 지금 데이터셋에 없습니다.
- 측정할 원하지 않는 작업의 backlog(`gnome-software`와 `packagekitd`, `snapd` 자동 갱신, `updatedb.plocate`, `update-initramfs`, `mandb`와 `apt-get update`): 이 가운데 `snapd`의 갱신(`snap-refresh`)과 `apt-daily`의 목록 갱신(`package-lists-update`)은 14.8이 쟀습니다. 나머지는 `_dev/TODO.md`의 backlog에 있습니다.

## 13.5 지금 기계가 지키는 검사들

이 검토들의 결과 가운데 일부는 매번 도는 검사가 되었습니다. 목록만 적습니다.

- `make lint`: repo lint(subset, 필수 필드, 태그와 locator, freeze, `declared_class` 거부), 묶는 값의 출처, 규칙의 검사, release-map lint(2.7절).
- build 안에서 파일마다 도는 lint(`lint_canonical`): 사건의 순서, 이름 길이, 프로세스 표와 focus, program의 끝, JSON Schema. 그리고 파일마다 모든 job이 그 길이 안에 끝나는지의 확인(`compose.py`의 `verify`).
- `make check`: `desktop.yaml`이 데스크톱 기록에서 다시 접은 것과 같은지, manifest가 커밋된 바이트와 같고 그 입력이 지금의 tree인지, 디스크에 남긴 파일이 manifest가 고정한 것인지(`check_build.py`), 파일의 색인이 규칙이 주는 것과 같은지.
- `make check-files`: 뽑은 파일을 다시 compile해 manifest의 해시에 댐. CI는 12개.
- 테스트: 규칙이 짓는 파일(`test_compose.py`, `test_index.py`), 기록된 thread의 재생(`test_thread_replay.py`), 측정 entry가 pooled record에서 다시 생성되는지(9.4절), 표에서 뽑은 흐름이 측정 빈도를 지키는지(8.5절).
- 도구의 `--check`: `compile.py`, `desktop_fold_in.py`, `index.py`, `fetch_streams.py`, `batch_fold_in.py`, `thread_fold_in.py`.

검사가 지키지 못하는 것은 2.7절에서 본 그대로입니다. 형식은 지키지만 근거가 옳은지는 사람이 읽어야 합니다. Phase 9의 끝에서 그 일을 한 것이 9.16의 주장 감사입니다.

---

# 14장 · 기록이 스스로 밝힌 한계

이 장은 이 권 전체에 흩어진, 기록이 스스로 "stated limitation"으로 적은 것들을 한곳에 모읍니다. 각 줄의 괄호는 그 한계를 진술한 기록입니다.

1. **장소.** 측정값은 "this software on this machine"이며 데스크톱의 진실이 아니다: runner, 한 CPU에 고정, EPYC 7763 하나, 세 kernel에 걸친 열네 주쯤, Xvfb 또는 헤드리스, GPU·주사율·소리·사람 없음(결정 5; 9.5 D10; `measurement-overview.md` §11). 실제 데스크톱 검증은 하지 않음. 이 범위는 논문에 실림(인지오의 결정, 2026-10-16; `docs/research-claims.md`).
2. **CPU 모델 하나.** `maricq-osdi18`의 권고(여러 VM, 여러 시간)를 비교 가능성을 위해 따르지 않음 — "a stated limitation of the library's precision"(workflow 문서).
3. **정밀도는 재현성이지 대표성이 아님**(2026-09-20 memo §2).
4. **멈춤의 낙관성.** 처음 통과에서 멈춘 반폭은 낙관적이며, 모의실험한 네 entry(`office-writer`, `mail-client`, `image-editor`, `audio-player`)에서 명목 95 % 구간이 참값을 덮는 것은 캠페인의 약 91–95 %(9.5 D88; `chow-aoms65`; `measurement-overview.md` §6). 2026년 12월에 잰 entry는 이 수치를 적지 않음.
5. **t 구간과 대표본 공식.** 비모수 중앙값 구간을 쓰지 않음; 비율 분산은 n > 30, cv < 10 %의 대표본 결과인데 반복은 대부분 30 미만(workflow 문서).
6. **예외로 담은 값.** 그 반폭보다 작은 차이에 어떤 결과도 기댈 수 없음(9.6 D29).
7. **추적의 영향.** run 평균이 추적 아래에서 길게 잡힘(추적 없는 것 ÷ 있는 것이 0.72–0.98), entry별로 notes에 적음(9.5 D82 등). 대조군 뒤에 잰 단계들은 확인하지 않음(8.2절).
8. **자극.** SWELL-KW 하나(2012, Windows 실험실, 키만, 15.6 ms 양자화); 다른 타이핑으로 바꾸면 입력당 CPU가 −9 %에서 +34 % 달라짐(8.3절). 포인터 입력 없음; GIMP와 Kdenlive는 스크립트 포인터(design).
9. **순서와 동시 깨어남.** 재생하는 entry는 프로그램 안의 순서를 지키지만, 표에서 뽑는 entry(`renderer-hidden`과 표로 짓는 일괄 작업들)는 빈도와 분포만 지킴. 프로그램 사이의 동시 깨어남은 어디에도 없음. 재생하는 응용에서는 키 입력이나 포인터, operation의 길 밖의 깨어남이 누가 깨웠든 기록된 시각에 와서, 한 thread의 늦음이 다른 thread로 번지지 않음. 재생하는 job에서는 번지되, 단추로 시작한 백업과 snap 갱신의 바깥에서 끝난 block은 기록된 시각에 끝남(8.5절; 13.3 spec 결정 9, 13.3 D10; `docs/workload/building-plan.md` §6).
10. **디스플레이와 GPU의 방향.** compositor 주기는 60 Hz이나 위상이 없음; CPU 래스터화가 run 길이를 과대(9.5 D24).
11. **X11과 Wayland.** 응용은 X11 client로, 세션은 Wayland에서 잼; Wayland 데스크톱에서의 각 프로그램은 관찰 안 됨(9.10 D172).
12. **조합의 빈도.** 규칙이 허락하는 조합은 모두 파일이지만, 어떤 조합이 얼마나 자주 일어나는지는 말하지 않음. 데스크톱 동시 출현과 전환 빈도의 Linux 출처를 찾지 못했기 때문(14.9 spec 결정 5; 9.10의 검색). 첫 job 앞의 60 s, 둘째 job의 시작 시점, job 없는 파일의 600 s는 design.
13. **두 기록의 이음매.** 이름, 부모, 명령줄, nice 값은 arm64 데스크톱의 기록, CPU는 x86-64 runner의 측정. 대응하는 프로세스가 없으면 측정의 명령줄이 들어감. x86-64 데스크톱의 트리는 기록하지 않음(14.5–14.8 spec 결정 5와 7).
14. **사용자 행동의 값.** focus가 머무는 9.1 s는 Windows 실험실의 사무 작업에서, 세 동작의 빈도는 실험실의 관찰과 두 연구를 이은 추정과 상한에서, 탭 수는 Firefox에서 옴(11.2절).
15. **우선순위의 단위.** nice 값과 policy는 프로세스마다 하나: 자기 프로세스와 값이 다른 thread와, 실행 중에 시작되는 자식(업그레이드의 nice 19 일, CPU의 2.7 %)은 자기 값을 갖지 않음(14.5–14.8 spec 결정 19; 9.11 D20). 묶음이 없는 Linux라 cgroup의 몫도 없음(11.2절).
16. **세션.** 세션 entry는 사람이 떠나 화면이 꺼진 상태만 잼; 파일의 세션 프로세스 103개는 job의 첫 프로세스인 것(Tracker의 miner, `snapd`) 말고는 일을 하지 않음(9.9 D9; 9.10 D28; `docs/data-contracts.md` §4).
17. **일괄 작업의 하루.** 무인 업그레이드는 2026-07-27이라는 하루의 업데이트; 다른 날은 다른 job(`package-upgrade`의 notes).

데이터셋의 다른 한계, 곧 파일이 지어지는 방식에서 오는 것들은 `docs/workload/building-plan.md`가, 라벨의 것은 `docs/workload/ground-truth-criteria.md` §6이 적습니다.

---

# 15장 · 용어 정리

이 권에서 풀어 쓴 낱말을 모읍니다. 앞의 무리는 이 저장소가 만들었거나 자기 뜻을 준 **프로젝트 용어**, 뒤의 무리는 웹 개발에서 잘 만나지 않는 **OS·scheduling 용어**입니다. 괄호 안은 처음 나온 장입니다.

## 15.1 프로젝트 용어

| 용어 | 뜻 |
|---|---|
| archetype (서문) | 어떤 종류의 프로그램이 CPU를 어떻게 쓰는지를 규칙과 숫자로 적은 항목. `dataset/archetypes.yaml`의 entry 하나 |
| archetype library (서문) | archetype 32개를 담은 `dataset/archetypes.yaml`, 데이터셋의 맨 아래 층 |
| 규칙, 목록 (서문) | `dataset/shapes.yaml`과 `dataset/lists.yaml`. 앞의 응용과 뒤의 job들의 조합마다 파일을 짓는 규칙과, 그 재료인 응용과 job의 목록 |
| job, job 항목 (서문) | build, 내보내기, 업그레이드 같은 무거운 작업; `lists.yaml`에서 프로그램과 그 run이 시작되는 방식을 함께 적은 항목 하나 |
| timeline (서문) | 어떤 프로그램이 언제 시작해 어떤 archetype으로 사는지를 적은 각본. 규칙이 짓고, 손으로 쓴 것은 없음 |
| compile, `wlc` (서문) | timeline과 library를 읽어 무작위성을 모두 풀어 낸 실행 가능한 workload 파일을 만드는 단계와 그 컴파일러 |
| 라벨 (서문) | job의 run이 기다리는 작업(`waited for`)인지 미뤄도 되는 작업(`can be put off`)인지. 시작 방식에서 따라 나오며 compiler가 적음(`docs/workload/ground-truth-criteria.md`) |
| 상황, 형태(shape) (서문) | 앞의 응용과 job들의 조합 하나; 그 조합을 job의 라벨과 앞에 응용이 있는지로 묶은 종류 |
| 데스크톱 기록 (서문, 3장) | 설치된 arm64 Ubuntu 24.04에서 각 시작을 해 보고 적은 프로세스 트리. 이름, 부모, 명령줄, nice 값과 policy의 출처(`dataset/desktop-map.yaml`, `dataset/desktop.yaml`) |
| burst, gap (1장) | 한 번 깨어나 CPU를 연속으로 쓰는 덩어리; 깨어남 사이의 간격 |
| scholarly (1장) | 동료 심사 논문이나 보관된 preprint 출처. 경험적·통계적 주장을 역할 안에서 받칠 수 있음 |
| deployed-system (1장) | 배포된 소프트웨어의 문서, 소스, 데이터 출처. 존재 주장, 그 시스템이 문서로 밝힌 자기 설계, 자기 보고 수치를 받침(9.12 D112가 넓힘) |
| talk, conference abstract or news report (1장, 2장) | 발표 슬라이드, 학회 초록, 뉴스 기사 출처. 각주 등급; 주장과 숫자는 발표자나 기자의 보고로만(9.12 D113) |
| measurement, `meas-ci` (1장, 6장) | 이 프로젝트가 GitHub runner에서 직접 잰 측정, 그리고 그 출처 id |
| label: design / convention / arithmetic (1장, 2장) | 출처가 말하지 않는 값에 다는 꼬리표: 우리가 고른 설계값 / 관례 / 다른 값에서 계산한 값. Phase 9 결정 1이 적은 넷째 placeholder는 두지 않고, 측정을 기다리는 값은 `meas-pending` |
| `references.md` (2장) | 사람이 읽는 인용 장부. 모든 출처 id의 `cite`, `role`, `status` |
| `sources.yaml`, registry (2장) | 기계가 읽는 출처 장부. 데이터셋이 값이나 구조를 끌어오는 출처만, `type`과 `locator_pattern`과 `notes` |
| subset lint (2장) | `sources.yaml`의 모든 id가 `references.md`에 항목을 가져야 한다는 검사 |
| id-minting rule (2장) | 출처 id를 만드는 규칙. 인용 단위 하나 = 항목 하나; type별 id 모양 |
| source 태그, locator (2장) | 값 옆의 `<id>` 또는 `<id>:<locator>`. locator는 출처 안의 위치(절, 슬라이드, 파일, 캠페인) |
| `locator_pattern` (2장) | registry 항목이 locator에 요구하는 정규식 |
| existence claim, 존재 주장 (2장) | "배포된 소프트웨어에 이런 시나리오, 설정, 범주가 있다"는 주장 |
| citation-tier rule (2장) | 출처의 등급(scholarly는 번호 참고문헌, deployed-system과 talk·뉴스는 각주)과 각 등급이 받칠 수 있는 주장 |
| status: verified / to-pin / provisional (2장) | 원문과 좌표를 확인함 / 식별은 확실하나 버전 고정이 남음 / 식별이 불완전해 인용 금지 |
| role A–D (2장) | 출처 역할의 네 글자: A 존재(프로그램, 명령, 시작하는 장치, 쓰임의 종류), B 프로그램이 하는 일의 구조와 그것을 적는 형식, C 사람의 행동(입력의 시각, focus가 머무는 시간, 동작의 빈도), D 우리 자신의 측정("this software on this machine", `meas-ci`) |
| the negative result (2장) | 이름이 붙은 데스크톱 process tree를 시간에 따라 담은 공개 trace는 없다는 발견 |
| `bind_source`, `count_source`, `rate_source` (2장) | 파일이 묶는 값마다 태그나 꼬리표를 다는 칸: job이 묶는 값, 탭의 수, 동작의 빈도(9.10 D32, 9.18) |
| `references` (2장) | `lists.yaml`과 `shapes.yaml`에서 숫자가 아니라 사실을 받치는 출처: job의 시작, 두 job을 떼어 놓는 장치 |
| `meas-pending`, freeze (2장) | 측정을 기다리는 값의 표시; `make lint`의 freeze가 library의 파라미터와 파일이 묶는 값 모두에서 거부 |
| `meas-local` (2장) | 노트북 같은 이름 붙은 개인 기계의 측정 형식(9.12 D110) |
| `meas-releases.yaml`, release-map lint (2장, 9장) | 데이터가 인용하는 캠페인 태그마다 그 원자료 release와 asset의 SHA-256을 적은 지도, 그리고 지도에 없는 태그를 실패시키는 lint |
| verification standard (3장) | Phase 9 결정 1: 원문 구절, 위치, 읽은 사본, 주장 전체(대상, 단위, 통계량, 범위, 모집단), 독립 읽기, 못 찾으면 미검증, 출처 없는 값은 꼬리표 |
| montage (3장) | 한 archetype의 숫자를 서로 다른 관찰에서 가져와 이어 붙이는 것. 결정 2가 금지 |
| observation (3장) | 하나의 연구 모집단, 하나의 trace, 하나의 측정 run. 우리 측정 run도 하나의 관찰 |
| four search classes (3장) | 결정 4의 검색 네 부류: S1 문헌, S2 프로젝트·벤더 문서와 소스, S3 공개 trace와 데이터셋, S4 우리 측정이 볼 수 있는가 |
| exit criteria (3장) | Phase 9를 끝내는 조건(결정 8): 세 감사를 최종 상태에서 다시 돌려 미해결이 없을 것 |
| critical findings (4장) | 2026-09-13 memo가 적은 원문과 저장소의 불일치들: 발견 열셋(A1–A5, B1–B7, C)과 원문과 대조하지 못한 출처의 목록 하나(D) |
| claim inventory (4장) | 저장소가 외부 출처에서 가져온 모든 주장의 목록(`claims.md`), 판정 없음 |
| neutral topic (4장) | 저장소의 숫자와 표현을 뺀, 읽는 이에게 주는 질문(`topics.md`) |
| independent read (4장) | 저장소의 설명을 모르는 채 원문을 읽은 기록(`reads/R01–R11`) |
| comparison (4장) | 읽기 결과와 저장소 문장을 위치마다 맞댄 판정(`compare/K1–K5`) |
| 판정 어휘 (4장) | SUPPORTED, WORDING-FIX, MISATTRIBUTED, CONTRADICTED, NOT IN SOURCE, OURS-UNDER-SOURCE-TAG, UNVERIFIABLE; 9.11이 더한 NOT READ |
| measurement audit, M/D/C/X (4장) | 측정 요약을 원자료에서 재현하고 파라미터를 measured / derived / convention / 불일치로 분류한 감사 |
| compiled-number audit, HOLDS/STALE/WRONG/UNCHECKABLE (4장) | 문서에 적힌 compile된 숫자 진술을 build에 대어 판정한 감사 |
| re-analysis (5장) | 9.3이 고친 분석기를 release `meas-ci-2026-08-28`에 한 번 돌린 것. `dataset/`은 바꾸지 않음 |
| name verification, level (6장) | 프로세스 이름이 실제로 그 모양으로 나타나는지의 확인과 등급(`runtime`, `binary-only`, `package-not-found` 등) |
| campaign (6장) | 한 측정의 모든 반복. `meas-ci:<workflow>:<첫 batch 날짜>`로 태그 |
| family (6장) | 같은 workflow와 trigger 파일을 쓰는 측정 무리(interactive, playback, build, background, desktop, session, costs 등) |
| trigger 파일 (6장) | `.github/campaign*.json`. 바뀌면 그 workflow가 시작됨 |
| machine gate (6장) | AMD EPYC 7763이 아닌 runner가 아무것도 재지 않고 끝나게 하는 장치(`machine_gate.sh`) |
| settle (6장) | 프로그램을 띄운 뒤 launch 작업이 끝나기를 기다리는 시간. 프로그램마다 trace로 정하는 design |
| long-phase probe, span probe (6장, 8장) | settle을 정하거나 긴 시간에도 값이 유지되는지 보는 긴 탐침. 반복이 아니며 값을 바꾸지 않음 |
| phase (6장) | job 안의 측정 단계 하나(idle, driven, op, play, install 등) |
| wake, run, gap, component, residual, table (6장) | 깨어남; 그 깨어남의 CPU 시간; component의 깨어남 사이 간격; 프로세스 역할 안의 스레드 이름 하나; 95 %를 덮고 남은 나머지; 열 분위수와 최솟값·최댓값과 열한 구간 평균의 측정 분포 |
| 기록된 thread, stream (6장, 9장) | 측정의 한 반복에서 thread마다 읽은 깨어남과 CPU. 재생하는 entry는 표 대신 이것으로 compile됨(`dataset/thread-streams.yaml`, `threads-*` release) |
| per-input run, window rule (6장) | 입력 하나에서 다음 입력까지 process tree가 쓴 CPU에서 유휴 소비를 뺀 값 |
| operation (6장) | 벤치마크가 정의한 무거운 동작(page load, unsharp mask, preview render, send) |
| batch loop, voluntary block 사이의 run (6장) | 일괄 entry의 형식: 스스로 잠들기 전까지의 CPU 덩어리와 그 뒤의 block을 반복 |
| input window (6장) | 측정이 반복마다 재생한 입력 기록의 600 s 조각(`dataset/meas/streams/`) |
| repeat, landing (7장) | 새 runner 위의 job 하나; 올바른 모델을 뽑아 측정을 마친 job |
| pool, pooled record (7장) | 유효한 반복을 모아 값을 계산하는 것과 그 결과(`pooled.json`, `results.md`) |
| fold-in (7장) | pooled record의 값을 `archetypes.yaml`에 써 넣는 단계 |
| stability rule (7장) | 담는 모든 값의 95 % t 반폭이 5 % 또는 1 µs 이하, 같은 기계 반복 최소 다섯 |
| half-width, tolerance, floor (7장) | 신뢰구간의 반폭; 넘으면 안 되는 선(5 %); 시간 값의 바닥(1 µs) |
| projection (7장) | 지금의 퍼짐이면 몇 번의 반복에서 통과할지의 예측 |
| first batch (7장) | 캠페인의 첫 반복 묶음(최소 다섯) |
| 다섯 가지 예외 (7장) | machine spread, between sessions, sparse, rare event, recording runs out |
| stability ledger (7장) | library 전체에서 허용 오차를 통과한 값과 예외로 담은 값의 셈(`stability_ledger.py`) |
| carried value (7장) | entry가 담는 값 |
| first crossing, binding value (7장) | 처음 기준을 통과한 순간에 멈추는 것; 그때 멈추게 한 값. 그 반폭은 낙관적 |
| validity check (8장) | 반복이 pool에 들어가기 전의 유효성 검사 |
| untraced control (8장) | 같은 단계를 perf 있이/없이 돌려 추적의 영향을 잰 대조군 |
| stimulus-sensitivity check (8장) | 다른 타이핑 기록(136M Keystrokes)으로도 재어 자극의 영향을 본 사전 등록 점검 |
| time windows (8장) | 단계를 시간 창으로 나눠 평균이 숨기는 변화를 읽는 것 |
| burstiness, dispersion (8장) | 구간별 wake 수의 분산 ÷ 평균; 측정과 compile의 몰림 비교 |
| threat to validity (8장) | 결과의 타당성을 위협하는 알려진 한계의 진술 |
| release (9장) | 캠페인의 원자료를 담은 GitHub release(영구). 기록된 thread의 stream은 따로 `threads-*` release |
| campaign record, campaign workflow (9장) | `measurement-campaign-record.md`(캠페인마다의 결과)와 `measurement-campaign-workflow.md`(공통 규칙) |
| `validation_stats`, `modeling_notes` (10장) | entry의 출처 펼침(심판, run, 통계, scope)과, 우리가 출처 위에 얹은 것의 기록 |
| `binding_params` (10장) | archetype이 아니라 파일이 값을 주는 파라미터 이름들(예: `total_work`) |
| fidelity map (11장) | 2026-10-10 감사의 차원별 현실 근접도 표(FAITHFUL, PROXY, STYLISED, DESIGN, UNGROUNDED) |
| research slice (12장) | Phase 9의 영역별 연구-결정 하위 작업 |
| scope card, candidates, decision session, hand-off (12장) | 조각의 할 일 목록; 네 부류 검색이 찾은 후보 정리; 항목을 하나씩 인지오에게 가져오는 결정 자리; 다음 작업으로 넘기는 changelog 항목 |
| class census (12장) | 모든 측정 대상의 스레드마다 policy와 nice를 조사한 것(9.11, release `meas-ci-probes-2026-10-07b`) |
| coverage sweep (13장) | changelog의 "덮음" 주장을 코드와 기록에 하나씩 대어 읽은 2026-09-28의 정리 |
| class A defect (13장) | 2026-10-10 감사에서 인지오의 결정이 필요했던 결함(감사의 A1–A4; critical findings의 A1–A5와 다름) |
| exit audits, 9.16 (3장, 13장) | 주장, 측정, compile된 숫자의 세 감사를 Phase 9의 최종 상태에서 다시 돌린 일 |

## 15.2 OS·scheduling 용어

| 용어 | 뜻 |
|---|---|
| scheduler (1장) | 여러 프로그램이 CPU를 나눠 쓸 때 다음에 누가 CPU를 받을지 정하는 운영체제 부품 |
| slice, time slice (4장) | scheduler가 한 번에 주는 CPU 시간 조각 |
| context switch, voluntary / nonvoluntary (4장) | CPU가 한 스레드에서 다른 스레드로 넘어가는 일; 스스로 잠들어 넘기면 voluntary, 빼앗기면 nonvoluntary |
| comm (4장) | 커널이 프로세스마다 저장하는 실행 파일 이름, 최대 15자(`TASK_COMM_LEN` 16, NUL 포함) |
| vCPU (6장) | 가상 머신에 할당된 가상 CPU |
| pin (6장) | 프로세스를 특정 CPU에서만 돌게 묶는 것(`taskset`) |
| Xvfb (6장) | 화면 없이 메모리 안에서 도는 X 서버 |
| `perf sched record` / `timehist` (6장) | scheduler 사건(누가 언제 CPU에 오르내렸고 누가 깨웠는지)을 기록하고 읽는 Linux 도구 |
| taskstats (6장) | 스레드가 끝날 때 커널이 넘겨주는 회계 기록(CPU, 경과 시간, block I/O 지연, nice, policy) |
| schedule-in (6장) | 스레드가 CPU를 받는 순간 |
| preemption (6장) | 스레드가 스스로 잠들지 않았는데 scheduler가 CPU를 빼앗는 것 |
| voluntary block (6장) | 스레드가 I/O나 사건을 기다리며 스스로 CPU를 내려놓는 것 |
| DKMS (6장) | 커널이 바뀔 때 외부 커널 모듈을 다시 빌드하는 장치 |
| chroot (6장) | 디렉터리 하나를 새 루트 파일시스템처럼 쓰는 격리 환경 |
| EEVDF (6장) | Linux의 현재 기본 공정 scheduler |
| lane (6장) | simulator가 흉내 내는 CPU 하나 |
| RTKit (11장) | 데스크톱 프로그램에 실시간 우선순위를 나눠 주는 서비스 |
| cgroup slice (11장) | systemd가 프로세스 무리를 묶어 CPU 무게를 주는 단위(예: `app.slice`, `background.slice`) |
| scheduling policy, `SCHED_IDLE` (12장) | 스레드가 속한 scheduling 규칙의 종류; 다른 일이 있으면 거의 CPU를 받지 못하는 가장 낮은 policy(커널 무게 3) |
| nice (12장) | 보통 policy 안의 상대적 무게를 정하는 -20부터 19까지의 값(높을수록 덜 받음) |
