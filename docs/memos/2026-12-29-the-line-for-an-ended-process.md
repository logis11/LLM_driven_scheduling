# trace에 `process_end` line이 생겨요 — listed process가 끝난 시각

> Status: memo · Created 2026-12-29 · Updated 2026-12-30
> 열림 — 경민이 구현할 것 둘: simulator가 `process_end` line을 써요(§2, §3). 같은 시각의 시작과 entry의 순서를 맞춰요(§5). 담당 인경민.
> From 인지오 to 인경민. 규범 문서는 `docs/data-contracts.md`의 §9 "A process's end"와 §5의 rule 5예요. 이 memo는 그 두 곳을 풀어 쓴 거예요. 급하면 TL;DR과 §2, §3만 읽어도 돼요.

## TL;DR

- trace에 event가 하나 늘어요: `{"event":"process_end", "t":…, "pid":…}`. **listed process가 끝날 때마다 simulator가 한 줄** 써요.
- daemon은 trace에서 이 line만 읽어요. `task_end`는 읽지 않아요.
- "끝났다"의 규칙이 하나 늘었어요. **listed process는 자기 아래의 listed process가 하나라도 살아 있으면 끝나지 않아요.** parent가 child를 기다리는 거예요.
- schedule에는 순서 규칙이 한 문장 늘었어요. **entry의 시각에 시작하는 process는 그 entry가 적용될 때 이미 시작해 있어요.**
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

| 경우 | 끝나는 시각 |
|---|---|
| 스스로 끝나는 process | 셋 중 가장 늦은 시각: 자기의 마지막 thread의 끝, 자기가 mid-run에 시작한 마지막 child의 끝, **자기 아래의 마지막 listed process의 끝 (새 규칙)** |
| 사용자가 닫음 (`t_depart`가 있음) | `t_depart` |
| thread가 없고 file의 시작부터 있는 process | 끝나지 않아요. `t_depart`가 있으면 그때 끝나요 |

새 규칙은 한 문장이에요. **listed process는 자기 아래의 listed process가 하나라도 살아 있으면 끝나지 않아요.** parent가 자기가 시작한 것을 기다리는 거예요. design이고, contract에도 design이라고 적었어요.

### 예 1: 직접 친 upgrade와 그 뒤의 module build

`none--package-lists--upgrade-terminal+module-build-terminal--alone`의 process table 중 upgrade 쪽이에요. terminal(2468)과 그 `bash`(2469)는 file의 시작부터 있어요.

| `pid` | `ppid` | process | 시작 | thread |
|---|---|---|---|---|
| 2471 | 2469 | `sudo apt upgrade` | 64.3초 | 없음 |
| 2472 | 2471 | `sudo apt upgrade` | 64.3초 | 없음 |
| 2473 | 2472 | `apt upgrade` | 64.3초 | 있음 |
| 2474 | 2473 | `/usr/bin/dpkg --status-fd 46 --configure --pending` | 88.4초 | 없음 |
| 2475 | 2474 | kernel header의 postinst shell | 88.4초 | 없음 |
| 2476 | 2475 | `run-parts …` | 88.4초 | 없음 |
| 2477 | 2476 | `/bin/sh /usr/lib/dkms/dkms_autoinstaller start …` | 88.4초 | 없음 |
| 2478 | 2477 | `/bin/bash /usr/sbin/dkms autoinstall …` | 88.4초 | 있음 |

`apt`의 thread는 자기 일을 마치면 module build를 깨우고, module build가 다시 깨워 줄 때까지 기다렸다가 끝나요(workload file의 program 끝이 `WAKE`, `WAIT`, `EXIT`예요). 그래서 trace는 이런 순서가 돼요. `t`는 자리만 표시했어요.

```jsonc
{"event":"task_end",    "t":…, "task":"…", "reason":"exit"}   // 2478(dkms)의 마지막 thread
{"event":"process_end", "t":…, "pid":2478}
{"event":"process_end", "t":…, "pid":2477}                    // thread 없는 wrapper: 아래가 다 끝났어요
{"event":"process_end", "t":…, "pid":2476}
{"event":"process_end", "t":…, "pid":2475}
{"event":"process_end", "t":…, "pid":2474}
{"event":"task_end",    "t":…, "task":"…", "reason":"exit"}   // 2473(apt)의 thread: 깨워진 뒤 끝나요
{"event":"process_end", "t":…, "pid":2473}
{"event":"process_end", "t":…, "pid":2472}                    // sudo 둘도 thread 없는 wrapper예요
{"event":"process_end", "t":…, "pid":2471}
```

