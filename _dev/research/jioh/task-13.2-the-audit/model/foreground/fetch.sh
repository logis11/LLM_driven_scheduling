#!/bin/bash
# fetch.sh RELEASE ASSET SHA256 — download one released asset into sources/<release>/ unless a copy with the
# matching sha256 is already there; verify the sha256 either way. Run from the repository root.
set -euo pipefail
rel=$1; asset=$2; want=$3
dir=_dev/research/jioh/task-13.2-the-audit/sources/$rel
mkdir -p "$dir"
f=$dir/$asset
if [ -f "$f" ] && [ "$(shasum -a 256 "$f" | cut -d' ' -f1)" = "$want" ]; then
  echo "reuse $f"; exit 0
fi
df -h / | tail -1
gh release download "$rel" -R logis11/LLM_driven_shceduling -p "$asset" -D "$dir" --clobber
got=$(shasum -a 256 "$f" | cut -d' ' -f1)
if [ "$got" != "$want" ]; then echo "SHA MISMATCH $f $got != $want"; exit 1; fi
echo "ok $f $got"
