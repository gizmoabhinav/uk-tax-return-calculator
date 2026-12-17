"use strict";
/* Cross-check: the browser port must reproduce every income-kind case in
   engine/cases/ exactly, field by field, to the penny.
   Run: node app/app.test.js   (from the repo root) */
const fs = require("fs"), path = require("path");
const { computeTax } = require("./app.js");
const casesDir = path.join(__dirname, "..", "engine", "cases");
let pass = 0, fail = 0, skipped = 0;
for (const file of fs.readdirSync(casesDir).sort()) {
  const c = JSON.parse(fs.readFileSync(path.join(casesDir, file), "utf8"));
  if (c.kind !== "income" || !c.expected) { skipped++; continue; }
  const got = computeTax(c.inputs);
  const bad = Object.entries(c.expected).filter(([k, v]) => got[k] !== v);
  if (bad.length) { fail++; console.log("FAIL", c.case,
    bad.map(([k, v]) => `${k}: expected ${v}, got ${got[k]}`).join("; ")); }
  else { pass++; console.log("PASS", c.case, "total", got.total_tax_pence); }
}
console.log(`\n${pass} PASS, ${fail} FAIL, ${skipped} skipped (non-income cases)`);
process.exit(fail ? 1 : 0);
