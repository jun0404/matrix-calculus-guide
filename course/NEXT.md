# State of the revision and the exact next unit

Branch `course-revision`, built on the course as it was at `c41a604`. Published on 2026-12-24 with pull requests 27 (`f13cf69`),
28 (`ae00456`) and 29 (`2c51ef6`). Update this file at the end of
every batch.

## Graduate curriculum and reader (published 2026-12-24 with pull request 30, `42624dc`)

The brief is `docs/graduate-brief.md`, the report with inventory, map of old addresses, sources, tests and open points is
`docs/graduate-report.md`. New: Modules G0 to G15 (`course/core/g-*.txt`), sections 77.A and 79.A, the tasks `course/extra/*-now.txt`,
`course/semesters.json` (the two semester plans), `course/grad.json` (the routes), `lab.js` (three experiments), `tools/ui/` (the reader),
`tools/graduate.py`, `tools/graduate_test.py`, `tools/numcheck/g1.py`, `grad.py`, `labs.py`, `seminar.py`, `capstone.py`.

**Next unit, if the work goes on:** read the main theorem of Bartlett, Long, Lugosi and Tsigler (arXiv:1906.11300v3) in full and complete the
paper view in Seminar 3 (`course/core/g-sem.txt`). Then add proof views (`%why`, `%gap`) to Theorems 30.4, 53.1 and 67.12.
Outstanding checks: a second reader, Safari, a screen reader, a real phone.

## Batch of 2026-12-24, third part: times, questions, research problems, stochastic modules, calendars (published)

What the owner asked for: "continue until finish". The four course-wide gaps against the brief are closed.

| Unit | Where | Checks passed |
|---|---|---|
| Timed sessions for every module. Each of the 4611 exercises has exactly one place in one of 722 sessions, 98.9 percent of them between 60 and 75 minutes. Eight exceptions, the longest has 87 minutes (`course/reports/workload-parts.md`) | `tools/sessions.py`, corrections of single placements in `course/plan-fixes.json`, result in `course/plans.json` | `tools/numcheck/calendar.py` |
| A question to answer first for 441 sections, with the answer folded | `course/questions/*.txt` | `tools/numcheck/questions.py`, 76 of them with a calculation |
| Solved problem sets for all research modules (R1 had its own), and a section on replicability, combining data and quantum states in Module 88 | `course/extra/fr-*.txt` | `tools/numcheck/research_sets.py` |
| New modules S1 (martingales, stopping, convergence, stochastic approximation), S2 (hitting times, periods, branching, waiting), S7 (numerical schemes, coupling, cost, stationary bias), S8 (exit times, scale function, boundary conditions, square-root diffusion) | `course/core/sp-mart.txt`, `sp-chain.txt`, `sp-num.txt`, `sp-exit.txt` with drills | `tools/numcheck/stoch.py` |
| New sections: scaling limits of walks (Donsker for Lipschitz functionals) in 65, time reversal with state-dependent noise and sensitivity estimators in 67, finitely many modes in 70, one binary signal in 71, long contexts in 50 (after Hilton-Jones, Norman and Zhu, ICML 2026) | `course/extra/sp-*.txt`, `dl-attn.txt` | same |
| Eight new problems in M4 and S4, five in M2, M3, M6, M7, M8 | `course/lessons`, `course/core` | `tools/numcheck/m4s4.py`, `drills_m.py` |
| Appendix G, study calendars for 3, 5 and 10 hours with a planner on the page (`cal.json`), routes in weeks, the first two weeks, a week of Ito calculus, the way from a finite average to a paper, before and after by part | `tools/studycal.py`, `tools/cal.js`, `course/reports/workload-parts.json` | `tools/numcheck/calendar.py` compares the planner with the tables, `tools/render_test.py` compares the page with the tables |
| Introduction: what one needs before starting, the first session, three new routes, the honest duration of the minimal core (it said two weeks) | `course/fixes/intro.txt` | build fails if a text does not apply exactly once |

How this differs from the brief: Modules 2 and 3 and the modules of Parts III to XII were not split into separate lesson modules of four sessions.
They keep their form, with sections in the order of the brief, openings from definitions, timed sessions and opening questions. So most modules
have more than four sessions. S1 to S15 of the brief are covered by S1, 65, S2, S4, 66, S7, 67, S8, 68, 69, 71, 55 and 70.

Not verified: all new texts were written and reread by the same author, with numerical tests. No second reader. The times are estimates. The
existence theorem of Yamada and Watanabe and the prefactor of Eyring and Kramers are quoted in S8. Of the paper behind the section in Module 50,
Sections 2 to 4 and the proof of Proposition 4.1 were read, not the experiments.

**Next unit, if the work goes on:** a second reader for the proofs of the new modules, then real times from students to replace the estimates.

## Batch of 2026-12-24, second part: Modules L7 and L8 (published)

