#!/usr/bin/env python3
"""Sub-task 14.6: every quotation the lists' starts rest on, checked against
the copy read (sources/start-docs/, local only).

The man pages were copied from the installed system of spec decision 6 and
rendered with `mandoc -Tutf8 | col -b`; the kernel's README from the linux-6.6
tree on it; HandBrakeCLI's help is the installed 1.7.2 binary's `--help`;
Tracker's user unit from the installed `tracker-miner-fs` 3.7.1-1ubuntu0.1; Kdenlive's two source files were fetched at tag v23.08.5 (commit f027dc70) from
invent.kde.org, its manual page from docs.kdenlive.org. Sub-task 14.8's: apt(8)
and the two units from the same installed system, Déjà Dup's at tag 45.2, snapd's
at tag 2.76.3, the snap documentation's page as served on 2026-12-27. Whitespace is collapsed
before matching, and the manual's HTML is reduced to its text.

Prints each file's SHA-256 and, per quotation, FOUND or MISSING; exits 1 on
any MISSING. Usage (from the research directory):
    python3 scripts/start-docs-check.py > records/compare/start-docs-check.txt
"""
import hashlib
import html
import os
import re
import sys

D = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "sources", "start-docs")

CHECKS = [
    # (file, quotation)
    ("make.1.txt", "The make utility will determine automatically which pieces of a large program need to be recompiled, and issue the commands to recompile them."),
    ("make.1.txt", "Specifies the number of jobs (commands) to run simultaneously."),
    ("README.rst", 'Do a ``make`` to create a compressed kernel image.'),
    ("README.rst", '"make defconfig"   Create a ./.config file by using the default symbol values from either arch/$ARCH/defconfig'),
    ("7z.1.txt", "a Add files to archive"),
    ("7z.1.txt", "set number of CPU threads"),
    ("HandBrakeCLI-1.7.2-help.txt", "Usage: HandBrakeCLI [options] -i <source> -o <destination>"),
    ("HandBrakeCLI-1.7.2-help.txt", '-i, --input <string> Set input file or device ("source")'),
    ("HandBrakeCLI-1.7.2-help.txt", "-o, --output <filename> Set destination file name"),
    ("kdenlive-renderwidget_ui.ui", '<widget class="QPushButton" name="buttonRender"> <property name="text"> <string>Render to File</string>'),
    ("kdenlive-renderwidget.cpp", "connect(m_view.buttonRender, &QAbstractButton::clicked, this, [&]() { slotPrepareExport(); });"),
    ("kdenlive-renderwidget.cpp", "if (!QProcess::startDetached(KdenliveSettings::kdenliverendererpath(), rendererArgs)) {"),
    ("kdenlive-renderwidget.cpp", 'QStringList argsJob = {QStringLiteral("delivery"), KdenliveSettings::meltpath(), playlist, QStringLiteral("--pid"),'),
    ("kdenlive-docs-render.html", "Render to File - Click to start the rendering and file creation"),
    ("kdenlive-docs-render.html", "Rendering — Kdenlive 26.12 Manual"),
    ("tracker-miner-fs-3.service", "Slice=background.slice"),
    ("tracker-miner-fs-3.service", "[Install] WantedBy=gnome-session.target"),
    # 14.8
    ("apt.8.txt", "upgrade is used to install available upgrades of all packages currently installed on the system from the sources configured via sources.list(5). New packages will be installed if required to satisfy dependencies"),
    ("apt-daily.timer", "OnCalendar=*-*-* 6,18:00 RandomizedDelaySec=12h Persistent=true"),
    ("apt-daily.service", "ExecStartPre=-/usr/lib/apt/apt-helper wait-online ExecStart=/usr/lib/apt/apt.systemd.daily update"),
    ("deja-dup-OverviewPage.ui", '<object class="GtkButton" id="backup-button"> <property name="label" translatable="yes">_Back Up Now</property>'),
    ("deja-dup-main.vala", "backup_full(false);"),
    ("snapd-autorefresh.go", 'const defaultRefreshScheduleStr = "00:00~24:00/4"'),
    ("snapd-store_action.go", 'reqOptions.addHeader("Snap-Refresh-Reason", "scheduled")'),
    ("snapd-storehelpers.go", "snaps may be throttled by the store to balance load // and therefore may not always receive an update"),
    ("snapd.service.in", "#Nice=-5"),
    ("snap-docs-manage-updates.html", "Snaps update automatically, and by default, the snapd daemon checks for updates 4 times a day. Each update check is called a refresh"),
]


def text(name):
    raw = open(os.path.join(D, name), "rb").read()
    s = raw.decode("utf-8", "replace")
    if name.endswith(".html"):
        s = html.unescape(re.sub(r"<[^>]+>", " ", s))
    return re.sub(r"\s+", " ", s), hashlib.sha256(raw).hexdigest()


def main():
    missing = 0
    seen = {}
    for name, quote in CHECKS:
        if name not in seen:
            seen[name] = text(name)
            print(f"{name}  sha256 {seen[name][1]}")
        found = re.sub(r"\s+", " ", quote) in seen[name][0]
        missing += not found
        print(f"   {'FOUND  ' if found else 'MISSING'} {quote}")
    sys.exit(1 if missing else 0)


if __name__ == "__main__":
    main()
