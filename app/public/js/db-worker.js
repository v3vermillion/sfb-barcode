// db-worker.js — the database lives here, off the main thread.
//
// Loads an sfb-pack (tools/build-db.mjs describes the layout), keeps its files as typed-array views, and answers:
// search(query) within a frame, lookup(gtin), equivalent(gtin), plu(code), item(id). A format-3 pack is a list of
// shards (one per department); a shard already loaded is kept when a new version still uses the same files, and the
// core shards can be loaded first and the rest added later (load with `only`). Items are stored in rank order within a
// shard (best first), so a bitset scan from rank 0 already yields best-first candidates. An item's id across the pack is
// shard * 2^24 + rank. Format-2 packs load as one shard.
import { tokenize, joinedTokens, headNoun } from "./tokenize.js";

const td = new TextDecoder();
const F = { RETIRED: 1, NO_SIZE: 2, PROMO: 4, CARRIED: 8, STORE_BRAND: 16, PRIMARY: 32, SIZE_CONFLICT: 64, UNAVAILABLE: 128 };
const UNIT_NAME = [null, "oz", "fl oz", "lb", "ct", "g", "kg", "ml", "l", "gal", "qt", "pt"];
// category names come from the pack manifest (data/categories.json); this table only covers a pack built before that
const CAT_NAME = { 1: "Produce", 2: "Dairy & Eggs", 3: "Meat & Seafood", 4: "Deli & Prepared Foods", 5: "Frozen Foods", 6: "Canned & Jarred Foods", 7: "Pasta, Rice & Dry Goods", 8: "Bread & Bakery", 9: "Snacks & Candy", 10: "Beverages", 11: "Condiments, Sauces & Spreads", 12: "International Foods", 13: "Baby", 14: "Health & Medicine", 15: "Personal Care", 16: "Household Supplies", 17: "Kitchen & Dining", 18: "Home", 19: "Pet Food & Supplies", 20: "School, Office & Crafts", 21: "Toys, Books & Games", 22: "Seasonal & Party", 23: "Other", 24: "Auto", 25: "Electronics", 26: "Jewelry & Accessories", 27: "Sports & Outdoors", 28: "Baking, Spices & Oils", 29: "Breakfast & Cereal", 30: "Beauty", 31: "Hardware & Tools", 32: "Lawn, Garden & Floral" };
const F2 = { PLACEHOLDER: 1, PRICE_WITHHELD: 2, DISCONTINUED: 4, STORE_PRICE: 32, UNIT_SUSPECT: 64, PACK_LISTING: 128 };
const VALUE_CONF = ["rough", "low", "medium", "high"];
const NO_RANK = 0xFFFFFFFF;
const SHARD_SPAN = 16777216;          // 2^24 ranks per shard in an item id
const gidOf = (si, r) => si * SHARD_SPAN + r;
const splitGid = (g) => [Math.floor(g / SHARD_SPAN), g % SHARD_SPAN];

// Query-time vocabulary: abbreviations volunteers actually type (AND-expansions) and spellings that
// should match each other (OR-groups). Index tokens are never altered; this only widens the query.
const ABBREV = {
  gv: ["great", "value"], pb: ["peanut", "butter"], pbj: ["peanut", "butter"],
  tp: ["toilet", "paper"], hbs: ["head", "shoulders"],
  oj: ["orange", "juice"], aj: ["apple", "juice"], ev: ["extra", "virgin"], evoo: ["extra", "virgin", "olive", "oil"], gf: ["gluten", "free"],
  sf: ["sugar", "free"], ls: ["low", "sodium"], nsa: ["no", "salt", "added"], ww: ["whole", "wheat"], wg: ["whole", "grain"],
  kd: ["kraft", "macaroni"], veg: ["vegetable"], veggies: ["vegetable"], choc: ["chocolate"], vit: ["vitamin"], deod: ["deodorant"],
  shamp: ["shampoo"], cond: ["conditioner"], det: ["detergent"], bbq: ["barbecue"], mayo: ["mayonnaise"], ketchup: ["ketchup"],
  pnut: ["peanut"], spag: ["spaghetti"], marg: ["margarine"], tom: ["tomato"], toms: ["tomato"],
};
const SYNONYM_GROUPS = [
  ["oz", "ounce", "ounces"], ["fl", "fluid"], ["lb", "lbs", "pound", "pounds"], ["ct", "count", "cnt", "pk", "pack", "packs"],
  ["gal", "gallon", "gallons"], ["qt", "quart", "quarts"], ["pt", "pint", "pints"], ["l", "liter", "liters", "litre", "litres", "ltr"], ["ml", "milliliter", "milliliters"],
  ["g", "gram", "grams"], ["kg", "kilogram", "kilograms"], ["and", "n"], ["mac", "macaroni"], ["ketchup", "catsup"], ["soda", "pop"], ["coke", "cocacola"],
  ["diaper", "diapers"], ["wipe", "wipes"], ["tissue", "tissues", "kleenex"], ["bandaid", "bandaids", "bandage", "bandages"],
  ["tuna", "tunafish"], ["ramen", "noodles"], ["cereal", "cereals"], ["bar", "bars"], ["cookie", "cookies"], ["chip", "chips"],
  ["cracker", "crackers"], ["bean", "beans"], ["tomato", "tomatoes"], ["potato", "potatoes"], ["pea", "peas"], ["egg", "eggs"],
  ["sock", "socks"], ["battery", "batteries"], ["candle", "candles"], ["toothbrush", "toothbrushes"], ["pad", "pads"], ["pen", "pens"],
  ["pencil", "pencils"], ["crayon", "crayons"], ["marker", "markers"], ["notebook", "notebooks"], ["towel", "towels"], ["roll", "rolls"],
  ["pretzel", "pretzels"], ["waffle", "waffles"], ["pancake", "pancakes"], ["nugget", "nuggets"], ["bagel", "bagels"], ["muffin", "muffins"],
  ["roll", "rolls"], ["mix", "mixes"], ["sauce", "sauces"], ["spice", "spices"], ["vitamin", "vitamins"], ["supplement", "supplements"],
];
const SYN = new Map();
for (const g of SYNONYM_GROUPS) for (const w of g) SYN.set(w, g);

let db = null;        // { manifest, version, shards: [S], N, eq*, plu, catNames }
const loaded = new Map();   // cols file path -> S, so a new version reuses a shard whose files did not change
const BIT_CACHE_MAX = 64;   // per shard

// ---------------------------------------------------------------- loading
async function readPack(url, cache) {
  // Prefer the app-managed Cache Storage copy; fall back to the network and store it.
  let res = cache ? await cache.match(url) : null;
  if (!res) {
    res = await fetch(url, { cache: "no-store" });
    if (!res.ok) throw new Error(`fetch ${url}: ${res.status}`);
    if (cache) await cache.put(url, res.clone());
  }
  let buf = await res.arrayBuffer();
  const u = new Uint8Array(buf);
  if (u.length > 2 && u[0] === 0x1f && u[1] === 0x8b) {   // gzip magic -> we must inflate ourselves
    const ds = new DecompressionStream("gzip");
    const w = ds.writable.getWriter();
    w.write(u); w.close();
    buf = await new Response(ds.readable).arrayBuffer();
  }
  return buf;
}

const pad8 = (n) => (n + 7) & ~7;
class Reader {
  constructor(buf) { this.buf = buf; this.dv = new DataView(buf); this.o = 0; }
  magic(expect) { const m = td.decode(new Uint8Array(this.buf, this.o, 4)); if (m !== expect) throw new Error(`bad magic ${m} (want ${expect})`); this.o += 4; }
  u32() { const v = this.dv.getUint32(this.o, true); this.o += 4; return v; }
  align() { this.o = pad8(this.o); return this; }
  arr(Ctor, n) { this.align(); const a = new Ctor(this.buf, this.o, n); this.o += n * Ctor.BYTES_PER_ELEMENT; return a; }
  bytes(n) { this.align(); const a = new Uint8Array(this.buf, this.o, n); this.o += n; return a; }
  left() { return this.buf.byteLength - pad8(this.o); }
}

/** The shards a manifest describes, with their file URLs: format 3 lists shards (paths relative to the db folder),
 * format 2 is one shard (paths relative to the version folder). */
export function shardsOf(manifest, root, base) {
  if (manifest.shards) return manifest.shards.map((sh) => ({ ...sh, url: (f) => root + f.path }));
  const f = manifest.files;
  return [{ id: "all", tier: "core", items: manifest.items, files: { cols: f.cols, strings: f.strings, upc: f.upc, tokens: f.tokens }, url: (x) => base + x.path }];
}