| Unit | Where | Checks passed |
|---|---|---|
| Module L7, perturbation and majorization: principal angles, Davis-Kahan, majorization as averaging (Hardy, Littlewood, Polya), Schur and Horn, Jensen for finite sums, concave functions, Lidskii. 44 original items, 4 new problems, 2 figures | `course/lessons/la-pert.src.html` | build, preservation, formulas, render, site test, `tools/numcheck/l7.py`, 4 of 4 sessions in range |
| Module L8, graphs and Markov chains: Laplacian as a Gram matrix, filling in missing labels, ratio cuts, stationary distributions (existence, uniqueness), detailed balance, spectral convergence. 45 original items, 4 new problems, 2 figures | `course/lessons/la-graph.src.html` | same, `tools/numcheck/l8.py`, 4 of 4 sessions in range |
| Module 1 is now the spectral practice: Example 1.12, Drill 1.28, Problems 1.10, 1.13 to 1.15, 1.18, 1.20, 1.21, 1.23 to 1.25, 1.27 to 1.29, 1.33, with a table "which theorem answers which question" | `course/intros/lsp.src.html` | same |
| The opening of Module 1 (`lsp-o-...`) moved into the two lessons. The items kept their addresses and got the labels L7.x and L8.x | `tools/course.py` registers such ids | label check |
| Links to the sections of old Module 1 lead to the lessons | `SECTION` in `tools/arrange.py`, `course/fixes/intro.txt`, `lnm.txt`, `dl-linear.txt`, `sp-proc.txt` | label check |
| Overview boxes (`ov.json`): the boxes of Module 1 and of the Toolkit described sections that had moved and were rewritten. The six section boxes of old Module 1 are now closing summaries ("Looking back") in L3, L5, L6, L7 and L8. The introduction now gives the counted number of memorize lists (386, it said 330) and says that most research statements are proved | `course/intros/overviews.json` | build fails if a text does not apply exactly once |

All spectral sections of old Module 1 are placed. **Next unit:** group 02 continues with old Module 2 (norms, duality, conditioning) as
timed sessions, then old Module 3 (semidefinite order, Schur complements). After that S1 (filtrations and martingales) from the opening
and the proofs of Module 65, and session plans for M1 to M3 and M5 to M9.

## Batch of 2026-12-24: order of the whole course, openings from definitions, measure theory

What the owner asked for: "much more constructive, starting from definitions, propositions, reorder, revise, add contents".

| Unit | Where | Checks passed |
|---|---|---|
| New order: 14 parts, 116 modules in the order in which they can be built. Module numbers are permanent names. | `course/order.json`, `tools/arrange.py` (contents, home page, previous and next, search, counts, part numerals inside the text) | render test, label check |
| Opening section "The objects of this module" (or "Build it from definitions" in Part XIV) for 83 modules, numbered N.0.k: definitions, lemmas and propositions with full proofs, an example, a check | `course/openings/*.txt`, compiled by `tools/fnd.py` | formulas, labels, `tools/numcheck/openings.py`, render test |
| Modules M1, M2, M3, M5, M6, M7, M8, M9 (events, measures with the construction of Lebesgue measure, integral, joint laws, modes of convergence, change of measure with Radon-Nikodym, conditioning, limit theorems with a full proof of the central limit theorem). 6 solved problems each | `course/core/*.txt` | same |
| Appendix F, every definition and result in logical order, generated | `tools/arrange.py` (`spine`) | render test |
| Start here: the fourteen parts with a new roadmap figure (replaces "The thirteen parts" on purpose, listed in `tools/preserve.py`) | `course/intro-parts.src.html` | checked by eye |

New checks: `python3 tools/labels.py` (every printed label matches its target), `tools/render_test.py` (all chapters, two widths),
`tools/numcheck/openings.py`.

| Openings for every module, also `lsp`, `m0`, `fr-map`, `fr-bayes`, `fr-ai`, `fr-synth`. New introductions for `lsp` and `m0` | `course/openings`, `course/intros` | `tools/numcheck/openings.py`, `research_openings.py` |
| Pages of moved material: links to items that moved are folded into one closed list per section, sections without content are collected at the end | `tools/fold.py` | site test |
| About 119 drills for the eight probability modules | `course/core/*.drills` | `tools/numcheck/drills_m.py` |
| 70 proofs for statements that were quoted or only sketched | `course/proofs/*.txt` (`:for <id> \| label`, a label that starts with `part:` marks a partial proof) | `tools/numcheck/proofs.py`, `residual.py`, `research_proofs.py` |
| Corrections of false statements | `course/fixes/*.txt`, `course/reports/corrections.md` | each must apply exactly once |

State of the proofs (badges on the site, 1001 statements): in Parts I to XIII every theorem, proposition, lemma and corollary has a
complete proof, except Theorem 70.13 (Hairer), which is cited on purpose. In Part XIV these are cited: 73.4, 74.3 (a conjecture), 75.2, 76.3,
77.3, 84.3, 86.1 and R1.1. Partial, with the missing part named in the box: 79.3 (the minimizer is computed, convergence of the training is
cited), 80.4, 80.5 and 83.4 (informal statements, a precise version is proved).

Who checked: the proofs were written and reread by the same author, with numerical tests of the identities and inequalities. No second
reader has checked them.

Still open from this batch:

- The eight probability modules fill 2.6 to 3.4 sessions each (`course/reports/workload-rebuilt.md`). They are divided into sections, not into timed
  sessions with a plan.
