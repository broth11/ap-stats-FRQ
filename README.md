# AP Statistics FRQ Practice

A practice site for the free-response questions written for the exam effective Fall 2026 (four questions, scored one point at a time), built in the same style as the IB MAI HL past-papers page.

## What students can do

- **Mock FRQ set:** pick the question types (Q1 to Q4) and get one question of each, in exam order. Q3 is always Inference.
- **Browse:** list every question of the chosen types and start anywhere.
- **Topics learned:** tick the CED topics (1.1 to 5.5) the class has covered. Questions that need an unticked topic are left out.
- **Practise:** the question stem on the left; in the middle, each part (A, B, C...) with its own Bluebook-style response box (toolbar with bold, italic, underline, special characters, cut/copy/paste, undo/redo, superscript, subscript, indent; autosaved on this device); on the right, after "Show scoring guidelines", that part's official scoring. A part's prompt and response stay pinned until its scoring has scrolled past, then the next part slides up. Students tick "Mark as earned" on each point.

## Files

- `index.html`: the whole site. No build step.
- `data.js`: the 30 questions (text with LaTeX, tables, figure paths, scoring guidelines, type, CED topic tags), the 55 CED topics and the 4 question types.
- `img/bank/`: cropped diagrams (dotplots, boxplots, scatterplots, bar graphs, calculator work) from the source PDF.
- `katex.js`, `katex.css`, `auto-render.js`: KaTeX for the maths.
- `_tools/`: the scripts that turned the College Board scoring-guide PDF into `data.js` (not served by GitHub Pages).
- `_archive/past-frqs-2022-2026/`: the earlier version of this site, built from the released 2022 to 2026 exams. Kept in the repo, not served (folders starting with an underscore are skipped by GitHub Pages; do not add a `.nojekyll` file).

## Notes for editing

- Question type and CED topic tags are in `META` in `_tools/bank-pipeline/finalize_b.py` and were assigned by hand from each question's content. To change them, edit there and rebuild, or edit `data.js` directly (`type`, `topics`).
- Text was extracted from the PDF and typeset with LaTeX. A few passages were corrected by hand where the source PDF had lost dollar signs or split a formula across pages (see `finalize.py`).
- Student scores, ticked topics and settings are saved in the browser (localStorage) only.
