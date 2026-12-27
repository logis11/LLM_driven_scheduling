# Sub-task 14.8 — the campaign of the five jobs named for how their run starts: method (2026-12-27)

Five background jobs measured on GitHub-hosted runners under `../../measurement-campaign-workflow.md`, pinned to one CPU (spec `_dev/docs/spec/jioh/task-14.5-to-14.8-the-datasets-material.md`, decision 21; the five chosen with 인지오 on 2026-12-27 from the single runs in `../README.md`). Three are the waited-for counterparts of jobs measured in sub-task 9.10, in the same state with another start; two can be put off, at the default nice value and policy. Amended only by a dated entry in §8. Tooling: `dataset/tools/meas/background/` — `started-jobs.sh`, `backup_now_run.py` and `snap_refresh_run.py` beside `run.sh`, `analyze.py` and `pool.py` — workflow `.github/workflows/meas-background.yml`, trigger `.github/campaign-background.json`, loop family `background`.

| App and phase | The start | Counterpart |
|---|---|---|
| `typed-upgrade` | the user types `apt upgrade` | `package-upgrade`, the unattended upgrade's install stage |
| `typed-kernel` | the user types `apt upgrade`, a new kernel among the upgrades: the headers' hook runs DKMS | `module-build-orchestrator`, `module-compiler-child` |
| `backup-now` | the user presses "Back Up Now" in Déjà Dup's window | `incremental-backup`, the automatic weekly backup |
| `apt-daily` | `apt-daily.timer` starts `apt-daily.service` | — |
| `snap-refresh` | snapd starts the refresh by itself, on its schedule | — |

## 1. Runs

