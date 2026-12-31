# Search record: statistics for the harness (sub-task 14.11)

Searched and read 2026-12-31.

**How to read an entry.** VERIFIED means the quoted passage was read in the paper's own text at the address given. Most papers were read in the sections quoted plus a keyword search of the rest, not cover to cover; "not addressed" therefore means "not found by that search". UNVERIFIED means the primary text could not be opened. Quotations are verbatim from the PDF's text layer, with line-break hyphens and ligatures joined; formulae are transcribed. Page numbers are the PDF's unless marked "printed". SHA-256 prefixes (16 hex digits) identify the file read. Published coordinates were checked at Crossref where a DOI is given, except where an entry says otherwise. Sentences marked *Inference* are this record's, not a source's.

---

## Q-A. The work-alone baseline

### Eyerman & Eeckhout 2008 (ANTT, STP): UNVERIFIED

- Eyerman, S., & Eeckhout, L. (2008). System-Level Performance Metrics for Multiprogram Workloads. *IEEE Micro* 28(3), 42–53. DOI 10.1109/MM.2008.44.
- The text was not opened. Ghent's repository marks the PDF "UGent only" (biblio.ugent.be/publication/676229); the IEEE Computer Society page returns no text; no open copy was found. Not opened either: the authors' follow-up, "Restating the Case for Weighted-IPC Metrics to Evaluate Multiprogram Workload Performance", *IEEE Computer Architecture Letters* 13(2), 93–96 (DOI 10.1109/L-CA.2013.9), and Eyerman, Michaud & Rogiest, "Multiprogram Throughput Metrics: A Systematic Approach" (DOI 10.1145/2663346).
- Read only on the repository's page (its abstract): "The authors propose two performance metrics: average normalized turnaround time" (user-oriented) and "system throughput" (system-oriented). The formulae for ANTT and STP, and how the alone run is obtained, are not recorded here because they were not read.

### Snavely & Tullsen 2000 (weighted speedup): VERIFIED

- Snavely, A., & Tullsen, D. M. (2000). Symbiotic Jobscheduling for a Simultaneous Multithreading Processor. *Proc. ASPLOS IX*; Crossref: *ACM SIGPLAN Notices* 35(11), 234–244. DOI 10.1145/356989.357011.
- Read at cseweb.ucsd.edu/~tullsen/asplos00.pdf (SHA-256 `4d17a756d3cb12cd`).
- §4, p. 4, the definition: WS(t) = Σᵢ (realized IPC jobᵢ / single-threaded IPC jobᵢ).
- §4, p. 4: "WS(t) equalizes the contribution of each thread to the sum of total work completed in the interval by dividing the instructions executing on each job's behalf by its natural offer rate if run alone."
- §4, p. 4: "WS(t) of a single-threaded job running alone is 1."
- §4, p. 4, why the alone run is the denominator: "an unfair schedule can appear to have good speedup, at least for a while, by favoring high-IPC threads."
- p. 8, for multithreaded jobs: "making the denominator term equal to the issue rate of the job running alone, with no other jobs in the coschedule."
- How the alone run is obtained: §4 says only "if run alone"; no separate procedure was found.

### Mutlu & Moscibroda 2007 (memory slowdown): VERIFIED

- Mutlu, O., & Moscibroda, T. (2007). Stall-Time Fair Memory Access Scheduling for Chip Multiprocessors. *Proc. MICRO 2007*, 146–160. DOI 10.1109/MICRO.2007.21.
- Read at people.inf.ethz.ch/omutlu/pub/stfm_micro07.pdf (SHA-256 `cef3815e56eb1dab`).
- §1, p. 1: "A thread's memory-related slowdown is the memory stall time (i.e. number of cycles in which a thread cannot commit instructions due to a memory access) the thread experiences when running simultaneously with other threads, divided by the memory stall time it experiences when running alone."
- p. 2: "the scheduler computes the memory-slowdown S of each thread where S = Tshared /Talone".
- The evaluation also uses weighted speedup (p. 8). Inside the scheduler T_alone is estimated during the shared run, not measured.

