#!/usr/bin/env bash
# Reproduce every reading of model/playback-game.md from the repository root, after the assets are fetched into
# sources/<release>/ and extracted as below (verify.py checks each asset's sha256 first). The extracted folders are
# data; nothing inside them is executed. Python runs with -I.
#
#   sources/meas-ci-2026-09-18/x-playback-six/   meas-playback-six.zip: mpv-video r1 r2 r4 r6 r7, mpv-audio r1-r5
#   sources/meas-ci-2026-09-20/x/                meas-playback-webrtc.zip: webrtc r1-r5
#   sources/meas-ci-2026-09-14/x/                meas-playback.zip (the unpinned D3 campaign): every folder
#   sources/meas-ci-desktop-2026-09-20/x/<asset>/  element r1-r3, steam r1-r3
#   sources/meas-ci-desktop-2026-10-05b/x/<asset>/ chrome-hidden r1-r5
set -euo pipefail
A=_dev/research/jioh/task-13.2-the-audit
M=$A/model/playback-game
S=$A/sources
PY="python3 -I"
$PY $M/verify.py $S --digest meas-ci-2026-09-14/meas-playback.zip=18ab9a376f467ed72ee6ee7063c31ff5be309ce82200e3da265b457a781772c1
$PY $M/isolated.py > $M/isolated.json
$PY $M/launch.py > $M/launch.jsonl
mkdir -p $M/out $M/out-unpinned $M/out-desktop
rep() { basename "$1" | sed 's/.*-r\([0-9]*\)-full.*/\1/'; }
for d in $S/meas-ci-2026-09-18/x-playback-six/playback-mpv-video-from10/*/meas-playback-mpv-video-r*-full; do
  $PY $M/records.py "$d" play --ref vo --cycle-rule min_run_ms --cycle-value 1.0 --cycle-spacing 16.7 --json $M/out/mpv-video-r$(rep "$d").json > /dev/null
done
for d in $S/meas-ci-2026-09-18/x-playback-six/playback-mpv-audio-from10/*/meas-playback-mpv-audio-r*-full; do
  $PY $M/records.py "$d" play --ref ao --cycle-rule silence_ms --cycle-value 5.0 --json $M/out/mpv-audio-r$(rep "$d").json > /dev/null
done
for d in $S/meas-ci-2026-09-20/x/playback-webrtc-from245/*/meas-playback-webrtc-r*-full; do
  $PY $M/records.py "$d" play --ref utility/AudioWorkerThre --cycle-rule silence_ms --cycle-value 5.0 --json $M/out/webrtc-r$(rep "$d").json > /dev/null
done
X=$S/meas-ci-2026-09-14/x
for k in 1 2 3 4 5; do
  $PY $M/records.py $X/meas-playback-mpv-video-r$k-full play --ref vo --cycle-rule min_run_ms --cycle-value 1.0 --cycle-spacing 16.7 --json $M/out-unpinned/mpv-video-r$k.json > /dev/null
  $PY $M/records.py $X/meas-playback-mpv-audio-r$k-full play --ref ao --cycle-rule silence_ms --cycle-value 5.0 --json $M/out-unpinned/mpv-audio-r$k.json > /dev/null
  $PY $M/records.py $X/meas-playback-webrtc-r$k-full play --ref utility/AudioWorkerThre --cycle-rule silence_ms --cycle-value 5.0 --json $M/out-unpinned/webrtc-r$k.json > /dev/null
done
for k in 1 2 3; do
  $PY $M/records.py $S/meas-ci-desktop-2026-09-20/x/meas-desktop-element-r$k/meas-desktop-element-r$k-full idle --json $M/out-desktop/element-idle-r$k.json > /dev/null
  $PY $M/records.py $S/meas-ci-desktop-2026-09-20/x/meas-desktop-steam-r$k/meas-desktop-steam-r$k-full shown --json $M/out-desktop/steam-shown-r$k.json > /dev/null
done
for d in $S/meas-ci-desktop-2026-10-05b/x/*; do
  $PY $M/records.py "$d" steady --only-role renderer --per-process --json $M/out-desktop/hidden-renderer-steady-r$(rep "$d").json > /dev/null
done
for o in out out-unpinned out-desktop; do $PY $M/summarise.py $M/$o > $M/$o.summary.txt; done