async function openShard(sh, cache) {
  const key = sh.url(sh.files.cols);
  if (loaded.has(key)) return loaded.get(key);
  const [cols, upc, tokens, ...strings] = await Promise.all([sh.files.cols, sh.files.upc, sh.files.tokens, ...sh.files.strings].map((f) => readPack(sh.url(f), cache)));
  const S = { shardId: sh.id, tier: sh.tier, key, bitCache: new Map(), headCache: new Map() };   // S.id is the Walmart id column
  { const r = new Reader(cols); r.magic("SFBC"); const N = r.u32(); S.N = N;
    S.price = r.arr(Uint32Array, N); S.size = r.arr(Float32Array, N); S.pack = r.arr(Uint16Array, N); S.unit = r.arr(Uint8Array, N);
    S.basis = r.arr(Uint8Array, N); S.flags = r.arr(Uint8Array, N); S.cat = r.arr(Uint8Array, N); S.id = r.arr(Float64Array, N); S.upcOf = r.arr(Float64Array, N);
    // format 2 appended flags2, the value basis and Walmart's own price of a withheld item; a format-1 pack has none
    if (pad8(r.o) + N * 9 <= cols.byteLength) { S.flags2 = r.arr(Uint8Array, N); S.valueBasis = r.arr(Uint32Array, N); S.rawPrice = r.arr(Uint32Array, N); }
    else { S.flags2 = new Uint8Array(N); S.valueBasis = new Uint32Array(N).fill(NO_RANK); S.rawPrice = new Uint32Array(N); }
    // 2026-10-19 appended the count of a "(N pack)" bundle listing; a pack without it derives N from the two prices
    S.listingPack = pad8(r.o) + N * 2 <= cols.byteLength ? r.arr(Uint16Array, N) : null;
    // 2026-12-23 appended the day of a row's own price (a row Walmart no longer prices itself); 0 or no column: none
    S.pricedDay = S.listingPack && pad8(r.o) + N * 2 <= cols.byteLength ? r.arr(Uint16Array, N) : null; }
  S.strings = strings.map((buf) => { const r = new Reader(buf); r.magic("SFBS"); const count = r.u32(), first = r.u32(); const offs = r.arr(Uint32Array, count + 1); const bytes = r.bytes(offs[count]); return { first, count, offs, bytes }; });
  { const r = new Reader(upc); r.magic("SFBU"); const M = r.u32(); S.upcKeys = r.arr(Float64Array, M); S.upcRanks = r.arr(Uint32Array, M); }
  { const r = new Reader(tokens); r.magic("SFBT"); const T = r.u32(), pbytes = r.u32(); const dictOff = r.arr(Uint32Array, T + 1); const dictBytes = r.bytes(dictOff[T]);
    const dict = new Array(T); for (let k = 0; k < T; k++) dict[k] = td.decode(dictBytes.subarray(dictOff[k], dictOff[k + 1]));
    S.dict = dict; S.postOff = r.arr(Uint32Array, T + 1); S.postings = r.bytes(pbytes);
    S.tokCat = r.left() >= T ? r.bytes(T) : new Uint8Array(T);
    if (r.left() >= 4 + 4 * (T + 1)) { r.align(); const hb = r.u32(); S.headOff = r.arr(Uint32Array, T + 1); S.headPostings = r.bytes(hb); }   // format 3
    else { S.headOff = null; S.headPostings = null; } }
  S.words = (S.N + 31) >>> 5;
  loaded.set(key, S);
  return S;
}

function readVersionFile(url, cache, json) {
  return (async () => {
    let res = cache && await cache.match(url);
    if (!res) { res = await fetch(url, { cache: "no-store" }); if (!res.ok) throw new Error(`fetch ${url}: ${res.status}`); if (cache) cache.put(url, res.clone()).catch(() => {}); }
    return json ? JSON.parse(await res.text()) : readPack(url, cache);
  })();
}

/**
 * Open a pack: every shard, or only the ids in `only` (the core first, the rest in a second call with the same
 * manifest). root is the db folder URL, base the version folder URL; cacheName the version's Cache Storage bucket and
 * filesCache the bucket of shard files shared by every version.
 */
async function cachesFor(cacheName, filesCache) {
  // shard files (db/files/) live in the bucket every version shares; manifests and per-version files in the version's
  if (typeof caches === "undefined" || !cacheName) return null;
  const v = await caches.open(cacheName), f = filesCache ? await caches.open(filesCache) : v;
  const pick = (url) => (String(url).includes("/db/files/") ? f : v);
  return { match: (url) => pick(url).match(url), put: (url, res) => pick(url).put(url, res) };
}

const OPEN_PARALLEL = 3;

async function load({ base, root, manifest, cacheName, filesCache, only }) {
  const cache = await cachesFor(cacheName, filesCache);
  root = root || new URL("../", base).href;
  const t0 = performance.now();
  const all = shardsOf(manifest, root, base);
  const want = only ? all.filter((sh) => only.includes(sh.id)) : all;
  const same = db && db.version === manifest.version;
  const opened = new Map(same ? db.shardsById : []);
  const queue = want.filter((sh) => !opened.has(sh.id));
  let done = 0;
  const total = queue.length + (same ? 0 : 2);
  const tick = (file) => postMessage({ type: "progress", done: ++done, total, file });
  // a few shards at a time: the cache reads and the inflate of one overlap the other's, while the memory peak stays at a
  // few shards' compressed bytes (opening every shard at once would hold them all)
  await Promise.all(Array.from({ length: Math.min(OPEN_PARALLEL, queue.length) }, async () => {
    while (queue.length) { const sh = queue.shift(); opened.set(sh.id, await openShard(sh, cache)); tick(sh.id); }
  }));
  const d = same ? db : { manifest, version: manifest.version, shardsById: opened };
  d.shardsById = opened;
  d.shards = all.map((sh) => opened.get(sh.id) || null);      // index = shard number in item ids; null = not loaded yet
  if (!same) {
    const eqFile = manifest.files.equiv;
    const pluFile = manifest.files.plu;
    const eqUrl = manifest.shards ? root + eqFile.path : base + eqFile.path, pluUrl = manifest.shards ? root + pluFile.path : base + pluFile.path;
    const [eqBuf, plu] = await Promise.all([readVersionFile(eqUrl, cache, false), readVersionFile(pluUrl, cache, true)]);
    tick("equiv"); tick("plu");
    { const r = new Reader(eqBuf); r.magic("SFBE"); const E = r.u32(); d.eqKeys = r.arr(Float64Array, E); d.eqEst = r.arr(Uint32Array, E); d.eqBasis = r.arr(Uint32Array, E);
      d.eqBase = r.arr(Float32Array, E); d.eqPack = r.arr(Uint16Array, E); d.eqUnit = r.arr(Uint8Array, E); d.eqConf = r.arr(Uint8Array, E); d.eqOffs = r.arr(Uint32Array, E + 1); d.eqBytes = r.bytes(d.eqOffs[E]); }
    d.plu = new Map(plu.codes.map((c) => [c.plu, c]));
    d.catNames = manifest.categories || null;
    d.v2 = !manifest.shards;
  }
  // the other chains' store brands (data/brands.json via the manifest), as token runs, longest first
  const titleCase = (s) => String(s).replace(/(^|[\s(])([a-z])/g, (m, a, b) => a + b.toUpperCase());
  d.brands = Object.entries(manifest.brands || {}).map(([name, store]) => ({ toks: tokenize(name), name: titleCase(name), store })).filter((b) => b.toks.length).sort((a, b) => b.toks.length - a.toks.length);
  // shards no new version uses are released
  const keep = new Set(d.shards.filter(Boolean).map((S) => S.key));
  for (const k of [...loaded.keys()]) if (!keep.has(k)) loaded.delete(k);
  d.N = d.shards.reduce((a, S) => a + (S ? S.N : 0), 0);
  d.loadMs = Math.round(performance.now() - t0);
  db = d;
  tokCache.clear(); listingCache.clear();
  setTimeout(warm, 0);
  return { items: d.N, upcs: d.shards.reduce((a, S) => a + (S ? S.upcKeys.length : 0), 0), tokens: d.shards.reduce((a, S) => a + (S ? S.dict.length : 0), 0),
    equivalents: d.eqKeys.length, loadMs: d.loadMs, shards: d.shards.filter(Boolean).map((S) => S.shardId), pending: all.filter((sh) => !opened.has(sh.id)).map((sh) => sh.id) };
}

function warm() {
  // the single-character prefixes are the expensive unions: build them in the background, core shards first
  if (!db) return;
  const jobs = [];
  for (const S of db.shards) if (S && !S.warmed) { S.warmed = true; for (const c of "abcdefghijklmnopqrstuvwxyz0123456789") jobs.push([S, c]); }
  const step = () => { if (!db || !jobs.length) return; const [S, c] = jobs.shift(); prefixBits(S, c); setTimeout(step, 0); };
  step();
}

// ---------------------------------------------------------------- item access
function itemText(S, rank) {
  const s = S.strings.find((sh) => rank >= sh.first && rank < sh.first + sh.count);
  const i = rank - s.first;
  return td.decode(s.bytes.subarray(s.offs[i], s.offs[i + 1]));
}
function itemOf(S, rank, withBasis = true) {
  const si = db.shards.indexOf(S);
  const txt = itemText(S, rank);
  const sep = txt.indexOf("\x1F");
  const flags = S.flags[rank], flags2 = S.flags2[rank];
  const upc = S.upcOf[rank];
  const withheld = !!(flags2 & F2.PRICE_WITHHELD);
  // one unit of a "(N pack)" bundle listing: the bundle's own price rides in rawPrice and its count in listingPack (an older
  // pack derives N from the two prices, which drifts for a unit under about 20 cents)
  const packListing = !withheld && !!(flags2 & F2.PACK_LISTING) && S.rawPrice[rank] > 0 && S.price[rank] > 0;
  const listingCents = packListing ? S.rawPrice[rank] : null;
  const listingPack = packListing ? (S.listingPack && S.listingPack[rank] > 1 ? S.listingPack[rank] : Math.max(2, Math.round(listingCents / S.price[rank]))) : null;
  const basisRank = S.valueBasis[rank];
  return {
    rank: gidOf(si, rank), id: S.id[rank], brand: txt.slice(0, sep), name: txt.slice(sep + 1), priceCents: S.price[rank],
    size: S.size[rank] || null, unit: UNIT_NAME[S.unit[rank]], pack: S.pack[rank], basis: S.basis[rank] ? "lb" : "each",
    cat: S.cat[rank], catName: (db.catNames && db.catNames[S.cat[rank]]) || CAT_NAME[S.cat[rank]] || "Other", upc: upc ? String(upc).padStart(14, "0") : null,
    placeholder: !!(flags2 & F2.PLACEHOLDER), discontinued: !!(flags2 & F2.DISCONTINUED), storePrice: !!(flags2 & F2.STORE_PRICE), unitSuspect: !!(flags2 & F2.UNIT_SUSPECT),
    priceWithheld: withheld, rawPriceCents: withheld ? S.rawPrice[rank] : null, valueConfidence: withheld ? VALUE_CONF[(flags2 >> 3) & 3] : null,
    packListing, listingCents, listingPack, pieces: piecesOf(S, rank, txt.slice(sep + 1)),
    valueBasis: withheld && withBasis && basisRank !== NO_RANK && basisRank !== rank ? itemOf(S, basisRank, false) : null,
    retired: !!(flags & F.RETIRED), noSize: !!(flags & F.NO_SIZE), promo: !!(flags & F.PROMO), carried: !!(flags & F.CARRIED),
    pricedOn: S.pricedDay && S.pricedDay[rank] ? new Date(Date.UTC(2020, 0, 1) + S.pricedDay[rank] * 86400000).toISOString().slice(0, 10) : null,
    storeBrand: !!(flags & F.STORE_BRAND), primary: !!(flags & F.PRIMARY), sizeConflict: !!(flags & F.SIZE_CONFLICT), unavailable: !!(flags & F.UNAVAILABLE),
  };
}
// how many pieces one listing holds, for "1 of N": its pack, else a count the name states beside a total weight ("26.4 oz,
// 12 Count", "8 ea", "Size 4, 60 Count"), else a count size ("40 Ct"). A "(6 pack)" bundle prefix is not one; 1 when none
const PIECES_RX = /(?<![\d.])(\d{1,3})\s*-?\s*(?:count|ct|cnt|ea|each|pk|bars|pieces|pcs|packets|pouches|cups|cans|bottles|rolls|sticks|pods|squares|cookies|cakes|pies|packs?)\b(?!\s*\))/i;
function piecesOf(S, rank, name) {
  if (S.pack[rank] > 1) return S.pack[rank];
  if (S.basis[rank]) return 1;
  const m = PIECES_RX.exec(name);
  const n = m ? Number(m[1]) : UNIT_NAME[S.unit[rank]] === "ct" ? Math.round(S.size[rank] || 0) : 0;
  return n > 1 && n <= 500 ? n : 1;
}

