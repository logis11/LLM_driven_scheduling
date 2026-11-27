# The smoke's first part, read for guards and cost alone

- every run finished: True — 1026 progress lines of 1026, 1026 rows in `run-times.csv`, 0 failed, 0 errors
- traces read through the wait check: 1026
- failed guards: 12 — on a run the criterion reads, not exempt: 0
- waits over 30 s: 133 — on a run the criterion reads: 0
- waits in the 15 s to 30 s band on a judging file's runs: 63

## Failed guards

| file | run | guard | criterion | exempt | reason |
|---|---|---|---|---|---|
| `c1-ml-train` | fixed+ostep-slice-100000us  focus | starvation_floor | False | False | editor: max ready_wait 288051371 exceeds 30000000 |
| `c1-transcode` | fixed+ostep-slice-100000us  focus | starvation_floor | False | False | video-editor: max ready_wait 167953453 exceeds 30000000 |
| `c2-p2a@chain-x1.2` | random-1 calibrated focus | starvation_floor | False | False | steam: max ready_wait 59999250 exceeds 30000000 |
| `c2-p2a@chain-x1.4` | random-1 calibrated focus | starvation_floor | False | False | steam: max ready_wait 59996744 exceeds 30000000 |
| `c2-p2b@chain-x1.2` | random-1 calibrated focus | starvation_floor | False | False | steam: max ready_wait 59996185 exceeds 30000000 |
| `c2-p2b@chain-x1.4` | random-1 calibrated focus | starvation_floor | False | False | steam: max ready_wait 59998892 exceeds 30000000 |
| `c3-creation` | fixed+ostep-slice-100000us  focus | starvation_floor | False | False | video-editor: max ready_wait 197331094 exceeds 30000000 |
| `c4-compile` | random-1 calibrated focus | tick_count | False | False | switch into MLFQ at t=30074402 (index 3): hog build.j51.as had not received W_single = 30000 µs by T_end (1594000000); window clipped there; switch into MLFQ at t=30074402 (index 3): hog injected-renderers.1 had not received W_single = 30000 µs by T_end (1594000000); window clipped there; switch into MLFQ at t=30074402 (index 3): hog injected-renderers.3 had not received W_single = 30000 µs by T_end (1594000000); window clipped there |
| `c4-compile` | random-2 calibrated focus | tick_count | False | False | switch into MLFQ at t=60079594 (index 4): hog build.j111.as had not received W_single = 30000 µs by T_end (1594000000); window clipped there |
| `c6-dual` | oracle calibrated focus | provenance_share | False | True | fallback + held share 1 is not below 0.5 |
| `c7-ml-train` | fixed+ostep-slice-100000us  focus | starvation_floor | False | False | editor: max ready_wait 287997272 exceeds 30000000 |
| `c7-transcode` | fixed+ostep-slice-100000us  focus | starvation_floor | False | False | video-editor: max ready_wait 167949276 exceeds 30000000 |

## Waits over 30 s

