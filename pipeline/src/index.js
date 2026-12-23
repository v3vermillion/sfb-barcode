// sfb-pipeline — signs Walmart I/O Affiliate API requests.
// Secrets (Cloudflare): WM_PRIVATE_KEY, WM_CONSUMER_ID, ADMIN_TOKEN. Var: WM_KEY_VERSION.

const API = "https://developer.api.walmart.com/api-proxy/service/affil/product/v2";

function pemToDer(pem) {
  const b64 = pem
    .replace(/\\n/g, "\n")
    .replace(/-----BEGIN [^-]+-----/, "")
    .replace(/-----END [^-]+-----/, "")
    .replace(/\s+/g, "");
  const bin = atob(b64);
  const out = new Uint8Array(bin.length);
  for (let i = 0; i < bin.length; i++) out[i] = bin.charCodeAt(i);
  return out.buffer;
}

let cachedKey = null;
async function privateKey(env) {
  if (!cachedKey) {
    cachedKey = await crypto.subtle.importKey(
      "pkcs8", pemToDer(env.WM_PRIVATE_KEY),
      { name: "RSASSA-PKCS1-v1_5", hash: "SHA-256" }, false, ["sign"]);
  }
  return cachedKey;
}

async function walmartHeaders(env) {
  const ts = Date.now().toString();
  const ver = env.WM_KEY_VERSION || "1";
  const toSign = `${env.WM_CONSUMER_ID}\n${ts}\n${ver}\n`;
  const sig = await crypto.subtle.sign("RSASSA-PKCS1-v1_5", await privateKey(env), new TextEncoder().encode(toSign));
  return {
    "WM_CONSUMER.ID": env.WM_CONSUMER_ID,
    "WM_CONSUMER.INTIMESTAMP": ts,
    "WM_SEC.KEY_VERSION": ver,
    "WM_SEC.AUTH_SIGNATURE": btoa(String.fromCharCode(...new Uint8Array(sig))),
    "Accept": "application/json",
  };
}

const HOST = "https://developer.api.walmart.com";

