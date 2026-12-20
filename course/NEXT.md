# State of the revision and the exact next unit

Branch `course-revision`, built on `main` at `c41a604`. Nothing here is published. Update this file at the end of
every batch.

## Done and tested

| Unit | Where | Checks passed |
|---|---|---|
| Inventory of the course | `course/inventory.json` (7580 units, counts agree with the site: 2817 drills, 837 numbered problems, 134 book problems, 203 workbook exercises, Toolkit 205 drills and 15 problems) | counts |
| Destination map and lookup | `course/map.json`, `course/where-did-it-go.md` | every unit has one destination |
| Audit before the revision | `course/reports/audit.md` | generated |
| Prerequisite graph | `course/prereq-graph.json` (references, split into statement and solution, classified as earlier, later, same module) | generated |
| Module T2, Trace and data algebra (group 01) | `course/lessons/tk-trace.src.html`, 35 original units moved from the Toolkit, 4 new problems, 1 new definition, 1 new proposition with proof | build, preservation, formulas, browser test |
| Module S4, The stochastic integral (group 09) | `course/lessons/sc-integral.src.html`, 30 original units moved from old Module 66, 7 new problems, 5 new results with proofs, 1 recorded simulation | build, preservation, formulas, browser test, simulation |
| Module M4, Interchanging limits (group 05) | `course/lessons/mp-limits.src.html`, Theorem 19.6 with its proof and Problem 19.8 moved from old Module 19, 8 new problems, 6 new results with proofs | build, preservation, formulas, browser test |
| Module R1, research lesson on anytime step sizes (group 10, for old Module 84) | `course/lessons/rs-anytime.src.html`, one cited theorem with its source record, 4 solved problems labeled as course derivations, 1 open question marked as such | build, formulas, browser test |
| Verified bibliography | `course/bibliography.md` (6 entries, each with how far it was read) | written |
| Move machinery | `tools/course.py`: moves by id, split of a unit, folded table, link left in the old place, legacy anchors, search entries, highlight migration version 1 | browser test with saved data |

## Exact next units, in order

1. **T1, Matrix products by hand** (`#m0-product`, `#m0-colrow`, Drills 0.32 to 0.76). T2 depends on it.
2. The rest of group 01 (diagnostic and proof skills, rank, inner products, projections, real sequences, completeness,
   compactness), then the groups in the order of the brief. M1 to M3 before any further use of M4. S1 to S3 before any
   further use of S4. Old Module 84 is rebuilt around R1 when group 10 is reached.

## Open dependencies of the finished modules

- T2 needs T1 (matrix products, the vectors `e_i`). T2 refers forward, as previews only, to the derivative modules,
  to expectation (second part of Example 0.8, Drill 0.29, both still in the old Toolkit) and to PCA (`lsp-ex-pca`).
  When Module 1 is rebuilt, its PCA example must reuse the scatter matrix diag(2,6) of Problem 0.9.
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
- The time estimates are computed from length and type. They are editorial, not measured.
- The prerequisite graph is built from links. It does not yet see a dependency that is not linked. The item-level
  review (statement and solution of every exercise) is done only for T2 and S4.
- Skills taught are so far the titles of the items. Item-level skill tags exist only for the new problems.
- Study plans for 3, 5 and 10 hours a week, the before and after workload table, the bibliography and the
  list of mathematical corrections do not exist yet. No mathematical error has been corrected so far.
- The rebuilt modules are listed in a provisional part at the end of the contents. Final order and numbering
  are generated when all groups are rebuilt. Moved items keep their old labels until then.
- Module-level completion is not migrated. A reader who finished old Module 0 does not get T2 marked finished.

## Decisions for the owner

- **Notation.** The brief writes W for Brownian motion. All original items of old Modules 65 to 71 write B. New
  text uses W and each module says so. A scripted rename of the originals to W is possible, with a change record.
- **The pilot.** Start here and Module 4 were rewritten on 2026-12-21 under the earlier standard and are live.
  They are the baseline of the inventory. The versions before the pilot are in commit `62eb037`.

## Known issues in the original, not yet fixed

- Thirteen ids are used twice inside chapters of old Part X.
- `ov.json` says Part XIII has sixteen topics in Modules 72 to 89. The contents list Modules 72 to 90.
- 107 references inside exercises point to a later module (15 in statements, 92 in hints or solutions).
  They are listed by `tools/audit.py` and must be resolved when their units are placed.
