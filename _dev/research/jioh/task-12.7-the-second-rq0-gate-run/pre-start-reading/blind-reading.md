# The blind reading

- read 2026-11-27T18:30:34+0900: 1026 runs, 76 the criterion reads
- **outcome: answered** — settled by `docs/memos/2026-11-27-the-compile-wait-and-the-starvation-net.md`
- findings: 0 non-exempt failed guard(s) on the criterion's runs, 0 wait(s) not clear, 6 `ready_done` wait(s) of 15 s to 30 s
- outside the findings: 12 failed guard row(s), 293 wait(s) at or over 15 s
- seconds: guards 0.0, waits 402.9

## `ready_done` waits of 15 s to 30 s (decision 8)

| file | task | configuration | waits | runs | s |
|---|---|---|---|---|---|
| `c1-compile` | `build.j2770.rm` | `lottery-s100000-w0.9-cnone` | 3 | oracle~focus, random-1~focus, random-2~focus | 15.6 |
| `c1-compile` | `build.j2777.cc1` | `lottery-s100000-w0.9-cnone` | 3 | oracle~focus, random-1~focus, random-2~focus | 15.5 |

Each wait with its run, start and end: `blind-reading.json`, `findings.ready_done_15_30s`.

## Failed guard rows outside the findings

| guard | exempt | rows | files |
|---|---|---|---|
| provenance_share | exempt | 1 | `c6-dual` |
| starvation_floor | not exempt | 9 | `c1-ml-train`, `c1-transcode`, `c2-p2a@chain-x1.2`, `c2-p2a@chain-x1.4`, `c2-p2b@chain-x1.2`, `c2-p2b@chain-x1.4`, `c3-creation`, `c7-ml-train`, `c7-transcode` |
| tick_count | not exempt | 2 | `c4-compile` |

## Waits at or over 15 s outside the findings

| file | kind | over 30 s | waits |
|---|---|---|---|
| `c1-compile@corner-high` | ready_done | False | 6 |
| `c1-compile@corner-low` | ready_done | False | 3 |
| `c1-compile@venue-x1.25` | ready_done | False | 18 |
| `c1-ml-train` | ready_done | False | 6 |
| `c1-ml-train` | ready_done | True | 10 |
| `c1-transcode` | ready_done | False | 23 |
| `c1-transcode` | ready_done | True | 37 |
| `c2-p1a` | ready_open | True | 1 |
| `c2-p2a@chain-x1.2` | ready_done | True | 1 |
| `c2-p2a@chain-x1.4` | ready_done | True | 1 |
| `c2-p2b@chain-x1.2` | ready_done | False | 1 |
| `c2-p2b@chain-x1.2` | ready_done | True | 1 |
| `c2-p2b@chain-x1.2` | ready_open | False | 1 |
| `c2-p2b@chain-x1.4` | ready_done | False | 2 |
| `c2-p2b@chain-x1.4` | ready_done | True | 1 |
| `c2-p2b@chain-x1.4` | ready_open | False | 1 |
| `c3-creation` | ready_done | False | 14 |
| `c3-creation` | ready_done | True | 36 |
| `c4-compile` | ready_done | False | 1 |
| `c6-dual` | ready_done | False | 43 |
| `c6-spoof` | ready_done | False | 5 |
| `c7-gaming@chain-x1.2` | ready_done | False | 2 |
| `c7-gaming@chain-x1.2` | ready_open | False | 2 |
| `c7-gaming@chain-x1.4` | ready_done | False | 2 |
| `c7-gaming@chain-x1.4` | ready_open | False | 2 |
| `c7-ml-train` | ready_done | False | 6 |
| `c7-ml-train` | ready_done | True | 9 |
| `c7-transcode` | ready_done | False | 22 |
| `c7-transcode` | ready_done | True | 36 |

