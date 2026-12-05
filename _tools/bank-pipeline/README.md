# Bank pipeline

Turns the College Board "FRQ (ALL)" scoring-guide PDF into `data.js`. Needs Python with `pymupdf`, `wordninja` and `pillow` (`pip install pymupdf wordninja pillow`).

1. `python assemble.py bank.pdf out` : parses each page (text, LaTeX maths, tables, figure crops) into `out/questions_raw.json`.
2. `python finalize.py` : applies the manual fixes and tags, writes `out/questions_final.json` and copies figures to `~/ap-stats-FRQ/img/bank/`.
3. `python build_data.py` : writes `~/ap-stats-FRQ/data.js`.

`verify.py` and `gallery2.py` are checks (compare text with the PDF; side-by-side maths gallery). Paths assume the scripts sit in a `work/` folder next to `bank/bank.pdf`.
The PDF itself is not stored here.

## After regenerating data.js

Run `node _tools/bank-pipeline/split_fmt2.js` from the repo root. Five questions (q09, q10, q25, q26, q27) come out of the PDF with the part prompts inside the stem; this moves each prompt into its part so the practise page can show a response box under it.