- **Machine.** The AMD EPYC 7763 only; `machine_gate.sh` stops a job that drew another model before any install or measurement, and a gated job is not a repeat. `apt-daily` and `snap-refresh` also stop on a runner without the virtual function the shaped link needs, as the game download's jobs do.
- **Tag.** `meas-ci:background:<YYYY-MM-DD>`, the launch date of the first batch; each repeat's run id in the pooled record.
- **Repeat.** One job per repeat index: the state built and the one phase measured (§3). Identical work, so an added repeat is the next index. Artifact `meas-background-<app>-r<k>-<mode>`.
- **Modes.** `dry` — the tooling checked on one job, its `perf.data` kept, on any CPU model, `backup-now` on the 100 MB subset; `full` — the campaign.
- **The list** (the workflow's stability rule, every value the fold-in carries). `typed-upgrade`, `backup-now`, `apt-daily`, `snap-refresh`: over the job, the run between voluntary blocks and the block per run, each tested by its mean as the table carries it (the ratio estimator), and the CPU total, tested by its per-repeat values. `typed-kernel`: the DKMS campaign's list, every value of it (`../../task-9.10-scenarios-timelines/campaign/dkms/method.md` §1).
- **Tolerance.** The workflow's 5 % of the mean, and 1 µs for the time tables where larger. A counterpart is set beside the job it is the counterpart of in the results; no carried value is a difference of the two, so no smaller effect sets the tolerance.
- **First batch.** Indices 1–55 of each app, launched at once: on 2026-12-27 the runner drew the EPYC 7763 in 2 of 15 gated jobs, so an index is a draw, one the gate stops is not launched again, and the repeats are the indices that landed. The rule is read at five landings or more (its minimum, `kalibera-ismm13` §11), every landed repeat pooled; then a batch of further indices for the repeats the pool projects.
- **Validity** (the workflow's step 4, with these jobs' own checks): the gate open on the EPYC 7763; every recorded return code zero (perf record's 130 is its SIGINT stop); and
  - `typed-upgrade`, `typed-kernel`: the counterpart's checks on the state; the change set one across the repeats — for `typed-upgrade` the counterpart's four packages; for `typed-kernel` 22, the counterpart's kernel among them, as the user's upgrade takes the updates pocket too, where the unattended upgrade takes the security pocket — and `nvidia/595.91.07` installed for `7.0.0-34-generic` after it, its five modules present;
  - `backup-now`: the counterpart's checks on the state, the set, the first backup and the warm start; one press, the backup made by the window's process in the normal CPU policy; `last-backup` advanced by it; the drive's chain one full backup and one incremental after it;
  - `apt-daily`: the lists of T0 in place before the phase; the four packages of the day fetched; every byte through the shaped link;
  - `snap-refresh`: Firefox at revision 9362 before the phase and 9387 after it; one change in the phase, `Done`, Firefox the only snap in it; every byte through the shaped link; the difference fetched, `xdelta3` in the job. The stable channel moved to a later revision is another job: such a repeat is left out.
- **Recorded per job.** As the counterpart's; for `apt-daily` the lists before and after with their sizes, the packages fetched and the unattended upgrade's log; for `snap-refresh` snapd's version, its system settings, the snaps before and after, snapd's changes, its journal, its record of the last refresh before and after it is set, and the change with its tasks.

## 2. Inputs

- **`typed-upgrade`.** The unattended-upgrade campaign's state (`../../task-9.10-scenarios-timelines/campaign/upgrade/method.md` §2): the default layer at T0 = `20260727T000000Z`, the sources at T1 = `20260728T000000Z`, the lists and the packages fetched by the stock download stage.
- **`typed-kernel`.** The DKMS campaign's state (its method §2), T0 = `20260922T170000Z`, T1 = `20260924T000000Z`, `OMP_NUM_THREADS=8`.
- **`backup-now`.** The Déjà Dup campaign's state (`../../task-9.10-scenarios-timelines/campaign/dejadup/method.md` §2): the set, the drive, the first backup, the week's changes, the warm start.
- **`apt-daily`.** The default layer at T0 = `20260727T000000Z`, the lists of T0 fetched, then the sources at T1 = `20260728T000000Z`: the run fetches the day's lists and its four packages. The snapshot service names the day in the URL and `apt` names a list by its URL, so the lists of T0 are renamed to T1's names, where a desktop's archive host leaves them.
- **`snap-refresh`.** The runner's own snapd. Every installed snap refreshed, then Firefox installed at revision 9362 (162.0.1-1, stable from 2026-12-16) tracking `latest/stable`, whose revision is 9387 (162.0.2-1, stable from 2026-12-22). snapd's record of its last refresh is set to the time of the run with the daemon stopped, so it starts no refresh of its own in the phase (`overlord/snapstate/autorefresh.go`, `Ensure`, at 2.76.3).
- **The venue.** The runner's kernel as recorded, its transparent huge pages set to `always`, the runner's own mode when the counterparts were measured (kernel `6.17.0-1022-azure`); on 2026-12-27 the runner's own is `madvise`, its kernel `7.0.0-1020-azure`.
- **The link.** The game download's shaped link, 121 Mbit/s (`dataset/tools/meas/background/run.sh`, `shape_on`).

## 3. Phases

| Phase | Command | The measured CPU holds |
|---|---|---|
| `typed-upgrade` | `apt upgrade -y` in the chroot, on a pseudo-terminal held by `script` on the harness CPUs | `apt` and every process under it |
| `typed-kernel` | the same, `OMP_NUM_THREADS=8` | the same |
| `backup-now` | the user's session bus, the keyring unlocked, `deja-dup` opened; the driver on the harness CPUs waits for the window and ten seconds more, and presses Alt+B, the button's mnemonic | the session, the window and the backup |
| `apt-daily` | `apt.systemd.daily update`, the service's `ExecStart`, in the chroot, stdin from `/dev/null`; the unit's `apt-helper wait-online` not run | the script and every process under it |
| `snap-refresh` | snapd started by systemd with `CPUAffinity` the measured CPU; the driver on the harness CPUs asks it on its socket to refresh Firefox, twenty seconds after it answers, and reads the change until it ends | snapd and every process it starts |

`-y` stands for the user's answer to `apt`'s one question. Déjà Dup draws with cairo (`GSK_RENDERER=cairo`): the measured session draws a window on Xvfb, which GTK 4's own renderer leaves black (the Déjà Dup campaign's §8).

## 4. Instruments

As the unattended-upgrade campaign's (its method §4).

## 5. Analysis rules

- **The job.** `typed-upgrade` and `apt-daily`: every process of the tree rooted at the process `taskset` executed into `chroot`. `typed-kernel`: the processes under the DKMS hooks, as the DKMS campaign's §5. `backup-now`: the tree rooted at the `deja-dup` that holds the window, from the press to the exit of the last `duplicity`, the backup's verify; the window stays open after it. `snap-refresh`: snapd and every process it starts, from the change's spawn time to its ready time, both snapd's own record.
- **Form.** The batch loop over the job (the unattended-upgrade campaign's §5); `typed-kernel` the DKMS campaign's spawn form. A wait for the network is a block, as the game download's is.
- **Also reported.** The process count, CPU by executed program, the span, the job's nice value and policy; for a counterpart, its values beside those of the job it is the counterpart of.

## 6. Scope, written into the entries

As each counterpart's, and: `typed-upgrade`, `typed-kernel` — the terminal application that draws the command's output is outside the job; `backup-now` — the window drawn with cairo on Xvfb, no compositor, its drawing during the backup inside the job; `apt-daily` — the snapshot service in place of the archive, one day's lists and one day's four packages; `snap-refresh` — the refresh asked of the daemon, where the desktop's snapd starts it by itself: the tasks are the same, the store's answer to the first request is not (§8); one snap, fetched as the difference from the installed revision (45.8 MB of its 313) and put together by `xdelta3`; the runner's snapd 2.78, the desktop record's 2.76.3; the store reached over the shaped link, no desktop session, so no notification and no running Firefox that would hold its refresh back.

## 7. Release

Raw records per job are released as a GitHub release named in the registry entry at fold-in. The release is outward-facing and is published on 인지오's go-ahead.

## 8. Amendments

- 2026-12-27, before the first batch, the desktop record of the refresh snapd starts by itself (`../records/job-snap-refresh-poll/`, Ubuntu 24.04.5, snapd 2.76.3): five minutes after the start of a virtual machine that had been off for seven days, snapd made the change "Auto-refresh snap "snap-store"" and no other, its journal reading "cannot refresh: snap has no updates available" for Firefox, `core24` and `gnome-46-2404`, which `snap refresh --list` offered 40 s later. snapd marks the request of a scheduled refresh (`store/store_action.go`: `Snap-Refresh-Reason: scheduled`), and the store may answer it with the installed revision ("snaps may be throttled by the store to balance load and therefore may not always receive an update", `overlord/snapstate/storehelpers.go`). Asked twelve times each way for Firefox at revision 9362, the store gave 9387 twelve times to the unmarked request and never to the marked one. Fixing §2 and §3: the driver asks the daemon for the refresh. The refresh of Firefox asked for in the same machine is the same 22 tasks in the same order as the one snapd started by itself (`../records/job-snap-refresh-poll/tasks.txt`).
- 2026-12-27, the dry runs (run 52048416200, commit `f08d1eb8`; not repeats). `typed-upgrade` (Xeon 6975P-C): the counterpart's four packages, 2.39-0ubuntu8.7 → 2.39-0ubuntu8.8; the tree rooted at `apt`, 799 processes, 18.7 s. `apt-daily` (Xeon Platinum 8573C): 110 list files of T0 in place, the day's four packages fetched, 26.4 MB through the shaped link; 6.7 s of CPU over 14.5 s. `backup-now` (EPYC 9V45, the 100 MB subset): one press, the window's process in `SCHED_OTHER` made the backup, its verify the last `duplicity` run. Adding §2's venue.
- 2026-12-27, the same dry runs, the last two. `typed-kernel` (Xeon 6975P-C): 22 packages changed, the module built for `7.0.0-34-generic` under `/etc/kernel/header_postinst.d/dkms`, 178.1 s of CPU over 178.3 s; the packages the download stage had not fetched were fetched in the phase, outside the hooks and so outside the job. `snap-refresh` (EPYC 9V74), the code before the amendment above: snapd, its last refresh two days back, started none in 900 s.
- 2026-12-27, run 52050122903, launched by mistake in mode `dry`: not repeats. Its draws are §1's "First batch".
- 2026-12-27, the snap refresh's second dry run (run 52050532677, EPYC 9V74, snapd 2.78+ubuntu24.04): asked of the daemon, Firefox 9362 → 9387, one change of 24 tasks in 14.9 s, 45.8 MB through the shaped link; 107 processes under snapd, 7.0 s of CPU. Its first batch: indices 1–35, launched apart from the other four.
- 2026-12-27, the venue check. The counterparts were measured on kernel `6.17.0-1022-azure`, these jobs on `7.0.0-1020-azure`. The unattended upgrade is measured again on today's runner, transparent huge pages set to `always` as for the others: `upgrade`, indices 101–125, each a draw. Its values set beside its own pool of 2026-10-01 give the kernel's effect, and beside `typed-upgrade`'s the start's. It is no repeat of `package-upgrade`.
- 2026-12-27, `backup-now`'s first nine landings. In repeat 37 the trace opened after the window's process had started, so the analysis took a later `deja-dup` for the job; the job's root is now the process the driver recorded. Five landings (40, 46, 48, 52, 55) started with 98.3–99.0 % of the set in the page cache, below the 99 % a repeat must start at: they are not repeats. The warm start reads the set again, three times at most, until the 99 % holds.
- 2026-12-27, the backup's venue check: the automatic backup, `dejadup`, measured again on today's runner as `upgrade` is, indices 101–125. It is no repeat of `incremental-backup`.
- 2026-12-27, by 인지오's decision, three values carried over the repeats obtained with their half-widths, in place of the 5 % tolerance, under the workflow's exception for a value whose spread follows the machine and not the program; here the part of the machine is the network and the server at its other end. No reported result may rest on a difference in one of them smaller than its half-width. Both jobs' CPU totals stay under the rule and hold.

  | Value | Repeats | 95 % half-width | Per-repeat means | Projection | What it holds of the job |
  |---|---|---|---|---|---|
  | `snap-refresh`, run between voluntary blocks | 9 | ±16.7 % | 451–771 µs | 75 | the job's CPU, 8.5–9.0 s, itself ±1.3 % |
  | `snap-refresh`, block per run | 9 | ±23.8 % | 260–648 µs | 151 | 5.0–7.3 s, 37–46 % of the job |
  | `apt-daily`, block per run | 10 | ±23.2 % | 909–2,469 µs | 164 | 6.0–18.6 s, 41–69 % of the job |

  `snap-refresh`: the download task alone varies. It fetches the same difference (45.7–46.1 MB received) with 1.9–2.1 s of snapd's CPU, and wakes for it 1,828 to 4,793 times; the other tasks' wakes are alike across the repeats (`snap-refresh/wakes_by_task.py`, its output `snap-refresh/wakes-by-task.txt`). The Go runtime's monitor thread, about 65 % of the job's wakes and 1 % of its CPU, follows it. `apt-daily`: the blocks are the waits for the snapshot service's answers; their sum follows the job's elapsed time, 14.3–27.1 s, at a correlation of 0.99. Its run between voluntary blocks (±6.6 % at 10 repeats, projection 16) stays under the rule, repeats added. The figures are of the first batch; the pooled record states them over every repeat.
- 2026-12-27, the venue check of the upgrade, read (`venue-check/upgrade.py`, its output `upgrade.txt`; runs 52053599828 and 52055228486, 8 landings of indices 101–140, the rule holding). The kernel: the unattended upgrade takes 26.316 s ±2.0 % on `7.0.0-1020-azure` against 26.385 s on `6.17.0-1022-azure`, −0.3 % (95 % interval −4.3 to +3.8 %), no difference resolved. The start: `typed-upgrade` takes 24.110 s, −8.4 % (−10.8 to −6.0 %) against the unattended upgrade on the same runner. The program that runs the upgrade makes it: `unattended-upgrade` and its `apt-get` use 2.8 s of user CPU a job, `apt` 0.6 s; `localedef`, the largest part, runs 18 times in both for 18.5 and 18.8 s.
- 2026-12-27, `apt-daily`'s first 17 landings (runs 52050554341, 52056393184, 52057579460) are not repeats: the state before the phase was not a desktop's of the day before, and the job differed in two of the programs `apt-get update` starts after the lists. `cnf-update-db` rebuilt command-not-found's database, about 1.3 s of CPU, as its record named the lists before §2's renaming; the day changed no `Commands` list, so a desktop's run finds the database current. `apt-check` did not run, as `update-motd-updates-available` runs it only for a list newer than its own stamp, and the stamp was of the measurement's day while the lists carry the archive's times; a desktop's run finds the day's lists newer, and the desktop record holds it (`../records/job-apt-daily-unit/`, snapshots 68 to 70). The state now holds the database made from the renamed lists and the stamp at T0. A repeat's validity adds: the database not rebuilt, `apt-check` run. The dry run (run 52058876617, EPYC 9V74): the database not rebuilt, `apt-check` run, 378 processes. The campaign's first batch from here on: indices 111–190.
