"""Rule B2 on the corrected files (13.4 spec, decision 4): the periodic class the simulator computes against what the
harness scores as a job.

The batch-class memo's §3: "The periodic class is exactly the set EDF treats as its deadline class, and exactly what the
harness calls a chain, so the three definitions coincide." Read on every corrected core and tuning file, with no run:

  - the simulator's periodic class (rule B2, simulator/src/sim.cpp `classify_periodic`): every task with a TIMER and
    every task reachable from one through WAKE targets — EDF's deadline class, the tasks whose `deadline()` is defined;
  - the harness's chains (docs/harness/metrics.md §3, harness/tools/harness/reader.py): each TIMER head and the tasks
    the stages before it wake, a replayed thread never a chain's member;
  - the harness's scored jobs (the scoring spec's `job` terms; metrics doc §6.2): a chain head's, or a replayed periodic
    entry's, whose jobs are its reference thread's cycles on `cycle:<thread>` (13.3 changelog D22).

    python3 -I periodic_class.py --out periodic/ [--workers N]

Writes `periodic/periodic.csv`, one row per file: the periodic tasks and how many are on a chain, the scored jobs and
the tasks they rest on, each scored job's tasks the simulator does not hold periodic, and each periodic task on no
scored chain or job."""

import argparse
import pathlib
import sys
from concurrent.futures import ProcessPoolExecutor

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import paths  # noqa: E402

FIELDS = ("workload_id", "core", "periodic", "on_a_chain", "scored_jobs", "job_tasks", "job_not_periodic",
          "periodic_on_no_scored_job", "chains")


def analyse(job):
    wid, path, core = job
    f = paths.load(path)
    spec = paths.scoring_spec()
    per = paths.periodic(f)
    ch = paths.chains(f)
    on_chain = {t for c in ch for t in c}
    apps = paths.apps(f)
    jobs, job_tasks = [], set()
    for term in paths.terms_of(spec, wid, core):
        if term["metric"] != "job":
            continue
        ent = term["entity"]
        jobs.append(ent)
        app = apps.get(ent)
        if app and app["ref"]:
            job_tasks.add(app["ref"])        # a replayed periodic entry: its reference thread's cycles
        else:
            for c in ch:
                if c[0] == ent:
                    job_tasks.update(c)      # a chain head's frames: every stage to the tail
    return [{"workload_id": wid, "core": core or "", "periodic": len(per), "on_a_chain": len(per & on_chain),
             "scored_jobs": "; ".join(jobs), "job_tasks": len(job_tasks),
             "job_not_periodic": "; ".join(f"{t} ({f['tasks'][t]['name']})" for t in sorted(job_tasks - per)),
             "periodic_on_no_scored_job": "; ".join(f"{t} ({f['tasks'][t]['name']})"
                                                    for t in sorted(per - job_tasks) if t in f["tasks"]),
             "chains": "; ".join(f"{c[0]}+{len(c) - 1}" for c in ch)}]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", required=True)
    ap.add_argument("--workers", type=int, default=4)
    args = ap.parse_args()
    jobs = [(w, p, None) for w, p in paths.core_files()] + list(paths.tuning_files())
    light = [j for j in jobs if j[1].stat().st_size < 150 * 1024 * 1024]
    heavy = [j for j in jobs if j[1].stat().st_size >= 150 * 1024 * 1024]
    rows = []
    for batch, workers in ((light, args.workers), (heavy, 1)):
        with ProcessPoolExecutor(workers) as ex:
            for r, job in zip(ex.map(analyse, batch, chunksize=1), batch):
                rows += r
                print(f"[{len(rows)}/{len(jobs)}] {job[0]}", file=sys.stderr, flush=True)
    rows.sort(key=lambda r: r["workload_id"])
    out = pathlib.Path(args.out)
    out.mkdir(parents=True, exist_ok=True)
    paths.write_csv(out / "periodic.csv", rows, FIELDS)


if __name__ == "__main__":
    main()
