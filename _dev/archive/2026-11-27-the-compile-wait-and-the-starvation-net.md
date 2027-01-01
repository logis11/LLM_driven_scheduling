# compile의 15초 wait와 starvation net — 경민님의 답

> Status: memo · Created 2026-11-27 · Updated 2026-11-27
> 닫힘 — 2026-11-27에 인경민이 답했어요: starvation net 없이 두 번째 RQ0 gate run을 진행해요. 기록은 `harness/CHANGELOG.md`의 2026-11-27 항목(두 번째 RQ0 gate run의 cost response)이에요.
> From 인지오 to 인경민.

## TL;DR

- 두 번째 RQ0 gate run 전의 smoke에서, 판정 파일의 run이 15초에서 30초 사이로 기다린 wait가 66개 나왔어요. 30초를 넘은 것은 판정에 쓰는 run에 하나도 없어요.
- 새로운 것은 `c1-compile` 하나예요. compile row의 LOTTERY configuration에서 build의 process가 15.5–16.9초 기다렸어요.
- 2026-11-27에 인경민에게 이 목록을 보이고 executor에 starvation net이 필요한지 물었어요. 답은 필요 없다예요. gate run은 그대로 진행해요.

## 물은 것

- 두 번째 RQ0 gate spec은 판정 파일의 run에서 wait가 15초를 넘으면 starvation net 질문을 인경민과 다시 열어요(`harness/experiments/rq0-second-gate.yaml`, `reopen_us: 15000000`). 30초를 넘으면 guard `starvation_floor`의 실패예요.
- smoke는 두 부분이에요. gate의 run list를 seed 2개로 돌린 1,026 run, 그리고 calibrated table의 default configuration 12개를 각각 판정 파일 19개에 파일 내내 건 228 run이에요.
- 물은 것: 아래 wait 때문에 executor에 starvation net(ready task가 일정 시간 넘게 기다리지 않게 보장하는 장치)이 필요한가.

## wait 목록

모두 `ready_done`이에요 — ready 상태로 기다리다 실행된 wait, guard가 읽는 것과 같은 종류예요.

| 파일 | run | task | 그동안의 configuration | 개수 | 초 |
|---|---|---|---|---|---|
| `c1-compile` | `oracle`, `random` seed 1·2 | `build.j2770.rm` | `lottery-s100000-w0.9-cnone` | 3 | 15.6 |
| `c1-compile` | `oracle`, `random` seed 1·2 | `build.j2777.cc1` | `lottery-s100000-w0.9-cnone` | 3 | 15.5 |
| `c1-compile` | configuration을 파일 내내 건 run | `build.j2770.rm` | `lottery-s100000-w0.9-cnone` | 1 | 15.6 |
| `c1-compile` | configuration을 파일 내내 건 run | `build.j2777.cc1` | `lottery-s100000-w0.9-cnone` | 1 | 15.5 |
| `c1-compile` | configuration을 파일 내내 건 run | `build.j2445.as` | `lottery-s50000-w0.9-cnone` | 1 | 16.9 |
| `c1-ml-train`, `c7-ml-train` | `fixed`, boot default `ostep-slice-100000us` | `editor`, `hog` | `mlfq-s100000-b100000-q3-x2-cnone` | 12 | 18.5–28.3 |
| `c1-transcode`, `c7-transcode` | `fixed`, boot default `ostep-slice-100000us` | `video-editor`, `batch` | `mlfq-s100000-b100000-q3-x2-cnone` | 45 | 15.0–26.6 |

- 위 다섯 줄이 새로운 것이에요. `lottery-s100000-w0.9-cnone`은 compile의 두 row가 함께 tune된 configuration이에요: LOTTERY, slice 100 ms, batch share 0.9, cap 없음.
- 아래 두 줄 57개는 boot default 감도 line의 100 ms slice point예요. 판정에 쓰지 않는 run이고, 2026-11-15에 그 point 자체의 성질로 정했어요(`docs/memos/2026-11-15-integration-gate-and-cold-smoke.md`). gate spec도 이 point를 15초 조건에서 빼요.
- wait 하나하나의 시작과 끝은 `_dev/research/jioh/task-12.6-the-pre-run-smoke-and-the-cost-response/`의 `smoke-reading.json`과 `coverage/coverage.json`에 있어요.

## 답과 그 근거

인경민의 답: **net 없이 진행**. 함께 본 근거예요.

- guard의 30초는 sched_ext watchdog이 허용하는 최대값이자 default예요(`harness/guards/guard-spec.yaml`, `starvation_floor`). 이 configuration의 최대 wait는 판정에 쓰는 run에서 15.6초, compile tuning 파일 10개에서 18.3초예요(`docs/daemon/calibrated-table-pair-review.md`, 2026-11-26 section의 finding 10).
- 기다린 것은 build 자신의 process예요. `c1-compile`은 build의 turnaround를 score로 읽어서, 이 wait의 비용은 결과에 드러나요.
- gate run에서 판정에 쓰는 run이 30초를 넘으면, 그 configuration을 pick에서 빼고 table을 다시 읽는 규칙이 있어요(`harness/CHANGELOG.md`, 2026-11-26).
- net은 simulator를 바꾸고, 그러면 tuning run부터 다시 해야 해요.
- 반대 근거로 본 것: 배포된 sched_ext scheduler 중 rusty는 10초, bpfland는 5초를 써요(같은 guard spec의 grounding). 15.6초는 이 project의 한계는 통과하지만 그 둘의 한계는 넘어요.
- 확인하지 않은 것: 그 15초 동안 어떤 task가 CPU를 잡고 있었는지는 trace에서 읽지 않았어요.

## gate run에서

- gate spec의 15초 조건은 쓰인 그대로예요.
- gate run의 판독에서 이 목록과 같은 종류의 wait(`ready_done`, 15–30초)가 나오면 이 답을 그대로 적용해요.
- 목록에 없는 종류(`ready_open`, `preempt_done`, `preempt_open`)가 나오면 인경민에게 다시 물어요.
- 30초를 넘는 wait는 이 답과 무관하게 guard 실패예요.
