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

## 2026-12-15 추가: 탐색 기반 oracle

- **왜 탐색인가.** ground truth에는 task별 "맞는 weight"가 없어요. 그래서 oracle을 읽어 오지 않고 찾아요. 찾는 범위는 recognizer와 같아요: query point마다, 그 시점에 실행 중인 이름별 weight.
- **목적 함수.** scoring spec의 term을 그대로 쓰되, 각 term을 fixed 대비 상대 개선으로 바꿔 spec의 weight로 합해요.
  - `J = Σ weight · 개선량 / max(|fixed 값|, floor)`. 개선량의 부호는 term의 방향을 따르고, floor는 scorer의 것이에요.
  - oracle을 자기 자신으로 정규화할 수는 없으니 기준은 fixed예요. scorer는 그 뒤에 모든 condition을 이 oracle로 정규화해요.
- **탐색.** nice 격자(−15…15, 5 간격, cgroup v2 환산) 위의 coordinate descent예요.
  - 모든 좌표가 100(= fixed)에서 시작하고, 1e-9보다 좋아질 때만 움직여요. 결과는 결정적이에요.
  - 후보마다 daemon `run()` → sim → records → aggregates를 거쳐요. runner가 run 하나를 평가하는 경로와 같아요.
  - 양성 대조: 시작점의 J가 정확히 0이에요. 이를 위해 기본값만 되풀이하는 CFS entry는 trace를 바꾸지 않게 했어요(test g).
- **도구.**
  - `harness/tools/weight_oracle.py`: 탐색.
  - daemon `--condition oracle --oracle FILE`: 탐색 결과를 재생해요.
  - `harness/tools/weight_run.py`: 이 branch의 최소 runner예요. fixed/focus/random/oracle/llm을 돌리고 `harness.scorer`로 점수를 매겨요.
- **첫 결과 (`c2-p1a`).**
  - 32 run 만에 J 0.658이에요. 탐색은 에디터를 2847, hog를 3으로 두었어요.
  - 점수: fixed 0.50, focus 1.44, oracle 1.50, random(seed 1/2/3) −4.96 / 0.51 / −0.31.
- **확인할 점: oracle_worse.** oracle은 hog의 progress를 조금 내주고 에디터 지연을 얻었어요(0.0170 → 0.0145).
  - scorer는 oracle이 fixed보다 나쁜 term을 no headroom(모든 condition에 share 1)으로 처리해서, fixed도 0.5를 받아요.
  - weight 실험에서는 이런 trade-off가 흔해요. 그래서 이 규칙을 그대로 둘지 정해야 해요.
- **비용.** 20 MB 이하 scored 파일 42개의 좌표는 파일당 1–22개예요. 20 MB가 넘는 7개(c1-compile, c1-ml-train, c1-transcode, c4-compile, c6-dual, c7-ml-train, c7-transcode)는 `--allow-big`이 필요하고, 한 번에 하나씩만 돌려야 해요.

## 2026-12-15 추가: harness 테스트 비교 (`main` vs branch, 파일별, 메모리 상한)

- **같은 결과.** boot_defaults, check_mlfq_levels, evaluator, experiment_spec, guards, manifests, primitives, reader, records, scorer, third_gate, mock_simulator(1 실패), row_pairs(1 실패), scoring(3 실패), second_gate(3 실패).
  - 괄호 안의 실패는 `main`에서도 같은 수로 실패해요.
- **integration_gate.** branch에서 29 passed예요. `main`에서는 20 passed, 9 skipped예요.
  - cap 키를 빼고 switch 비용 0을 쓰는 이 branch의 동작에 맞게 단언을 고쳤어요.
- **branch에서만 실패.** grader(2), reruns(4), runner(9), search(3), tuning(수집 오류), mock_daemon(9 errors).
  - 모두 driver table 파일이나 `drivertable` 모듈을 찾다가 실패해요. 이 장치들의 대체는 `weight_run.py`이고, 아직 옮기지 않았어요.
