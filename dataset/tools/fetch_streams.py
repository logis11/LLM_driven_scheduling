#!/usr/bin/env python3
"""Fetch the per-thread streams into dataset/threads/ and verify each against its SHA-256 (13.3 spec, decision 13).

fetch_streams.py [--entry ENTRY,…] [--from DIR] [--register DIR --entry ENTRY] [--check]

dataset/thread-streams.yaml lists, per replayed entry, the release holding its streams and each asset with its
SHA-256. A file already in dataset/threads/ whose hash matches is kept; any other is downloaded from the release
(or, with --from, copied from a local fold-in output, dataset/tools/meas/thread_fold_in.py's --out) and verified; a
file whose hash differs is refused and removed. --check verifies without fetching and exits 1 on any file missing or
differing. --register writes an entry's asset list from a fold-in output, its hashes read from the files.
"""

import argparse
import gzip
import hashlib
import json
import os
import shutil
import sys
import urllib.request

import yaml

DATASET = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
REGISTRY = os.path.join(DATASET, "thread-streams.yaml")
CACHE = os.path.join(DATASET, "threads")


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for block in iter(lambda: f.read(1 << 20), b""):
            h.update(block)
    return h.hexdigest()


def load(path=REGISTRY):
    return yaml.safe_load(open(path))["entries"] or {}


def local_path(asset, cache=CACHE):
    return os.path.join(cache, asset["name"])


def _download(url, dest):
    tmp = dest + ".part"
    with urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": "dataset-fetch-streams"}),
                                timeout=300) as resp, open(tmp, "wb") as out:
        shutil.copyfileobj(resp, out)
    os.replace(tmp, dest)


def fetch(entries, only=None, source=None, cache=CACHE, check=False):
    """Returns [(asset name, state)], state one of `kept`, `fetched`, `missing`, `differs`."""
    os.makedirs(cache, exist_ok=True)
    out = []
    for name, e in sorted(entries.items()):
        if only and name not in only:
            continue
        for a in e["assets"]:
            dest = local_path(a, cache)
            if os.path.exists(dest) and sha256(dest) == a["sha256"]:
                out.append((a["name"], "kept"))
                continue
            if check:
                out.append((a["name"], "differs" if os.path.exists(dest) else "missing"))
                continue
            if source:
                shutil.copyfile(os.path.join(source, a["name"]), dest)
            else:
                _download(f"https://github.com/{e['repo']}/releases/download/{e['release']}/{a['name']}", dest)
            if sha256(dest) != a["sha256"]:
                os.remove(dest)
                raise SystemExit(f"{a['name']}: sha256 differs from dataset/thread-streams.yaml; removed")
            out.append((a["name"], "fetched"))
    return out


# a launch, an operation and a batch job: the phases whose processes start partway through a file (13.3 spec,
# decision 22); every other phase is the application's steady state
PASSING = ("launch", "op", "job")
# an editor while a job prints in it, where its own states are recorded beside it (14.9 spec, decision 12)
PRINTING = ("play", "driven-build")


def register(entries, entry, folded, release, repo, source):
    names = sorted(f for f in os.listdir(folded) if f.startswith(f"threads-{entry}-") and f.endswith(".json.gz"))
    if not names:
        raise SystemExit(f"no threads-{entry}-*.json.gz under {folded}")
    assets, keys, listed = [], set(), {}
    for n in names:
        p = os.path.join(folded, n)
        asset = {"name": n, "sha256": sha256(p), "bytes": os.path.getsize(p)}
        try:   # the phases each stream holds and their spans: what a file's draw reads without loading it
            with gzip.open(p, "rt") as handle:
                doc = json.load(handle)
            asset["repeat"] = doc["repeat"]
            asset["phases"] = {k: v["span_us"] for k, v in sorted(doc["phases"].items())}
            keys.update(tuple(t["key"]) for ph in doc["phases"].values() for t in ph["threads"])
            for k, ph in doc["phases"].items():
                listed.setdefault(k, set()).update((p["kind"], p["rank"]) for p in ph["procs"])
        except (OSError, ValueError, KeyError):
            pass
        assets.append(asset)
    entries[entry] = {"release": release, "repo": repo, "source": source, "assets": assets}
    passing = PASSING + (PRINTING if "driven-build" in listed else ())
    lasting = {key for k, procs in listed.items() if k not in passing for key in procs}
    if keys:   # every thread key of the entry's repeats (D1), in order: a thread task's id is its index here
        entries[entry]["keys"] = [list(k) for k in sorted(keys)]
    if lasting:   # the processes its steady phases' snapshots list, the application's lasting ones (13.3 D41)
        entries[entry]["lasting"] = [list(k) for k in sorted(lasting)]
    return entries


HEADER = """\
# dataset/thread-streams.yaml — where the per-thread streams of the replayed entries are kept (13.3 spec,
# decision 13): for each entry the GitHub release holding its streams, the raw campaign or campaigns they are folded
# from (`source`, a dataset/meas-releases.yaml tag or a list of them) and each asset's name, SHA-256 and size, with every thread key of
# the entry's repeats (`keys`) and the processes its steady phases list (`lasting`, 13.3 D41). Written by
# `dataset/tools/fetch_streams.py --register` from dataset/tools/meas/thread_fold_in.py's output; read by the same
# tool, which fetches each asset into dataset/threads/ and verifies it, and by the compiler, which pins each stream
# it reads by content in the manifest.

"""


def write(entries, path=REGISTRY):
    with open(path, "w") as f:
        f.write(HEADER)
        yaml.safe_dump({"entries": entries}, f, sort_keys=True, width=120)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--entry", default=None)
    ap.add_argument("--from", dest="source", default=None)
    ap.add_argument("--register", default=None, metavar="DIR")
    ap.add_argument("--release", default=None)
    ap.add_argument("--repo", default="logis11/LLM_driven_shceduling")
    ap.add_argument("--campaign", default=None)
    ap.add_argument("--check", action="store_true")
    a = ap.parse_args()
    entries = load() if os.path.exists(REGISTRY) else {}
    if a.register:
        if not (a.entry and a.release and a.campaign):
            raise SystemExit("--register needs --entry, --release and --campaign")
        write(register(entries, a.entry, a.register, a.release, a.repo,
                       a.campaign.split(",") if "," in a.campaign else a.campaign))
        print(f"{a.entry}: {len(entries[a.entry]['assets'])} assets registered")
        return
    got = fetch(entries, set(a.entry.split(",")) if a.entry else None, a.source, check=a.check)
    states = {}
    for _n, s in got:
        states[s] = states.get(s, 0) + 1
    print(", ".join(f"{v} {k}" for k, v in sorted(states.items())) or "no streams registered")
    bad = [n for n, s in got if s in ("missing", "differs")]
    if bad:
        raise SystemExit(f"not as registered: {', '.join(bad)}")


if __name__ == "__main__":
    sys.exit(main())
