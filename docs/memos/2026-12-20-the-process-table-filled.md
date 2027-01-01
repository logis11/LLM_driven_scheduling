# workload file의 process table이 채워졌어요 — listed process의 정의가 넓어졌어요

> Status: memo · Created 2026-12-20 · Updated 2027-01-01
> 열림 — 경민이 알려 줄 것 하나: simulator가 process table의 이 form을 읽게 되면 알려 줘요(TL;DR). 담당 인경민.
> From 인지오 to 인경민. 규범 문서는 `docs/data-contracts.md` §4 "The process table"과 §14의 2026-12-20 항목이에요. 이 memo는 2026-12-19 memo(`memos/2026-12-19-the-pivots-contracts.md`)에서 바뀐 것만 적어요.

## TL;DR

- 2026-12-19에 freeze한 process table을 sub-task 14.7이 실제 값으로 채웠어요. 이제 workload file마다 `processes`가 있고, 모든 thread의 `arrive`가 `process`에 정수 `pid`를 적어요.
- **listed process의 정의가 넓어졌어요.** 원래 정의는 "application의 process, job의 첫 process, 그리고 둘 다의 root까지의 ancestor"였어요. 여기에 **아무것도 열지 않은 desktop session의 process 103개**가 더해졌어요. session process는 desktop record의 `pid`를 그대로 쓰고, file 시작부터 있어요.
- `declared_class`는 모든 task record와 spawn-table entry에서 빠졌어요. process의 nice와 policy는 process table에만 있어요.
- thread가 하나도 없는 listed process가 많아요. session process 대부분, shell, terminal, mechanism의 ancestor가 그래요. simulator는 이들을 parent로서, 그리고 child가 물려받을 값의 출처로서 들고 있어야 해요(§7 **Start**).
- 경민에게 묻는 것은 없어요. simulator가 이 form을 읽게 되면 알려 주세요.

## 1. 무엇이 바뀌었나

| 무엇 | 전 | 지금 |
|---|---|---|
| `processes` | replay되는 application이 있는 file에만 있었고, `{id, name, declared_class, …}` | 모든 file에 있어요. `{pid, ppid, name, cmdline, nice?, policy?, t_arrive, t_depart?}`, `pid` 순 |
| thread의 `process` | 문자열 id, replay되는 thread에만 | 정수 `pid`, 모든 `arrive`에 |
| `declared_class` | 모든 task와 spawn-table entry에 | 없어요 |
| `focus` | `task` 또는 `process` | `pid` |
| `ground_truth` | segment마다 mode와 attributes | job마다 `{pid, entry, label}` — simulator는 읽지 않아요 |
| `meta` | | `duration_us`가 더해졌어요 |

## 2. simulator가 알아야 할 것

- **nice와 policy는 parent와 다른 곳에만 적혀요.** 적히지 않은 process는 parent의 값으로 시작해요(§7 **Start**). 예를 들어 Tracker의 miner에는 `nice: 19, policy: idle`이 적혀 있고, 그 밑의 process들은 이를 물려받아요. Déjà Dup의 `deja-dup --backup --auto`에는 `policy: idle`만 적혀 있어요.
- **child started mid-run의 thread는 가장 가까운 listed ancestor의 `pid`를 적어요.** 예를 들어 Déjà Dup의 `gpg`와 `duplicity` thread는 `deja-dup`의 `pid`를 적어요. spawn-table entry(`make`가 낳는 compiler)에는 `process`가 없어요. spawn하는 task의 process를 따라가요.
- **operation이 띄우는 process는 그 operation의 시작 시각에 `t_arrive`를 가져요.** 예를 들어 Kdenlive의 preview render가 그래요. 그 thread의 `arrive`도 같은 시각으로 옮겼어요. 그 전에 그 thread에 오는 wake는 없어요(compiler가 확인해요).
- **process 수.** file마다 session의 103개에 application과 job의 process가 더해져요. 예를 들어 `c2-p1a`는 121개, `c1-idle`은 103개예요.
- **core set은 39개 file이에요.** game과 Steam이 든 file, `c6-spoof`, `c5-t4`, `c5-t5`, `c6-alias`가 빠졌어요. sensitivity variant, generated layer, tuning set도 없어졌어요. RQ0 run들이 가리키는 dataset은 tag `dataset-before-14.7`에서 다시 build할 수 있어요.

## 3. 지금 깨지는 것

지금의 `simulator/src/sim.cpp`는 `declared_class`와 문자열 `process`를 읽어요. 그래서 새 file을 읽지 못해요. EEVDF를 이 form에 맞춰 짓는 일은 경민 쪽이에요. daemon(인지오의 14.10)과 harness(14.11)도 아직 옛 form을 읽어요.
