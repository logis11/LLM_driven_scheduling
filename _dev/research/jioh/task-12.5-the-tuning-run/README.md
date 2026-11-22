# 12.5 — the tuning run and the freeze: working folder

Spec: `_dev/docs/spec/jioh/task-12.5-the-tuning-run-and-the-freeze.md`.

| file | what |
|---|---|
| `tuning_run.py` | the tuning run's launcher: `start` from a clean main, `restart` after a machine cause, `redo` after a program defect's fix, `status`; the tool under `caffeinate`, its copies to `harness/experiments/calibrated-table-tuning/` and the table at its path |
| `run/` | `starts.jsonl` and `stops.jsonl`, every launch and stop with its commit and the hashes of what the restart stamp covers |
| `rehearsal.py` | decision 6's rehearsal over a stand-in: a scratch copy of the procedure, 32 draw-1 files with two modes tuned, a 14-point grid; read for exit codes and files, its output discarded |
| `pair-review/frame.py` | the pair review's frame from decision 10's sources: per pair of the three lists the two rows' composed configurations, the values that differ, every scored term on each row with its weight, judging status and keystrokes; decision 11's count by the second RQ0 gate spec's own reader; with `--record`, the tuned points. Checked on the prior table: 8 distinct configurations, no judging file on one configuration, the prior review's knob column and keystroke counts. Its output goes to `pair-review/out/`, not committed |
| `pair-review/rules.md` | the draft of the review's rules: what each knob of a tuned row can reach by the executor's rules, the prior review's findings a judgement may rest on, and the judgement per pair |
