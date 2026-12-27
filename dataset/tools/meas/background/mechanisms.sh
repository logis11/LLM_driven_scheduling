#!/usr/bin/env bash
# mechanisms.sh — the single runs of 14.8's candidates (Phase 14; _dev/docs/spec/jioh/
# task-14.5-to-14.8-the-datasets-material.md, decision 21). Sourced by run.sh; the job is `mechanisms`.
#
# Each candidate of the census of mechanisms (_dev/research/jioh/task-14.5-to-14.8-the-datasets-material/
# records/census.txt) is run once, its unit's ExecStart as the census holds it, and its CPU total read. Not a
# measurement: no value of the library comes from it.
#
# A candidate runs in a cgroup of its own on the measured CPU; its CPU total is the cgroup's cpu.stat once every
# process of it has ended, so a child or a process left in the background is counted. Work a daemon carries out
# (fwupd, snapd) is the growth of the daemon's own service cgroup, unpinned, recorded beside the client's.
# Where the candidate is a package of the default desktop layer it runs in run.sh's chroot, at 9.10 D36's day
# (installed at T0, the archive at T1); what needs a disk, systemd or snapd runs on the runner itself.
#
# Not run: logrotate and man-db (nice 19 by their units, so no candidates); apt-daily-upgrade (measured,
# `package-upgrade`); ubuntu-report (it posts a report to Canonical); /etc/cron.daily/google-chrome (Chrome's).
MECH_ENV="PATH=/usr/local/sbin:/usr/local/bin:/usr/sbin:/usr/bin:/sbin:/bin LANG=en_US.UTF-8"

mech_stat() { sed -n "s/^$2 //p" "$1/cpu.stat" 2>/dev/null; }
mech_unit_usec() { local v; v="$(mech_stat "/sys/fs/cgroup/system.slice/$1" usage_usec)"; echo "${v:-0}"; }

mech() {   # mech <name> <chroot or -> <cmd...>: one run in its own cgroup, its CPU total recorded
  local name="$1" root="$2" cg t0 i; shift 2
  cg="/sys/fs/cgroup/meas-mech-$name"; sudo mkdir -p "$cg"
  local -a pre=(/usr/bin/env -i $MECH_ENV)
  [ "$root" != - ] && pre=(chroot "$root" "${pre[@]}")
  t0=$(date +%s%6N)
  sudo taskset -c "$MEAS_CPU" sh -c 'echo $$ > "$1/cgroup.procs"; shift; exec "$@"' _ "$cg" \
    timeout 1800 "${pre[@]}" "$@" < /dev/null > "$OUT/mech.$name.log" 2>&1
  rec "mech.$name.rc" "$?"
  for i in $(seq 60); do grep -q '^populated 0' "$cg/cgroup.events" && break; sleep 1; done
  rec "mech.$name.wall_ms" "$(( ($(date +%s%6N) - t0) / 1000 ))"
  rec "mech.$name.cpu_usec" "$(mech_stat "$cg" usage_usec)"
  rec "mech.$name.left_running" "$(sudo cat "$cg/cgroup.procs" | wc -l)"
  echo 1 | sudo tee "$cg/cgroup.kill" > /dev/null; sleep 1; sudo rmdir "$cg" 2>/dev/null
}
mech_daemon() {   # mech_daemon <name> <unit> <cmd...>: a client on the runner and the daemon that does its work
  local name="$1" unit="$2" a; shift 2
  sudo systemctl start "$unit" > /dev/null 2>&1; sleep 5
  a="$(mech_unit_usec "$unit")"
  mech "$name" - "$@"; sleep 5
  rec "mech.$name.daemon_cpu_usec" "$(( $(mech_unit_usec "$unit") - a ))"
}

mech_job() {
  local r="$WORK/chroot" y
  sudo rm -rf "$r"; upg_build "$r"; upg_mount "$r"; upg_sources "$r" "$UPG_T1"

  # ---- the timers' services, in the default layer ----
  mech apt-daily "$r" /usr/lib/apt/apt.systemd.daily update
  rec mech.apt-daily.downloaded "$(ls "$r/var/cache/apt/archives/" | grep -c '\.deb$')"
  mech dpkg-db-backup "$r" /usr/libexec/dpkg/dpkg-db-backup
  mech motd-news "$r" /etc/update-motd.d/50-motd-news --force
  mech apport-autoreport "$r" /usr/share/apport/whoopsie-upload-all --timeout 20
  mech ua-timer "$r" /usr/bin/python3 /usr/lib/ubuntu-advantage/timer.py
  mech update-notifier-download "$r" /usr/lib/update-notifier/package-data-downloader
  mech update-notifier-motd "$r" /usr/lib/ubuntu-release-upgrader/release-upgrade-motd
  mech systemd-tmpfiles-clean "$r" systemd-tmpfiles --clean
  mech launchpadlib-cache-clean "$r" sh -c 'mkdir -p /root/.launchpadlib/api.launchpad.net/cache; exec find /root/.launchpadlib/api.launchpad.net/cache -type f -mtime +30 -delete'
  mech sysstat-collect "$r" /usr/lib/sysstat/sa1 1 1
  y="$(date --date=yesterday +%d)"   # a day of the timer's samples, 144, for the summary to read
  unmeasured sudo chroot "$r" /usr/lib/sysstat/sadc -F -L -S DISK 1 144 "/var/log/sysstat/sa$y" > "$OUT/mech.sadc.log" 2>&1; rec mech.sadc.rc "$?"
  mech sysstat-summary "$r" /usr/lib/sysstat/sa2 -A
  # anacron with -n, its jobs' start delays skipped; /run/systemd/system present, as on the desktop, where the daily
  # scripts that have a timer do nothing
  sudo mkdir -p "$r/run/systemd/system"
  mech anacron "$r" /usr/sbin/anacron -d -q -s -n
  sudo rmdir "$r/run/systemd/system"
  mech session-migration "$r" /usr/bin/session-migration
  mech rewrite-launchers "$r" /usr/libexec/xdg-desktop-portal-rewrite-launchers
  mech xdg-user-dirs "$r" xdg-user-dirs-update

  # ---- on the runner: the disk, fwupd, snapd ----
  mech e2scrub-all - /sbin/e2scrub_all
  mech fstrim - /sbin/fstrim --listed-in /etc/fstab:/proc/self/mountinfo --verbose --quiet-unsupported
  mech snap-repair - /usr/lib/snapd/snap-repair run
  sudo DEBIAN_FRONTEND=noninteractive apt-get install -y fwupd > "$OUT/apt.fwupd.log" 2>&1; rec apt.fwupd.rc "$?"
  mech_daemon fwupd-refresh fwupd.service /usr/bin/fwupdmgr refresh
  # snapd's own refresh, which no timer or unit starts (the census does not hold it): Firefox, the desktop's largest
  # application snap, taken from its ESR channel to the desktop's
  sudo snap install firefox --channel=esr/stable > "$OUT/snap.install.log" 2>&1; rec snap.install.rc "$?"
  /usr/bin/snap list > "$OUT/snap.before.txt" 2>&1
  mech_daemon snap-refresh snapd.service /usr/bin/snap refresh firefox --channel=latest/stable
  /usr/bin/snap list > "$OUT/snap.after.txt" 2>&1

  # ---- the user's own upgrade, last: it changes the layer ----
  mech typed-apt-update "$r" apt update
  mech typed-apt-upgrade "$r" apt upgrade -y
  upg_after "$r"; upg_umount "$r"
}
