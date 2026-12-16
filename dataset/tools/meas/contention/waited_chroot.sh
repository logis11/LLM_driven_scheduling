#!/usr/bin/env bash
# waited_chroot.sh build | mount <dir> | umount <dir> — the automatic upgrade of waited.py's situation C
# (_dev/docs/plan/jioh/llm-priority-speed-measurement.md).
#
#   build   an Ubuntu 24.04 chroot, current but for its kernel headers, which are the release's 6.8.0-31, with NVIDIA's
#           open driver source under DKMS; the stock download stage (`apt.systemd.daily update`) then fetches the current
#           headers and leaves them to install. The install stage upgrades them, and their package script has DKMS build
#           the driver for the new kernel
#   mount   a fresh overlay of that state at <dir>, ready to run the install stage in: every condition installs the same
#           upgrade from the same start
#   umount  the overlay dropped, with all the stage wrote
#
# The chroot's /run is its own tmpfs, never the runner's, so the packages' scripts cannot reach the runner's systemd
# (background/run.sh, upg_mount).
set -u
export PROBE_OUT="${MEAS_OUT:-/tmp/meas}"
MEAS="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
source "$MEAS/probe/common.sh"
WORK=/meas-work
MIRROR=http://archive.ubuntu.com/ubuntu
DRIVER=nvidia-dkms-580-open
IN=(/usr/bin/env -i PATH=/usr/local/sbin:/usr/local/bin:/usr/sbin:/usr/bin:/sbin:/bin LANG=C.UTF-8 DEBIAN_FRONTEND=noninteractive)

mounts() {
  local r="$1"
  sudo mount -t proc proc "$r/proc"; sudo mount -t sysfs sys "$r/sys"
  sudo mount --bind /dev "$r/dev"; sudo mount --bind /dev/pts "$r/dev/pts"
  sudo mount -t tmpfs -o mode=755 tmpfs "$r/run"; sudo mkdir -p "$r/run/lock"
  sudo rm -f "$r/etc/resolv.conf"; sudo cp -L /etc/resolv.conf "$r/etc/resolv.conf"
}
umounts() { local m; for m in run dev/pts dev sys proc; do sudo umount -l "$1/$m" 2>/dev/null; done; }
step() { local key="$1" t0; shift; t0=$(date +%s); "$@" < /dev/null > "$OUT/$key.log" 2>&1; rec "$key.rc" "$?"; rec "$key.s" "$(( $(date +%s) - t0 ))"; }

case "$1" in
  build)
    r="$WORK/chroot"; sudo mkdir -p "$WORK"
    step chroot.layer sudo timeout 900 mmdebstrap --mode=root --variant=apt --format=directory --include=unattended-upgrades,ca-certificates \
      --aptopt='Acquire::Retries "5"' noble "$r" "deb $MIRROR noble main restricted universe" \
      "deb $MIRROR noble-updates main restricted universe" "deb $MIRROR noble-security main restricted universe"
    mounts "$r"
    step chroot.apt-update sudo chroot "$r" "${IN[@]}" apt-get update
    old="$(sudo chroot "$r" "${IN[@]}" apt-cache madison linux-headers-generic | awk '$6 == "noble/main" {print $3}')"; rec chroot.headers.old "$old"
    step chroot.headers sudo timeout 900 chroot "$r" "${IN[@]}" apt-get install -y --no-install-recommends "linux-headers-generic=$old"
    step chroot.driver sudo timeout 1500 chroot "$r" "${IN[@]}" apt-get install -y --no-install-recommends "$DRIVER"
    rec chroot.dkms "$(sudo chroot "$r" "${IN[@]}" dkms status 2>&1 | paste -sd';' -)"
    sudo chroot "$r" "${IN[@]}" apt-get clean
    sudo cat "$r/etc/apt/apt.conf.d/20auto-upgrades" > "$OUT/chroot.20auto-upgrades.txt"
    step chroot.download sudo timeout 900 chroot "$r" "${IN[@]}" /usr/lib/apt/apt.systemd.daily update
    rec chroot.downloaded "$(sudo ls "$r/var/cache/apt/archives/" | grep '\.deb$' | paste -sd, -)"
    umounts "$r"
    case "$(sudo ls "$r/var/cache/apt/archives/")" in *linux-headers-6.8.0-*-generic_*) ;; *) echo "no kernel headers waiting to install" >&2; exit 1 ;; esac ;;
  mount)
    sudo rm -rf "$WORK/ov"; sudo mkdir -p "$WORK/ov/upper" "$WORK/ov/work" "$2"
    sudo mount -t overlay overlay -o "lowerdir=$WORK/chroot,upperdir=$WORK/ov/upper,workdir=$WORK/ov/work" "$2" || exit 1
    mounts "$2" ;;
  umount)
    umounts "$2"; sudo umount -l "$2"; sudo rm -rf "$WORK/ov" ;;
esac
