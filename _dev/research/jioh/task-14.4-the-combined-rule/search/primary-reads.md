# 14.4 — the primary texts read for the combined rule and their reference entries

Read on 2026-12-19. Every copy is under `sources/` (not committed). Fetched with `curl` or `git clone`, nothing that identifies the reader sent. The quotations of `docs/daemon/combined-rule.md` and of the entries `system76-scheduler`, `uresourced`, `win-qos`, `man-bash` and `baloo` in `docs/references.md`, and of the supplement to `ananicy`, were checked by `sources/direct-scripts/check_quotes.py`: 102 checks, 0 failed. A quotation passes when it is a substring of the copy after whitespace is normalised; `bash.1` has its roff markup removed first, and the Microsoft page its HTML tags. The search that found system76-scheduler, uresourced and Ananicy's `cmdlines`, with its own check of 124 quotations, is `shipped-rules.md`.

## system76-scheduler

Tag `2.0.2`, commit `c403d0144eba88b952f663c52e2fcdb1a6c2f35f`, from `raw.githubusercontent.com/pop-os/system76-scheduler/<commit>/<path>`.

| Copy | SHA-256 |
|---|---|
| `data/config.kdl` | `54570f83e5901a7f337f5720af6d094057eb5628245f52a5f8f2d12c031a3801` |
| `data/pop_os.kdl` | `708bf5fe8bb9b40f351ad0b92aba5b6cb7af84cb0a7f12aaf26867c80baef097` |
| `daemon/src/service.rs` | `3b167b19b35d5c7906a412dbfb3c6f9b23109f426547320d0be84a94baa71f3b` |
| `daemon/src/process.rs` | `38a130c986e1285ac87bf79f180baaa92fd86360f632bb686c0d9e947cd77da3` |
| `daemon/src/main.rs` | `d7a0ffe75051f6e1decde9fca9c57139954264b0b7fd7b68a07cd001ca106709` |
| `debian/postinst` | `da111017a5d0c5e914cbd37170a6b2b4f5da265113aace6d3bc4102b405e1641` |
| pop-os/desktop, branch `master_noble`, commit `4e553003e856cfbfe0c32cadfd666e232c8c2ee9`, `debian/control` | `ca28bf80ef6a29fae7ca820533bd54598fcee9f7f07cfbbdf3f12e915f7efa07` |

- `data/config.kdl` and `data/pop_os.kdl` read whole. The profiles at `config.kdl:29-70`, the exceptions at `:73-90`: six conditions on an ancestor's name and ten names.
- `data/pop_os.kdl`: `recording` 10 names and one wildcard, `games` 8 names and four conditions on an ancestor, `desktop-environment` 8 names, `session-services` two conditions on a parent, `package-manager` 6 names and two wildcards, `batch` 30 names and one wildcard.
- `daemon/src/service.rs` read at lines 48–78 and 540–570: an exception, then the executable's path, then its name (`:51-71`); the process reported as holding the focus and those descended from it given `foreground`, the other processes no rule assigns given `background` (`:550-564`).
- `daemon/src/process.rs` read at lines 150–180: the name matched is the target of `/proc/<pid>/exe` and its basename.
- `daemon/src/main.rs` read at lines 345–372: a new process is scheduled `Duration::from_secs(2)` ahead; the comment says 1 second.
- pop-os/desktop's `debian/control`: `system76-scheduler` at line 259, under the `Recommends:` of line 254, package `pop-desktop` (line 221).
- Not read again by hand: the rest of the daemon's source, Pop Shell, COSMIC's compositor — `shipped-rules.md` A4 to A8.

### Where Pop!_OS installs it

