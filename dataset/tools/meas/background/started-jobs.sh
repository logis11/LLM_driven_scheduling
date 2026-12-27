#!/usr/bin/env bash
# started-jobs.sh — 14.8's five measured jobs (Phase 14; _dev/docs/spec/jioh/
# task-14.5-to-14.8-the-datasets-material.md, decision 21), each named for how its run starts. Sourced by run.sh,
# whose states and instruments they use. One phase a job, named as the job.
#
#   typed-upgrade  `apt upgrade` the user types, in upg_job's state: the same day, the same layer, the lists and the
#                  packages already fetched by the stock download stage. The counterpart of `upgrade`.
#   typed-kernel   `apt upgrade` the user types, in dkms_job's state: the security kernel, whose headers' hook runs
#                  DKMS. The job is the processes under the DKMS hooks, as `dkms`'s is. The counterpart of `dkms`.
#   backup-now     the "Back Up Now" button of Déjà Dup's window, in dd_job's state. The counterpart of `dejadup`.
#   apt-daily      apt-daily.service's ExecStart, `apt.systemd.daily update`: the lists of the day before in place, the
#                  day's lists and packages fetched over 9.7 D11's shaped link.
#   snap-refresh   snapd's refresh of Firefox from the stable revision before to the stable one, over the same link,
#                  asked of the daemon by the driver: the store answers a request snapd marks as scheduled with "no
#                  updates available" at its own choice (store/store_action.go, Snap-Refresh-Reason;
#                  overlord/snapstate/storehelpers.go, "throttled by the store to balance load"), and the tasks after
#                  the answer are the same (the method note's §8). snapd's record of its last refresh is set to now, so
#                  it starts none of its own in the phase.
#
# A typed command runs on a pseudo-terminal (script(1), on the harness CPUs), as a command typed in a terminal does;
# `-y` stands for the user's answer to apt's one question.
CHROOT_PATH=/usr/local/sbin:/usr/local/bin:/usr/sbin:/usr/bin:/sbin:/bin
SNAP_NAME=firefox; SNAP_FROM="${MEAS_SNAP_FROM:-9362}"; SNAP_TO="${MEAS_SNAP_TO:-9387}"   # 162.0.1-1, 162.0.2-1 (amd64)

started_venue() {   # the kernel's transparent huge pages in `always` mode, the runner's own when 9.10's jobs were measured
  rec thp.default.enabled "$(cat /sys/kernel/mm/transparent_hugepage/enabled 2>/dev/null)"
  echo always | sudo tee /sys/kernel/mm/transparent_hugepage/enabled > /dev/null; rec thp.set.rc "$?"
  rec thp.enabled "$(cat /sys/kernel/mm/transparent_hugepage/enabled 2>/dev/null)"; rec kernel.release "$(uname -r)"
}
typed() {   # typed <phase> <root> <env> <command line>: the command on a pty, pinned to the measured CPU in the chroot
  local ph="$1" r="$2" env="$3" line="$4"
  export MEAS_PIN=harness
  phase "$ph" -- timeout 7200 script -qefc \
    "sudo taskset -c $MEAS_CPU chroot $r /usr/bin/env -i PATH=$CHROOT_PATH LANG=en_US.UTF-8 TERM=xterm-256color $env $line" /dev/null
  export MEAS_PIN=load
}
typed_upgrade_job() {
  local r="$WORK/chroot"
  sudo rm -rf "$r"; upg_build "$r"; upg_mount "$r"; upg_download "$r"
  typed typed-upgrade "$r" "" "apt upgrade -y"
  upg_after "$r"; upg_umount "$r"
}
typed_kernel_job() {
  local r="$WORK/chroot"
  UPG_T0="${MEAS_DKMS_T0:-20260922T170000Z}"; UPG_T1="${MEAS_DKMS_T1:-20260924T000000Z}"   # dkms_job's
  sudo rm -rf "$r"; upg_build "$r"; upg_mount "$r"; dkms_state "$r"; upg_download "$r"
  typed typed-kernel "$r" "OMP_NUM_THREADS=8" "apt upgrade -y"
  upg_after "$r"; dkms_after "$r"; upg_umount "$r"
}