/** An item by its id across the pack (shard * 2^24 + rank); null when its shard is not loaded. */
function item(g, withBasis = true) {
  const [si, r] = splitGid(Number(g));
  const S = db.shards[si];
  return S && r < S.N ? itemOf(S, r, withBasis) : null;
}

// ---------------------------------------------------------------- UPC / equivalents / PLU
function lowerBound(arr, x) { let lo = 0, hi = arr.length; while (lo < hi) { const mid = (lo + hi) >>> 1; if (arr[mid] < x) lo = mid + 1; else hi = mid; } return lo; }

function lookupUpc(key) {
  const out = [];
  for (const S of db.shards) {
    if (!S) continue;
    const i = lowerBound(S.upcKeys, key);
    for (let j = i; j < S.upcKeys.length && S.upcKeys[j] === key; j++) out.push(itemOf(S, S.upcRanks[j]));
  }
  // the primary listing first (each shard sorts its own primary first; a barcode listed in two departments has one primary)
  return out.sort((a, b) => (b.primary ? 1 : 0) - (a.primary ? 1 : 0));
}

function lookupEquivalent(key) {
  const i = lowerBound(db.eqKeys, key);
  if (i >= db.eqKeys.length || db.eqKeys[i] !== key) return null;
  const txt = td.decode(db.eqBytes.subarray(db.eqOffs[i], db.eqOffs[i + 1]));
  const [brand, name, quantity] = txt.split("\x1F");
  const b = db.eqBasis[i];
  // format 3: shard << 24 | rank; format 2: a plain rank in its only shard
  const basis = b === NO_RANK ? null : db.v2 ? item(b) : item(gidOf(b >>> 24, b & 0xFFFFFF));
  return {
    brand, name, quantity, estCents: db.eqEst[i], baseQty: db.eqBase[i], pack: db.eqPack[i], unit: UNIT_NAME[db.eqUnit[i]],
    confidence: ["low", "medium", "high"][db.eqConf[i] & 3] || "low", basis,
    storeTier: !!(db.eqConf[i] & 4),     // another chain's store brand, valued at Walmart's store-brand tier (about half a national brand)
  };
}

function lookupPlu(code) {
  const c = db.plu.get(Number(code));
  if (!c) return null;
  const g = c.rank == null ? null : c.shard != null ? gidOf(c.shard, c.rank) : c.rank;
  return { ...c, item: g != null ? item(g) : null };
}

// ---------------------------------------------------------------- search, per shard
function lowerBoundStr(S, x) { const a = S.dict; let lo = 0, hi = a.length; while (lo < hi) { const mid = (lo + hi) >>> 1; if (a[mid] < x) lo = mid + 1; else hi = mid; } return lo; }
function dictRange(S, prefix) { return [lowerBoundStr(S, prefix), lowerBoundStr(S, prefix + "\uffff")]; }

function orList(bits, bytes, i, end) {
  // decode a varint-delta posting list into the bitset
  let prev = -1;
  while (i < end) {
    let v = 0, shift = 0, b;
    do { b = bytes[i++]; v |= (b & 0x7f) << shift; shift += 7; } while (b & 0x80);
    const r = prev + v + 1; prev = r;
    bits[r >>> 5] |= 1 << (r & 31);
  }
}
function cached(cache, key, make) {
  let bits = cache.get(key);
  if (bits) { cache.delete(key); cache.set(key, bits); return bits; }    // refresh LRU position
  bits = make();
  if (cache.size >= BIT_CACHE_MAX) cache.delete(cache.keys().next().value);
  cache.set(key, bits);
  return bits;
}
function prefixBits(S, prefix) {
  return cached(S.bitCache, prefix, () => { const bits = new Uint32Array(S.words); const [lo, hi] = dictRange(S, prefix); for (let k = lo; k < hi; k++) orList(bits, S.postings, S.postOff[k], S.postOff[k + 1]); return bits; });
}
// items whose head noun (what the listing is) is exactly the word
function headBits(S, word) {
  if (!S.headOff) return null;
  const k = lowerBoundStr(S, word);
  if (k >= S.dict.length || S.dict[k] !== word || S.headOff[k] === S.headOff[k + 1]) return null;
  return cached(S.headCache, word, () => { const bits = new Uint32Array(S.words); orList(bits, S.headPostings, S.headOff[k], S.headOff[k + 1]); return bits; });
}
const hasAnyToken = (prefix) => db.shards.some((S) => { if (!S) return false; const [lo, hi] = dictRange(S, prefix); return hi > lo; });
const hasExactToken = (w) => db.shards.some((S) => { if (!S) return false; const i = lowerBoundStr(S, w); return i < S.dict.length && S.dict[i] === w; });
function popcount(bits) { let c = 0; for (let i = 0; i < bits.length; i++) { let v = bits[i]; v -= (v >>> 1) & 0x55555555; v = (v & 0x33333333) + ((v >>> 2) & 0x33333333); c += (((v + (v >>> 4)) & 0x0f0f0f0f) * 0x01010101) >>> 24; } return c; }

/** Expand the typed tokens into groups; each group is a list of alternative prefixes (OR), groups are ANDed. */
function expand(tokens) {
  const groups = [];   // { alts: [prefixes ORed], src: the word the volunteer typed }
  for (const t of tokens) {
    if (ABBREV[t]) { for (const w of ABBREV[t]) groups.push({ alts: [w], src: t }); continue; }
    const alts = new Set([t]);
    if (SYN.has(t)) for (const w of SYN.get(t)) alts.add(w);
    if (t.length >= 4 && t.endsWith("ies")) alts.add(t.slice(0, -3) + "y");
    else if (t.length >= 6 && /(ches|shes|sses|xes|zes|oes)$/.test(t) && hasExactToken(t.slice(0, -2))) alts.add(t.slice(0, -2));   // boxes, tomatoes, dishes — only when the stem is a real word
    else if (t.length >= 6 && t.endsWith("oe") && hasExactToken(t.slice(0, -1))) alts.add(t.slice(0, -1));   // "tomatoe soup", "potatoe chips": the singular, not only the plural it is a prefix of
    else if (t.length >= 4 && t.endsWith("s")) alts.add(t.slice(0, -1));
    groups.push({ alts: [...alts], src: t });
  }
  return groups;
}

function groupBits(S, alts) {
  let acc = null;
  for (const a of alts) {
    const [lo, hi] = dictRange(S, a);
    if (hi <= lo) continue;
    const b = prefixBits(S, a);
    if (!acc) acc = b.slice(); else for (let i = 0; i < acc.length; i++) acc[i] |= b[i];
  }
  return acc;   // null when no alternative matches any token of this shard
}
function groupHeadBits(S, alts) {
  let acc = null;
  for (const a of alts) { const b = headBits(S, a); if (!b) continue; if (!acc) acc = b.slice(); else for (let i = 0; i < acc.length; i++) acc[i] |= b[i]; }
  return acc;
}

