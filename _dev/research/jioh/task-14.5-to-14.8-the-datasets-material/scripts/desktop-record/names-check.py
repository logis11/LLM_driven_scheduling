#!/usr/bin/env python3
"""Check 4 handed on by sub-task 14.4: whether the names of the combined
rule's list (docs/daemon/combined-rule.md §5) match the lines of the recorded
process trees.

    names-check.py SNAPSHOT.json [SNAPSHOT.json ...]

For every process of the records (kernel threads left out), the rule's match
(§5 "How a name is matched"): an entry is compared whole with the basename of
the first word of the command line; failing that, the entry's first 15
characters with the kernel's name. Prints, per entry that matches anything,
the distinct (basename of first word, name) pairs it matched and by which of
the two; and every recorded process whose name or first-word basename looks
like a list entry's program but matched by neither.
"""
import fnmatch, json, os, sys
from collections import defaultdict

# §5, the base and the changes; a trailing * is a wildcard
ENTRIES = {
    "sound-server": ["pipewire", "pipewire-pulse", "jackd"],
    "recording": ["amsynth", "easyeffects", "jamesdsp", "jitsi", "mumble", "obs", "teams", "wireplumber",
                  "zoom", "bitwig-studio", "Bitwig*"],
    "games": ["lutris", "steam", "heroic", "itch", "vrcompositor", "vrdashboard", "vrmonitor", "vrserver"],
    "desktop-environment": ["cosmic-comp", "gnome-shell", "i3wm", "kwin", "sway", "Hyprland", "gamescope", "Xorg"],
    "package-manager": ["apt", "dpkg", "flatpak", "fwupd", "packagekitd", "update-initramfs", "apt-*", "dpkg-*"],
    "batch": ["7z", "7za", "7zr", "ar", "boinc", "c++", "cargo", "clang", "cmake", "cpp", "FAHClient",
              "FAHCoreWrapper", "fossilize-replay", "g++", "gcc", "gradle", "javac", "ld", "lld", "make", "mold",
              "mvn", "ninja", "rust-analyzer", "rustc", "sbuild", "tar", "tracker-miner-fs-3", "unrar", "zip",
              "sbuild-*"],
    "exceptions": ["chrt", "dbus", "dbus-broker", "gamemoderun", "ionice", "nice", "rtkit-daemon", "systemd",
                   "taskset", "schedtool"],
    "added": ["kdenlive_render", "baloo_file", "deja-dup"],
    "session-services parent": ["gnome-session-binary", "gvfsd"],
}


def match(entry, base, name):
    if fnmatch.fnmatchcase(base, entry):
        return "first word"
    if fnmatch.fnmatchcase(name, entry[:15]) or (entry.endswith("*") and fnmatch.fnmatchcase(name, entry)):
        return "kernel name"
    return None


def main():
    hits = defaultdict(lambda: defaultdict(set))
    seen = set()
    for path in sys.argv[1:]:
        for p in json.load(open(path))["processes"]:
            if p["kernel_thread"]:
                continue
            # the first word of the command line as one string: Chromium and Electron
            # children rewrite /proc/<pid>/cmdline as a single space-joined string
            line = " ".join(p["argv"])
            base, name = os.path.basename(line.split()[0]) if line.split() else "", p["name"]
            seen.add((base, name, " ".join(p["argv"])[:90]))
            for prof, entries in ENTRIES.items():
                for e in entries:
                    how = match(e, base, name)
                    if how:
                        hits[(prof, e)][how].add((base, name))
    for (prof, e), by in sorted(hits.items()):
        for how, pairs in by.items():
            print(f"{prof:>24} {e:<20} by {how:<11} {sorted(pairs)}")
    print("\n-- toolchain and build processes: name, first word's basename, matched entries")
    tool = {"cc1", "cc1plus", "as", "ld", "ld.bfd", "collect2", "make", "gcc", "dtc", "objtool", "modpost", "ar"}
    rows = defaultdict(set)
    for path in sys.argv[1:]:
        for p in json.load(open(path))["processes"]:
            line = " ".join(p["argv"]).split()
            if not line:
                continue
            base = os.path.basename(line[0])
            if p["name"] in tool or base in tool or "gcc" in base:
                m = [e for es in ENTRIES.values() for e in es if match(e, base, p["name"])]
                rows[(p["name"], base)].update(m)
    for (name, base), m in sorted(rows.items()):
        print(f"   name={name!r:<18} base={base!r:<28} matched {sorted(m) or 'nothing'}")
    print("\n-- first word's basename differs from the kernel name (the cases the 15-char fallback decides):")
    for base, name, cmd in sorted(seen):
        if base[:15] != name:
            print(f"   base={base!r:<28} name={name!r:<18} {cmd}")


if __name__ == "__main__":
    main()
