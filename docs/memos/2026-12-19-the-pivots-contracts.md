# research pivot의 contract 셋이 freeze됐어요 — process table, process list, schedule

> Status: memo · Created 2026-12-19 · Updated 2026-12-19
> 열림 — 경민이 알려줄 것 하나(§7): v7.0의 EEVDF에서 model하지 않는 장치. 담당 인경민.
> From 인지오 to 인경민. 규범 문서는 `docs/data-contracts.md`의 §4 "The process table", §5, §7이에요. 이 memo는 그 세 곳을 풀어 쓴 거예요. 급하면 TL;DR과 §3, §4만 읽어도 돼요.

## TL;DR

- research pivot의 contract 셋을 2026-12-19에 freeze했어요: workload file의 **process table**, LLM과 rule에게 보여주는 **process list**, daemon이 simulator에게 건네는 **schedule**.
- LLM은 이제 process마다 nice 값을 줘요. schedule은 "`t_us`에 이 process들을 이 값으로"라는 entry의 목록이에요.
- simulator는 Linux kernel이 하는 대로 그 값을 적용해요: nice를 weight로 바꾸고, child에게 물려주고, `SCHED_IDLE`을 Linux 방식으로 다뤄요.
- 구두로 합의한 대로(2026-12-19) simulator가 model하는 machine은 grouping이 없는 Linux예요.
- 지금의 strict idle band는 Linux의 `SCHED_IDLE`(weight 3)로 바뀌어요. simulator에서 가장 크게 바뀌는 곳이에요.
- run의 설정 두 값(`base_slice_us` 700, `context_switch_us` 2), trace의 `config_applied` line, 따를 kernel version(원본 Linux v7.0)도 정했어요(§7).
- 경민에게 묻는 것은 하나예요: v7.0의 EEVDF에서 model하지 않는 장치가 있으면 알려 주세요.

## 1. 무엇이 왜 바뀌었나

`exp/cfs-weights` branch에서는 recognizer가 **process name마다 weight**를 줬어요(`{"code": 932, "make": 100}`). 이 방식에는 세 가지 문제가 있었어요.

- **name이 같으면 값도 같아요.** `chrome` process 열다섯 개가 전부 같은 weight를 받아요. 화면을 그리는 process와 뒤에 숨은 tab의 process를 구분할 수 없어요.
- **weight는 cgroup의 scale(1~10000)이에요.** 그런데 우리는 cgroup으로 CPU를 나누지 않는 machine을 model하기로 했어요. 그리고 nice를 이 scale로 바꾸면 값이 뭉개져요. nice 18과 nice 19가 둘 다 1이 돼요.
- **child를 다루는 규칙이 없었어요.** `make`가 낳는 `cc1`은 `cc1`이라는 name의 weight를 따로 받았어요. 실제 Linux에서는 child가 parent의 nice를 물려받아요.

그래서 이렇게 바꿨어요. 값의 주인은 name이 아니라 **process 하나하나**(`pid`)이고, 값은 Linux가 실제로 쓰는 **nice**이고, child는 **parent의 값을 물려받아요**. 원칙은 하나예요: 판단이 필요 없는 곳은 Linux kernel이 하는 대로 한다.

## 2. contract 셋이 각각 무엇인가

| contract | 어디에 있나 | 누가 쓰고 누가 읽나 | 무엇을 담나 |
|---|---|---|---|
| process table | workload file 안의 `processes` | dataset이 쓰고, daemon과 simulator가 둘 다 읽어요 | process마다 `pid`, parent, name, command line, program이 스스로 정한 nice와 policy, 시작 시각 |
| process list | daemon 안에서만 만들어져요 | daemon이 만들어 LLM과 rule에게 보여줘요 | 그 순간 돌고 있는 process들과 focus를 가진 process |
| schedule | file 하나 | daemon이 쓰고 simulator가 읽어요 | 어느 시각에 어느 process의 값을 무엇으로 바꾸는지 |