### Tsafrir & Feitelson 2006 (slowdown in job scheduling): VERIFIED

- Tsafrir, D., & Feitelson, D. G. (2006). Instability in Parallel Job Scheduling Simulation: The Role of Workload Flurries. *Proc. IPDPS 2006*, 10 pp. DOI 10.1109/IPDPS.2006.1639311.
- Read at cecs.uci.edu/~papers/ipdps06/pdfs/1568974798-IPDPS-paper-1.pdf (SHA-256 `5e75ab500c0bcc83`).
- §2.1, p. 2: "Slowdown is response time normalized by running time, (Tw + Tr)/Tr, where Tr and Tw are the job's runtime and waiting time, respectively."
- Here the baseline is the job's own recorded run time, not a separate alone run. The bounded form is under Q-B.

### Burns et al. 2023 (the same form of share): VERIFIED

- Burns, C., Izmailov, P., Kirchner, J. H., et al. (2023). Weak-to-Strong Generalization: Eliciting Strong Capabilities With Weak Supervision. arXiv:2312.09390v1 (preprint as read).
- Read at arxiv.org/pdf/2312.09390 (SHA-256 `720656b49d4c00da`).
- §3, p. 6: PGR = (weak-to-strong − weak) / (strong ceiling − weak).
- §3, p. 6: "PGR measures the fraction of the performance gap (the difference in performance between the weak and strong ceiling models) that we can recover with weak supervision."
- No rule for a small gap was found in it.

### Agarwal et al. 2021 (two reference points): VERIFIED

- Agarwal, R., Schwarzer, M., Castro, P. S., Courville, A., & Bellemare, M. G. (2021). Deep Reinforcement Learning at the Edge of the Statistical Precipice. *NeurIPS 2021*. arXiv:2108.13264v4.
- Read at arxiv.org/pdf/2108.13264 (SHA-256 `a6a5abb49e58a9e4`).
- p. 3: "These normalized scores are obtained by linearly rescaling per-task scores based on two reference points; for example, performance on the Atari games is typically normalized with respect to a random agent and an average human, who are assigned a normalized score of 0 and 1 respectively".

**What the sources support.** Dividing by, or measuring against, the same program running alone is established practice in multiprogram evaluation (Snavely & Tullsen; Mutlu & Moscibroda). The exact form here, the share of the distance between a baseline and a reference, has precedent in machine-learning evaluation (Burns et al.; Agarwal et al.), not in the multiprogram papers read: those report a slowdown or a speedup, not a share of harm removed. None of the passages read gives a procedure for the alone run, so the harness must state its own (*Inference:* same file, same table and same level, with the other jobs taken out).

---

## Q-B. A ratio whose denominator can be near zero

### Fleming & Wallace 1986: VERIFIED

- Fleming, P. J., & Wallace, J. J. (1986). How Not to Lie with Statistics: The Correct Way to Summarize Benchmark Results. *Communications of the ACM* 29(3), 218–221. DOI 10.1145/5666.5673.
- Read at cse.unsw.edu.au/~cs9242/current/papers/Fleming_Wallace_86.pdf, a scan with an OCR layer (SHA-256 `ed3db8e33ef8a7b3`); OCR slips corrected.
- Rule 1, printed p. 218: "Do Not Use the Arithmetic Mean to Average Normalized Numbers"; "When the arithmetic mean is calculated from normalized numbers, the results are meaningless."
- Rule 2, printed p. 219: "Use the Geometric Mean to Average Normalized Numbers".
- Rule 3, printed p. 220: "Use the Sum (or arithmetic mean) of Raw, Unnormalized Results whenever This "Total" Has Some Meaning"; "Ratios of these unnormalized sums can then be taken to determine relative performance."
- Nothing on a denominator near zero was found. *Inference:* the geometric mean cannot be used on this project's share, which can be zero or negative.