// One-edit variants of a token that exist in the dictionary as prefixes (typo tolerance).
function fuzzyAlternatives(t) {
  if (t.length < 4) return [];
  const out = new Set();
  const letters = "abcdefghijklmnopqrstuvwxyz";
  const tryAdd = (s) => { if (s && s !== t && hasAnyToken(s)) out.add(s); };
  for (let i = 0; i < t.length; i++) {
    tryAdd(t.slice(0, i) + t.slice(i + 1));                                   // deletion
    if (i < t.length - 1) tryAdd(t.slice(0, i) + t[i + 1] + t[i] + t.slice(i + 2));   // transposition
    for (const c of letters) { tryAdd(t.slice(0, i) + c + t.slice(i + 1)); tryAdd(t.slice(0, i) + c + t.slice(i)); }   // substitution, insertion
  }
  tryAdd(t + "s");
  return [...out].slice(0, 12);
}

// ---------------------------------------------------------------- spelling (owner's review, 2026-12-22)
// "peanut buter" must not lose "peanut" to keep a toy brand named Butera, and "spagetti" must not stop at the two
// listings misspelled the same way. A typed word is read as a misspelling by the numbers only: how many listings carry
// it against how many carry a word one letter away.
//   rare:  a word at most `rareMax` listings carry, one letter from a word at least `rareTimes` as common (and `minListings`),
//          also searches that word, as long as it leaves something to show with the other words typed.
//   stuck: when no listing has every word, a word at most `stuckMax` listings carry is corrected to a word at least
//          `stuckTimes` as common that frees a result, before any word is dropped.
const SPELL = { minLength: 4, rareMax: 20, rareTimes: 200, minListings: 500, stuckMax: 500, stuckTimes: 20 };
const listingCache = new Map();    // word -> listings carrying it; cleared with the pack
const postingsIn = (S, a, b) => { let n = 0; for (let i = a; i < b; i++) if (!(S.postings[i] & 0x80)) n++; return n; };   // every posting ends in a byte below 0x80
/** How many listings carry a word: as typed (a prefix, the way the search matches it) or, with `whole`, as that very
 * word. Read off the posting lists without building a bitset; the prefix count stops past `cap` (a posting is at most
 * 3 bytes, so a long list is over the cap without a scan). */
function listingsWith(word, cap = Infinity, whole = false) {
  const key = whole ? word + "\x1F=" : cap === Infinity ? word : word + "\x1F" + cap;
  let n = listingCache.get(key);
  if (n !== undefined) return n;
  n = 0;
  for (const S of db.shards) {
    if (!S) continue;
    const [lo, hi] = whole ? [lowerBoundStr(S, word), 0] : dictRange(S, word);
    if (whole) { if (lo < S.dict.length && S.dict[lo] === word) n += postingsIn(S, S.postOff[lo], S.postOff[lo + 1]); continue; }
    if (hi <= lo) continue;
    const a = S.postOff[lo], b = S.postOff[hi];
    if (b - a > 3 * cap) { n = cap + 1; break; }
    n += postingsIn(S, a, b);
    if (n > cap) break;
  }
  if (listingCache.size > 5000) listingCache.clear();
  listingCache.set(key, n);
  return n;
}
/** Words of the price list one edit from `t` that at least `min` listings carry, most common first (at most `keep`). */
function spellings(t, min, keep = 3) {
  const out = new Map();
  const letters = "abcdefghijklmnopqrstuvwxyz";
  const tryAdd = (s) => { if (s.length >= SPELL.minLength && s !== t && !out.has(s)) { const n = listingsWith(s, Infinity, true); if (n >= min) out.set(s, n); } };
  for (let i = 0; i < t.length; i++) {
    tryAdd(t.slice(0, i) + t.slice(i + 1));
    if (i < t.length - 1) tryAdd(t.slice(0, i) + t[i + 1] + t[i] + t.slice(i + 2));
    for (const c of letters) { tryAdd(t.slice(0, i) + c + t.slice(i + 1)); tryAdd(t.slice(0, i) + c + t.slice(i)); }
  }
  for (const c of letters) tryAdd(t + c);
  return [...out].sort((a, b) => b[1] - a[1]).slice(0, keep).map(([w]) => w);
}
// a word that may be read as a misspelling: typed as a plain word, long enough, not one the query vocabulary already knows
// (nor one already corrected, or already searched as the words one letter away because it matched nothing)
const correctable = (g) => g.src.length >= SPELL.minLength && /^[a-z]+$/.test(g.src) && !ABBREV[g.src] && !SYN.has(g.src) && !g.fixed && !g.guess;

function collect(bitsets, limit, mask = null, skip = null) {
  // AND all bitsets (and the mask) and collect ranks in ascending (= best-first) order
  const words = bitsets[0].length;
  const out = [];
  for (let w = 0; w < words && out.length < limit; w++) {
    let v = bitsets[0][w];
    for (let g = 1; g < bitsets.length && v; g++) v &= bitsets[g][w];
    if (mask) v &= mask[w];
    if (skip) v &= ~skip[w];
    while (v && out.length < limit) {
      const bit = v & -v;
      out.push((w << 5) + (31 - Math.clz32(bit)));
      v ^= bit;
    }
  }
  return out;
}

const UNIT_WORDS = new Set(["oz", "ounce", "ounces", "fl", "fluid", "lb", "lbs", "pound", "pounds", "ct", "cnt", "count", "pack", "pk", "pc", "pcs", "piece", "pieces", "g", "gram", "grams", "kg", "mg", "mcg", "ml", "l", "liter", "liters", "litre", "litres", "gal", "gallon", "gallons", "qt", "quart", "quarts", "pt", "pint", "pints", "each", "ea", "x", "of", "the", "and", "with", "in", "a", "can", "bag", "box", "bottle", "jar", "cup", "tub", "pouch", "package", "carton", "case", "sq", "ft", "inch", "inches", "mm", "cm"]);
const PLAIN_QUALIFIERS = new Set(["percent", "organic", "fresh", "whole", "large", "small", "medium", "jumbo", "original", "classic", "regular", "plain", "pure", "natural", "each", "loose", "family", "size", "value"]);
function numberTokens(tokens) { return tokens.filter((t) => /^\d/.test(t)).map(Number); }

function homeCategories(S, groups) {
  // for every group: the dominant category of the first matching dictionary token, 0 if unclear
  return groups.map((g) => {
    for (const a of g) { const [lo, hi] = dictRange(S, a); if (hi > lo) return S.tokCat[lo]; }
    return 0;
  });
}

// Tokenized names of recently scored items: successive keystrokes narrow the same candidates, so this makes
// scoring mostly allocation-free on a slow phone.
const tokCache = new Map();
function itemTokens(key, it) {
  let t = tokCache.get(key);
  if (!t) {
    const s = it.brand + " " + it.name;
    t = { toks: [...tokenize(s), ...joinedTokens(s)], brandToks: tokenize(it.brand), brandJoined: joinedTokens(it.brand), head: headNoun(it.name) };
    if (tokCache.size > 20000) tokCache.clear();
    tokCache.set(key, t);
  }
  return t;
}

/** A run of query tokens that is another chain's store brand ("kirkland signature", "members mark"): the brand, its store and
 * the token span, or null. The longest listed brand wins; a brand word that is the whole query is not matched, so "aldi"
 * alone still searches the list for it. */
function otherStoreBrand(tokens) {
  if (!db?.brands?.length || tokens.length < 2) return null;
  for (const b of db.brands) {
    if (b.toks.length >= tokens.length) continue;
    for (let i = 0; i + b.toks.length <= tokens.length; i++) {
      if (b.toks.every((t, k) => tokens[i + k] === t)) return { brand: b.name, store: b.store, start: i, end: i + b.toks.length };
    }
  }
  return null;
}

