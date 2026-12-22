#!/usr/bin/env node
// gold.mjs — the search gold set (data/gold-search.json) against a built pack, with the app's own search worker.
//
//   node --max-old-space-size=6144 app/tools/gold.mjs --db dist/db [--json gold.json] [--min 0.95] [--block 0.90]
//
// A query passes when an item containing every expected word (brand + name, lower-case; size within 3% and category when given)
// is among the top 3 results. A query whose expected item is in no row of the pack (its department not crawled yet)
// is "not covered" and left out of the rate. Prints a markdown report (append it to $GITHUB_STEP_SUMMARY); exit 0,
// or 3 when the rate is below --block (the deploy keeps the previous build), with the outcome in $GITHUB_OUTPUT
// (rate, passed, total, below_min, below_block) when that file is set.
//
// An entry can ask for more than "in the top 3" (owner's review, 2026-12-22: everyday words must lead with what a donor
// most likely gave). All of these are optional; an entry without them is judged as before:
//   "top": 1                       how high the right item must rank (default 3)
//   "first": { ... }               what the first result must not be
//   "top3":  { ... }               what none of the first three results may be
//       "max_price": 1.5           costs more than this many dollars
//       "single": true             a case, a multipack or a bundle ("(Pack of 12)", "(6 pack)", a pack count above 1)
//       "max_size": [16, "oz"]     larger than this (weights and volumes; a listing without a size is not judged)
//       "not": ["soap dish"]       contains one of these (brand + name, lower-case)
//   "distinct": true               no product twice in the first ten results (one barcode, or the same brand, name,
//                                  size and price under two)
// The report says for every miss where the right item was found and which of these the results broke.
import fs from "node:fs";
import path from "node:path";
import { fileURLToPath } from "node:url";
import { openPack } from "./search-harness.mjs";

const APP = path.resolve(path.dirname(fileURLToPath(import.meta.url)), "..");
const arg = (n, d) => { const i = process.argv.indexOf(`--${n}`); return i > 0 ? process.argv[i + 1] : d; };
const dbDir = arg("db", path.join(APP, "dist", "db"));
const goldFile = arg("gold", path.join(APP, "..", "data", "gold-search.json"));
const min = Number(arg("min", "0.95")), block = Number(arg("block", "0.90"));

const TO = { oz: ["oz", 1], lb: ["oz", 16], "fl oz": ["fl oz", 1], g: ["oz", 0.035274], kg: ["oz", 35.274], ml: ["fl oz", 0.033814], l: ["fl oz", 33.814], gal: ["fl oz", 128], qt: ["fl oz", 32], pt: ["fl oz", 16] };
export function sizeOk(want, it) {
  if (!want) return true;
  const a = TO[it.unit], b = TO[want[1]];
  if (!it.size || !a || !b || a[0] !== b[0]) return false;
  return Math.abs(it.size * a[1] - want[0] * b[1]) / (want[0] * b[1]) <= 0.03;
}
export const satisfies = (g, it) => { const t = `${it.brand} ${it.name}`.toLowerCase(); return g.all.every((w) => t.includes(w)) && sizeOk(g.size, it) && (g.cat == null || it.cat === g.cat); };