### Hoefler & Belli 2015: VERIFIED

- Hoefler, T., & Belli, R. (2015). Scientific Benchmarking of Parallel Computing Systems. *Proc. SC '15*, 1–12. DOI 10.1145/2807591.2807644.
- Read at htor.inf.ethz.ch/publications/img/hoefler-scientific-benchmarking.pdf (SHA-256 `1b5e6210d83c87f7`).
- Rule 1 and after it, §2.1.1, p. 3: "report if the base case is a single parallel process or best serial execution, as well as the absolute execution performance of the base case." "A simple generalization of this rule implies that one should never report ratios without absolute values."
- §3.1.1, p. 4: "In general, ratios should never be averaged as such an average is meaningless. If a summary is needed then compute the correct mean of the costs or rates of the measurement before the normalization".
- Rule 4, p. 4: "Avoid summarizing ratios; summarize the costs or rates that the ratios base on instead. Only if these are not available use the geometric mean for summarizing ratios."
- On the geometric mean, p. 4: "it provides better results but is strictly seen still incorrect".

### Jain 1991, the ratio games chapter: UNVERIFIED

- Jain, R. (1991). *The Art of Computer Systems Performance Analysis*. Wiley. Chapter 11, "Ratio Games".
- The book was not opened, and the author's course slides (classes.engineering.wustl.edu/~jain/cse567-11/ftp/k_11rg.pdf) returned HTTP 403. Nothing is quoted.

### Franz 2007, on Fieller's interval: VERIFIED

- Franz, V. H. (2007). Ratios: A short guide to confidence limits and proper use. arXiv:0710.2024v1 (preprint).
- Read at arxiv.org/pdf/0710.2024 (SHA-256 `1a6c716d499e36fd`).
- p. 4: "if the denominator is noisy and "too close" to zero the estimate for the ratio goes astray."
- p. 9: "for practical applications, we usually want bounded confidence intervals. A necessary and sufficient condition for this is that the (1 − α) confidence interval of the denominator does not contain zero (which is equivalent to the denominator being significantly different from zero at a significance level of α)."
- p. 9, the warning against using that as a filter: "If we assume that we report a measured ratio only if it has bounded confidence intervals, then we effectively use the conditional confidence level. This can, however, be arbitrarily low".
- Fieller's own paper (*JRSS* 16(2), 175–185, 1954) was not opened.

### Kalibera & Jones 2013, the Fieller interval in benchmarking: VERIFIED

- Full citation under `kalibera-ismm13` in `docs/references.md`.
- Read in the Kent repository's manuscript through web.archive.org (SHA-256 `b50fb85079cbaea9`, the prefix of the file that entry records).
- §10, p. 10: "The interval we show is by Fieller [8] and has been known since the 1950s, though it has not to our knowledge been used before for computer performance evaluation."
- Recommendation, §10.2, p. 11: "Always provide effect size confidence intervals for results".

### Tsafrir & Feitelson 2006, bounded slowdown: VERIFIED

- Citation and address under Q-A.
- §2.1, p. 2: "Bounded slowdown eliminates the emphasis on very short jobs due to having the running time in the denominator [10]; a threshold of 10 seconds is commonly used in the context of parallel job scheduling."
- The definition there: bsld = max(1, (Tw + Tr) / max(10, Tr)).
- The threshold is given as common use, with no derivation in this passage. The paper it cites for the metric was not opened (the huji.ac.il copies tried were not reachable).

### Hyndman & Koehler 2006: VERIFIED (author's manuscript)

- Hyndman, R. J., & Koehler, A. B. (2006). Another look at measures of forecast accuracy. *International Journal of Forecasting* 22(4), 679–688. DOI 10.1016/j.ijforecast.2006.03.001.
- Read at robjhyndman.com/papers/mase.pdf (SHA-256 `b86b2d78457b6219`).
- §1: "Division by numbers close to zero also results in very large numbers."
- §2.3, p. 10, on errors relative to a benchmark method: "A serious deficiency in relative error measures is that e*ₜ can be small. In fact, rₜ has infinite variance because e*ₜ has positive probability density at 0."
- §2.3, p. 10, on trimming: "This will avoid the difficulties associated with small values of e*ₜ, but adds some complexity to the calculation and a level of arbitrariness as the amount of trimming must be specified."