**지금 dataset에서 새 규칙이 끝을 옮기는 것은 thread 없는 wrapper뿐이에요.** thread가 있고 사용자가 닫지 않는 process 가운데 아래에 listed process를 둔 것은 upgrade의 `apt`와 `unattended-upgrade`뿐이고(dataset의 application과 job을 다 담는 file 21개에서 확인했어요), 둘 다 위처럼 자기 program에서 module build를 기다려요. 그러니 "thread가 있는 parent가 아래보다 먼저 끝나는" 경우는 file에 없어요. 규칙을 thread 있는 process까지 넓혀 적은 것은 안전장치예요. 어느 process든 자기 ancestor가 같은 snapshot에 있다는 것이 규칙에서 바로 나오게 하려는 거예요.

### 예 2: thread가 없는 wrapper

`none--upgrade--alone`(application 없이 unattended upgrade 하나)에서 60초에 셋이 시작해요.

| `pid` | `ppid` | process | thread |
|---|---|---|---|
| 2468 | 1 | `/bin/sh /usr/lib/apt/apt.systemd.daily install` | 없음 |
| 2469 | 2468 | `/bin/sh /usr/lib/apt/apt.systemd.daily lock_is_held install` | 없음 |
| 2470 | 2469 | `/usr/bin/python3 /usr/bin/unattended-upgrade` | 있음 |

같은 규칙이에요. 2470이 끝나는 시각에 2469, 2468이 차례로 끝나요. thread가 없는 process는 자기 thread의 끝이 없으니, 아래가 다 끝난 시각이 곧 끝나는 시각이에요.

### 해당하지 않는 것

- **file의 시작부터 있는 thread 없는 process**는 끝나지 않아요. terminal, 그 shell, file이 일을 주지 않은 session process가 그래요. 아래에 아무것도 없어도 끝난 것이 아니에요. `t_depart`가 있으면 그때 끝나고, 없으면 file 끝까지 가요.
- **file 끝까지 도는 process**는 line이 없어요.

## 4. daemon이 이 line으로 하는 일 (참고)

- **LLM condition 둘**만 loop를 돌아요. daemon이 schedule을 조금 쓰고, simulator가 run하고, daemon이 `process_end`를 읽고 다음 질문을 해요. simulator는 매번 처음부터 run해요. 2026-12-19 memo §5의 causality가 그대로 전제예요.
- **나머지 다섯 condition**(Linux default, whole-app focus rule, CachyOS catalogue, combined rule, ground truth)은 simulator를 **한 번만** run해요. 이 condition들은 한 process의 값이 다른 process가 끝났는지에 달려 있지 않아서, daemon이 schedule을 처음부터 끝까지 한 번에 써요.
- 그래서 이 다섯 condition의 schedule에는 **이미 끝난 process를 가리키는 element가 보통의 경우로 들어 있어요.** contract대로 무시하고 `config_applied`의 `ignored`에 적어 주면 돼요. 바뀌는 것은 없고, 그런 element가 전보다 흔해진다는 것만 알아 두면 돼요.

## 5. 같은 시각에 시작하는 process와 entry의 순서

schedule contract(§7)의 Order 규칙에 문장 하나를 더했어요. **entry의 `t_us`에 시작하는 process는, 그 entry가 적용될 때 이미 시작해 있어요.** 순서는 이래요.

1. 그 시각에 시작하는 process들이 시작 값을 받아요. 자기 record의 값, 없으면 parent의 그 순간 값이에요(§7의 Start).
2. 그다음에 그 시각의 entry가 적용돼요.

rule condition들은 process가 시작하는 바로 그 시각에 값을 써요(`docs/daemon/combined-rule.md` §1: rule의 값은 query point에 지연 없이 효력을 가져요). 그래서 5초에 시작하는 process를 5초의 entry가 이름하는 일이 늘 있어요. 이 element는 "아직 시작하지 않은 process"로 거부하면 안 돼요.

daemon은 이 순서를 전제로 "바뀌는 field만" 적어요. 예를 들어 parent가 이미 `idle`이면 5초에 시작하는 child는 `idle`을 물려받고, 5초의 entry에는 그 child가 안 나와요. 순서가 반대면 값이 달라지니 꼭 맞춰 주세요.

## 6. 안 바뀌는 것

- schedule의 form과 refusal 규칙.
- process table.
- trace의 기존 line 전부. `config_applied`도 2026-12-19에 정한 그대로예요.
- schedule의 entry는 provenance를 갖지 않아요. 2026-12-19에 "14.10에서 정한다"고 남겨 둔 것인데, 안 갖는 것으로 정했어요. simulator는 원래 읽지 않던 field예요.

## 7. 경민에게 부탁하는 것

- `process_end` line을 §2와 §3대로 써 주세요.
- 같은 시각의 시작과 entry를 §5의 순서로 적용해 주세요.
- 구현하다가 §3의 규칙으로 판정하기 어색한 경우가 나오면 알려 주세요.