경민이 맞춰 만드는 것은 **process table**과 **schedule** 둘이에요. process list는 daemon 쪽 일이라 §6에 참고로만 적었어요.

process table은 이렇게 생겼어요(form을 보이려고 지어낸 예예요. 실제 값은 인지오가 dataset에서 채워요).

```jsonc
"processes": [
  { "pid": 1,    "ppid": null, "name": "systemd", "cmdline": "/sbin/init",  "t_arrive": 0 },
  { "pid": 900,  "ppid": 1,    "name": "systemd", "cmdline": "/usr/lib/systemd/systemd --user", "t_arrive": 0 },
  { "pid": 1200, "ppid": 900,  "name": "gnome-terminal-", "cmdline": "/usr/libexec/gnome-terminal-server", "t_arrive": 0 },
  { "pid": 1250, "ppid": 1200, "name": "bash",    "cmdline": "bash",        "t_arrive": 0 },
  { "pid": 2000, "ppid": 900,  "name": "code",    "cmdline": "/usr/share/code/code", "t_arrive": 0, "t_depart": 1717000000 },
  { "pid": 2400, "ppid": 900,  "name": "tracker-miner-f", "cmdline": "…",   "t_arrive": 0, "nice": 19, "policy": "idle" },
  { "pid": 3100, "ppid": 1250, "name": "make",    "cmdline": "make -j8",    "t_arrive": 2000000 }
]
```

- `pid`는 file 안에서 겹치지 않는 정수예요. schedule도, thread의 `process` field도 이 숫자로 process를 가리켜요.
- `ppid`는 parent의 `pid`예요. parent도 반드시 이 table 안에 있어요. root만 `null`이에요.
- `nice`와 `policy`는 **program이 스스로 정한 경우에만** 적혀요. 위의 Tracker는 스스로 `SCHED_IDLE`, nice 19로 들어가는 program이라 둘 다 적혀 있어요. 적혀 있지 않으면 parent의 값을 물려받아요(§4의 3).
- `t_depart`는 사용자가 닫는 시각이에요. 스스로 끝나는 process에는 없어요.

## 3. schedule 읽는 법

| | 지금 (`exp/cfs-weights` merge 직후) | freeze된 contract |
|---|---|---|
| 값의 주인 | process name | process의 `pid` |
| 값 | weight 1~10000 | nice 정수 -20~19, 또는 policy `normal` / `idle` |
| entry 하나에 담긴 것 | config 전체 (`algorithm`, `params`, `weights`) | `t_us`와 `set` — 바꿀 process만 |
| 처음 값을 주는 entry | 있음 (boot default) | 없음 |

```jsonc
{ "workload_id": "…", "condition": "…",
  "base_slice_us": 700,          // run의 설정 (§7)
  "context_switch_us": 2,
  "schedule": [
    { "t_us": 2450000, "set": [ { "pid": 3100, "nice": 10 }, { "pid": 2000, "nice": -5 } ] },
    { "t_us": 61300000, "set": [ { "pid": 3100, "policy": "idle" } ] }
  ] }
```

이 예를 말로 풀면 이래요.

- **2.45초에** `make`(pid 3100)의 nice가 10이 되고, editor(pid 2000)의 nice가 -5가 돼요. 다른 process는 아무것도 안 바뀌어요.
- **61.3초에** `make`의 policy가 `idle`이 돼요. `make`의 nice는 10으로 남아 있지만, `idle`인 동안에는 nice가 효과가 없어요.
- `t_us`는 값이 **실제로 적용되는 시각**이에요. 질문은 2초에 나갔고 답이 0.45초 걸렸다면 daemon이 2.45초로 적어서 줘요. simulator는 질문과 답을 몰라도 돼요. 적힌 시각에 적용만 하면 돼요.
- 맨 위의 `base_slice_us`와 `context_switch_us`는 run 전체의 설정이에요. 둘 다 필수이고, 없으면 file을 거부해요(§7).
- "처음 값을 주는 entry"가 없어요. process는 자기 시작 값으로 시작하기 때문이에요(§4의 3). 아무 값도 바꾸지 않는 Linux default condition의 schedule에는 entry가 하나도 없어요.

