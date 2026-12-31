#!/usr/bin/env python3
"""Hold each quotation of primary-reads.tsv to the copy it was read from.

    check_reads.py [SOURCES]

SOURCES is the folder of the copies, `sources/` beside this script unless given; git ignores it, and COPIES
names where each was fetched and its SHA-256. A row is `id  copy  section  pdf_page  printed_page  region
text`: the text must stand on that page of the copy as `pdftotext` (poppler) reads it, or on the left or
right half of the page where `region` says so. Compared with white space and hyphens left out, quotation
marks and dashes made one form, and ligatures as LIGATURES and DROPPED say; every other character must agree.
Then each quotation in double marks in the role of an entry of docs/references.md written from these reads
must stand in a row of that id, and a figure ABSENT names must stand nowhere in its copy.
Exit 0 when all hold.
"""
import csv
import hashlib
import pathlib
import re
import subprocess
import sys
import unicodedata

HERE = pathlib.Path(__file__).resolve().parent
REFERENCES = HERE.parents[3] / "docs" / "references.md"

COPIES = {
    "snavely-asplos00.pdf": ("https://cseweb.ucsd.edu/~tullsen/asplos00.pdf",
                             "4d17a756d3cb12cda2e916d0a96eb11c83b85cce1a5253546633ee4873ff9c3d"),
    "mutlu-micro07.pdf": ("https://people.inf.ethz.ch/omutlu/pub/stfm_micro07.pdf",
                          "cef3815e56eb1dab37066343b90f0916ae7946b996d4b857d33585e13b2ec069"),
    "fleming-cacm86.pdf": ("https://www.cse.unsw.edu.au/~cs9242/current/papers/Fleming_Wallace_86.pdf",
                           "ed3db8e33ef8a7b3654bc4539f0adf7b37d6c5251799fd329ed478ee403b7fe7"),
    "hoefler-sc15.pdf": ("https://htor.inf.ethz.ch/publications/img/hoefler-scientific-benchmarking.pdf",
                         "1b5e6210d83c87f7eae495dd518e78b2be4a17bb2a71f820a59ce6c962a3051e"),
    "franz-arxiv07.pdf": ("https://arxiv.org/pdf/0710.2024v1",
                          "1a6c716d499e36fd5d8387e7dc94a2cad23e897ed58b85c7fa8666c2df9f5fd3"),
    "cameron-jhr15.pdf": ("https://cameron.econ.ucdavis.edu/research/Cameron_Miller_JHR_2015_February.pdf",
                          "a2d6ef5622b5597ef2c18dd53d700c6b2ffbadaa4c202af0e21ddc0520072214"),
    "cameron-jbes11-wp0909.pdf": ("https://repec.dss.ucdavis.edu/files/yFBxEZsqorRKQAv3LnQexjov/09-9.pdf",
                                  "cd6ac55fc11a540f6fa0215743c60c50b99e4773117ba0433141246717a2e3c0"),
    "cameron-jbes11-authors2009.pdf": ("https://cameron.econ.ucdavis.edu/research/JBESpaper2009version.pdf",
                                       "292600e0288f5e9855a901861e16757468a2efc33b435905ee76ab0148d807e2"),
    "clark-jvlvb73.pdf": ("https://web.stanford.edu/~clark/1970s/Clark,%20H.H.%20_Language%20as%20fixed%20effect%20fallacy_%201973.pdf",
                          "b51b6811d18691ee11c5a480a00629f12e7e90b228ceab53a7b0f98dc37a2d29"),
    "miller-arxiv24.pdf": ("https://arxiv.org/pdf/2411.00640v1",
                           "22570aaf1313c7ab8861d2373f0e8e90c160f6c69c8960aecbb4733c48b22149"),
    "atil-eval4nlp25.pdf": ("https://aclanthology.org/2025.eval4nlp-1.12.pdf",
                            "d94638d0e14f1e936cb3c980427221a588628c53d5f8075b81206b2e9b56adc5"),
}