| file | run | task | kind | s | criterion | in force (s) | placement |
|---|---|---|---|---|---|---|---|
| `c1-ml-train` | fixed+ostep-slice-100000us~focus | editor | ready_done | 288.1 | False | `mlfq-s100000-b100000-q3-x2-cnone` 288.1 | null |
| `c1-ml-train` | fixed+ostep-slice-100000us~focus | editor | ready_done | 261.7 | False | `mlfq-s100000-b100000-q3-x2-cnone` 261.7 | null |
| `c1-ml-train` | fixed+ostep-slice-100000us~focus | editor | ready_done | 230.1 | False | `mlfq-s100000-b100000-q3-x2-cnone` 230.1 | null |
| `c1-ml-train` | fixed+ostep-slice-100000us~focus | editor | ready_done | 215.2 | False | `mlfq-s100000-b100000-q3-x2-cnone` 215.2 | null |
| `c1-ml-train` | fixed+ostep-slice-100000us~focus | editor | ready_done | 149.6 | False | `mlfq-s100000-b100000-q3-x2-cnone` 149.6 | null |
| `c1-ml-train` | fixed+ostep-slice-100000us~focus | hog | ready_done | 62.9 | False | `mlfq-s100000-b100000-q3-x2-cnone` 62.9 | null |
| `c1-ml-train` | fixed+ostep-slice-100000us~focus | editor | ready_done | 60.5 | False | `mlfq-s100000-b100000-q3-x2-cnone` 60.5 | null |
| `c1-ml-train` | fixed+ostep-slice-100000us~focus | hog | ready_done | 43.6 | False | `mlfq-s100000-b100000-q3-x2-cnone` 43.6 | null |
| `c1-ml-train` | fixed+ostep-slice-100000us~focus | hog | ready_done | 35.2 | False | `mlfq-s100000-b100000-q3-x2-cnone` 35.2 | null |
| `c1-ml-train` | fixed+ostep-slice-100000us~focus | editor | ready_done | 33.0 | False | `mlfq-s100000-b100000-q3-x2-cnone` 33.0 | null |
| `c1-transcode` | fixed+ostep-slice-100000us~focus | video-editor | ready_done | 168.0 | False | `mlfq-s100000-b100000-q3-x2-cnone` 168.0 | null |
| `c1-transcode` | fixed+ostep-slice-100000us~focus | video-editor | ready_done | 140.0 | False | `mlfq-s100000-b100000-q3-x2-cnone` 140.0 | null |
| `c1-transcode` | fixed+ostep-slice-100000us~focus | video-editor | ready_done | 128.8 | False | `mlfq-s100000-b100000-q3-x2-cnone` 128.8 | null |
| `c1-transcode` | fixed+ostep-slice-100000us~focus | video-editor | ready_done | 119.1 | False | `mlfq-s100000-b100000-q3-x2-cnone` 119.1 | null |
| `c1-transcode` | fixed+ostep-slice-100000us~focus | video-editor | ready_done | 115.7 | False | `mlfq-s100000-b100000-q3-x2-cnone` 115.7 | null |
| `c1-transcode` | fixed+ostep-slice-100000us~focus | video-editor | ready_done | 96.4 | False | `mlfq-s100000-b100000-q3-x2-cnone` 96.4 | null |
| `c1-transcode` | fixed+ostep-slice-100000us~focus | video-editor | ready_done | 92.6 | False | `mlfq-s100000-b100000-q3-x2-cnone` 92.6 | null |
| `c1-transcode` | fixed+ostep-slice-100000us~focus | video-editor | ready_done | 90.4 | False | `mlfq-s100000-b100000-q3-x2-cnone` 90.4 | null |
| `c1-transcode` | fixed+ostep-slice-100000us~focus | video-editor | ready_done | 72.2 | False | `mlfq-s100000-b100000-q3-x2-cnone` 72.2 | null |
| `c1-transcode` | fixed+ostep-slice-100000us~focus | video-editor | ready_done | 70.7 | False | `mlfq-s100000-b100000-q3-x2-cnone` 70.7 | null |
| `c1-transcode` | fixed+ostep-slice-100000us~focus | video-editor | ready_done | 70.0 | False | `mlfq-s100000-b100000-q3-x2-cnone` 70.0 | null |
| `c1-transcode` | fixed+ostep-slice-100000us~focus | video-editor | ready_done | 64.4 | False | `mlfq-s100000-b100000-q3-x2-cnone` 64.4 | null |
| `c1-transcode` | fixed+ostep-slice-100000us~focus | video-editor | ready_done | 63.7 | False | `mlfq-s100000-b100000-q3-x2-cnone` 63.7 | null |
| `c1-transcode` | fixed+ostep-slice-100000us~focus | video-editor | ready_done | 63.7 | False | `mlfq-s100000-b100000-q3-x2-cnone` 63.7 | null |
| `c1-transcode` | fixed+ostep-slice-100000us~focus | video-editor | ready_done | 60.8 | False | `mlfq-s100000-b100000-q3-x2-cnone` 60.8 | null |
| `c1-transcode` | fixed+ostep-slice-100000us~focus | video-editor | ready_done | 56.6 | False | `mlfq-s100000-b100000-q3-x2-cnone` 56.6 | null |
| `c1-transcode` | fixed+ostep-slice-100000us~focus | video-editor | ready_done | 48.1 | False | `mlfq-s100000-b100000-q3-x2-cnone` 48.1 | null |
| `c1-transcode` | fixed+ostep-slice-100000us~focus | video-editor | ready_done | 40.8 | False | `mlfq-s100000-b100000-q3-x2-cnone` 40.8 | null |
| `c1-transcode` | fixed+ostep-slice-100000us~focus | video-editor | ready_done | 40.8 | False | `mlfq-s100000-b100000-q3-x2-cnone` 40.8 | null |
| `c1-transcode` | fixed+ostep-slice-100000us~focus | video-editor | ready_done | 40.0 | False | `mlfq-s100000-b100000-q3-x2-cnone` 40.0 | null |
| `c1-transcode` | fixed+ostep-slice-100000us~focus | video-editor | ready_done | 39.8 | False | `mlfq-s100000-b100000-q3-x2-cnone` 39.8 | null |
| `c1-transcode` | fixed+ostep-slice-100000us~focus | video-editor | ready_done | 39.3 | False | `mlfq-s100000-b100000-q3-x2-cnone` 39.3 | null |
| `c1-transcode` | fixed+ostep-slice-100000us~focus | video-editor | ready_done | 38.7 | False | `mlfq-s100000-b100000-q3-x2-cnone` 38.7 | null |
| `c1-transcode` | fixed+ostep-slice-100000us~focus | video-editor | ready_done | 37.0 | False | `mlfq-s100000-b100000-q3-x2-cnone` 37.0 | null |
| `c1-transcode` | fixed+ostep-slice-100000us~focus | video-editor | ready_done | 36.8 | False | `mlfq-s100000-b100000-q3-x2-cnone` 36.8 | null |
| `c1-transcode` | fixed+ostep-slice-100000us~focus | video-editor | ready_done | 36.4 | False | `mlfq-s100000-b100000-q3-x2-cnone` 36.4 | null |
| `c1-transcode` | fixed+ostep-slice-100000us~focus | video-editor | ready_done | 34.1 | False | `mlfq-s100000-b100000-q3-x2-cnone` 34.1 | null |
| `c1-transcode` | fixed+ostep-slice-100000us~focus | video-editor | ready_done | 33.9 | False | `mlfq-s100000-b100000-q3-x2-cnone` 33.9 | null |
| `c1-transcode` | fixed+ostep-slice-100000us~focus | video-editor | ready_done | 33.2 | False | `mlfq-s100000-b100000-q3-x2-cnone` 33.2 | null |
| `c1-transcode` | fixed+ostep-slice-100000us~focus | video-editor | ready_done | 33.0 | False | `mlfq-s100000-b100000-q3-x2-cnone` 33.0 | null |
| `c1-transcode` | fixed+ostep-slice-100000us~focus | video-editor | ready_done | 32.6 | False | `mlfq-s100000-b100000-q3-x2-cnone` 32.6 | null |
| `c1-transcode` | fixed+ostep-slice-100000us~focus | video-editor | ready_done | 32.5 | False | `mlfq-s100000-b100000-q3-x2-cnone` 32.5 | null |
| `c1-transcode` | fixed+ostep-slice-100000us~focus | video-editor | ready_done | 32.3 | False | `mlfq-s100000-b100000-q3-x2-cnone` 32.3 | null |
| `c1-transcode` | fixed+ostep-slice-100000us~focus | video-editor | ready_done | 31.9 | False | `mlfq-s100000-b100000-q3-x2-cnone` 31.9 | null |
| `c1-transcode` | fixed+ostep-slice-100000us~focus | video-editor | ready_done | 31.4 | False | `mlfq-s100000-b100000-q3-x2-cnone` 31.4 | null |
| `c1-transcode` | fixed+ostep-slice-100000us~focus | video-editor | ready_done | 30.3 | False | `mlfq-s100000-b100000-q3-x2-cnone` 30.3 | null |
| `c1-transcode` | fixed+ostep-slice-100000us~focus | video-editor | ready_done | 30.1 | False | `mlfq-s100000-b100000-q3-x2-cnone` 30.1 | null |
| `c2-p1a` | fixed+ostep-slice-100000us~focus | editor | ready_open | 38.9 | False | `mlfq-s100000-b100000-q3-x2-cnone` 38.9 | null |
| `c2-p2a@chain-x1.2` | random-1~focus | steam | ready_done | 60.0 | False | `edf-s500-cnone` 60.0, `lottery-s100000-w0.9-cnone` 0.0 | null |
| `c2-p2a@chain-x1.4` | random-1~focus | steam | ready_done | 60.0 | False | `edf-s500-cnone` 60.0, `lottery-s100000-w0.9-cnone` 0.0 | null |
| `c2-p2b@chain-x1.2` | random-1~focus | steam | ready_done | 60.0 | False | `edf-s500-cnone` 60.0, `lottery-s100000-w0.9-cnone` 0.0 | null |
| `c2-p2b@chain-x1.4` | random-1~focus | steam | ready_done | 60.0 | False | `edf-s500-cnone` 60.0, `lottery-s100000-w0.9-cnone` 0.0 | null |
| `c3-creation` | fixed+ostep-slice-100000us~focus | video-editor | ready_done | 197.3 | False | `mlfq-s100000-b100000-q3-x2-cnone` 197.3 | null |
| `c3-creation` | fixed+ostep-slice-100000us~focus | video-editor | ready_done | 195.9 | False | `mlfq-s100000-b100000-q3-x2-cnone` 195.9 | null |
| `c3-creation` | fixed+ostep-slice-100000us~focus | video-editor | ready_done | 135.1 | False | `mlfq-s100000-b100000-q3-x2-cnone` 135.1 | null |
| `c3-creation` | fixed+ostep-slice-100000us~focus | video-editor | ready_done | 113.3 | False | `mlfq-s100000-b100000-q3-x2-cnone` 113.3 | null |
| `c3-creation` | fixed+ostep-slice-100000us~focus | video-editor | ready_done | 107.8 | False | `mlfq-s100000-b100000-q3-x2-cnone` 107.8 | null |
| `c3-creation` | fixed+ostep-slice-100000us~focus | video-editor | ready_done | 106.1 | False | `mlfq-s100000-b100000-q3-x2-cnone` 106.1 | null |
| `c3-creation` | fixed+ostep-slice-100000us~focus | video-editor | ready_done | 90.9 | False | `mlfq-s100000-b100000-q3-x2-cnone` 90.9 | null |
| `c3-creation` | fixed+ostep-slice-100000us~focus | video-editor | ready_done | 88.1 | False | `mlfq-s100000-b100000-q3-x2-cnone` 88.1 | null |
| `c3-creation` | fixed+ostep-slice-100000us~focus | video-editor | ready_done | 78.7 | False | `mlfq-s100000-b100000-q3-x2-cnone` 78.7 | null |
| `c3-creation` | fixed+ostep-slice-100000us~focus | video-editor | ready_done | 68.5 | False | `mlfq-s100000-b100000-q3-x2-cnone` 68.5 | null |
| `c3-creation` | fixed+ostep-slice-100000us~focus | video-editor | ready_done | 68.2 | False | `mlfq-s100000-b100000-q3-x2-cnone` 68.2 | null |
| `c3-creation` | fixed+ostep-slice-100000us~focus | video-editor | ready_done | 67.5 | False | `mlfq-s100000-b100000-q3-x2-cnone` 67.5 | null |
| `c3-creation` | fixed+ostep-slice-100000us~focus | video-editor | ready_done | 63.8 | False | `mlfq-s100000-b100000-q3-x2-cnone` 63.8 | null |
| `c3-creation` | fixed+ostep-slice-100000us~focus | video-editor | ready_done | 59.2 | False | `mlfq-s100000-b100000-q3-x2-cnone` 59.2 | null |
| `c3-creation` | fixed+ostep-slice-100000us~focus | video-editor | ready_done | 59.1 | False | `mlfq-s100000-b100000-q3-x2-cnone` 59.1 | null |
| `c3-creation` | fixed+ostep-slice-100000us~focus | video-editor | ready_done | 53.8 | False | `mlfq-s100000-b100000-q3-x2-cnone` 53.8 | null |
| `c3-creation` | fixed+ostep-slice-100000us~focus | video-editor | ready_done | 52.2 | False | `mlfq-s100000-b100000-q3-x2-cnone` 52.2 | null |
| `c3-creation` | fixed+ostep-slice-100000us~focus | video-editor | ready_done | 50.1 | False | `mlfq-s100000-b100000-q3-x2-cnone` 50.1 | null |
| `c3-creation` | fixed+ostep-slice-100000us~focus | video-editor | ready_done | 50.1 | False | `mlfq-s100000-b100000-q3-x2-cnone` 50.1 | null |
| `c3-creation` | fixed+ostep-slice-100000us~focus | video-editor | ready_done | 48.8 | False | `mlfq-s100000-b100000-q3-x2-cnone` 48.8 | null |
| `c3-creation` | fixed+ostep-slice-100000us~focus | video-editor | ready_done | 45.1 | False | `mlfq-s100000-b100000-q3-x2-cnone` 45.1 | null |
| `c3-creation` | fixed+ostep-slice-100000us~focus | video-editor | ready_done | 44.8 | False | `mlfq-s100000-b100000-q3-x2-cnone` 44.8 | null |
| `c3-creation` | fixed+ostep-slice-100000us~focus | video-editor | ready_done | 43.3 | False | `mlfq-s100000-b100000-q3-x2-cnone` 43.3 | null |
| `c3-creation` | fixed+ostep-slice-100000us~focus | video-editor | ready_done | 41.1 | False | `mlfq-s100000-b100000-q3-x2-cnone` 41.1 | null |
| `c3-creation` | fixed+ostep-slice-100000us~focus | video-editor | ready_done | 40.9 | False | `mlfq-s100000-b100000-q3-x2-cnone` 40.9 | null |
| `c3-creation` | fixed+ostep-slice-100000us~focus | video-editor | ready_done | 40.4 | False | `mlfq-s100000-b100000-q3-x2-cnone` 40.4 | null |
| `c3-creation` | fixed+ostep-slice-100000us~focus | video-editor | ready_done | 39.8 | False | `mlfq-s100000-b100000-q3-x2-cnone` 39.8 | null |
| `c3-creation` | fixed+ostep-slice-100000us~focus | video-editor | ready_done | 39.0 | False | `mlfq-s100000-b100000-q3-x2-cnone` 39.0 | null |
| `c3-creation` | fixed+ostep-slice-100000us~focus | video-editor | ready_done | 38.3 | False | `mlfq-s100000-b100000-q3-x2-cnone` 38.3 | null |
| `c3-creation` | fixed+ostep-slice-100000us~focus | video-editor | ready_done | 36.7 | False | `mlfq-s100000-b100000-q3-x2-cnone` 36.7 | null |
| `c3-creation` | fixed+ostep-slice-100000us~focus | video-editor | ready_done | 35.4 | False | `mlfq-s100000-b100000-q3-x2-cnone` 35.4 | null |
| `c3-creation` | fixed+ostep-slice-100000us~focus | video-editor | ready_done | 34.8 | False | `mlfq-s100000-b100000-q3-x2-cnone` 34.8 | null |
| `c3-creation` | fixed+ostep-slice-100000us~focus | video-editor | ready_done | 34.2 | False | `mlfq-s100000-b100000-q3-x2-cnone` 34.2 | null |
| `c3-creation` | fixed+ostep-slice-100000us~focus | video-editor | ready_done | 31.9 | False | `mlfq-s100000-b100000-q3-x2-cnone` 31.9 | null |
| `c3-creation` | fixed+ostep-slice-100000us~focus | video-editor | ready_done | 31.6 | False | `mlfq-s100000-b100000-q3-x2-cnone` 31.6 | null |
| `c3-creation` | fixed+ostep-slice-100000us~focus | video-editor | ready_done | 31.5 | False | `mlfq-s100000-b100000-q3-x2-cnone` 31.5 | null |
| `c7-ml-train` | fixed+ostep-slice-100000us~focus | editor | ready_done | 288.0 | False | `mlfq-s100000-b100000-q3-x2-cnone` 288.0 | null |
| `c7-ml-train` | fixed+ostep-slice-100000us~focus | editor | ready_done | 261.8 | False | `mlfq-s100000-b100000-q3-x2-cnone` 261.8 | null |
| `c7-ml-train` | fixed+ostep-slice-100000us~focus | editor | ready_done | 230.2 | False | `mlfq-s100000-b100000-q3-x2-cnone` 230.2 | null |
| `c7-ml-train` | fixed+ostep-slice-100000us~focus | editor | ready_done | 215.3 | False | `mlfq-s100000-b100000-q3-x2-cnone` 215.3 | null |
| `c7-ml-train` | fixed+ostep-slice-100000us~focus | editor | ready_done | 60.5 | False | `mlfq-s100000-b100000-q3-x2-cnone` 60.5 | null |
| `c7-ml-train` | fixed+ostep-slice-100000us~focus | hog | ready_done | 44.2 | False | `mlfq-s100000-b100000-q3-x2-cnone` 44.2 | null |
| `c7-ml-train` | fixed+ostep-slice-100000us~focus | hog | ready_done | 34.9 | False | `mlfq-s100000-b100000-q3-x2-cnone` 34.9 | null |
| `c7-ml-train` | fixed+ostep-slice-100000us~focus | editor | ready_done | 33.0 | False | `mlfq-s100000-b100000-q3-x2-cnone` 33.0 | null |
| `c7-ml-train` | fixed+ostep-slice-100000us~focus | hog | ready_done | 31.5 | False | `mlfq-s100000-b100000-q3-x2-cnone` 31.5 | null |
| `c7-transcode` | fixed+ostep-slice-100000us~focus | video-editor | ready_done | 167.9 | False | `mlfq-s100000-b100000-q3-x2-cnone` 167.9 | null |
| `c7-transcode` | fixed+ostep-slice-100000us~focus | video-editor | ready_done | 140.0 | False | `mlfq-s100000-b100000-q3-x2-cnone` 140.0 | null |
| `c7-transcode` | fixed+ostep-slice-100000us~focus | video-editor | ready_done | 128.8 | False | `mlfq-s100000-b100000-q3-x2-cnone` 128.8 | null |
| `c7-transcode` | fixed+ostep-slice-100000us~focus | video-editor | ready_done | 119.0 | False | `mlfq-s100000-b100000-q3-x2-cnone` 119.0 | null |
| `c7-transcode` | fixed+ostep-slice-100000us~focus | video-editor | ready_done | 115.7 | False | `mlfq-s100000-b100000-q3-x2-cnone` 115.7 | null |
| `c7-transcode` | fixed+ostep-slice-100000us~focus | video-editor | ready_done | 96.4 | False | `mlfq-s100000-b100000-q3-x2-cnone` 96.4 | null |
| `c7-transcode` | fixed+ostep-slice-100000us~focus | video-editor | ready_done | 92.5 | False | `mlfq-s100000-b100000-q3-x2-cnone` 92.5 | null |
| `c7-transcode` | fixed+ostep-slice-100000us~focus | video-editor | ready_done | 90.4 | False | `mlfq-s100000-b100000-q3-x2-cnone` 90.4 | null |
| `c7-transcode` | fixed+ostep-slice-100000us~focus | video-editor | ready_done | 70.7 | False | `mlfq-s100000-b100000-q3-x2-cnone` 70.7 | null |
| `c7-transcode` | fixed+ostep-slice-100000us~focus | video-editor | ready_done | 70.0 | False | `mlfq-s100000-b100000-q3-x2-cnone` 70.0 | null |
| `c7-transcode` | fixed+ostep-slice-100000us~focus | video-editor | ready_done | 64.4 | False | `mlfq-s100000-b100000-q3-x2-cnone` 64.4 | null |
| `c7-transcode` | fixed+ostep-slice-100000us~focus | video-editor | ready_done | 63.7 | False | `mlfq-s100000-b100000-q3-x2-cnone` 63.7 | null |
| `c7-transcode` | fixed+ostep-slice-100000us~focus | video-editor | ready_done | 63.7 | False | `mlfq-s100000-b100000-q3-x2-cnone` 63.7 | null |
| `c7-transcode` | fixed+ostep-slice-100000us~focus | video-editor | ready_done | 60.6 | False | `mlfq-s100000-b100000-q3-x2-cnone` 60.6 | null |
| `c7-transcode` | fixed+ostep-slice-100000us~focus | video-editor | ready_done | 56.6 | False | `mlfq-s100000-b100000-q3-x2-cnone` 56.6 | null |
| `c7-transcode` | fixed+ostep-slice-100000us~focus | video-editor | ready_done | 48.1 | False | `mlfq-s100000-b100000-q3-x2-cnone` 48.1 | null |
| `c7-transcode` | fixed+ostep-slice-100000us~focus | video-editor | ready_done | 40.8 | False | `mlfq-s100000-b100000-q3-x2-cnone` 40.8 | null |
| `c7-transcode` | fixed+ostep-slice-100000us~focus | video-editor | ready_done | 40.2 | False | `mlfq-s100000-b100000-q3-x2-cnone` 40.2 | null |
| `c7-transcode` | fixed+ostep-slice-100000us~focus | video-editor | ready_done | 40.0 | False | `mlfq-s100000-b100000-q3-x2-cnone` 40.0 | null |
| `c7-transcode` | fixed+ostep-slice-100000us~focus | video-editor | ready_done | 39.8 | False | `mlfq-s100000-b100000-q3-x2-cnone` 39.8 | null |
| `c7-transcode` | fixed+ostep-slice-100000us~focus | video-editor | ready_done | 39.3 | False | `mlfq-s100000-b100000-q3-x2-cnone` 39.3 | null |
| `c7-transcode` | fixed+ostep-slice-100000us~focus | video-editor | ready_done | 38.7 | False | `mlfq-s100000-b100000-q3-x2-cnone` 38.7 | null |
| `c7-transcode` | fixed+ostep-slice-100000us~focus | video-editor | ready_done | 37.0 | False | `mlfq-s100000-b100000-q3-x2-cnone` 37.0 | null |
| `c7-transcode` | fixed+ostep-slice-100000us~focus | video-editor | ready_done | 36.8 | False | `mlfq-s100000-b100000-q3-x2-cnone` 36.8 | null |
| `c7-transcode` | fixed+ostep-slice-100000us~focus | video-editor | ready_done | 36.4 | False | `mlfq-s100000-b100000-q3-x2-cnone` 36.4 | null |
| `c7-transcode` | fixed+ostep-slice-100000us~focus | video-editor | ready_done | 34.2 | False | `mlfq-s100000-b100000-q3-x2-cnone` 34.2 | null |
| `c7-transcode` | fixed+ostep-slice-100000us~focus | video-editor | ready_done | 33.9 | False | `mlfq-s100000-b100000-q3-x2-cnone` 33.9 | null |
| `c7-transcode` | fixed+ostep-slice-100000us~focus | video-editor | ready_done | 33.2 | False | `mlfq-s100000-b100000-q3-x2-cnone` 33.2 | null |
| `c7-transcode` | fixed+ostep-slice-100000us~focus | video-editor | ready_done | 33.0 | False | `mlfq-s100000-b100000-q3-x2-cnone` 33.0 | null |
| `c7-transcode` | fixed+ostep-slice-100000us~focus | video-editor | ready_done | 32.6 | False | `mlfq-s100000-b100000-q3-x2-cnone` 32.6 | null |
| `c7-transcode` | fixed+ostep-slice-100000us~focus | video-editor | ready_done | 32.3 | False | `mlfq-s100000-b100000-q3-x2-cnone` 32.3 | null |
| `c7-transcode` | fixed+ostep-slice-100000us~focus | video-editor | ready_done | 32.3 | False | `mlfq-s100000-b100000-q3-x2-cnone` 32.3 | null |
| `c7-transcode` | fixed+ostep-slice-100000us~focus | video-editor | ready_done | 31.9 | False | `mlfq-s100000-b100000-q3-x2-cnone` 31.9 | null |
| `c7-transcode` | fixed+ostep-slice-100000us~focus | video-editor | ready_done | 31.4 | False | `mlfq-s100000-b100000-q3-x2-cnone` 31.4 | null |
| `c7-transcode` | fixed+ostep-slice-100000us~focus | video-editor | ready_done | 30.3 | False | `mlfq-s100000-b100000-q3-x2-cnone` 30.3 | null |
| `c7-transcode` | fixed+ostep-slice-100000us~focus | video-editor | ready_done | 30.2 | False | `mlfq-s100000-b100000-q3-x2-cnone` 30.2 | null |

