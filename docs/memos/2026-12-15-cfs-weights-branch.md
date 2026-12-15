# CFS weight branch: batch class 제거, 중요도 weight, context switch 비용

> Status: memo · Created 2026-12-15 · Updated 2026-12-15
> branch `exp/cfs-weights` 전용 실험 문서예요. `main`의 contract는 바꾸지 않아요.

## 무엇을 바꿨나

- **batch class 전부 삭제.** behavioural batch class B1, `batch_bandwidth_cap`(V, AE), LOTTERY를 지웠어요. LOTTERY의 ticket은 B1로 나뉘었기 때문에 같이 빠졌어요. 시뮬레이터는 `batch_bandwidth_cap` 필드가 있는 config를 거부해요.
- **CFS 추가** (`simulator/src/sim.cpp`의 `Cfs`, stage CW). Linux CFS를 따라 만들었어요.
  - vruntime은 정수 연산으로 계산하고, task마다 나머지를 따로 들고 있어요.
  - slice = max(min_granularity, period · w / Σw)이고, period = max(sched_latency, nr · min_granularity)예요.
  - 깨어난 task는 min_vruntime − sched_latency/2 이상으로 배치해요 (gentle sleeper).
  - wakeup preemption은 waker weight로 환산한 wakeup_granularity를 넘을 때만 일어나요.
  - 기본값은 Linux sysctl과 같아요: 6 ms / 0.75 ms / 1 ms.
- **weight = 중요도 숫자.** cgroup v2 `cpu.weight` 척도를 써요: 1–10000, 기본 100(nice 0).
  - key는 recognizer가 보는 이름이에요: arrive의 `name`, replay thread는 `processes`에 적힌 프로세스 이름, spawn-table child는 자기 `name`.
  - config에 없는 이름은 100이에요.
  - CFS→CFS entry는 algorithm switch가 아니라 reweight예요. holder는 옛 weight로 정산한 뒤 새 weight로 다시 arm돼요.
- **context switch 비용.** lane이 직전 holder와 다른 task로 넘어가면 그 task가 `context_switch_us`만큼 lane 시간을 먼저 써요.
  - 이 비용은 policy에 청구돼요 (slice와 vruntime에 포함). RUN demand에서는 빠지지 않아요.
  - 값은 schedule top-level 필드로 받고, 없으면 5 µs예요. 5 µs는 측정값이 아니라 가정이에요. 캐시 효과는 모델링하지 않았어요.
  - trace header가 이 값을 싣고, `simulator/tools/trace_check.py`가 같은 규칙으로 비용을 빼서 demand를 검사해요.
- **daemon.** driver table과 그 lint를 지웠어요. recognizer는 이름별 weight를 답해요.
  - condition은 `fixed`, `random`, `focus`, `llm` 네 가지예요.
  - `llm`은 Claude structured output으로 답을 받고, record/replay store에 남겨요.
  - 모든 entry는 boot default(`harness/boot-defaults/cfs.json`)의 CFS와 params에 weight만 바꾼 config예요. 자세한 내용은 `daemon/README.md`에 있어요.

## 검증한 것

- **회귀.** context switch 비용 0, MLFQ/EDF/FIFO로 돌렸어요. 코어셋 129개 파일 × {boot, MLFQ/EDF/FIFO 5-entry mix}에서 `main`의 `src/sim`과 trace가 byte 단위로 같아요.
  - 차이는 두 가지뿐이에요: header, 그리고 idle task가 있는 8개 run의 아래 쌍.
- **`main`의 결함 하나.** `boundary()`에서 idle band가 막아 둔 task가 holder를 preempt할 수 있었어요. 그러면 같은 holder가 즉시 다시 뽑혀서, 같은 µs에 `run_end(preempt)`/`run_start` 쌍이 생겨요.
  - `c1-backup` boot에서 8 912쌍이 나왔어요.
  - 이 branch에서는 고쳤어요. 8개 run 모두 이 쌍을 빼면 `main`과 같아요.
  - `main`에도 같은 수정이 필요한지는 따로 정해야 해요.
- **새 단위 테스트.** `simulator/tests/test_cfs_weights.py`가 비례 배분, 기본 weight, reweight, process key, wakeup preemption, 거부를 확인해요. `test_ctx_switch.py`가 비용 회계와 trace_check 일치를 확인해요. `make -C simulator/src check`가 모두 통과해요.
  - 각 테스트는 mutant(`weights-ignored`, `switch-free`)에서 실패해요.
- **end-to-end.** `c1-dev`, `c1-gaming`, `c2-p1a` × {fixed, focus, random}에서 daemon → sim → trace_check가 모두 ok예요.

## 아직 안 한 것

- harness의 driver-table 장치는 옮기지 않았어요: runner pin, tuning, row grading, RQ0 gate, mock daemon. `main` daemon의 `--driver-table` 인터페이스를 기대하는 테스트는 이 branch에서 실패해요.
  - 이 branch에서 고친 부분은 reader·guards·aggregates뿐이에요. CFS를 읽고, weight 변경도 config 변경으로 세요.
- 시뮬레이터 ladder(`simulator/steps/`)는 늘리지 않았어요. 그래서 이 branch에서는 `src/sim`과 마지막 rung이 같지 않아요.
- `llm` condition은 실제 API로 돌려 보지 않았어요. 테스트는 stub과 store로만 했어요.
- 모델 latency는 entry stamp에 반영하지 않아요. `latency_us`는 0이에요.