pop-os/iso, commit `8a441114a3332f0409d39bc940f4b149fb896870` (2026-11-11, the head of `master` on 2026-12-19 by GitHub's commit list), from `raw.githubusercontent.com/pop-os/iso/<commit>/<path>`, copies under `sources/direct/pop-iso/`.

| Copy | SHA-256 |
|---|---|
| `config/pop-os/24.04.mk` | `1ddd7924dbd108859a7dda2252f6883fa30215ab6e3425fc144d8dc7bc3ecd18` |
| `config/pop-os/22.04.mk` | `b7d6a7b89411f0a85dea8f8a1a61268249271592887277286830cdf0e8786e71` |
| `mk/chroot.mk` | `2005278612745f568a6e474e19dfea9b1de96187fbb56cb4773238fbb37a69e5` |
| `scripts/chroot.sh` | `e687574bcbe46778f49f93a389dfaf096c5b4dc7155759129b05c45a265257ca` |

- `config/pop-os/24.04.mk:37-41`: `DISTRO_PKGS` is `systemd`, `cosmic-term`, `linux-system76`, `pop-desktop`.
- `mk/chroot.mk:94-105` hands `DISTRO_PKGS` to the chroot script as `INSTALL`; `scripts/chroot.sh:92-96` runs `apt-get install -y ${INSTALL}`. The option `--no-install-recommends` is used in two other places only: for `gnupg software-properties-common` (`mk/chroot.mk:49`) and for the language packages (`scripts/chroot.sh:108`).
- `config/pop-os/24.04.mk:92-100` and `:183-184`: `RM_PKGS`, "Packages to remove from installed system (usually installed as Recommends)". The word `scheduler` occurs in neither `24.04.mk` nor `22.04.mk`.
- `data/apt-preferences` holds pin priorities only.
- pop-os/desktop `debian/control`: branch `master_noble` (commit `4e553003e856cfbfe0c32cadfd666e232c8c2ee9`), `system76-scheduler` at line 259 under the `Recommends:` of line 254, `Pre-Depends: pop-de-cosmic` at line 225; branch `master_jammy`, `system76-scheduler` at line 258 under `Recommends:`, `Pre-Depends: pop-de-gnome`.
- pop-os/shell, branch `master_jammy`, commit `67ef96c36bba6ab7185ecf7ee4984b95f34c2b8a`, `src/scheduler.ts:27-36`: `setForeground` calls `SchedProxy.SetForegroundProcessRemote(pid, …)`.
- pop-os/desktop `master_jammy`: `pop-de-gnome` does not name Pop Shell among its `Depends`; the 22.04 image below holds it.

### Pop!_OS's published installer images

Addresses and checksums from `api.pop-os.org/builds/<version>/<channel>` on 2026-12-19; each downloaded file's SHA-256 equals the `sha_sum` given. The images are not kept; the files named below are, under `sources/direct/images/`.

| Image | SHA-256 |
|---|---|
| `iso.pop-os.org/22.04/amd64/intel/58/pop-os_22.04_amd64_intel_58.iso` | `4e1c5e391062c79dc611ce383c2a709fecac36798ebd81444a734fd41252608e` |
| `iso.pop-os.org/24.04/amd64/generic/29/pop-os_24.04_amd64_generic_29.iso` | `49567ae95aedbfc0fd238893447df9b2dde3bc6eb7f28653257785a4a067d0b7` |

Read with `bsdtar` (the ISO) and `unsquashfs` (`casper_*/filesystem.squashfs`).

- 22.04, `filesystem.manifest` (SHA-256 `19ea74342b9499b4429ba5a7778b18959a5ec21fc933eebbf367d12e7b624628`): `system76-scheduler 2.0.0~1732092235~22.04~a033bf8`, `pop-shell 1.1.0~1735556688~22.04~0f7a5d1`, `pop-desktop` and `pop-de-gnome` `2.0.0~1722298299~22.04~4746943`. `filesystem.manifest-remove` names neither the scheduler nor Pop Shell.
- 22.04, root filesystem: `etc/systemd/system/multi-user.target.wants/com.system76.Scheduler.service` is a link to `/lib/systemd/system/com.system76.Scheduler.service`. `usr/share/system76-scheduler/config.kdl` and `…/process-scheduler/pop_os.kdl` have the SHA-256 of the tag's files. `usr/share/glib-2.0/schemas/50_pop-session.gschema.override:125` lists `pop-shell@system76.com` among `enabled-extensions`. The extension's `scheduler.js:24` calls `SchedProxy.SetForegroundProcessRemote(pid, …)`, and `extension.js:616` calls `scheduler.setForeground(win.meta)`.
- 24.04, `filesystem.manifest` (SHA-256 `68fda8852104c1e424a7e0c6602da9bed63717458d98b1bd01f37e5154fa83ef`): `system76-scheduler 2.0.0~1793129404~24.04~20fe902`, `cosmic-comp 0.1~1794504377~24.04~f2beba6`, `pop-desktop` and `pop-de-cosmic` `3.0.0~1794320800~24.04~4e55300`. `filesystem.manifest-remove` does not name the scheduler.
- 24.04, root filesystem: `etc/systemd/system/multi-user.target.wants/com.system76.Scheduler.service` is a link to `/usr/lib/systemd/system/com.system76.Scheduler.service`. `pop_os.kdl` has the SHA-256 of the tag's file. `config.kdl` (SHA-256 `b88a1148676af11cd2d3914d8d94ecef751b85c53e6b9c2912455c95e1f08e84`) differs from the tag's by one line it lacks, line 56 of the tag's file: `include cgroup="/user.slice/*.service" parent="systemd"`.
- 24.04, the whole root filesystem extracted, 145 462 files, `unsquashfs` reporting errors on some entries on this machine's file system, and searched for `SetForegroundProcess`: one file holds it, `usr/bin/system76-scheduler`. `usr/bin/cosmic-comp` holds neither that name nor `com.system76.Scheduler`.
- 24.04 again, on a case-sensitive volume: the first extraction ran on this machine's case-insensitive file system and `unsquashfs` reported errors. The x86-64 image's `filesystem.squashfs` was extracted whole onto a case-sensitive APFS volume: "created 145586 files", 14 978 directories, 36 490 symlinks, 16 hardlinks. Eleven lines of error: eight character devices under `dev/` and the attribute `security.capability` of `usr/bin/mtr-packet`, each "because you're not superuser", and the two lines that follow. Searched whole for `SetForegroundProcess`: one file, `usr/bin/system76-scheduler`. The summary and the error lines are kept under `sources/direct/boot/pop24x86/`.

### The images booted

Under QEMU 11.2.0 (Homebrew), 2026-12-19, each from its kernel and initial ramdisk with the image attached as a CD, a serial console added to the kernel's line; commands run on the serial console as the live user, applications started into the graphical session from there, the focus moved with alt+tab sent through QEMU's monitor. The outputs and two screenshots each are kept under `sources/direct/boot/`.

- Pop!_OS 22.04, `pop-os_22.04_amd64_intel_58.iso`, machine `q35` under `tcg` (`pop22/observed.txt`): `com.system76.Scheduler` `active` and `enabled`; `sched_autogroup_enabled` 0; the session is x11; `gnome-extensions list --enabled` names `pop-shell@system76.com`. With `gedit` focused: `gedit` nice 0, `gnome-terminal-` and the `bash` under it nice 6, the installer nice 6. After alt+tab, the terminal focused: `gnome-terminal-` and the `bash` under it nice 0, `gedit` nice 6. `/tmp/make`, a copy of `sleep`: `IDL`. Of the processes that are not kernel threads, 37 at nice 12, 28 at nice 6, 3 at nice -11 (`pipewire`, `pipewire-pulse` and one more), the serial login's `bash` at nice 12.
- Pop!_OS 24.04, the ARM image `iso.pop-os.org/24.04/arm64/generic/3/pop-os_24.04_arm64_generic_3.iso` (SHA-256 `7b4cce0e92dc5c903464e7e7c33760c4417f1400165e9ecfcd064fbceb68ef22`, equal to the site's `sha_sum`), machine `virt` under `hvf` (`pop24/observed.txt`): `system76-scheduler 2.0.0~1763994311~24.04~7d39739`, `cosmic-comp 0.1~1765324739~24.04~fa88002`; the service `active` and `enabled`; `sched_autogroup_enabled` 0. 22 processes of system services at nice 12 — `NetworkManager`, `systemd-logind`, `cron`, `polkitd` among them — and `rtkit-daemon` at nice 1; `/tmp/make` `IDL`. `cosmic-edit`, `cosmic-term`, `cosmic-files-ap`, `cosmic-comp`, `cosmic-panel`, `pipewire` and `wireplumber` at nice 0, the same before and after alt+tab moved the focus from the editor to the terminal. The x86-64 image of 24.04 was not booted.
- Fedora 44 Workstation, the ARM image `Fedora-Workstation-Live-44-1.7.aarch64.iso` (SHA-256 `162ba3c552a2d241c7c63ec26777af0255ee1b5a135adc0be986ceed999933ef`, equal to the line of `Fedora-Workstation-44-1.7-aarch64-CHECKSUM`), machine `virt` under `hvf` (`fedora44/observed.txt`): `uresourced-0.5.4-5.fc44`, `mutter-50.0-1.fc44`; `uresourced` `active` and `enabled`. With Text Editor focused its unit `dbus-:1.2-org.gnome.TextEditor@0.service` had `cpu.weight` 300 and `user.xdg.inactive-since` -1. After alt+tab, Files focused: `dbus-:1.2-org.gnome.Nautilus@0.service` 300 and -1, the Text Editor's unit 100 and 408253252, every other directory of `app.slice` 100 with no attribute. The x86-64 image was not booted.
- Not done: no system was installed to a disk; each was the live session of its installer image.

## uresourced

Tag `v0.5.6`, commit `9ff8be39ed5f27b973990313ba63a1208ccab922`, by `git clone --branch v0.5.6 https://gitlab.freedesktop.org/benzea/uresourced.git`.

| Copy | SHA-256 |
|---|---|
| `data/uresourced.conf.in` | `a0130e45fc8bab6a8bd47eb9b41a3380fb3ad40416e74d35c7b42222b990b7ce` |
| `src/r-app-policy.c` | `1d5f32e7c45fd796fa82ea89af3273b25d8f550bebd382afe98f697246226deb` |
| `meson_options.txt` | `3b433c2b6fa94874e9b7a6e1f96061376f3ab7b25db6d3e85b8daacaaa69b62f` |

- `data/uresourced.conf.in` read at lines 26–47; `src/r-app-policy.c` at 100–111; `meson_options.txt` at 1–4.
- Where Fedora installs it. `uresourced.spec` at rpms/uresourced `rawhide`, commit `78ca1d588167daec1b93c635b9c3b6d1d14e89a2` (SHA-256 `6069c73bcd0805f335992cd4eaac163dedbebda4d0a42a41e1f4ead151db1773`), line 28: `%meson -Dappmanagement=true`. `comps-f44.xml.in` and `fedora-release`'s `90-default.preset` (branch `f44`, commit `818360081645fb80f235036073a01f080cd7eb9d`; SHA-256 `1d41ebae4a396e3c0579aba9db5516e1e412172bacae31ec9ed43b4ddb1ae25f`) in the copies of `../task-9.10-scenarios-timelines/sources/S2-06/`: the group `workstation-product` opens at line 5386 and lists `uresourced` as a default package at 5494; the environment `workstation-product-environment`, "Fedora Workstation", lists the group at lines 5974–5994; the preset enables `uresourced.service` at lines 421–423. The copy of the comps file this task's search fetched from pagure.io is not the file and was not used. The spec of the `f44` branch (commit `56b48264ad1f0cfc4a265597818dc0861928f420`, from Pagure's branch list) has the same SHA-256 as rawhide's.
- Fedora's published image, `dl.fedoraproject.org/pub/fedora/linux/releases/44/Workstation/x86_64/iso/Fedora-Workstation-Live-44-1.7.x86_64.iso`, SHA-256 `1620295f6a00c27c3208f0c00b8ece4eab1ec69b9002152d97488bf26a426ddf`, equal to the line of `Fedora-Workstation-44-1.7-x86_64-CHECKSUM`. Its `LiveOS/squashfs.img` is an EROFS image, read with erofs-utils 1.9.4 (`dump.erofs`, `fsck.erofs --extract --path`). The image is not kept; the files named are, under `sources/direct/images/fedora44/`.
  - `usr/lib/sysimage/rpm/rpmdb.sqlite`, table `Name`: `uresourced`, `mutter`, `gnome-shell`, `fedora-release-workstation`.
  - `etc/systemd/system/user@.service.wants/uresourced.service` is a link to `/usr/lib/systemd/system/uresourced.service`, whose `[Install]` reads `WantedBy=user@.service` (SHA-256 `dc8e087933e4828f57ab532b10837fba8237bcd7724bbd090585bfd0bdaec5ce`).
  - `usr/lib/systemd/system-preset/90-default.preset` has the SHA-256 of the copy read from `fedora-release`.
  - `etc/uresourced.conf` (SHA-256 `d19b1fb45ff811bd63258d5ea7572505f524eec57f6ad5717fc7dba9905c06b1`): `[AppBoost]` with `ActiveCPUWeight=300`, `ActiveIOWeight=300`, `BoostCPUWeightInc=200`, `BoostIOWeightInc=200` uncommented.
  - `usr/libexec/uresourced` (SHA-256 `433af5b1f1065c65d00d120a828c4c9d01415d5439ce56747521d63c62383e8d`): its strings include `AppBoost`, `ActiveCPUWeight` and `xattr::xdg.inactive-since`.
- Not read again by hand: the monitors that find the focus, the audio and the game — `shipped-rules.md` C3 to C6. The reference entry states of them only what the three files above show.

## Microsoft, "Quality of Service"

| Copy | Where | SHA-256 |
|---|---|---|
| the page as 14.3's search fetched it, `../task-14.3-ground-truth-criteria/sources/vendor/ms-qos/page.html` | `learn.microsoft.com/en-us/windows/win32/procthread/quality-of-service` | `530d7153e8c760498dceb4d80cf532c6049152acf5bdbc28c3864f35fcf40ae8` |

- "Last updated on 2025-12-09". The sentence on descendants of window owning processes occurs once.

## bash(1)

| Copy | Where | SHA-256 |
|---|---|---|
| `doc/bash.1`, tag `bash-5.2` | `git.savannah.gnu.org/cgit/bash.git/plain/doc/bash.1?h=bash-5.2` | `601420bfc3b4c2e9eb7fe5f3235ae3574d3cb986cc0687ee7197380c78d49042` |

- "Last Change: Mon Sep 19 11:13:21 EDT 2022". The definition of an interactive shell at lines 280–290, under INVOCATION.
- Ubuntu 24.04 publishes bash 5.2.21-2ubuntu4 (Launchpad's `getPublishedSources` for `noble`, status Published, read 2026-12-19). `archive.ubuntu.com/ubuntu/pool/main/b/bash/bash_5.2.21-2ubuntu4_amd64.deb` (SHA-256 `73de311a21e094e29ac01527d2b52226cc87fde0a5b57032902251b426d92c66`): its `usr/share/man/man1/bash.1` (SHA-256 `e404d4982aa792eb0c76db078c4a6d41e3a22fcf1d7c25204fec3842a25f1946`) is not byte-identical to the tag's file; the definition is at lines 299–309, the same eleven lines.

## Baloo

Tag `v5.115.0`, commit `20a64e3402499cb6acfdc1fe608fb0791c5b47cd` (GitLab's tag list for `frameworks/baloo`), from `invent.kde.org/frameworks/baloo/-/raw/v5.115.0/<path>`.

| Copy | SHA-256 |
|---|---|
| `src/file/kde-baloo.service.in` | `4232a5fe6c7c61622513f606f6da4c1f115a2af759c3c31d4aa784b2484c5749` |
| `src/file/baloo_file.desktop.in` | `61850c2ec10da882bc57c33098d8866287cdf76c6a120246acc885c1217f1127` |
| `src/file/main.cpp` | `2032ac1ae875ccc3787167529bc016e51b8f129e1f899c75b62b8d50577326bc` |
| `src/file/priority.cpp` | `cc6ce752ed38c34d2f46c0fd4a06b5b2ddf6ef97112c3ce41c38efb5d2e1c12d` |

- The service file and the autostart entry read whole; `main.cpp` at lines 20–30; `priority.cpp` at 55–100.
- Ubuntu 24.04 publishes `baloo-kf5` 5.115.0-0ubuntu5 (Launchpad's `getPublishedSources` for `noble`, status Published, read 2026-12-19), from `archive.ubuntu.com/ubuntu/pool/universe/b/baloo-kf5/`, copies under `sources/direct/ubuntu/`:

| Copy | SHA-256 |
|---|---|
| `baloo-kf5_5.115.0.orig.tar.xz` | `95cb2038efc4b32f3a17d5592bf247815ea6d02fb8707e04b65bdd80d851c108` |
| `baloo-kf5_5.115.0-0ubuntu5.debian.tar.xz` | `54605c31d78745ffd018cc8b1fcb5c68d116e98cd765c8adfbb674f4a44973e4` |
| `baloo-kf5_5.115.0-0ubuntu5_amd64.deb` | `008698bdb4096baabf1f1ee6e02f907cc0bd28ddfd48e961608f720009ac33e5` |

- In the orig tarball, `src/file/main.cpp`, `priority.cpp`, `kde-baloo.service.in` and `baloo_file.desktop.in` are byte-identical to the tag's.
- The binary package installs `usr/lib/systemd/user/kde-baloo.service` (SHA-256 `073a12e3c9dd5ac3968b96b18241cad395604edc3925a6944bc7e220bf1d8969`), with `Slice=background.slice`, `CPUWeight=1` and `ExecCondition=/usr/bin/kde-systemd-start-condition --condition "baloofilerc:Basic Settings:Indexing-Enabled:true"`, and `etc/xdg/autostart/baloo_file.desktop`, with `X-KDE-autostart-condition=baloofilerc:Basic Settings:Indexing-Enabled:true`.
- `debian/patches/series` holds one patch, `Disable-the-file-indexer-by-default.patch`: in `src/lib/baloosettings.kcfg` the default of `Indexing-Enabled` goes from `true` to `false`.

## Upstream Ananicy

Commit `1e2cc9a62ba3b6793e59da66aa0039f89e1ad49f`, by `git clone https://github.com/Nefelim4ag/Ananicy.git`.

| Copy | SHA-256 |
|---|---|
| `ananicy.py` | `ffc9975adea5a0eaede09119bcb69cf0579465d93df1b1e1402447a1b0f43882` |

- Read at lines 175–186, 628–636 and 700–730.

## The CachyOS catalogue beside system76-scheduler's list

Read from `../task-9.12-related-work-prose/sources/S3-19/ananicy-rules`, commit `03ef03fbf7e834385377432ccecaedd32e3414bb`, by a script that parses every `.rules` line as JSON: 15 811 names. Of system76-scheduler's 65 names, 20 are in the catalogue. Two carry the opposite direction: `steam`, `games` nice -5 against the catalogue's `Launcher` nice 16, and `heroic`, `games` nice -5 against `Service` nice 10. The catalogue gives `code`, `chrome`, `firefox`, `soffice.bin`, `bash` and `gnome-terminal-server` its type `Doc-View`, nice -4; `melt` and `node` `BG_CPUIO`, nice 16; `ffmpeg` and `blender` `Heavy_CPU`, nice 9. It has no entry for `kdenlive_render`, `HandBrakeCLI`, `python3`, `duplicity`, `cc1`, `zstd`, `dockerd`, `unattended-upgrade` or `gnome-software`. The script was not kept.

## The names in the compiled core workload files

The 129 files of `dataset/build/coreset-single/c*.workload.json`, read on 2026-12-19: among the names of their `arrive` events and `processes` are `unattended-upgr`, `dkms`, `make`, `7z`, `tracker-miner-f`, `kdenlive_render`, `melt-7`, `baloo_file`, `duplicity`, `deja-dup`, `deja-dup-monito`, `python`, `HandBrakeCLI` and `steamcmd`. The script was not kept.