- Modules S1 to S3, S5 to S15 of the brief are not separate modules. Modules 65 to 71 now have openings and complete proofs, but their
  practice has not been split into sessions.
- Module 62 follows the effective theory of Roberts and Yaida for the optimal depth (equation A.71 of the book, with the cubic
  term). That equation is quoted, not derived, and its use for residual rectifier networks beyond leading order is an extrapolation.
- Final renumbering is not planned any more: numbers are names, the list gives the order.

**Next unit:** see the batch above.

## Done and tested before

| Unit | Where | Checks passed |
|---|---|---|
| Inventory of the course | `course/inventory.json` (7580 units, counts agree with the site: 2817 drills, 837 numbered problems, 134 book problems, 203 workbook exercises, Toolkit 205 drills and 15 problems) | counts |
| Destination map and lookup | `course/map.json`, `course/where-did-it-go.md` | every unit has one destination |
| Audit before the revision | `course/reports/audit.md` | generated |
| Prerequisite graph | `course/prereq-graph.json` (references, split into statement and solution, classified as earlier, later, same module) | generated |
| Module B1, Statements, sets, sums and proofs (group 01, new bridge, first module after Start here) | `course/lessons/br-proofs.src.html`, all new: a diagnostic of 12 questions with routing, 4 sessions (quantifiers and implications, sets and functions, sums and induction, methods of proof), 5 propositions with proofs, 4 worked examples, 24 solved problems, 1 figure | build, formulas, browser test, figure checked by eye, all four sessions in range |
| Module T1, Matrix products by hand (group 01) | `course/lessons/tk-products.src.html`, 75 original units moved from the Toolkit (Rules 1 to 7 with proofs and worked examples, the four readings, the data matrix remark, Drills 0.32 to 0.38 and 0.43 to 0.76, study notes), 2 new definitions, 1 new lemma with proof (brackets, sums, transposes), 3 new problems, 3 new figures, a copy of the question generator | build, preservation, formulas, browser test, figures checked by eye at 1100 and 390 pixels |
| Module T2, Trace and inner products of matrices (group 01) | `course/lessons/tk-trace.src.html`, rebuilt: 30 original units from the Toolkit (Theorems 0.2, 0.3, 0.6, 0.10, Definitions 0.4, 0.9, Corollary 0.7, Example 0.5, Drills 0.21 to 0.28, 0.30, 0.42, Problems 0.2, 0.3, 0.13, 0.15, 0.11, study notes), 2 new lemmas with proofs (trace of a sum and a transpose, the inner product as a dot product with the squared norm of a sum), 3 new definitions, 1 worked example, 6 new problems. Session 4 is the orthogonal decomposition, Problem 0.15 before Problem 0.11. | build, preservation, formulas, browser test, all four sessions in range |
| Module T3, Data tables (group 01) | `course/lessons/tk-data.src.html`, 46 original units from the Toolkit (Rule 8 with table and worked example, Rounds 7 to 10 without Drills 0.93 and 0.104, Drills 0.31, 0.39, 0.41, first part of Example 0.8, Problems 0.12 and 0.9, both remarks, study notes and generator of the workshop), 2 worked examples (a first fit with prediction, residual and squared loss, packing a sum), 6 new problems, 1 proposition with proof. The centering session came from the old T2. | build, preservation, formulas, browser test, all four sessions in range |
| Module B2, Combinations, span, independence and rank (group 01, new bridge, after T3) | `course/lessons/br-rank.src.html`, new except Drills 0.104 and 0.40 from the Toolkit: span and subspaces, linear independence, the theorem that p+1 combinations of p vectors are dependent (proof by induction), basis and dimension, rank factorization A = CR with equal row and column rank, rank of a product, square matrices of full rank, invertibility of X^T X. 3 definitions, 10 results with proofs, 3 worked examples, 20 solved problems. Proves that Definition T1.3 agrees with the general rank. | build, preservation, formulas, browser test, all four sessions in range |
| Module B3, Lengths, angles and projections (group 01, new bridge, after B2) | `course/lessons/br-proj.src.html`, all new: length and distance, the Cauchy-Schwarz and triangle inequalities, cosine similarity, orthogonal and orthonormal lists, coordinates by dot products, projection onto a line, the Gram-Schmidt process, projection onto a subspace with the closest point proof, projection matrices with the converse (symmetric and idempotent), the mean and the centering matrix as projections, the closest symmetric matrix. 10 results with proofs, 3 worked examples, 23 solved problems, 2 figures. Returns by links to Problem 0.9, Problem 0.11, Problem 0.15, Problem T1.3 and Proposition T3.1 | build, formulas (969), browser test, numbers checked with `numpy` (30 checks), 4 of 4 sessions in range (74, 67, 72, 68) |
| Module B4, Real sequences and completeness (group 01, new bridge, after B3) | `course/lessons/br-seq.src.html`, all new: convergence with tolerance and index, uniqueness and boundedness, limit laws, squeeze, Bernoulli and the geometric sequence, supremum and the completeness axiom, the Archimedean property, bounded monotone sequences, existence of the square root of 2, upper and lower limits, subsequences, Bolzano and Weierstrass, the Cauchy criterion, finite geometric sums, the contraction principle with an error bound. 1 axiom, 13 results with proofs, 3 worked examples, 22 solved problems, 2 figures | build, formulas (1092), browser test, numbers checked by `tools/numcheck/b4.py`, 4 of 4 sessions in range (74, 74, 73, 74), module 298 minutes |
| Module B5, Series, continuity and compactness (group 01, new bridge, after B4) | `course/lessons/br-compact.src.html`, all new: series and their rules, geometric series, comparison and absolute convergence, convergence of vectors entry by entry, closed, bounded and compact sets, Bolzano and Weierstrass in R^n, continuity with sequences and with tolerances, rules and a stock of continuous functions, Lipschitz functions, closed sets from continuous functions, the extreme value theorem, existence of minimizers for functions that grow at infinity, ridge and lasso losses have minimizers, the logistic loss on one example has none. 15 results with proofs, 1 worked example, 23 solved problems, 2 figures | build, formulas (1008), browser test, dark mode check of all new figures, numbers checked by `tools/numcheck/b5.py`, 4 of 4 sessions in range (74, 71, 74, 65), module 286 minutes |
| Module L1, Linear systems and null spaces (group 02, first module) | `course/lessons/la-sys.src.html`, all new: row operations as invertible matrices, reduced echelon form and Gauss-Jordan elimination with proofs, the columns and the solutions read off the reduced form, null spaces and special solutions, the rank-nullity theorem, solution sets as shifted null spaces, rank of the Gram matrix, one-sided inverses, the inverse by elimination, LU, the four subspaces with orthogonal complements, certificates of impossibility, the shortest solution. A rank-deficient example (redundant features, interpolating weights) comes before every uniqueness claim. 20 results with proofs, 3 worked examples, 22 solved problems, 2 figures | build, formulas (1201), browser test, light and dark screenshots, numbers checked by `tools/numcheck/l1.py`, 4 of 4 sessions in range (74, 73, 74, 74), module 297 minutes |
| Module L2, Least squares as projection (group 02) | `course/lessons/la-ls.src.html`: the normal equations proved by projection, a rank-deficient fit (redundant cat and dog features with noisy observations) before the uniqueness theorem, the hat matrix and leverages, QR and why the normal equations lose digits (the Läuchli matrix), the shortest least squares solution and the pseudoinverse, ridge as least squares on augmented data, the limit of ridge as the penalty goes to 0 by compactness, a penalty toward a guess. 11 results with proofs, 5 worked examples, 18 new solved problems. Original items placed: Drills 40.1, 40.3, 40.4, 40.5, 40.7, 40.8, 40.10, 40.29, 40.31, 40.34, 40.35 and the first visit of Problem 0.8 (parts a to c). Three inserted notes: the first visit of Problem 0.8, a correction in Drill 40.7, the data of Drill 40.8. 2 figures | build, formulas (3722 in L2, Module 40 and the Toolkit), browser test, light and dark screenshots, numbers checked by `tools/numcheck/l2.py`, including the original drills and the claim that QR solves the Läuchli example to the last digit while the normal equations fail, 4 of 4 sessions in range (72, 67, 74, 69), module 285 minutes |
| Module L3, Symmetric matrices and the spectral theorem (group 02) | `course/lessons/la-sym.src.html`: an orientation block with the map of old Module 1, then the largest Rayleigh quotient is an eigenvalue (compactness and a first-order argument without derivatives), orthogonality of eigenvectors and invariance of the complement, orthogonal matrices, the real spectral theorem by induction with all eigenvalues and eigenspaces accounted for, 2 by 2 eigenvalues and the characteristic polynomial without general determinants, functions of a symmetric matrix with a proof that they do not depend on the eigenbasis, square roots and whitening, the curvature of a quadratic loss. 3 definitions, 5 results with proofs, 1 worked example, 11 new solved problems. Original items placed (51 units, counting each proof): the map (prose, five master ideas, figure, table, study notes), Example 1.10 and the insight on stretching, Theorem 1.11, Theorem 1.13, Example 1.14, Theorem 1.15, Theorem 1.16, Example 1.17, master ideas 1 and 2 at work, five checks with numbers, the quick check after Weyl, the insight on Lipschitz eigenvalues, the opening of the optimization section, its study notes, Drills 1.1, 1.3, 1.4, 1.7, 1.17, 1.19, 1.20, 1.21, 1.23 to 1.27, 1.29 to 1.32, Problems 1.3 and 1.26. 3 figures | build, formulas (3323 in L3 and old Module 1), browser test, light and dark screenshots, no display formula wider than a phone screen, numbers checked by `tools/numcheck/l3.py` (50 checks, including the original drills and random tests of Weyl and interlacing), 4 of 4 sessions in range (72, 73, 70, 72), module 298 minutes |
| Module L4, Determinants (group 02, new bridge) | `course/lessons/la-det.src.html`, all new except Problem 1.2: determinant functions defined by three rules on the columns, the 2 by 2 case from the rules, what the rules imply, uniqueness by column operations, triangular matrices, existence by expansion along the first row, the product rule, transposes, expansion along any row or column, cofactors, the adjugate and Cramer's rule, block triangular matrices, determinants of matrices of polynomials, the characteristic polynomial with the trace and the determinant as coefficients, symmetric matrices with p(t) the product of the factors t - lambda_i. 3 definitions, 12 results with proofs, 3 worked examples, 17 new solved problems, 1 figure. Original item placed: Problem 1.2 of old Module 1 | build, formulas, browser test, light and dark screenshots, no display formula wider than a phone screen, numbers checked by `tools/numcheck/l4.py` (34 checks, including exact rational tests of the expansions, the transpose, product and adjugate theorems on random integer matrices), 4 of 4 sessions in range (63, 61, 63, 67), module 255 minutes |
| Module L5, Complex eigenvalues and Schur (group 02) | `course/lessons/la-schur.src.html`: complex numbers with conjugates and moduli, the polar form and roots, quadratic equations, the fundamental theorem of algebra proved with Corollary B5.16 and the argument of d'Alembert, real polynomials and conjugate pairs, complex vectors and matrices, the conjugate transpose and the inner product of C^n, orthonormal bases and unitary matrices, where the eigenvalues of Hermitian, skew-Hermitian and unitary matrices lie, the Cayley-Hamilton theorem, transient growth of a matrix that is not normal, the axis of a rotation of space. 2 definitions, 6 results with proofs, 1 worked example, 10 new solved problems, 1 figure. Original items placed (30 units): Definition 1.1, Example 1.2, Theorems 1.3 and 1.4 (Schur), Example 1.5, Corollary 1.6, Example 1.7, the quick checks, the study notes of both sections, Definition 1.8, Theorem 1.9, Drills 1.9 to 1.16, 1.18, 1.22 and map Drill 1.8, Problems 1.1 and 1.8. One formatting correction in the study notes, recorded in `course/reports/corrections.md` | build, formulas (2673 in L5 and old Module 1), browser test, light and dark screenshots, no display formula wider than a phone screen, numbers checked by `tools/numcheck/l5.py` (35 checks, including random tests of Schur, Corollary 1.6, Cayley-Hamilton, Theorem 1.9 and Proposition L5.8), 4 of 4 sessions in range (63, 63, 65, 71), module 265 minutes |
| Module L6, The SVD and trace inequalities (group 02) | `course/lessons/la-svd.src.html`: the sections of old Module 1 on the singular value decomposition and on trace inequalities (54 units): Theorems 1.18, 1.20, 1.22 (Eckart-Young-Mirsky), 1.24 (Ky Fan), 1.25 (Fan), Corollary 1.26 (Hoffman-Wielandt) with proofs, Examples 1.19, 1.21, 1.23, the insight, master ideas 3 and 4 at work, five checks with numbers, the quick checks, both study notes, Drills 1.33 to 1.47, map Drills 1.2 and 1.5, Problems 1.4, 1.9, 1.11, 1.12. New: the image of the circle under a matrix without real eigenvalues, the steps of the proof in the terms of this course, positive semidefinite matrices defined where the drills first need them, 5 solved problems (an SVD of a tall matrix, what keeps singular values, the norm of a product, ridge regression in SVD coordinates, the distance to the nearest singular matrix). 1 figure | build, formulas (2012 in L6 and old Module 1), browser test, light and dark screenshots, no display formula wider than a phone screen, numbers checked by `tools/numcheck/l6.py` (31 checks, including random tests of Theorems 1.20, 1.22, 1.24 to 1.26 and Problem 1.9), 4 of 4 sessions in range (63, 66, 69, 73), module 274 minutes |
| Module S4, The stochastic integral (group 09) | `course/lessons/sc-integral.src.html`, 30 original units moved from old Module 66, 7 new problems, 5 new results with proofs, 1 recorded simulation | build, preservation, formulas, browser test, simulation |
| Module M4, Interchanging limits (group 05) | `course/lessons/mp-limits.src.html`, Theorem 19.6 with its proof and Problem 19.8 moved from old Module 19, 8 new problems, 6 new results with proofs | build, preservation, formulas, browser test |
| Module R1, research lesson on anytime step sizes (group 10, for old Module 84) | `course/lessons/rs-anytime.src.html`, one cited theorem with its source record, 4 solved problems labeled as course derivations, 1 open question marked as such | build, formulas, browser test |
| Verified bibliography | `course/bibliography.md` (6 entries, each with how far it was read) | written |
| Move machinery | `tools/course.py`: moves by id, split of a unit, folded table, link left in the old place, legacy anchors, search entries, highlight migration version 1 | browser test with saved data |
| Time estimates of the rebuilt modules | `tools/workload.py`, `course/reports/workload-rebuilt.md`: every session with reading, examples and proofs, drills, problems, predictions, recall and correction, against the ranges 60 to 75 and 240 to 300 minutes. `--sync` writes the computed times into the lessons. | generated, 57 of 66 sessions and 15 of 17 modules in range, exceptions listed below |

