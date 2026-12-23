Revise The Mathematics of Machine Learning
Act as the lead mathematics author, curriculum editor, and engineer for The Mathematics of Machine Learning. Work in the existing project. Implement the course revision in full, including the mathematics, problem sets, solutions, diagrams, study routes, and navigation. Preserve the site's visual language and study tools. Leave publication to the owner.
1. The result I want
A mathematics undergraduate with single-variable calculus and elementary matrix arithmetic should be able to start at the beginning, learn to write proofs, and eventually read and question recent ML theory papers. Teach the missing multivariable calculus, analysis, probability, and numerical methods before relying on them. Provide a short proof of the first nontrivial claim on every new topic or connect it to a theorem the student has already mastered. Keep the derivative as a linear map as the organizing idea. Develop two more ideas alongside it. What information does a prediction use? What justifies taking a limit? Return to each question with increasingly powerful mathematics.
Preserve every existing lesson at full depth and length. Rearrange parts, modules, sections, subsections and individual exercises. Keep each proof intact or split it into logically complete lemmas. Keep all special cases, alternate derivations, figures, drills, hints, solutions, book attributions, cumulative sets, review notes, and appendices. Correct mistakes with a full replacement argument and a change record. Never trade an existing proof for a summary or a link. Keep every original requirement on the complete route. Shorter routes are additional ways to study the same course.
Balance through redistribution and expansion. Give measure theory a proper sequence. Develop stochastic calculus from first principles. Turn research surveys into lessons where students derive something, test it, and explain its limits. Apply the same depth review to all other topics. Resist increasing length by repeating definitions or generating cosmetic variants of an exercise.
2. Inventory the course before moving anything
Use the current repository and fully rendered lessons. The reference site has display numbers 0–90 across 13 parts. Some sections load after the first screen. Verify the counts again, including content inside closed solution panels. The old numbers below are locators. Read the underlying items before assigning destinations. Display number 10, for example, uses the route #m7.
Create a machine-readable inventory with stable ID, old URL and label, parent section, type, source, exact content fingerprint, prerequisites, skills taught, estimated minutes, difficulty, and associated answers, diagrams and notes. Distinguish drills, numbered problems, book problems and workbook items. Count each identity once.
Map every original unit to an ordered destination. For a split, track each fragment and retain a single entry point to the full original sequence. For a moved problem include its statement, all subparts, hints, solution, completion state and dependencies. Preserve legacy IDs as aliases. Generate a human-readable Where did it go? lookup.
Construct a prerequisite graph down to the subsection and problem level. Separate required knowledge from previews. Check both the statement and the solution. A reference to an unexplained later result can be a motivating preview only if no current task depends on it. Resolve cycles and add missing bridge lessons.
Measure reading, derivation and exercise time separately. Identify the longest and shortest units, missing proof steps, overloaded sections, unexplained notation, and long stretches without practice. Use this evidence to refine the proposed order below. Do not stop after the audit.
3. Rebuild the order of the entire course
The rows below are groups of modules in the default reading order. Split each group into sessions using §4. Move individual pieces across rows as specified. Place each original item once and link back to it whenever it returns.
Order
Source material by old number
New progression and reasons for the moves
01
Start Here, 0, new bridges
Keep the short scalar linearization example as motivation. Add a diagnostic with repairs for quantifiers, sums, functions, sets, direct proof, contradiction and induction. Begin with actual matrix arithmetic, then symbolic products, rank, inner products, elementary norms, orthogonality, projections and centered data. Teach real sequences, completeness and compactness before spectral existence proofs.
02
1–3, 0, early algebra from 40
Linear systems and null spaces → least squares as projection → symmetric eigenproblems → spectral theorem → SVD → norms, duality and conditioning → PSD order and Schur complements. Supply a rank-deficient example before stating uniqueness claims.
03
0, 4–8, 10, early 11–12
Limits, scalar Taylor remainders and norm bounds → scalar and multivariable changes → linear approximation → Jacobian action → gradient via an inner product → product and chain rules → numerical checks → matrix differentials, inverse and determinant → adjoints, vectorization and Kronecker products → automatic differentiation → Hessians.
04
9, 12–18, 20–22, 24–25, deterministic 40
Quadratic loss → smoothness and convexity → gradient descent → optimality conditions → Newton, conjugates, smoothing, nonsmooth methods and acceleration. Teach implicit differentiation before solver gradients. Give ODE existence and uniqueness before sensitivities, then variations. Teach the implicit function theorem and constrained optimality conditions before differentiating a constrained optimum. Place spectral derivatives and custom rules after their factorizations. Defer Fisher information and randomized estimators in 13 to their prerequisites.
05
New measure and probability sequence, 19, probabilistic 13, 23
Teach §6. Return to exchanging differentiation and expectation, simulation gradients, randomized trace estimates and conditional noise in SGD. Keep finite-sum versions accessible earlier.
06
26–33, 40, 63–64, remaining 13
Gaussian conditioning and regression → likelihood and score → information and Cramér–Rao → exponential families and sufficiency → GLMs → large-sample results → testing, intervals and Bayes → PCA and latent variables → mixed models. Break out repeated measures, shrinkage, BLUP, REML, boundary tests and GLMMs. Derive the random-intercept shrinkage factor and compare small and large groups.
07
34–39, 40–47
Scalar tails → finite-class risk bounds → generalization, local averaging, margins, stability and online learning → random vectors, nets and projections → operator inequalities, Lieb and matrix concentration → random design and high-dimensional ridge → Marchenko–Pastur and double descent. Teach kernels from Gram matrices before neural tangent kernels. Develop log-concavity and functional inequalities before mixing bounds.
08
47–54, 56–62, deterministic and latent-variable sections of 55
Layers and backprop → approximation → attention → initialization → training dynamics and curvature → tangent kernels → infinite-width theory → finite-width corrections and representation learning. Add Gaussian process, cumulant and asymptotic expansion prerequisites. Derive change of variables and continuous flows after Jacobians and ODEs. Develop the ELBO after conditional laws and KL divergence.
09
65–71, stochastic sections of 55, links to 19, 23, 29, 36
Follow §7. Keep elementary denoising after Gaussian conditioning. Place time reversal and the probability-flow sampler after Itô calculus, densities and the forward equation. Teach core ML applications before singular SPDEs.
10
72–90, epilogue, A–E
Teach paper reading, then the research sequence in §9. Link each research lesson back to its earliest usable example. Make 90 a synthesis project. Update the formula sheet, MIT reading notes, Python examples, source map, workbook and epilogue wherever material moved.
Keep meaningful early ML payoffs. A student should compute a prediction, a residual, and a squared loss in the first module. Prove the normal equations before using their statistical interpretation. Revisit the same fit with noise, regularization and random design. Each return must answer a question that the earlier treatment left unresolved.
4. Make study time predictable
Use these as initial editorial estimates. Recalibrate after writing actual lessons and solutions. Never present estimates as measured student performance.
Subsection — one question or technique, usually 10–20 minutes. Keep a proof with its decisive step. For a long proof, create named intermediate lemmas and stopping points.
Section — one 60–75 minute study session, usually three or four subsections including active work. A sample session has 5 minutes of retrieval, 15 of explanation, 15 of worked derivation, 25 of independent practice, and 5 of correction. Count time spent rereading difficult lines.
Module — normally four sessions, 240–300 minutes including problem solving and review. A part groups related modules. Split overloaded modules into consecutive, named modules. Expand thin ones with missing reasoning or integrate closely related sections. Keep orientation and reference pages separately identified.
Estimate each activity once. Start with 2–5 minutes for an arithmetic drill, 8–15 for a derivation, 20–40 for an independent proof and 45–90 for a small experiment. Adjust for difficulty, subparts, reading a solution, and failed attempts. Split a long laboratory at a reproducible intermediate result. Include all required practice in the estimate.
Report core and complete workloads separately. Assign every retained exercise a scheduled position on the complete route, including extra practice sessions. Never improve the balance metric by relabeling old work as optional or omitting problem time. Provide both reading length and minutes. Flag a section with more than twice its peers' median reading length even if its time estimate seems plausible.
Target at least 90% of teaching sections and modules within their respective ranges on each route. Bundle extra practice into named modules. Report partial start and end modules separately, and count scheduled review time once. Review every exception and identify the reason. Split any ordinary session over 90 minutes. Show the median, 10th and 90th percentiles, maximum, and exceptions by part before and after. Check the most difficult units manually.
Generate student plans for 3, 5 and 10 hours per week from actual activity durations. Show session number, prerequisite links, minutes by activity, exact problem IDs, stopping point, next task and remaining time. At 5 hours, a 4 × 65 minute module leaves 40 minutes for review. At 3 hours, schedule two sessions and carry the others forward. Include review at 1, 3, 7 and 30 days in the calendar budget. Recalculate the old two-week minimal route honestly. Preserve all existing subject routes and add paths to stochastic calculus and research.
5. Redistribute Toolkit at item level
On the inspected version, Toolkit alone contains 205 drills and 15 numbered problems. Its material spans basic products through second derivatives. Keep a searchable Toolkit index and a complete ordered workshop view. Distribute the actual teaching and practice as follows. In this section D and P distinguish old drills and problems, so D0.1 and P0.1 are different items.
Original source
Placement and ordering
#m0-product, #m0-colrow, D0.32–42 and D0.43–76
Start with a rectangular product by hand. Teach basis selection, columns, rows, outer products, triple products, diagonal scaling and transposes. Interleave the matching drills from each range. Wait for rank before D0.40, and for centering before the covariance task.
D0.77–106
Work through Gram matrices, data sums, weighted products, recognizing a sum as a product, and mixed proofs. Move any gradient-dependent step such as D0.93 to the corresponding derivative lesson. Preserve all ten original workshop rounds through links.
#m0-algebra, D0.21–31
Introduce scalar transpose, trace, Frobenius and Hadamard identities alongside the first operations they justify. Place the expected quadratic form after expectation and covariance.
#m0-littleo, D0.131–139
Compute exact scalar errors, compare ratios, prove norm bounds and then justify the linear approximation.
#m0-notation, #m0-shapes, D0.1–20
Introduce each symbol when first used. Separate a finite change, a linear map, its action on a perturbation, and a gradient. Delay Hessian and chain computations until taught.
#m0-cheat, #m0-proofs, D0.107–130
Keep the full reference sheet. Pair each row, its proof and drills with the corresponding lesson. For example, use D0.128 before generalizing the determinant derivative, D0.127 with the inverse, and D0.114 after softmax and the chain rule.
#m0-gjh, D0.140–205
Distribute rounds 1–3 across vector gradients, matrix gradients and Jacobians. Move 4 to second derivatives, 5 to backpropagation, 6 to directional and numerical checks. Use 7 as cumulative practice. Reposition individual outliers such as Newton steps after the method.
Reorder all 15 original problems. The lists below specify local sequences. Interleave new preparatory exercises where needed.
Trace and data algebra — P0.2 → P0.3 → P0.12 → P0.13 → P0.9. Define column stacking before P0.3. Before P0.9, compute a row sum, repeat a mean row, and verify that the centered columns sum to zero.
Orthogonal decomposition — P0.15 before P0.11. Split one matrix, predict which pieces are orthogonal, then prove uniqueness and the norm identity.
Remainders — P0.14 before P0.10. First identify an exact quadratic remainder. Then explain why a little-o remainder need not decay by an extra fixed power.
Differentiation — P0.1 → P0.6 → P0.5 → P0.7. Teach gradient extraction and the remainder test before weight decay. Place P0.4 after descent directions and compare first-order decrease with an oversized finite step.
Empirical risk — prepare P0.8(a–c) in the first regression lesson. Schedule the intact problem including (d) after finite second moments. Link both visits to the same saved work.
Set this standard for explanations. In P0.9 use the existing three rows $(0,0),(2,0),(1,3)$. Show how $e_i^\top X=x_i^\top$ implies $\mathbf1^\top X=\sum_i x_i^\top$. Derive $CX=X-\mathbf1\bar x^\top$, prove $C^\top=C=C^2$, and identify its range and kernel. Compute the centered scatter $\operatorname{diag}(2,6)$. Explain why dividing by 3 gives total variance $8/3$ and dividing by 2 gives 4. Reuse the calculation in PCA. Make the existing numerical table available after the student's first attempt.
For the determinant, expand a $2\times2$ case exactly, then use multilinearity in columns to prove $$ \det(I+H)=1+\operatorname{tr}(H)+O(|H|^2) $$ in fixed dimension. Explain why one replaced column contributes a diagonal entry and bound all terms with at least two replacements. For invertible $A$, factor $A+H=A(I+A^{-1}H)$ to derive $D\det(A)[H]=\det(A)\operatorname{tr}(A^{-1}H)$. Treat singular matrices with cofactors. Ask why $H=tI_2$ disproves the exact finite-change equality. Apply the result to a Gaussian log-likelihood.
6. Build measure theory into the main curriculum
Start with finite probability, weighted averages and conditional frequencies. Retrieve the earlier material on limits, Cauchy sequences and completeness. Fill the remaining analysis gaps in countability, suprema, liminf and limsup, series, and pointwise versus uniform convergence. Teach what each tool is for. Then implement the following modules. Each arrow represents the next study session. Split a row further if the work exceeds §4.
Module
Four sessions in order
What a student should be able to do
M1. Events and information
Finite partitions → generated σ-algebras → Borel sets and measurable maps → pushforwards and laws
List the observable events for a sensor that reports only a sign. Construct a quantity it cannot reveal.
M2. Measures and densities
Countable additivity → continuity of measure and null sets → construction of length and extension from intervals → discrete, continuous and mixed laws
For $\tfrac12\delta_0+\tfrac12 U(0,1)$ compute probabilities of sets and the CDF. Explain why the jump rules out a Lebesgue density. Calculate the mean in M3 and find a density relative to the sum of unit point mass at zero and Lebesgue measure on $[0,1]$ in M7.
M3. Lebesgue integration
Indicators → simple approximations from below → nonnegative integrals and monotone convergence → signed integrability and expectation
Construct dyadic approximations to $x^2$ on $[0,1]$. Prove the change-of-law formula first for indicators, then extend it.
M4. Interchanging limits
Fatou's lemma → dominated convergence → concentration of mass and uniform integrability → differentiation under an integral
Prove the two-sided Fatou argument for dominated convergence. Audit a derivative of an expected loss using the actual difference quotients.
M5. Joint laws
Rectangles and product measures → Tonelli → Fubini and failure of absolute integrability → independence, transformations and Jacobians
Evaluate a joint expectation in two orders. Give a signed example where changing order changes the answer.
M6. Modes of convergence
Almost sure and in probability → $L^p$ convergence, Hölder, Minkowski and completeness → weak convergence and tests → implications and failed converses
Construct a counterexample for each missing implication in the diagram. For variables on a common probability space, prove how uniform integrability upgrades convergence in probability to $L^1$. Explain why convergence in law needs no common space.
M7. Changing measure
Absolute continuity and singularity → Radon–Nikodym → likelihood ratios and KL → importance sampling and effective variance
Derive unbiasedness under support and integrability conditions. Construct unbiased weights with infinite variance.
M8. Conditioning
Finite cell averages → defining integral identity and existence in $L^1$ → $L^2$ projection, tower and total variance → conditional laws and Bayes prediction
Prove uniqueness almost surely. Separate conditioning on a σ-algebra from choosing a version at a point of probability zero.
M9. From samples to limits
Markov and Chebyshev → weak and strong laws → characteristic functions and CLT → continuous mapping, Slutsky and delta method
Derive a sampling error and trace exactly which convergence statement each step uses. Link to 30 and 34.
Provide full proofs of the core tools used repeatedly. For major construction or existence theorems taught by citation, give the precise version, dependencies, proof roadmap, a completely proved special case and a reliable source locator. Develop the Hilbert projection theorem before using it in M8. Explain how the signed measure $A\mapsto E[X\mathbf1_A]$ on a sub-σ-algebra yields the conditional expectation by Radon–Nikodym.
Required sequence leading into old 19. On $(0,1)$ with Lebesgue probability, compare $g_n=\mathbf1_{(0,1/n)}$ and $f_n=ng_n$. Both tend to zero pointwise. Compute the respective integrals $1/n$ and $1$, and $\int f_n^2=n$. Prove no common integrable dominator exists for the second family. Identify the missing uniform integrability. Then take $U\sim U(0,1)$ and $X_p=\mathbf1_{{U\ge1-p}}$ for $0<p<1$. Have students predict both derivatives before calculating. For fixed $p$ the sample derivative is zero almost surely, while $dE[X_p]/dp=1$. Show how the moving interval of width $h$ and height $1/h$ explains the discrepancy. Return to Theorem 19.6, P19.6 and P19.8. Contrast this with a valid Gaussian reparameterization and exhibit its dominator.
7. Expand stochastic processes and calculus
Redistribute old 65 through old 71 into the following teaching sequence. Each row is a four-session module plan subject to the workload check. Keep the existing advanced and book-derived problems, including ones whose natural home is in another row.
Module
Four sessions in order
S1. Randomness in time
Random walks and paths → filtrations, adapted and predictable processes → martingales and conditional increments → stopping times, bounded stopping and a failed unbounded argument
S2. Chains and counts
Transition kernels and powers → stationarity, reversibility and periodicity → hitting times and branching processes → exponential waiting times, Poisson counts and compensation
S3. Brownian motion
Scaling a walk and what the CLT alone proves → Gaussian finite-dimensional laws and continuity → covariance, conditioning and bridges → variation and quadratic variation
S4. The stochastic integral
Predictable step sums → orthogonality and Itô isometry → extension by $L^2$ completion → contrasting left, right and symmetric sums
S5. Itô's formula
Taylor expansion and remainder control → scalar time-dependent formula → products, covariations and multivariate Hessians → Stratonovich conversion and chain rule
S6. SDE solutions
Integral formulation and solution concepts → Lipschitz and growth conditions, Picard and Grönwall → geometric Brownian motion → Ornstein–Uhlenbeck (OU) solutions and stationary covariance
S7. Numerical SDEs
Euler–Maruyama by hand → coupling grids using the same Brownian path → strong versus weak error → stability, stationary bias and a Milstein comparison
S8. Dynamics of distributions
Semigroups and generators → test functions and integration by parts → backward equation and Fokker–Planck → Feynman–Kac, boundary conditions and exit times
S9. Changing path laws
Exponential martingales → change of drift with an explicit sufficient condition such as Novikov's → path-law KL in a justified case → time reversal and Brownian bridges
S10. Equilibrium
Reversibility and invariant measures → spectral gap and Poincaré → entropy and log-Sobolev decay → coupling, Wasserstein contraction and mixing diagnostics
S11. Sampling
Oracle cost, metrics and warm starts → unadjusted Langevin and bias → Metropolis correction and MALA → Hamiltonian, underdamped and proximal methods with matched comparisons
S12. Generative models
Forward noising and Gaussian posteriors → conditional denoising and score matching → reverse SDE and probability-flow ODE → flow matching, bridges and error decomposition
S13. Stochastic training
Conditional covariance of minibatches → SGD diffusion approximations and scaling limits → SGLD and invariant-law bias → neural SDEs and gradients through noise
S14. Advanced stochastic analysis
Gaussian integration by parts → cylindrical functionals and Malliavin derivative → Clark–Ocone under stated assumptions → applications and limits of sensitivity estimators
S15. SPDEs
Fourier bases, heat semigroups and noise → stochastic convolution and mild solutions → mode truncation and simulation → regularity, singular equations and why renormalization arises
Give S8 a PDE preparation module if needed. Before S10 and S15 add missing metric, functional analysis and Fourier prerequisites. Prove one finite-mode SPDE calculation fully before discussing infinite-dimensional limits. Separate a rigorous theorem, a formal limit and a simulation at every stage. For state-dependent diffusion, derive or accurately cite the extra divergence term in time reversal. Always declare the time variable and direction.
8. Write lessons and reorder problems to this standard
For every substantive section, identify a question a student could answer incorrectly for an interesting reason. Begin with small numbers or a picture and a prediction. Define the objects and notation with domains, dimensions and conventions. State the precise claim. Explain the decisive idea before the proof. Annotate nontrivial equalities with the property used. Finish with a changed assumption, an application, and a short retrieval question that has a checkable answer. Preserve the existing study notes, memorization aids and proof-status labels.
Use at least one fully worked example per section. For a difficult idea, give both a concrete calculation and a symbolic generalization. The student should learn why this definition was chosen, which step uses each assumption, what fails without it, and how to recognize the technique in a new problem. Avoid unexplained phrases such as “by standard arguments” at the exact point the student needs help.
Reorder every problem set, including cumulative sets, book exercises and Appendix E. For each module, produce the actual ordered ID list and explain the non-obvious moves. The worked mappings below are examples of the required level of detail for all modules. Use the local order recall → calculation → guided derivation → independent proof → failed converse or counterexample → transfer to ML. Select steps appropriate to the session. Cover the full range across the module. Estimate difficulty from actual dependencies, abstraction and proof burden. Retain the stars and recalibrate them. Provide the skill, estimated time, progressive hints, complete solution, reason for the key move, and a check or typical error. Replace “the previous problem” with a stable named link and restate the necessary data. Give the student a chance to answer before revealing the result.
A complete model for S4
Assume a standard Brownian motion $W$ relative to the given filtration, $W_0=0$, $T>0$ and deterministic partitions $\pi$ of $[0,T]$. Organize the following as four 65-minute sessions. Budget 5 minutes for recall, 15 for new ideas, 15 for the demonstration, 25 for independent work, and 5 for feedback. Schedule additional original practice in subsequent sessions if needed.
Which endpoint may we use? Take a two-step tree of independent symmetric increments. Compute the expectation of the left and right sums with the running walk as integrand. Identify precisely which coefficient already knows the next increment. Define the integral for simple predictable processes.
Why is the isometry true? For square-integrable $H_i$ measurable at $t_i$, expand the square of $\sum_i H_i\Delta W_i$. Condition at the later left endpoint to remove each cross term. Compute diagonal terms to obtain $\sum_i E[H_i^2]\Delta t_i$. Use P66.1. Compare to summing independent terms and explain why the products need not be independent.
Why does the choice of approximation disappear? Establish density of predictable step processes in predictable $L^2(dP,dt)$ and use completeness of $L^2(\Omega)$. Prove that two approximations to the same integrand yield the same limit. Check that left-step approximations to $W_t$ converge by integrating $E[(W_t-W_{t_i})^2]=t-t_i$ over each interval. Explain why arbitrary equivalence classes in the integrand space need not admit meaningful point samples at grid times.
Where does the correction come from? Retrieve the S3 computation for $Q_\pi=\sum_i(\Delta W_i)^2$. Since $E[Z^4]=3$ for standard normal $Z$, independence gives $$ E[Q_\pi]=T,\qquad \operatorname{Var}(Q_\pi)=2\sum_i(\Delta t_i)^2\le 2T\lVert\pi\rVert. $$ Here $\lVert\pi\rVert$ is the longest interval. Telescope $W_{t_{i+1}}^2-W_{t_i}^2$ to get $2\sum_i W_{t_i}\Delta W_i=W_T^2-Q_\pi$. Pass to the $L^2$ limit and recover $\int_0^T W_t,dW_t=(W_T^2-T)/2$. Right minus left equals $Q_\pi$. The symmetric average gives $W_T^2/2$. Ask the student to explain why an ordinary chain rule misses $T/2$. State the convergence mode explicitly.
Follow with a reproducible test on nested grids using the same paths. On a uniform grid of $n$ steps the expected squared error of $Q_\pi$ is $2T^2/n$. Compare analytic and simulated values with Monte Carlo uncertainty. Ask students to identify which part of the variance calculation proves the rate they see in the plot.
Three further sequences to implement
Old 65–67. Put P65.1 before P65.5, and Gaussian conditioning before P65.6. Place P65.8 after bounded stopping with a justified limit, and P66.11 after its integrability tools. Schedule P66.2 and P66.3 before P66.9. Follow explicit SDE solutions with P66.4 and P66.5. Use P66.7 in the first numerical lesson. Put P67.1 → P67.2 → P67.3 before the path-law and reverse-drift tasks. Move P67.8 to S14. A proof for a square-root diffusion must address the boundary and the failure of global Lipschitz continuity.
A stable simulation can have the wrong target. For $dX_t=-\lambda X_t,dt+\sigma,dW_t$ with $\lambda,\sigma>0$, derive stationary variance $\sigma^2/(2\lambda)$. For the Euler recursion derive $\sigma^2/(2\lambda-\lambda^2h)$ when $0<h<2/\lambda$. Explain the difference between finite-horizon path accuracy and long-run sampling bias. Use P71.5 with the convention $dX_t=-X_t,dt/4+\sqrt2,dW_t$. At $h=0.4$ the contraction factor is $0.9$ and stationary variance is $80/19$, versus target $4$. Compare exact transition, Euler and adjusted sampling.
One binary signal across the course. Start with equally likely $X=\pm1$, independent standard normal $Z$, and $Y=\alpha X+\sigma Z$ with $\sigma>0$. Prove the squared-loss projection identity in M8. Use Bayes' rule to derive $m(y)=E[X\mid Y=y]=\tanh(\alpha y/\sigma^2)$. In P29.7 specialize to $\alpha=1$ and check the variance $1-m(y)^2$. In P55.4 derive the noise predictor and score $(\alpha m(y)-y)/\sigma^2$ by differentiating the mixture density. Use P71.1–3 to introduce time-dependent parameters and compare with the original two-point example. Only then assign P55.5 in its own noise-scale convention. Compare reverse SDE paths with deterministic flow trajectories and explain how different paths can have identical one-time marginals. For a numerical test stop at positive noise. Distinguish the atomic data law at zero noise from its smoothed density.
9. Replace passive research reading with mathematical work
Preserve all content in 72–90. Begin with 72 on reading assumptions, rates and evidence. Give every research lesson a precise question, the baseline result, the difficulty left unresolved, the new contribution, a tractable special case, the key proof step, limitations and a next question. Include at least one fully worked derivation and a solved set per module covering calculation, proof, a broken assumption, and an extension. A genuine open problem must be separately marked. Supply a solved restricted version and a criterion for meaningful progress.
Use a default order that begins with familiar undergraduate computations and builds to stronger prerequisites. Revisit each topic from the relevant core module once its prerequisites are met.
Old material
Research teaching sequence and minimum assignment
84–85
Study quadratic step sizes and stability before performance estimation and nonlinear training. Derive a recurrence and show where the quadratic explanation stops.
81–83, 89
Use a stopped betting process to study e-values. Separate marginal and conditional coverage, calibration, prediction-powered inference and Bayesian uncertainty. Split 82 into two lessons with different estimands. Compare a guarantee with an example violating a hypothesis.
79–80
Compute one attention head, then study in-context linear regression and language generation. State the data-generating model and quantifiers behind each guarantee or impossibility result.
73 → 75 → 74 → 76
Start with finite-sample ridge risk, then proportional limits, feature learning, computational gaps and scaling. Derive a small example of a low-degree statistic and explain what conclusions the method supports. Name every parameter tending to infinity.
77–78
Separate learning a score from using it to sample. Compare error sources in Gaussian diffusion. For sampling and isoperimetry, define the exact constant and convention, calculate a one-dimensional example, then check the current literature before stating the status of KLS or any claimed improvement.
86–88
Show singularity in a model depending on a product of parameters. For proof verification, separate the mathematical claim from the formal statement and inspect proof dependencies. Expand all six short topics from 88 into lessons with prerequisites, papers and exercises. Cover robust estimation, privacy and replicability, causal identification, data integration, quantum learning, and optimal query design. Allow multiple modules.
90
Have students reproduce a simplified result, identify a condition they cannot remove, compare two papers under aligned conventions, and design a falsifiable follow-up. Include an exemplar submission and grading rubric.
Research standard. For each substantive topic, pair a foundational source with recent primary work. Search the 24 months preceding the actual revision date and check the newest available proceedings, journal versions, preprint revisions, errata, and follow-up work. If recent evidence is thin, say so and retain the strongest older reference. Record title, authors, venue or preprint status, year, version, stable link, exact theorem, equation or page, and date checked. Read beyond abstracts. Keep abstract-only and title-only leads labeled and separate from verified claims. Compare assumptions, metrics, constants, asymptotic regime, and sample or compute budget. Distinguish proofs, empirical findings, heuristics, conjectures, and your own proposed extensions. Never infer the status of a research question from paper counts or a single abstract.
Implement these paper-based exercises. They are starting points for further reading. Verify each cited version. Label the elementary exercises as course derivations and show exactly how far they go toward the full results.
Braun et al., ICML 2026 — §3.1 on conditional coverage diagnostics. Fix a prediction rule $C$ and take a fresh pair $(X,Y)$. Set $Z=\mathbf1_{{Y\in C(X)}}$, $p(X)=E[Z\mid X]$ and $R(h)=E[(Z-h(X))^2]$. Derive $R(0.9)-R(p)=E[(p(X)-0.9)^2]$ by orthogonality. Two equal groups with coverage $0.8$ and $1$ give marginal coverage $0.9$ and gap $0.01$. Prove why replacing $p$ with a fitted predictor yields a population lower bound on the gap. Explain why failure to detect a gap cannot certify conditional validity.
Hilton-Jones, Norman and Zhu, ICML 2026 — bring back the centering matrix from P0.9. For $p=\operatorname{softmax}(\beta z)$, prove $C\log p=\beta Cz$. Add a common shift to every logit, then duplicate every token. Compare the maximum probability with $|C\log p|_2/\sqrt n$, using the new dimension after duplication. Identify which further distributional assumptions enter the paper's long-context analysis.
Pierret and Galerne, ICML 2025 — Propositions 1, 3 and 4 in version 2. For $dX_t=-X_t,dt+\sqrt2,dW_t$ and independent $X_0\sim N(0,4)$, derive $v(t)=1+3e^{-2t}$ and score $-x/v(t)$. Show the exact reverse probability-flow map at reverse time $s$ multiplies by $\sqrt{v(T-s)/v(T)}$. For initialization from $N(0,1)$ in place of the exact noisy law, derive the final Wasserstein-2 error $\lvert 2/\sqrt{v(T)}-2\rvert$. Explain why smaller solver steps cannot fix this error.
Huang et al., ICML 2025 — Proposition 3.1. Subtract the continuity equations for smooth densities $p,q$ with common initial data and velocities $u,v$. Derive $\partial_t(p-q)+\nabla\cdot((p-q)v)=-\nabla\cdot(p(u-v))$. On the circle take uniform $p$, $u=0$ and $v_n(x)=\sin(nx)/n$. Compare the suprema of the velocity error and its derivative. State what this shows about the forcing term and what further work is needed to bound distributional error.
Zhang et al., COLT 2025 — for $f(x)=\lambda x^2/2$ with $0<\lambda\le1$, derive $x_T=x_0\prod_{k<T}(1-\alpha_k\lambda)$. Compare step orders $(3,1)$ and $(1,3)$ at $\lambda=1$. They finish at the same point but differ after one step. Use this to explain why a guarantee for every stopping horizon requires control of prefixes. Then state the actual convex theorem and identify what this scalar calculation leaves unproved.
10. Validate the implementation before handing it back
Preservation. Diff the before/after inventories. Require zero lost original items, subparts, proofs, examples, solutions, figures or source links. Compare normalized text and mathematics per original unit across all destinations. Review every reduction or changed claim. Demonstrate the lookup for P0.9, D0.128, P19.8, P55.5 and P67.8.
Order and rigor. Check all prerequisite edges and study routes. Require zero unresolved forward dependencies in assigned work. Verify displayed identities, domain restrictions, conventions, grading keys and solution steps. Recompute numerical checks independently. Record seeds, discretizations, sample sizes, expected outputs and tolerances for simulations.
Experience. Generate navigation, search, counts, references, previous/next controls, study routes and the workbook from the revised order. Test deep links after all lazy-loaded content renders. Preserve solved marks, completion history, highlights and handwritten or typed memos through a versioned, repeatable migration. Keep old notes recoverable if automatic placement is ambiguous. Never mark new work finished solely because its old parent was complete. Test with sample saved data and a clean browser on mobile and desktop. Check math rendering, long equations, keyboard access, solution toggles and resume.
Report. Return the working course changes, the old-to-new map, updated study calendar, before/after workload table, list of mathematical corrections, verified bibliography, and actual build and test results. Walk through the first two weeks at five hours per week and one later week of Itô calculus with real exercise IDs. Show how a student progresses from finite averaging to one research paper. Name any unverified claim or unfinished unit.
Work in complete, testable batches. Start with the inventory, one redistributed Toolkit sequence, M4 with P19.8, S4, and one paper lesson to calibrate depth. Carry that standard through the whole course. Maintain a checklist of every original and planned unit as you go. If an execution limit interrupts work, preserve the completed changes and record the exact next unit, outstanding checks and dependencies. Do not declare completion while sections contain placeholders or only proposed outlines.