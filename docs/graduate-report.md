# Report on the graduate curriculum and reader

State of 24 December 2026. Published on the live site the same day with pull request 30 (merge commit `42624dc`). The brief is [graduate-brief.md](graduate-brief.md).

**In short.** Sixteen new modules (G0 to G15) with 203 exercises, new sections in Modules 77 and 79, a task "What can I now prove?" in every research module, three experiments, a new first screen with three routes, proof views, a focused exercise view, a review list, search filters, and two semester plans of 12 weeks. No original item was lost.

## 1. Inventory: what the brief asks, what was there, what is there now

"Rigorous" means that the course already had a complete treatment at the level of the brief. "Extended" means that it stopped too early. "New" means that it was missing.

| Requirement | Before | Now |
|---|---|---|
| **A** Projection in Hilbert space | rigorous: `#mp-change-proj` | used in G2, counterexample without closedness `#g-hilb-dense` |
| Weak convergence, compact and self-adjoint operators | missing | new: `#g-hilb-weakprop`, `#g-hilb-spec`, `#g-hilb-weyl` |
| Representer theorem | Theorem 47.3 | extended: existence, strict monotonicity, singular matrix `#g-hilb-rep` |
| Portmanteau, tightness, uniform integrability, the example with a spike | convergence in law on the line in M6 | new: `#g-weak-port`, `#g-weak-moments`, `#g-weak-spike`, `#g-weak-main` |
| **B** Glivenko-Cantelli, the example of finite sets, measurability | missing | new: `#g-emp-finite`, `#g-emp-gc` |
| The logarithm of Problem 41.3 (section 4) | bound with a logarithm, 41.16 mentions Dudley | new lesson G1: `#g-log-main`, `#g-log-chain`, `#g-log-revisit`, `#g-log-p-int`, experiment `#g-log-lab-thr` |
| Bernstein condition, fast rate, fixed point, lower bound for the same class | missing | new: `#g-emp-fast`, `#g-emp-local`, `#g-emp-lower` |
| **C** Local normality, contiguity, Le Cam's lemmas, local power | delta method and Wilks in Module 30 | new: `#g-lan-lan`, `#g-lan-first`, `#g-lan-third`, `#g-lan-power` |
| Uniform end point, boundary of Wilks' theorem | missing | new: `#g-lan-unif`, `#g-lan-wilks` |
| Hadamard derivative, quantile, influence functions | influence in Module 30, informal | new: `#g-func-quant`, `#g-func-flat`, `#g-func-one` |
| Orthogonal score, exact perturbation, cross-fitting, clusters | missing | new: `#g-func-exact`, `#g-func-dml`, `#g-func-cluster` |
| **D** Sparse mean, both bounds | soft threshold in 73.0.4, 73.0.5 | new: `#g-mini-sparse` with packing, Fano and the dense end |
| Lasso, duplicated column, random design, benign overfitting | missing | new: `#g-lasso-fast`, `#g-lasso-dup`, `#g-lasso-random`, `#g-lasso-benign` |
| **E** Fenchel duality, active sets, implicit bias with a preconditioner | conjugates in 21, minimum norm in 47.8 | extended: `#g-opt-fenchel`, `#g-opt-active`, `#g-opt-precond`, `#g-opt-twotest` |
| Constant steps, decreasing steps, diffusion limit | Modules 23, 30.8 | extended: `#g-opt-const`, `#g-opt-unif`, `#g-opt-sde` |
| **F** Residual flow, Duhamel, two regimes, depth against width | Modules 53, 56 to 62 | extended: `#g-flow-drift`, `#g-flow-null`, `#g-flow-exactk`, `#g-flow-depth` |
| Attention as an optimizer (Problem 79.1) | two layers by hand | extended: section `#fr-icl-opt`, experiment `#fr-icl-lab-attn` |
| **G** Score, reversal, stopped exponential, probability flow | rigorous in 67, without the localization | extended: `#g-rev-score`, `#g-rev-back`, `#g-rev-crit`, `#g-rev-bessel` |
| Optimal transport, atoms, early stopping, rate by coupling | contraction in 68 | new: `#g-ot-line`, `#g-ot-gauss`, `#g-ot-atoms`, `#g-ot-smooth`, `#g-ot-contract` |
| Theorem 77.2 next to its source, two solvers | proof in the guide, bound attributed to the paper | extended: section `#fr-diff-solver`, `#fr-diff-compare`, experiment `#fr-diff-lab-samp` |
| Cumulative sets and examinations | missing | new: G13 (7 sets of 5 problems), G14 (2 papers with marking guides) |
| Seminars and capstone | overview in 72, synthesis in 90 | new: G15 with 16 paper views, 5 special cases with proof, a model report |
| Semester plans | calendars by route | new: `#appG-sem` |