**What the sources support.** No source read derives a numeric floor. The one principled criterion found is statistical: a ratio has a bounded confidence interval exactly when the denominator's own interval excludes zero (Franz), and the same source warns that dropping the ratios that fail it breaks the stated confidence level. The benchmarking sources agree on two things: give the absolute values beside every ratio, and summarise the raw quantities before forming a ratio, not the ratios (Fleming & Wallace rule 3; Hoefler & Belli rules 1 and 4). A fixed floor is therefore a design choice with precedent (bounded slowdown's 10 seconds), to be declared as one.

**What the repo already does.** `docs/harness/metrics.md` §9 leaves a share undefined and marks it *no headroom* when the oracle's improvement is below an absolute floor; §10 sets the floors at 1,000 µs for latency-type aggregates and 0.01 for fractions, both called "design". That formula's denominator is the oracle's improvement, not the distance to the work running alone.

---

## Q-C. Samples that share components

### What the repo rests on

- `docs/harness/metrics.md` §8 cites **`field-jrssb07`**: "Every interval therefore comes from a **cluster bootstrap that resamples workload files**, not query points". §10 pins the seed at 20260911, the repetitions at 10,000 and the level at 95 per cent.
- The entry in `docs/references.md` is Field, C. A., & Welsh, A. H. (2007), "Bootstrapping Clustered Data", *JRSS-B* 69(3), 369–390. Its scope limit, in the entry's words: "consistency is in the **number of clusters**", for "a balanced one-way array", and its simulations at 5 and 15 clusters find that "the cluster bootstrap consistently underestimates the bootstrap variance for all the statistics".
- Re-read for this record in the repo's copy, `_dev/research/jioh/task-9.11-scheduler-constants/sources/S1-09/field2007jrssb.pdf` (SHA-256 `25fe4a7be9eb85f9`): the quotation is there, followed by "we are essentially working with five and 15 observations respectively". No treatment of crossed clusters was found.
- So §8 covers query points inside a file. It does not cover files that share an application or a job: it treats files as independent.

### Owen 2007 (crossed): VERIFIED

- Owen, A. B. (2007). The Pigeonhole Bootstrap. *Annals of Applied Statistics* 1(2), 386–411. DOI 10.1214/07-AOAS122.
- Read at arxiv.org/pdf/0712.1111 (SHA-256 `a4aa4defbce8468f`), the reprint, whose pages run 1–27.
- Abstract: "Even for linear statistics, a naive form of bootstrap sampling can be seriously misleading and McCullagh [Bernoulli 6 (2000) 285–301] has shown that no bootstrap method is exact. We show that an alternative bootstrap separately resampling rows and columns of the data matrix satisfies a mean consistency property even in heteroscedastic crossed unbalanced random effects models."
- §1, p. 2: it is "mildly conservative, but not unduly so in cases where each ν ≫ 2 and σ²_E does not dominate", ν_A = (1/N) Σ n²ᵢ• being the average number of observations sharing a row.
- §4.3, pp. 13–14: consistency holds "in the limit as N → ∞ with ε_N → 0", ε_N being the largest of 1/R, 1/C, ν_A/N, ν_B/N, 1/ν_A, 1/ν_B, maxᵢ nᵢ•/N and maxⱼ n•ⱼ/N, for R rows and C columns.
- *Inference:* with 8 applications 1/R is 0.125, so ε_N is at least 0.125 however many situations are run. The theorem gives no assurance at 8 and 13 levels. Its worked example has 17,770 movies and 480,189 customers.

### Cameron, Gelbach & Miller 2011 (crossed): VERIFIED (working paper)

