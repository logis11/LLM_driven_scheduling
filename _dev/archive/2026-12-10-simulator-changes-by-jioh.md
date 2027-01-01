# 2026-12-10의 변동 사항 — 인지오가 simulator tree에서 바꾼 것

> Status: memo · Created 2026-12-10 · Updated 2027-01-01
> 닫힘 — 2027-01-01에 인지오가 부탁을 거둬요. simulator는 EEVDF만 model하고(Phase 14 spec, decision 5), 읽어 달라고 한 단계 AI와 AJ, 다시 build해 달라고 한 `simulator@1507d5c64b93`은 그 전의 것이에요.
> From 인지오 to 인경민.

## TL;DR

- 13.3이 고친 dataset 위에서 simulator의 두 class 규칙을 다시 판정했어요(TODO의 13.4). 규칙 B1(batch class)과 규칙 B2(periodic class) 둘 다 문제가 남아 있었어요. 인지오가 simulator tree에서 직접 고쳤어요. 단계가 둘 늘었어요.
  - **AI**: task가 마치는 모든 `WAIT`에서 B1의 counter가 0으로 돌아가요. wake가 이미 와 있어서 막히지 않고 끝난 `WAIT`도 포함이에요.
  - **AJ**: task가 자기 `cycle:` channel에서 `WAIT`하면 `TIMER`처럼 B2의 periodic class에 들어가요. 각 주기의 job은 다음 주기 시작이 deadline이에요.
- 새 version은 `simulator@1507d5c64b93`예요.
- 경민이 할 일은 둘이에요. pull한 뒤 다시 build하기, AI와 AJ 읽어 보기.
- 남은 경우는 모두 원인까지 추적했고, stated limit으로 13.5(세 번째 RQ0 gate spec)에 넘겼어요.

## 1. 경민이 할 일

1. **pull한 뒤 다시 build해요.**

   ```
   make -C simulator/src            # ./sim
   make -C simulator/src version    # simulator@1507d5c64b93
   make -C simulator/src check      # test file 열
   make -C simulator/src mutants    # mutant 열여덟, 모두 자기 test에서 실패
   ```

2. **단계 AI와 AJ를 읽어 봐요.** 경민의 tree에 인지오가 쓴 code예요. 바뀐 곳은 §3에 있어요. 고칠 것이 보이면 알려 주세요.
3. batch-class 메모 §7의 항목 5(규칙 B1과 B2를 simulator의 semantics notes에 적는 일)는 그대로 열려 있어요. 적을 때 B1의 reset에 막히지 않고 끝난 `WAIT`가, B2의 seed에 자기 `cycle:` channel의 `WAIT`가 들어가요. 그 메모에 2026-12-10 정정을 달았어요.

## 2. 문제

판정의 기준은 batch-class 메모(`docs/memos/2026-09-09-batch-class-rule-for-the-simulator.md`) §5의 목적이에요. cap은 scoring이 재는 것을 지키고, row가 뜻한 일(CPU를 돌려주지 않는 일)에 떨어져야 해요. 지금 scoring이 재는 것은 `input_latency`와 `app_latency`예요. wake부터 그 처리가 시작될 때까지이고, 앞에 쌓인 queue도 들어가요(`docs/harness/metrics.md` §6.12, §6.13). 그래서 scored wake의 경로에 있는 thread가 batch class라서 cap이나 LOTTERY의 `batch_share`가 그 wake와 처리 사이에 끼면 문제예요.

13.3 뒤의 파일에서는 애플리케이션이 기록된 thread마다 task 하나예요. 그 파일 289개(core 129, tuning 160)를 498 run으로 돌려 trace를 읽었어요(첫 번째 reading).

### 2.1 규칙 B1 — 밀린 요청을 처리하는 thread가 batch class에 남았어요

- **규칙.** task는 마지막 voluntary block 뒤로 CPU를 한 slice 다 쓰면 batch class에 들어가요. 다음 voluntary block에서 나와요.
- **전에 일어나던 일.** 요청을 처리하는 thread는 다음 요청이 이미 mailbox에 와 있으면 막히지 않고 바로 받아요. 그 `WAIT`에서는 counter가 그대로였어요. 그래서 요청이 밀린 thread는 요청을 몇 개 처리하든 batch class에 남았어요.
- **범위.** class가 작용하는 run(cap, LOTTERY, EDF)에서 scored wake가 경로의 thread 자신이 batch class인 채로 기다린 경우예요.
  - core 93 run에서 1,220,689번이고, 그중 1,190,087번은 cap이 그 thread를 park했어요. tuning 80 run에서는 2,155,515번, park는 2,132,260번이에요.
  - 거의 전부 Kdenlive의 처리 thread예요. transcode 파일의 cap 0.275와 0.5에서 scored wake 거의 전부가 park됐어요(`c1-transcode` 306,435번 중 306,098번).
  - 그 밖에 VS Code(compile 파일의 LOTTERY, ml-train 파일의 cap), Kdenlive(render와 video-edit 파일의 LOTTERY), Thunderbird(`c7-mail`의 LOTTERY)예요.
  - boot default run에서 점수를 매기는 애플리케이션의 CPU 중 batch class의 몫은 66.0 %였어요. 막히지 않고 끝난 `WAIT`에서도 counter를 되돌리면 8.9 %예요. 나머지(background job 포함)는 76.3 %에서 74.3 %로, 몫을 거의 그대로 지켜요.

