// Check the inventory totals shown on the "Розстановка" tab against numbers counted by hand
// from the room-setup docx. Run: node tests/check_inventory.js [index.html]
"use strict";
const fs = require("fs");
const src = fs.readFileSync(process.argv[2] || "index.html", "utf8");
const cut = (a, b) => {
  const i = src.indexOf(a), j = src.indexOf(b, i);
  if (i < 0 || j < 0) throw new Error("marker not found: " + a + " / " + b);
  return src.slice(i, j);
};
const { SROWS, suInv } = new Function(
  cut("const HALL=", "/* ---------- команда") +
  cut("const SU=[", "/* ---------- derived") +
  cut("const esc=", "\n") + "\n" + cut("const HC=", "\n") + "\n" +
  cut("/* ---------- розстановка: docx lines", "const SDEF=") +
  "return {SROWS,suInv};"
)();

const H = ["K", "O", "Y", "D"];
// item: [Київ, Одеса, Ялта, Донецьк] maximum per hall for the day
const EXPECT = {
  1: { scr: [0, 1, 1, 0], tri: [1, 0, 0, 0], tbl: [1, 0, 0, 0], spk: [0, 0, 1, 0], cou: [8, 1, 1, 2], cch: [8, 1, 2, 2], us: [8, 1, 1, 2], man: [0, 0, 1, 0], svc: [8, 1, 4, 2] },
  2: { scr: [0, 1, 1, 1], tri: [1, 0, 0, 0], tbl: [1, 0, 0, 0], spk: [0, 1, 1, 1], cou: [0, 1, 2, 2], cch: [0, 1, 2, 2], us: [0, 1, 2, 2], man: [0, 0, 0, 0], svc: [2, 4, 4, 4] },
  3: { scr: [0, 1, 1, 1], tri: [1, 0, 0, 0], tbl: [1, 0, 0, 0], spk: [0, 1, 0, 0], cou: [0, 1, 1, 2], cch: [0, 1, 2, 2], us: [0, 1, 1, 1], man: [0, 0, 0, 0], svc: [2, 4, 2, 2] },
};
// simultaneous peak across all four halls: [count, day, time]
const PEAK = { us: [9, 1, "14:00"], cou: [9, 1, "14:00"] };
const errors = [];
for (const d of [1, 2, 3]) {
  const { per } = suInv(SROWS.filter(r => r.d === d), H);
  for (const [k, want] of Object.entries(EXPECT[d])) {
    const got = H.map(h => per[h][k] || 0);
    if (got.join() !== want.join()) errors.push(`day ${d} ${k}: expected ${want}, got ${got}`);
  }
}
const all = suInv(SROWS, H);
for (const [k, [n, d, t]] of Object.entries(PEAK)) {
  const p = all.peak[k];
  if (!p || p[0] !== n || p[1].d !== d || p[1].t !== t) errors.push(`peak ${k}: expected ${n} on day ${d} ${t}, got ${p && [p[0], p[1].d, p[1].t]}`);
}
const school = H.map(h => all.per[h].us);
if (school.join() !== "8,1,2,2") errors.push(`school us per hall: ${school}`);
if (errors.length) { console.log("FAIL\n" + errors.join("\n")); process.exit(1); }
console.log("OK: inventory per day and hall matches the hand count");
