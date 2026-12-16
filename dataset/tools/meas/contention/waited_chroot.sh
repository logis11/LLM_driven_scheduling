#!/usr/bin/env bash
# waited_chroot.sh build | mount <dir> | umount <dir> — the automatic upgrade of waited.py's situation C
# (_dev/docs/plan/jioh/llm-priority-speed-measurement.md).
#
#   build   the DKMS campaign's state (background/run.sh, dkms_job): the Ubuntu 24.04 default layer, the HWE kernel and
#           nvidia-driver-595-open, with the day's security kernel downloaded and not installed
#   mount   a fresh overlay of that state at <dir>, ready to run the install stage in: every condition installs the same
#           upgrade from the same start
#   umount  the overlay dropped, with all the stage wrote
#
# The functions are background/run.sh's own, read from it by name.
set -u
export PROBE_OUT="${MEAS_OUT:-/tmp/meas}"
MEAS="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
HERE="$MEAS/background"                       # the functions read upgrade-layer.txt beside run.sh
source "$MEAS/probe/common.sh"
unmeasured() { "$@"; }
source <(sed -n '/^UPG_T0=/,/^upg_after() {/p' "$HERE/run.sh" | sed '$d'; sed -n '/^dkms_state() {/,/^}/p' "$HERE/run.sh")
for f in upg_mount upg_umount upg_sources upg_build upg_download dkms_state; do
  declare -F "$f" > /dev/null || { echo "waited_chroot.sh: $f not found in background/run.sh" >&2; exit 1; }
done
WORK="$(cat /tmp/waited-work 2>/dev/null)"

case "$1" in
  build)
    R=/; [ "$(df -B1 --output=avail /mnt 2>/dev/null | tail -1)" -gt "$(df -B1 --output=avail / | tail -1)" ] 2>/dev/null && R=/mnt
    WORK="${R%/}/meas-work"; sudo mkdir -p "$WORK"; sudo chown "$(id -u):$(id -g)" "$WORK"; echo "$WORK" > /tmp/waited-work
    rec chroot.work "$WORK"
    UPG_T0=20260922T170000Z; UPG_T1=20260924T000000Z   # dkms_job's
    r="$WORK/chroot"
    upg_build "$r"; upg_mount "$r"; dkms_state "$r"; upg_download "$r"; upg_umount "$r"
    df -B1 --output=target,avail / "$WORK" > "$OUT/df.chroot.txt" ;;
  mount)
    sudo rm -rf "$WORK/ov"; sudo mkdir -p "$WORK/ov/upper" "$WORK/ov/work" "$2"
    sudo mount -t overlay overlay -o "lowerdir=$WORK/chroot,upperdir=$WORK/ov/upper,workdir=$WORK/ov/work" "$2" || exit 1
    upg_mount "$2" ;;
  umount)
    upg_umount "$2"; sudo umount -l "$2"; sudo rm -rf "$WORK/ov" ;;
esac