### 2.2 규칙 B2 — 통화와 두 player의 주기 thread가 periodic class 밖에 있었어요

- **규칙.** `TIMER`를 가진 task와, 거기서 `WAKE`로 닿는 task가 periodic class예요. EDF의 deadline class와 같은 집합이에요.
- **전에 일어나던 일.** 13.3부터 통화와 두 player는 기록된 주기 시작 시각에 `cycle:` channel로 깨어나요. `TIMER`를 쓰지 않아요(13.3 changelog D22). 그래서 그 thread들이 periodic class에서 빠졌어요.
  - 289개 중 31개 파일(core 11, tuning 20)에서 harness가 점수를 매기는 job이 periodic class가 아닌 thread에 있었어요. 통화의 `AudioWorkerThre`가 15개, `ao`와 `vo`가 각각 16개예요.
  - EDF에서 통화의 job은 residual class였어요. core에서 9,987번, tuning에서 12,838번 batch class인 upgrade 뒤에서 기다렸어요.

## 3. simulator에서 바뀐 것

### 3.1 단계 AI — 규칙 B1의 counter

- **바뀐 곳.** `WAIT` step에서 wake가 이미 와 있어 끝나는 네 곳이에요. channel에 와 있던 wake, mailbox, timer가 붙잡아 둔 wake, 살아 있는 자식이 없는 children `WAIT`요. 각각 `ready_line(id, "wake")`를 부르던 자리에서 `wait_met(id)`를 불러요. `wait_met`은 `burst = 0` 뒤에 같은 줄을 써요.
- **결과.** batch class가 "slice보다 긴 요청 하나"가 돼요. 밀린 요청을 처리하는 thread는 요청마다 counter가 0부터 다시 시작해요.
- **근거.** Banga, Druschel, Mogul의 resource containers(OSDI '99, `docs/references.md`의 `banga-osdi99`)예요. CPU 사용은 thread가 아니라 thread가 지금 처리하는 활동에 매겨요. 여러 연결을 오가는 thread는 "changes its resource binding as it switches from handling one connection to another, to ensure correct accounting of resource consumption"(§4.2).
- **한계.** 같은 논문 §4.3이에요. feedback scheduler에서 지금 처리 중인 container의 사용량만 보면 "may not accurately reflect its recent usage"라고 해요. 논문은 그런 thread를 그 thread가 처리하는 모든 container의 사용량을 합쳐서 scheduling해요. AI에서는 짧은 요청을 연달아 처리하는 thread가 batch class에 들어가지 않아요.

### 3.2 단계 AJ — 규칙 B2의 seed

- **바뀐 곳.**
  - `classify_periodic`이 `TIMER`와 함께 자기 `cycle:` channel의 `WAIT`도 seed로 봐요. `WAKE`로 닿는 범위는 `TIMER`와 같아요.
  - task가 k번째 주기 시작에 깨어나면(`cycle_start`) job이 열려요. deadline은 run file에서 그 channel의 다음 wake, 곧 (k+1)번째 주기 시작이에요. 마지막 주기는 다음 시작이 없어서 job을 열지 않아요. `WAKE`는 `TIMER`처럼 그 deadline을 실어 보내요.
  - loader는 자기 task 밖의 `cycle:` `WAIT`와 spawn table 안의 `cycle:` `WAIT`를 거부해요.
- **근거.** harness가 점수를 매기는 job이 바로 이것이에요(metrics §6.2, 13.3 changelog D22). 각 요청은 다음 요청 전에 끝나야 한다는 periodic task model(`liu-jacm73`)이에요.

### 3.3 unit test와 mutant

- `tests/test_batch_class.py`에 (e)를 더했어요. FIFO에 cap 0.05로 돌려요.
  - 2 ms마다 깨는 6 ms 요청의 server는 `WAIT` 199번이 막히지 않고 끝나요. 한 번도 park되지 않아야 해요.
  - 대조는 5 ms마다 깨는 15 ms 요청이에요. 206번 park되고, 매번 요청 안에서 한 slice 넘게 간 뒤예요.
- `tests/test_cycle_class.py`를 새로 만들었어요. EDF에서 돌리는 네 경우예요. 주기 thread가 먼저 도는지, deadline이 다음 시작인지(20,999 µs와 21,000 µs의 probe), 마지막 주기에 job이 없는지, 늦은 주기가 mailbox에서 바로 받혀도 새 job을 여는지예요.
- 둘 다 수정 전 binary(`simulator@1a750f1a7585`)에서 실패해요.
- `tests/mutants.py`에 다섯을 더했어요. `wait-met-keeps-burst`, `cycle-not-periodic`, `cycle-due-own-start`, `cycle-last-due`, `cycle-late-unseen`이에요.

### 3.4 그 밖

`src/notes.md`에 AI와 AJ 행을 더했어요. `src/Makefile`의 check가 `test_cycle_class.py`를 돌려요.

## 4. 확인한 것

- **unit test와 mutant.** `make -C simulator/src check`의 test file 열이 모두 통과해요. `make -C simulator/src mutants`의 mutant 열여덟은 모두 자기 test에서 실패해요.
- **회귀.** 첫 번째 reading의 498 run을 새 binary로 다시 돌려 trace를 header 줄만 빼고 비교했어요.
  - boot default run 289개와, class에 아무것도 작용하지 않는 row run 36개는 그대로예요.
  - class가 작용하는 173 run 중 127개가 달라요.
- **두 번째 reading.** 같은 experiment spec과 진단 script를 새 simulator에 다시 pin해서 498 run을 돌렸어요. 실패는 0이에요.
  - boot default run 289개의 application instance 664개 모두, CPU와 batch class CPU가 바꾸기 전에 잰 값과 같아요.
  - cap이 경로의 thread를 park한 scored wake는 core에서 2번, tuning에서 0번이에요. 2번은 `c1-transcode`의 `oracle` run에서 요청 하나 안에서 일어났어요.
  - 점수를 매기는 job이 periodic class 밖의 thread에 있는 파일은 0개예요. EDF에서 통화의 job이 batch class 뒤에서 기다린 경우도 0번이에요.

## 5. 남은 것 — stated limit으로 13.5에

남은 경우는 모두 원인까지 추적했어요. 인지오가 셋 다 stated limit으로 정했어요(2026-12-10).

1. **slice보다 긴 요청 하나.** 규칙 B1이 원래 말하는 경우예요.
   - VS Code는 100 ms slice에서 100–181 ms 요청이에요. Thunderbird는 약 110 ms 요청과 1.1 s의 send예요. GIMP는 1.1–3.1 s의 filter예요. Kdenlive는 50 ms slice에서 50–75 ms 요청이에요.
   - 행동만으로는 사용자가 기다리는 긴 요청과 background job의 긴 실행을 가를 수 없어요. executor는 이름을 보지 않아요(batch-class 메모 §1).
2. **점수를 매기는 애플리케이션의 다른 thread가 batch class인 경우.** Kdenlive의 `kdenlive_render`와 VS Code의 worker thread예요. 경로 밖에 있어요. 처리 thread가 그 일을 기다리지 않는다는 것은 13.2 audit이 잰 결과예요.
3. **LOTTERY가 non-batch 처리 thread를 기록된 departure까지 뽑지 않는 경우.** 두 class 규칙 밖의 원인이에요.
   - 그 동안 batch class인 task는 없어요. LOTTERY는 실행 가능한 non-batch task 18–21개에서 고르게 뽑아요. 한 번 뽑히면 최대 100 ms를 쓰고, wake는 끼어들지 못해요.
   - 처리 thread는 0.4–1.3 s 동안 뽑히지 않고 끝나요. `c7-render`와 그 tuning 파일에서 228–382번, compile tuning 파일에서 7–54번이에요.
   - LOTTERY 자체의 성질이에요. 당첨 확률이 p이면 처음 당첨까지 평균 1/p번 기다리고, 상한은 없어요(`waldspurger-osdi94` §2.2).

## 6. 자세한 기록

- `_dev/docs/audit/jioh/2026-12-10-rule-b1-judged-again.md` — 판정, 범위, 원인, 바꾼 것, 두 번째 reading.
- `_dev/research/jioh/task-13.4-rule-b1-judged-again/` — script와 출력.
- `simulator/src/notes.md`의 AI와 AJ 행.
