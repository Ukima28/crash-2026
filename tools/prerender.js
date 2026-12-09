// Re-generate the static (no-JavaScript) markup inside index.html from the page's own script,
// so file previewers that do not run scripts still show the full program, room setup and phones.
// Run: node tools/prerender.js [index.html]   (the live "now"/"past" highlight is set by the browser only, never baked in)
"use strict";
const fs = require("fs");
const file = process.argv[2] || "index.html";
let html = fs.readFileSync(file, "utf8");

const m = html.match(/<script>\n([\s\S]*?)<\/script>/);
if (!m) throw new Error("inline <script> not found");

// minimal DOM stub: records innerHTML written to elements by id
const els = {};
const el = id => (els[id] ||= {
  id, innerHTML: "", textContent: "", hidden: false, value: "", dataset: {}, style: { setProperty() {} },
  classList: { add() {}, toggle() {}, contains: () => false, remove() {} },
  setAttribute() {}, removeAttribute() {}, addEventListener() {}, scrollIntoView() {}, remove() {},
});
const document = {
  getElementById: el, querySelectorAll: () => [], querySelector: () => el("bar"),
  addEventListener() {}, documentElement: el("html"),
};
const window = { addEventListener() {} };
const location = { hash: "" };
new Function("document", "window", "location", "localStorage", "matchMedia", "ResizeObserver", "navigator", m[1])(
  document, window, location, undefined, undefined, undefined, {}
);

const fill = (re, id) => {
  if (!re.test(html)) throw new Error("container not found: " + id);
  html = html.replace(re, (_, open, close) => open + els[id].innerHTML + close);
};
fill(/(<div id="prog">)[\s\S]*?(<\/div>\n<\/div><\/main>)/, "prog");
fill(/(<div class="seg" id="sDay">)[\s\S]*?(<\/div>\n<div class="frow" id="sHall">)/, "sDay");
fill(/(<div class="frow" id="sHall">)[\s\S]*?(<\/div>\n<\/section>\n<div id="suList">)/, "sHall");
fill(/(<div id="suList">)[\s\S]*?(<\/div>\n<\/div><\/section>\n<\/div>\n\n<div id="phones">)/, "suList");
fill(/(<div class="mgrid" id="models">)[\s\S]*?(<\/div>\n<div class="team">)/, "models");
fill(/(<div class="mgrid" id="team">)[\s\S]*?(<\/div>\n<\/div>\n<\/div><\/section>)/, "team");
fs.writeFileSync(file, html);
console.log("prerendered: prog", els.prog.innerHTML.length, "chars; setup", els.suList.innerHTML.length, "chars");
