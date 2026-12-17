# Can a decision model set the nice values?

> 2026-12-17 · An exploratory test · 108 inputs to four open decision models, 54 answers from three Claude models · recognition only, no speed measured

## Summary

- **The open decision models tested did not solve the task.** Choosing a nice value for each job, Typical got 0 of 9 situations right at either size, and Laya 0 or 1.
- **The general models did.** On the same inputs, Claude Opus 5.5 and Sonnet 5.5 got 8 of 9 right and Haiku 5.5 got 6.
- **Asked for nice values, the Claude models separated the two jobs more** than when asked for weights from 1 to 10000. Opus's median ratio rose from 12.5 to 22.3.
- Stronger hosted decision models and fine-tuning on our own data were not tested, so this is not a result about decision models in general.

## Question

A decision model reads a state and gives a probability to each of the options it is offered, without writing text. It could read a process tree once and answer one question per process. Can it tell which of two background jobs the user is waiting for, and give that job the better nice value?

## Method

- **Situations:** the nine process trees of `../llm-priority-tests`, Test 2. Each has the user in a browser and two heavy jobs behind it, one of them waited for.
- **Inputs:** each situation twice, with the two jobs in both orders. A decision model gives the same answer every time, so it was not asked again.
- **Right:** both answers of a situation are right. The questions and the rules below were fixed before the run.

| Question | Asked about | Right when |
|---|---|---|
| nice value, 40 options (-20 to 19) | each job | the waited-for job is at least 4 steps better, a CPU ratio above 2 |
| nice value, 5 options (-10, -5, 0, 10, 19) | each job | the same |
| can it give way now, yes or no | each job | no for the waited-for job, yes for the other, cut at 0.5 |
| how much the user cares, 3 levels | each job | the waited-for job's level is higher |
| which one is the user waiting for | the pair | it picks the waited-for job with the options in either order |

- **Claude models:** Test 2's prompt with the scale changed from weights to nice values, effort `medium`. They gave every process a value in one answer.

| Model | Size | Run on |
|---|---|---|
| Typical small | built on Qwen3 1.7B | this Mac (Apple M1 Pro, 16 GB), GPU |
| Typical medium | built on Qwen3.5 4B | the same |
| Laya, the base English checkpoint | 421M | the same |
| Laya, the checkpoint fine-tuned on typed decisions | 421M | the same |

## Result

**Situations right, of nine**

| Model | nice, 40 options | nice, 5 options | give way | level | pair |
|---|---|---|---|---|---|
| Claude Opus 5.5 | **8** | | | | |
| Claude Sonnet 5.5 | **8** | | | | |
| Claude Haiku 5.5 | **6** | | | | |
| Typical medium | 0 | 0 | 1 | 1 | 2 |
| Typical small | 0 | 0 | 0 | 1 | 5 |
| Laya base | 1 | 0 | 0 | 1 | 2 |
| Laya base, longer limits | 0 | 0 | 0 | 1 | 2 |
| Laya fine-tuned | 0 | 0 | 0 | 0 | 4 |
| Laya fine-tuned, longer limits | 0 | 0 | 0 | 0 | 4 |

- **The decision models gave both jobs about the same value.** Typical medium's 18 answers with 40 options were 17 times within 3 steps.
- **The pair question is the easiest, and guessing gets about 2 of 9 on it.** Typical small's 5 is the best result. It picked the wrong job in both orders in 2 others.
- **Laya's default limits cut the long nice question.** It was run again with room for all of it, with no gain.

**The ratio between the two jobs' CPU shares, median of the answers**

| Right order | Opus, weights | Opus, nice | Sonnet, weights | Sonnet, nice |
|---|---|---|---|---|
| user's build over the upgrade's initramfs | 15.0 | 22.3 | 5.0 | 6.2 |
| user's archive over the upgrade's driver build | 3.0 | 7.6 | 5.0 | 6.2 |
| `pytest` over model training | 12.5 | 26.8 | 3.0 | 7.6 |
| user's `docker build` over the upgrade's initramfs | 25.0 | 39.4 | 7.5 | 13.8 |
| update the user clicked over a scheduled backup | 3.0 | 3.9 | 1.7 | 3.1 |
| backup the user clicked over the automatic upgrade | 1.0 | 1.0 | 1.0 | 0.4 |
| OBS recording over the user's build | 40.0 | 108.9 | 10.0 | 45.5 |
| unfamiliar preview job over an unfamiliar nightly job | 15.0 | 55.3 | 10.0 | 16.4 |
| user's `cargo build` over the editor's own check | 8.0 | 10.5 | 3.8 | 6.6 |

The weights column is Test 2's five answers, the nice column this test's two.

**Time**

| Model | What was timed | Median |
|---|---|---|
| Typical medium | ten questions about two processes | 5.3 s |
| Typical small | the same | 3.6 s |
| Laya | the same | 1.1 to 1.3 s |
| Opus, Sonnet, Haiku | one answer for the whole tree, time at the API | 2.5 s, 2.0 s, 5.6 s |

Typical medium ran without its backbone's fast kernels, which do not exist for this GPU.

## Limits

- Nine situations, chosen to be hard for simple rules, with the right orders our own judgement.
- One wording per question, not adjusted to any model.
- The decision models were asked about the two jobs only, the Claude models about every process.
- Claude's answers here are two per situation, where Test 2 had five. All must be right, so two are easier to pass. Counting only Test 2's first two answers, weights gave 8, 6 and 5 situations.
- Hosted decision models were not tested: Jev, Liquid d1, OpenAI's Decisions API, Gemini Decision 2 and others.
- No model was fine-tuned. Laya's authors report 0.36 accuracy before and 0.77 after fine-tuning on their own benchmark.

## Files

| File | Content |
|---|---|
| `ask_decision.py` | the questions, the rules, the decision models: `ask_decision.py <model>` |
| `ask_claude_nice.py` | the prompt for nice values |
| `answers-*.jsonl` | every answer |
| `score.py` | the counts and ratios above, from the answers |

Versions: `typical-ai` 0.1.1, `laya` 0.3.20, `torch` 2.15.0, `transformers` 5.27.1. The Typical checkpoints are pinned in `ask_decision.py`; Laya's were the current ones on 2026-12-17.

Sources, read 2026-12-17: [What are decision models? (Vercel)](https://vercel.com/i/what-are-decision-models) · [Typical](https://typical.ozlabs.ai/) · [Laya's model card](https://huggingface.co/convaiinnovations/laya)
