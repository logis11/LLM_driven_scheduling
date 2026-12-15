#!/usr/bin/env bash
# setup.sh <A|B> — what one job of the headroom probe installs before run.py measures
# (_dev/docs/plan/jioh/linux-headroom-probe.md). The programs are the campaigns' own: VS Code as probe/appdefs.sh
# defines it, the linux-6.6 tree and the HandBrake preset as build/run.sh runs them. Writes $OUT/app.json, what
# run.py launches. Every step records its rc (common.sh); run.py stops where a program is missing.
set -u
export PROBE_OUT="${MEAS_OUT:-/tmp/meas}"
MEAS="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
source "$MEAS/probe/common.sh"
source "$MEAS/probe/appdefs.sh"
SITUATION="$1"
LAUNCH=""; POSTLAUNCH=""; ALTPRELUDE=""; CLASS=""

sudo apt-get update > /dev/null 2>&1
sudo apt-get install -y --no-install-recommends flex bison libssl-dev libelf-dev bc xz-utils build-essential \
  > "$OUT/apt.build.log" 2>&1; rec apt.build.rc "$?"
wget -q --tries=5 --waitretry=15 --retry-connrefused https://cdn.kernel.org/pub/linux/kernel/v6.x/linux-6.6.tar.xz \
  -O /tmp/linux-6.6.tar.xz; rec corpus.wget.rc "$?"
rec corpus.sha256 "$(sha256sum /tmp/linux-6.6.tar.xz | cut -d' ' -f1)"
tar -xf /tmp/linux-6.6.tar.xz -C /tmp; rec corpus.untar.rc "$?"
make -C /tmp/linux-6.6 defconfig > "$OUT/defconfig.log" 2>&1; rec corpus.defconfig.rc "$?"
rec gcc.version "$(gcc --version | head -1)"

if [ "$SITUATION" = A ]; then
  sudo apt-get install -y --no-install-recommends xvfb xdotool imagemagick x11-apps python3-xlib python3-websocket dbus-x11 \
    > "$OUT/apt.x.log" 2>&1; rec apt.x.rc "$?"
  start_xvfb   # the version check needs a display; run.py starts its own, in the probe's session slice
  appdef code
  build_gate || { finish_report; exit 1; }
  kill "$(cat "$OUT/xvfb.pid")" 2>/dev/null; sleep 1
  # the host tools built once, so every condition's build starts at the same point
  make -C /tmp/linux-6.6 -j4 prepare scripts > "$OUT/prepare.log" 2>&1; rec build.prepare.rc "$?"
else
  sudo apt-get install -y --no-install-recommends handbrake-cli ffmpeg > "$OUT/apt.handbrake.log" 2>&1; rec apt.handbrake.rc "$?"
  rec handbrake.version "$(HandBrakeCLI --version 2>/dev/null | head -1)"
  # build/run.sh's clip, 300 s of it: one encode outlasts a measured build
  ffmpeg -y -loglevel error -f lavfi -i "testsrc2=size=1280x720:rate=30" -f lavfi -i "sine=frequency=440" -t 300 \
    -c:v libx264 -preset ultrafast -c:a aac /tmp/clip.mp4 > "$OUT/clip.log" 2>&1; rec clip.rc "$?"
  # built once and cleaned, so the first measured build finds the same host tools and page cache as the rest
  # shellcheck disable=SC2086
  make -C /tmp/linux-6.6 -j4 $MEAS_BUILD_TARGETS > "$OUT/warmup.log" 2>&1; rec build.warmup.rc "$?"
  make -C /tmp/linux-6.6 clean > /dev/null 2>&1
fi
finish_report
LAUNCH="$LAUNCH" POSTLAUNCH="$POSTLAUNCH" ALTPRELUDE="$ALTPRELUDE" CLASS="$CLASS" python3 - > "$OUT/app.json" <<'PY'
import json, os
print(json.dumps({k.lower(): os.environ[k] for k in ("LAUNCH", "POSTLAUNCH", "ALTPRELUDE", "CLASS")}, indent=1))
PY
