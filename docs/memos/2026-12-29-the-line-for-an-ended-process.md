# trace에 `process_end` line이 생겨요 — listed process가 끝난 시각

> Status: memo · Created 2026-12-29 · Updated 2026-12-29
> 열림 — 경민이 구현할 것 하나(§2, §3): simulator가 `process_end` line을 써요. 담당 인경민.
> From 인지오 to 인경민. 규범 문서는 `docs/data-contracts.md`의 §9 "A process's end"와 §5의 rule 5예요. 이 memo는 그 두 곳을 풀어 쓴 거예요. 급하면 TL;DR과 §2, §3만 읽어도 돼요.

## TL;DR

- trace에 event가 하나 늘어요: `{"event":"process_end", "t":…, "pid":…}`. **listed process가 끝날 때마다 simulator가 한 줄** 써요.
- daemon은 trace에서 이 line만 읽어요. `task_end`는 읽지 않아요.
- "끝났다"의 규칙이 하나 늘었어요. **thread가 없는 wrapper process는 자기 아래의 listed process가 다 끝났을 때 끝나요.**
- schedule의 form, process table, trace의 기존 line은 하나도 안 바뀌어요.
- 2026-12-29에 인지오가 정했어요(daemon의 sub-task 14.10). EEVDF를 만드는 중이니 같이 넣어 주면 돼요.

## 1. 왜 필요한가

daemon은 LLM에게 "지금 돌고 있는 process"를 보여줘야 해요. 그러려면 스스로 끝나는 process가 언제 끝났는지 알아야 하고, 그건 scheduling의 결과라서 trace에서 읽어요. 2026-12-19 memo의 §5에서 말한 "묻고, run하고, 읽고, 다시 묻는" loop예요.

그런데 지금 contract로는 daemon이 그걸 읽을 방법이 없었어요.

- 끝남의 정의는 **process 단위**예요. `docs/data-contracts.md` §5의 rule 5: listed process는 마지막 thread와 마지막 child started mid-run이 끝났을 때 끝나요.
- trace는 **task 단위**로만 적어요. `{"event":"task_end", "task":"build.j1.sh", …}`의 `task`는 thread나 child의 문자열 id이고, `pid`는 없어요.
- daemon은 **thread를 보지 않아요.** §4에 freeze한 대로 daemon이 workload file에서 읽는 것은 process table과 focus 구간뿐이에요.

두 가지 길이 있었어요. daemon이 workload file에서 thread의 소속을 읽어서 `task_end`로부터 직접 계산하는 길과, simulator가 process 단위로 한 줄 써 주는 길이에요. 뒤쪽으로 정했어요. simulator는 값을 물려주려고 process table과 thread의 `process`를 이미 쥐고 있고, "끝났다"를 daemon과 simulator 두 곳에서 따로 구현하면 둘이 조용히 어긋날 수 있어서예요. trace에 `ready` event를 따로 둔 것과 같은 이유예요.

## 2. line의 form

```jsonc
{"event":"process_end", "t":93412700, "pid":3100}
```

- **`t`** — 그 process가 끝난 시각(µs).
- **`pid`** — process table의 `pid`.
- 끝난 이유는 적지 않아요. 사용자가 닫았든 스스로 끝났든 한 줄이에요.
- **file 끝까지 살아 있는 process는 line이 없어요.**
- trace의 다른 line처럼 `t` 순서로 서요. 그 process를 끝나게 한 `task_end` **뒤에** 와요.
- 여러 process가 같은 시각에 끝나면 **child의 line이 parent의 line보다 먼저** 와요.

## 3. 언제 "끝났다"인가

세 경우예요. 앞의 둘은 이미 있던 규칙이고, 셋째가 새 규칙이에요.

| 경우 | 끝나는 시각 |
|---|---|
| thread가 있는 process가 스스로 끝남 | 마지막 thread의 끝과, 그 process가 mid-run에 시작한 마지막 child의 끝 중 늦은 쪽 |
| 사용자가 닫음 (`t_depart`가 있음) | `t_depart` |
| thread도 `t_depart`도 없고, file의 시작보다 늦게 시작한 process | 그 아래의 listed process가 모두 끝난 시각 **(새 규칙)** |