## The 15 s to 30 s band on the judging files' runs

| file | run | task | kind | s | in force (s) |
|---|---|---|---|---|---|
| `c1-compile` | oracle~focus | build.j2770.rm | ready_done | 15.6 | `lottery-s100000-w0.9-cnone` 15.6 |
| `c1-compile` | oracle~focus | build.j2777.cc1 | ready_done | 15.5 | `lottery-s100000-w0.9-cnone` 15.5 |
| `c1-compile` | random-1~focus | build.j2770.rm | ready_done | 15.6 | `lottery-s100000-w0.9-cnone` 15.6 |
| `c1-compile` | random-1~focus | build.j2777.cc1 | ready_done | 15.5 | `lottery-s100000-w0.9-cnone` 15.5 |
| `c1-compile` | random-2~focus | build.j2770.rm | ready_done | 15.6 | `lottery-s100000-w0.9-cnone` 15.6 |
| `c1-compile` | random-2~focus | build.j2777.cc1 | ready_done | 15.5 | `lottery-s100000-w0.9-cnone` 15.5 |
| `c1-ml-train` | fixed+ostep-slice-100000us~focus | editor | ready_done | 28.3 | `mlfq-s100000-b100000-q3-x2-cnone` 28.3 |
| `c1-ml-train` | fixed+ostep-slice-100000us~focus | editor | ready_done | 22.3 | `mlfq-s100000-b100000-q3-x2-cnone` 22.3 |
| `c1-ml-train` | fixed+ostep-slice-100000us~focus | hog | ready_done | 22.1 | `mlfq-s100000-b100000-q3-x2-cnone` 22.1 |
| `c1-ml-train` | fixed+ostep-slice-100000us~focus | editor | ready_done | 20.4 | `mlfq-s100000-b100000-q3-x2-cnone` 20.4 |
| `c1-ml-train` | fixed+ostep-slice-100000us~focus | editor | ready_done | 18.5 | `mlfq-s100000-b100000-q3-x2-cnone` 18.5 |
| `c1-ml-train` | fixed+ostep-slice-100000us~focus | editor | ready_done | 18.5 | `mlfq-s100000-b100000-q3-x2-cnone` 18.5 |
| `c1-transcode` | fixed+ostep-slice-100000us~focus | video-editor | ready_done | 26.5 | `mlfq-s100000-b100000-q3-x2-cnone` 26.5 |
| `c1-transcode` | fixed+ostep-slice-100000us~focus | video-editor | ready_done | 26.3 | `mlfq-s100000-b100000-q3-x2-cnone` 26.3 |
| `c1-transcode` | fixed+ostep-slice-100000us~focus | video-editor | ready_done | 26.2 | `mlfq-s100000-b100000-q3-x2-cnone` 26.2 |
| `c1-transcode` | fixed+ostep-slice-100000us~focus | video-editor | ready_done | 25.8 | `mlfq-s100000-b100000-q3-x2-cnone` 25.8 |
| `c1-transcode` | fixed+ostep-slice-100000us~focus | video-editor | ready_done | 24.9 | `mlfq-s100000-b100000-q3-x2-cnone` 24.9 |
| `c1-transcode` | fixed+ostep-slice-100000us~focus | video-editor | ready_done | 24.9 | `mlfq-s100000-b100000-q3-x2-cnone` 24.9 |
| `c1-transcode` | fixed+ostep-slice-100000us~focus | video-editor | ready_done | 23.9 | `mlfq-s100000-b100000-q3-x2-cnone` 23.9 |
| `c1-transcode` | fixed+ostep-slice-100000us~focus | video-editor | ready_done | 22.1 | `mlfq-s100000-b100000-q3-x2-cnone` 22.1 |
| `c1-transcode` | fixed+ostep-slice-100000us~focus | video-editor | ready_done | 21.4 | `mlfq-s100000-b100000-q3-x2-cnone` 21.4 |
| `c1-transcode` | fixed+ostep-slice-100000us~focus | video-editor | ready_done | 21.3 | `mlfq-s100000-b100000-q3-x2-cnone` 21.3 |
| `c1-transcode` | fixed+ostep-slice-100000us~focus | video-editor | ready_done | 21.2 | `mlfq-s100000-b100000-q3-x2-cnone` 21.2 |
| `c1-transcode` | fixed+ostep-slice-100000us~focus | video-editor | ready_done | 21.0 | `mlfq-s100000-b100000-q3-x2-cnone` 21.0 |
| `c1-transcode` | fixed+ostep-slice-100000us~focus | video-editor | ready_done | 20.8 | `mlfq-s100000-b100000-q3-x2-cnone` 20.8 |
| `c1-transcode` | fixed+ostep-slice-100000us~focus | video-editor | ready_done | 18.3 | `mlfq-s100000-b100000-q3-x2-cnone` 18.3 |
| `c1-transcode` | fixed+ostep-slice-100000us~focus | video-editor | ready_done | 18.0 | `mlfq-s100000-b100000-q3-x2-cnone` 18.0 |
| `c1-transcode` | fixed+ostep-slice-100000us~focus | video-editor | ready_done | 18.0 | `mlfq-s100000-b100000-q3-x2-cnone` 18.0 |
| `c1-transcode` | fixed+ostep-slice-100000us~focus | video-editor | ready_done | 17.8 | `mlfq-s100000-b100000-q3-x2-cnone` 17.8 |
| `c1-transcode` | fixed+ostep-slice-100000us~focus | video-editor | ready_done | 17.6 | `mlfq-s100000-b100000-q3-x2-cnone` 17.6 |
| `c1-transcode` | fixed+ostep-slice-100000us~focus | video-editor | ready_done | 16.8 | `mlfq-s100000-b100000-q3-x2-cnone` 16.8 |
| `c1-transcode` | fixed+ostep-slice-100000us~focus | video-editor | ready_done | 16.7 | `mlfq-s100000-b100000-q3-x2-cnone` 16.7 |
| `c1-transcode` | fixed+ostep-slice-100000us~focus | video-editor | ready_done | 16.2 | `mlfq-s100000-b100000-q3-x2-cnone` 16.2 |
| `c1-transcode` | fixed+ostep-slice-100000us~focus | video-editor | ready_done | 16.0 | `mlfq-s100000-b100000-q3-x2-cnone` 16.0 |
| `c1-transcode` | fixed+ostep-slice-100000us~focus | video-editor | ready_done | 15.0 | `mlfq-s100000-b100000-q3-x2-cnone` 15.0 |
| `c7-ml-train` | fixed+ostep-slice-100000us~focus | editor | ready_done | 28.3 | `mlfq-s100000-b100000-q3-x2-cnone` 28.3 |
| `c7-ml-train` | fixed+ostep-slice-100000us~focus | hog | ready_done | 22.6 | `mlfq-s100000-b100000-q3-x2-cnone` 22.6 |
| `c7-ml-train` | fixed+ostep-slice-100000us~focus | editor | ready_done | 22.3 | `mlfq-s100000-b100000-q3-x2-cnone` 22.3 |
| `c7-ml-train` | fixed+ostep-slice-100000us~focus | editor | ready_done | 20.4 | `mlfq-s100000-b100000-q3-x2-cnone` 20.4 |
| `c7-ml-train` | fixed+ostep-slice-100000us~focus | editor | ready_done | 18.5 | `mlfq-s100000-b100000-q3-x2-cnone` 18.5 |
| `c7-ml-train` | fixed+ostep-slice-100000us~focus | editor | ready_done | 18.5 | `mlfq-s100000-b100000-q3-x2-cnone` 18.5 |
| `c7-transcode` | fixed+ostep-slice-100000us~focus | video-editor | ready_done | 26.6 | `mlfq-s100000-b100000-q3-x2-cnone` 26.6 |
| `c7-transcode` | fixed+ostep-slice-100000us~focus | video-editor | ready_done | 26.5 | `mlfq-s100000-b100000-q3-x2-cnone` 26.5 |
| `c7-transcode` | fixed+ostep-slice-100000us~focus | video-editor | ready_done | 26.2 | `mlfq-s100000-b100000-q3-x2-cnone` 26.2 |
| `c7-transcode` | fixed+ostep-slice-100000us~focus | video-editor | ready_done | 25.8 | `mlfq-s100000-b100000-q3-x2-cnone` 25.8 |
| `c7-transcode` | fixed+ostep-slice-100000us~focus | video-editor | ready_done | 24.9 | `mlfq-s100000-b100000-q3-x2-cnone` 24.9 |
| `c7-transcode` | fixed+ostep-slice-100000us~focus | video-editor | ready_done | 22.2 | `mlfq-s100000-b100000-q3-x2-cnone` 22.2 |
| `c7-transcode` | fixed+ostep-slice-100000us~focus | video-editor | ready_done | 21.4 | `mlfq-s100000-b100000-q3-x2-cnone` 21.4 |
| `c7-transcode` | fixed+ostep-slice-100000us~focus | video-editor | ready_done | 21.3 | `mlfq-s100000-b100000-q3-x2-cnone` 21.3 |
| `c7-transcode` | fixed+ostep-slice-100000us~focus | video-editor | ready_done | 21.2 | `mlfq-s100000-b100000-q3-x2-cnone` 21.2 |
| `c7-transcode` | fixed+ostep-slice-100000us~focus | video-editor | ready_done | 21.0 | `mlfq-s100000-b100000-q3-x2-cnone` 21.0 |
| `c7-transcode` | fixed+ostep-slice-100000us~focus | video-editor | ready_done | 20.8 | `mlfq-s100000-b100000-q3-x2-cnone` 20.8 |
| `c7-transcode` | fixed+ostep-slice-100000us~focus | video-editor | ready_done | 18.3 | `mlfq-s100000-b100000-q3-x2-cnone` 18.3 |
| `c7-transcode` | fixed+ostep-slice-100000us~focus | video-editor | ready_done | 18.0 | `mlfq-s100000-b100000-q3-x2-cnone` 18.0 |
| `c7-transcode` | fixed+ostep-slice-100000us~focus | video-editor | ready_done | 18.0 | `mlfq-s100000-b100000-q3-x2-cnone` 18.0 |
| `c7-transcode` | fixed+ostep-slice-100000us~focus | video-editor | ready_done | 17.8 | `mlfq-s100000-b100000-q3-x2-cnone` 17.8 |
| `c7-transcode` | fixed+ostep-slice-100000us~focus | video-editor | ready_done | 17.6 | `mlfq-s100000-b100000-q3-x2-cnone` 17.6 |
| `c7-transcode` | fixed+ostep-slice-100000us~focus | video-editor | ready_done | 16.8 | `mlfq-s100000-b100000-q3-x2-cnone` 16.8 |
| `c7-transcode` | fixed+ostep-slice-100000us~focus | video-editor | ready_done | 16.7 | `mlfq-s100000-b100000-q3-x2-cnone` 16.7 |
| `c7-transcode` | fixed+ostep-slice-100000us~focus | batch | ready_done | 16.3 | `mlfq-s100000-b100000-q3-x2-cnone` 16.3 |
| `c7-transcode` | fixed+ostep-slice-100000us~focus | video-editor | ready_done | 16.2 | `mlfq-s100000-b100000-q3-x2-cnone` 16.2 |
| `c7-transcode` | fixed+ostep-slice-100000us~focus | video-editor | ready_done | 15.9 | `mlfq-s100000-b100000-q3-x2-cnone` 15.9 |
| `c7-transcode` | fixed+ostep-slice-100000us~focus | video-editor | ready_done | 15.0 | `mlfq-s100000-b100000-q3-x2-cnone` 15.0 |

