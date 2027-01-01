# K01, the review — `docs/references.md`

2027-01-01. Read: the diff against `docs-before-14.12` whole, entry by entry; the document's own rules; the log; rows of the work list and the survey's Part A. Line numbers are of the file as it stood at the review. Other chunks were editing their files during it.

## Findings

### Wrong against the code or a source

1. **Line 681, `steam-download-stats`: the use stated is not today's.** The role says the figure is the rate "the link of a measured Steam download was shaped at, an entry the library no longer holds". The same link and rate are in two entries the library holds: `package-lists-update` (`dataset/archetypes.yaml:1712`, "every byte over a link shaped to 121 Mbit/s") and `snap-refresh` (`:2629`, "over a link shaped to 121 Mbit/s"), both in the lists of jobs (`dataset/lists.yaml:356`, `:369`). The campaign's method says it: `_dev/research/jioh/task-14.5-to-14.8-the-datasets-material/campaign/method.md:37`. Two documents cite the id for it: `docs/workload/measurement-overview.md:65` and `:278`, and `docs/workload/grounding-sources.md:81` names it among the inputs. By the file's rule ("do not cite outside the role") those citations have no role to stand on.
2. **Line 1193, `liu-jacm73`: a citing place that does not cite.** The role gives `docs/workload/measurement-overview.md` beside `dataset/archetypes.yaml`. That document held the id at the tag and holds it no more; K05's log, line 49, says it was left out, as no file compiles a periodic job's deadline. `dataset/archetypes.yaml` (1244, 1274, 1304) does cite it, in the notes of the three entries.
3. **Line 1122, and the status line under it, `asa-arxiv25`: "v1's figures are not in v2", "none of them in v2's".** The list they speak of ends with "ten virtual machines". v2 has that figure (§V-A, "10 Virtual Machines (VMs) and one physical bare-metal (BM) node"), and line 1121 of the same entry gives it as v2's. The other nine figures of the list are in v1 and not in v2.
4. **Line 94, `banga-osdi99`: the code pointed to does not hold the rule.** The role calls the restarted count "a rule of the simulator before EEVDF" and gives `simulator/src/sim.cpp` for it. In that file, which is the simulator before EEVDF, the rule is named only as removed: line 33, "AI (removed with B1 in CW)", and lines 39–40, "the behavioural batch class (B1) … are gone".

### Against the brief

None that must be mended.

### Smaller

5. Line 397, `linux-sched-fair`: `harness/boot-defaults/ostep-slice-700us.json` was taken out of the role, and the file is in the tree. The two like it, 20 000 µs in `linux-sched-ext` (412) and 2 000 µs in `illumos-ts` (482), kept theirs, named as read by neither the harness nor the daemon. The ground of the 700 µs file is now stated nowhere in the index.
6. Lines 737 and 742, `vulkan` and `gstreamer`: `vulkan` lost its pointer to `docs/simulator/simulator-guide.md`, which still cites it (132, 136) and cites `gstreamer` (136); `mpv`, `chromium` and `rt-app` keep theirs. It settles when the simulator guide is written again.
7. Line 69, `swell-icmi14`: the role gained two sentences and the status line does not say so, where the log says every entry whose stated use changed does. The figures are right.
8. Line 199, `fqcodel-rfc18`, not edited: its role is still the shaped download of sub-task 9.7 alone, the same gap as finding 1 in a milder form, as the queue serves the same link.

## Checked and found right

- **Ids.** 239 headings and 238 ids at the tag; 238 headings and 238 ids now; the two sets are the same. None minted, renamed or removed.
- **Sources.** 75 entries changed. By script, over each of them but `asa-arxiv25`, no quotation between quotation marks was lost or altered; the one added is "about one a minute" in `swell-icmi14`, which is sub-task 9.10's changelog, line 403, and not the source's. No date of a reading, hash or version was lost.
- **`baloo`.** Everything both entries held is in the one, each fact under its version. `docs/daemon/combined-rule.md:109` finds its facts at 5.115.0; `docs/research-proposal.md:158` holds at both.
- **`asa-arxiv25`.** Fetched again: v1, v2 and the PDF have the SHA-256 the entry gives. Title, authors and dates as on the abstract page; journal, volume, issue, pages, DOI and the record's date as in Crossref; the PDF's running head is the journal's name. The three quotations of v2 are verbatim; 97.4 %, 87.0 %, 8.91 %, 7.75 to 10.07 %, 150 dimensions, the set of eight, 28 scenarios, the eleven machines and the four used for calibration are in v2. The metrics it lists hold no process name and no command line. v1's figures are v1's. Nothing is stated of the published article as read.
- **Restated uses against the citing places**, more than forty ids searched in `docs/`, `dataset/`, `daemon/`, `harness/`: right for `brodersen-icpr10`, `chicco-bmcg20`, `field-jrssb07`, `dietterich-neco98`, `nielsen-ue93`, `miller-fjcc68`, `deber-chi15`, `shneiderman-csur84` (the last three cited by the proposal alone, being written again, and `docs/harness/harness-and-records-guide.md`, which leaves), `linux-sched-ext`, `linux-sched-core`, `linux-sched-bwc`, `linux-cgroup-v2`, `ananicy-rules` (`daemon/tools/conditions/catalogue.py:68–69`), `gamemode-docs`, `steamos-refresh`, `lavd-ossna24` (`dataset/lists.yaml:33`), `steam-for-linux-8821`, `steam-downloads`, `gonzalez-chi04`, `cpsmark-tbench23`, `pcmark10`, `sysmark30`, `kalibera-ismm13`, `linux-sched-h` (`dataset/tools/wlc/linter.py:27`, `:453`), `illumos-ts`, `minix3-sched`, `gh-hosted-runners`, `gh-actions-limits`, `feral-gamemode`, `tuned`, `systemd-oomd` (the three intervals are in `dataset/grids.yaml` at `dataset-before-14.7`), `villamizar-rfc98`, `linux-cpufreq`, `kubernetes-hpa`, `schedext-docs`, `akts-arxiv26`.
- **The measures document.** §4.6, §9 and §10 say what the entries say of them, and the four tags named exist.
- **The page-load rate of the work list's L-40.** 66.7 to 85.7, 15.48 of 44.30 hours and 34.9 % are in `_dev/research/jioh/task-14.9-the-eleven-shapes/search/operation-rates.md`, §1a.
- **Pointers.** Every repository path named is on `main` or is given with a tag; the remaining misses are other projects' paths or paths relative to a task's folder. No pointer to a document at a path it leaves.
- **The log.** The two mismatches of `dataset/sources.yaml` and `shapes.py` it reports are for decision 20's list. The two Cameron entries are unedited. Keeping the id `asa-arxiv25` is sound: a renaming would mint.

## Rows other logs hold for this file, not K01's fault

- K07's log, line 60: the new document of the catalogue condition rests on passages of ananicy-cpp `v1.2.0` that the entry `ananicy` does not hold.
- K05's log, line 67: `ocallahan-atc17` has the `-j8` and not the laptop of 8 hardware threads that `docs/workload/archetype-plan.md` rests on.

Not yet: 4 findings must be mended before the chunk is committed (1, 2, 3, 4).