## 2. Old addresses and the lessons that continue them

Every old address works as before. The table shows where the subject goes on.

| Old item | Continued in |
|---|---|
| Problem 41.3 `#gen-p3` | `#g-log` |
| Theorem 41.5 `#gen-thm-symm` | the same proof in steps, directly below it |
| Problem 41.16 `#gen-bk-p6` | `#g-log-revisit`, then `#g-emp-lip` |
| 73.0.4 and 73.0.5 `#fr-asym-o-null`, `#fr-asym-o-orth` | `#g-mini-sparse` |
| Theorem 30.7 `#st-asym-thm-wilks` | `#g-lan-wilks` |
| Theorem 47.3 `#kern-thm-rep` | `#g-hilb-rep` |
| Theorem 47.8 `#kern-thm-bias` | `#g-opt-precond` |
| Theorem 30.8 `#st-asym-thm-avg` | `#g-opt-const`, `#g-opt-decrease` |
| 77.0.4 and Theorem 77.2 `#fr-diff-o-flow`, `#fr-diff-t2` | `#fr-diff-two`, `#fr-diff-compare` |
| 79.0.2, 79.0.3 and Problem 79.1 | `#fr-icl-poly`, `#fr-icl-two`, `#fr-icl-heads` |
| Theorem 79.3 `#fr-icl-t3` | `#g-sem-newtask`, `#g-sem-p-cov` |
| Theorem 68.5 `#sp-erg-thm-kl` | `#g-ot-smooth`, `#g-ot-contract` |

New exercise results, routes, the review list and "I knew this before" are stored under new names (`mcg:att`, `mcg:route`, `mcg:rev`, `mcg:known`). Old marks, notes, drawings and highlights are not touched. An old "solved" mark is shown as "Solved, no detail".

## 3. The two semester plans

