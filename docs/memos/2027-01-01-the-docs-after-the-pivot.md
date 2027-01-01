# 문서를 새 방향으로 다시 썼어요 — freeze rule, 거둔 부탁 넷, simulator의 brief

> Status: memo · Created 2027-01-01 · Updated 2027-01-01
> 열림 — 경민이 알려 줄 것 하나: EEVDF simulator가 context switch를 누구에게 언제 매기는지(§7). 담당 인경민.
> From 인지오 to 인경민. 인지오의 sub-task 14.12(`_dev/docs/spec/jioh/task-14.12-the-docs.md`)가 한 일이에요. 급하면 TL;DR과 §3, §7만 읽어도 돼요.

## TL;DR

- **contract를 바꾸는 규칙을 지금 하는 대로 적었어요**(§1). frozen contract의 변경은 인지오가 정하고, changelog에 날짜와 spec을 적고, 경민에게 memo로 알려요. simulator가 안에서 무엇을 model하는지는 경민이 말해요.
- **2026-11-13, 11-15, 11-19, 12-10의 memo 넷에 있던 부탁을 거둬요**(§2). 전부 EEVDF 이전 simulator에 대한 것이었어요.
- **`docs/simulator/simulator-guide.md`를 경민을 위한 brief로 다시 썼어요**(§3). 정해진 것을 한곳에 모으고, 각각 어디서 정해졌는지를 붙였어요. 새로 정한 것은 없어요.
- `docs/simulator/interpretation-contract.md`를 compiler에 대고 다시 맞췄어요(§4).
- 문서 여럿이 `_dev/archive/`로 가거나 없어졌어요(§5). 옛 모습은 tag `docs-before-14.12`에 있어요.
- 그동안 memo로 알리지 못한 dataset의 변경 셋을 적어요(§6). contract의 형식은 바뀌지 않았어요.
- 지난 memo의 문장 둘이 지금은 맞지 않아요(§6의 끝).
- **알려 줄 것 하나**: context switch의 시간을 누가, 언제 내는지(§7).

## 1. contract를 바꾸는 규칙

`docs/data-contracts.md` §13이 이제 이렇게 말해요.

- frozen contract의 변경은 **인지오가 정해요**.
- 변경은 §14의 changelog에 **날짜와 spec과 함께** 들어가요.
- 경민에게는 **memo로 알려요**.
- **simulator가 안에서 무엇을 model하는지는 경민이 말해요.** EEVDF의 어느 mechanism을 넣고 뺐는지가 그래요.

2026-12-19부터 실제로 이렇게 해 왔어요. 그 전의 규칙은 owner 모두의 동의를 받는 것이었고, 그 문장을 지금 하는 대로 바꾼 거예요. contract의 형식이나 뜻은 이 때문에 바뀌지 않았어요.

## 2. 거둔 부탁 넷

아래 memo 넷은 "열림"이었고 경민에게 읽기와 다시 build하기를 부탁하고 있었어요. 전부 MLFQ, EDF, LOTTERY, FIFO를 돌리던 simulator의 것이에요. simulator는 이제 EEVDF만 model하니까(Phase 14 spec, decision 5) 부탁을 거둬요. 네 memo의 상태 줄을 "닫힘"으로 바꾸고 `_dev/archive/`로 옮겼어요. 본문은 그대로예요.

| Memo | 부탁했던 것 |
|---|---|
| `_dev/archive/2026-11-13-simulator-changes-by-jioh.md` | 단계 AD와 AE를 읽고 simulator를 다시 build하기 |
| `_dev/archive/2026-11-15-integration-gate-and-cold-smoke.md` | unit test와 mutant를 읽고 다시 build하기 |
| `_dev/archive/2026-11-19-simulator-changes-by-jioh.md` | 단계 AF를 읽고 `simulator@841dc81131cb`를 다시 build하기 |
| `_dev/archive/2026-12-10-simulator-changes-by-jioh.md` | 단계 AI와 AJ를 읽고 `simulator@1507d5c64b93`을 다시 build하기 |

2026-12-19, 12-20, 12-29, 12-31의 memo 넷은 그대로 열려 있어요. 거기 있는 부탁은 하나도 거두지 않았어요.

## 3. simulator의 brief

`docs/simulator/simulator-guide.md`가 이제 EEVDF simulator가 해야 하는 일의 brief예요. 옛 guide는 tag `docs-before-14.12`에 있어요.

