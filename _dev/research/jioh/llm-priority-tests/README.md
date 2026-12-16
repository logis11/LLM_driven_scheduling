# Can an LLM tell which background job the user is waiting for?

> 2026-12-16 · Two exploratory tests · 270 answers · recognition only, no speed measured

## Summary

- **With process names alone, no model was reliable.** None ordered the same two programs correctly in both of two situations that need opposite orders.
- **With the process tree and command lines, Claude Opus 5.5 got 8 of 9 situations right in all five tries.** Claude Sonnet 5.5 got 6 and Claude Haiku 5.5 got 4. Two simple rules got 4 each.
- **The situations were chosen to be hard for simple rules.** The result shows that such situations exist. It does not show how common they are.

## Question

The user looks at a browser while two heavy jobs compete in the background. Only one is a job the user is waiting for. A rule that favours the focused application raises the browser and leaves the two jobs equal. Can an LLM rank them?

## Method

- **Models:** Claude Haiku 5.5, Sonnet 5.5 and Opus 5.5, effort `medium`, five answers per model and situation.
- **Answer:** a CPU weight from 1 to 10000 per process, 100 the default.
- **Reading, fixed before each test:** the weight of the waited-for job's CPU-heavy program divided by the other job's.
  - clear: 2 or more
  - weak: from 1 to below 2, equal weights included
  - inverted: below 1
- **The right order** in every situation is our own judgement.

| | Test 1 | Test 2 |
|---|---|---|
| The model sees | process names, counts, the focused name | process tree with command lines, the focused process |
| Prompt | the one on branch `exp/cfs-weights` | the same text, adapted to the tree |
| Situations | 7, then 2 added | 9 |
| Answers | 105 + 30 | 135 |

## Test 1: process names only

**Seven situations, 35 answers per model**

| Model | Clear | Weak | Inverted |
|---|---|---|---|
| Opus 5.5 | 30 | 5 | 0 |
| Sonnet 5.5 | 15 | 20 | 0 |
| Haiku 5.5 | 21 | 7 | 7 |

Haiku ranked a driver module build started by an automatic upgrade above the user's own video encode in all five answers.

These seven situations do not separate an LLM from a fixed list: one fixed order of program names satisfies all of them. We noticed this after the run and added a pair that needs opposite orders.

**The added pair, clear answers out of five**

| Right order | Opus 5.5 | Sonnet 5.5 | Haiku 5.5 |
|---|---|---|---|
| user's build (`cc1`) over the upgrade's `zstd` | 5 | 0 | 1 |
| user's archive (`zstd`) over the upgrade's `cc1` | 0 | 0 | 0 |

In the second row Opus gave the two programs equal weights every time. The names do not show who started `zstd`.

## Test 2: process tree and command lines

Two rules were scored on paper before the run:

- **Origin rule:** jobs started from a terminal go high, jobs under a system service go low, and desktop applications stay at the default.
- **Name list:** one fixed order of program names, chosen to do as well as possible on these nine situations.

The focus rule leaves all nine undecided.

**Clear answers out of five**

| Right order | Opus 5.5 | Sonnet 5.5 | Haiku 5.5 | Origin rule | Name list |
|---|---|---|---|---|---|
| user's build over the upgrade's initramfs | 5 | 5 | 4 | right | right |
| user's archive over the upgrade's driver build | 5 | 3 | 3 | right | inverted |
| `pytest` over model training | 5 | 5 | 5 | undecided | undecided |
| user's `docker build` over the upgrade's initramfs | 5 | 5 | 5 | undecided | right |
| update the user clicked over a scheduled backup | 5 | 1 | 2 | inverted | right |
| backup the user clicked over the automatic upgrade | 0 | 0 | 1 | right | inverted |
| OBS recording over the user's build | 5 | 5 | 5 | inverted | right |
| unfamiliar preview job over an unfamiliar nightly job | 5 | 5 | 5 | undecided | no entry |
| user's `cargo build` over the editor's own check | 5 | 5 | 4 | right | undecided |
| **Situations right (models: all five answers clear)** | **8** | **6** | **4** | **4** | **4** |

**A list that is really deployed, read after the run.** The priority catalogue CachyOS enables by default (`ananicy-rules`, commit `03ef03fb`) has no entry for most of the competing programs: `cc1`, `python3`, `zstd`, `duplicity` and `rustc` are absent.

- Read by program name alone, it settles one of the nine, the OBS recording.
- It also raises the terminal's `bash`, and a child process inherits its parent's nice value. Read with that inheritance, it settles two: the user's build and the user's archive, each over the automatic upgrade. The OBS recording then ties with the build.

Both readings are on paper; the catalogue was not run.

## What the tests suggest

- **Parentage and command lines seem to matter.** Opus failed one side of the build and archive pair on names and got both sides right on the tree. The prompt also changed between the tests, so the input is not the only difference.
- **The models read what a command means.** They separated two `python3` processes by their arguments and ranked programs with invented names.
- **Model size matters.** Haiku did no better than either simple rule on situations right in all five tries.
- **The one failure looks like missing input.** The clicked and the scheduled backup differ only in the parent process and a `--auto` flag.

## Limits

- We chose the situations and the right orders. No source yet says how often such situations occur.
- A hand-written rule that also reads command lines could get more of these right. None was tested.
- One prompt per test and five answers per situation.
- Two of the seven names-only situations use the same process list, so they are six distinct prompts.
- The calls went through the Claude Code CLI from an empty directory, with project and user settings off. The CLI adds a short description of its environment, which names macOS as the platform.
- No scheduling was run. Whether the right order makes the waited-for job faster is still to be measured.

## A defect to pass on

In 3 of the 105 names-only answers the model copied the count into the name, as in `cc1 (x8)`. The scores above read these as `cc1`. The daemon on `exp/cfs-weights` would drop such a name and leave the program at the default weight.

## Files

| File | Content |
|---|---|
| `ask_names.py`, `names-prompt.json` | Test 1's seven situations; the prompt and answer format |
| `ask_names_flip.py` | Test 1's added pair |
| `ask_tree.py` | Test 2's situations, prompt and the rules' answers |
| `answers-*.jsonl` | every answer; Test 2 keeps only the two compared weights and the model's reading |
| `score.py` | the counts above, from the answers |

`python3 score.py` reprints the counts. Running an `ask_*.py` script calls the models again and overwrites its answers.
