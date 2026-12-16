#!/usr/bin/env bash
# waited_setup.sh <A|B|C> — what one job of the waited-for-job measurement installs before waited.py measures
# (_dev/docs/plan/jioh/llm-priority-speed-measurement.md). Every step records its rc (common.sh).
set -u
export PROBE_OUT="${MEAS_OUT:-/tmp/meas}"
HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"; MEAS="$(cd "$HERE/.." && pwd)"
source "$MEAS/probe/common.sh"
SITUATION="$1"

# where the machine's own automatic upgrade sits: its service's slice, as the installed system has it
systemctl show apt-daily-upgrade.service -p Slice -p FragmentPath -p CPUWeight -p Nice -p CPUSchedulingPolicy > "$OUT/apt-daily-upgrade.txt" 2>&1
{ systemctl show user.slice system.slice -p Id -p CPUWeight -p ControlGroup; cat /sys/fs/cgroup/cgroup.subtree_control; } > "$OUT/slices.txt" 2>&1

sudo apt-get update > /dev/null 2>&1
sudo apt-get install -y --no-install-recommends xvfb xdotool imagemagick x11-apps python3-xlib python3-websocket dbus-x11 \
  > "$OUT/apt.x.log" 2>&1; rec apt.x.rc "$?"
rec chrome.version "$(google-chrome --version 2>/dev/null)"

linux_tree() {
  sudo apt-get install -y --no-install-recommends flex bison libssl-dev libelf-dev bc xz-utils build-essential zstd \
    > "$OUT/apt.build.log" 2>&1; rec apt.build.rc "$?"
  wget -q --tries=5 --waitretry=15 --retry-connrefused https://cdn.kernel.org/pub/linux/kernel/v6.x/linux-6.6.tar.xz \
    -O /tmp/linux-6.6.tar.xz; rec corpus.wget.rc "$?"
  rec corpus.sha256 "$(sha256sum /tmp/linux-6.6.tar.xz | cut -d' ' -f1)"
  tar -xf /tmp/linux-6.6.tar.xz -C /tmp; rec corpus.untar.rc "$?"
}

case "$SITUATION" in
  A)
    python3 -m venv /tmp/venv > "$OUT/venv.log" 2>&1; rec venv.rc "$?"
    /tmp/venv/bin/pip install --index-url https://download.pytorch.org/whl/cpu torch==2.14.0 > "$OUT/pip.torch.log" 2>&1; rec pip.torch.rc "$?"
    /tmp/venv/bin/pip install sympy==1.13.3 pytest==8.3.4 hypothesis==6.122.3 > "$OUT/pip.pytest.log" 2>&1; rec pip.pytest.rc "$?"
    cp "$MEAS/build/train.py" /tmp/train.py
    # one unmeasured pass of each, so the files are in the page cache and compiled before the first condition
    /tmp/venv/bin/python3 /tmp/train.py 20 > "$OUT/train.warmup.txt" 2>&1; rec train.warmup.rc "$?"
    (cd /tmp && /tmp/venv/bin/python3 -m pytest -q -p no:cacheprovider --pyargs sympy.core) > "$OUT/pytest.warmup.txt" 2>&1; rec pytest.warmup.rc "$?" ;;
  B)
    linux_tree
    make -C /tmp/linux-6.6 defconfig > "$OUT/defconfig.log" 2>&1; rec corpus.defconfig.rc "$?"
    make -C /tmp/linux-6.6 -j4 prepare scripts > "$OUT/prepare.log" 2>&1; rec build.prepare.rc "$?"
    sudo apt-get install -y --no-install-recommends obs-studio libgl1-mesa-dri ffmpeg > "$OUT/apt.obs.log" 2>&1; rec apt.obs.rc "$?"
    rec obs.version "$(dpkg-query -W -f '${Version}' obs-studio 2>/dev/null)" ;;
  C)
    linux_tree
    sudo DEBIAN_FRONTEND=noninteractive apt-get install -y --no-install-recommends mmdebstrap > "$OUT/apt.mmdebstrap.log" 2>&1; rec apt.mmdebstrap.rc "$?"
    bash "$HERE/waited_chroot.sh" build || { finish_report; exit 1; } ;;
esac
finish_report
