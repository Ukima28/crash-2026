// Check that every docx line of the room-setup data is understood by the schematic model
// and appears in the rendered card. Run: node tests/check_setup_render.js [index.html]
"use strict";
const fs = require("fs");
const src = fs.readFileSync(process.argv[2] || "index.html", "utf8");
const cut = (a, b) => {
  const i = src.indexOf(a), j = src.indexOf(b, i);
  if (i < 0 || j < 0) throw new Error("marker not found: " + a + " / " + b);
  return src.slice(i, j);
};
const code =
  cut("const HALL=", "/* ---------- команда") +
  cut("const SU=[", "/* ---------- derived") +
  cut("const esc=", "\n") + "\n" +
  cut("const HC=", "\n") + "\n" +
  cut("/* ---------- розстановка: docx lines", "const SDEF=") +
  "return {SROWS,suLines,suModel,suCard};";
const { SROWS, suLines, suModel, suCard } = new Function(code)();

const norm = s => s.toLowerCase().replace(/^[-–—\s]+/, "").replace(/\s+/g, " ").trim();
const errors = [];
let cells = 0, lines = 0;
for (const r of SROWS) {
  if (typeof r.body === "string") continue;
  for (const h of "KOYD") {
    const raw = r.body[h] || [];
    const html = suCard(h, raw, 1).toLowerCase();
    if (!raw.length) {
      if (!html.includes("нічого не вказано")) errors.push(`${r.d} ${r.t} ${h}: empty cell not marked`);
      continue;
    }
    cells++; lines += raw.length;
    const m = suModel(suLines(raw).items);
    if (m.unknown.length) errors.push(`${r.d} ${r.t} ${h}: not understood by the schematic: ${m.unknown.join("; ")}`);
    // every docx line must be visible on the card (continuation lines are joined to the previous item)
    for (const l of raw) if (!html.includes(norm(l))) errors.push(`${r.d} ${r.t} ${h}: line missing on card: ${l}`);
  }
}
if (errors.length) { console.log("FAIL\n" + errors.join("\n")); process.exit(1); }
console.log(`OK: ${cells} filled cells, ${lines} docx lines, all understood and shown`);