## Exact next units, in order

The Toolkit part of group 01 is placed (T1, T2, T3). Still in the old Toolkit and waiting for their lessons:
Drill 0.93 (backward rule of a layer), Drill 0.29 and the
second part of Example 0.8 (expectation), and everything the brief assigns to group 03 (notation, shapes, cheat sheet,
proofs, little-o, the workshop on gradients, Problems 0.1, 0.4 to 0.7, 0.10, 0.14). Problem 0.8 is in Module L2 (first visit).

1. Done: Modules L7 and L8, and the spectral practice (Module 1). See the batch at the top.
2. Now old Modules 2 (norms, duality, conditioning) and 3 (semidefinite order, Schur complements) in the order of the brief. Items of old Modules 1 and 2 that need probability (Example 1.12, Drill
   1.28, Problems 1.13, 1.21, 1.24, 1.25, the sections on norm balls and random matrices) or subgradients (lnm-sub)
   wait for groups 04, 05 and 07. M1 to M3 before any further use of M4. S1 to S3 before any further use of S4. Old
   Module 84 is rebuilt around R1 when group 10 is reached.

## Open dependencies of the finished modules

- L6 needs L3 (Theorem L3.5, Courant-Fischer, interlacing), L2 (Theorems L2.8 and L2.10), L4 (Problems L4.8, L4.15),
  L5 (part 5 of Lemma L5.7, read with real vectors) and T2 (trace, Frobenius norm). It defines positive semidefinite
  matrices in Session 4 and previews by name: the modules on semidefinite matrices, old Module 2 (condition
  numbers), old Modules 50 and 52 (low-rank layers), Example 1.12 (probability).
