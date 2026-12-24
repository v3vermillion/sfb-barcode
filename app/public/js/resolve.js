// resolve.js — turns a scanned/typed code or a chosen search hit into a priced resolution, following
// docs/WORKFLOW.md: exact item (incl. retired UPCs) → store-printed price label → produce PLU →
// equivalent value (basis item shown) → closest match (flagged). A resolution always carries a price unless
// the code is simply unknown, in which case the UI offers the name search and the live Walmart check.

import { classifyCode, formatGtin, toGtin14, nearCodes, digitsOnly, digitGroups } from "./barcode.js";

export const KIND_LABEL = {
  exact: "Exact item",
  closest: "Closest match",
  "store-label": "Store price label",
  plu: "Produce code",
  equivalent: "Equivalent value",
  live: "Live Walmart price",
  unknown: "Not in price list",
  "not-ready": "Price list loading",
};

export function kindLabel(res) {
  if (res.near) return "Possible match";      // offered for a number that was not a whole barcode: the volunteer confirms it (nearMatches)
  return KIND_LABEL[res.kind] || res.kind;
}

/** Letters and digits only, lower case, accents dropped, with the place of each kept character in the text: the brand
 * field and the name spell a brand differently ("Campbell's" / "Campbells" / "Campbell’s", "M&M'S" / "M&M's",
 * "Coca-Cola" / "Coca Cola"), and they are the same brand. */
function foldWithPlaces(text) {
  let folded = ""; const at = [];
  for (let i = 0; i < text.length; i++) {
    const c = text[i].normalize("NFD")[0].toLowerCase();
    if (/[a-z0-9]/.test(c)) { folded += c; at.push(i); }
  }
  return { folded, at };
}
const isWordChar = (c) => c != null && /[\p{L}\p{N}]/u.test(c);
/** Walmart's names carry "Nature'S Path" and "Bob'S Red Mill": a capital S after an apostrophe in a word that is not
 * all capitals is a possessive that a title-casing step got wrong (3,735 rows of the list of 2026-12-23). */
