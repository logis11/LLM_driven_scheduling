# file의 끝은 `duration_us`예요 — 그리고 harness가 새로 바뀌었어요

> Status: memo · Created 2026-12-31 · Updated 2026-12-31
> 열림 — 경민이 구현할 것 하나: simulator가 file의 끝을 `duration_us`로 잡아요(§1). 이미 알린 것 셋의 현황도 같이 적었어요(§2). 담당 인경민.
> From 인지오 to 인경민. 규범 문서는 `docs/data-contracts.md`의 §4 "The file's end", §7 "The file's end", §9의 표, 그리고 `docs/harness/metrics.md`예요. 급하면 TL;DR과 §1만 읽어도 돼요.

## TL;DR

- **file의 끝은 `meta.duration_us`예요.** run file에 `duration_us`가 들어가요. simulator는 `[0, duration_us]`를 run으로 보고, 그 시각이나 그 뒤의 schedule entry만 무시해요.
- 지금 `main`의 `sim.cpp`는 "file에 고정된 가장 큰 시각"을 끝으로 잡아요. application이 없는 file에서는 그게 job이 시작하는 60초예요. LLM의 답은 그 뒤에 오니까 전부 무시돼요.
- harness를 새 방향으로 다시 썼어요(인지오의 sub-task 14.11). 옛 장치는 tag `harness-before-14.11`에 있어요.
- harness는 지금 **mock simulator**에 대고 검증돼 있어요. mock이 contract를 어떻게 읽었는지 §3에 적었어요. EEVDF simulator가 다르게 읽는 곳이 있으면 알려 주세요.
- dataset의 file 432개가 바뀌었어요(§4). manifest를 다시 만들었어요.
- 2026-12-31에 인지오가 정했어요.

## 1. file의 끝

**무엇이 바뀌나.** `docs/data-contracts.md` §4의 run file이 `duration_us`를 가져요. workload file의 `meta.duration_us` 그대로예요.

```jsonc
{ "workload_id": "…", "duration_us": 1454000000, "processes": [ … ], "events": [ … ] }
```

**simulator가 할 것.**

- run은 `[0, duration_us]`예요. 그 뒤로는 아무 line도 쓰지 않아요.
- schedule의 entry 중 `t_us`가 `duration_us`이거나 그 뒤인 것은 무시하고 line도 쓰지 않아요. 그 앞의 entry는 하나도 무시하지 않아요.
- `depart`가 있는 task는 지금처럼 자기 `depart`에 떠나요.

**왜.** 지금 `sim.cpp`는 끝을 arrival, depart, wake 중 가장 늦은 시각으로 잡아요(`simulator/src/sim.cpp:620`, `:687`). 옛 dataset에서는 끝까지 떠 있다가 닫히는 application이 항상 있어서 그 값이 file의 길이와 같았어요. 새 dataset에서 application이 앞에 없는 file은 달라요. job이 60초에 시작하고 그 뒤로 고정된 시각이 하나도 없어요.

- `none--train-terminal--alone`: 길이 1,454초, 가장 늦은 고정 시각 60초.
- 그 file에서 `:771`의 "끝 이후의 entry는 무시"가 LLM의 답을 전부 버려요. 답은 질문 뒤 2~9초에 도착하니까요.

daemon은 이미 `meta.duration_us`를 끝으로 써요. harness도 같은 값을 써요. 셋이 같은 숫자 하나를 읽는 거예요.

## 2. 이미 알린 것의 현황

새로 정한 게 아니에요. `main`의 `sim.cpp`가 아직 안 따르는, 이미 frozen인 contract예요. EEVDF와 같이 들어오면 돼요.

| Contract | `main`의 `sim.cpp` |
|---|---|
| process table: 정수 `pid`, `ppid`, `nice`, `policy` (§4, 2026-12-19) | 문자열 `id`만 읽어요 (`:1455-1457`) |
| nice value의 schedule: `base_slice_us`, `context_switch_us`, `set: [{pid, nice, policy}]` (§7, 2026-12-19) | 옛 `config`·`weights`를 읽어요 (`:1545-1562`) |
| `process_end` line, 새 `config_applied` (`index`, `ignored`) (§9, 2026-12-29) | 쓰지 않아요 (`:906`) |
| trace의 첫 line에 `base_slice_us`, `context_switch_us` (§7 "The record") | `context_switch_us`만 있어요 (`:737-738`) |

harness의 trace reader는 첫 line의 두 field가 없으면 trace를 거절해요.

## 3. mock simulator가 contract를 읽은 방식

harness의 test는 `harness/tools/tests/mocks/`의 mock simulator에 대고 돌아요. scheduling은 EEVDF가 아니에요. nice의 weight 표로 CPU를 나누는 단순한 가중 분배예요. mock의 값은 어디에도 결과로 쓰지 않아요.