- L5 needs L4 (all of it, over C), L3 (Theorem L3.5 and its proof, the quarter turn T), B5 (Propositions B5.12, B5.13,
  Corollary B5.16), B4 (Lemma B4.4, Lemma B4.17), B3 (Theorems B3.3, B3.7, Proposition B3.5), L1 (Corollary L1.14) and
  the addition formulas of sine and cosine from school. It says that the results of B2, L1 and L4 hold over C with the
  same proofs, and does not repeat them. It previews by name: the discrete Fourier transform (Problem L5.2), orthogonal
  initialization of recurrent models (Problem L5.10), the perturbation of eigenvalues of Example 1.7 (Module 14),
  positive semidefinite matrices (study notes).
- L4 needs L1 (Definition L1.1, Lemma L1.2, Theorem L1.15, Proposition L1.12), B2 (Corollary B2.6, Theorems B2.10,
  B2.13, B2.14), B3 (Theorems B3.2 and B3.6), L3 (Definition L3.1, Theorem L3.5, Lemma L3.6, Problem L3.10, the
  curvature of a quadratic loss), L2 (the normal equations of a line, Drill 40.3), T1 (Rule 4) and B1 (induction). It
  previews by name: L5 (complex roots), the module on conditioning (singular values as the test of near
  singularity), the module on semidefinite matrices (the Schur complement formula, sketched in Problem L4.13, must be
  proved there, with a positivity test that works in every size, promised in Problem L4.17), the modules on
  probability and statistics (the log determinant of a covariance, the slope as covariance over variance), Laplacians
  of graphs and chains of invertible layers. The group 03 lesson on the derivative of the determinant can cite
  Definition L4.1 (multilinearity in columns), Theorem L4.10 (cofactors) and Theorem L4.14.
