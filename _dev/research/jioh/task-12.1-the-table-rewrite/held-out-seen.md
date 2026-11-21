# What was seen on the held-out files

The list 12.1 hands sub-task 12.2 (12.1 spec, decision 2): what was seen on the held-out files beyond the prior table's own results. No rule of `prior-from-reasons.yaml` cites any of it, no trace of a held-out file gets a new reading, and no sentence of the table quotes a measurement from one.

The held-out files: the nine judging files the configuration search did not run — `c2-p1a`, `c2-p2a`, `c2-p2b`, `c2-p3a`, `c1-compile`, `c1-ml-train`, `c7-browsing`, `c7-office`, `c7-meeting` — their 47 variant files and `c2-p2a-idle`, 57 in all (`allowed-files.json`, `held_out`).

| what | where | on which held-out files |
|---|---|---|
| The five counterfactuals of the degraded-oracle case table: case 1, `c1-compile`'s share and cap at 0.95; case 2, `c1-ml-train`'s share and cap at 0.95; case 5, `c2-p3a`'s share and cap at 0.95; case 12, `c2-p3a`'s LOTTERY quantum at 7 ms; case 11, `c2-p1a`'s LOTTERY quantum at 7 ms — each with its mechanism reading | `_dev/research/jioh/task-11.2-the-degraded-oracle/cases.md`; `counterfactual/<file>/` there | `c1-compile`, `c1-ml-train`, `c2-p3a`, `c2-p1a` |
| The boot-default sweep: `fixed` under the ten alternative boot defaults, the slices 500 µs to 100,000 µs | `runs/rq0-gate/<file>/fixed+ostep-slice-<slice>us~<telemetry>/`; scored in `runs/rq0-gate/post-hoc/scores.csv` | the nine judging files |
| The cap band: `oracle` and `random` under `prior-floor-0.2.yaml`, `prior-floor-0.333.yaml` and `prior-floor-0.5.yaml` | `runs/rq0-gate/<file>/oracle@floor-<cap>~<telemetry>/`, `random-<seed>@floor-<cap>~<telemetry>/` | the nine judging files |
| The `random` seeds: 100 seeds each drawing a row uniformly from the 32 | `runs/rq0-gate/<file>/random-<seed>~<telemetry>/`; again on `simulator@841dc81131cb` in the 11.2 rerun (`runs/rq0-gate-rerun/`) and on the second bless in 11.3's closing (`runs/rq0-gate-11-3-current/`, `c1-ml-train` and `c2-p1a`) | the nine judging files |