// Accepts "/taxonomy", "/paginated/items?...", "/api-proxy/...", or a full URL (nextPage formats vary).
function walmartUrl(pathOrUrl) {
  if (/^https?:\/\//.test(pathOrUrl)) return pathOrUrl;
  if (pathOrUrl.startsWith("/api-proxy/")) return HOST + pathOrUrl;
  return API + pathOrUrl;
}

export async function walmartGet(env, pathOrUrl) {
  const res = await fetch(walmartUrl(pathOrUrl), { headers: await walmartHeaders(env) });
  const body = await res.text();
  return { status: res.status, body };
}

// Every Walmart request this Worker makes is counted first, and refused once its share of Walmart's daily limit is used.
// Walmart's terms allow 5,000 calls a day on the key; the pipeline keeps to 4,500 in any 24 hours and leaves 500 to this
// Worker (crawler/quota.py, data/schedule.json walmart_calls.reserve). WM_DAILY_RESERVE (wrangler.toml, default 500) is
// that share: the calls of the current UTC hour and the 24 before it never pass it (the pipeline counts the same way).
// One Durable Object request per Walmart call (class Learned, table `calls`: a count per UTC hour, kept 45 days); an
// answer from the edge cache is not a call and is not counted. Without the binding, or when the count cannot be made,
// no call is made (it fails closed). GET /v1/calls shows the counts.
export const callReserve = (env) => { const v = String(env.WM_DAILY_RESERVE ?? ""); return /^\d{1,4}$/.test(v) && Number(v) <= 5000 ? Number(v) : 500; };
export async function spendCall(env) {
  if (!env.LEARNED) return { ok: false, reason: "not configured" };
  try { return await (await learnedCall(env, "/spend", { method: "POST", body: JSON.stringify({ limit: callReserve(env) }) })).json(); }
  catch (e) { return { ok: false, reason: "count unavailable" }; }
}
// The token-gated routes' Walmart call: counted like the live check's; at the limit they get a 429 of this Worker's own.
async function walmartCounted(env, pathOrUrl) {
  const spent = await spendCall(env);
  if (!spent.ok) return { status: 429, body: JSON.stringify({ error: "this Worker's share of Walmart's daily call limit is used, or its count is unavailable; no call was made", ...spent }) };
  return walmartGet(env, pathOrUrl);
}

// Compact view of one item: every field we might need for the schema, nothing else.
function summarizeItem(it) {
  return {
    itemId: it.itemId, parentItemId: it.parentItemId, upc: it.upc,
    name: it.name, brandName: it.brandName, size: it.size,
    salePrice: it.salePrice, msrp: it.msrp, offerType: it.offerType, marketplace: it.marketplace,
    sellerInfo: it.sellerInfo, availableOnline: it.availableOnline, stock: it.stock,
    categoryPath: it.categoryPath, categoryNode: it.categoryNode,
  };
}

const json = (obj, status = 200) =>
  new Response(JSON.stringify(obj, null, 2), { status, headers: { "content-type": "application/json" } });

// ---------------------------------------------------------------------------------------------
// Public live price check for the app: GET /v1/price/<gtin>
// No admin token (the app has none). Guarded by: strict GTIN validation, a Cloudflare rate limit binding
// (per client IP, see wrangler.toml [[ratelimits]]), a 6-hour edge cache per GTIN, and a tight CORS policy
// (GET only, no credentials). Applies the same Walmart-sold-only rule as crawler/normalize.py.

const PRICE_TTL_SECONDS = 6 * 60 * 60;
const THROTTLE_TTL_SECONDS = 60;          // how long a Walmart 429/5xx answer is remembered so the shared key is not hammered
const CORS = {
  "access-control-allow-origin": "*",
  "access-control-allow-methods": "GET, POST, OPTIONS",
  "access-control-allow-headers": "accept, content-type",
  "access-control-max-age": "86400",
  "vary": "origin",
};
const pub = (obj, status = 200, extra = {}) =>
  new Response(JSON.stringify(obj), { status, headers: { "content-type": "application/json", "cache-control": "no-store", ...CORS, ...extra } });

function gs1CheckDigit(body) {
  let sum = 0;
  for (let i = 0; i < body.length; i++) sum += Number(body[body.length - 1 - i]) * (i % 2 === 0 ? 3 : 1);
  return (10 - (sum % 10)) % 10;
}

// Accept 8/12/13/14 digit codes; return the 14-digit GTIN or null. Store labels (prefix 2) and PLUs are not Walmart items.
function parseGtin(raw) {
  const d = String(raw || "").replace(/\D/g, "");
  if (![8, 12, 13, 14].includes(d.length)) return null;
  if (gs1CheckDigit(d.slice(0, -1)) !== Number(d.at(-1))) return null;
  const g14 = d.padStart(14, "0");
  if (/^0{14}$/.test(g14)) return null;
  const upcA = g14.replace(/^0+(?=\d{12}$)/, "");
  if (upcA.length === 12 && upcA[0] === "2") return null;
  return g14;
}

function walmartSold(it) {
  if (it.marketplace === true) return false;
  const seller = (it.sellerInfo || "").trim().toLowerCase();
  if (seller && seller !== "walmart.com") return false;
  return typeof it.salePrice === "number" && it.salePrice > 0;
}

// Two limits guard the shared Walmart key: per caller (30/min per IP) and in aggregate (20 Walmart calls/min
// across everyone), both charged only when a Walmart call is actually about to be made. A deploy without the
// bindings fails closed: the route answers 503 rather than serving the key without a cap.
async function rateLimited(env, req) {
  if (!env.PRICE_LIMITER || !env.PRICE_GLOBAL_LIMITER) return env.ALLOW_UNLIMITED_DEV === "1" ? false : "not configured";
  const ip = req.headers.get("cf-connecting-ip") || "unknown";
  const per = await env.PRICE_LIMITER.limit({ key: ip });
  if (!per.success) return "rate limited";
  const all = await env.PRICE_GLOBAL_LIMITER.limit({ key: "walmart" });
  if (!all.success) return "rate limited";
  return false;
}

async function livePrice(req, env, ctx, gtinRaw) {
  if (req.method === "OPTIONS") return new Response(null, { status: 204, headers: CORS });
  if (req.method !== "GET") return pub({ ok: false, reason: "method" }, 405);
  const gtin = parseGtin(gtinRaw);
  if (!gtin) return pub({ ok: false, reason: "not a product barcode" }, 400);

  // Edge cache keyed by GTIN only (never by client), so one Walmart call serves every volunteer for 6 hours.
  // Hits are answered before any rate limit is charged, and are never cached again by the phone.
  const cache = caches.default;
  // v2: answers carry the store's own price (STORE_ID); v1 entries held Walmart.com's and are never read again
  const cacheKey = new Request(`https://cache.sfb-valuation.internal/v2/price/${gtin}`, { method: "GET" });
  const hit = await cache.match(cacheKey);
  if (hit) {
    const h = new Headers(hit.headers);
    h.set("x-cache", "hit"); h.set("cache-control", "no-store");
    for (const [k, v] of Object.entries(CORS)) h.set(k, v);
    return new Response(hit.body, { status: hit.status, headers: h });
  }

  const limited = await rateLimited(env, req);
  if (limited === "not configured") return pub({ ok: false, reason: "not configured" }, 503, { "retry-after": "300" });
  if (limited) return pub({ ok: false, reason: "rate limited" }, 429, { "retry-after": "60" });
  if (!env.WM_PRIVATE_KEY || !env.WM_CONSUMER_ID) return pub({ ok: false, reason: "not configured" }, 503, { "retry-after": "300" });

  let payload, status = 200, ttl = PRICE_TTL_SECONDS;
  try {
    // UPC-A (12 digits, also when scanned as a 0-prefixed EAN-13) uses the upc parameter; everything else the 14-digit gtin.
    const raw = String(gtinRaw).replace(/\D/g, "");
    const upcA = gtin.replace(/^0+(?=\d{12}$)/, "");
    // STORE_ID (wrangler.toml): Walmart answers with that store's own shelf price and stock (the app's offline prices
    // are the same store's, data/store.json)
    const store = /^\d{1,6}$/.test(String(env.STORE_ID || "")) ? String(env.STORE_ID) : null;
    const path = (upcA.length === 12 && (raw.length === 12 || raw.length === 13) ? `/items?upc=${upcA}` : `/items?gtin=${gtin}`)
      + (store ? `&storeId=${store}` : "");
    // counted, and not made once this Worker's share of Walmart's daily limit is used: the app then shows its saved price
    // ("Live price check unavailable"), exactly as for the per-minute limits; nothing is cached, so the check works
    // again by itself as the day's calls age out
    const spent = await spendCall(env);
    if (!spent.ok) return spent.reason === "not configured" ? pub({ ok: false, reason: "not configured" }, 503, { "retry-after": "300" }) : pub({ ok: false, reason: "rate limited", daily: true }, 429, { "retry-after": "3600" });
    const r = await walmartGet(env, path);
    // Walmart says "no such barcode" as HTTP 400 with error 4023 "UPC not found" / 4037 "GTIN not found" (probed
    // 2026-10-23), not 404: a barcode it does not list (another chain's store brand) is a plain "not found", never an outage
    if (r.status === 404 || (r.status === 400 && /\b(?:UPC|GTIN) not found\b/i.test(r.body))) payload = { ok: false, reason: "not found", gtin };
    else if (r.status === 429 || r.status >= 500) { status = 503; ttl = THROTTLE_TTL_SECONDS; payload = { ok: false, reason: "walmart unavailable", gtin }; }
    else if (r.status !== 200) { status = 502; payload = { ok: false, reason: "walmart unavailable", gtin }; }
    else {
      const d = JSON.parse(r.body);
      // a plain listing before a "(N pack)" bundle listing of the same barcode: the bundle's price is for N units
      const isBundle = (l) => /^\s*\(\s*\d+\s*-?\s*(?:pack|pk)\s*\)/i.test(l.name || "");
      const items = (d.items || []).filter(walmartSold).sort((a, b) => Number(isBundle(a)) - Number(isBundle(b)));
      if (!items.length) payload = { ok: false, reason: (d.items || []).length ? "not sold by walmart" : "not found", gtin };
      else {
        const it = items[0];
        payload = {
          ok: true, gtin, itemId: it.itemId, upc: it.upc || null, name: it.name || null, brand: it.brandName || null, size: it.size || null,
          price: it.salePrice, offer: it.offerType || null, stock: it.stock || null, online: it.availableOnline ?? null,
          storeId: store, priceSource: store ? "store" : "online",
          // every Walmart-sold listing for the barcode, so the app can compare with the listing it is showing
          listings: items.map((l) => ({ itemId: l.itemId, price: l.salePrice, name: l.name || null, size: l.size || null, stock: l.stock || null })),
          checkedAt: new Date().toISOString(),
        };
      }
    }
  } catch (e) {
    status = 503; ttl = THROTTLE_TTL_SECONDS; payload = { ok: false, reason: "walmart unavailable", gtin };
  }
  const res = pub(payload, status, status === 503 ? { "retry-after": "30" } : {});
  if (status === 200 || status === 503) {
    // positive answers are kept for 6 hours; a throttled/failed Walmart call for 1 minute, so a throttled key is not hammered
    const toCache = new Response(JSON.stringify(payload), { status, headers: { "content-type": "application/json", "cache-control": `public, max-age=${ttl}`, ...(status === 503 ? { "retry-after": "30" } : {}) } });
    ctx.waitUntil(cache.put(cacheKey, toCache));
    res.headers.set("x-cache", "miss");
  }
  return res;
}

// ---------------------------------------------------------------------------------------------------------------------
// Unknown barcodes and shared matches: POST|GET /v1/unknown, POST|GET /v1/learned (docs/DECISIONS.md 2026-12-22).
//
//  * A barcode a phone finds nowhere is reported here, the number only (POST /v1/unknown). Once a day the pipeline reads
//    the waiting barcodes (GET /v1/unknown: numbers and counts, no credential), looks each one up (the published price
//    list, Walmart by barcode, USDA, Open Food Facts: crawler/lookup.py) and publishes what it found as a small public
//    log on the data-store branch. This Worker's cron reads that log (sync below) and every phone gets the answers with
//    GET /v1/learned. The pipeline never writes here, so there is no shared secret.
//  * A volunteer's match (barcode -> the Walmart item chosen by a name search, POST /v1/learned) is a vote from one
//    phone. It no longer spreads at once. It spreads when the pipeline found that it agrees with the barcode's product
//    name from those sources; when a source knows the barcode and the match disagrees, the source's answer spreads
//    instead; when no source knows the barcode, it spreads once a second, different phone made the same match.
//    Phones are told apart by `tag`: the app hashes a random number it made once together with the barcode, so a tag
//    means nothing outside its barcode and nothing here identifies a phone or a person.
//  * A tag is not a proof of a phone: nobody signs in, so anyone can send two. What limits the harm (not a proof, a
//    known limit: docs/DECISIONS.md 2026-12-22): a second vote counts toward "two volunteers" only VOTE_GAP_MS after
//    the first; VOTES_PER_GTIN phones are remembered for a barcode and a further one is refused, never an earlier one
//    pushed out; a match that spread on two volunteers' word is replaced only by an answer of the pipeline, never by
//    more votes; and it only ever shows for a barcode that is not in the phone's own price list (the phone's list and
//    its own match always come first).
//
// One SQLite-backed Durable Object holds everything (the kind the Workers Free plan allows; created by the migration in
// wrangler.toml, tables by the constructor). What a day can cost is bounded whatever callers do (limits read
// 2026-12-22: 100,000 requests, 5 million rows read and 100,000 rows written a day, 5 GB stored; past a limit
// Cloudflare refuses the operation, it never bills, and the routes then answer 503):
//  * every table has a row cap (the *_MAX constants: the oldest rows go, found through an index on the time column),
//    and the row counts are kept in `meta`, so no request counts or reads a table through;
//  * at most DAY_NEW_UNKNOWN new barcodes and DAY_VOTES votes are written in one UTC day (429 beyond), a stored
//    barcode's count rises at most once a UTC day, and reports and votes are each held to 20 a minute over all callers;
//  * the lists are built at most once a minute (GET /v1/unknown, from two indexes, LIST_MAX + MATCH_VOTES_MAX rows) and
//    once in 15 minutes (GET /v1/learned), kept as text in `meta`, and not dropped by writes;
//  * a cron tick applies at most APPLY_PER_SYNC answers.
// The arithmetic is in docs/DECISIONS.md 2026-12-22 ("Cost"). The class uses the plain Durable Object interface
// (constructor + fetch), so this module also loads in Node for the tests.

const TITLE_MAX = 120;
const UNKNOWN_MAX = 5000;        // barcodes waiting for a lookup, or looked up and found nowhere
const VOTES_MAX = 5000;          // volunteers' matches, one per phone and barcode
const VOTES_PER_GTIN = 6;        // phones remembered for one barcode: a seventh is refused, none is pushed out
const ANSWERS_MAX = 5000;        // the pipeline's answers
const SPREAD_MAX = 5000;         // what phones are given
const BATCH_MAX = 20;            // barcodes in one POST /v1/unknown
const LIST_MAX = 300;            // waiting barcodes GET /v1/unknown returns, oldest first (the daily lookup takes 300 a run)
const MATCH_VOTES_MAX = 100;     // unjudged votes GET /v1/unknown reads for its matches, oldest first
const DAY_NEW_UNKNOWN = 2000;    // new barcodes stored in one UTC day, whoever sends them
const DAY_VOTES = 2000;          // votes written in one UTC day, whoever sends them
const VOTE_GAP_MS = 10 * 60000;  // a later vote counts toward "two volunteers" only this long after the first one
const APPLY_PER_SYNC = 60;       // answers taken from the pipeline's log in one cron tick
const SWEEP_PER_SYNC = 200;      // answers of an earlier log removed in one cron tick
const GRACE_PER_SYNC = 50;       // barcodes looked at by the hourly sweep
const PAGE_MAX = 500;            // the most records a page of the log may hold
const GRACE_MS = 3 * 86400000;   // no answer from the pipeline for this long: two phones agreeing is enough
const SYNC_FETCH_MS = 8000;
const UNKNOWN_TTL_MS = 60000;    // GET /v1/unknown is built at most once a minute, whatever is written meanwhile
const LIST_TTL_MS = 15 * 60000;  // GET /v1/learned is built at most once in 15 minutes (phones ask every 15)
const PART_CHARS = 400000;       // the stored list is kept in rows of this many characters (a row may hold 2 MB)
const CALLS_KEEP_DAYS = 45;      // hours of Walmart call counts kept (one row an hour: 1,080 rows at most)
const CALLS_WINDOW_HOURS = 24;   // "a day" for the call limit: the current UTC hour and the 24 before it
const hourKey = (ms) => new Date(ms).toISOString().slice(0, 13);     // "2026-12-22T14"
const dayKey = (ms) => new Date(ms).toISOString().slice(0, 10);      // "2026-12-22"
const TWO = "two volunteers";
const SCHEMA = 2;                // the shape of the object's tables (Learned's constructor brings an older one up to it, in place)

const clip = (v, n) => String(v ?? "").replace(/\s+/g, " ").trim().slice(0, n);
const isGtin14 = (v) => typeof v === "string" && /^\d{14}$/.test(v);
const upcList = (v) => (Array.isArray(v) ? v : []).map(String).filter((u) => /^\d{8,14}$/.test(u)).slice(0, 2 * VOTES_PER_GTIN);

// One record of the pipeline's log -> what is kept (known fields only, clipped), or null when it is not well formed.
export function cleanAnswer(rec) {
  if (!rec || !isGtin14(rec.gtin)) return null;
  const src = clip(rec.src, 24), at = clip(rec.at, 10);
  if (rec.kind === "gone") return { gtin: rec.gtin, kind: "gone" };
  if (rec.kind === "none") return { gtin: rec.gtin, kind: "none", retry: rec.retry !== false };
  const judged = { agree: upcList(rec.agree), disagree: upcList(rec.disagree) };
  if (rec.kind === "item") {
    const upc = String(rec.upc || "");
    if (!/^\d{8,14}$/.test(upc)) return null;
    return { gtin: rec.gtin, kind: "item", src, upc, id: Number(rec.id) || 0, title: clip(rec.title, TITLE_MAX), at, ...judged };
  }
  const named = { brand: clip(rec.brand, 60), name: clip(rec.name, TITLE_MAX), quantity: clip(rec.quantity, 40) };
  if (!named.name) return null;
  if (rec.kind === "name") return { gtin: rec.gtin, kind: "name", src, ...named, at, ...judged };
  if (rec.kind === "equiv") {
    const est = Math.round(Number(rec.est));
    if (!(est > 0)) return null;
    const basis = /^\d{8,14}$/.test(String(rec.basis || "")) ? String(rec.basis) : null;
    return { gtin: rec.gtin, kind: "equiv", src, ...named, est, conf: ["high", "medium", "low"].includes(rec.conf) ? rec.conf : "low",
      tier: rec.tier === true, basis, basis_id: Number(rec.basis_id) || 0, at, ...judged };
  }
  return null;
}

// The phones' votes for one barcode, by Walmart item: [{upc, n, q, at, title}] from rows [{upc, title, at}] in the order
// they were made. `n` is every phone; `q` counts toward "two volunteers": the first vote for the item, and each later
// one made at least VOTE_GAP_MS after it. Two volunteers rarely match the same unknown item within minutes of each
// other, a script that sends two tags does: the gap is a speed bump for that, not a proof of two people.
export function tally(rows) {
  const by = new Map();
  for (const v of [...rows].sort((a, b) => a.at - b.at)) {
    const g = by.get(v.upc);
    if (!g) by.set(v.upc, { upc: v.upc, n: 1, q: 1, first: v.at, at: v.at, title: v.title });
    else { g.n += 1; if (v.at - g.first >= VOTE_GAP_MS) g.q += 1; g.at = v.at; g.title = v.title; }   // the newest vote's title and time
  }
  return [...by.values()].sort((a, b) => b.q - a.q || b.n - a.n || b.at - a.at);
}

// What phones are given for one barcode, or null: the pipeline's answer `a` (a cleaned record or null), the phones'
// votes (tally() above), `waited` (the oldest vote is older than GRACE_MS) and `held`: the match that already spread for
// this barcode on two volunteers' word. Such a match is replaced only by an answer of the pipeline that names the
// product (or by the Undo of one of its own phones, Learned.vote), never by more votes: whoever can send two tags could
// otherwise overturn what two real volunteers agreed on.
export function spreadOf(gtin, a, votes, waited = false, held = null) {
  if (a && a.kind === "item") return { gtin, kind: "item", upc: a.upc, id: a.id, title: a.title, why: a.src, at: a.at };
  if (a && (a.kind === "equiv" || a.kind === "name")) {
    const ok = votes.find((v) => a.agree.includes(v.upc));
    if (ok) return { gtin, kind: "match", upc: ok.upc, title: ok.title, why: a.src, at: ok.at };
    if (a.kind === "equiv") return { gtin, kind: "equiv", src: a.src, brand: a.brand, name: a.name, quantity: a.quantity, est: a.est, conf: a.conf, tier: a.tier, basis: a.basis, basis_id: a.basis_id, at: a.at };
    return { gtin, kind: "name", src: a.src, brand: a.brand, name: a.name, quantity: a.quantity };
  }
  if (held) return held;
  if ((a && a.kind === "none") || (!a && waited)) {
    const [top, next] = votes;
    if (top && top.q >= 2 && (!next || next.q < top.q)) return { gtin, kind: "match", upc: top.upc, title: top.title, why: TWO, at: top.at };
  }
  return null;
}

export class Learned {
  constructor(state, env) {
    this.sql = state.storage.sql;
    this.t = null;           // the tally: rows in `unknown` and `votes`, and what was written today (meta "tally")
    this.ver = null;         // the version of what phones are given (meta "version")
    this.cache = {};         // the lists as JSON text; each is also kept in `meta`, so a restart of the object costs no scan
    // The tables are made, and brought to today's shape, in place: a table or column that is missing is added, an index
    // is created if it is not there, and nothing is ever dropped, so an object that already holds rows keeps every one
    // of them through a deploy. `meta` "schema" says which shape the object has, so a start costs one row once it is
    // current.
    const x = (q) => this.sql.exec(q);
    x("CREATE TABLE IF NOT EXISTS meta (k TEXT PRIMARY KEY, v TEXT NOT NULL) WITHOUT ROWID");
    if (Number(this.meta("schema", "0")) >= SCHEMA) return;
    x("CREATE TABLE IF NOT EXISTS unknown (gtin TEXT PRIMARY KEY, n INTEGER NOT NULL DEFAULT 1, first INTEGER NOT NULL, last INTEGER NOT NULL, state TEXT NOT NULL DEFAULT 'waiting') WITHOUT ROWID");
    x("CREATE TABLE IF NOT EXISTS votes (gtin TEXT NOT NULL, tag TEXT NOT NULL, upc TEXT NOT NULL, title TEXT NOT NULL DEFAULT '', at INTEGER NOT NULL, open INTEGER NOT NULL DEFAULT 1, PRIMARY KEY (gtin, tag)) WITHOUT ROWID");
    x("CREATE TABLE IF NOT EXISTS answers (gtin TEXT PRIMARY KEY, kind TEXT NOT NULL, body TEXT NOT NULL, gen INTEGER NOT NULL, at INTEGER NOT NULL) WITHOUT ROWID");
    x("CREATE TABLE IF NOT EXISTS spread (gtin TEXT PRIMARY KEY, kind TEXT NOT NULL, body TEXT NOT NULL, at INTEGER NOT NULL) WITHOUT ROWID");
    x("CREATE TABLE IF NOT EXISTS calls (hour TEXT PRIMARY KEY, n INTEGER NOT NULL DEFAULT 0) WITHOUT ROWID");
    // a votes table made before `open` existed (open = 1: no source has judged this match yet)
    const made = this.rows("SELECT sql FROM sqlite_master WHERE type = 'table' AND name = 'votes'")[0];
    const older = Boolean(made) && !/\bopen\b/.test(String(made.sql));
    if (older) x("ALTER TABLE votes ADD COLUMN open INTEGER NOT NULL DEFAULT 1");
    // nothing on the path of a request reads a whole table: the caps, the lists and the sweeps go by these
    x("CREATE INDEX IF NOT EXISTS unknown_last ON unknown (last)");
    x("CREATE INDEX IF NOT EXISTS unknown_wait ON unknown (state, first)");
    x("CREATE INDEX IF NOT EXISTS votes_at ON votes (at)");
    x("CREATE INDEX IF NOT EXISTS votes_open ON votes (at, upc) WHERE open = 1");
    x("CREATE INDEX IF NOT EXISTS answers_at ON answers (at)");
    x("CREATE INDEX IF NOT EXISTS spread_at ON spread (at)");
    // The table of the first version (2026-10-20: one standing match per barcode, shared at once). Its rows become one
    // vote each from an unnamed phone, so none of them spreads before a source or a second phone confirms it. The
    // table itself is left where it is (it is read this once and never again).
    if (!this.meta("learned_moved") && this.rows("SELECT name FROM sqlite_master WHERE type = 'table' AND name = 'learned'").length) {
      x("INSERT OR IGNORE INTO votes (gtin, tag, upc, title, at) SELECT gtin, '', upc, title, at FROM learned");
      this.setMeta("learned_moved", "1");
    }
    if (older) {          // once: the votes a source judged before `open` existed are not offered to the lookup again
      for (const v of this.rows("SELECT v.gtin AS gtin, v.tag AS tag, v.upc AS upc, a.body AS body FROM votes v JOIN answers a ON a.gtin = v.gtin")) {
        let a = null;
        try { a = JSON.parse(v.body); } catch { /* an answer that cannot be read judges nothing */ }
        if (a && this.openFor(a, v.upc) === 0) this.sql.exec("UPDATE votes SET open = 0 WHERE gtin = ? AND tag = ?", v.gtin, v.tag);
      }
    }
    x("DELETE FROM meta WHERE k = 'tally'");      // the row counts are counted afresh, once, for the shape just made
    this.setMeta("schema", SCHEMA);
  }

  // ---- small helpers
  rows(q, ...a) { return this.sql.exec(q, ...a).toArray(); }
  meta(k, d = "") { const r = this.rows("SELECT v FROM meta WHERE k = ?", k)[0]; return r ? r.v : d; }
  setMeta(k, v) { this.sql.exec("INSERT INTO meta (k, v) VALUES (?, ?) ON CONFLICT(k) DO UPDATE SET v = excluded.v", k, String(v)); }
  json(k) { try { return JSON.parse(this.meta(k, "null")); } catch { return null; } }
  version() { if (this.ver == null) this.ver = Number(this.meta("version", "0")) || 0; return this.ver; }
  changed() { this.ver = this.version() + 1; this.setMeta("version", this.ver); }
  // The tally: {day, fresh, voted, unknown, votes}. `unknown` and `votes` are the rows of those tables, kept here so
  // that no write counts a table (they are counted once, when the object has no tally yet, and again by the daily
  // prune); `fresh` and `voted` are the new barcodes and the votes written on the UTC day `day`.
  tally(now = Date.now()) {
    if (!this.t) {
      const t = this.json("tally");
      const int = (v) => Number.isInteger(v) && v >= 0;
      this.t = t && int(t.unknown) && int(t.votes) && int(t.fresh) && int(t.voted) ? { day: String(t.day || ""), fresh: t.fresh, voted: t.voted, unknown: t.unknown, votes: t.votes }
        : { day: "", fresh: 0, voted: 0, ...this.counted(), dirty: true };
    }
    const day = dayKey(now);
    if (this.t.day !== day) Object.assign(this.t, { day, fresh: 0, voted: 0, dirty: true });
    return this.t;
  }
  counted() { return { unknown: this.rows("SELECT COUNT(*) AS n FROM unknown")[0].n, votes: this.rows("SELECT COUNT(*) AS n FROM votes")[0].n }; }
  save() {
    if (!this.t?.dirty) return;
    const { dirty, ...t } = this.t;
    this.setMeta("tally", JSON.stringify(t)); this.t.dirty = false;
  }
  // A list kept as text, in memory and in `meta`: built again only when it is older than `ttl`.
  kept(key, ttl, now, build) {
    let c = this.cache[key] || (this.cache[key] = this.json(`kept:${key}`));
    if (!c || !(now - c.at >= 0 && now - c.at < ttl)) {
      c = this.cache[key] = { at: now, json: build() };
      this.setMeta(`kept:${key}`, JSON.stringify(c));
    }
    return c.json;
  }
  // Row caps: the oldest rows go, as many as the table is over (found through the index on its time column). unknown
  // and votes are held to theirs on every write, by the tally; every table once a day (sync), counted afresh.
  prune(now, all = false) {
    const t = this.tally(now);
    if (all) Object.assign(t, this.counted(), { dirty: true });
    if (t.unknown > UNKNOWN_MAX) { t.unknown -= this.rows("DELETE FROM unknown WHERE gtin IN (SELECT gtin FROM unknown ORDER BY last ASC LIMIT ?) RETURNING gtin", t.unknown - UNKNOWN_MAX).length; t.dirty = true; }
    if (t.votes > VOTES_MAX) {
      const gone = this.rows("DELETE FROM votes WHERE (gtin, tag) IN (SELECT gtin, tag FROM votes ORDER BY at ASC LIMIT ?) RETURNING gtin", t.votes - VOTES_MAX);
      t.votes -= gone.length; t.dirty = true;
      for (const g of new Set(gone.map((r) => r.gtin))) this.recompute(g, now);
    }
    if (all) {
      const over = (table, max) => Math.max(0, this.rows(`SELECT COUNT(*) AS n FROM ${table}`)[0].n - max);
      const a = over("answers", ANSWERS_MAX);
      if (a) for (const g of this.rows("DELETE FROM answers WHERE gtin IN (SELECT gtin FROM answers ORDER BY at ASC LIMIT ?) RETURNING gtin", a)) { this.reopen(g.gtin); this.recompute(g.gtin, now); }
      const s = over("spread", SPREAD_MAX);
      if (s) { this.sql.exec("DELETE FROM spread WHERE gtin IN (SELECT gtin FROM spread ORDER BY at ASC LIMIT ?)", s); this.changed(); }
    }
  }
  answer(gtin) {
    const r = this.rows("SELECT body FROM answers WHERE gtin = ?", gtin)[0];
    try { return r ? JSON.parse(r.body) : null; } catch { return null; }
  }
  spreadRow(gtin) {
    const r = this.rows("SELECT body FROM spread WHERE gtin = ?", gtin)[0];
    try { return r ? { text: r.body, body: JSON.parse(r.body) } : null; } catch { return null; }
  }
  // 1 while no source has judged this match (the daily lookup is given it), 0 once one has, or once nothing knows the barcode
  openFor(a, upc) { return !a ? 1 : a.kind === "none" ? 0 : (a.agree || []).includes(upc) || (a.disagree || []).includes(upc) ? 0 : 1; }
  reopen(gtin) { this.sql.exec("UPDATE votes SET open = 1 WHERE gtin = ? AND open = 0", gtin); }
  // Work out again what phones are given for one barcode; true when it changed. `release`: the match that spread on two
  // volunteers' word is not held to (one of its own phones took its vote back).
  recompute(gtin, now = Date.now(), release = false) {
    const a = this.answer(gtin), all = this.rows("SELECT upc, title, at FROM votes WHERE gtin = ?", gtin);      // at most VOTES_PER_GTIN rows
    const cur = this.spreadRow(gtin);
    const held = !release && cur && cur.body.kind === "match" && cur.body.why === TWO ? cur.body : null;
    const s = spreadOf(gtin, a, tally(all), all.length > 0 && now - Math.min(...all.map((v) => v.at)) > GRACE_MS, held);
    const body = s ? JSON.stringify(s) : null;
    if ((cur ? cur.text : null) === body) return false;
    if (body) this.sql.exec("INSERT INTO spread (gtin, kind, body, at) VALUES (?, ?, ?, ?) ON CONFLICT(gtin) DO UPDATE SET kind = excluded.kind, body = excluded.body, at = excluded.at", gtin, s.kind, body, now);
    else this.sql.exec("DELETE FROM spread WHERE gtin = ?", gtin);
    this.changed();
    return true;
  }

  // ---- the Worker's own Walmart calls (spendCall above)
  callsUsed(now) { return this.rows("SELECT COALESCE(SUM(n), 0) AS n FROM calls WHERE hour >= ?", hourKey(now - CALLS_WINDOW_HOURS * 3600000))[0].n; }
  // Count one call, unless the window already holds `limit`: {ok, used, limit}. Checked and counted in one step, so two
  // requests at once cannot both take the last call.
  spend({ limit, now = Date.now() }) {
    const used = this.callsUsed(now);
    if (!(used < limit)) return { ok: false, reason: "daily limit", used, limit };
    this.sql.exec("INSERT INTO calls (hour, n) VALUES (?, 1) ON CONFLICT(hour) DO UPDATE SET n = n + 1", hourKey(now));
    this.cache.calls = null;
    return { ok: true, used: used + 1, limit };
  }
  // {"days": {"YYYY-MM-DD": calls, ...}, "last24h": calls} for the kept days (UTC), as JSON text (kept ten minutes, or until the next call is
  // counted: read every minute it was the largest reader of the free plan's daily row allowance). The
  // weekly look in GitHub Actions (watch.yml, crawler/repair.py _watch_calls) reads `days` in exactly this shape.
  callsJson(now = Date.now()) {
    if (!this.cache.calls || now - this.cache.calls.at > 600000) {
      const days = {};
      for (const r of this.rows("SELECT hour, n FROM calls WHERE hour >= ? ORDER BY hour", hourKey(now - CALLS_KEEP_DAYS * 86400000))) days[r.hour.slice(0, 10)] = (days[r.hour.slice(0, 10)] || 0) + r.n;
      this.cache.calls = { at: now, json: JSON.stringify({ days, last24h: this.callsUsed(now) }) };
    }
    return this.cache.calls.json;
  }

  // ---- phones
  // {gtins, at} -> {stored, known, refused}. A barcode that is not stored yet is kept while the day's DAY_NEW_UNKNOWN is
  // not used up, else refused (nothing is written for it). One that is stored has its count raised at most once
  // a UTC day, so repeating a report changes neither its place in the pipeline's order nor what is written. One the
  // pipeline already answered with a product is `known` and not kept again.
  report({ gtins, at }) {
    const t = this.tally(at), day = dayKey(at);
    let stored = 0, known = 0, refused = 0;
    for (const gtin of gtins.slice(0, BATCH_MAX)) {
      const row = this.rows("SELECT last, state FROM unknown WHERE gtin = ?", gtin)[0];
      if (row) {                           // stored already: one row read, and on its first report of a UTC day one row written
        if (dayKey(row.last) !== day) {
          let state = row.state;
          if (state !== "waiting") {       // looked up and found nowhere: it keeps that state while the pipeline's answer stands, and waits again once it is gone
            const a = this.answer(gtin);
            state = a && a.kind === "none" ? (a.retry ? "retry" : "dropped") : "waiting";
          }
          if (state === row.state) this.sql.exec("UPDATE unknown SET n = n + 1, last = ? WHERE gtin = ?", at, gtin);
          else this.sql.exec("UPDATE unknown SET n = n + 1, last = ?, state = ? WHERE gtin = ?", at, state, gtin);
        }
        stored += 1;
        continue;
      }
      if (t.fresh >= DAY_NEW_UNKNOWN) { refused += 1; continue; }
      const a = this.answer(gtin);
      if (a && a.kind !== "none") { known += 1; continue; }
      this.sql.exec("INSERT INTO unknown (gtin, n, first, last, state) VALUES (?, 1, ?, ?, ?)", gtin, at, at, a ? (a.retry ? "retry" : "dropped") : "waiting");
      t.fresh += 1; t.unknown += 1; t.dirty = true;
      stored += 1;
    }
    this.prune(at);
    this.save();
    return { stored, known, refused };
  }
  // {gtin, upc, tag, title, at, forget}: one phone's match for a barcode (a different item replaces its earlier one;
  // the same item again changes nothing); forget takes it back (the app's Undo). {votes, learned}, with `limited` when
  // the day's DAY_VOTES are written and `full` when VOTES_PER_GTIN phones are remembered for the barcode already: then
  // nothing is written. A full barcode refuses the newcomer and keeps the earlier phones, so more tags cannot push real
  // votes out.
  vote({ gtin, upc, tag, title, at, forget }) {
    const t = this.tally(at);
    const out = (extra = {}) => { const s = this.spreadRow(gtin); return { votes: this.rows("SELECT COUNT(*) AS n FROM votes WHERE gtin = ?", gtin)[0].n, learned: s ? s.body : null, ...extra }; };
    if (!forget && t.voted >= DAY_VOTES) return { limited: true };
    const mine = this.rows("SELECT upc FROM votes WHERE gtin = ? AND tag = ?", gtin, tag)[0];
    // the match two volunteers spread stands until one of the two takes its vote back or moves it to another item
    const leaves = (was) => { const cur = this.spreadRow(gtin); return Boolean(cur && cur.body.why === TWO && cur.body.upc === was && this.rows("SELECT COUNT(*) AS n FROM votes WHERE gtin = ? AND upc = ?", gtin, was)[0].n < 2); };
    let release = false;
    if (forget) {
      if (!mine || mine.upc !== upc) return out();
      this.sql.exec("DELETE FROM votes WHERE gtin = ? AND tag = ?", gtin, tag);
      t.votes -= 1; t.dirty = true;
      release = leaves(upc);
    } else {
      if (mine && mine.upc === upc) return out();
      if (!mine && this.rows("SELECT COUNT(*) AS n FROM votes WHERE gtin = ?", gtin)[0].n >= VOTES_PER_GTIN) return out({ full: true });
      this.sql.exec("INSERT INTO votes (gtin, tag, upc, title, at, open) VALUES (?, ?, ?, ?, ?, ?) ON CONFLICT(gtin, tag) DO UPDATE SET upc = excluded.upc, title = excluded.title, at = excluded.at, open = excluded.open",
        gtin, tag, upc, title, at, this.openFor(this.answer(gtin), upc));
      if (!mine) t.votes += 1;
      t.voted += 1; t.dirty = true;
      release = Boolean(mine) && leaves(mine.upc);
    }
    this.recompute(gtin, at, release);
    this.prune(at);
    this.save();
    return out();
  }
  // What phones are given, as JSON text: {ok, version, count, learned: [matches and exact items], found: [equivalents],
  // names: [a product name only]}; {ok, version, same: true} when the phone already holds this version. The text is
  // built from the table (every row of it, once) at most every LIST_TTL_MS and kept in `meta` (in rows of PART_CHARS),
  // so a request reads a handful of rows however often the list changes or the object restarts.
  listJson(have, now = Date.now()) {
    const version = this.version();
    const same = (v) => JSON.stringify({ ok: true, version: v, same: true });
    if (have != null && Number(have) === version) return same(version);
    let c = this.cache.list;
    if (!c) {
      const head = this.json("kept:list");
      if (head && Number.isInteger(head.version) && Number.isInteger(head.parts)) {
        const parts = this.rows("SELECT k, v FROM meta WHERE k >= 'part:list:' AND k < 'part:list;' ORDER BY k").slice(0, head.parts);
        if (parts.length === head.parts) c = this.cache.list = { at: head.at, version: head.version, json: parts.map((p) => p.v).join("") };
      }
    }
    if (!c || (c.version !== version && !(now - c.at >= 0 && now - c.at < LIST_TTL_MS))) {
      const by = { learned: [], found: [], names: [] };
      for (const r of this.rows("SELECT kind, body FROM spread LIMIT ?", SPREAD_MAX)) by[r.kind === "equiv" ? "found" : r.kind === "name" ? "names" : "learned"].push(r.body);
      const n = by.learned.length + by.found.length + by.names.length;
      c = this.cache.list = { at: now, version, json: `{"ok":true,"version":${version},"count":${n},"learned":[${by.learned.join(",")}],"found":[${by.found.join(",")}],"names":[${by.names.join(",")}]}` };
      const parts = Math.ceil(c.json.length / PART_CHARS);
      this.sql.exec("DELETE FROM meta WHERE k >= 'part:list:' AND k < 'part:list;'");
      for (let i = 0; i < parts; i++) this.setMeta(`part:list:${String(i).padStart(3, "0")}`, c.json.slice(i * PART_CHARS, (i + 1) * PART_CHARS));
      this.setMeta("kept:list", JSON.stringify({ at: now, version, parts }));
    }
    return have != null && Number(have) === c.version ? same(c.version) : c.json;
  }

  // ---- the pipeline
  // What the daily lookup reads: the barcodes waiting for their first lookup (oldest first, LIST_MAX at most) and the
  // matches no source has judged yet. Numbers and counts only. Built at most once in UNKNOWN_TTL_MS, whatever is written
  // meanwhile, from two indexes (no table is read through).
  unknownJson(now = Date.now()) {
    return this.kept("unknown", UNKNOWN_TTL_MS, now, () => {
      const unknown = this.rows("SELECT gtin, n, state FROM unknown WHERE state = 'waiting' ORDER BY first ASC LIMIT ?", LIST_MAX);
      const by = new Map();
      for (const v of this.rows("SELECT gtin, upc FROM votes WHERE open = 1 ORDER BY at ASC LIMIT ?", MATCH_VOTES_MAX)) {
        const k = `${v.gtin} ${v.upc}`, m = by.get(k);
        if (m) m.n += 1; else by.set(k, { gtin: v.gtin, upc: v.upc, n: 1 });
      }
      return JSON.stringify({ ok: true, count: unknown.length, unknown, matches: [...by.values()] });
    });
  }
  // The barcode has no answer any more: its votes are to be judged again, and a row that said "looked up, found
  // nowhere" goes, so that the next scan starts over.
  forget(gtin, t) {
    const gone = this.rows("DELETE FROM unknown WHERE gtin = ? AND state != 'waiting' RETURNING gtin", gtin).length;
    if (gone) { t.unknown -= gone; t.dirty = true; }
    this.reopen(gtin);
  }
  // One record of the pipeline's log. `epoch` numbers the log being read (it rises whenever the log starts again).
  apply(rec, epoch, now) {
    const a = cleanAnswer(rec);
    if (!a) return false;
    const t = this.tally(now);
    if (a.kind === "gone") {            // the pipeline forgot the barcode: a later scan starts over
      this.sql.exec("DELETE FROM answers WHERE gtin = ?", a.gtin);
      this.forget(a.gtin, t);
    } else {
      const body = JSON.stringify(a), cur = this.rows("SELECT body, gen FROM answers WHERE gtin = ?", a.gtin)[0];
      if (cur && cur.body === body) {   // the answer this object already holds (a log written afresh repeats them): nothing else changes
        if (cur.gen !== epoch) this.sql.exec("UPDATE answers SET gen = ? WHERE gtin = ?", epoch, a.gtin);
        return true;
      }
      this.sql.exec("INSERT INTO answers (gtin, kind, body, gen, at) VALUES (?, ?, ?, ?, ?) ON CONFLICT(gtin) DO UPDATE SET kind = excluded.kind, body = excluded.body, gen = excluded.gen, at = excluded.at", a.gtin, a.kind, body, epoch, now);
      if (a.kind === "none") this.sql.exec("UPDATE unknown SET state = ? WHERE gtin = ? AND state != ?", a.retry ? "retry" : "dropped", a.gtin, a.retry ? "retry" : "dropped");
      else { const gone = this.rows("DELETE FROM unknown WHERE gtin = ? RETURNING gtin", a.gtin).length; if (gone) { t.unknown -= gone; t.dirty = true; } }
      for (const v of this.rows("SELECT tag, upc, open FROM votes WHERE gtin = ?", a.gtin)) {
        const open = this.openFor(a, v.upc);
        if (open !== v.open) this.sql.exec("UPDATE votes SET open = ? WHERE gtin = ? AND tag = ?", open, a.gtin, v.tag);
      }
    }
    this.recompute(a.gtin, now);
    return true;
  }
  // Read the pipeline's public log (base: the folder's URL) and take the next records, in order, at most APPLY_PER_SYNC.
  // lookup/answers.json: {gen, seq, page_size, updated}; lookup/log/g<gen>-<page>.json: {gen, page, records: [{seq, gtin,
  // kind, ...}]}. The log starts again when the index names another `gen`, or the same one with a lower `seq` (the
  // pipeline lost its state): it is read again from its start, and the answers it no longer holds go once it has been
  // read through (until then the earlier answers stay in use). An index older than the one last read (`updated`: the
  // host serves copies up to five minutes old) is left alone.
  async sync(base, now = Date.now()) {
    const get = async (path) => {
      const r = await fetch(`${base}/${path}`, { headers: { accept: "application/json", "user-agent": "sfb-valuation-sync" }, signal: AbortSignal.timeout(SYNC_FETCH_MS) });
      if (r.status === 404) return null;
      if (r.status !== 200) throw new Error(`HTTP ${r.status} for ${path}`);
      return r.json();
    };
    const out = { ok: true, applied: 0 };
    const t = this.tally(now);
    try {
      const idx = await get("answers.json");
      const size = Number(idx?.page_size);
      if (!idx || !Number.isInteger(idx.gen) || !Number.isInteger(idx.seq) || idx.seq < 0 || !(size >= 1 && size <= PAGE_MAX)) out.reason = idx ? "index not understood" : "no answers published yet";
      else {
        let gen = Number(this.meta("gen", "0")), seq = Number(this.meta("seq", "0")), epoch = Number(this.meta("epoch", String(gen)));
        const stamp = typeof idx.updated === "string" ? idx.updated.slice(0, 40) : "", last = this.meta("updated", "");
        const again = idx.gen !== gen || idx.seq < seq;
        if (again && gen && stamp && last && stamp < last) out.reason = "an older copy of the index";
        else {
          if (again) { gen = idx.gen; seq = 0; epoch += 1; this.setMeta("gen", gen); this.setMeta("seq", 0); this.setMeta("epoch", epoch); this.setMeta("swept", ""); }
          if (stamp && stamp !== last) this.setMeta("updated", stamp);
          if (seq < idx.seq) {
            const page = Math.floor(seq / size);
            const pg = await get(`log/g${String(gen).padStart(4, "0")}-${String(page).padStart(6, "0")}.json`);
            if (pg && pg.gen === gen && pg.page === page && Array.isArray(pg.records)) {
              const from = seq;
              for (const rec of pg.records) {
                if (!(rec?.seq > seq)) continue;
                if (rec.seq !== seq + 1 || out.applied >= APPLY_PER_SYNC) break;     // in order, a bounded number at a time
                this.apply(rec, epoch, now); seq = rec.seq; out.applied += 1;
              }
              if (seq !== from) this.setMeta("seq", seq);
            } else out.reason = "page not there yet";
          }
          if (seq >= idx.seq && this.meta("swept", "") !== String(epoch)) {
            const stale = this.rows("SELECT gtin FROM answers WHERE gen != ? LIMIT ?", epoch, SWEEP_PER_SYNC);
            for (const g of stale) { this.sql.exec("DELETE FROM answers WHERE gtin = ?", g.gtin); this.forget(g.gtin, t); this.recompute(g.gtin, now); }
            if (stale.length < SWEEP_PER_SYNC) this.setMeta("swept", epoch);
          }
          Object.assign(out, { gen, seq, behind: Math.max(0, idx.seq - seq) });
        }
      }
    } catch (e) { out.ok = false; out.reason = String(e).slice(0, 200); }
    // Once an hour: two phones that agreed, VOTE_GAP_MS apart, while the pipeline gave no answer for GRACE_MS. Oldest
    // first, GRACE_PER_SYNC at a time; the sweep goes on from where the last one ended and starts over at the end, so
    // barcodes that never resolve (a tie) cannot keep it from reaching the others.
    if (now - Number(this.meta("graced", "0")) >= 3600000) {
      let from = this.json("grace_from");
      if (!Array.isArray(from) || !Number.isFinite(from[0])) from = [-1, ""];
      const due = this.rows(`SELECT v.gtin AS gtin, MIN(v.at) AS m FROM votes v
        WHERE v.open = 1 AND NOT EXISTS (SELECT 1 FROM answers a WHERE a.gtin = v.gtin) AND NOT EXISTS (SELECT 1 FROM spread s WHERE s.gtin = v.gtin)
        GROUP BY v.gtin, v.upc HAVING COUNT(*) >= 2 AND MAX(v.at) - MIN(v.at) >= ? AND MIN(v.at) < ? AND (MIN(v.at) > ? OR (MIN(v.at) = ? AND v.gtin > ?))
        ORDER BY m ASC, v.gtin ASC LIMIT ?`, VOTE_GAP_MS, now - GRACE_MS, from[0], from[0], String(from[1] || ""), GRACE_PER_SYNC);
      for (const g of due) this.recompute(g.gtin, now);
      const next = due.length === GRACE_PER_SYNC ? [due[due.length - 1].m, due[due.length - 1].gtin] : [-1, ""];
      if (JSON.stringify(next) !== JSON.stringify(from)) this.setMeta("grace_from", JSON.stringify(next));
      this.setMeta("graced", now);
    }
    // once a day (UTC): every table counted and put back under its cap (unknown and votes are also held to theirs on every write)
    const day = dayKey(now);
    if (this.meta("pruned", "") !== day) {
      this.prune(now, true);
      this.sql.exec("DELETE FROM calls WHERE hour < ?", hourKey(now - CALLS_KEEP_DAYS * 86400000));
      this.setMeta("pruned", day);
    }
    this.save();
    this.setMeta("synced", JSON.stringify({ at: new Date(now).toISOString(), ...out }));
    return out;
  }
  stats() {
    const n = (t) => this.rows(`SELECT COUNT(*) AS n FROM ${t}`)[0].n;
    const { dirty, ...today } = this.tally();
    return { unknown: n("unknown"), waiting: this.rows("SELECT COUNT(*) AS n FROM unknown WHERE state = 'waiting'")[0].n, votes: n("votes"), answers: n("answers"), spread: n("spread"),
      calls_24h: this.callsUsed(Date.now()), version: this.version(), gen: Number(this.meta("gen", "0")), seq: Number(this.meta("seq", "0")), synced: this.json("synced"),
      today: { day: today.day, new_unknown: today.fresh, votes: today.voted }, max: { unknown: UNKNOWN_MAX, votes: VOTES_MAX, answers: ANSWERS_MAX, spread: SPREAD_MAX, new_unknown_a_day: DAY_NEW_UNKNOWN, votes_a_day: DAY_VOTES } };
  }

  // GET /learned[?v=N] and /unknown answer with the finished JSON text (the Worker passes it on without reading it);
  // GET /stats; POST /report, /vote, /sync take and answer JSON.
  async fetch(req) {
    const url = new URL(req.url);
    const text = (s) => new Response(s, { headers: { "content-type": "application/json" } });
    if (req.method === "GET") {
      if (url.pathname === "/unknown") return text(this.unknownJson());
      if (url.pathname === "/calls") return text(this.callsJson());
      if (url.pathname === "/stats") return Response.json(this.stats());
      return text(this.listJson(url.searchParams.get("v")));
    }
    const b = await req.json();
    if (url.pathname === "/spend") return Response.json(this.spend(b));
    if (url.pathname === "/report") return Response.json(this.report(b));
    if (url.pathname === "/sync") return Response.json(await this.sync(b.base, b.now));
    return Response.json(this.vote(b));
  }
}

const learnedStub = (env) => env.LEARNED.get(env.LEARNED.idFromName("volunteers"));
const learnedCall = (env, path, init) => learnedStub(env).fetch(new Request(`https://learned.sfb-valuation.internal${path}`, init));
const pubText = (body, status = 200) => new Response(body, { status, headers: { "content-type": "application/json", "cache-control": "no-store", ...CORS } });
const callerIp = (req) => req.headers.get("cf-connecting-ip") || "unknown";
// The object is unavailable (over a daily limit of the Free plan, restarting, or broken): a clean 503 the app takes as
// "no answer now", never an exception.
const unavailable = () => pub({ ok: false, reason: "unavailable" }, 503, { "retry-after": "300" });
async function learnedText(env, path) {
  const r = await learnedCall(env, path, { method: "GET" });
  if (!r.ok) throw new Error(`HTTP ${r.status}`);
  return r.text();
}
async function learnedJson(env, path, body) {
  const r = await learnedCall(env, path, { method: "POST", body: JSON.stringify(body) });
  if (!r.ok) throw new Error(`HTTP ${r.status}`);
  return r.json();
}
// the day's budget of new barcodes or votes is written: nothing more today (UTC)
const dayOver = (extra = {}) => pub({ ok: false, reason: "rate limited", daily: true, ...extra }, 429, { "retry-after": String(Math.max(60, Math.min(3600, Math.ceil((86400000 - (Date.now() % 86400000)) / 1000)))) });

async function learnedRoute(req, env, url) {
  if (req.method === "OPTIONS") return new Response(null, { status: 204, headers: CORS });
  if (!env.LEARNED) return pub({ ok: false, reason: "not configured" }, 503, { "retry-after": "300" });
  if (req.method === "GET") {
    const v = url.searchParams.get("v");
    try { return pubText(await learnedText(env, `/learned${v != null && /^\d{1,15}$/.test(v) ? `?v=${v}` : ""}`)); }
    catch { return unavailable(); }
  }
  if (req.method !== "POST") return pub({ ok: false, reason: "method" }, 405);
  let body;
  try { body = await req.json(); } catch { return pub({ ok: false, reason: "bad json" }, 400); }
  const gtin = parseGtin(body?.gtin);
  const upc = String(body?.upc || "").replace(/\D/g, "");
  if (!gtin || !/^\d{8,14}$/.test(upc) || upc.padStart(14, "0") === gtin) return pub({ ok: false, reason: "not a product barcode" }, 400);
  // the phone's tag for this barcode (hex); a phone that sends none is one unnamed phone, whoever it is. A tag is not a
  // proof of a phone: anyone can send two (docs/DECISIONS.md 2026-12-22, "known limit").
  const tag = /^[0-9a-f]{8,64}$/.test(String(body?.tag || "")) ? String(body.tag).slice(0, 16) : "";
  if (env.PRICE_LIMITER) {           // charged for a write that will be made, like the price check's Walmart call
    const per = await env.PRICE_LIMITER.limit({ key: callerIp(req) });
    if (!per.success) return pub({ ok: false, reason: "rate limited" }, 429, { "retry-after": "60" });
  }
  if (env.PRICE_GLOBAL_LIMITER) {    // and 20 a minute over all callers (its own key), so no number of callers reads or writes more
    const all = await env.PRICE_GLOBAL_LIMITER.limit({ key: "learned" });
    if (!all.success) return pub({ ok: false, reason: "rate limited" }, 429, { "retry-after": "60" });
  }
  let r;
  try { r = await learnedJson(env, "/vote", { gtin, upc, tag, title: clip(body?.title, TITLE_MAX), at: Date.now(), forget: Boolean(body?.forget) }); }
  catch { return unavailable(); }
  if (r.limited) return dayOver();
  if (r.full) return pub({ ok: false, reason: "full", gtin, votes: r.votes, learned: r.learned }, 409);
  return pub({ ok: true, gtin, ...r });
}

// POST /v1/unknown {gtins: [..]} (or {gtin}): barcodes a phone found nowhere, the numbers only; nothing else in the body
// is read. GET: what the pipeline's daily lookup reads. No Walmart call is made here. Limits: 30 a minute per caller
// (PRICE_LIMITER), 20 reports a minute in all (PRICE_GLOBAL_LIMITER, its own key), BATCH_MAX barcodes a report, and
// DAY_NEW_UNKNOWN new barcodes a UTC day in all (429 `daily` once a report holds one that could not be taken).
async function unknownRoute(req, env) {
  if (req.method === "OPTIONS") return new Response(null, { status: 204, headers: CORS });
  if (!env.LEARNED) return pub({ ok: false, reason: "not configured" }, 503, { "retry-after": "300" });
  if (req.method === "GET") {
    try { return pubText(await learnedText(env, "/unknown")); } catch { return unavailable(); }
  }
  if (req.method !== "POST") return pub({ ok: false, reason: "method" }, 405);
  let body;
  try { body = await req.json(); } catch { return pub({ ok: false, reason: "bad json" }, 400); }
  const raw = Array.isArray(body?.gtins) ? body.gtins : body?.gtin != null ? [body.gtin] : [];
  const gtins = [...new Set(raw.slice(0, BATCH_MAX).map((g) => (typeof g === "string" || typeof g === "number" ? parseGtin(g) : null)).filter(Boolean))];
  if (!gtins.length) return pub({ ok: false, reason: "not a product barcode" }, 400);
  if (env.PRICE_LIMITER) {
    const per = await env.PRICE_LIMITER.limit({ key: callerIp(req) });
    if (!per.success) return pub({ ok: false, reason: "rate limited" }, 429, { "retry-after": "60" });
  }
  if (env.PRICE_GLOBAL_LIMITER) {
    const all = await env.PRICE_GLOBAL_LIMITER.limit({ key: "unknown" });
    if (!all.success) return pub({ ok: false, reason: "rate limited" }, 429, { "retry-after": "60" });
  }
  let r;
  try { r = await learnedJson(env, "/report", { gtins, at: Date.now() }); } catch { return unavailable(); }
  if (r.refused) return dayOver({ stored: r.stored, known: r.known, refused: r.refused });
  return pub({ ok: true, stored: r.stored, known: r.known });
}

// GET /v1/calls: the Walmart calls this Worker made, {"days": {"YYYY-MM-DD": n, ...}, "last24h": n}: per UTC day for the
// kept days (45) and in the last 24 hours. Numbers only, no credential: the weekly look (watch.yml) adds them to the pipeline's
// own ledger. The limit they are held to is WM_DAILY_RESERVE (/health shows it).
async function callsRoute(req, env) {
  if (req.method === "OPTIONS") return new Response(null, { status: 204, headers: CORS });
  if (req.method !== "GET") return pub({ ok: false, reason: "method" }, 405);
  if (!env.LEARNED) return pub({ ok: false, reason: "not configured" }, 503, { "retry-after": "300" });
  try { return pubText(await learnedText(env, "/calls")); } catch { return unavailable(); }
}

// Where the pipeline publishes its answers: the lookup folder of the public data-store branch (ANSWERS_URL replaces it).
export function answersBase(env) {
  if (env.ANSWERS_URL) return String(env.ANSWERS_URL).replace(/\/+$/, "");
  return /^[\w.-]+\/[\w.-]+$/.test(String(env.GH_REPO || "")) ? `https://raw.githubusercontent.com/${env.GH_REPO}/${env.STORE_BRANCH || "data-store"}/lookup` : null;
}
export async function syncAnswers(env) {
  const base = answersBase(env);
  if (!env.LEARNED || !base) return { ok: false, reason: !env.LEARNED ? "LEARNED not bound" : "GH_REPO not set" };
  try { return await (await learnedCall(env, "/sync", { method: "POST", body: JSON.stringify({ base }) })).json(); }
  catch (e) { return { ok: false, reason: String(e).slice(0, 200) }; }
}

// ---------------------------------------------------------------------------------------------------------------------
// Schedule watchdog. GitHub fires the pipeline's cron hours late or not at all (runs 58-61 on 2026-10-14 came five hours
// apart, and nothing fired for 3.5 h after a failed run, which does not chain). Cloudflare's cron is reliable, so this
// Worker dispatches a `continue` run through the GitHub API whenever the pipeline is idle for WATCHDOG_GAP_MIN minutes.
// A dispatched run that finds nothing due stops after its peek, so the cost of an unnecessary kick is a few seconds.
const WATCHDOG_RUNS = 5;

function ghHeaders(env) {
  return {
    authorization: `Bearer ${env.GH_DISPATCH_TOKEN}`,
    accept: "application/vnd.github+json",
    "x-github-api-version": "2022-11-28",
    "user-agent": "sfb-valuation-watchdog",
  };
}

// Decide from the newest runs: { action: "dispatch" | "none", reason, newest, age_min, active }.
export function watchdogDecision(runs, now = Date.now(), gapMin = 40) {
  const active = runs.filter(r => r.status && r.status !== "completed");
  if (active.length) return { action: "none", reason: `${active.length} run(s) ${active.map(r => r.status).join(",")}`, active: active.length };
  const starts = runs.map(r => Date.parse(r.run_started_at || r.created_at)).filter(Number.isFinite);
  if (!starts.length) return { action: "dispatch", reason: "no runs on record" };
  const newest = Math.max(...starts);
  const ageMin = (now - newest) / 60000;
  if (ageMin < gapMin) return { action: "none", reason: `newest run started ${ageMin.toFixed(0)} min ago (limit ${gapMin})`, newest: new Date(newest).toISOString(), age_min: Math.round(ageMin) };
  return { action: "dispatch", reason: `newest run started ${ageMin.toFixed(0)} min ago (limit ${gapMin})`, newest: new Date(newest).toISOString(), age_min: Math.round(ageMin) };
}

export async function watchdog(env, { dry = false, now = Date.now() } = {}) {
  const out = { configured: Boolean(env.GH_DISPATCH_TOKEN && env.GH_REPO), repo: env.GH_REPO || null, dry };
  if (!out.configured) return { ...out, action: "none", reason: "GH_DISPATCH_TOKEN or GH_REPO not set" };
  const gapMin = Math.max(5, parseInt(env.WATCHDOG_GAP_MIN || "40", 10) || 40);
  const base = `https://api.github.com/repos/${env.GH_REPO}/actions/workflows/pipeline.yml`;
  let runs;
  try {
    const r = await fetch(`${base}/runs?per_page=${WATCHDOG_RUNS}`, { headers: ghHeaders(env) });
    if (r.status !== 200) return { ...out, action: "none", reason: `GitHub answered ${r.status} listing runs`, github_status: r.status };
    runs = (await r.json()).workflow_runs || [];
  } catch (e) {
    return { ...out, action: "none", reason: `could not list runs: ${String(e).slice(0, 200)}` };
  }
  const d = watchdogDecision(runs, now, gapMin);
  if (d.action !== "dispatch" || dry) return { ...out, ...d, dispatched: false };
  try {
    const r = await fetch(`${base}/dispatches`, {
      method: "POST", headers: { ...ghHeaders(env), "content-type": "application/json" },
      body: JSON.stringify({ ref: env.GH_BRANCH || "main", inputs: { plan: "continue" } }),
    });
    if (r.status !== 204) return { ...out, ...d, dispatched: false, reason: `GitHub answered ${r.status} to the dispatch`, github_status: r.status };
    return { ...out, ...d, dispatched: true };
  } catch (e) {
    return { ...out, ...d, dispatched: false, reason: `dispatch failed: ${String(e).slice(0, 200)}` };
  }
}

export default {
  async scheduled(event, env, ctx) {
    const res = await watchdog(env);
    console.log(JSON.stringify({ watchdog: res, cron: event.cron }));
    // the pipeline's answers to unknown barcodes (the same cron: one more request to the Durable Object, which reads at
    // most two small public files)
    if (env.LEARNED) console.log(JSON.stringify({ answers: await syncAnswers(env) }));
  },

  async fetch(req, env, ctx) {
    const url = new URL(req.url);

    // Public, token-free, rate-limited route used by the offline app's live check.
    const mp = url.pathname.match(/^\/v1\/price\/([0-9]{8,14})$/);
    if (mp) return livePrice(req, env, ctx, mp[1]);
    if (url.pathname === "/v1/learned") return learnedRoute(req, env, url);
    if (url.pathname === "/v1/unknown") return unknownRoute(req, env);
    if (url.pathname === "/v1/calls") return callsRoute(req, env);

    if (!env.ADMIN_TOKEN || url.searchParams.get("token") !== env.ADMIN_TOKEN) {
      return json({ error: "unauthorized" }, 401);
    }

    if (url.pathname === "/health") {
      return json({
        WM_PRIVATE_KEY: Boolean(env.WM_PRIVATE_KEY),
        WM_CONSUMER_ID: Boolean(env.WM_CONSUMER_ID),
        WM_KEY_VERSION: env.WM_KEY_VERSION || null,
        PRICE_LIMITER: Boolean(env.PRICE_LIMITER),
        PRICE_GLOBAL_LIMITER: Boolean(env.PRICE_GLOBAL_LIMITER),
        LEARNED: Boolean(env.LEARNED),
        STORE_ID: env.STORE_ID || null,
        GH_DISPATCH_TOKEN: Boolean(env.GH_DISPATCH_TOKEN),
        GH_REPO: env.GH_REPO || null,
        ANSWERS: answersBase(env),
        WM_DAILY_RESERVE: callReserve(env),
      });
    }

    // /lookup — the unknown-barcode store: row counts, their caps, and how far the pipeline's answers have been read;
    // ?sync=1 reads the next answers now instead of at the next cron tick.
    if (url.pathname === "/lookup") {
      if (!env.LEARNED) return json({ error: "LEARNED not bound" }, 503);
      const synced = url.searchParams.get("sync") === "1" ? await syncAnswers(env) : undefined;
      return json({ answers_from: answersBase(env), synced, ...(await (await learnedCall(env, "/stats", { method: "GET" })).json()) });
    }

    // /watchdog?dry=1 — what the schedule watchdog sees (and, without dry, does) right now.
    if (url.pathname === "/watchdog") {
      return json(await watchdog(env, { dry: url.searchParams.get("dry") === "1" }));
    }

    if (url.pathname === "/taxonomy") {
      try {
        const { status, body } = await walmartCounted(env, "/taxonomy");
        let parsed;
        try { parsed = JSON.parse(body); } catch { parsed = body.slice(0, 2000); }
        if (status !== 200) return json({ walmart_status: status, response: parsed }, 502);
        const top = (parsed.categories || []).map(c => ({ id: c.id, name: c.name, children: (c.children || []).length }));
        return json({ walmart_status: status, top_level_count: top.length, top_level: top });
      } catch (e) {
        return json({ error: String(e) }, 500);
      }
    }

    // /taxonomy/<id> — children of one category node (for mapping our 23 categories)
    const m = url.pathname.match(/^\/taxonomy\/([\w-]+)$/);
    if (m) {
      try {
        const { status, body } = await walmartCounted(env, "/taxonomy");
        if (status !== 200) return json({ walmart_status: status, response: body.slice(0, 2000) }, 502);
        const find = (nodes) => {
          for (const n of nodes || []) {
            if (String(n.id) === m[1]) return n;
            const hit = find(n.children);
            if (hit) return hit;
          }
          return null;
        };
        const node = find(JSON.parse(body).categories);
        if (!node) return json({ error: `category ${m[1]} not found` }, 404);
        const kids = (node.children || []).map(c => ({ id: c.id, name: c.name, children: (c.children || []).length }));
        return json({ id: node.id, name: node.name, path: node.path || null, child_count: kids.length, children: kids });
      } catch (e) {
        return json({ error: String(e) }, 500);
      }
    }

    // /items/<categoryId>?pages=N — test pull of the product catalog for one category.
    // Reports field names, price coverage, seller mix, and paging behaviour. Read-only.
    const mi = url.pathname.match(/^\/items\/([\w-]+)$/);
    if (mi) {
      const pages = Math.min(Math.max(parseInt(url.searchParams.get("pages") || "1", 10) || 1, 1), 10);
      // Optional catalog filters to test (passed through only if present).
      const extra = ["soldByWmt", "available", "brand", "specialOffer"]
        .filter(k => url.searchParams.has(k))
        .map(k => `&${k}=${encodeURIComponent(url.searchParams.get(k))}`).join("");
      const delay = Math.min(parseInt(url.searchParams.get("delay") || "0", 10) || 0, 5000);
      let next = `/paginated/items?category=${encodeURIComponent(mi[1])}${extra}`;
      const all = [], pageLog = [];
      let firstRaw = null, meta = null;
      for (let i = 0; i < pages && next; i++) {
        if (i > 0 && delay) await new Promise(r => setTimeout(r, delay));
        const t0 = Date.now();
        const { status, body } = await walmartCounted(env, next);
        if (status !== 200) { pageLog.push({ page: i + 1, status, error: body.slice(0, 500) }); break; }
        const d = JSON.parse(body);
        if (!meta) meta = { totalPages: d.totalPages ?? null, category: d.category ?? null, keys: Object.keys(d) };
        const items = d.items || [];
        if (!firstRaw && items[0]) firstRaw = items[0];
        all.push(...items);
        pageLog.push({ page: i + 1, status, items: items.length, ms: Date.now() - t0 });
        next = d.nextPage || null;
      }
      const priced = all.filter(x => typeof x.salePrice === "number").length;
      const sellers = {};
      for (const x of all) { const k = x.sellerInfo || "(none)"; sellers[k] = (sellers[k] || 0) + 1; }
      return json({
        category: mi[1], meta, pages: pageLog, has_more: Boolean(next),
        items_returned: all.length, with_salePrice: priced,
        with_msrp: all.filter(x => typeof x.msrp === "number").length,
        with_upc: all.filter(x => x.upc).length,
        with_size: all.filter(x => x.size).length,
        marketplace_true: all.filter(x => x.marketplace === true).length,
        marketplace_false: all.filter(x => x.marketplace === false).length,
        deleted_upc: all.filter(x => String(x.upc || "").startsWith("deleted_")).length,
        available_online: all.filter(x => x.availableOnline === true).length,
        filters_sent: extra || null, delay_ms: delay,
        sellers,
        item_fields: firstRaw ? Object.keys(firstRaw) : [],
        sample: all.slice(0, 15).map(summarizeItem),
        first_item_raw: url.searchParams.get("raw") ? firstRaw : undefined,
      });
    }

    // /search?q=...&category=<id> — coverage spot-check for a specific product.
    if (url.pathname === "/search") {
      const q = url.searchParams.get("q");
      if (!q) return json({ error: "missing q" }, 400);
      const cat = url.searchParams.get("category");
      const path = `/search?query=${encodeURIComponent(q)}&numItems=25` + (cat ? `&categoryId=${encodeURIComponent(cat)}` : "");
      const { status, body } = await walmartCounted(env, path);
      if (status !== 200) return json({ walmart_status: status, response: body.slice(0, 1000) }, 502);
      const d = JSON.parse(body);
      return json({ query: q, totalResults: d.totalResults ?? null, items: (d.items || []).map(summarizeItem) });
    }

    return json({ error: "not found", routes: ["/health", "/watchdog?dry=1", "/lookup?sync=1", "/taxonomy", "/taxonomy/<id>", "/items/<id>?pages=N", "/search?q=", "public: /v1/price/<gtin>", "public: /v1/learned", "public: /v1/unknown", "public: /v1/calls"] }, 404);
  },
};
