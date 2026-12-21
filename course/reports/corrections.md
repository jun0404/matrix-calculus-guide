# Corrections to original items

Each entry names the original item, what was wrong, the replacement, and where the correction is visible. Original
text is never deleted: a correction is an inserted note (an `insert` edit in `course/modules.json`), so the
preservation check still finds every original word and formula.

| Item | What was wrong | Replacement | Where |
|---|---|---|---|
| Drill 40.7 (Orthogonal residuals), `ls-ols-dr7` | The statement says "for the fit of the first drill". The first drill of the section is Drill 40.1, a line through the origin fitted to x = (1,2,3), y = (1,2,4). The hint (fitted values 7/6 + 1.5x) and the solution (residuals -1/6, 1/3, -1/6) belong to Drill 40.3, the line with intercept fitted to x = (0,1,2), y = (1,3,4). | An inserted note says that "the first drill" means Drill 40.3 and restates its data. Recomputed in `tools/numcheck/l2.py`. | Module L2, Session 1 |
| Drill 40.8 (A ridge estimate), `ls-ridge-dr1` | Not a mistake, a dependency: "for the same data" pointed to the drills of another section, which no longer sit next to it. | An inserted note names Drill 40.1 and restates its data. | Module L2, Session 4 |

The mistakes found and corrected in the pilot (Start here and Module 4, already on `main`) and in Modules M4, S4 and
R1 are recorded in their own change records, listed in `course/NEXT.md`.