## 4. simulator가 하는 일

### 1) grouping이 없는 Linux

모든 thread가 자기 weight로 직접 경쟁해요. session이나 app으로 먼저 묶어서 나누지 않아요.

실제 Linux에는 autogroup이라는 기능이 있어서, 켜져 있으면 terminal 창 하나가 한 묶음이 되고 CPU를 묶음끼리 먼저 나눠요. 우리는 이게 꺼진 machine을 model해요. Linux에 실제로 있는 설정이에요(`/proc/sys/kernel/sched_autogroup_enabled`에 0, 또는 boot할 때 `noautogroup`). autogroup이 켜진 machine에서는 결과가 다를 수 있다는 점은 논문에 limit으로 적어요.

### 2) 값은 process의 것, 모든 thread에 적용

process마다 nice와 policy가 하나씩 있고, 그 process의 모든 thread가 그 값을 가져요. workload file의 thread는 `process` field로 자기 process의 `pid`를 가리켜요.

Linux 자체는 nice를 thread마다 따로 둬요. 그런데 실제로 배포된 도구(CachyOS가 싣는 ananicy-cpp)는 process의 모든 thread에 같은 값을 줘요. 우리도 그 방식이에요.

### 3) 시작 값과 물려받기

process가 시작할 때의 값은 이렇게 정해져요.

1. process table에 자기 `nice`나 `policy`가 적혀 있으면 그 값이에요.
2. 적혀 있지 않은 field는 **그 순간 parent의 값**을 물려받아요.
3. root는 적힌 값이 없으면 nice 0, `normal`이에요.

물려주는 일은 simulator가 해요. 실제 Linux에서 kernel이 하는 일이고, simulator가 kernel 역할이기 때문이에요. 그래서 schedule에는 LLM이나 rule이 내린 판단만 들어가고, 물려준 값은 들어가지 않아요.

여기서 생기는 일이 하나 있어요. **thread가 없는 process**예요. `bash`나 terminal 같은 ancestor는 CPU를 쓰지 않아서 thread가 없지만 process table에는 있어요. `make`가 시작할 때 `bash`의 값을 물려받아야 하니, simulator가 이런 process의 값도 들고 있어야 해요. schedule이 `bash`의 nice를 바꿔 두면, 그 뒤에 `bash`에서 시작하는 process는 그 값으로 시작해요.

### 4) child started mid-run

`make`가 fork하는 `cc1`처럼 **시작 시각이 scheduling의 결과인 process**를 이렇게 불러요. spawn table의 child가 대표적이에요.

- `pid`가 없어요. process table에도 없고, LLM에게도 안 보이고, schedule이 가리키지도 않아요.
- 시작할 때도 그 뒤에도 **항상** process table에 있는 가장 가까운 ancestor의 값을 따라요.

"그 뒤에도"가 중요해요. 예를 들면 이래요.

| 시각 | 일어난 일 | `make`의 nice | 돌고 있는 `cc1`들의 nice |
|---|---|---|---|
| 2.0초 | `make`가 `bash`(nice 0)에서 시작 | 0 | — |
| 2.0~2.45초 | `make`가 `cc1` 여덟 개를 fork | 0 | 0 |
| 2.45초 | entry: `make`를 nice 10으로 | 10 | **10** (같이 바뀜) |
| 그 뒤 | 새 `cc1`이 시작 | 10 | 10 |

2.45초에 이미 돌고 있던 `cc1`도 10이 돼요. 이건 Linux가 저절로 하는 일이 아니에요. Linux에서 child는 시작할 때 한 번만 물려받아요. 우리 design이고, contract에도 design이라고 적어 뒀어요. 이유는 이래요: 실제 machine의 daemon은 이런 child들을 볼 수 있어서 하나씩 값을 줄 수 있는데, 우리 daemon은 child가 언제 시작하는지 알 수 없어요. 그래서 simulator가 그 일을 대신해요.

