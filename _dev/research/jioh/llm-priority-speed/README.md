# Do the LLM's weights make the waited-for job faster on real Linux?

Measured 2026-12-17 on GitHub's `ubuntu-24.04` runners, one CPU, the runner kernel's own scheduler: 15 jobs, run 50021326630, branch `jioh/linux-headroom-probe` at `7fd50ab7`. Plan, conditions and verdict rules, set before the runs: `_dev/docs/plan/jioh/llm-priority-speed-measurement.md`. The ranking tests before it: `../llm-priority-tests/README.md`.

The user types into Chrome while two heavy programs compete behind it, one of which the user is waiting for.

## Result

| Situation | Waited for | Competing | Verdict by the plan's rules |
|---|---|---|---|
| A | `pytest` | a model training | **The LLM wins**, 5 of 5 |
| B | an OBS screen recording | a kernel build, `-j8` | **No verdict**: OBS alone lagged more than 1 % of its frames in 4 of 5 jobs, which the plan does not use. The LLM wins the one job left |
| C | a `tar` archive | the automatic upgrade's DKMS build | **Similar to a rule**, 5 of 5: the LLM removes most of the harm, the origin rule all of it |

Medians of five:

| Condition | A: finish | B: frames lagged | C: finish |
|---|---|---|---|
| Alone | 41.7 s | 1.9 % | 47.0 s |
| Linux default | 84.8 s | 87.7 % | 108.2 s |
| Whole-app focus rule | 90.7 s | 87.8 % | 110.0 s |
| Origin rule | 91.7 s | 98.4 % | 46.5 s |
| CachyOS catalogue | as default | as default | 74.6 s |
| **LLM** | **54.2 s** | **1.1 %** | **59.2 s** |
| Competitor in `SCHED_IDLE` (reference) | 43.9 s | 1.8 % | 47.3 s |

Share of the harm removed, where harm is the default minus alone in the same job; median (range). B is left out, having no verdict.

| Condition | A | C |
|---|---|---|
| Whole-app focus rule | -11 % (-21 to -3) | -1 % (-9 to -1) |
| Origin rule | -11 % (-24 to 9) | 101 % (97 to 105) |
| CachyOS catalogue | 0 % | 56 % (53 to 66) |
| **LLM** | **75 % (64 to 78)** | **78 % (74 to 86)** |
| Competitor in `SCHED_IDLE` | 97 % (95 to 100) | 99 % (98 to 103) |

- **The browser stayed fast under the LLM's weights.** Its key latency's P95 was 5 to 16 ms in every job, and at most 0.6 % of a job's keys took over 100 ms. Under the origin rule in B, 98 to 100 % of the keys did.
- **B, described without a verdict.** In all five jobs the default, the focus rule and the origin rule lagged 84 to 98 % of the frames. The LLM lagged 0 to 1.3 % in four and 8.8 % in one, where OBS alone lagged 2.3 %.
- **The LLM's order was right, its ratios weak.** It gave the waited-for job 4 times the other's weight in A and 6 times in C. Putting the competitor in the idle class removed nearly all the harm in both.

## The LLM's weights

Claude Opus 5.5, effort medium, asked five times per situation on the process trees the trial runs recorded. The waited-for job came above the other in all 15 answers. The medians, on the `cpu.weight` scale, were committed before the runs:

| | Chrome | Waited-for job | Competing job |
|---|---|---|---|
| A | 1000 | 80 | 20 |
| B | 800 | 1000 | 20 |
| C | 1000 | 60 | 10 |

An answer took 3 to 7 s, which the finish times leave out.

## Limits

- The situations were chosen where a simple rule should fail, and which job is waited for was decided by us. How common they are is not measured.
- No rule that reads command lines was compared.
- The weights were applied as the programs started, not by a daemon at run time.
- Virtual machines without a GPU or a real display. The CPU model differed between jobs (Intel Xeon 6975P-C and Platinum 8573C, AMD EPYC 7763 and 9V74), so conditions are compared within a job only.

## Files

| File | What |
|---|---|
| `recorded-trees.json` | the trial runs' process trees |
| `ask_recorded.py` | the prompt, the rule from answers to weights |
| `answers-recorded.jsonl` | the 15 answers |
| `results.jsonl` | every job's figures, by condition |
| `report.py` | collects the artifacts, prints the tables and verdicts |
