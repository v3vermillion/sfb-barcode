// near-measure.mjs — how well the app's "possible match" for a mistyped barcode does on a real price list.
//
//   node --max-old-space-size=6144 tools/near-measure.mjs <pack>/db [samples=10000] [short]
//
// Takes barcodes of the list at random, makes each typing slip to every one (the two end digits left out, the check
// digit or the first digit left out, a digit left out of the middle, one digit wrong, two neighbours swapped, one
// digit typed twice), and counts how often the items the app would offer (barcode.js nearCodes, looked up in the
// list) include the right one, where it stands, and how often a wrong item is offered beside it. The last figure is
// also how often a wrong item would be offered alone for a barcode the list does not have. "short" does the same for
// the 8-digit barcodes of small packages. The last lines are a slow typist: what the first 6 to 11 digits of a
// 12-digit barcode offer on the way. The rules in nearCodes were chosen by these figures (docs/DECISIONS.md 2026-12-24).
import { openPack } from "./search-harness.mjs";
import { nearCodes, toGtin14, isWholeBarcode } from "../public/js/barcode.js";
const db = await openPack(process.argv[2]);
const N = Number(process.argv[3] || 10000);
const SHORT = process.argv[4] === "short";
// UPC-A -> the 8-digit UPC-E printed on small packs, when it has one
const toE = (a) => { if (a.length !== 12 || (a[0] !== "0" && a[0] !== "1")) return null; const m = a.slice(1, 6), p = a.slice(6, 11), c = a[11];
  let x = null;
  if (/^..[0-2]00$/.test(m) && /^00...$/.test(p)) x = m.slice(0, 2) + p.slice(2) + m[2];
  else if (/^...00$/.test(m) && /^000..$/.test(p)) x = m.slice(0, 3) + p.slice(3) + "3";
  else if (/^....0$/.test(m) && /^0000.$/.test(p)) x = m.slice(0, 4) + p[4] + "4";
  else if (/^0000[5-9]$/.test(p)) x = m + p[4];
  return x ? a[0] + x + c : null; };
let seed = 12345; const rnd = () => (seed = (seed * 1103515245 + 12345) & 0x7fffffff) / 0x7fffffff;
const ids = [...db.ids()];
const pick = []; const lens = {};
while (pick.length < N) {
  const it = await db.item(ids[Math.floor(rnd() * ids.length)]);
  if (!it?.upc) continue;
  let u = String(it.upc).padStart(14, "0");
  u = u.startsWith("00") ? u.slice(2) : u.startsWith("0") ? u.slice(1) : u;
  if (SHORT) { u = toE(u); if (!u) continue; }
  if (!isWholeBarcode(u)) { lens.invalid = (lens.invalid || 0) + 1; continue; }
  lens[u.length] = (lens[u.length] || 0) + 1;
  pick.push({ u, id: it.id });
}
console.log("sample by printed length", lens);
const inList = async (digits) => { const g = toGtin14(digits, undefined, { scanned: true }); if (!g) return []; let r = db.lookupUpc(g.key); if (!r?.length && g.altKey) r = db.lookupUpc(g.altKey); return (r || []).map((i) => i.id); };
const slips = {
  ends: (u) => (u.length === 12 ? u.slice(1, 11) : u.length === 8 ? u.slice(1, 7) : null),
  "missing check": (u) => (u.length === 12 || u.length === 8 ? u.slice(0, -1) : null),
  "missing first": (u) => (u.length === 12 || u.length === 8 ? u.slice(1) : null),
  "missing middle": (u) => { if (u.length !== 12 && u.length !== 8) return null; const i = 1 + Math.floor(rnd() * (u.length - 2)); return u.slice(0, i) + u.slice(i + 1); },
  wrong: (u) => { const i = Math.floor(rnd() * u.length); let x; do x = String(Math.floor(rnd() * 10)); while (x === u[i]); return u.slice(0, i) + x + u.slice(i + 1); },
  swapped: (u) => { for (let k = 0; k < 20; k++) { const i = Math.floor(rnd() * (u.length - 1)); if (u[i] !== u[i + 1]) { const c = u.slice(0, i) + u[i + 1] + u[i] + u.slice(i + 2); return isWholeBarcode(c) ? null : c; } } return null; },
  extra: (u) => { if (u.length !== 12 && u.length !== 8) return null; const i = Math.floor(rnd() * u.length); return u.slice(0, i) + u[i] + u.slice(i); },
};
for (const [name, fn] of Object.entries(slips)) {
  let n = 0, right = 0, alone = 0, wrongAny = 0, cands = 0, wrongItems = 0, first = 0, top3 = 0, many = 0;
  for (const { u } of pick) {
    const typed = fn(u); if (!typed) continue;
    n++;
    const want = new Set(await inList(u));
    const c = nearCodes(typed); cands += c.length;
    let hitRight = false, wrong = 0, pos = -1, shown = 0;
    for (const x of c) {
      const got = await inList(x.digits); if (!got.length) continue;
      shown++;
      if (got.some((g) => want.has(g))) { hitRight = true; if (pos < 0) pos = shown; } else wrong++;
    }
    if (wrong > 3) many++;
    if (hitRight) right++; if (hitRight && !wrong) alone++; if (wrong) wrongAny++; wrongItems += wrong;
    if (pos === 1) first++; if (pos > 0 && pos <= 3) top3++;
  }
  console.log(`${name.padEnd(15)} n=${n} candidates/number=${(cands / n).toFixed(1)} right item offered=${(100 * right / n).toFixed(1)}% first=${(100 * first / n).toFixed(1)}% in first 3=${(100 * top3 / n).toFixed(1)}% offered alone=${(100 * alone / n).toFixed(1)}% a wrong item also offered=${(100 * wrongAny / n).toFixed(2)}% (wrong items per number ${(wrongItems / n).toFixed(3)}; more than 3 wrong ${(100 * many / n).toFixed(2)}%)`);
}
// a slow typist: what the beginnings of a barcode offer on the way
for (const len of [6, 7, 8, 9, 10, 11]) {
  let n = 0, any = 0, self = 0;
  for (const { u } of pick) {
    if (u.length !== 12) continue;
    n++;
    const typed = u.slice(0, len);
    const want = new Set(await inList(u));
    let found = 0, own = 0;
    for (const x of nearCodes(typed)) { const got = await inList(x.digits); if (got.length) { found++; if (got.some((g) => want.has(g))) own++; } }
    if (found) any++; if (own) self++;
  }
  console.log(`first ${len} digits of a 12-digit barcode: something offered ${(100 * any / n).toFixed(2)}% (the item itself ${(100 * self / n).toFixed(2)}%)`);
}