**brief가 하는 일.** `docs/data-contracts.md`와 memo 넷에 흩어져 있던 것을 한곳에 모았어요. 사실마다 그것을 정한 곳을 붙였어요. brief는 옮겨 적기만 하고 아무것도 새로 정하지 않아요. brief와 그 출처가 다르면 출처가 맞고, 그건 brief의 잘못이니 알려 주세요.

**들어 있는 것.**

- invocation, simulator가 읽는 workload file, machine과 따르는 kernel(Linux v7.0), run의 설정 둘(`base_slice_us` 700, `context_switch_us` 2), schedule과 entry마다 하는 일, trace의 line.
- inference가 simulated CPU에서 시간을 쓰지 않는 이유, simulator가 실행 중에 아무것도 뽑지 않는 이유.
- **§7: memo의 문장 중 뒤의 출처가 바꾼 것.** memo를 다시 읽을 때 이 표를 옆에 두면 돼요.
- **§8: 열려 있는 것.** 셋으로 나눴어요.
  - 경민이 정할 것: simulator의 안, 그리고 v7.0 EEVDF의 어느 mechanism을 model하는지.
  - 열린 memo 넷의 부탁. 하나도 닫지 않고 그대로 옮겼어요.
  - contract가 정하지 않은 점 열셋. 각각에 harness의 mock simulator가 어떻게 읽었는지를 붙였어요. **그건 mock의 읽기이지 규칙이 아니에요.** 2026-12-31 memo의 §3에 적은 것에 더해, 이번에 mock의 code에서 더 찾았어요. EEVDF simulator가 다르게 읽는 곳이 있으면 알려 주세요. 그러면 contract의 문장을 고쳐요.

## 4. interpretation contract

`docs/simulator/interpretation-contract.md`를 compiler(`dataset/tools/wlc/`)와 schema에 대고 다시 맞췄어요. simulator에 새 규칙을 만든 문장은 없어요.

- **§3에 channel의 표가 생겼어요.** file에 나오는 op과 channel 형태가 전부 들어 있어요. `docs/data-contracts.md` §4가 op과 channel의 뜻을 여기로 보내요.
- **더한 것**: process table, thread의 `process`, `duration_us`, 그리고 한 시작의 두 부분. kernel을 가져오는 upgrade에서는 module build가 끝나며 upgrade를 깨워요. 옛 문장 "orchestrator를 깨우는 것은 없다"는 틀렸어요.
- **뺀 것 셋.** 전부 뒤의 결정이나 code가 이미 정리한 것이에요: strict idle band(지금 `idle`은 같은 queue 안의 weight 3이에요), lottery의 seeded draw, deadline을 싣는 `WAKE`.
- schema(`dataset/schemas/`)의 설명에는 "`WAKE`가 waker의 deadline을 싣는다"가 아직 남아 있어요. manifest가 pin하는 file이라 이번에 고치지 않았어요. 그 문장은 따르지 않아도 돼요.

## 5. 옮겨지고 없어진 문서

전부 tag `docs-before-14.12`에 옛 모습대로 있어요.

**`_dev/archive/`로 간 것** (이름 그대로, 본문 그대로)

- 2026-11-13부터 2026-12-15까지의 memo 열여섯. `docs/memos/`에는 2026-12-19, 12-20, 12-29, 12-31의 넷과 이 memo만 남아요.
- `docs/rq0-run-record.md`, `docs/daemon/prior-table-pair-review.md`, `docs/daemon/calibrated-table-pair-review.md`, `docs/workload/source-vetting.md`.

**없어진 것**

- `docs/recognition-vocabulary.md`, `docs/daemon/daemon-guide.md`, `docs/workload/scenario-catalog.md`.
- 공부용 guide: `docs/workload/coreset-guide.md`, `docs/harness/harness-and-records-guide.md`, research guidebook의 3~6권, dataset guidebook의 1, 3, 4, 7, 8권.

**새로 생긴 것**

- `docs/daemon/catalogue-and-ground-truth-conditions.md`: Linux default, CachyOS catalogue, ground truth condition이 각각 process에 무엇을 주는지.