// ---------------------------------------------------------------- the everyday item (owner's review, 2026-12-22)
// A plain word ("green beans", "tuna", "dish soap") must lead with what a donor most likely gave: the ordinary single
// unit, on the home store's shelf, the store brand and the best-known brands first. The weights below were set on the
// published list (2.36M items) against the search gold set; docs/DECISIONS.md 2026-12-22 has the measurements.
const SHELF = { unavailable: 0.9, homeStore: 0.4, order: 1.5, core: 0.4, first: 0.8 };
// The fresh aisles (Produce, Dairy & Eggs). Walmart ships nothing from them, so its API says "Not available" of nearly
// every listing there (96% of Dairy & Eggs in the list of 2026-12-23) and the store-price refresh, which counts only an
// in-stock offer, never reaches them. That says nothing about what a donor could buy: there, "not available" is not
// counted against a listing. Before, a dozen eggs ranked under every candy egg that can be shipped (review of
// 2026-12-23, S1: "eggs" led with Reese's Pieces Eggs, "bananas" with a drink mix, "apples" with applesauce).
const FRESH_CATS = new Set([1, 2]);
const offSale = (it) => it.unavailable && !FRESH_CATS.has(it.cat);
const SHELF_STABLE_CATS = new Set([6, 7]);   // Canned & Jarred Foods; Pasta, Rice & Dry Goods
const CANS_OWN = 3;
// 1 for the first hundredth of a department (its staples: the pack's order cannot tell them apart reliably; at least its
// first 100 listings), falling by the logarithm of the rank to 0 at the department's last listing
const orderShare = (r, n) => { const top = Math.max(100, n / 100); return r <= top ? 1 : Math.log(n / r) / Math.log(n / top); };
// two query words side by side in the name: in the order typed, or the other way round ("Soap Dish" for "dish soap")
const ORDER = { typed: 0.6, reversed: 0.8 };
// the listing carries the word as typed, not only a listed synonym of it
const SYNONYM_TYPED = 1;
const sameWord = (a, b) => a === b || a === b + "s" || b === a + "s" || a === b + "es" || b === a + "es";   // a word and its plural
const PLURAL_TYPED = 0.7;
// Price and unit price against the ordinary item of the kind. Free up to `from` times the ordinary one, then `per` for
// every doubling, at most `max`; a price over the line also loses `dollars.per` for every dollar over it (what an
// over-valued donation costs is counted in dollars: a $15.82 box of coffee pods beside a $7.50 bag is further out than
// a $1.37 noodle cup beside a $0.64 one). A case of 12 at $55 beside a $1.50 can loses 4, the most; a food-service can
// at four times the price 3 to 4; a premium jar at four times the price per ounce another 0.85.
// noSize: nothing says how much it is where the others do; pack: a multipack where the single unit is the rule;
// home: the listing is shelved where most of the kind are.
// fresh: the listing is what the word names and is shelved in a fresh aisle, for a word no other aisle owns.
const TYPICAL = { minRef: 5, at: 0.25, price: { from: 1.25, per: 2, max: 3 }, dollars: { per: 0.1, max: 1 }, unit: { from: 1.5, per: 0.6, max: 1.5 }, noSize: 0.8, pack: 0.5, home: 0.5, fresh: 1.5 };
// unit index (UNIT_NAME) -> [dimension, factor]: weights in oz (1), volumes in fl oz (2), counts (3)
const UNIT_DIM = [null, [1, 1], [2, 1], [1, 16], [3, 1], [1, 0.035274], [1, 35.274], [2, 0.033814], [2, 33.814], [2, 128], [2, 32], [2, 16]];
const quantile = (a, f) => { a.sort((x, y) => x - y); return a[Math.floor(f * (a.length - 1))]; };
const over = (ratio, rule) => (ratio > rule.from ? Math.min(rule.max, rule.per * Math.log2(ratio / rule.from)) : 0);

/** The ordinary item among the listings given: the lower quartile of their price and of their unit price (per ounce,
 * fluid ounce or piece). The lower quartile, not the middle: on the shelf the basic item is outnumbered by its flavours,
 * organic and family-size variants and is the cheapest of them (canned chicken: median $28.32 because of the 12-packs,
 * lower quartile $2.72). */
function ordinaryOf(ref) {
  const unit = [0, 0, 0, 0];
  for (const d of [1, 2, 3]) {
    const of = ref.filter((x) => x.dim === d);
    if (of.length >= 3) unit[d] = quantile(of.map((x) => x.it.priceCents / x.qty), TYPICAL.at);
  }
  return { cents: quantile(ref.map((x) => x.it.priceCents), TYPICAL.at), unit, sized: ref.filter((x) => x.dim).length / ref.length, single: ref.filter((x) => x.it.pack <= 1).length / ref.length, n: ref.length };
}

/** Second pass over the scored candidates of a plain query (no number typed): a listing far above the ordinary price
 * or unit price of its kind (a case, a multipack, a food-service can, a premium jar) goes after the ordinary one.
 * The listings to go by are those that are what the query names (head noun) and can be bought today; when too few are,
 * those that are what it names, then those carrying every word. Each listing is measured against its own category when
 * that has enough of them (a dog food named "Chicken & Rice" says nothing about the price of rice), else against all. */
function everyday(scored) {
  const usable = (x) => x.it.priceCents > 0 && !x.it.retired;
  let ref = null;
  for (const pick of [(x) => x.headHit && !offSale(x.it), (x) => x.headHit, (x) => x.exactAll && !offSale(x.it), (x) => x.exactAll]) {
    const r = scored.filter((x) => usable(x) && pick(x));
    if (r.length >= TYPICAL.minRef) { ref = r; break; }
  }
  if (!ref) return;
  const all = ordinaryOf(ref), byCat = new Map();
  for (const x of ref) { const a = byCat.get(x.it.cat); if (a) a.push(x); else byCat.set(x.it.cat, [x]); }
  // where the item is shelved: the category holding the most of them ("corn" is canned corn before popping corn, "jelly"
  // the spread before petroleum jelly)
  let home = 0, most = 0;
  for (const [c, a] of byCat) { if (a.length > most) { most = a.length; home = c; } byCat.set(c, a.length >= TYPICAL.minRef ? ordinaryOf(a) : null); }
  if (most * 3 < ref.length) home = 0;        // no category holds a third of them: nowhere in particular
  // a word that names something in the fresh aisles is the fresh thing itself: eggs are eggs before candy eggs and toy
  // eggs, bananas before banana drinks, butter before peanut butter, apples before applesauce. Unless the cans own the
  // word: where the canned and dry shelves hold three times as many listings named by it ("beans", "tomatoes", "corn",
  // "peas", "tuna": what a food bank is given; on the list of 2026-12-23 every such word is past four to one, every
  // fresh one under three). Counted over every listing whose name ends on the word itself (not one that only begins
  // with it: applesauce, grapefruit), in stock or not.
  let inFresh = 0, onShelf = 0;
  for (const x of scored) { if (!x.headIs || !usable(x)) continue; if (FRESH_CATS.has(x.it.cat)) inFresh++; else if (SHELF_STABLE_CATS.has(x.it.cat)) onShelf++; }
  const fresh = inFresh > 0 && onShelf < CANS_OWN * inFresh;
  for (const x of scored) {
    const it = x.it, o = byCat.get(it.cat) || all;
    let pen = over(it.priceCents / o.cents, TYPICAL.price);
    if (pen) pen += Math.min(TYPICAL.dollars.max, TYPICAL.dollars.per * (it.priceCents - TYPICAL.price.from * o.cents) / 100);
    if (x.dim && o.unit[x.dim]) pen += over(it.priceCents / x.qty / o.unit[x.dim], TYPICAL.unit);
    else if (!x.dim && o.sized >= 0.7) pen += TYPICAL.noSize;       // nothing says how much it is, where the others do
    if (it.pack > 1 && o.single >= 0.7) pen += TYPICAL.pack;        // a multipack where the single unit is the rule
    x.s -= pen;
    if (home && it.cat === home) x.s += TYPICAL.home;
    if (fresh && x.headIs && FRESH_CATS.has(it.cat)) x.s += TYPICAL.fresh;
  }
}