구현은 단순해요. child started mid-run의 값을 따로 들고 있지 않고, "가장 가까운 listed ancestor의 지금 값"을 찾아 쓰면 돼요.

### 5) nice → weight

kernel의 `sched_prio_to_weight` table을 그대로 써요(Linux v7.0의 `kernel/sched/core.c`). 값 40개는 `docs/data-contracts.md` §7에 옮겨 적었어요. nice 0이 1024, nice 10이 110, nice -5가 3121, nice 19가 15예요. nice가 한 칸 벌어질 때마다 weight가 약 1.25배씩 벌어져요.

감을 잡기 위한 계산을 하나 적을게요. editor thread 하나와 `cc1` 여덟 개가 모두 runnable이라면:

- 모두 nice 0일 때: editor의 몫은 1024 ÷ (1024 × 9) ≈ 11%
- editor가 nice -5, `cc1`들이 nice 10일 때: 3121 ÷ (3121 + 110 × 8) ≈ 78%

daemon은 변환하지 않아요. schedule에는 nice 정수만 적혀요.

### 6) `idle` policy는 Linux의 `SCHED_IDLE`

**simulator에서 가장 크게 바뀌는 곳이에요.**

| | 지금의 strict idle band | freeze된 contract (Linux 방식) |
|---|---|---|
| 다른 class가 runnable일 때 | 전혀 못 돌아요 | weight 3으로 같은 queue에 서요 |
| nice 0 thread 하나와 경쟁하면 | 0% | 3 ÷ (3 + 1024) ≈ 0.3% |
| `normal` thread가 wake하면 | 바로 preempt돼요 | 바로 preempt돼요 (같음) |
| 자기가 wake할 때 | 남을 preempt하지 않아요 | 남을 preempt하지 않아요 (같음) |

달라지는 것은 첫 두 줄이에요. Linux의 `SCHED_IDLE`은 "아주 작은 weight"이지 "남이 있으면 못 도는 class"가 아니에요. 근거는 kernel source예요(v7.0): `kernel/sched/sched.h`의 `WEIGHT_IDLEPRIO`가 3이고, `kernel/sched/fair.c`의 `wakeup_preempt_fair()`에 "Preempt an idle entity in favor of a non-idle entity (and don't preempt in the inverse case)"와 "BATCH and IDLE tasks do not preempt others"가 있어요.

바꾸는 이유는 두 가지예요. 실험 condition 중 하나가 "양보할 수 있는 process를 `SCHED_IDLE`로 둔다"인데, 그 결과가 Linux의 `SCHED_IDLE`에 대한 답이 되려면 simulator가 같은 것을 model해야 해요. 그리고 나중에 simulator를 실제 Linux와 비교할 때 여기서 어긋나면 차이의 원인이 하나 더 생겨요.

`simulator/tests/test_idle_class.py`도 같이 바뀌어야 해요. dataset에서 처음부터 `idle`로 도는 process(file indexer, backup)도 지금과 조금 다르게 돌게 돼요.

그리고 nice와 policy는 서로 따로예요. nice를 바꿔도 policy는 그대로이고, `idle`인 동안 nice는 적혀는 있지만 효과가 없어요. child는 nice와 policy를 둘 다 물려받아요.

### 7) entry 하나를 적용하는 법

- `t_us`에, `set`에 적힌 process의 **적힌 field만** 바뀌어요. 안 적힌 process와 안 적힌 field는 그대로예요.
- **이미 끝난 process를 가리키는 element는 무시해요.** LLM의 답이 늦게 오면 그 사이에 process가 끝날 수 있어서, 정상적으로 생기는 경우예요.
- 같은 `t_us`의 entry는 적힌 순서대로 적용하고, 같은 process를 가리키면 뒤의 것이 이겨요.

### 8) refusal

끝난 process를 가리키는 element 말고는, 고치지 않고 **file 전체를 거부**해요.