**경민이 읽을 만한 순서.** `docs/background-guide.md`(전체 그림, 다시 썼어요) → `docs/simulator/simulator-guide.md` → `docs/data-contracts.md`의 §4, §7, §9 → `docs/simulator/interpretation-contract.md`. 무엇을 claim하는지는 `docs/research-claims.md`, 무엇을 재는지는 `docs/harness/metrics.md`예요.

## 6. memo로 알리지 못한 dataset의 변경

셋 다 `docs/data-contracts.md` §14의 changelog에 있어요. workload file의 field, op, channel은 하나도 새로 생기지 않았어요.

- **file은 5,618개예요 (2026-12-27).** 2026-12-20 memo는 core set이 39개라고 했어요. 지금은 rule 하나(`dataset/shapes.yaml`, `dataset/lists.yaml`)가 file을 전부 조립해요. situation 2,809개를 두 level로 지어서 5,618개이고, 합쳐서 1.86 TB라 보관하지 않아요. 필요한 file은 `make -C dataset files ONLY=<id>`로 만들고, `dataset/build/shapes-single/<situation>--<level>.workload.json`에 생겨요. manifest가 5,618개의 hash를 가지고 있어요.
- **library가 25 entries에서 32로 늘었어요 (2026-12-27).** 새 entry 일곱: `package-upgrade-typed`, `module-build-orchestrator-typed`, `module-compiler-child-typed`, `incremental-backup-button`, `package-lists-update`, `snap-refresh`, `code-editor-build-output`. archetype의 field는 새로 생기지 않았어요.
- **타이핑한 upgrade의 `sudo` 둘은 job과 함께 시작해요 (2026-12-30).** 그 전에는 compiler가 둘을 file의 시작부터 끝까지 list에 두었어요. 2026-12-29 memo의 예시에는 이미 새 모습(64.3초에 시작)으로 적혀 있었는데, 그것이 바뀐 것이라는 말은 없었어요. terminal에 타이핑한 upgrade가 든 file 932개와 editor의 terminal에 타이핑한 것이 든 864개가 바뀌었어요.

**지난 memo에서 지금은 맞지 않는 문장 둘.** memo의 본문은 고치지 않아요. brief의 §7에 표로 있어요.

- 2026-12-20 memo의 TL;DR, "session의 process는 전부 file의 시작부터 있어요": job의 첫 process인 것은 job과 함께 시작해요. index가 든 file의 Tracker miner, snap refresh가 든 file의 `snapd`가 그래요. 그 process는 시작할 때 자기 시작 값을 가지고, 그보다 앞서 그 `pid`를 부르는 entry는 거절돼요.
- 2026-12-31 memo의 §1, "application이 앞에 없는 file에서는 job이 60초에 시작하고 그 뒤로 고정된 시각이 하나도 없어요": 예시로 든 `none--train-terminal--alone`에서는 맞아요. 모든 그런 file에서 맞지는 않아요. snapd의 refresh와 button으로 시작한 backup은 시작 뒤에도 기록된 시각을 기다려요. `none--snap-refresh--train-terminal--alone`에서는 마지막 job이 64.27초에 시작하고, 그 뒤의 `WAIT_UNTIL`이 2,035개, 가장 늦은 것이 74.37초예요. file의 끝을 `duration_us`로 잡는다는 결론은 그대로예요.

## 7. 알려 줄 것: context switch

`docs/data-contracts.md` §7은 `context_switch_us`(2 µs)를 "simulator가 오늘 매기는 대로 매긴다"고 적어요. 그 문장은 2026-12-19의 것이고, 그때의 simulator는 EEVDF가 아니었어요. 지금은 그 문장이 아무것도 정하지 못해요.

EEVDF simulator가 이걸 어떻게 매기는지 알려 주세요.

- **누가 내나**: lane을 새로 잡는 thread인가, 놓는 thread인가.
- **언제 내나**: 일을 시작하기 전인가. 같은 thread가 이어서 돌 때는 안 내나.
- **어디에 세나**: virtual runtime에 들어가나. RUN의 길이나 slice에는 안 들어가나.

mock simulator는 이렇게 읽었어요: lane을 잡는 thread가, 바로 앞에 잡고 있던 thread가 자기가 아닐 때, 일을 하기 전에 내요. 그 시간은 virtual runtime에 세고 RUN이나 slice에는 세지 않아요. 이건 mock의 읽기예요. 경민이 정한 것을 알려 주면 §7의 문장을 그것으로 고치고 changelog에 적어요.