function scoreCandidates(S, ranks, qTokens, groups, typed = null, ownBrandFirst = false, joined = [], brandHome = 0) {
  const nums = numberTokens(qTokens);
  const homes = homeCategories(S, groups);
  // the typed words that have listed synonyms (units aside): typed[gi] starts with the word itself
  const asTyped = typed ? typed.map((w) => { const src = w.values().next().value; return SYN.has(src) && !UNIT_WORDS.has(src) ? src : null; }) : [];
  const scored = ranks.map((r) => {
    const it = itemOf(S, r);
    const { toks, brandToks, brandJoined, head } = itemTokens(it.rank, it);
    const tokSet = new Set(toks);
    let s = 0;
    let matched = 0, exact = 0;
    for (const g of groups) {
      if (g.some((a) => tokSet.has(a))) {
        s += 2; matched++; exact++;                                                        // exact token vs prefix-only
        let tf = 0; for (const t of toks) if (g.includes(t)) tf++;                 // "Corn, Canned Corn" over "Corn Meal"
        if (tf > 1) s += 0.8;
      } else { s += 0.6; if (toks.some((t) => g.some((a) => t.startsWith(a)))) matched++; }
    }
    // coverage: how much of the item's content (brand, numbers and unit words aside) the query explains.
    // "Peanut Butter 16 oz" (2/2) beats "Peanut Butter Cookies 12 ct" (2/3) for the query "peanut butter".
    const content = toks.filter((t) => !/^\d/.test(t) && !UNIT_WORDS.has(t) && !brandToks.includes(t));
    // (a listing that is nothing but its brand, "RAGÚ · RAGU'", explains itself by half)
    s += content.length ? 1.5 * Math.min(1, matched / content.length) : 0.75;
    // the brand counts only when the query names all of it: "tomato sauce" is not a search for the Jersey Tomato brand,
    // "soy sauce" not for Soy Vay
    // brand words must be typed whole ("hot" is not the brand Hotel Doggy), except the word still being typed
    const lastG = groups.length - 1;
    const covers = (g, gi, b) => g.some((a) => a === b || (gi === lastG && b.startsWith(a)) || (b.length > 3 && a === b + "s"));
    const namesBrand = (g) => brandToks.some((b) => covers(g, 0, b)) || brandJoined.some((j) => covers(g, 0, j));
    // after another chain's brand is set aside the rest names a product, never a brand ("sweet harvest peach slices" is
    // canned peaches, not the skin-care brand Peach Slices)
    const brandNamed = brandToks.length > 0 && groups.length > 0 && namesBrand(groups[0])
      && (brandToks.every((b) => groups.some((g, gi) => covers(g, gi, b))) || brandJoined.some((j) => groups.some((g, gi) => covers(g, gi, j))));
    if (ownBrandFirst) { /* no brand credit */ }
    else if (brandNamed) s += 1.5;
    // a product line named without its maker: "oven fry" is the brand Kraft Oven Fry, the words after the company name
    else if (brandToks.length >= 3 && groups.length >= 2 && covers(groups[0], 0, brandToks[1])
        && brandToks.slice(1).every((b) => groups.some((g, gi) => covers(g, gi, b)))) s += 1.5;
    // the plain item: every word of the listing (brand, sizes and qualifiers aside) is in the query ("Organic Bananas"
    // for "bananas", "Heinz Ketchup, 20 oz" for "ketchup"), not a product made with it ("Banana Pouch")
    // (the word as typed or a listed synonym, not its singular: "Chocolate Chip" cookies are not "chocolate chips")
    if (typed && content.length && content.every((t) => PLAIN_QUALIFIERS.has(t) || typed.some((w, gi) => w.has(t) || (gi === lastG && [...w].some((x) => t.startsWith(x)))))) s += 1.2;
    // the word as typed before a listed synonym of it: "soda" is a soda before a Funko "POP", "ramen" before egg noodles
    if (typed) for (const w of asTyped) if (w && (tokSet.has(w) || tokSet.has(w + "s") || (w.endsWith("s") && tokSet.has(w.slice(0, -1))))) s += SYNONYM_TYPED;
    // a plural typed is the things themselves: "grapes" are grapes before a "Grape" drink, "oranges" before an "Orange"
    // hand cleaner (the singular in a name is mostly a flavour, a scent or a colour)
    if (typed) for (const w of typed) { const src = w.values().next().value; if (src.length > 3 && src.endsWith("s") && !src.endsWith("ss") && tokSet.has(src)) s += PLURAL_TYPED; }
    for (const j of joined) if (tokSet.has(j)) s += 1.5;   // the brand typed as two words: "red pack" is Redpack, not a Red Gold 6 pack
    for (const n of nums) { if ((it.size && Math.abs(it.size - n) < 0.01) || it.pack === n) s += 1.2; }
    s -= 0.03 * Math.max(0, toks.length - groups.length);
    // phrase proximity: query words that sit next to each other in the name are the item the volunteer means
    let first = -1, last = -1;
    for (const g of groups) { const pos = toks.findIndex((t) => g.some((a) => t.startsWith(a))); if (pos >= 0) { if (first < 0 || pos < first) first = pos; if (pos > last) last = pos; } }
    if (first >= 0 && groups.length > 1) s += 1.2 * groups.length / Math.max(groups.length, last - first + 1);
    // ... and in the order typed: "dish soap" is a soap, "Soap Dish" a dish (owner's review, 2026-12-22). A listing that
    // has two of the words the other way round and is named by the one typed first is not what the query names.
    let otherThing = false;
    for (let gi = 0; gi + 1 < groups.length; gi++) {
      const a = groups[gi], b = groups[gi + 1];
      let inOrder = false, reversed = false;
      for (let p = 0; p + 1 < toks.length && !inOrder; p++) {
        if (a.includes(toks[p]) && b.includes(toks[p + 1])) inOrder = true;
        else if (b.includes(toks[p]) && a.includes(toks[p + 1])) reversed = true;
      }
      if (inOrder) s += ORDER.typed;
      else if (reversed) { s -= ORDER.reversed; if (head && a.includes(head) && !b.includes(head)) otherThing = true; }
    }
    for (const h of homes) if (h && h === it.cat) s += 0.8;
    if (brandHome && it.cat === brandHome) s += 2;
    const headHit = !!head && !otherThing && groups.some((g) => g.some((a) => head === a || (a.length >= 4 && head.startsWith(a))));
    if (headHit) s += 1.6;
    else if (head && toks.length) s -= 0.6;          // the query's words only describe it: a diaper *bag*, a tomato *basket*
    // Walmart's own brand is the same price tier as another chain's store brand: first when the query named one, but only
    // for the item the query names, among the consumable departments other chains' store brands compete in ("giant eagle
    // pumpkin" is canned pumpkin, not Mainstays pumpkin plates; owner's food-bank photos, 2026-10-21)
    // (or carries every word: "giant eagle honey nut toasted oats" is Great Value Honey Nut Toasted Oats Cereal)
    if (it.storeBrand) s += ownBrandFirst && (headHit || exact === groups.length) && S.tier !== "more" ? 3 : 0.3;
    const aud = AUDIENCE_CATS.get(it.cat);
    // (the brand named whole: "corn" is not a search for the pet treat brand Pup Corn)
    if (aud && !qTokens.some((t) => aud.test(t)) && !brandNamed) s -= 2.5;
    if (it.retired) s -= 1.5;
    // what a donor most likely bought (owner's review, 2026-12-22): an item Walmart itself has in stock, at the home store
    // where its shelf price is known, ahead of a listing nobody can buy today; then the pack's own order, which puts the
    // store brand and the most reviewed listings first. The order counts on a log scale: the first few hundred of a
    // department are its staples, the difference between the 30,000th and the 60,000th says little. Food and essentials
    // come before durable goods that share the word, and the food bank's first department (the pack lists departments in
    // the order of data/categories.json: Food) before the others ("jelly" is grape jelly, "water" drinking water).
    if (offSale(it)) s -= SHELF.unavailable; else if (it.storePrice) s += SHELF.homeStore;
    s += SHELF.order * orderShare(r, S.N);
    if (S.tier !== "more") s += S === db.shards[0] ? SHELF.core + SHELF.first : SHELF.core;
    const u = UNIT_DIM[S.unit[r]];
    return { it, s, headHit, headIs: headHit && groups.some((g) => g.some((a) => sameWord(a, head))), exactAll: exact === groups.length, dim: u && it.size ? u[0] : 0, qty: u && it.size ? it.size * u[1] * (it.pack > 1 ? it.pack : 1) : 0 };
  });
  return scored;
}

// exact number of items matching every live group (AND of the bitsets), for the "N matches" line
function andCount(bs) {
  let n = 0;
  const w = bs[0].length;
  for (let i = 0; i < w; i++) {
    let v = bs[0][i];
    for (let k = 1; k < bs.length; k++) v &= bs[k][i];
    v = v - ((v >>> 1) & 0x55555555);
    v = (v & 0x33333333) + ((v >>> 2) & 0x33333333);
    n += (((v + (v >>> 4)) & 0x0f0f0f0f) * 0x01010101) >>> 24;
  }
  return n;
}

// the share of the items carrying a word (up to 80 sampled) whose brand is or contains it: near 1 for "redpack" or
// "stonemill", low for "rosemary"
function brandShareOf(alts) {
  let seen = 0, branded = 0;
  for (const S of db.shards) {
    if (!S || seen >= 80) continue;
    const bits = groupBits(S, alts);
    if (!bits) continue;
    for (const r of collect([bits], 80 - seen)) {
      const it = itemOf(S, r, false);
      const { brandToks, brandJoined } = itemTokens(it.rank, it);
      seen++;
      if (alts.some((a) => brandToks.includes(a) || brandJoined.includes(a))) branded++;
    }
  }
  return seen ? branded / seen : 0;
}

// the category of most (at least 60%) of the items whose brand carries every one of these words, else 0
function brandCategory(altsList) {
  const tally = new Map();
  let seen = 0;
  for (const S of db.shards) {
    if (!S || seen >= 120) continue;
    const bs = altsList.map((alts) => groupBits(S, alts));
    if (bs.some((b) => !b)) continue;
    for (const r of collect(bs, 400)) {
      if (seen >= 120) break;
      const it = itemOf(S, r, false);
      const { brandToks, brandJoined } = itemTokens(it.rank, it);
      if (!altsList.every((alts) => alts.some((a) => brandToks.includes(a) || brandJoined.includes(a)))) continue;
      seen++;
      tally.set(it.cat, (tally.get(it.cat) || 0) + 1);
    }
  }
  let best = 0, n = 0;
  for (const [c, k] of tally) if (k > n) { best = c; n = k; }
  return seen >= 2 && n / seen >= 0.6 ? best : 0;
}

/** The first `limit` results with every product once: a barcode listed twice shows its primary listing (the one a scan
 * answers with), and two listings nobody could tell apart on the screen (same brand, name, size and price under two
 * barcodes) show the better ranked. Both stay in the pack, so a scan of either barcode still finds its own row. */
function distinct(scored, limit) {
  const seenUpc = new Set(), seenLook = new Set(), out = [];
  for (const x of scored) {
    if (out.length >= limit) break;
    let it = x.it;
    if (it.upc) {
      if (seenUpc.has(it.upc)) continue;
      seenUpc.add(it.upc);
      if (!it.primary) { const p = scored.find((y) => y.it.primary && y.it.upc === it.upc); if (p) it = p.it; }
    }
    const look = `${it.brand}\x1F${it.name}\x1F${it.size}\x1F${it.unit}\x1F${it.pack}\x1F${it.priceCents}`.toLowerCase();
    if (seenLook.has(look)) continue;
    seenLook.add(look);
    out.push(it);
  }
  return out;
}

// baby food and pet food carry the same flavour words as people food ("roasted chicken rice", "sweet corn"): they rank
// first only when the query says it is for a baby or a pet, or names the item's brand (owner's food-bank photos 16-20)
const AUDIENCE_CATS = new Map([[13, /^(baby|babies|infant|toddler|newborn|puree|purees|formula|stage|kids?|diapers?|pacifiers?|teethers?|sippy)$/], [19, /^(dog|dogs|puppy|puppies|cat|cats|kitten|kittens|pet|pets|bird|fish|hamster|kibble|treats?|chews?|litter)$/]]);
const PHRASE_SYN = new Map([["bath tissue", ["toilet", "paper"]], ["bathroom tissue", ["toilet", "paper"]], ["toilet tissue", ["toilet", "paper"]],
  ["toilet paper", ["bath", "tissue"]], ["paper towel", ["kitchen", "towel"]], ["paper towels", ["kitchen", "towels"]]]);
