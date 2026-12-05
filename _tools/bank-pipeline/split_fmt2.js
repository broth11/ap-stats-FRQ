// Post-step for data.js: the five "format 2" questions (q09, q10, q25, q26, q27) arrive from the PDF with every
// part prompt buried in the stem. This moves each part's prompt into parts[i].prompt (and any context paragraph
// that sits between two parts into parts[i].lead) so the practise page can show a part with its own response box.
// Run from the repo root:  node _tools/bank-pipeline/split_fmt2.js
// Safe to run twice: a question whose parts already have prompts is skipped.
const fs = require("fs");
global.window = {};
require("../../data.js");
const D = window.APBANK;

// joinAt = stem blocks that continue the previous block's sentence (a line the PDF broke in two)
// start = index of the first stem block that belongs to the parts; leadAt = stem blocks that are context for the next lettered part
const CFG = {
  q09: {start: 4, joinAt: [10]}, q10: {start: 4, joinAt: [10]}, q25: {start: 2}, q26: {start: 3},
  q27: {start: 2, leadAt: [4, 5, 9]},
};
const LETTER = /^([A-F]\.|[a-f]\))\s*/;

for (const [id, cfg] of Object.entries(CFG)) {
  const q = D.questions.find(x => x.id === id);
  if (q.parts.some(p => p.prompt && p.prompt.length)) { console.log(id, "already split"); continue; }
  const byLabel = new Map(q.parts.map(p => [p.label, p]));
  const rest = q.stem.slice(cfg.start), keep = q.stem.slice(0, cfg.start);
  let cur = null, pendingLead = [];
  rest.forEach((b, k) => {
    const idx = cfg.start + k;
    if (cfg.leadAt && cfg.leadAt.includes(idx)) { pendingLead.push(b); return; }
    if (cfg.joinAt && cfg.joinAt.includes(idx)) { const last = cur.prompt[cur.prompt.length - 1]; last.h += " " + b.h; return; }
    let blocks = [b];
    if (b.t === "p") {
      const m = b.h.match(LETTER);
      if (m) {
        const label = m[1][0].toUpperCase();
        cur = byLabel.get(label);
        if (!cur) throw new Error(id + ": no part " + label);
        cur.prompt = []; cur.lead = pendingLead; pendingLead = [];
        b = {...b, h: b.h.slice(m[0].length)};
      }
      // some sources fused two lines with <br>
      blocks = b.h.split(/<br\s*\/?>/).map(h => h.trim()).filter(Boolean).map(h => ({...b, h}));
    }
    if (!cur) throw new Error(id + ": block before first part at " + idx);
    cur.prompt.push(...blocks);
  });
  for (const p of q.parts) {
    if (!p.prompt || !p.prompt.length) throw new Error(id + ": part " + p.label + " has no prompt");
    if (p.lead && !p.lead.length) delete p.lead;
  }
  q.stem = keep; q.fmt = 1;
  console.log(id, "split into", q.parts.map(p => p.label + ":" + p.prompt.length + (p.lead ? "+lead" : "")).join(" "));
}
fs.writeFileSync(__dirname + "/../../data.js", "window.APBANK=" + JSON.stringify(D) + ";");
