# 14.3 — the primary texts read for the criteria and their reference entries

Read on 2026-12-19. Every copy is under `sources/direct/` (not committed). Fetched with `curl`, nothing that identifies the reader sent. The quotations of `docs/workload/ground-truth-criteria.md` and of the entries `systemd-special`, `apple-qos-h`, `android-jobinfo-builder` and `apple-qos` in `docs/references.md` were checked by `sources/direct-scripts/check_criteria_quotes.py`: 37 checks, 0 failed. The quotations of the criteria's §6 and of the entries `systemd-desktop-environments`, `systemd-timer`, `packagekit`, `gnome-software` and `deja-dup` were checked by `sources/direct-scripts/check_grounding_quotes.py`: 30 checks, 0 failed.

## systemd.special(7)

| Copy | Where | SHA-256 |
|---|---|---|
| `man/systemd.special.xml`, systemd tag `v255` (tag object `0966fe6734417ce07d5eb82a245fdec3789714da`, commit `db11bab38ccf1ed257f310d29070843d4c58ea01`, tagged 2023-12-06) | `raw.githubusercontent.com/systemd/systemd/v255/man/systemd.special.xml` | `3c4e3e611bde945a950108b057e13b89d711a7d11d4b67e27c4f3d1109ee4057` |
| the same file, systemd-stable tag `v255.4` | `raw.githubusercontent.com/systemd/systemd-stable/v255.4/man/systemd.special.xml` | `3c4e3e611bde945a950108b057e13b89d711a7d11d4b67e27c4f3d1109ee4057` |
| the same file, systemd tag `v263` and branch `main` | `raw.githubusercontent.com/systemd/systemd/…` | `8627e50c7bea0de4588e168ef811897a855fbcfbb25abb0055ed78605dfa3f89` |
| `systemd_255.4-1ubuntu8_amd64.deb` | `archive.ubuntu.com/ubuntu/pool/main/s/systemd/` | `2c5932214476d783f27df85cc866b8859232dfbd38a73f780fc4693ea9886e70` |
| `systemd_255.4-1ubuntu8.19_amd64.deb` | the same pool | `40d77b8e62d3d2524ca1c4a9dbcfcd946c11ee730d859207d290b988952bcce7` |
| `usr/share/man/man7/systemd.special.7`, uncompressed, from each of the two packages | — | `023b14b30ada130e5a9f78bea15fc9ef86a3af3b4203988acbadb894219b9aa3` |

- At `v255`: `app.slice` at lines 1457–1462, `session.slice` at 1469–1477, `background.slice` at 1484–1489, under "Special User Slice Units" (line 1436).
- The `app.slice` and `background.slice` passages are the same in the `v255` file, the `v255.4` file and the man page of both Ubuntu packages. Each of the three slices is "Added in version 247."
- At `v263` the `background.slice` passage is the same. The `app.slice` passage has one sentence more, on units that follow the XDG unit file naming convention.
- Not read: the package 255.4-1ubuntu8.17, the version the `systemd-ubuntu` entry names. The pool on 2026-12-19 holds 255.4-1ubuntu8, 255.4-1ubuntu8.18 and 255.4-1ubuntu8.19. Ubuntu's source tree on git.launchpad.net refused the request (HTTP 403).

## Apple, `sys/qos.h`

| Copy | Where | SHA-256 |
|---|---|---|
| `include/sys/qos.h`, libpthread tag `libpthread-539.100.4` (commit `1f4f5265b319111142f1bf3a27d4484ef5a98314`) | `raw.githubusercontent.com/apple-oss-distributions/libpthread/libpthread-539.100.4/include/sys/qos.h` | `3f1e1e9a2b707f22407df44ee8a8b270348d3b4b53313ec52d06a6198716e273` |
| the same file, branch `main` | `raw.githubusercontent.com/apple-oss-distributions/libpthread/main/include/sys/qos.h` | `3f1e1e9a2b707f22407df44ee8a8b270348d3b4b53313ec52d06a6198716e273` |

- The file's last commit on `main` is `5290e63f5568229f72fabc1a2a31fd0e2afc7987` (2021-10-06, "libpthread-454.40.3"), from GitHub's commit list for the path.
- `QOS_CLASS_USER_INITIATED` at lines 66–76, `QOS_CLASS_UTILITY` at 88–97, `QOS_CLASS_BACKGROUND` at 99–104.

## Apple, Foundation `QualityOfService`

| Copy | Where | SHA-256 |
|---|---|---|
| the page's data, read 2026-12-19 | `developer.apple.com/tutorials/data/documentation/foundation/qualityofservice.json` | `2e52b28499e820a51ab98a6241490c058abb8499bd23b6e7bb2acc0362f4ce1b` |
| the page's data, read 2026-10-08 (`_dev/research/jioh/task-9.12-related-work-prose/sources/S2-53/qualityofservice.json`) | the same address | `fcc979e02d151be8bd6427e1955c1911ade2be6a3fcc0a4547dbbc0039c148f2` |

