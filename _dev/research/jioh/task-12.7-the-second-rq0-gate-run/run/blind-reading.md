# The blind reading

- read 2026-11-29T07:16:34+0900: 13668 runs, 1938 the criterion reads
- **outcome: answered** — settled by `docs/memos/2026-11-27-the-compile-wait-and-the-starvation-net.md`
- findings: 0 non-exempt failed guard(s) on the criterion's runs, 0 wait(s) not clear, 25 `ready_done` wait(s) of 15 s to 30 s
- outside the findings: 139 failed guard row(s), 4619 wait(s) at or over 15 s
- seconds: guards 0.2, waits 3032.4

## `ready_done` waits of 15 s to 30 s (decision 8)

| file | task | configuration | waits | runs | s |
|---|---|---|---|---|---|
| `c1-compile` | `build.j2445.as` | `lottery-s50000-w0.9-cnone` | 1 | random-99~focus | 16.9 |
| `c1-compile` | `build.j2770.rm` | `lottery-s100000-w0.9-cnone` | 12 | oracle~focus, random-16~focus, random-1~focus, random-23~focus, random-2~focus, random-31~focus, … (12 runs) | 15.6 |
| `c1-compile` | `build.j2777.cc1` | `lottery-s100000-w0.9-cnone` | 12 | oracle~focus, random-16~focus, random-1~focus, random-23~focus, random-2~focus, random-31~focus, … (12 runs) | 15.5 |

Each wait with its run, start and end: `blind-reading.json`, `findings.ready_done_15_30s`.

## Failed guard rows outside the findings

| guard | exempt | rows | files |
|---|---|---|---|
| provenance_share | exempt | 1 | `c6-dual` |
| starvation_floor | not exempt | 73 | `c1-ml-train`, `c1-transcode`, `c2-p2a@chain-x1.2`, `c2-p2a@chain-x1.4`, `c2-p2b@chain-x1.2`, `c2-p2b@chain-x1.4`, `c3-creation`, `c3-evening`, `c6-dual`, `c7-ml-train`, `c7-transcode` |
| tick_count | not exempt | 65 | `c4-compile`, `c6-dual` |

## Waits at or over 15 s outside the findings

| file | kind | over 30 s | waits |
|---|---|---|---|
| `c1-compile@corner-high` | ready_done | False | 24 |
| `c1-compile@corner-low` | ready_done | False | 14 |
| `c1-compile@venue-x1.25` | ready_done | False | 72 |
| `c1-ml-train` | ready_done | False | 6 |
| `c1-ml-train` | ready_done | True | 10 |
| `c1-transcode` | ready_done | False | 23 |
| `c1-transcode` | ready_done | True | 37 |
| `c2-p1a` | ready_open | True | 1 |
| `c2-p2a@chain-x1.2` | ready_done | False | 10 |
| `c2-p2a@chain-x1.2` | ready_done | True | 7 |
| `c2-p2a@chain-x1.2` | ready_open | False | 8 |
| `c2-p2a@chain-x1.4` | preempt_done | False | 3 |
| `c2-p2a@chain-x1.4` | ready_done | False | 16 |
| `c2-p2a@chain-x1.4` | ready_done | True | 7 |
| `c2-p2a@chain-x1.4` | ready_open | False | 8 |
| `c2-p2b@chain-x1.2` | ready_done | False | 11 |
| `c2-p2b@chain-x1.2` | ready_done | True | 7 |
| `c2-p2b@chain-x1.2` | ready_open | False | 9 |
| `c2-p2b@chain-x1.4` | preempt_done | False | 3 |
| `c2-p2b@chain-x1.4` | ready_done | False | 18 |
| `c2-p2b@chain-x1.4` | ready_done | True | 7 |
| `c2-p2b@chain-x1.4` | ready_open | False | 9 |
| `c3-creation` | ready_done | False | 14 |
| `c3-creation` | ready_done | True | 36 |
| `c3-evening` | ready_done | True | 9 |
| `c3-evening` | ready_open | True | 9 |
| `c4-compile` | ready_done | False | 28 |
| `c6-dual` | preempt_done | False | 1660 |
| `c6-dual` | preempt_done | True | 106 |
| `c6-dual` | ready_done | False | 1822 |
| `c6-dual` | ready_done | True | 515 |
| `c6-spoof` | ready_done | False | 5 |
| `c7-gaming@chain-x1.2` | ready_done | False | 8 |
| `c7-gaming@chain-x1.2` | ready_open | False | 8 |
| `c7-gaming@chain-x1.4` | ready_done | False | 8 |
| `c7-gaming@chain-x1.4` | ready_open | False | 8 |
| `c7-ml-train` | ready_done | False | 6 |
| `c7-ml-train` | ready_done | True | 9 |
| `c7-transcode` | ready_done | False | 22 |
| `c7-transcode` | ready_done | True | 36 |

