#!/usr/bin/env python3
"""Hold each quotation of primary-reads.tsv to the copy it was read from.

    check_reads.py CPP_CLONE RULES_CLONE

CPP_CLONE is a checkout of gitlab.com/ananicy-cpp/ananicy-cpp at tag v1.2.0, RULES_CLONE one of
github.com/CachyOS/ananicy-rules at 03ef03fb. A row is `repo  path  line  text`: the line of that
file, its leading and trailing blanks left out, must equal the text. Exit 0 when every row holds and
both checkouts are at the commits named here.
"""
import csv
import pathlib
import subprocess
import sys

COMMITS = {"cpp": "cf5ac2eb7b9660794f26f274975066f33359c63e", "rules": "03ef03fbf7e834385377432ccecaedd32e3414bb"}


def main(argv):
    clones = {"cpp": pathlib.Path(argv[1]), "rules": pathlib.Path(argv[2])}
    bad = 0
    for repo, root in clones.items():
        head = subprocess.run(["git", "-C", str(root), "rev-parse", "HEAD"], capture_output=True, text=True).stdout.strip()
        if head != COMMITS[repo]:
            print(f"{repo}: at {head}, not {COMMITS[repo]}")
            bad += 1
    rows = list(csv.reader(open(pathlib.Path(__file__).with_name("primary-reads.tsv"), encoding="utf-8"), delimiter="\t",
                           quoting=csv.QUOTE_NONE))
    for repo, path, line, text in rows[1:]:
        lines = (clones[repo] / path).read_text(encoding="utf-8").splitlines()
        found = lines[int(line) - 1].strip() if int(line) <= len(lines) else None
        if found != text:
            print(f"{repo}:{path}:{line}\n  the record: {text}\n  the copy:   {found}")
            bad += 1
    print(f"{len(rows) - 1} quotations, {bad} not as recorded")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