- Cameron, A. C., Gelbach, J. B., & Miller, D. L. (2011). Robust Inference With Multiway Clustering. *Journal of Business & Economic Statistics* 29(2), 238–249. DOI 10.1198/jbes.2010.07136.
- Read as UC Davis Working Paper 09-9 (1 May 2009), repec.dss.ucdavis.edu/files/yFBxEZsqorRKQAv3LnQexjov/09-9.pdf (SHA-256 `cd6ac55fc11a540f`). The published version was not read.
- Method, p. 4: variance matrices are computed clustering on the first dimension, the second, and their intersection; "Then we add the first two variance matrices and subtract the third."
- By bootstrap, p. 17: three one-way pairs cluster bootstraps combined the same way; this "does not additionally provide an asymptotic refinement".
- Few clusters, §5, p. 30: "Then inference appears to be reasonably accurate except in the smallest design with ten clusters in each dimension."
- Its simulations with 10 clusters in each dimension, p. 21: a nominal 5% test rejects a true null 12.6% of the time with T critical values, 10.2% at (10; 50) and 9.2% at (10; 100). T uses min(G; H) − 1 degrees of freedom (p. 20).

### Cameron & Miller 2015 (few clusters, one-way and crossed): VERIFIED (authors' manuscript)

- Cameron, A. C., & Miller, D. L. (2015). A Practitioner's Guide to Cluster-Robust Inference. *Journal of Human Resources* 50(2), 317–372. DOI 10.3368/jhr.50.2.317.
- Read at cameron.econ.ucdavis.edu/research/Cameron_Miller_JHR_2015_February.pdf (SHA-256 `a2d6ef5622b5597e`).
- §VI, p. 25: "there is no clear-cut definition of "few". Depending on the situation "few" may range from less than 20 clusters to less than 50 clusters in the balanced case, and even more clusters in the unbalanced case."
- **§VI, p. 32, this project's case:** "Sometimes we are worried about multi-way clustering, but one or both of the ways has few clusters. Currently we are not aware of an ideal approach to deal with this problem."
- The workarounds it offers there: controls that absorb one dimension with a one-way few-cluster method on the other, or a parametric model of one dimension.
- p. 28, when bootstrapping few clusters: "examine the distribution of bootstrapped values"; a separate mass shows that "your results are sensitive to the inclusion of that cluster."

### Cameron, Gelbach & Miller 2008 (one-way, few clusters): VERIFIED (working paper)

- Bootstrap-Based Improvements for Inference with Clustered Errors. *Review of Economics and Statistics* 90(3), 414–427. DOI 10.1162/rest.90.3.414.
- Read as UC Davis Working Paper 06-21 (14 June 2006), repec.dss.ucdavis.edu/files/QpaWYKbXUsANCptT7guxmWaK/06-21.pdf (SHA-256 `4e9a4ec517b2b12b`).
- Abstract: "In applications with few (5-30) clusters, standard asymptotic tests can over-reject considerably." "In principle a pairs cluster bootstrap should work well, but in practice a Wild cluster bootstrap performs better."
- Table 2 (printed p. 47), rejection of a true null at nominal 0.05: pairs cluster bootstrap standard errors 0.152 at 5 clusters and 0.122 at 10; wild cluster bootstrap-t 0.054 and 0.062.

### MacKinnon, Nielsen & Webb (crossed, wild bootstrap): VERIFIED (working paper)

- Wild Bootstrap and Asymptotic Inference with Multiway Clustering. Queen's Economics Department Working Paper 1415 (2019). Published in *JBES* 39(2), 505–519 (2021), according to the RePEc listing; not checked at Crossref and not read.
- Read at econ.queensu.ca/sites/econ.queensu.ca/files/qed_wp_1415.pdf (SHA-256 `e38a18e8017cd46a`).
- Conclusion, p. 26: "the method of inference with the lowest error in rejection percentage throughout our extensive set of simulations is the restricted wild cluster bootstrap based on the three-term CRVE coupled with a bootstrap DGP that is clustered along the dimension with the smallest number of clusters."
- At 10 by 10, p. 16: the variance matrix "quite often had negative eigenvalues, in extreme cases as much as a quarter of the time."
- Written for coefficients in a regression, with 10 as the smallest number of clusters in the figures read.