function search(q, limit = 40) {
  const t0 = performance.now();
  let tokens = tokenize(q).filter(Boolean);
  if (!tokens.length) return { query: q, items: [], relaxed: false, fuzzy: false, corrected: [], ms: 0, total: 0 };
  // "kirkland chicken noodle soup": Walmart does not sell Costco's brand, so the brand words are set aside (named in the
  // result, never reported as "not found") and Walmart's own brand ranks first among the matches for the rest
  const other = otherStoreBrand(tokens);
  let otherBrand = null;
  if (other) { otherBrand = { brand: other.brand, store: other.store }; tokens = [...tokens.slice(0, other.start), ...tokens.slice(other.end)]; }
  const shards = db.shards.filter(Boolean);
  let groups = expand(tokens);
  // two-word names of the same thing: "bath tissue" (Kirkland, Charmin) is what Walmart's own brand calls "toilet paper"
  for (let i = 0; i + 1 < groups.length; i++) {
    const pair = PHRASE_SYN.get(groups[i].src + " " + groups[i + 1].src);
    if (pair) for (let k = 0; k < 2; k++) if (!groups[i + k].alts.includes(pair[k])) groups[i + k].alts = [...groups[i + k].alts, pair[k]];
  }
  const joined = [];
  // two typed words that are one brand word in the listings ("red pack" is Redpack, "veg all" Veg-All): the joined word
  // is an alternative of both, so an item carrying it matches the pair. Only a joined word that is mostly a brand, so
  // "all purpose" does not start matching an "allpurpose" somewhere in a name (owner's food-bank photos, 2026-10-21)
  for (let i = 0; i + 1 < groups.length; i++) {
    const a = groups[i].src, b = groups[i + 1].src, ab = a + b;
    if (a === b || /^\d/.test(a) || /^\d/.test(b) || ab.length < 5 || !hasExactToken(ab) || brandShareOf([ab]) < 0.6) continue;
    for (const g of [groups[i], groups[i + 1]]) if (!g.alts.includes(ab)) g.alts = [...g.alts, ab];
    joined.push(ab);
  }
  const matches = (g) => g.alts.some((a) => hasAnyToken(a));
  let fuzzy = false, relaxed = false;
  const dropped = [];
  // typo tolerance: a group that matches nothing in any shard gets one-edit alternatives
  if (groups.some((g) => !matches(g))) {
    // (whole words one letter away, the most common three; any prefix one letter away when there is no such word)
    groups = groups.map((g) => { if (matches(g) || /^\d/.test(g.src)) return g; const w = g.alts[0].length >= SPELL.minLength ? spellings(g.alts[0], 1) : []; return { ...g, alts: [...g.alts, ...(w.length ? w : fuzzyAlternatives(g.alts[0]))], guess: true }; });
    fuzzy = groups.some((g) => g.alts.length > 1 && matches(g) && !hasAnyToken(g.src) && !SYN.has(g.src) && !ABBREV[g.src]);   // a typo was actually corrected
  }
  const corrected = [];      // { from: the word typed, to: the word searched as well }
  const anyWith = (altsList) => shards.some((S) => { const bs = altsList.map((a) => groupBits(S, a)); return bs.every(Boolean) && collect(bs, 1).length > 0; });
  // a word hardly any listing carries, one letter from a common one ("spagetti": 2 listings, "spaghetti" 900): that word is
  // searched as well, when it leaves something to show with the other words ("peanut buter": butter, not Butera toys)
  for (let i = 0; i < groups.length; i++) {
    const g = groups[i];
    if (!correctable(g) || !matches(g)) continue;
    const n = listingsWith(g.src, SPELL.rareMax);
    if (n > SPELL.rareMax) continue;
    const others = groups.filter((o, j) => j !== i && matches(o)).map((o) => o.alts);
    const to = spellings(g.src, Math.max(SPELL.minListings, SPELL.rareTimes * n)).find((w) => anyWith([...others, [w]]));
    if (!to) continue;
    groups[i] = { ...g, alts: [...g.alts, to], fixed: true };
    corrected.push({ from: g.src, to }); fuzzy = true;
  }
  // a word that still matches nothing is dropped and named, so the result is flagged, never silently widened
  let live = [];
  for (const g of groups) { if (matches(g)) live.push(g); else if (!dropped.includes(g.src)) { dropped.push(g.src); relaxed = true; } }
  if (!live.length) return { query: q, items: [], relaxed: false, dropped, fuzzy, corrected, otherBrand, ms: performance.now() - t0, total: 0 };
  // per shard: the bitset of every live group (null: the word is not in this shard, so nothing here matches all)
  const perShard = shards.map((S) => ({ S, bits: live.map((g) => groupBits(S, g.alts)) }));
  const anyAll = (keep) => perShard.some(({ bits }) => { const bs = bits.filter((_, i) => keep(i)); return bs.every(Boolean) && collect(bs, 1).length > 0; });
  // never blank: relax one word at a time. The word dropped is the least informative one (the most common) among those
  // whose removal leaves something to show: "great value dry pinto beans" drops "dry" and keeps "pinto"; dropping the
  // rarest word, as before, threw away exactly the word that says what the item is.
  // Which word goes first (owner's food-bank photos, 2026-10-21): a number ("skinny pop 28": the 28 bags, not "pop"), then
  // a brand word, one that is mostly a brand in the listings that carry it ("stonemill rosemary", "martins apple chips",
  // "schwebels stuffing": Walmart does not carry that product of that brand, and the product is what is valued, so the
  // brand goes, not "rosemary"), then the most common word.
  const isNumber = (i) => /^\d/.test(live[i].src);
  const brandShare = (i) => brandShareOf(live[i].alts);
  const brandDropped = [];   // the alternatives of brand words set aside: what kind of item that brand makes still counts
  const drop = (pick, asBrand = false) => {
    if (asBrand) brandDropped.push(live[pick].alts);
    if (!dropped.includes(live[pick].src)) dropped.push(live[pick].src);
    live = live.filter((_, j) => j !== pick);
    for (const p of perShard) p.bits = p.bits.filter((_, j) => j !== pick);
    relaxed = true;
  };
  // before any word goes, a misspelling is corrected: of the words few listings carry, the rarest that has a far more
  // common word one letter away with which every word matches ("toilet papr" is toilet paper, not paprika without
  // "toilet"; "chiken noodle soup" keeps its noodles). A correctly spelled word is never dropped to keep a misspelled one.
  const respell = () => {
    const order = live.map((g, i) => [i, correctable(g) ? listingsWith(g.src, SPELL.stuckMax) : Infinity]).filter(([, n]) => n <= SPELL.stuckMax).sort((a, b) => a[1] - b[1]);
    for (const [i, n] of order) {
      for (const to of spellings(live[i].src, Math.max(SPELL.minListings, SPELL.stuckTimes * n))) {
        const bits = perShard.map(({ S }) => groupBits(S, [to]));
        if (!perShard.some((p, k) => { const bs = p.bits.map((b, j) => (j === i ? bits[k] : b)); return bs.every(Boolean) && collect(bs, 1).length > 0; })) continue;
        live[i] = { ...live[i], alts: [...live[i].alts, to], fixed: true };
        perShard.forEach((p, k) => { const b = p.bits[i], add = bits[k]; p.bits[i] = b && add ? b.map((v, w) => v | add[w]) : b || add; });
        corrected.push({ from: live[i].src, to }); fuzzy = true;
        return true;
      }
    }
    return false;
  };
  while (live.length > 1 && !anyAll(() => true)) {
    if (respell()) continue;
    const counts = live.map((_, i) => perShard.reduce((a, { bits }) => a + (bits[i] ? popcount(bits[i]) : 0), 0));
    const frees = live.map((_, i) => anyAll((j) => j !== i));
    const best = (ok) => { let pick = -1; for (let i = 0; i < live.length; i++) if (frees[i] && ok(i) && (pick < 0 || counts[i] > counts[pick])) pick = i; return pick; };
    let pick = best(isNumber), asBrand = false;
    // then a word no listing has as typed, or as a whole word (a misspelling nothing above could read), before any real word
    if (pick < 0) pick = best((i) => !isNumber(i) && (live[i].guess || (live[i].src.length >= SPELL.minLength && !live[i].alts.some(hasExactToken))));
    // a long description ("swanson sipping bone broth beef") keeps its brand: one word too many there is a flavour or
    // variant the brand does not make, and the brand's nearest product is the better match
    if (pick < 0 && live.length <= 4) { pick = best((i) => !isNumber(i) && brandShare(i) >= 0.35); asBrand = pick >= 0; }
    // the last word typed is usually what the item is ("gia russa spaghetti sauce" is a sauce, "martins apple chips" are
    // chips): it goes last
    if (pick < 0 && live.length <= 4) pick = best((i) => i !== live.length - 1);
    if (pick < 0) pick = best(() => true);
    // no single word frees a result: drop a brand word first (an unknown brand such as "mission pride fruit mix" or
    // "mothers maid apple sauce" shares a word with brands Walmart has), else the most common word, and go on
    if (pick < 0) {
      let b = -1;
      for (let i = 0; i < live.length; i++) if (!isNumber(i) && brandShare(i) >= 0.35 && (b < 0 || counts[i] > counts[b])) b = i;
      pick = b >= 0 ? b : counts.indexOf(Math.max(...counts));
      asBrand = b >= 0;
    }
    drop(pick, asBrand);
  }
  // the kind of item the set-aside brand makes ("mission pride fruit mix": Mission Pride is canned fruit, so the canned
  // fruit mix, not a reptile food or a trail mix): the one category holding most of the items branded with every word
  const brandHome = brandDropped.length ? brandCategory(brandDropped) : 0;
  // candidates per shard, best rank first: items that ARE what a query word names (head noun) before items that only
  // carry the word, so "bananas" reaches the fresh bananas before a thousand banana-flavoured things
  const CAND = Math.max(limit * 10, 400);
  let scored = [], total = 0;
  const alts = live.map((g) => g.alts);
  const typed = live.map((g) => new Set([g.src, ...(SYN.get(g.src) || []).filter((w) => !sameWord(w, g.src)), ...(ABBREV[g.src] ? g.alts : [])]));
  // one candidate budget shared by the shards, in proportion to their matches (each keeps a floor), so a one-letter
  // query that matches in every shard scores about CAND items in all, not CAND per shard
  const counts = perShard.map(({ bits }) => (bits.every(Boolean) ? andCount(bits) : 0));
  const sum = counts.reduce((a, b) => a + b, 0);
  const POOL = CAND, FLOOR = limit;
  perShard.forEach((p, i) => { p.n = counts[i]; p.cand = Math.min(CAND, Math.max(FLOOR, Math.ceil(POOL * counts[i] / Math.max(1, sum)))); });
  for (const { S, bits, n, cand } of perShard) {
    if (!n) continue;
    total += n;
    let heads = null;
    for (const g of live) { const h = groupHeadBits(S, g.alts); if (h) { if (!heads) heads = h; else for (let i = 0; i < heads.length; i++) heads[i] |= h[i]; } }
    // at most half the pool from head matches, the rest in plain rank order, so a word that is also a common head
    // elsewhere ("dogs" in "Coat For Dogs") cannot crowd out the item ("Hot Dogs") the rank order would have found
    let ranks = heads ? collect(bits, cand >> 1, heads) : [];
    if (ranks.length < cand) {
      const seen = new Set(ranks);
      for (const r of collect(bits, cand)) { if (ranks.length >= cand) break; if (!seen.has(r)) ranks.push(r); }
    }
    scored = scored.concat(scoreCandidates(S, ranks, tokens, alts, typed, !!otherBrand, joined, brandHome));
  }
  // a number typed (a size, a count) says which one is meant: only a plain query is ranked toward the typical item
  if (!tokens.some((t) => /^\d/.test(t))) everyday(scored);
  if (globalThis.SFB_SCORE_DEBUG) for (const x of scored) x.it._score = Math.round(x.s * 100) / 100;
  scored.sort((a, b) => b.s - a.s || a.it.rank - b.it.rank);
  const items = distinct(scored, limit);
  // a word that matched nothing as typed was searched as the words one letter away: those the results carry are named,
  // in the order they first appear
  for (const g of live) {
    if (!g.guess || !items.length) continue;
    const whole = [], begun = new Map();      // the words searched instead that the results carry: as a word, or only as the start of one
    for (const it of items) {
      const { toks } = itemTokens(it.rank, it);
      for (const a of g.alts.slice(1)) {
        if (toks.includes(a)) { if (!whole.includes(a)) whole.push(a); } else if (!begun.has(a)) { const t = toks.find((x) => x.startsWith(a)); if (t) begun.set(a, t); }
      }
    }
    // one name for one word: "peanut" covers "peanuts"; "kleen" is only the start of the "kleenex" the results carry
    const names = whole.filter((w) => !whole.some((o) => o !== w && w.startsWith(o)));
    for (const [a, t] of begun) if (!whole.includes(a) && !names.some((w) => w.startsWith(a) || a.startsWith(w))) names.push(hasExactToken(t) ? t : a);
    for (const to of names.slice(0, 3)) corrected.push({ from: g.src, to });
  }
  return { query: q, items, relaxed, dropped, fuzzy, corrected: corrected.filter((c) => !dropped.includes(c.from)), otherBrand, total, ms: Math.round((performance.now() - t0) * 100) / 100 };
}