# ---- over the shaped link ----
shaped_phase() {   # shaped_phase <name> <cmd...>: one phase over D11's link, the bytes through it recorded
  local name="$1" rx0; shift
  shape_on; rx0="$(netc rx_bytes)"
  phase "$name" -- "$@"
  rec "net.$name.rx_bytes" "$(( $(netc rx_bytes) - rx0 ))"; rec "shape.$name" "$SHAPED"
  tc -s qdisc show dev ifb0 > "$OUT/tc.$name.txt" 2>&1
  rec "shape.$name.through_ifb_bytes" "$(grep -m1 -oE 'Sent [0-9]+ bytes' "$OUT/tc.$name.txt" | grep -oE '[0-9]+')"
  shape_off
}
apt_daily_job() {
  local r="$WORK/chroot" l f
  sudo rm -rf "$r"; upg_build "$r"; upg_mount "$r"; upg_sources "$r" "$UPG_T0"
  unmeasured sudo chroot "$r" apt-get update > "$OUT/apt-daily.t0-update.log" 2>&1; rec apt-daily.t0_update.rc "$?"
  # the snapshot service names the day in the URL, and apt a list by its URL: the lists of T0 take T1's names, so apt
  # finds yesterday's lists where a desktop's archive host, whose URL does not change, leaves them
  l="$r/var/lib/apt/lists"
  for f in $(sudo ls "$l" | grep "$UPG_T0"); do sudo mv "$l/$f" "$l/${f/$UPG_T0/$UPG_T1}"; done
  sudo ls -l "$l" > "$OUT/apt-daily.lists.before.txt"; rec apt-daily.lists.before "$(sudo ls "$l" | grep -c "$UPG_T1")"
  # what yesterday's update left beside its lists. command-not-found's database: its record names the lists it was made
  # from, so it is made again from the renamed ones, and the run finds it current where the day changed no Commands list.
  # update-notifier's check: its stamp takes T0, as the day's lists carry the archive's own times and are read against it
  sudo chroot "$r" /usr/lib/cnf-update-db > /dev/null 2>&1; rec apt-daily.cnf_t0.rc "$?"
  sudo touch -d "${UPG_T0:0:4}-${UPG_T0:4:2}-${UPG_T0:6:2} 00:00:00 UTC" "$r/var/lib/update-notifier/updates-available"; rec apt-daily.stamp_t0.rc "$?"
  local cnf stamp; cnf="$(sudo stat -c %i:%Y "$r/var/lib/command-not-found/commands.db")"
  stamp="$(sudo stat -c %i:%Y "$r/var/lib/update-notifier/updates-available")"
  upg_sources "$r" "$UPG_T1"
  export MEAS_PIN=none
  shaped_phase apt-daily sudo taskset -c "$MEAS_CPU" chroot "$r" /usr/bin/env -i PATH="$CHROOT_PATH" LANG=en_US.UTF-8 \
    /usr/lib/apt/apt.systemd.daily update < /dev/null
  export MEAS_PIN=load
  sudo ls -l "$l" > "$OUT/apt-daily.lists.after.txt"
  [ "$(sudo stat -c %i:%Y "$r/var/lib/command-not-found/commands.db")" = "$cnf" ]; rec apt-daily.cnf_rebuilt "$?"
  [ "$(sudo stat -c %i:%Y "$r/var/lib/update-notifier/updates-available")" = "$stamp" ]; rec apt-daily.apt_check_ran "$?"
  ls -l "$r/var/cache/apt/archives/" > "$OUT/apt-daily.archives.txt" 2>&1
  rec apt-daily.downloaded "$(ls "$r/var/cache/apt/archives/" | grep -c '\.deb$')"
  sudo cp "$r/var/log/unattended-upgrades/unattended-upgrades.log" "$OUT/apt-daily.uu.log" 2>/dev/null
  upg_umount "$r"
}
snap_refresh_job() {
  local st=/var/lib/snapd/state.json
  # every snap current but Firefox, so the refresh is Firefox's alone
  sudo snap refresh > "$OUT/snap.refresh-all.log" 2>&1; rec snap.refresh_all.rc "$?"
  sudo snap install "$SNAP_NAME" --revision="$SNAP_FROM" --channel=latest/stable > "$OUT/snap.install.log" 2>&1; rec snap.install.rc "$?"
  /usr/bin/snap list --all > "$OUT/snap.before.txt" 2>&1; /usr/bin/snap version > "$OUT/snap.version.txt" 2>&1
  /usr/bin/snap refresh --time > "$OUT/snap.time.before.txt" 2>&1
  rec snap.from "$(awk -v n="$SNAP_NAME" '$1 == n {print $3}' "$OUT/snap.before.txt" | tail -1)"
  sudo snap get system > "$OUT/snap.system.txt" 2>&1
  sudo systemctl stop snapd.socket snapd.service; rec snap.stop.rc "$?"
  # the daemon, and every process it starts, on the measured CPU
  sudo mkdir -p /etc/systemd/system/snapd.service.d
  printf '[Service]\nCPUAffinity=%s\n' "$MEAS_CPU" | sudo tee /etc/systemd/system/snapd.service.d/meas.conf > /dev/null
  sudo systemctl daemon-reload
  sudo python3 - "$st" > "$OUT/snap.last-refresh.txt" 2>&1 <<'PY'
import datetime, json, os, sys
p = sys.argv[1]; st = os.stat(p); s = json.load(open(p)); d = s["data"]
print("was", d.get("last-refresh"), "hold", d.get("refresh-hold"))
d["last-refresh"] = datetime.datetime.now(datetime.timezone.utc).isoformat()
d.pop("refresh-hold", None)
json.dump(s, open(p + ".new", "w")); os.chmod(p + ".new", st.st_mode & 0o777); os.chown(p + ".new", st.st_uid, st.st_gid)
os.replace(p + ".new", p); print("now", d["last-refresh"])
PY
  rec snap.last_refresh.rc "$?"
  export MEAS_PIN=harness
  shaped_phase snap-refresh sudo python3 "$HERE/snap_refresh_run.py" "$OUT" snap-refresh "$SNAP_NAME"
  export MEAS_PIN=load
  sudo chown "$(id -u):$(id -g)" "$OUT"/* 2>/dev/null
  /usr/bin/snap list --all > "$OUT/snap.after.txt" 2>&1; /usr/bin/snap changes > "$OUT/snap.changes.txt" 2>&1
  rec snap.to "$(/usr/bin/snap list "$SNAP_NAME" 2>/dev/null | awk 'NR == 2 {print $3}')"
  # the stable channel moved during the campaign: another job, not a repeat
  rec snap.target "$( [ "$(sed -n 's/^snap\.to=//p' "$KV" | tail -1)" = "$SNAP_TO" ] && echo ok || echo moved)"
  sudo journalctl -u snapd --no-pager -n 200 > "$OUT/snap.journal.txt" 2>&1
}