- L3 needs B5 (Theorem B5.15, Propositions B5.8 and B5.13), B4 (Lemma B4.4, Problem B4.22), B3 (Proposition B3.5,
  Theorems B3.7, B3.8, B3.10, Definition B3.9, the opening example of Session 4), B2 (Corollary B2.6, Theorems B2.8,
  B2.13), L1 (Theorem L1.10, Corollary L1.14, Problem L1.5), L2 (Theorem L2.10), T1 (Rules 1, 6, 7) and T2 (Lemma T2.1,
  Theorem 0.3, Problem 0.11). It previews by name: L4 (determinants and characteristic polynomials of every size), L5
  (Examples 1.2 and 1.7, Schur), the optimization modules (they must call lambda_n and lambda_1 of a quadratic loss its
  strong convexity and smoothness constants, and prove the rate (kappa - 1)/(kappa + 1) for every symmetric matrix
  with positive eigenvalues by the change of coordinates of Problem L3.8), whitening. The orientation block keeps the
  map of old Module 1, where "this module" means old Module 1, and says so. The obligation of T3 (reuse the scatter
  matrix diag(2,6) of Problem 0.9 in the PCA example) moves with Example 1.12 to the probability modules.
- B1 needs school algebra only. Its examples avoid matrices. T1 cites its Proposition B1.3 (order of a double sum).
  Later modules must cite B1 for induction, contradiction and uniqueness proofs where they first use them.
- B2 needs T1 (Rules 2, 4, 5, 6, Problem T1.3), B1 and, in session 4, the sum of squares of T3. Group 02 must start
  from its Theorems B2.13 and B2.14 (linear systems, null spaces, least squares) and must not redefine rank. Rank and
  nullity (the dimension of the set of v with Av = 0) is not proved yet and belongs to the first module of group 02.
