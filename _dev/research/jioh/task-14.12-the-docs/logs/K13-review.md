# K13, reviewed — `docs/guidebook/README.md` and `docs/guidebook/dataset/README.md`

2027-01-01. Read against the four volumes as they stand in the working tree (`vol-02-related-work.md` as corrected at 11:14, after the two READMEs of 10:45), the documents the two tables name, `dataset/archetypes.yaml`, and the two READMEs at the tag `docs-before-14.12`.

## Wrong against the code or a source

None.

## Against the brief

None.

## Smaller

1. `docs/guidebook/README.md`, the table of the documents on the research itself (lines 32–41): `docs/research-proposal.md` is not in it. The log's reason is that it had not been written again. It was committed at 10:59 (`74af9009`), fourteen minutes after this README was written. It is the one document that holds why the experiment is built as it is (its section 5: one CPU, an inference as a delay, the same list for the model and the rules), and no row of the table asks that. The README still reaches it through `docs/README.md`.
2. `docs/guidebook/dataset/README.md`, last line: the history of the decisions is said to be in `_dev/` and not in `docs/`. Part of it is in `docs/`: `docs/data-contracts.md` §14, the changelog, lists every change of the frozen contracts, the dataset's among them, with its date, who decided it and its spec. The README's own two volumes tell dated decisions as well (volume 2's chapter 11, the library's past; volume 6's chapters 3 to 5 and 12 to 13).
3. `docs/guidebook/dataset/README.md`, the mark 열린 자리: it is said to state what must be there for the matter to be settled. Of volume 6's two places, line 1510 does (a source for how often shapes occur); line 1140, the deposit of the build, states who decides and not what is needed.

## Checked and found right

- **The volumes.** Titles, numbers and questions agree with each volume's head and contents. Every chapter of research volumes 1 and 2 but the last ends in a 정리, and the last is the terms. Dataset volume 2 gathers its limits in chapter 12 and its terms in 13; volume 6 in 14 and 15. Volume 2 hands the method of measurement to volume 6 in its head. Nothing in either README names a chapter or section that volume 2 of the research guidebook has since lost or renumbered.
- **The counts.** `dataset/archetypes.yaml` holds 32 entries. The seven named at volume 2's head are all among them, and each of the other 25 is described: 21 in a heading, the four session processes in chapter 9.
- **The removed volumes.** Research 3 to 6 and dataset 1, 3, 4, 7 and 8 are all at the tag; research 3 to 6 were first written on 2026-09-12 and 2026-09-13. No volume to come is promised, and no removed volume is described as present.
- **The marks, by a byte-wise search of each volume.**

| Volume | 이 연구에서는 | 논문으로 | 확인한 방식 | 왜 이렇게 정했나 | 코드로 | 열린 자리 |
|---|---|---|---|---|---|---|
| research 1 | 11 | 0 | 0 | 0 | 0 | 0 |
| research 2, its definitions included | 34 | 31 | 15 | 0 | 0 | 0 |
| dataset 2 | 0 | 0 | 0 | 68 | 6 | 0 |
| dataset 6 | 0 | 0 | 0 | 13 | 4 | 2 |

  확인 필요 stands once in research 2, where the volume says none is left. No volume uses 제안, 미정, 미실행, 재구축 이후 or 용어 as a mark. Two block quotes open with a bold caption of their own, once each: 인용 정보 정정 (research 2, line 2543) and the nice-19 note (dataset 2, line 1055). Neither is a recurring mark.
- **The tables.** Every document named exists and holds its subject, read from its head and its section headings, and further in `background-guide.md`, `archetype-plan.md`, `measurement-overview.md` and `dataset/README.md`. `archetype-plan.md` and `measurement-overview.md` each name all 32 entries. `dataset/README.md` holds the commands, the manifest, CI and the rules of the tree. The three documents given for the conditions cover all seven. None was removed in 14.12, and all are in English.
- **The links.** All 23 resolve from their README's directory, and every label that is a path agrees with its target.
- **The headers.** The dataset README: draft, created 2026-10-14, updated 2027-01-01. The research README has none, as at the tag.
- **Scope.** `git status --short` shows the two READMEs and the log for this chunk; `vol-02-related-work.md` and `K10.md` are chunk K10's.

## The log

What it decided is sound but for the reason in smaller finding 1, which no longer holds. Its rows for `vol-02-related-work.md` have been met by K10's correction: three marks are announced, and the announcement of a next volume is gone. Its rows for `docs/README.md` stood when this was read (lines 5, 11, 18, 20, 120).

Still open, and outside this chunk: `docs/guidebook/vol-01-systems-and-scheduling.md` line 7 says the series aims to explain the research from beginning to end, where the README now says it teaches the background.

Pass — no finding must be mended before the chunk is committed; three smaller ones.