- The two copies compared leaf by leaf: 42 of 545 leaves differ. All 42 are `beta`, `deprecated` or `unavailable` flags, each `false` in the October copy and absent in the December copy, under `metadata/platforms` and `variantOverrides`. No text differs.
- The four case pages' data (`…/qualityofservice/background.json`, `utility.json`, `userinitiated.json`, `userinteractive.json`) were read and are not cited: each carries its definition as a Discussion, `background`'s "Used for work that is not user initiated or visible. In general, a user is unaware that this work is even happening." The criteria cite the classes' definitions from `sys/qos.h`.

## Apple, *Energy Efficiency Guide for Mac Apps*

- "Prioritize Work at the Task Level", read 2026-12-19: SHA-256 `310680a33cba5abf33c3ade15bf87bb52cc03fdf0bac1bbca716b90b3df5119d`, the hash the `apple-energy-guide` entry records.

## Android, `JobInfo.Builder`

| Copy | Where | SHA-256 |
|---|---|---|
| the reference page, "Last updated 2026-12-17 UTC" | `developer.android.com/reference/android/app/job/JobInfo.Builder` | `dd70a1e85b169c936e0ac7e87a6d67108319bf32e2e4cfcd6ba4c2c0b7c95ea1` |
| `JobInfo`, "Last updated 2026-12-17 UTC" (read, not cited) | `developer.android.com/reference/android/app/job/JobInfo` | `e1348ab83ffb4d1bf4ccc471dbdd888e2636d985648fa181142b7e598da08af1` |

- `setUserInitiated(boolean)`, "Added in API level 34". The paragraph also states: "In Build.VERSION_CODES.UPSIDE_DOWN_CAKE, user-initiated jobs can only be used for network data transfers."

## What the criteria's §6 rests on

Read on 2026-12-19, the copies under `sources/direct/grounding-check/`.

| Copy | Where | SHA-256 |
|---|---|---|
| `docs/DESKTOP_ENVIRONMENTS.md`, systemd tag `v255` | `raw.githubusercontent.com/systemd/systemd/v255/docs/DESKTOP_ENVIRONMENTS.md` | `5ab23c60d0120ba532dab4dd13352529a629d3f233a8ba972dae3fbeeb96d131` |
| `man/systemd.timer.xml`, systemd tag `v255` | `raw.githubusercontent.com/systemd/systemd/v255/man/systemd.timer.xml` | `d00dd4ed9d5dd84cddb3943c014f41273bd754277f765e0e423748f9076a7c93` |
| `usr/share/man/man5/systemd.timer.5`, uncompressed, from each of the two Ubuntu `systemd` packages above | — | `d3fac6a5ff75b5b3676460e50e3cca072a0a7349e856288a4468b7766ddfcbe7` |
| `man/systemd-xdg-autostart-generator.xml`, systemd tag `v255` (read, not cited) | `raw.githubusercontent.com/systemd/systemd/v255/man/systemd-xdg-autostart-generator.xml` | `31f2095b5caa8d10caf7d5b783430e33055c44435f099a06f31a542831e85aea` |
| PackageKit tag `v1.2.8` (tag object `1b765bd017657e195defb58d8863685f54738764`, commit `09ef076e065ede945a3f827d6ba2b2b5889c9982`, tagged 2023-11-08): `src/org.freedesktop.PackageKit.Transaction.xml` | `raw.githubusercontent.com/PackageKit/PackageKit/v1.2.8/src/…` | `316c468e843d8f0d277113118302dd4adca770c3abc3843e4c85bd0211a91421` |
| the same tag: `src/pk-scheduler.c` | the same | `9d1c801de3c087ca4d19a83de168b9b20e6344801715d8e0a43cdfe37531979a` |
| the same tag: `src/pk-backend-job.c` | the same | `25dcbc9e28fd785196289785d7227621a8f833f544d82bbde62ff9a1d0c30372` |
| the same tag: `src/pk-transaction.c` | the same | `fcff99b2664981c77d5966d19cb36b96b6aa7571f557a9fe51606ca6af05da07` |
| the same tag: `src/pk-backend.c` (read, not cited) | the same | `b9c11b8d967fc2940bd98c42433b48649a9ae98763ae6472001f86e2423073e7` |
| `packagekit_1.2.8.orig.tar.xz` | `archive.ubuntu.com/ubuntu/pool/main/p/packagekit/` | `d834250a0f121483027db2cfd93e8b2cba8dc48ff854395bfd88aa9511898be4` |
| `packagekit_1.2.8-2build3.debian.tar.xz` (changelog: noble) | the same pool | `928cc676141e5f00cd72d14199f5b75bef2a50a46a70592f872447c4dce42630` |
| `packagekit_1.2.8-2ubuntu1.5.debian.tar.xz` (changelog: noble-security) | the same pool | `da8958d589999937dd058516a8ef8e56f2368ec581a78e8bbaa4fec8b2951b91` |
| `packagekit_1.2.8-2ubuntu1.5_amd64.deb` (downloaded, not opened) | the same pool | `7731a59a7c9acbd0e32d957184ffd3bfc0034a68ba6309f22b7d177ca14067a7` |
| GNOME Software tag `46.0` (commit `9dec134914268d135a6f5251ddd624fef2de3c10`, 2024-03-15): `lib/gs-plugin-types.h` | `gitlab.gnome.org/GNOME/gnome-software/-/raw/46.0/…` | `0a27cfdf9edda80a5af5b4437c9990c7a932aa1b7c9deabfb3b44e79a802ede5` |
| the same tag: `plugins/packagekit/gs-packagekit-task.c` | the same | `ba0ff06dbbb975b768d72e6d83f0302f65ae1c88602ad72e4ed9a8b11d68302f` |
| the same tag: `plugins/packagekit/gs-plugin-packagekit.c` | the same | `411e70f64943675f0236742c38d26832be15c51d40736d0bfd95196a8bea3f62` |
| Déjà Dup tag `45.2`: `monitor/BackupInterface.vala` | `gitlab.gnome.org/World/deja-dup/-/raw/45.2/…` | `1e6d602bab0fea117e25cd7eabd3c6b8c980b70c0a8fe3bff42ab1b648dbcc7e` |
| the same tag: `libdeja/CommonUtils.vala` | the same | `68af73a61f0080ee448f33772472417d778926fe73251937e0dc6d24b0a02785` |
| VTE tag `0.76.0`: `src/systemd.cc` (read, not cited) | `gitlab.gnome.org/GNOME/vte/-/raw/0.76.0/src/systemd.cc` | `1d0e1dc6d1891650bcba73f8974b534295acb74ddc8fcec6753267f16932a80a` |