The full plans with every session, problem number and time are in [Appendix G](https://mathematics-of-machine-learning.vercel.app/#appG-sem). They are generated from `course/semesters.json` and the study plans of the modules. The hours contain the sessions, 45 minutes for the proof assignment and 10 minutes of review for each session. They are estimates.

### Semester 1. Analysis, probability, inference and learning theory
| Week | Topic | Theorem of the week | Modules | Hours |
|---|---|---|---|---|
| 1 | Finite classes and symmetrization | Theorem 41.5 (Symmetrization) | 41, G1 | 7.2 |
| 2 | Where did the logarithm come from? | Theorem G1.6 (The complexity of thresholds) | G1, 41 | 7.7 |
| 3 | Convergence in law, with and without moments | Theorem G3.12 ($W_2$-convergence on the line) | M6, M9, G3 | 7.7 |
| 4 | Projection and compactness in Hilbert space | Theorem G2.5 (Least squares in Hilbert space) | M8, M7, G3, G2 | 6.8 |
| 5 | Kernels and the representer theorem | Theorem G2.14 (Representer theorem, with existence) | G2, 47 | 7.1 |
| 6 | Tails and maxima. Cumulative set A | Theorem 34.7 (Tails, sums and maxima of sub-Gaussians) | 34, G13 | 7.2 |
| 7 | Uniform laws and fast rates | Theorem G4.5 (Fast rate for a finite class) | 34, G4, 41 | 7.7 |
| 8 | Localization | Theorem G4.9 (Risk of least squares by a fixed point) | G4, 42, M7 | 7.4 |
| 9 | The delta method. Cumulative set B | Theorem 30.2 (Delta method) | G13, 30 | 6.8 |
| 10 | Local asymptotic normality | Theorem G5.8 (Local asymptotic normality) | 30, 31, G5 | 7.3 |
| 11 | Functionals of the empirical law | Theorem G6.3 (The derivative of a quantile) | G5, 30, G6 | 7.4 |
| 12 | Nuisance functions. Cumulative set C | Theorem G6.10 (Normal limit with cross-fitting) | G6, G13 | 8.1 |

### Semester 2. High-dimensional statistics, optimization, networks and diffusion
| Week | Topic | Theorem of the week | Modules | Hours |
|---|---|---|---|---|
| 1 | Lower bounds for every estimator | Theorem G7.5 (Minimax risk of a sparse mean) | 72, G7, 73 | 7.6 |
| 2 | The Lasso | Theorem G8.5 (Prediction and estimation under the restricted eigenvalue condition) | G7, 24, G8, 35 | 7.7 |
| 3 | Interpolation. Cumulative set D | Theorem G8.8 (A tail that acts as a ridge penalty) | G8, G13 | 7.0 |
| 4 | Duality and the solution that is selected | Theorem G9.1 (Fenchel duality) | 21, G9, 20, 47 | 7.0 |
| 5 | Noise in the gradient | Theorem G9.7 (Constant step on a noisy quadratic) | 23, G9 | 7.1 |
| 6 | Networks near their start. Cumulative set E | Theorem 53.1 (Convergence inside a ball) | 53, G13 | 7.3 |
| 7 | Kernels that move | Theorem G10.3 (A moving kernel on a finite interval) | G10, 53 | 7.4 |
| 8 | Attention as an optimizer. Cumulative set F | Theorem 79.A.1 (The error is a polynomial in $G$) | 79, G13 | 7.2 |
| 9 | The stochastic integral | Theorem 66.12 (Itô's formula in several dimensions) | 65, S4, 66 | 7.0 |
| 10 | Generators, change of measure and time reversal | Proposition G11.3 (The generator backward in time) | 66, 67, G11 | 7.5 |
| 11 | Two samplers with the same marginals | Theorem 77.A.1 (Two samplers, one family of laws) | G11, 77, G12 | 7.3 |
| 12 | Transport and convergence. Cumulative set G | Theorem G12.9 (From transport distance to divergence) | G12, G13 | 8.2 |

Week 13 of each semester is an examination of 180 minutes, week 14 of the second one is for the capstone (10 to 12 hours). At 5 hours a week the two plans take 19 and 20 weeks, at 3 hours 37 and 37 weeks.

## 4. Mathematical corrections

In text that was on the live site before this revision:

| Item | What was wrong | Now |
|---|---|---|
| Problem 77.4 `#fr-diff-set4` | The reference to Girsanov's theorem printed the name of a section and not the theorem. | It links to Theorem 67.12. |
| Problem 78.4 `#fr-sample-set4` | The reference to Tweedie's formula printed the name of a section. | It links to the theorem in Module 29. |
| Theorem 77.2 | The proof gives a bound that is not in the paper, and this was said only in passing. | `#fr-diff-compare` puts both versions side by side with their conditions. The stronger bound was checked step by step and kept, as a result of this guide. |

In drafts of this revision, found before anything was shown: a constant in the fast rate theorem (now 2B + 8/3), a false counterexample for a bounded penalty in G2, two wrong sample numbers in the section on solvers, one part of a cumulative problem that could not be solved, one clumsy bound in Examination I.

In the reader, before this revision also on the live site: after a jump to another place **on the same page**, "Back" did not return to the old line. Addresses near the end of a page stopped too early. Both are repaired.

## 5. Sources and how far they were read

All on 24 December 2026. The seminar module shows the same information next to each claim.

| Source | Version | What was read |
|---|---|---|
| Rigollet, MIT 18.657, lectures 6 and 7 | Fall 2015 | session plan, lecture 7 with section 5.4 |
| Bartlett, Bousquet, Mendelson, Annals of Statistics 33(4), 2005 | arXiv:math/0508275 | excerpts, constants not checked and not quoted |
| Ding, Li, Xue | arXiv:2511.15841, preprint | Theorem 5.3 and condition (17) in full |
| Bartlett, Stat 210B, Berkeley | Spring 2013 | syllabus, titles of lectures 20 to 23 |
| Chernozhukov and coauthors, Econometrics Journal 2018 | arXiv:1608.00060v7 | Assumption 4.1, Theorem 4.1, footnote with a correction of the published version |
| Jin, Mackey, Syrgkanis, NeurIPS 2025 | arXiv:2507.02275v3 | Theorems 3.2, 5.3, 5.4, C.2 |
| Rigollet, MIT 18.S997, and Rigollet and Hütter | 2015, arXiv:2310.19244 | tables of contents |
| Bartlett, Long, Lugosi, Tsigler, PNAS 2020 | arXiv:1906.11300v3 | **abstract and bibliographic data only** |
| Yang | arXiv:2504.20617v2, preprint | Theorem 3.7, Corollary 3.8 |
| Jacot, Gabriel, Hongler, NeurIPS 2018 | arXiv:1806.07572v4 | Theorems 1 and 2 |
| Zhang, Frei, Bartlett, JMLR 2024 | arXiv:2306.09927 | Assumption 3.3, Theorems 4.1 and 4.2 |
| Multi-head softmax attention, 2025 | arXiv:2503.12734 | statements of section 4 |
| Zhang, Singh, Latham, Saxe, ICML 2025 | arXiv:2501.16265v2 | abstract only |
| Song and coauthors, ICLR 2021 | arXiv:2011.13456v2 | equations (5), (6), (7), (11), (13), Appendix D.1 |
| Chen and coauthors, ICLR 2023 | arXiv:2209.11215v3 | equation (2.8), Assumptions 1 to 3, Theorem 2, Corollary 3, section 5.2 |
| Jiao, Zhou, Li | arXiv:2510.27562, preprint | Theorems 1 and 2 |
| Li, Yan, ICLR 2025 | arXiv:2409.18959 | abstract only |

"Read" means: the statement was extracted from the text of the paper by a reading tool and compared with the course. No person has proofread it.

## 6. Tests and their results

| Check | Result |
|---|---|
| Preservation against the course before all revisions (`tools/preserve.py`) | 7580 original units, 0 lost |
| Labels and links (`tools/labels.py`) | 13110 links, 0 wrong, 0 without a target |
| Structure, style, solutions (`tools/check.py`, all chapters) | 147 chapters, 0 problems |
| Formulas (`tools/katex-check.js`, KaTeX 0.19.1) | 103195 formulas, 0 failed |
| Numerical checks (27 programs in `tools/numcheck`) | all pass |
| Calendars (`tools/numcheck/calendar.py`) | 1721 checks, 4821 exercises, 96 calendars, 0 failed |
| Every chapter in a browser at 390 and 1100 pixels (`tools/render_test.py`) | 147 chapters, 0 problems |
| Old addresses, saved marks, notes and highlights (`tools/site_test.py`) | 0 failed |
| The four reader tasks and the layouts (`tools/graduate_test.py`) | 176 checks, 0 failed |

The reader test (`tools/graduate_test.py`) carries out the four tasks of the brief on a desktop with the keyboard and on a phone with touch, and checks seven kinds of pages at 360, 390, 768, 1024 and 1440 pixels, with large text, at 200 percent zoom, in the dark theme and with reduced motion. The test and the pictures that it takes showed five faults that no other check had seen: the way back on the same page, addresses near the end of a page, buttons covered by invisible parts of tall formulas, a close button under the round button on phones, and a long way with the Tab key (now there is "Skip to the text"). The first version of the test did not really switch on the dark theme. This was visible in the pictures and is repaired.

Reference values of the brief, recomputed: 19/64, 17/64, 3/16 by enumeration (exact). Predictions 0.5, 0 and exact fit −1 (exact). W2 0.313305 and 0.114456 (tolerance 1e-6). One-step variances 1.022122 and 1.01 (tolerance 1e-6). Seeds and tolerances of the simulations are written in `tools/numcheck/g1.py`, `labs.py`, `grad.py`, `seminar.py` and `capstone.py`.

## 7. What is still open

1. **No second reader.** Nobody except the author has read the new proofs. The author read a second time the main proofs of G2 (compact operators, kernels), a part of G3, the main proofs of G4 to G12 and the section on Theorem 77.2. All other new proofs, the drills and the shorter problems were read once. The numerical programs test many of the results, not every step of a proof.
2. **Times are estimates.** Hard proofs may take twice as long.
3. **One source at the level of the abstract** carries a seminar: Bartlett, Long, Lugosi and Tsigler (2020). The seminar says so and asks the reader to open the theorem. The lecture notes of Berkeley and MIT were checked by their tables of contents and titles.
4. **Quoted, not proved,** and marked so in the text: Donsker's theorem and its entropy condition, Skorokhod's theorem in function spaces, Brenier's theorem, the sharp constant for sparse means, the general theorem on benign overfitting, the training part of Theorem 79.3.
5. **The proof views** "Why this step?" and "Reconstruct" exist for the central proofs of the graduate modules, for Theorem 41.5 and for the section on Theorem 77.2. The older proofs of the course do not have them.
6. **Real devices.** All tests ran in Chrome with simulated phones. Safari, screen readers and a real phone were not tried.

**Next, if the work goes on:** read the theorem of Bartlett and coauthors in full and complete the paper view in Seminar 3, then add the proof views to Theorems 30.4, 53.1 and 67.12, which the semester plans use as weekly theorems or tools.