// ---------------------------------------------------------------- other sizes
// The same product in its other sizes and counts (a single bar, the 8, 16 and 40 count boxes): the brand's items in the
// same department whose names, brand words and quantities aside, mostly agree with this one. Owner, 2026-10-21: "for a
// box in bulk such as Rice Krispies ... the different sizes and variations they can come in - individual, box - count of".
const FILLER = new Set(["kids", "snack", "snacks", "new", "value", "size", "family", "pack", "packs", "variety", "bulk", "per", "for"]);
function nameWords(it, brandToks) {
  const out = new Set();
  for (const t of tokenize(it.name)) if (!/^\d/.test(t) && t.length > 1 && !UNIT_WORDS.has(t) && !FILLER.has(t) && !brandToks.includes(t)) out.add(t.endsWith("s") && t.length > 3 ? t.slice(0, -1) : t);
  return out;
}
const BUNDLE_RX = /^\(\d+ pack\)/i;
function sizesOf(g, limit = 8) {
  const me = item(g, false);
  if (!me || !me.brand) return [];
  const [si] = splitGid(Number(g));
  const S = db.shards[si];
  const brandToks = tokenize(me.brand).filter((t) => !UNIT_WORDS.has(t));
  if (!brandToks.length) return [];
  let bits = null;
  for (const t of brandToks) { const b = groupBits(S, [t]); if (!b) return []; if (!bits) bits = b.slice(); else for (let i = 0; i < bits.length; i++) bits[i] &= b[i]; }
  const mine = nameWords(me, brandToks);
  // a big brand (Great Value) narrows to the listings carrying this one's rarest word as well
  if (andCount([bits]) > 600 && mine.size) {
    let rare = null, rareN = Infinity;
    for (const w of mine) { const b = groupBits(S, [w]); if (!b) continue; const n = andCount([bits, b]); if (n > 0 && n < rareN) { rare = b; rareN = n; } }
    if (rare) bits = bits.map((v, i) => v & rare[i]);
  }
  const brandKey = me.brand.toLowerCase();
  const qty = (it) => (it.size || 0) * (it.unit === "lb" ? 16 : it.unit === "gal" ? 128 : it.unit === "qt" ? 32 : it.unit === "pt" ? 16 : 1);
  const sig = (it) => `${Math.round(qty(it) * 100)}|${it.unit}|${it.pieces}`;
  const seen = new Set([sig(me)]);
  const out = [];
  for (const r of collect([bits], 600)) {
    const it = itemOf(S, r, false);
    if (it.rank === me.rank || it.cat !== me.cat || it.brand.toLowerCase() !== brandKey || it.retired || it.placeholder || it.priceCents == null) continue;
    if (it.packListing || BUNDLE_RX.test(it.name)) continue;      // a "(6 pack)" bundle of the same size is not another size
    const w = nameWords(it, brandToks);
    let both = 0; for (const x of w) if (mine.has(x)) both++;
    const sim = w.size + mine.size ? (2 * both) / (w.size + mine.size) : 1;
    if (sim < 0.6) continue;
    const k = sig(it);
    if (seen.has(k)) continue;           // one listing per size and count: the best ranked
    seen.add(k);
    out.push({ it, sim });
  }
  // the closest wording (same flavour) and the best sellers kept, then shown smallest to largest
  out.sort((a, b) => b.sim - a.sim || a.it.rank - b.it.rank);
  // shown by count (the single first, then the 8, 16, 40 count boxes), then by size
  return out.slice(0, limit).map((x) => x.it).sort((a, b) => a.pieces - b.pieces || (qty(a) || 0) - (qty(b) || 0));
}

// ---------------------------------------------------------------- messages
self.onmessage = async (e) => {
  const m = e.data;
  try {
    switch (m.type) {
      case "load": { const stats = await load(m); postMessage({ type: "ready", id: m.id, stats }); break; }
      case "search": { postMessage({ type: "result", id: m.id, result: db ? search(m.q, m.limit) : { query: m.q, items: [], notReady: true } }); break; }
      case "upc": { postMessage({ type: "result", id: m.id, result: db ? { items: lookupUpc(m.key), equivalent: lookupEquivalent(m.key) } : { notReady: true } }); break; }
      case "plu": { postMessage({ type: "result", id: m.id, result: db ? lookupPlu(m.code) : { notReady: true } }); break; }
      case "item": { postMessage({ type: "result", id: m.id, result: db ? item(m.rank) : null }); break; }
      case "sizes": { postMessage({ type: "result", id: m.id, result: db ? sizesOf(m.rank, m.limit) : [] }); break; }
      case "unload": { db = null; loaded.clear(); tokCache.clear(); listingCache.clear(); postMessage({ type: "result", id: m.id, result: true }); break; }
      default: postMessage({ type: "error", id: m.id, error: "unknown message " + m.type });
    }
  } catch (err) {
    postMessage({ type: "error", id: m.id, error: String(err && err.stack || err) });
  }
};

// for tools/search-harness.mjs (Node: tests and the gold search set); a module worker ignores exports
export { load, search, lookupUpc, lookupEquivalent, lookupPlu, item, sizesOf };