### Menzel 2021 (crossed): VERIFIED (preprint)

- Menzel, K. (2021). Bootstrap With Cluster-Dependence in Two or More Dimensions. *Econometrica* 89(5), 2143–2188. DOI 10.3982/ECTA15383.
- Read as arXiv:1703.03043v3 (4 December 2017) (SHA-256 `b6eb956545bd1829`). The published version was not read.
- Abstract: "We show that there exists no procedure for estimating the limiting distribution of the sample mean under two-way clustering that achieves uniform consistency."
- Table 1, p. 25, for a sample mean on a full 10 × 10 table, Design 1, nominal 0.05 two-sided: rejection 0.064 (bootstrap) and 0.057 (pivotal bootstrap). The only simulation found near this project's size for a mean; it is additive and balanced.

### Baayen, Davidson & Bates 2008 (crossed random effects): VERIFIED

- Mixed-effects modeling with crossed random effects for subjects and items. *Journal of Memory and Language* 59(4), 390–412. DOI 10.1016/j.jml.2007.12.005.
- Read in the MPG.PuRe copy through web.archive.org (SHA-256 `a65766d1755415d5`).
- p. 2 (printed 391): "the possibility to include subjects and items as crossed, independent, random effects, as opposed to hierarchical or multilevel models in which random effects are assumed to be nested."
- Table 4, printed p. 402, 8 subjects by 8 items, no true effect, nominal 0.05: mixed model with t-based p 0.088, with MCMC p 0.032, quasi-F 0.055, by-subject only 0.310, by-item only 0.081.
- Printed p. 401: "The only procedures with nominal Type I error rates are the quasi-F test and the mixed-effects model with MCMC sampling. For data sets with few observations, the quasi-F test emerges as a good choice with somewhat greater power."

### Clark 1973 (when a factor is random at all): VERIFIED

- The Language-as-Fixed-Effect Fallacy: A Critique of Language Statistics in Psychological Research. *Journal of Verbal Learning and Verbal Behavior* 12(4), 335–359. DOI 10.1016/S0022-5371(73)80014-3.
- Read at web.stanford.edu/~clark/1970s/ (SHA-256 `b51b6811d18691ee`), a scan with an OCR layer.
- PDF p. 14: "When should the investigator treat language as a random effect? The answer is, whenever the language stimuli used do not deplete the population from which they were drawn. Note that the answer is not, whenever the language stimuli used were chosen at random from this population."
- PDF p. 2, the fallacy: "implicitly accepting the assumption that the 20 words they chose constitute the complete population of words they wish to generalize to."
- min F′ = F₁F₂/(F₁ + F₂), formula (15), PDF p. 13: a test over both factors from the two one-factor tests.

### The systems-benchmarking methodology papers: VERIFIED

- **Kalibera & Jones 2013** (`kalibera-ismm13`): nested levels only (iteration, execution, compilation). §9, p. 9: "Adding repetition at the highest level will always increase the precision of the result".
- **Georges, Buytaert & Eeckhout 2007** (`georges-oopsla07`; dri.es/files/oopsla07-georges.pdf, SHA-256 `3b8c18d3fc1e3050`): §3.5 describes multi-factor ANOVA and MANOVA, the latter because it "takes into account the correlation across the dependent variables"; §3.6 sets them aside, comparing alternatives "on a per-benchmark basis".
- **Hoefler & Belli 2015** (address under Q-B): §4, p. 6: "We recommend factorial design to compare the influence of multiple factors, each at various different levels, on the measured performance." Its statistics assume independent samples (p. 4).
- A search of the three texts for "crossed", "cross-classified", "multi-way" and "two-way" found nothing.