### 새 규칙이 가리키는 것

job을 시작하는 mechanism의 wrapper예요. `none--upgrade--alone`(application 없이 unattended upgrade 하나)의 process table에서 60초에 셋이 시작해요.

| `pid` | `ppid` | process | thread |
|---|---|---|---|
| 2468 | 1 | `/bin/sh /usr/lib/apt/apt.systemd.daily install` | 없음 |
| 2469 | 2468 | `/bin/sh /usr/lib/apt/apt.systemd.daily lock_is_held install` | 없음 |
| 2470 | 2469 | `/usr/bin/python3 /usr/bin/unattended-upgrade` | 있음 |

2470이 일을 다 하고 끝나면 trace는 이렇게 돼요.

```jsonc
{"event":"task_end",    "t":93412700, "task":"…", "reason":"exit"}   // 2470의 마지막 thread
{"event":"process_end", "t":93412700, "pid":2470}
{"event":"process_end", "t":93412700, "pid":2469}                    // 아래가 다 끝났어요
{"event":"process_end", "t":93412700, "pid":2468}
```

이 규칙이 없으면 2468과 2469는 upgrade가 끝난 뒤에도 file 끝까지 "돌고 있는 process"로 남아요. LLM이 upgrade가 아직 도는 것으로 읽게 돼요. 실제 machine에서는 이 shell들이 child를 기다렸다가 바로 끝나요.

이건 design이에요. contract에도 design이라고 적었어요.

### 해당하지 않는 것

- **file의 시작부터 있는 thread 없는 process**는 끝나지 않아요. terminal, 그 shell, file이 일을 주지 않은 session process가 그래요. `t_depart`가 있으면 그때 끝나고, 없으면 file 끝까지 가요.
- 지금 dataset에서 "thread가 없고 file 중간에 시작하는" process는 job의 wrapper뿐이에요. application, terminal, shell, editor의 built-in terminal은 모두 file의 시작부터 열려 있어요(`docs/data-contracts.md` §4의 "A job"과 14.9 spec). build해서 읽어 본 situation 열하나에서는 그랬고, wrapper가 있는 것은 `none--upgrade--alone` 하나였어요. 5,618개 전체는 dataset 쪽 check로 file마다 확인할 거예요.

## 4. daemon이 이 line으로 하는 일 (참고)

- **LLM condition 둘**만 loop를 돌아요. daemon이 schedule을 조금 쓰고, simulator가 run하고, daemon이 `process_end`를 읽고 다음 질문을 해요. simulator는 매번 처음부터 run해요. 2026-12-19 memo §5의 causality가 그대로 전제예요.
- **나머지 다섯 condition**(Linux default, whole-app focus rule, CachyOS catalogue, combined rule, ground truth)은 simulator를 **한 번만** run해요. 이 condition들은 한 process의 값이 다른 process가 끝났는지에 달려 있지 않아서, daemon이 schedule을 처음부터 끝까지 한 번에 써요.
- 그래서 이 다섯 condition의 schedule에는 **이미 끝난 process를 가리키는 element가 보통의 경우로 들어 있어요.** contract대로 무시하고 `config_applied`의 `ignored`에 적어 주면 돼요. 바뀌는 것은 없고, 그런 element가 전보다 흔해진다는 것만 알아 두면 돼요.

## 5. 안 바뀌는 것

- schedule의 form과 refusal 규칙.
- process table.
- trace의 기존 line 전부. `config_applied`도 2026-12-19에 정한 그대로예요.
- schedule의 entry는 provenance를 갖지 않아요. 2026-12-19에 "14.10에서 정한다"고 남겨 둔 것인데, 안 갖는 것으로 정했어요. simulator는 원래 읽지 않던 field예요.

## 6. 경민에게 부탁하는 것

- `process_end` line을 §2와 §3대로 써 주세요.
- 구현하다가 §3의 규칙으로 판정하기 어색한 경우가 나오면 알려 주세요. 예를 들어 thread가 있는 process가 끝났는데 그 아래에 listed process가 아직 살아 있는 경우예요. 지금 dataset에는 없다고 보고 있고, dataset 쪽 check로 확인할 거예요.
