# Revision standard: a guide anyone can follow

This file records how the guide is being rewritten, so that every chapter is revised to the same standard, in any
session and by anyone. Progress, chapter by chapter, is in [revision-progress.md](revision-progress.md).

## Goal

A reader works from the first page to the last without getting stuck. The guide should teach, not only record.

## The reader

Same prerequisites as before: a first university course in linear algebra, in calculus of several variables, and in
basic probability. Nothing beyond that may be assumed without a reminder. A later module may rely on an earlier one,
but it restates the fact it uses and links to it.

## Approaches that were considered

1. **Annotate.** Keep all text and add overview boxes. Cheap, but the gaps inside proofs and solutions stay.
2. **Rewrite the teaching, keep the mathematics fixed.** Statements, numbering, ids and problems stay. Everything
   around them is rewritten. Chosen: it removes the gaps and cannot change what the guide claims.
3. **Rewrite from scratch.** Freest, but it would break links, reader progress and the checked numbering, and it
   would put every theorem statement at risk.

## The seven rules

Every section of every chapter is brought to these rules.

1. **Open with the question.** The first paragraph says in plain words what the section is for and why it is needed.
   A module opens with a box "What you need from ..." that restates each earlier fact it uses, with a link.
2. **Numbers before symbols.** Each idea is shown on a small example with numbers before the general statement.
3. **Define every symbol where the section first uses it,** even when an earlier module defined it. A short
   reminder in the sentence is enough.
4. **Say what each result means.** Before a theorem: a paragraph "In plain words". After its proof: "How to use it"
   or "Why it matters".
5. **Proofs and worked examples go one step at a time.** Use a numbered list. Each step has a bold name and the
   reason it is allowed.
6. **Every drill and problem has a hint and a full solution.** The hint names the method and the first step. The
   solution shows every step and ends with a check or a reading of the result where one exists.
7. **Close each section with a recap and a self-check.** A box "Recap" with three to five points, then two or three
   quick questions with folded answers, placed before "Calculation practice".

Write short sentences. Prefer the plain word. Do not pad: a sentence that teaches nothing is cut.

## What must not change

These are checked by `tools/check.py`, which compares a revised chapter with the version in git.

- The list of sections of a chapter: block ids and titles (the contents drawer and the search index use them).
- Every existing `id`. Reader progress, solved marks, memo notes and all cross references are keyed to ids.
- The numbering and titles of definitions, theorems, examples, drills and problems.
- The text of every theorem box and every definition box, character for character.
- The statement of every drill and problem (the text before its first hint or solution).
- A proof box must directly follow its theorem box, and its label must stay the same. The page reads the label to
  show the tag "Full proof", "Sketch or partial proof" or "Cited".
- The structure of study notes: `<p><strong>Memorize.</strong></p>` followed by a `<ul>` (the list is styled).

Things that will be lost and are accepted: a reader's highlight on a passage that is rewritten shows as "lost",
because highlights are attached to the exact wording.

## House style

- No semicolons, no en dashes, no em dashes in prose.
- Inside formulas write `\lt` and `\gt`, never a bare `<` or `>`.
- New ids start with the chapter id and a hyphen, for example `m1-why-recap`. The page finds the chapter of an
  unknown anchor by this prefix.
- Use only the existing building blocks, so the page design stays as it is:
  `box note` (openers and recaps), `box rmk`, `box warn`, `box ex`, `box study`, `box take`, `qc` with
  `details.ans` (quick checks and self-checks), `details.hint`, `details.sol`, `tablewrap`, `h4`.

## How to revise a chapter

```
python3 tools/chsrc.py dump m2            # ch/m2.json -> src/m2.src.html  (editable text)
# edit src/m2.src.html
python3 tools/chsrc.py build m2           # src/m2.src.html -> ch/m2.json
python3 tools/check.py m2                 # frozen statements, ids, numbering, links, HTML, house style
node tools/katex-check.js m2              # every formula must render (npm install katex@0.19.1 once)
```

In the editable text, `⟦ ... ⟧` is an inline formula and `⟪ ... ⟫` is a displayed one. Punctuation typed right
after the closing bracket is glued to the formula. `python3 tools/chsrc.py roundtrip` proves that the conversion
reproduces every chapter file byte for byte.

Before a chapter is published:

1. Recompute every number in every example, hint and solution that was written or changed.
2. Run the two checks above. Both must report zero problems.
3. Open the chapter in a browser at desktop and phone width with every hint and solution unfolded.
4. Update [revision-progress.md](revision-progress.md).

`src/` is a scratch folder and is not committed. `tools/` and `docs/` are not deployed (see `.vercelignore`).

## Order of work

Front to back: Start here, then Parts I to XIII, then the epilogue and the appendices. Later parts build on earlier
ones, and the reminders in a later module can only point at earlier text that has already been revised.

Pilot (done): Start here and Module 4.

## Known issues found on the way, not yet fixed

- Thirteen ids are used twice inside chapters of Part X (`et-bayes`, `et-crit`, `et-flow`, `et-gauss`, `et-ntk`,
  `et-rep`), for example `et-crit-perp`. Fix when those chapters are revised.
- `ov.json` says Part XIII has sixteen topics in Modules 72 to 89. The contents list Modules 72 to 90, and Start here
  says seventeen topics.
- Several drills in the first section of a module use a rule that is proved in a later section of the same module
  (Module 4, Drills 4.1 to 4.7). The revision adds the needed preview to the section text and to the hints.