**What the sources support.** Four of the sources treat crossed structure directly (Owen; Cameron, Gelbach & Miller 2011; Baayen et al.; Clark), with MacKinnon et al. and Menzel extending them; the systems papers treat nested repetition or independent samples. At 8 and 13 levels no method is guaranteed: Owen's and Cameron's results are for many levels, Cameron & Miller say outright that they know of no ideal approach, and the simulations nearest this size (10 × 10 and 8 × 8) run from near nominal to about three times nominal depending on the method (up to 14.5% for a nominal 5% test with T critical values, Cameron, Gelbach & Miller 2011, Table 3). Clark gives the way to need no such inference: a claim about exactly these applications and jobs is about a depleted population, and per-situation and per-shape values are then descriptions; a claim about desktops in general is not, and the interval must then carry both factors.

*Inference:* the project's own bootstrap, resampling files, would treat 2,809 crossings of 8 applications and 13 jobs as 2,809 independent units; Owen's result says such an interval can be far too narrow. A situation with two jobs also draws both from the same list, which none of the two-way methods read covers as it stands.

---

## Q-D. How many times to ask a nondeterministic LLM

### Miller 2024: VERIFIED

- Miller, E. (2024). Adding Error Bars to Evals: A Statistical Approach to Language Model Evaluations. arXiv:2411.00640v1 (preprint).
- Read at arxiv.org/pdf/2411.00640 (SHA-256 `22570aaf1313c7ab`), main text in full.
- The decomposition, §3, p. 5: Var(μ̂) = Var(s)/n = (Var(x) + E[σᵢ²])/n, x the question's mean score and σᵢ² the variance of repeated answers to question i. With K answers a question, §3.1: Var(sᵢ) = σᵢ²/K.
- The rule, §3.1, p. 5: "Once E[σᵢ²]/K ≪ Var(x), increasing K further will have little effect on the standard error of μ̂."
- Its worked case (binary scores, difficulty uniform on [0, 1]): Var(μ̂|K > 1) = Var(μ̂|K = 1) × (1 + 2/K)/3. "Increasing to K = 4, we have a variance reduction of 1/2, and setting K = 6, we reduce variance by 5/9. The upper limit on variance reduction via resampling in this example is 2/3."
- Pooling is wrong, §3.1, p. 5: "computing a pooled standard error across all KN answers will be inconsistent, as multiple answers to the same question would violate the assumption of independent draws."
- Temperature, §3.3, p. 6: "In neither case should the sampling temperature be adjusted for the sake of reducing variance in the scores."
- Two models on the same questions, §4.2: use the standard error of the per-question differences. Clustered form, formula (4): SE_clustered = (SE²_CLT + (1/n²) Σ_c Σ_i Σ_{j≠i} (s_{i,c} − s̄)(s_{j,c} − s̄))^{1/2}; one-way clusters only.
- Sample size, formula (9): n = (z_{α/2} + z_β)² (ω² + σ²_A/K_A + σ²_B/K_B)/δ².

### Atil et al. 2025: VERIFIED

- Full citation under `atil-eval4nlp25` in `docs/references.md`.
- Read at aclanthology.org/2025.eval4nlp-1.12.pdf (SHA-256 `d94638d0e14f1e93`, the prefix that entry records).
- Printed p. 135: "We apply five API-based LLMs configured to be deterministic to eight diverse tasks across 10 runs. Experiments reveal accuracy variations of up to 15% across runs".
- What it reports, printed p. 137: the total agreement rate at N runs (TAR@N), "the percentage of test set questions across N runs where generated answers are all identical, regardless of whether the answer was correct", on the raw text (TARr@N) and on the parsed answer (TARa@N), with the best, worst and median accuracy and the largest gap. "we do not report means and standard deviations because the distributions in runs for a given condition are not normal".
- Locally run: "we ran Llama3-8b on our local GPUs without any optimizations, yielding deterministic results."
- It uses 10 runs; no rule for choosing the number was found.