const MULTI = /\((?:pack|case|box) of \d+\)|^\s*\(\d+\s*(?:pack|boxes|cans|count)\)|\b(?:pack|case) of \d+\b|\b\d+\s*-?\s*(?:pack|pk)\b/i;
/** What a result breaks of an entry's "first" or "top3" rules, in words for the report (empty: nothing). */
export function breaks(rule, it) {
  if (!rule) return [];
  const out = [], t = `${it.brand} ${it.name}`.toLowerCase();
  if (rule.max_price != null && !(it.priceCents <= Math.round(rule.max_price * 100))) out.push(`$${(it.priceCents / 100).toFixed(2)} is over $${rule.max_price}`);
  // a row priced as one unit of a bundle listing is the single unit; a row that is the bundle is not
  if (rule.single && (it.pack > 1 || (!it.packListing && MULTI.test(it.name)))) out.push("is a multipack or case");
  if (rule.max_size) {
    const a = TO[it.unit], b = TO[rule.max_size[1]];
    if (it.size && a && b && a[0] === b[0] && it.size * a[1] > rule.max_size[0] * b[1] * 1.03) out.push(`${+it.size.toFixed(2)} ${it.unit} is over ${rule.max_size.join(" ")}`);
  }
  for (const w of rule.not || []) if (t.includes(w)) out.push(`contains “${w}”`);
  return out;
}
const look = (it) => `${it.brand}|${it.name}|${it.size}|${it.unit}|${it.pack}|${it.priceCents}`.toLowerCase();
/** Why an entry fails on these results, the right item being at `rank` (-1: not among them); empty when it passes. */
export function judge(g, items, rank) {
  const top = g.top || 3, why = [];
  if (rank < 0 || rank >= top) why.push(rank < 0 ? "not in the top 10" : `found at ${rank + 1}, wanted in the top ${top}`);
  if (items.length) for (const b of breaks(g.first, items[0])) why.push(`the first result ${b}`);
  items.slice(0, 3).forEach((it, i) => { for (const b of breaks(g.top3, it)) why.push(`result ${i + 1} ${b}`); });
  if (g.distinct) {
    const upcs = new Set(), looks = new Set();
    for (const it of items) {
      if ((it.upc && upcs.has(it.upc)) || looks.has(look(it))) { why.push(`“${it.name}” is listed twice`); break; }
      if (it.upc) upcs.add(it.upc);
      looks.add(look(it));
    }
  }
  return why;
}

const gold = JSON.parse(fs.readFileSync(goldFile, "utf8")).queries;
const db = await openPack(dbDir);
// coverage: one pass over the pack's names
const covered = new Array(gold.length).fill(false);
for (const r of db.ids()) {
  const it = db.item(r);
  if (it.placeholder) continue;
  for (let i = 0; i < gold.length; i++) if (!covered[i] && satisfies(gold[i], it)) covered[i] = true;
}
let passed = 0, total = 0;
const misses = [], uncovered = [];
const t0 = performance.now();
gold.forEach((g, i) => {
  if (!covered[i]) { uncovered.push(g.q); return; }
  total++;
  const r = db.search(g.q, 10);
  const rank = r.items.findIndex((it) => satisfies(g, it));
  const why = judge(g, r.items, rank);
  if (!why.length) passed++;
  else misses.push({ q: g.q, want: g.all.join(" + ") + (g.size ? ` (${g.size.join(" ")})` : ""), rank, why, top: r.items.slice(0, 3).map((it) => `${it.brand ? it.brand + " · " : ""}${it.name}`) });
});
const rate = total ? passed / total : 0;
const ms = Math.round(performance.now() - t0);
const L = [`### Search gold set`, ``, `**${passed}/${total}** queries have the right item in the top 3, or as high and as plain as the entry asks (${(100 * rate).toFixed(1)}%; alert below ${100 * min}%, deploy blocked below ${100 * block}%). ${gold.length - total} not covered by this pack. ${ms} ms for all searches.`];
if (misses.length) {
  L.push("", "| query | expected | found at | why it fails | top 3 |", "|---|---|---|---|---|");
  for (const m of misses) L.push(`| ${m.q} | ${m.want} | ${m.rank < 0 ? "not in top 10" : m.rank + 1} | ${m.why.join("; ").replace(/\|/g, "/")} | ${m.top.join("<br>").replace(/\|/g, "/")} |`);
}
if (uncovered.length) L.push("", `Not covered (no such item in the pack): ${uncovered.join(", ")}`);
console.log(L.join("\n"));
const json = arg("json", null);
if (json) fs.writeFileSync(json, JSON.stringify({ passed, total, rate, uncovered, misses }, null, 1));
if (process.env.GITHUB_OUTPUT) {
  fs.appendFileSync(process.env.GITHUB_OUTPUT, `rate=${rate.toFixed(4)}\npassed=${passed}\ntotal=${total}\nbelow_min=${rate < min}\nbelow_block=${rate < block}\n`);
}
process.exit(rate < block ? 3 : 0);
