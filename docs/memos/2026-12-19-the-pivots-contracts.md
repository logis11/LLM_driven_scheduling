# research pivot의 contract 셋이 freeze됐어요 — process table, process list, schedule

> Status: memo · Created 2026-12-19 · Updated 2026-12-19
> 열림 — 경민이 정할 것 셋(§4). 담당 인경민.
> From 인지오 to 인경민. 규범 문서는 `docs/data-contracts.md`의 §4 "The process table", §5, §7이에요. 결정 스무 개는 `_dev/docs/spec/jioh/task-14.2-the-contracts.md`에 있어요. 급하면 TL;DR과 §2만 읽어도 돼요.

## TL;DR

- research pivot(Phase 14)의 contract 셋을 2026-12-19에 freeze했어요: workload file의 **process table**, LLM과 rule에게 보여주는 **process list**, daemon이 simulator에게 건네는 **schedule**.
- LLM은 이제 process마다 nice 값을 줘요. schedule은 "`t_us`에 이 process들을 이 값으로"라는 entry의 목록이에요.
- simulator는 Linux kernel이 하는 대로 그 값을 적용해요: nice를 weight로 바꾸고, child에게 물려주고, `SCHED_IDLE`을 Linux 방식으로 다뤄요.
- 구두로 합의한 대로(2026-12-19) simulator가 model하는 machine은 grouping이 없는 Linux예요. autogroup이 꺼져 있고 cgroup으로 CPU를 나누지 않아요.
- 지금의 strict idle band는 Linux의 `SCHED_IDLE`(weight 3)로 바뀌어요.
- 경민이 정할 것은 셋이에요: schedule에서 EEVDF parameter가 들어갈 key, trace에서 entry를 적용했을 때 쓰는 line, 따를 kernel version.

## 1. schedule이 어떻게 바뀌었나

| | 지금 (`exp/cfs-weights` merge 직후) | freeze된 contract |
|---|---|---|
| 값의 주인 | process name | process의 `pid` — workload file에 적힌 정수 |
| 값 | weight 1~10000 (cgroup의 scale) | nice 정수 -20~19, 또는 policy `normal` / `idle` |
| entry 하나에 담긴 것 | config 전체 (`algorithm`, `params`, `weights`) | `t_us`와 `set` — 바꿀 process만 |
| 처음 값을 주는 entry | 있음 (boot default) | 없음 |

```jsonc
{ "workload_id": "…", "condition": "…",
  /* EEVDF parameter와 context-switch cost가 들어갈 자리 — key는 경민이 정해요 (§4) */
  "schedule": [
    { "t_us": 2450000, "set": [ { "pid": 3100, "nice": 10 }, { "pid": 2000, "nice": -5 } ] },
    { "t_us": 61300000, "set": [ { "pid": 3100, "policy": "idle" } ] }
  ] }
```

## 2. simulator가 하는 일

1. **grouping이 없는 Linux.** 모든 thread가 자기 weight로 직접 경쟁해요. Linux default condition은 이 machine에서 아무 값도 바꾸지 않은 것이에요.
2. **값은 process의 것.** process마다 nice와 policy가 하나씩 있고, 그 process의 모든 thread가 그 값을 가져요. workload file의 thread는 `process`로 자기 process의 `pid`를 가리켜요.
3. **nice → weight.** kernel의 `sched_prio_to_weight` table을 그대로 써요(Linux v7.0의 `kernel/sched/core.c`; 값 40개는 `docs/data-contracts.md` §7에 있어요). daemon은 변환하지 않아요.
4. **`idle` policy는 Linux의 `SCHED_IDLE`.** weight 3으로 다른 thread와 같은 queue에 서요. `normal` thread가 wake하면 바로 preempt되고, 자기가 wake할 때는 남을 preempt하지 않아요. **지금의 strict idle band(다른 class가 runnable이면 전혀 못 도는 것)는 이걸로 바뀌어요.** `simulator/tests/test_idle_class.py`도 같이 바뀌어야 해요.
5. **시작 값.** process는 process table에 적힌 자기 `nice`와 `policy`로 시작해요. 적혀 있지 않은 field는 그 순간 parent의 값을 물려받아요. root는 적힌 값이 없으면 nice 0, `normal`이에요.
6. **thread가 없는 process.** shell이나 terminal 같은 ancestor는 thread가 없어도 process table에 있어요. child가 물려받을 값을 위해 simulator가 들고 있어야 해요.
7. **child started mid-run.** spawn table의 child처럼 시작 시각이 scheduling의 결과인 process는 `pid`가 없고, schedule이 가리키지도 않아요. 시작할 때도 그 뒤에도 항상 process table에 있는 가장 가까운 ancestor의 값을 따라요. ancestor의 값이 바뀌면 이미 돌고 있는 child도 같이 바뀌어요. Linux가 저절로 하는 일은 아니고 우리 design이에요.
8. **entry 하나.** `t_us`에, `set`에 적힌 process의 적힌 field만 바뀌어요. 안 적힌 process와 안 적힌 field는 그대로예요. nice를 바꿔도 policy는 그대로이고, `idle`인 동안 nice는 효과가 없어요. 이미 끝난 process를 가리키는 element는 무시해요. 같은 `t_us`의 entry는 적힌 순서대로 적용하고, 겹치면 뒤의 것이 이겨요.
9. **refusal.** 끝난 process를 가리키는 element 말고는 고치지 않고 file 전체를 거부해요: process table에 없는 `pid`, 아직 시작하지 않은 process, -20~19 밖의 nice, `normal`/`idle`이 아닌 policy, 틀린 form.
10. **causality.** 어떤 시각까지의 trace는 그 시각까지의 entry에만 달려 있어야 해요. daemon이 스스로 끝난 process를 알아내려고 같은 file을 여러 번 run하기 때문이에요(§5). simulator가 따로 할 일은 없고, 이 성질만 지켜지면 돼요.

## 3. 아직 모르는 것

dataset의 process table을 채우면서(인지오의 sub-task 14.5) 확인해요. 결과에 따라 contract가 바뀔 수 있는 곳이에요.

- 한 process 안에서 thread마다 값이 다른 program이 있는지. 있으면 "시작 값은 process에 하나"를 다시 정해요.
- child started mid-run이 스스로 자기 값을 정하는 경우가 있는지.
- ancestor가 먼저 끝나고 그 child가 계속 도는 file이 있는지.

## 4. 경민이 정할 것

- schedule에서 EEVDF parameter와 context-switch cost가 들어갈 key와 값.
- simulator의 trace에서, schedule의 entry를 적용했을 때 쓰는 line의 form.
- 따를 kernel version. 인지오가 읽은 것은 v7.0이에요(dataset이 그리는 desktop의 kernel). v6.8도 같이 읽었고, 위의 table과 weight 3은 두 version에서 같아요.

## 5. daemon 쪽에서 바뀐 것 (참고)

- LLM과 rule에게 보여주는 것은 process list예요: process마다 `pid`, parent의 `pid`, name, command line, 그리고 program이 스스로 정한 nice와 policy. focus는 `pid`로 적어요.
- 이미 끝난 process는 list에 없어요. 스스로 끝난 process를 알려면 simulator의 trace가 필요해서, daemon과 simulator는 "묻고, run하고, 읽고, 다시 묻는" 순서로 번갈아 돌아요. `docs/data-contracts.md` §1의 "daemon은 simulation 전에 일을 다 끝낸다"는 더 이상 맞지 않아요.
- list나 focus가 바뀔 때마다 LLM에게 다시 물어요.
