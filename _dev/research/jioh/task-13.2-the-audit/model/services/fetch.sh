#!/bin/bash
# fetch.sh <release-tag> <asset> [<expected-sha256>]
# Downloads one release asset into sources/<release-tag>/ and verifies its sha256 against
# dataset/meas-releases.yaml (or the given digest, for a release the registry does not list).
# Reuses a file already there whose sha256 matches.
set -euo pipefail
REPO=/Users/jiohin/Desktop/future-of-sw/LLM_driven_shceduling
tag=$1; asset=$2; want=${3:-}
if [ -z "$want" ]; then
  want=$(grep -F "name: $asset," "$REPO/dataset/meas-releases.yaml" | sed -E 's/.*sha256: ([0-9a-f]{64}).*/\1/' | head -1)
fi
[ -n "$want" ] || { echo "no sha256 for $asset" >&2; exit 2; }
dir="$REPO/_dev/research/jioh/task-13.2-the-audit/sources/$tag"
mkdir -p "$dir"
f="$dir/$asset"
if [ -f "$f" ] && [ "$(shasum -a 256 "$f" | cut -d' ' -f1)" = "$want" ]; then echo "reuse $asset"; exit 0; fi
gh release download "$tag" -R logis11/LLM_driven_shceduling -p "$asset" -D "$dir" --clobber
got=$(shasum -a 256 "$f" | cut -d' ' -f1)
if [ "$got" != "$want" ]; then echo "SHA MISMATCH $asset: $got != $want" >&2; rm -f "$f"; exit 3; fi
echo "ok $asset $got"