### Zhang, Cai & Chen: VERIFIED

- Zhang, W., Cai, H., & Chen, W. Beyond the Singular: Revealing the Value of Multiple Generations in Benchmark Evaluation. arXiv:2502.08943v4 (10 May 2026; preprint as read).
- Read at arxiv.org/pdf/2502.08943 (SHA-256 `f6c48ba9c5f835bf`), §1–§2.
- Lemma 2.1, §2, for n prompts and k generations each: Var(μ̂) = (1/(nk))(μ − μ² − σ²) + (1/n)σ², the first term within-prompt and the second between-prompt variance; interval μ̂ ± 1.96 √Var(μ̂).
- §2: the within-prompt part "can be effectively reduced by increasing the number of samples k, converging to 0 as k → ∞"; the between-prompt part "remains unaffected by k".
- It uses k = 50; no rule for k was found in the part read.

### Blackwell, Barry & Cohn: VERIFIED

- Towards Reproducible LLM Evaluation: Quantifying Uncertainty in LLM Benchmark Scores. arXiv:2410.03492v2 (27 June 2025; preprint as read).
- Read at arxiv.org/pdf/2410.03492 (SHA-256 `23d4d4b8fdcb0518`).
- Formula (3), §3: the prediction interval for the mean of n′ further repeats, x̄ ± t_{α/2, n−1} · s · √(1/n + 1/n′), s the standard deviation over repeats of the whole benchmark; the paper takes n′ = n.
- §6: "the number of experimental repeats can be increased incrementally until the prediction interval width is below a" chosen threshold (the sentence breaks across a figure in the text layer).
- §5: "Our results suggest that when setting temperature to 0.0 with a fixed seed, it is rarely necessary to conduct more than three repeats to achieve a prediction interval width of ≤ 0.01." Six models, two spatial-reasoning benchmarks of 100 and 5,760 questions.
- §5: "Llama-3 7B always gave deterministic results when setting the seed to a fixed value"; it was the only model run locally.

### Kunievsky & Evans: VERIFIED (one passage)

- Measuring Intent Comprehension in LLMs. arXiv:2506.16584v3 (22 June 2026; preprint).
- Read at arxiv.org/pdf/2506.16584 (SHA-256 `14a45e9efb1bc260`), p. 21: "As a rough rule of thumb, naive cell-wise decompositions are reasonably stable only when most (i, p) cells have at least 20–30 responses and very few cells have fewer than about 5".
- This is the count for estimating the within-cell variance itself, not for estimating a mean score.

**What the sources support.** No source gives a universal number of repeats. The rule is Miller's: measure the within-item variance on a pilot, then take K large enough that E[σᵢ²]/K is small beside the between-item variance, average the K answers per item, and compute the spread over items, never over the pooled answers. Blackwell et al. give a stopping rule on whole-benchmark repeats, and Atil et al. the agreement rate as a way to report determinism itself. *Inference:* if results are reported per situation, as planned, averaging over items does not help, and each situation's spread rests on its own K answers alone; Miller's rule concerns the mean over items.

---

## Already in `docs/references.md`

The id-minting rule is the section "Id-minting rule": one entry per citable artifact; a scholarly id is `<label>-<venue><yy>`, the label the first author's surname or the system's name; an arXiv-only work takes `arxiv` in the venue slot; raw arXiv numbers are not ids.

| source | id | in the index |
|---|---|---|
| Field & Welsh 2007 | `field-jrssb07` | yes |
| Kalibera & Jones 2013 | `kalibera-ismm13` | yes; its role does not cover the Fieller interval |
| Georges et al. 2007 | `georges-oopsla07` | yes |
| Atil et al. 2025 | `atil-eval4nlp25` | yes; its role does not cover TAR@N |
| every other source above | none | no |

Related entries already there: `dietterich-neco98` (paired comparison on one test set), `cochran-st77` (a ratio estimate over clusters) and `cooper-arxiv26` (greedy decoding that differs between GPUs).