mock을 쓰면서 contract의 문장이 두 가지로 읽히는 곳이 있었어요. mock은 아래처럼 읽었어요. simulator가 다르게 읽으면 14.13의 end check에서 어긋나니까, 다르면 알려 주세요. 그러면 contract의 문장을 고칠게요.

- **`t_depart`가 `duration_us`와 같은 process.** 지은 file의 application이 전부 그래요. §9는 "사용자가 닫으면 `t_depart`에 line"이라고도, "file의 끝까지 가는 process는 line이 없다"고도 해요. mock은 `duration_us`에 line을 써요. daemon은 끝이나 그 뒤의 시각을 읽지 않아요.
- **같은 시각 안의 순서.** 시작, depart, run의 끝, wake, `process_end`가 먼저이고, 그다음 entry, 그다음 lane이에요. 그래서 entry의 시각에 시작하는 process는 entry 전의 parent 값을 물려받고, 그 시각에 끝난 process는 `ignored`에 들어가요. `config_applied`는 그 시각의 다른 line들 뒤에 와요.
- **끝에서 아직 돌고 있는 thread.** `run_start`만 있고 `run_end`가 없어요. harness는 그걸 받아들여요.
- **thread도 없고 아래에 아무것도 없이 file 중간에 시작한 process.** 그 끝을 가져오는 `task_end`가 없어서 line이 없어요.
- **다른 file의 `workload_id`를 가진 schedule.** 거절해요. §7의 Refusal에는 없는 경우예요.
- **`idle`과 `normal`.** holder를 `idle`로 바꾸거나 기다리는 thread를 `normal`로 바꾸는 entry도 wake처럼 다뤄요.

## 4. dataset에서 바뀐 것

- **file 432개의 process table.** editor의 내장 terminal에 친 upgrade와 그 뒤의 module build가 있는 file이에요. 둘 사이의 process 넷(`dpkg`, `linux-headers-7`, `run-parts`, `dkms_autoinstal`)이 editor의 닫는 시각을 `t_depart`로 갖고 있었어요. "아래의 listed process가 끝나기 전에는 끝나지 않는다"는 규칙 때문에 upgrade의 `apt`가 항상 file의 끝에서 끝났어요. 이제 그 넷은 `t_depart`가 없어요. terminal application에 친 같은 job은 원래 그랬어요. manifest를 다시 만들었고, 그 432개의 hash만 바뀌었어요.
- **`dataset/build.index.json`이 생겼어요.** file마다 situation, level, shape, 앞에 있는 application, job과 그 task를 적은 index예요. file을 만드는 규칙에서 그대로 써요(`make -C dataset index`). workload file은 이것 때문에 바뀌지 않아요.

## 5. harness에서 없어진 것, 남은 것

- **없어진 것.** grader, driver table reader, evaluator, configuration search, tuning, re-run, RQ0 gate의 spec과 결과(`harness/experiments/`), scoring·guards·records·aggregates의 spec과 schema. tag `harness-before-14.11`에서 볼 수 있어요.
- **`harness/tools/weight_run.py`, `weight_oracle.py`도 지웠어요.** `exp/cfs-weights`에서 온 경민의 도구예요. 14.10이 바꾼 daemon의 옛 함수를 불러서 `--help`도 실패하는 상태였어요. 필요하면 같은 tag에 있어요.
- **`bench/perf_eval.py`는 손대지 않았어요.** 같은 이유로 지금 돌지 않아요.
- **`harness/boot-defaults/`는 그대로 뒀어요.** `simulator/tests/`와 `simulator/tools/replay_fixtures.py`가 읽어서예요. simulator가 새 schedule로 넘어가면 같이 치우면 돼요.
- **`harness/tools/tests/fixtures/`의 `fix-object`, `fix-tree`도 그대로 뒀어요.** `make -C simulator/src check`의 `test_spawn_children.py`가 그 경로에서 읽어서예요. 같은 folder의 `mock-*` hand fixture는 지웠어요. `simulator/tools/replay_fixtures.py`가 돌리던 것들이고, tag에 있어요.

## 6. harness가 trace에서 읽는 것

measure의 정의는 `docs/harness/metrics.md` §4이고, §12에 trace에 기대는 가정 여섯을 적었어요. 줄여서:

| Measure | 읽는 line |
|---|---|
| keystroke에 응답하는 시간 | input을 처리하는 thread의 `ready(cause=wake)`와 그 뒤의 `run_start` |
| late cycle (video frame, audio cycle) | cycle thread의 `ready(cause=wake)`와 `run_end(reason=block, blocked_on=wait)` |
| job이 끝나는 시간 | job의 첫 process의 `process_end` |
| 끝난 process에 떨어진 값의 수 | `config_applied`의 `ignored` |

`ready(cause=wake)` line이 program의 WAIT 순서대로 오고, 같은 channel의 wake가 깊이를 갖고 쌓인다는 데 기대요. 지금 `sim.cpp`가 지키는 그대로예요.