- process table에 없는 `pid`
- 아직 시작하지 않은 process
- -20~19 밖의 nice
- `normal`도 `idle`도 아닌 policy
- 틀린 form
- `base_slice_us`나 `context_switch_us`가 없는 file

지금 contract의 원칙 그대로예요. simulator가 조용히 고쳐 주면 LLM의 답이 얼마나 자주 틀렸는지를 셀 수 없게 돼요. 값을 범위 안으로 넣는 일은 daemon이 하고, 그렇게 했다는 기록도 daemon이 남겨요.

## 5. simulator가 지켜야 하는 성질 하나: causality

**어떤 시각까지의 trace는 그 시각까지의 entry에만 달려 있어야 해요.** 100초에 적용될 entry가 50초까지의 trace를 바꾸면 안 돼요.

이게 필요한 이유는 daemon이 같은 file을 여러 번 run하기 때문이에요. daemon은 LLM에게 "지금 돌고 있는 process"를 보여줘야 하는데, 스스로 끝나는 process가 언제 끝나는지는 scheduling의 결과라서 workload file만 봐서는 몰라요. 그래서 이렇게 해요.

1. 지금까지 쓴 schedule로 simulator를 run해요.
2. trace에서 "다음 질문 시각 전에 끝난 process"를 읽어요.
3. 그 process를 뺀 list로 LLM에게 묻고, 답을 schedule에 더해요.
4. 다시 처음부터 run해요.

매번 처음부터 다시 run해도 앞부분이 똑같이 나와야 이 방법이 성립해요. simulator가 따로 할 일은 없어요. 같은 file과 같은 schedule에 같은 trace를 내는 지금의 성질과, 위의 causality만 지켜지면 돼요.

## 6. daemon 쪽에서 바뀐 것 (참고)

- LLM과 rule에게 보여주는 것은 process list예요: process마다 `pid`, parent의 `pid`, name, command line, 그리고 program이 스스로 정한 nice와 policy. focus는 `pid`로 적어요.
- child started mid-run은 list에 없어요. LLM은 `make` 한 줄만 보고 값을 정해요.
- 이미 끝난 process도 list에 없어요(§5).
- list나 focus가 바뀔 때마다 LLM에게 다시 물어요: process가 시작할 때, 끝날 때(사용자가 닫았든 스스로 끝났든), focus가 옮겨갈 때.
- `docs/data-contracts.md` §1의 "daemon은 simulation 전에 일을 다 끝낸다"는 더 이상 맞지 않아요. 그 절은 아직 옛 내용이고 나중에 다시 써요.

## 7. 더 정한 것 셋, 그리고 경민에게 묻는 것 하나

처음에는 아래 셋을 경민이 정할 것으로 남겨 뒀는데, 인지오가 정했어요. schedule은 daemon이 쓰고 trace는 harness가 읽는데 둘 다 인지오의 tree이고, kernel version은 논문이 어떤 machine을 model하는가의 문제라서예요.

### 1) run의 설정: `base_slice_us`와 `context_switch_us`

schedule file의 맨 위에 평평하게 둬요. `context_switch_us`는 지금도 그 자리에 있어서 이름과 자리가 그대로예요. 달라지는 것은 둘이에요: **둘 다 필수**이고(없으면 거부, 기본값으로 채우지 않음), CFS의 `params` 세 값이 없어지고 `base_slice_us` 하나가 생겨요.

| key | 값 | 어디서 온 값인가 |
|---|---|---|
| `base_slice_us` | 700 | Linux v7.0의 `sysctl_sched_base_slice`가 0.70 ms예요. kernel은 여기에 CPU 수에 따른 배수를 곱하는데, CPU가 하나면 배수가 1이에요. |
| `context_switch_us` | 2 | 우리가 잰 값이에요. dataset을 잰 machine(AMD EPYC 7763, kernel 6.17)에서 19번 반복해서 2.41 µs가 나왔어요. 두 process가 pipe로 주고받는 방법으로 2.414 µs, lmbench의 `lat_ctx`로 2.38~2.44 µs였어요. |