- L2 needs L1 (Theorems L1.9, L1.13, L1.18, L1.20, Proposition L1.12, Problems L1.5, L1.21, L1.22), B3 (Theorems
  B3.6, B3.7, B3.8, B3.10, Proposition B3.5, Problems B3.16, B3.21), B5 (Theorem B5.15, Propositions B5.8, B5.13,
  Problem B5.9), T1 (Rules 2 and 4, Problem T1.2) and T2 (cyclic rule). It previews by name: quadratic losses (where
  Theorem 40.1 must be placed as a second derivation of Theorem L2.3), norms and conditioning (the condition number
  of X^T X), the SVD (the exact rate in Problem L2.17), semidefinite matrices (Problem L2.16), Gaussian conditioning
  and Bayesian regression (Problem L2.18), leave-one-out (Module 40). Obligations created: the module on finite second
  moments must link back to Problem 0.8 (`#m0-p-risk`) for part (d) with its own minutes, and Drill 40.2, when
  placed, needs an inserted note with the data of Drill 40.1.
- L1 needs B2 (Theorems B2.8, B2.10, B2.12, B2.13, B2.14, Lemma B2.2), B3 (Theorems B3.6, B3.8, B3.10, Problems
  B3.10, B3.16, B3.20, B3.21), T1 (Rules 2, 4, 5, Lemma T1.2) and, in Problem L1.22, Proposition B5.8. It previews by
  name only: gradient descent (Problem L1.22 states the update rule and assumes convergence), the SVD and the
  pseudoinverse, ridge regression, double descent. L2 must cite Proposition L1.12 for the solvability of the normal
  equations and Theorem L1.20 for the minimum-norm solution, and must not prove them again.
- B5 needs B4 (all of it), B3 (norm, Cauchy-Schwarz, Problems B3.2 and B3.4, Theorems B3.8 and B3.10) and B1
  (Problem B1.16). It takes the continuity of exp, log, sin, cos and the square root from school calculus, says so,
  and does not prove it. It previews by name only: the matrix exponential and Taylor series (Problem B5.4), logistic
  regression and separable data (Problem B5.12), the modules on classification and neural networks (Problems B5.16,
  B5.18), symmetric matrices (the quadratic form on the sphere) and regression (ridge and lasso). The spectral module
  must use Theorem B5.15 on the unit sphere for the existence of an eigenvector and cite Corollary B5.16 for minimizers.
  Uniform convergence and countability are not in B5. The measure sequence (group 05) must teach them before use.
- B4 needs B1 (quantifiers and their negation, contradiction, induction, Proposition B1.4, Problem B1.16) and B3
  (triangle inequality, Problem B3.2). Its examples use the slope of a function of one variable. It previews, by name
  only, eigenvalues (Problem B4.6), the condition number (Problem B4.22), smooth functions (Problem B4.11) and
  subgradient methods (Problem B4.17). The descent lemma module must cite Problem B4.11 for its last step. The
  conditioning module must prove the factor (kappa - 1)/(kappa + 1) announced in Problem B4.22. M4 can now cite
  Definition B4.10 for lower and upper limits. Series are not in B4. They open B5.
- B3 needs T1 (outer products, Problem T1.2, Problem T1.3), T2 (Lemma T2.3, the cyclic rule, Problems 0.11 and 0.15),
  B2 (span, basis, dimension, Theorem B2.8, Theorem B2.12) and B1 (induction, Problem B1.24). It previews, by name only,
  the modules on general inner products, on norms and on least squares. The least squares module must start from
  Theorem B3.8 (projection with an orthonormal basis) and derive the formula for a basis that is not orthonormal. It
  must reuse Problem B3.17 (one feature, w = 29/14) as its first example. The spectral modules must cite Theorem B3.7
  for orthonormal bases and Theorem B3.10 for projection matrices and must not prove them again. The QR
  factorization is not stated in B3. It belongs to the least squares module.
- T1 needs only vectors and the dot product. It refers forward, as previews only, to the module on rank (the word rank
  is used in T1 only for a column times a row, Definition T1.3), to `m2-cost`, to the derivative modules and to
  Problem 0.9 in T2. The round captions, the generator and the study notes of the workshop stay in the old Toolkit,
  which is the complete ordered view of the workshop. T1 carries a second copy of the generator.
- T2 needs T1 (matrix products, the vectors `e_i`, Lemma T1.2, diagonal factors, the inverse as defined in T1). It refers
  forward, as previews only, to the derivative modules, to eigenvalues (Problem T2.2), to `lpd-products` (Problem T2.6)
  and to Modules 8 and 14 (solution of Problem 0.11). Drill 0.29 and the second part of Example 0.8 stay in the old
  Toolkit until expectation is taught. The stars of Problem 0.11 are unchanged.
- T3 needs T1 and T2. It refers forward, as previews only, to regression (the word gradient in Drill 0.89 and in the
  remark on later uses), to rank, to positive semidefinite matrices, to the singular value decomposition (Drill 0.98)
  and to PCA (`lsp-ex-pca`). When Module 1 is rebuilt, its PCA example must reuse the scatter matrix diag(2,6) of
  Problem 0.9. The first regression lesson must prove that X^T r is the gradient of the squared loss and should reuse
  the worked example of T3 session 2 (X, y = (3,1,7), w = (2,1)).