- systemd's document on desktop environments at `v255`: the note "NOTE: This document is a work-in-progress." at line 10; the slices and their purpose at lines 31–44.
- `systemd.timer(5)` at `v255`: `AccuracySec=` at lines 229–251, `RandomizedDelaySec=` at 265–287, `Persistent=` at 335–343. The two quotations are the same in the man page of both Ubuntu packages.
- `systemd.special(7)` at `v255`, `system.slice` at lines 1283–1286: "By default, all system services started by systemd are found in this slice."
- PackageKit at `v1.2.8`: the `background` hint at `Transaction.xml` lines 178–185; the hint read at `pk-transaction.c` 4832–4837; the scheduler's order at `pk-scheduler.c` 409 and 425, the cancelling of running background transactions at 474–481. `pk-backend-job.c` 737–752 sets the idle I/O class on a background job's thread after the job's function has returned.
- PackageKit as Ubuntu packages it: the four files in the orig tarball have the SHA-256 of the files at the tag. In the two patch series, `01_strlen-cmp-memfix.patch` (both versions) changes `pk-transaction.c` at its string validation, and `Do-not-allow-re-invoking-methods-on-non-new-txn.patch` (1.2.8-2ubuntu1.5 only) at `pk_transaction_method_call`; neither names the hint. No patch touches the other three files.
- GNOME Software at `46.0`: `GS_PLUGIN_FLAGS_INTERACTIVE` at `gs-plugin-types.h` line 43, the per-operation flags at 176, 206 and 256; the task's setup at `gs-packagekit-task.c` 235–244; the flag passed to it at `gs-plugin-packagekit.c` 319, 457, 681, 761 and further.
- The default layer of Ubuntu 24.04's desktop image (`dataset/tools/meas/background/upgrade-layer.txt`) holds `packagekit` and `packagekit-tools`, and does not hold `gnome-software`.
- Déjà Dup at `45.2`: the comment at `BackupInterface.vala` lines 28–32, the call at 39; the prefixes at `CommonUtils.vala` 107–131.
- VTE at `0.76.0`, `src/systemd.cc`: a command the terminal spawns is put in a scope `vte-spawn-<uuid>.scope`, in the slice of the terminal's own process or else in `app-org.gnome.vte.slice` (lines 56 and 81–87). Read, not cited.
- Not read: whether Ubuntu's archive carries GNOME Software 46.0; Apple's documentation on a quality-of-service class passing to the process that carries out a request.