# The ligatures a copy's text layer gives as other characters; and the copy whose text layer drops them, whose
# rows are compared with the ligatures left out, their letters read on the page image.
AS_OTHERS = {"\u2026": "fi", "\u00a4": "ff", "\u2021": "fl"}
LIGATURES = {"cameron-jbes11-wp0909.pdf": AS_OTHERS, "cameron-jbes11-authors2009.pdf": AS_OTHERS}
DROPPED = {"snavely-asplos00.pdf"}

# The working paper's figure at ten by ten, which the authors' later version leaves out.
ABSENT = [("cameron-jbes11-authors2009.pdf", "12.6%")]


def plain(text):
    text = unicodedata.normalize("NFKC", text)
    text = re.sub("[\u2018\u2019\u201c\u201d\"'`\u2032]", "'", text)
    return re.sub("[\\s\u00ad\u2010-\u2015\u2212-]", "", text)


def page_text(path, page=None, region=""):
    command = ["pdftotext", "-enc", "UTF-8"]
    if page:
        command += ["-f", str(page), "-l", str(page)]
    if region:
        size = subprocess.run(["pdfinfo", "-f", str(page), "-l", str(page), str(path)], capture_output=True, text=True,
                              check=True).stdout
        width, height = map(float, re.search(r"size:\s+([\d.]+) x ([\d.]+)", size).groups())
        half = int(width / 2)
        command += ["-x", str(half if region == "right" else 0), "-y", "0", "-W", str(half), "-H", str(int(height))]
    raw = subprocess.run([*command, str(path), "-"], capture_output=True, check=True).stdout.decode("utf-8")
    if page:
        raw = raw.removesuffix("\f")
    for code, letters in LIGATURES.get(path.name, {}).items():
        raw = raw.replace(code, letters)
    return plain(raw)


def main(argv):
    sources = pathlib.Path(argv[1]) if len(argv) > 1 else HERE / "sources"
    bad = 0
    for name, (_, digest) in COPIES.items():
        found = hashlib.sha256((sources / name).read_bytes()).hexdigest()
        if found != digest:
            print(f"{name}: SHA-256 {found}, not {digest}")
            bad += 1
    rows = list(csv.DictReader(open(HERE / "primary-reads.tsv", encoding="utf-8", newline=""), delimiter="\t",
                               quoting=csv.QUOTE_NONE))
    held = {}
    for row in rows:
        held.setdefault(row["id"], []).append(plain(row["text"]))
        text = plain(row["text"])
        if row["copy"] in DROPPED:
            text = re.sub("ff[il]?|f[il]", "", text)
        if text not in page_text(sources / row["copy"], int(row["pdf_page"]), row["region"]):
            print(f"{row['copy']} p. {row['pdf_page']}: not on the page: {row['text']}")
            bad += 1
    for name, figure in ABSENT:
        if plain(figure) in page_text(sources / name):
            print(f"{name}: holds {figure}")
            bad += 1
    entries = dict(re.findall(r"^### `([^`]+)`\n(.*?)(?=^### |^## |\Z)", REFERENCES.read_text(encoding="utf-8"),
                              re.M | re.S))
    quoted = 0
    for name, texts in held.items():
        role = re.search(r"^- role: (.*)$", entries.get(name, ""), re.M)
        if not role:
            print(f"docs/references.md: no entry {name}")
            bad += 1
            continue
        for quotation in re.findall(r'"([^"]+)"', role.group(1)):
            quoted += 1
            if not any(plain(quotation) in text for text in texts):
                print(f"docs/references.md {name}: in no row: {quotation}")
                bad += 1
    print(f"{len(COPIES)} copies, {len(rows)} quotations, {quoted} quotations in {len(held)} entries, "
          f"{len(ABSENT)} absence; {bad} not as recorded")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
