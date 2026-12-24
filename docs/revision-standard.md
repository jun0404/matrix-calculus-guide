# Revision standard

The standard for the revision is the owner's brief: [course-revision-brief.md](course-revision-brief.md). It replaces
the seven rules that were written for the pilot of 2026-12-21 (Start here and Module 4), which remain live on the
site as published and will be reworked when their groups are rebuilt.

What changed with the brief:

- **Reader.** A mathematics undergraduate with single-variable calculus and elementary matrix arithmetic. Missing
  multivariable calculus, analysis, probability and numerical methods are taught before they are used.
- **Preservation.** Every original item keeps its full content. Items are moved, never summarized. A moved item
  keeps its id, so its old address, its solved mark and its memo page keep working.
- **Structure.** A section is one study session of 60 to 75 minutes. A module is four sessions.
- **Publication.** Left to the owner. Work happens on the branch `course-revision`. The owner approved the first merge on 2026-12-24 (pull request 27).

House style of the site, unchanged: no semicolons, en dashes or em dashes in prose. `\lt` and `\gt` inside formulas.
New ids start with the id of their module.

## Every module starts from definitions

A module opens with its objects: definitions first, then the lemmas and propositions that follow from them, each with a full proof, then one
example or check with an answer. A definition uses only words defined earlier in the study order. Items of an opening are numbered N.0.k, so
the older numbers never move. Openings and new modules are written in the compact form of `tools/fnd.py` (`course/openings`, `course/core`).
The study order is `course/order.json`.

Added proofs are in `course/proofs/<module>.txt`, one block `:for <statement id> | label` each. A label that starts with `part:` marks a
partial proof, and the badge on the site says so. A false statement, or a pointer that is out of date, is
corrected in `course/fixes/<module>.txt` with the old and the new text. False statements are recorded in `course/reports/corrections.md`. Drills for a module of `course/core` are in `course/core/<id>.drills`. The overview boxes
(`ov.json`) are corrected in `course/intros/overviews.json`.

## Times, questions and calendars

`tools/sessions.py` divides every module into sessions of 60 to 75 minutes and writes the box "Study plan". A practice problem stands after the last
section that it needs. A placement that a person has decided is in `course/plan-fixes.json`. Opening questions are in `course/questions/*.txt`
(`# chapter`, `=== section id`, the question, `:a` the answer, `:c` a Python expression that must be true). New sections of an existing module are in
`course/extra/<any name>.txt` (first line `# <chapter id> <number>`, then `before:`, `problems:`, `drills:`, `items:` as described in `tools/fnd.py`).
`tools/studycal.py` turns the sessions into Appendix G and `cal.json`. The rule that fills the weeks is written a second time in `tools/cal.js`.

## Graduate units

A graduate unit starts with the box `:unit` (question, target, needs, counterexample, use, readiness, first exercise) and the table of symbols
`:gloss`. Its central proofs have numbered steps (`%step`), reasons (`%why`), one or two decisive steps to reconstruct (`%gap`), and a list of
the assumptions (`:hyps`) that says for each one whether a counterexample shows that it is needed, whether a weaker one is enough, or whether
this is open. It ends with an assessment that has a marking guide (`:rubric`) and a common wrong proof (`:wrong`). A paper view (`:paper`) ends
with a line "Checked" that says on which date which part of the source was read. Never quote a theorem number that was not seen.
Semester plans: `course/semesters.json`. The build stops if a weekly theorem is not read by that week or a week leaves the range of hours.

## How the revised course is built

```
python3 tools/inventory.py --ref c41a604  # course/inventory.json: every original unit, with fingerprints
python3 tools/course.py build             # builds course/lessons/*.src.html, moves units, registers modules
python3 tools/preserve.py                 # every original unit must still be present (0 lost)
python3 tools/labels.py                   # every printed label matches its target
python3 tools/numcheck/openings.py        # numerical tests of the new statements
python3 tools/numcheck/proofs.py          # the added proofs. Also drills_m.py, research_openings.py, research_proofs.py, residual.py
python3 tools/workload.py                 # estimated study times
python3 tools/workload.py --parts         # before and after by part, input of Appendix G. Build again afterwards
python3 tools/numcheck/calendar.py        # every exercise in one session, budgets, planner against tables. Also stoch.py, questions.py, research_sets.py, m4s4.py
python3 tools/audit.py                    # course/map.json, where-did-it-go.md, reports/audit.md
node tools/katex-check.js                 # every formula must render
KATEX_JS=.../katex.min.js python3 tools/render_test.py   # every chapter at two widths
KATEX_JS=.../katex.min.js python3 tools/site_test.py     # browser test: rendering, old addresses, saved data
KATEX_JS=.../katex.min.js python3 tools/graduate_test.py # the four reader tasks, keyboard and touch, widths, themes, contrast
python3 tools/sim/s4_quadratic_variation.py              # recorded simulation of Module S4
```

A lesson is written in `course/lessons/<id>.src.html` in the editable form of `tools/chsrc.py`. It pulls original
units from the baseline with `{{UNIT:<unit id>}}`, so moved material is copied by the machine and never retyped.
The current state, the exact next unit and the open checks are in [`course/NEXT.md`](../course/NEXT.md).