- M4 needs M3 (integral of nonnegative functions, monotone convergence) and the analysis bridge (lower and upper limits).
  Problem 19.6 stays in old Module 19 until the estimators of that module are rebuilt. M6 must prove the version of
  Theorem M4.5 for convergence in probability and the converse.
- S4 needs S1 (filtrations, martingales), S3 (Brownian motion, fourth moment, quadratic variation), M5 (Tonelli),
  M6 (completeness of L2, Cauchy-Schwarz), M8 (conditional expectation), M9 (characteristic functions,
  Borel-Cantelli, Chebyshev). None of these is rebuilt yet.

## Unverified or unfinished, to be named in every report

- R1: the proceedings PDF of the paper could not be opened. The theorem was checked against arXiv version 2 through
  an automated text extraction. Page numbers, constants and differences between the versions are not verified.
  Two 2026 preprints are listed by title only. The status of the open question is not asserted.
- The source locator in S4 for the density of step processes (Øksendal, sixth edition, Section 3.1, Steps 1 to 3)
  was written from memory and has not been checked against the book.
- The time estimates are computed from length and type by `tools/workload.py`. They are editorial, not measured.
  The session plans printed in B1, T1, T2, T3, B2, B3, B4, B5, L1, L2, L3, L4, L5 and L6 state these computed times, and all fifty-six sessions are in range.
  Exceptions that are not yet resolved: M4 sessions 1 to 3 (36, 44, 49) and session 4 (87). S4 sessions 1, 2 and 4
  (45, 52, 57), session 3 (89) and the laboratory (50). R1 is one lesson of 70 minutes and becomes part of a module
  when group 10 is rebuilt. The plans printed inside M4 and S4 still show the earlier
  hand-set times. The rule counts a proof at twice its reading time with a minimum of 3 minutes. That is too low
  for the long proofs of M4 and S4, so their sessions need a manual check before they are rebalanced.
- The prerequisite graph is built from links. It does not yet see a dependency that is not linked. The item-level
  review (statement and solution of every exercise) is done only for T2 and S4.
- Skills taught are so far the titles of the items. Item-level skill tags exist only for the new problems.
- Study plans for 3, 5 and 10 hours a week and the before and after workload table do not exist yet. The list of
  corrections (`course/reports/corrections.md`) has three entries so far: a wrong reference in Drill 40.7, restated
  data in Drill 40.8, and asterisks shown instead of bold type in the study notes of old Module 1. Since then Theorem 62.9 and three
  more statements needed corrections, listed in the same file.
- The rebuilt modules are listed in a provisional part at the end of the contents. Final order and numbering
  are generated when all groups are rebuilt. Moved items keep their old labels until then.
- Module-level completion is not migrated. A reader who finished old Module 0 does not get T2 marked finished.

## Decisions for the owner

- **Notation.** The brief writes W for Brownian motion. All original items of old Modules 65 to 71 write B. New
  text uses W and each module says so. A scripted rename of the originals to W is possible, with a change record.
- **The pilot.** Start here and Module 4 were rewritten on 2026-12-21 under the earlier standard and are live.
  They are the baseline of the inventory. The versions before the pilot are in commit `62eb037`.

## Known issues in the original, not yet fixed

- The style class `tb` is used both for toolbar buttons and for orange labels inside figures. The button rule
  (bold, larger) leaks into figure labels, for example in the figure of Module 4. The new figures of T1 set
  weight and size on the label itself. The site style was not changed.
- Thirteen ids are used twice inside chapters of old Part X.
- `ov.json` says Part XIII has sixteen topics in Modules 72 to 89. The contents list Modules 72 to 90.
- 107 references inside exercises point to a later module (15 in statements, 92 in hints or solutions).
  They are listed by `tools/audit.py` and must be resolved when their units are placed.

## Known issue of the site found in this batch

The rule `figure.fig svg { width: 100%; display: block }` also styles the inline SVG that KaTeX uses for square
roots and wide accents, so `\sqrt` inside a figure caption renders without its radical sign. New captions avoid
formulas that KaTeX draws with inline SVG. The site CSS is unchanged (visual language preserved), the owner may
want to narrow the rule to `figure.fig > svg`.

## New build feature in this batch

`course/modules.json` edits now have a second kind, `{"unit", "insert_before", "insert"}`, which adds a note to a moved
item and removes nothing. It is used for visits (Problem 0.8), corrections (Drill 40.7) and restated data (Drill
40.8). Corrections are listed in `course/reports/corrections.md`. A visit note that states "About N minutes" is what
the time estimator counts for that item in that session.

`tools/workload.py` treats a block whose title starts with "Orientation" like a diagnostic: it is reported apart
from the sessions and is not written into the plan table. Module L3 uses it for the map of old Module 1.

The link left in an old chapter for a moved item points to the item's own address, unless the item has none or its
first id only names a part of a drawing (the arrowhead marker `sp-arr` of the map figure of old Module 1). Then it points
to the session of the new module that holds the item. `tools/site_test.py` follows that link for such items instead of
the drawing id. 163 old addresses pass at both widths.

`course/modules.json` edits have a third kind, `{"unit", "replace", "with"}`, for a formatting error that changes no
word or formula. It must apply exactly once, or the build fails. Module L5 uses it for the study notes of old Module 1.