`context_switch_us`가 2.41이 아니라 2인 이유는 simulator의 시각이 정수 µs이기 때문이에요. 잰 값을 정수 µs로 반올림했어요. `exp/cfs-weights`의 5 µs는 가정이었고 잰 값의 두 배라서 바꿨어요. 이 값은 switch 자체의 비용만이에요. switch가 cache를 흐트러뜨리는 비용은 model하지 않아요.

cost를 물리는 방식(누가 언제 내는지)은 지금 simulator가 하는 그대로예요.

### 2) trace의 `config_applied` line

entry를 적용할 때 이렇게 한 줄을 써요.

```jsonc
{"event":"config_applied", "t":2450000, "index":0, "ignored":[]}
```

- `t`는 entry가 실제로 적용된 시각, `index`는 `schedule` 안에서 몇 번째 entry인지예요. 지금과 같아요.
- **`ignored`가 새로 생겨요.** 이미 끝난 process를 가리켜서 무시한 element의 `pid`를 적어요. 없으면 빈 list예요. "끝난 process는 무시한다"는 규칙이 trace에서 보여야 test할 수 있고, LLM의 답이 늦어서 끝난 process에 떨어진 횟수를 harness가 세는 데도 써요.
- `algorithm`과 `provenance`는 빠져요. scheduler가 하나뿐이고, simulator는 provenance를 읽지 않아요.
- trace의 첫 줄에는 지금 `context_switch_us`가 실려 있어요. `base_slice_us`도 같이 실어 주세요.

### 3) 따를 kernel: 원본 Linux v7.0

kernel.org의 tag `v7.0`이에요. dataset이 그리는 desktop이 7.0 계열 kernel(Ubuntu 24.04 HWE)을 돌려요. 원본 tag를 고른 이유는 구현할 때 볼 source와 논문이 인용할 source가 하나로 정해지기 때문이에요.

알아 둘 것이 하나 있어요. Ubuntu의 7.0 kernel은 원본과 `fair.c`가 조금 달라요. wake할 때 누구를 고르는가(`pick_eevdf`, `pick_next_entity`, wake-preemption의 pick)를 Ubuntu가 고쳤어요. 이 차이는 나중에 simulator를 실제 Linux와 비교할 때 인지오가 읽고 다뤄요. 지금은 원본 v7.0만 보면 돼요.

### 경민에게 묻는 것

**v7.0의 EEVDF에서 model하지 않는 장치가 있으면 알려 주세요.** v7.0에는 예전 version에 없던 장치가 있어요. 예를 들어 `sched_delayed`(잠드는 task가 아직 eligible하지 않으면 queue에 남겨 두는 것)와 `PREEMPT_SHORT`(slice가 짧은 task가 wake할 때 preempt를 허용하는 것)는 v6.8의 `fair.c`에는 없고 v7.0에는 있어요. 전부 만들 필요는 없어요. model하지 않는 장치는 논문에 limit으로 적으면 되니, 무엇을 넣고 무엇을 뺐는지만 알려 주면 돼요.

## 8. 아직 모르는 것

인지오가 dataset의 process table을 채우면서 확인해요. 결과에 따라 contract가 바뀔 수 있는 곳이라 미리 적어 둬요.

- **한 process 안에서 thread마다 값이 다른 program이 있는지.** 측정 때 thread마다 nice와 policy를 기록해 뒀는데, 그 표를 아직 안 읽었어요. 있다면 "시작 값은 process에 하나"(§4의 3)를 다시 정해요.
- **child started mid-run이 스스로 자기 값을 정하는 경우가 있는지.** 지금 contract는 이런 child가 항상 ancestor를 따른다고 해서, 있다면 담을 곳이 없어요.
- **ancestor가 먼저 끝나고 그 child가 계속 도는 file이 있는지.** contract는 "process는 자신과 자기 child started mid-run이 모두 끝나야 끝난 것"이라고 정했어요. 실제로 그런 file이 있는지는 확인이 필요해요.