const tidyName = (name) => name.replace(/(?<=\p{Ll})(['’])S(?![\p{L}\p{N}])/gu, "$1s");
/** Walmart names usually already start with the brand ("Great Value Peanut Butter…"); never print it twice. The brand
 * is found whatever its apostrophes, hyphens, accents and capitals (an exact comparison printed "Campbell's Campbells
 * Condensed…"), and a name that itself says the brand twice in a row ("Mutti Mutti Tomatoes", "Welchs Welchs Jelly")
 * says it once. */
export function splitTitle(item) {
  const brand = (item.brand || "").trim(), name = tidyName((item.name || "").trim());
  if (!brand) return { pre: "", brand: "", rest: name };
  const b = foldWithPlaces(brand).folded, n = foldWithPlaces(name);
  if (b) {
    for (let from = n.folded.indexOf(b); from >= 0; from = n.folded.indexOf(b, from + 1)) {
      const start = n.at[from]; let end = n.at[from + b.length - 1] + 1;
      // whole words only: "Dove" is not the brand in "Dovetail"
      if (isWordChar(name[start - 1]) || isWordChar(name[end])) continue;
      // the name's own possessive belongs to the brand: brand "Campbell", name "Campbell's Condensed…"
      const poss = /^['’]s(?![\p{L}\p{N}])/iu.exec(name.slice(end));
      if (poss) end += poss[0].length;
      // the same brand again, straight after: once is enough
      let restAt = end;
      for (;;) {
        const gap = /^\s+/.exec(name.slice(restAt));
        if (!gap) break;
        const again = foldWithPlaces(name.slice(restAt + gap[0].length));
        if (!again.folded.startsWith(b)) break;
        let stop = restAt + gap[0].length + again.at[b.length - 1] + 1;
        if (isWordChar(name[stop])) break;
        const p2 = /^['’]s(?![\p{L}\p{N}])/iu.exec(name.slice(stop));
        if (p2) stop += p2[0].length;
        restAt = stop;
      }
      return { pre: name.slice(0, start), brand: name.slice(start, end), rest: name.slice(restAt) };   // "(2 pack) Great Value …"
    }
  }
  return { pre: "", brand, rest: ` ${name}` };
}
export function titleOf(item) {
  const { pre, brand, rest } = splitTitle(item);
  return (pre + brand + rest).trim();
}

export function sizeText(item) {
  if (item.size && item.unit) return `${fmtNum(item.size)} ${item.unit}`;
  return "";
}
/** How many pieces one listing holds, for pricing one of them: its pack, else the count its name states ("26.4 oz,
 * 12 Count": a box of 12 bars), else 1. Sold by the pound: 1. */
export function piecesOf(item) {
  if (!item || item.basis === "lb") return 1;
  return item.pack > 1 ? item.pack : item.pieces > 1 ? item.pieces : 1;
}
/** "Pack of 6", or "Count of 12" for a count read from the name, unless the size already says it ("40 ct"). */
export function countText(item) {
  if (!item) return "";
  if (item.pack > 1) return `Pack of ${item.pack}`;
  const n = piecesOf(item);
  return n > 1 && !(item.unit === "ct" && Math.round(item.size) === n) ? `Count of ${n}` : "";
}

function moneyText(cents) {
  return "$" + (cents / 100).toLocaleString("en-US", { minimumFractionDigits: 2, maximumFractionDigits: 2 });
}

export function fmtNum(n) {
  if (n == null || Number.isNaN(n)) return "";
  const r = Math.round(n * 100) / 100;
  return Number.isInteger(r) ? String(r) : String(r).replace(/0+$/, "");
}

/** "Costco's own brand", "a store brand of another grocer", "Aldi's own brand" (the brand is the store's name). */
export function whoseBrand({ brand, store }) {
  if (!store) return "a store brand";
  if (/^(a|an|another|other)\s/i.test(store)) return `a store brand of ${store}`;
  return `${store}'s own brand`;
}

/** The store whose company prefix a barcode starts with (data/brands.json via the manifest: {prefix: {store, brand}}),
 * or null. The prefix is compared with the 13-digit form of the code. */
export function storeOfCode(gtin14, prefixes) {
  if (!gtin14 || !prefixes) return null;
  const ean = String(gtin14).padStart(14, "0").slice(1);
  let best = null;
  for (const [p, v] of Object.entries(prefixes)) if (ean.startsWith(p) && (!best || p.length > best.p.length)) best = { p, v };
  return best ? { store: best.v.store, brand: best.v.brand, prefix: best.p } : null;
}

/** Resolution from a search hit the volunteer tapped (or the listing a barcode found). otherBrand: the other chain's
 * store brand the query named (the item is Walmart's equivalent); learned: a match remembered on this phone. */
export function fromItem(item, { closest = false, query = "", dropped = [], otherBrand = null, learned = null } = {}) {
  if (item.priceWithheld) {
    // Walmart's own price for this listing is implausible (data/gates.json price_sanity): the snapshot values it at an
    // equivalent instead, so the volunteer still gets a sensible value and sees where it came from
    return {
      kind: "equivalent", code: item.upc, gtin: item.upc, item, others: [],
      equiv: { withheld: true, rawCents: item.rawPriceCents, confidence: item.valueConfidence, basis: item.valueBasis },
      priceCents: item.priceCents, unit: item.basis === "lb" ? "lb" : "each", title: titleOf(item),
      key: item.upc ? `g:${item.upc}` : `r:${item.rank}`, query, dropped,
      ...(otherBrand ? { otherBrand } : {}), ...(learned ? { learned } : {}),
    };
  }
  return {
    kind: closest || otherBrand || learned ? "closest" : "exact",
    code: item.upc, gtin: item.upc, item, others: [],
    priceCents: item.priceCents,
    unit: item.basis === "lb" ? "lb" : "each",
    title: titleOf(item),
    key: item.upc ? `g:${item.upc}` : `r:${item.rank}`,
    query, dropped,
    ...(otherBrand ? { otherBrand } : {}), ...(learned ? { learned } : {}),
    // Walmart listed the item only as a "(N pack)" bundle: the price is one unit of it; the bundle's own price is the
    // alternate the sheet offers (a volunteer may hold the whole bundle)
    ...(item.packListing && item.listingCents > 0 && item.listingPack > 1 ? { listing: { cents: item.listingCents, n: item.listingPack } } : {}),
  };
}

// Walmart's bundle listings start with "(N pack)" / "(N pk)" / "(N-Pack)" and are priced for all N units (the crawler's
// normalize.pack_listing rule, measured 2026-10-19). The live check applies the same reading to the listings Walmart
// returns, so a live bundle price is never compared with, or used as, the price of one unit.
const PACK_LISTING_RX = /^\s*(?:\(\s*\d+\s*-?\s*(?:pack|pk)\s*\)\s*)+/i;
export function packListingOf(name) {
  const m = PACK_LISTING_RX.exec(String(name ?? ""));
  if (!m) return null;
  const counts = [...m[0].matchAll(/\(\s*(\d+)\s*-?\s*(?:pack|pk)\s*\)/gi)].map((x) => Number(x[1]));
  const n = Math.max(0, ...counts);
  return n > 1 ? { n, name: String(name).slice(m[0].length).trim() } : null;
}
/** A live listing's price for one unit: its price, or a bundle listing's price divided by its count. */
export function liveUnitCents(listing) {
  const cents = Math.round(Number(listing?.price) * 100);
  if (!Number.isFinite(cents)) return NaN;
  const w = packListingOf(listing?.name);
  return w ? Math.round(cents / w.n) : cents;
}

/** Pick the listing for a barcode: the one whose Walmart id the caller wants, else the primary (first). */
function pickListing(items, preferId) {
  if (preferId != null) { const i = items.findIndex((it) => String(it.id) === String(preferId)); if (i > 0) return [items[i], ...items.filter((_, k) => k !== i)]; }
  // a listing with Walmart's own (plausible) price beats one whose price was withheld
  if (items.length > 1 && items[0].priceWithheld) { const i = items.findIndex((it) => !it.priceWithheld); if (i > 0) return [items[i], ...items.filter((_, k) => k !== i)]; }
  return items;
}

/**
 * Resolve any code (scanned or typed digits). Returns null when the text isn't a code at all.
 * @param {{lookupPlu:Function, lookupUpc:Function}} db
 * @param {object} [opts] scanned: the code came from the camera (no typed-input heuristics); preferId: Walmart id to prefer among listings;
 *   prefixes: the manifest's barcode company prefixes ({prefix: {store, brand}}); learned: gtin14 -> {key, title, at} | null,
 *   the matches remembered on this phone (a barcode nothing knew, matched by a search by name and added to the tally)
 */
export async function resolveCode(db, raw, format, { scanned = false, preferId = null, prefixes = null, learned = null, found = null, names = null } = {}) {
  const cls = classifyCode(raw, format, { scanned });
  if (cls.kind === "text") return null;

  if (cls.kind === "plu") {
    const e = await db.lookupPlu(cls.plu);
    if (e?.notReady) return { kind: "not-ready", code: cls.digits, title: "The price list is still loading", priceCents: null, unit: "each", key: `n:${cls.digits}` };
    if (e) {
      return {
        kind: "plu", code: cls.digits, plu: cls, entry: e, item: e.item || null,
        priceCents: Math.round(e.price * 100), unit: e.unit === "lb" ? "lb" : "each",
        title: (cls.organic ? "Organic " : "") + e.name, key: `p:${cls.digits}`,
      };
    }
    return { kind: "unknown", code: cls.digits, codeType: "PLU", title: `Produce code ${cls.digits}`, priceCents: null, unit: "each", key: `u:${cls.digits}` };
  }

  if (cls.kind === "store-label") {
    // A Walmart listing whose own barcode starts with 2 (about 1,700 in the list: gift hams, steaks, some toys) is that
    // listing, not a scale label: the barcode is looked up first, as the resolve order says (barcode, then store label;
    // decision 2026-10-06). Read as a label it showed a price made of its digits ($49 ham as $107.09; audit W8-02,
    // 2026-10-21). A real scale label is not in the list, and while the list loads the label is read as before.
    const g = toGtin14(cls.digits, undefined, { scanned: true });     // null for 11 typed digits: never completed
    const r = g ? await db.lookupUpc(g.key) : null;
    if (r?.items?.length) { const [item, ...others] = pickListing(r.items, preferId); return { ...fromItem(item), others, gtin: g.gtin14, code: cls.digits, scanned: g }; }
    if (cls.priceCents == null) {
      // a digit does not check out: no price is better than a wrong one
      return { kind: "unknown", code: cls.digits, codeType: "store-label", badDigits: true, noPrice: true, title: `Label ${formatGtin(cls.digits)}`, priceCents: null, unit: "each", key: `u:${cls.digits}` };
    }
    if (cls.priceCents > 0) {
      return {
        kind: "store-label", code: cls.digits, label: cls, priceCents: cls.priceCents, unit: "each",
        title: "Store-priced item (meat, deli, bakery or weighed produce)", key: `l:${cls.digits}`,
      };
    }
    // a 2-prefix code with no price encoded is a manufacturer's variable-measure code (not in the list: looked up above),
    // never shown as $0.00
    if (r?.notReady) return { kind: "not-ready", code: cls.digits, title: "The price list is still loading", priceCents: null, unit: "each", key: `n:${cls.digits}` };
    return { kind: "unknown", code: cls.digits, gtin: g?.gtin14 || null, codeType: "store-label", noPrice: true, title: `Label ${formatGtin(cls.digits)}`, priceCents: null, unit: "each", key: `u:${cls.digits}` };
  }

  // GTIN (try the alternate 8-digit interpretation too, so UPC-E and EAN-8 keyed rows are both found)
  let r = await db.lookupUpc(cls.key);
  if (r?.notReady) return { kind: "not-ready", code: cls.digits, gtin: cls.gtin14, title: "The price list is still loading", priceCents: null, unit: "each", key: `n:${cls.gtin14}` };
  let gtin = cls.gtin14;
  if (!r?.items?.length && !r?.equivalent && cls.altKey) {
    const r2 = await db.lookupUpc(cls.altKey);
    if (r2?.items?.length || r2?.equivalent) { r = r2; gtin = String(cls.altKey).padStart(14, "0"); }
  }
  if (r?.items?.length) {
    const [item, ...others] = pickListing(r.items, preferId);
    return { ...fromItem(item), others, gtin, code: cls.digits, scanned: cls };
  }
  if (r?.equivalent) {
    const e = r.equivalent;
    const title = titleOf({ brand: e.brand, name: e.name }) + (e.quantity ? `, ${e.quantity}` : "");   // the brand once
    return { kind: "equivalent", code: cls.digits, gtin, equiv: e, priceCents: e.estCents, unit: "each", title, key: `e:${gtin}`, scanned: cls };
  }
  // a barcode this phone matched before (a search by name, added to the tally), a match the shared list spreads, or the
  // Walmart item the daily lookup found the barcode listed under: the same Walmart item, by its own barcode
  const mem = typeof learned === "function" ? learned(cls.gtin14) : learned?.[cls.gtin14];
  let hint = null;
  if (mem?.key) {
    const r3 = await db.lookupUpc(mem.key);
    if (r3?.items?.length) {
      const [item, ...others] = pickListing(r3.items, mem.id || null);
      // Walmart itself lists the barcode under this item: the exact item, not a volunteer's choice
      if (mem.listed) return { ...fromItem(item), others, gtin: cls.gtin14, code: cls.digits, scanned: cls, key: `g:${cls.gtin14}`, lookedUp: { src: mem.why || "walmart" } };
      return { ...fromItem(item, { learned: mem }), others, gtin: cls.gtin14, code: cls.digits, scanned: cls, key: `g:${cls.gtin14}` };
    }
    // the item is not in this phone's list (a department that is not downloaded): its name is still worth showing
    if (mem.listed && mem.title) hint = { src: mem.why || "walmart", brand: "", name: mem.title, quantity: "" };
  }
  // a product the daily lookup found in another source (USDA, Open Food Facts): the equivalent value the pipeline worked
  // out with the rules of the monthly equivalents, priced from a Walmart item named by its barcode
  const f = typeof found === "function" ? found(cls.gtin14) : found?.[cls.gtin14];
  if (f?.est > 0) {
    let basis = null;
    if (f.basis) { const rb = await db.lookupUpc(Number(f.basis)); basis = rb?.items?.find((i) => String(i.id) === String(f.basisId)) || rb?.items?.[0] || null; }
    const e = { brand: f.brand, name: f.name, quantity: f.quantity, estCents: f.est, confidence: f.conf, storeTier: !!f.tier, basis, lookedUp: f.src || "other" };
    const title = titleOf({ brand: e.brand, name: e.name }) + (e.quantity ? `, ${e.quantity}` : "");
    return { kind: "equivalent", code: cls.digits, gtin: cls.gtin14, equiv: e, priceCents: e.estCents, unit: "each", title, key: `e:${cls.gtin14}`, scanned: cls };
  }
  // a source names the product but no value could be made: the name helps the search by name
  const n = typeof names === "function" ? names(cls.gtin14) : names?.[cls.gtin14];
  if (n?.name) hint = { src: n.src || "other", brand: n.brand || "", name: n.name, quantity: n.quantity || "" };
  const store = storeOfCode(cls.gtin14, prefixes);
  const hintTitle = hint ? titleOf({ brand: hint.brand, name: hint.name }) + (hint.quantity ? `, ${hint.quantity}` : "") : "";
  return {
    kind: "unknown", code: cls.digits, gtin: cls.gtin14, codeType: cls.type, checkOk: cls.checkOk, ...(store ? { store } : {}), ...(hint ? { hint: { ...hint, title: hintTitle } } : {}),
    title: hintTitle || (store ? (store.brand === store.store ? `${store.brand} item` : `${store.brand} item (${store.store})`) : `Barcode ${formatGtin(cls.gtin14)}`), priceCents: null, unit: "each", key: `u:${cls.gtin14}`, scanned: cls,
  };
}

/** How many possible matches a typed number shows at most. Measured on the list of 2026-12-22: the right item is among
 *  the first three for 98% of 12-digit numbers with one wrong digit (docs/DECISIONS.md 2026-12-24). */
export const NEAR_MAX = 3;

/**
 * The items of the price list whose barcode a typed number is one slip away from (barcode.js nearCodes), most likely
 * first, at most `max`. Only a barcode the list itself has is offered: no equivalent value, no remembered match, no
 * live check. They are offered, never opened or added by the app: `near` on each carries the number typed, the barcode
 * as it is printed and the places to compare with the package.
 * @param {{lookupUpc:Function}} db
 */
export async function nearMatches(db, raw, { max = NEAR_MAX } = {}) {
  const typed = digitsOnly(raw);
  const cands = nearCodes(typed);
  if (!cands.length) return [];
  const found = await Promise.all(cands.map(async (c) => {
    const g = toGtin14(c.digits, undefined, { scanned: true });
    if (!g) return null;
    let r = await db.lookupUpc(g.key), gtin = g.gtin14;
    if (!r?.items?.length && g.altKey) { const r2 = await db.lookupUpc(g.altKey); if (r2?.items?.length) { r = r2; gtin = String(g.altKey).padStart(14, "0"); } }
    return r?.items?.length ? { c, g, gtin, items: r.items } : null;
  }));
  const out = [], seen = new Set();
  for (const f of found) {
    if (!f || seen.has(f.gtin)) continue;
    seen.add(f.gtin);
    const [item, ...others] = pickListing(f.items, null);
    out.push({ ...fromItem(item), others, gtin: f.gtin, code: f.c.digits, scanned: f.g, near: { typed, digits: f.c.digits, how: f.c.how, at: f.c.at } });
    if (out.length >= max) break;
  }
  return out;
}

/** Whether the Worker's live check can price this barcode: it prices Walmart barcodes only, and a 12-digit code starting
 *  with 2 (a store's own number range, used by a few Walmart listings such as gift hams) is always refused there
 *  (pipeline/src/index.js parseGtin), so no check is offered for it. */
export function liveCheckable(gtin) {
  const d = String(gtin || "").replace(/^0+(?=\d{12}$)/, "");
  return /^\d{8,14}$/.test(d) && !(d.length === 12 && d[0] === "2");
}

/** The name of a lookup source as volunteers read it. */
const SOURCES = { walmart: "Walmart", list: "Walmart", usda: "USDA FoodData Central", openfacts: "Open Food Facts" };
export const sourceName = (src) => SOURCES[src] || "a product database";

/** This phone's remembered matches merged with the shared list (the Worker's /v1/learned): a match made on this phone
 *  stays as it is; a shared one fills every other barcode, marked `shared`, and leaves again when the list drops it.
 *  The shared list holds only what may spread (docs/DECISIONS.md 2026-12-22): a volunteer's match with why it spreads
 *  (`why`: the source whose product name it agrees with, or "two volunteers"), and the Walmart item the daily lookup
 *  found a barcode listed under (`kind: "item"`, kept here as `listed`), which is Walmart's own answer and so replaces
 *  even a match made on this phone. gtin14 -> {key, title, at, shared?, why?, listed?, id?}. */
export function mergeLearned(local, shared) {
  const out = {};
  for (const [g, m] of Object.entries(local || {})) if (m && m.key && !m.shared) out[g] = m;
  for (const e of Array.isArray(shared) ? shared : []) {
    const gtin = String(e?.gtin || ""), upc = String(e?.upc || "");
    const listed = e?.kind === "item";
    if (!/^\d{14}$/.test(gtin) || !/^\d{8,14}$/.test(upc) || (out[gtin] && !(listed && !out[gtin].shared))) continue;
    const at = typeof e.at === "string" ? Date.parse(e.at) || 0 : Number(e.at) || 0;
    out[gtin] = { key: Number(upc), title: String(e.title || "").slice(0, 120), at, shared: true,
      ...(typeof e.why === "string" && e.why ? { why: e.why.slice(0, 24) } : {}), ...(listed ? { listed: true, ...(Number(e.id) ? { id: Number(e.id) } : {}) } : {}) };
  }
  return out;
}

/** At most `max` of this phone's own matches, the newest kept; shared matches (the Worker's list, up to 5,000) are left as
 *  they are and never count against the phone's own (they come back with every sync). Audit 2026-10-21: counting them
 *  deleted a phone's own older matches once the shared list passed about 500 rows. */
export function pruneOwnMatches(learned, max) {
  const own = Object.keys(learned || {}).filter((g) => learned[g] && !learned[g].shared);
  if (own.length <= max) return learned;
  const out = { ...learned };
  for (const g of own.sort((a, b) => (learned[a].at || 0) - (learned[b].at || 0)).slice(0, own.length - max)) delete out[g];
  return out;
}

// ---- the date of a price
// The price list has one date (the manifest's priceDate: the day it was built). A row whose department was not crawled
// for that list is carried over from an earlier one, and its shard states the day those rows were last priced
// (tools/build-db.mjs: shards[].carried.date, from the published manifest's per-department crawl dates). An item's id is
// its shard's index in the manifest * 2^24 + its rank in the shard (db-worker.js gidOf). A row Walmart returned without a
// price of its own keeps its last Walmart price and states that price's own day (item.pricedOn, 2026-12-23).
const SHARD_SPAN = 16777216;
const isDay = (s) => typeof s === "string" && /^\d{4}-\d\d-\d\d$/.test(s);
/** The date of the price a volunteer sees for an item: { date, list, carried }. `list` is the price list's date; `date`
 *  is the same for a row crawled for it, the day the row was last priced for a carried-over row, and null for a
 *  carried-over row in a pack that does not say (a pack built before 2026-12-22): the caller keeps the undated wording. */
export function priceDateOf(item, manifest) {
  const list = manifest?.priceDate || String(manifest?.published || "").slice(0, 10) || "";
  if (isDay(item?.pricedOn) && (!list || item.pricedOn <= list)) return { date: item.pricedOn, list, carried: true, unlisted: true };
  if (!item?.carried) return { date: list, list, carried: false };
  const d = manifest?.shards?.[Math.floor(Number(item.rank) / SHARD_SPAN)]?.carried?.date;
  return { date: isDay(d) && (!list || d <= list) ? d : null, list, carried: true };
}
/** Every date the open list's prices are from: { list, carried: [{ date, depts: [names] }] oldest first, fresh: [names] }.
 *  `carried` is empty when every department was crawled for this list, or the pack does not say; `fresh` names the
 *  departments that were crawled for it (empty when the pack names no departments). */
export function priceDatesOf(manifest) {
  const list = manifest?.priceDate || String(manifest?.published || "").slice(0, 10) || "";
  const by = new Map(), fresh = new Set();
  for (const sh of manifest?.shards || []) {
    const c = sh?.carried, dated = c && isDay(c.date) && !(list && c.date > list);
    const old = dated ? (c.depts?.length ? c.depts : [sh.name || sh.id]) : [];
    if (dated) { if (!by.has(c.date)) by.set(c.date, new Set()); for (const d of old) by.get(c.date).add(d); }
    // a department whose rows fill two shards (Home) is named once, by whichever shard says it first
    if (!dated || (Number(c.items) || 0) < (Number(sh.items) || 0)) for (const d of sh.depts?.length ? sh.depts : [sh.name || sh.id]) if (!old.includes(d)) fresh.add(d);
  }
  for (const depts of by.values()) for (const d of depts) fresh.delete(d);
  return { list, carried: [...by].sort((a, b) => (a[0] < b[0] ? -1 : 1)).map(([date, depts]) => ({ date, depts: [...depts] })), fresh: [...fresh] };
}
/** The date the app's status goes by: { date, list, behind, depts }. Since 2026-12-22 a list is published as soon as
 *  some departments are finished, so its own date can be one department's: the list of 2026-12-23 repriced Pets alone
 *  and carried Food over from October 13, and the header said "Prices Dec 23" with a green dot over food prices 71
 *  days old. `date` is the oldest day among the food-and-essentials departments (the manifest's "core" tier; every
 *  shard when the pack names no tiers), counting only days that MAIN_SHARE or more of those items are from, so a
 *  department of a dozen rows left behind does not turn the whole app amber (its items still say their own date).
 *  `behind`: that day is before the list's own; `depts`: the core departments priced on it (empty when it is the
 *  list's own). A pack that dates nothing gives the list's date. */
export const MAIN_SHARE = 0.05;
export function mainPriceDateOf(manifest) {
  const list = manifest?.priceDate || String(manifest?.published || "").slice(0, 10) || "";
  const shards = (manifest?.shards || []).filter(Boolean);
  const core = shards.some((sh) => sh.tier === "core") ? shards.filter((sh) => sh.tier === "core") : shards;
  const by = new Map(); let total = 0;
  for (const sh of core) {
    const n = Math.max(0, Number(sh.items) || 0), c = sh.carried;
    const dated = c && isDay(c.date) && !(list && c.date >= list);
    const old = dated ? Math.min(n, c.items == null ? n : Math.max(0, Number(c.items) || 0)) : 0;
    total += n;
    if (!old) continue;
    const g = by.get(c.date) || { items: 0, depts: new Set() };
    g.items += old; for (const d of c.depts?.length ? c.depts : [sh.name || sh.id]) g.depts.add(d);
    by.set(c.date, g);
  }
  let date = list, depts = [];
  for (const [d, g] of by) if (total > 0 && g.items >= total * MAIN_SHARE && (!date || d < date)) { date = d; depts = [...g.depts]; }
  return { date, list, behind: !!date && !!list && date < list, depts };
}

/** Human notes that explain the price's provenance; shown under the title. ctx: priceDateLong (the price list's date in
 *  words), carriedDateLong (the day a carried-over row was last priced, in words; empty when the pack does not say). */
export function notesFor(res, ctx = {}) {
  const notes = [];
  const it = res.item;
  if (res.otherBrand) {
    notes.push({ tone: "equiv", text: `${res.otherBrand.brand} is ${whoseBrand(res.otherBrand)}, which Walmart does not sell. This Walmart item is its equivalent, and Walmart's own brand is the same price tier.` });
  }
  if (res.learned) {
    const who = res.learned.shared ? "by a volunteer" : "on this phone";
    // why a shared match is shown here: a second volunteer made the same one, or it agrees with the product's name on file
    const why = !res.learned.shared || !res.learned.why ? "" : res.learned.why === "two volunteers" ? " A second volunteer made the same match." : ` It agrees with the product name ${sourceName(res.learned.why)} has for this barcode.`;
    notes.push({ tone: "equiv", text: `This barcode is not in the price list. It was matched to this Walmart item ${who}${res.learned.at ? ` on ${new Date(res.learned.at).toLocaleDateString("en-US", { month: "short", day: "numeric" })}` : ""} by a search by name.${why} If this is not the right item, search by name again.` });
  }
  // offered for a number that was not a whole barcode (nearMatches): the volunteer chose it, the package decides
  if (res.near) {
    const printed = digitGroups(res.near.digits).map((g) => g.map((x) => x.ch).join("")).join(" ");
    notes.push({ tone: "warn", text: `This item was suggested for the number entered (${res.near.typed}). Confirm that the barcode ${printed} and the name match the package before adding.` });
  }
  if (res.lookedUp) notes.push({ tone: "equiv", text: "This barcode is not in the price list under its own number. Walmart lists it under this item, found by the daily lookup of barcodes volunteers scanned." });
  if (res.kind === "closest" && !res.learned && (res.dropped?.length || !res.otherBrand)) {
    notes.push({ tone: "warn", text: `No item matched every word of “${res.query}”${res.dropped?.length ? `; “${res.dropped.join(" ")}” was ignored` : ""}. Check the type and size against the donated item.` });
  }
  if (res.kind === "equivalent" && res.equiv.withheld) {
    const e = res.equiv;
    const how = e.basis ? "the closest comparable Walmart item" : e.confidence === "rough" ? "the typical price of items in its category" : "the typical per-unit price of comparable items";
    notes.push({ tone: "equiv", text: `Walmart's listed price${e.rawCents != null ? ` (${moneyText(e.rawCents)})` : ""} is outside the normal range for this kind of item, so it is valued at ${how} instead.` });
  } else if (res.kind === "equivalent") {
    const e = res.equiv;
    notes.push({ tone: "equiv", text: `Not sold at Walmart. Valued at the price of the closest Walmart equivalent by type and size.` });   // how close is on the chip beside the size ("Close match"), once (P7)
    if (e.storeTier) notes.push({ tone: "equiv", text: "A store brand: valued at about half the comparable national brand's price, the way Walmart's own brands are priced." });
    if (e.lookedUp) notes.push({ tone: "", text: `Named by ${sourceName(e.lookedUp)}; found by the daily lookup of barcodes volunteers scanned.` });
    else if (!e.basis) notes.push({ tone: "warn", text: "The Walmart item this estimate was based on is no longer listed, so the value is approximate." });
  }
  if (res.kind === "store-label") {
    // the price line already says the scale printed it; a note appears only when the label needs a second look
    if (res.label.needsConfirm) notes.push({ tone: "warn", text: "This label's price has no check digit of its own. Compare it with the price printed on the label before adding." });
    else if (res.label.checkOk === false) notes.push({ tone: "warn", text: "The barcode's check digit does not match, but the price digits are valid. Compare it with the price printed on the label." });
  }
  if (res.kind === "plu") {
    // a plain note: the line under the price already says "Typical Walmart price", and nothing here needs checking
    // (the caution tone is for what a volunteer must look at again, P12)
    if (res.entry.source === "typical") notes.push({ tone: "", text: "This produce code is not in the current price list. The price shown is the typical Walmart price." });
    if (res.plu.organic) notes.push({ tone: "", text: "Organic (9-prefix). Priced as the conventional item." });
  }
  if (res.kind === "not-ready") {
    notes.push({ tone: "warn", text: "The price list is still loading on this phone. Try again when it is ready." });
  }
  if (res.kind === "unknown") {
    if (res.codeType === "PLU") notes.push({ tone: "warn", text: "This produce code is not in the price list. Search by the produce name instead." });
    else if (res.badDigits && String(res.code).length === 11) notes.push({ tone: "warn", text: "This label's price digits fail their check, so no price can be read from it. Re-enter all 12 digits under the barcode, or search by name." });   // 11 typed digits have no check digit to fail (audit W8-03)
    else if (res.badDigits) notes.push({ tone: "warn", text: "This label failed its check-digit test, so no price can be read from it. Re-enter the number under the barcode, or search by name." });
    else if (res.noPrice) notes.push({ tone: "warn", text: "This label has no encoded price and is not in the price list. Use the price printed on the label, or search by name." });
    else if (res.hint) {
      // the daily lookup found a name for the barcode but could not value it (docs/DECISIONS.md 2026-12-22)
      notes.push({ tone: "equiv", text: `${sourceName(res.hint.src)} lists this barcode as “${res.hint.title}”, but no price is on file for it. Search by that name and size; this phone remembers the match for the next scan.` });
      if (res.checkOk === false) notes.push({ tone: "warn", text: "The check digit does not match, so a digit may have been mistyped." });
    } else if (res.store) {
      notes.push({ tone: "equiv", text: `This barcode belongs to ${res.store.brand === res.store.store ? `${res.store.store}'s own brand` : `${res.store.store}'s ${res.store.brand} brand`}, which Walmart does not sell, and it is not on file. Search by name to value it at Walmart's own-brand equivalent; this phone remembers the match for the next scan.` });
      if (res.checkOk === false) notes.push({ tone: "warn", text: "The check digit does not match, so a digit may have been mistyped." });
    } else {
      notes.push({ tone: "warn", text: "This barcode is not in the price list and has no equivalent on file. Search by the name and size on the label; this phone remembers the match for the next scan." });
      if (res.checkOk === false) notes.push({ tone: "warn", text: "The check digit does not match, so a digit may have been mistyped." });
    }
    // departments that are not on this phone (waiting for a download, or left out by the choice in Settings): the item
    // may simply be one of theirs, and a search by name cannot find it here either
    // (ctx.missing: "Home and Toys are not on this phone yet")
    if (ctx.missing && res.codeType !== "PLU" && !res.badDigits && !res.noPrice) {
      notes.push({ tone: "", text: `${ctx.missing}, so an item from there is not found here.${ctx.liveCheck ? " When online, its Walmart price is checked live." : ""} Settings has the download.` });
    }
  }
  if (res.scanned?.checkOk === null && (res.kind === "exact" || res.kind === "equivalent" || res.kind === "unknown")) {
    notes.push({ tone: "warn", text: "Entered without its check digit, so the barcode cannot be verified. Confirm that the name matches the package." });
  }
  if (it) {
    if (it.retired) notes.push({ tone: "", text: "This is an older barcode for this item. The price shown is the current price." });
    // a department is re-crawled every 30 days; between runs its rows carry over whole (crawler/process.py), and the pack
    // says which day they were last priced (priceDateOf); a pack that does not keeps the undated sentence
    if (it.pricedOn && ctx.carriedDateLong) notes.push({ tone: "equiv", text: `Walmart had no price of its own for this item at the ${ctx.priceDateLong || "latest"} update. Its price was last updated on ${ctx.carriedDateLong}.` });
    // carriedExpected: the price is as recent as the date the header shows (mainPriceDateOf), so there is nothing to
    // explain; the note is for the exception. Without it the note stood on nearly every item of a list that repriced
    // one department (P6), and a note on everything is read by nobody.
    else if (it.carried && !ctx.carriedExpected) notes.push({ tone: "equiv", text: ctx.carriedDateLong
      ? `This item's department was not part of the ${ctx.priceDateLong || "latest"} update. Its price was last updated on ${ctx.carriedDateLong}.`
      : `This item's department was not part of the ${ctx.priceDateLong || "latest"} update, so its price is from the previous price list.` });
    if (it.promo) notes.push({ tone: "", text: "This was a Rollback or sale price at the last update." });
    // Walmart's online stock says nothing about a grocery (88% of the list is "not available" online: store-only goods),
    // so only the store's own shelf is worth a note (2026-10-19)
    if (it.unavailable && it.storePrice) notes.push({ tone: "", text: "Not on the store's shelf at the last update. The price is the store's last one." });
    if (it.unitSuspect) notes.push({ tone: "warn", text: "This price is far from similar items of the same size, so the listing may be a case or multipack. Compare the size and count with the item in your hand." });
    if (it.sizeConflict) notes.push({ tone: "", text: "Walmart's listing shows two sizes. The one in the title is used." });
    if (it.discontinued) notes.push({ tone: "", text: "Walmart marks this item as discontinued. The price is the last one listed." });
    if (it.upc && !it.primary && (res.kind === "exact" || res.kind === "closest")) notes.push({ tone: "", text: "Walmart lists this barcode under more than one item. This is an alternate item." });
    if (res.listing) notes.push({ tone: "", text: `Walmart lists this item only as a pack of ${res.listing.n} (${moneyText(res.listing.cents)}). The price shown is for one.` });
  }
  return notes;
}

// A live price goes through the same believability check as a saved one (crawler/valuation.py): between $0.10 and
// the price list's ceiling (the manifest's priceCeiling: nothing above it is in the list, data/categories.json max_price;
// $10,000 when the pack states none), and within 20x of the saved price when there is one. "ok" | "implausible" | "far".
export function livePlausible(liveCents, savedCents, ceilingCents = 1_000_000) {
  if (!Number.isFinite(liveCents) || liveCents < 10 || liveCents > (ceilingCents || 1_000_000)) return "implausible";
  if (savedCents > 0 && (liveCents * 20 < savedCents || liveCents > savedCents * 20)) return "far";
  return "ok";
}
