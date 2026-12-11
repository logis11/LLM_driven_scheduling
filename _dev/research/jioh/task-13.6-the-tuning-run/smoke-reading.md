# 13.6 — the smoke's reading

160 runs under the boot default in 662.7 s wall; read for guards, waits and cost alone, no term opened.

- **Decision 5's stop**: does not hold — 0 scored file(s) with a failed guard, 0 with a wait over 30 s.
- **Waits between 15 s and 30 s** (to 인경민 in the memo): none.
- **Decision 3's projection**: 122850 runs, 1879605 run-seconds at the boot default's times (25 heavy files); at 4 workers and 3 heavy worker(s) about 137.0 h wall against 80 h — over; 1065867894 bytes kept.
- **Memory**: 4 light workers at 945 MB and 3 heavy at 3709 MB (heavy at 50 MB and over, 25 files) — about 14907 MB at once against the machine's 16384 MB.

## Decision 3: the execution changes, read from the smoke's per-file times and peaks

Each pool's workers held at its largest file's peak at once (the smoke's `peak_rss_mb`, the runner and the programs it
starts together), each scored file's one run standing for its 819 further points, two pools as the runner has them.
Heavy pool at 50 MB: 25 files, 1,479,360 run-seconds; the light pool 400,245.

| heavy threshold | light workers | heavy workers | memory at once | wall |
|---|---|---|---|---|
| 50 MB (the smoke's) | 4 | 3 | 14,907 MB | 137.0 h |
| 60 MB | 2 | 3 | 14,371 MB | 130.9 h |
| 150 MB | 3 | 2 | 15,656 MB | 106.0 h |
| 50 MB | 1 | 4 | 15,781 MB | 111.2 h |
| 190 MB | 4 | 1 | 15,961 MB | 114.1 h |

The best within the smoke's own envelope (14,907 MB) is 130.9 h; within the machine's 16,384 MB, 106.0 h. Still over
80 h: the run does not launch and the projection goes to 인지오 (decision 3). The first tuning run ended at 45 h 30 min
against its smoke's projection of about 41 h.
