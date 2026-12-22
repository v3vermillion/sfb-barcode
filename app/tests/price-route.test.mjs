// The pipeline Worker's public live-price route, exercised with a stubbed Walmart API and stubbed bindings.
import { test } from "node:test";
import assert from "node:assert/strict";
import { learnedBinding } from "./_do.mjs";
import { generateKeyPairSync } from "node:crypto";

const pem = `-----BEGIN PRIVATE KEY-----\n${Buffer.from(generateKeyPairSync("rsa", { modulusLength: 2048 }).privateKey.export({ type: "pkcs8", format: "der" })).toString("base64")}\n-----END PRIVATE KEY-----`;

function harness({ walmart, limits = { per: Infinity, all: Infinity }, bindings = true, counter = true, reserve } = {}) {
  const store = new Map();
  globalThis.caches = { default: { async match(k) { const r = store.get(k.url); return r ? r.clone() : undefined; }, async put(k, r) { store.set(k.url, r); } } };
  const calls = [];
  globalThis.fetch = async (url) => { calls.push(url); return walmart(url); };
  let per = 0, all = 0;
  const env = {
    WM_PRIVATE_KEY: pem, WM_CONSUMER_ID: "cid", ADMIN_TOKEN: "secret",
    ...(bindings ? { PRICE_LIMITER: { async limit() { return { success: ++per <= limits.per }; } }, PRICE_GLOBAL_LIMITER: { async limit() { return { success: ++all <= limits.all }; } } } : {}),
    ...(reserve !== undefined ? { WM_DAILY_RESERVE: reserve } : {}),
  };
  const ctx = { waitUntil: (p) => p };
  let learned = null;      // the Durable Object that counts the Worker's Walmart calls (tests/_do.mjs)
  return {
    calls, counts: () => ({ per, all }), learned: () => learned, env,
    async hit(path, method = "GET") {
      const mod = await import("../../pipeline/src/index.js");
      if (counter && !learned) { learned = learnedBinding(mod); env.LEARNED = learned.binding; }
      const r = await mod.default.fetch(new Request("https://w.example" + path, { method }), env, ctx);
      return { status: r.status, cors: r.headers.get("access-control-allow-origin"), cache: r.headers.get("x-cache"), cc: r.headers.get("cache-control"), retry: r.headers.get("retry-after"), body: r.status === 204 ? null : await r.json() };
    },
  };
}
const ok = (items) => new Response(JSON.stringify({ items }), { status: 200 });
const corn = { itemId: 1, upc: "078742054261", name: "Great Value Corn", brandName: "Great Value", salePrice: 0.87, marketplace: false, sellerInfo: "Walmart.com", stock: "Available" };

test("a Walmart-sold item is returned with every listing, cached, and never cached by the phone", async () => {
  const h = harness({ walmart: (u) => (u.includes("upc=078742054261") ? ok([{ ...corn, marketplace: true, sellerInfo: "Other" }, corn, { ...corn, itemId: 2, salePrice: 9.96, name: "Great Value Corn 12-pack" }]) : new Response("{}", { status: 404 })) });
  const a = await h.hit("/v1/price/078742054261");
  assert.equal(a.status, 200); assert.equal(a.body.ok, true); assert.equal(a.body.itemId, 1); assert.equal(a.body.price, 0.87);
  assert.deepEqual(a.body.listings.map((l) => l.itemId), [1, 2]);
  assert.equal(a.cors, "*"); assert.equal(a.cache, "miss"); assert.equal(a.cc, "no-store");
  const b = await h.hit("/v1/price/078742054261");
  assert.equal(b.cache, "hit"); assert.equal(b.cc, "no-store"); assert.equal(b.body.itemId, 1);
  assert.equal(h.calls.length, 1, "one Walmart call for two requests");
  assert.deepEqual(h.counts(), { per: 1, all: 1 }, "limits charged only on the Walmart call");
  assert.match(h.calls[0], /\/items\?upc=078742054261$/);
});

test("marketplace-only, not found, throttled and failed upstreams are distinguishable", async () => {
  const h = harness({ walmart: (u) => u.includes("012345678905") ? ok([{ itemId: 2, salePrice: 5, marketplace: true, sellerInfo: "Some Seller" }]) : u.includes("036000291452") ? new Response("", { status: 429 }) : u.includes("5000112637922") ? new Response("", { status: 500 }) : new Response("{}", { status: 404 }) });
  assert.deepEqual((await h.hit("/v1/price/012345678905")).body, { ok: false, reason: "not sold by walmart", gtin: "00012345678905" });
  const t = await h.hit("/v1/price/036000291452");
  assert.equal(t.status, 503); assert.equal(t.body.reason, "walmart unavailable"); assert.equal(t.retry, "30");
  const t2 = await h.hit("/v1/price/036000291452");
  assert.equal(t2.cache, "hit", "a throttled answer is remembered briefly so the key is not hammered");
  assert.equal((await h.hit("/v1/price/5000112637922")).status, 503);
  assert.match(h.calls.find((c) => c.includes("5000112637922")), /items\?gtin=05000112637922$/, "EAN-13 goes through the 14-digit gtin parameter");
  assert.equal((await h.hit("/v1/price/096385074")).status, 400);   // not a valid code
});

test("Walmart's 400 \"UPC not found\" / \"GTIN not found\" is a plain not-found answer, cached like one", async () => {
  const notFound = (code, msg) => new Response(JSON.stringify({ errors: [{ code, message: msg }] }), { status: 400 });
  const h = harness({ walmart: (u) => u.includes("upc=") ? notFound(4023, "UPC not found") : u.includes("gtin=05000112637922") ? notFound(4037, "GTIN not found") : notFound(4003, "Results not found") });
  const a = await h.hit("/v1/price/045300001210");
  assert.equal(a.status, 200); assert.deepEqual(a.body, { ok: false, reason: "not found", gtin: "00045300001210" });
  assert.equal((await h.hit("/v1/price/045300001210")).cache, "hit", "an unlisted barcode is remembered, not asked again");
  const g = await h.hit("/v1/price/5000112637922");
  assert.deepEqual(g.body, { ok: false, reason: "not found", gtin: "05000112637922" });
  assert.equal(h.calls.length, 2);
  const other = await h.hit("/v1/price/10045300001217");   // any other 400 is still an outage, not cached
  assert.equal(other.status, 502); assert.equal(other.body.reason, "walmart unavailable");
});

test("rate limits, validation, CORS preflight and the admin gate", async () => {
  const h = harness({ walmart: () => ok([corn]), limits: { per: 2, all: Infinity } });
  assert.equal((await h.hit("/v1/price/078742054261")).status, 200);
  assert.equal((await h.hit("/v1/price/5000112637922")).status, 200);
  const lim = await h.hit("/v1/price/036000291452");
  assert.equal(lim.status, 429); assert.equal(lim.retry, "60");
  assert.equal((await h.hit("/v1/price/078742054261")).cache, "hit", "cached barcodes still answer while limited");
  assert.equal((await h.hit("/v1/price/078742054262")).status, 400);   // bad check digit
  assert.equal((await h.hit("/v1/price/201234928759")).status, 400);   // store label is not a catalog item
  assert.equal((await h.hit("/v1/price/078742054261", "OPTIONS")).status, 204);
  assert.equal((await h.hit("/health")).status, 401);
  const g = harness({ walmart: () => ok([corn]), limits: { per: Infinity, all: 1 } });
  assert.equal((await g.hit("/v1/price/078742054261")).status, 200);
  assert.equal((await g.hit("/v1/price/5000112637922")).status, 429, "the aggregate cap protects the shared key");
});

test("without the rate-limit bindings the route fails closed", async () => {
  const h = harness({ walmart: () => ok([corn]), bindings: false });
  const r = await h.hit("/v1/price/078742054261");
  assert.equal(r.status, 503); assert.equal(r.body.reason, "not configured");
  assert.equal(h.calls.length, 0);
});

test("a plain listing comes before a \"(N pack)\" bundle listing of the same barcode", async () => {
  const bundle = { ...corn, itemId: 3, salePrice: 5.22, name: "(6 pack) Great Value Corn" };
  const h = harness({ walmart: () => ok([bundle, corn]) });
  const a = await h.hit("/v1/price/078742054261");
  assert.equal(a.body.itemId, 1); assert.equal(a.body.price, 0.87);
  assert.deepEqual(a.body.listings.map((l) => l.itemId), [1, 3], "every listing is still returned, the bundle after the plain one");
});

// The unknown-barcode and shared-match routes (/v1/unknown, /v1/learned) are tested in unknown-route.test.mjs.

// ---------------------------------------------------------------- the Worker's own share of Walmart's daily call limit
test("every Walmart call the live check makes is counted per UTC hour; a cache hit is not a call", async () => {
  const h = harness({ walmart: async () => ok([corn]) });
  assert.equal((await h.hit("/v1/price/078742054261")).cache, "miss");
  assert.equal((await h.hit("/v1/price/078742054261")).cache, "hit");
  assert.equal((await h.hit("/v1/price/078742054261")).cache, "hit");
  await h.hit("/v1/price/096619261574");
  await h.hit("/v1/price/123");                                        // not a barcode: no call
  assert.equal(h.calls.length, 2);
  const hour = new Date().toISOString().slice(0, 13);
  const rows = h.learned().storage.db.prepare("SELECT * FROM calls").all().map((r) => ({ ...r }));
  assert.ok(rows.length >= 1 && rows.length <= 2 && rows.reduce((a, r) => a + r.n, 0) === 2, JSON.stringify(rows));
  assert.ok(rows.every((r) => /^\d{4}-\d\d-\d\dT\d\d$/.test(r.hour) && r.hour <= hour));
  assert.equal(h.learned().requests(), 2, "one Durable Object request per Walmart call, none for a cache hit or a refused barcode");
  const c = await h.hit("/v1/calls");
  assert.equal(c.status, 200); assert.equal(c.cors, "*"); assert.equal(c.cc, "no-store");
  assert.deepEqual(Object.keys(c.body).sort(), ["days", "last24h"], "exactly the shape the weekly check reads: calls per UTC day, and the last 24 hours");
  assert.equal(c.body.last24h, 2);
  assert.deepEqual(Object.values(c.body.days).reduce((a, n) => a + n, 0), 2);
  assert.ok(Object.keys(c.body.days).every((d) => /^\d{4}-\d\d-\d\d$/.test(d)) && Object.values(c.body.days).every(Number.isInteger));
  assert.equal((await h.hit("/health?token=secret")).body.WM_DAILY_RESERVE, 500, "the limit is on /health");
  assert.equal((await h.hit("/v1/calls", "POST")).status, 405);
  assert.equal((await h.hit("/v1/calls", "OPTIONS")).status, 204);
});

test("at the reserve the live check makes no new Walmart call: a rate-limited answer, cached answers still served", async () => {
  const h = harness({ walmart: async () => ok([corn]), reserve: "2" });
  assert.equal((await h.hit("/v1/price/078742054261")).status, 200);
  assert.equal((await h.hit("/v1/price/096619261574")).status, 200);
  const stopped = await h.hit("/v1/price/4099100012347");
  assert.equal(stopped.status, 429); assert.equal(stopped.body.ok, false); assert.equal(stopped.body.reason, "rate limited");
  assert.equal(stopped.retry, "3600"); assert.equal(stopped.cache, null, "the stop is not cached: the check works again when calls age out");
  assert.equal(h.calls.length, 2, "no third Walmart call");
  assert.equal((await h.hit("/v1/price/078742054261")).cache, "hit", "an answer already cached still goes out");
  assert.equal((await h.hit("/v1/calls")).body.last24h, 2);
  // the token-gated test routes are counted against the same share and stop with it
  const t = await h.hit("/search?q=corn&token=secret");
  assert.equal(t.status, 502); assert.equal(t.body.walmart_status, 429); assert.match(t.body.response, /daily call limit/);
  assert.equal(h.calls.length, 2);
});

test("the count is a rolling 24 hours: calls age out by the hour, and old hours are dropped after 45 days", async () => {
  const mod = await import("../../pipeline/src/index.js");
  const { obj, storage } = learnedBinding(mod);
  const T = Date.parse("2026-12-22T14:30:00Z"), H = 3600000;
  for (let i = 0; i < 3; i++) assert.equal(obj.spend({ limit: 99, now: T - 26 * H }).ok, true);     // 26 hours ago: outside
  for (let i = 0; i < 4; i++) assert.equal(obj.spend({ limit: 99, now: T - 24 * H }).ok, true);     // the hour 24 back: inside
  assert.deepEqual(obj.spend({ limit: 5, now: T }), { ok: true, used: 5, limit: 5 });
  assert.deepEqual(obj.spend({ limit: 5, now: T }), { ok: false, reason: "daily limit", used: 5, limit: 5 });
  assert.equal(obj.spend({ limit: 5, now: T + H }).ok, true, "an hour later the oldest hour has left the window");
  assert.equal(obj.spend({ limit: 0, now: T + 40 * H }).ok, false, "a reserve of 0 switches the Worker's Walmart calls off");
  const j = JSON.parse(obj.callsJson(T + H));
  assert.deepEqual(j, { days: { "2026-12-21": 7, "2026-12-22": 2 }, last24h: 2 });
  storage.db.prepare("INSERT INTO calls (hour, n) VALUES ('2026-10-01T00', 9)").run();
  globalThis.fetch = async () => new Response("", { status: 404 });
  await obj.sync("https://raw.example/lookup", T);
  assert.equal(storage.db.prepare("SELECT COUNT(*) AS n FROM calls WHERE hour < '2026-11-01'").get().n, 0);
  assert.equal(storage.db.prepare("SELECT COUNT(*) AS n FROM calls").get().n, 4);
});

test("without the counter no Walmart call is made (it fails closed); the reserve setting is read strictly", async () => {
  const h = harness({ walmart: async () => ok([corn]), counter: false });
  const r = await h.hit("/v1/price/078742054261");
  assert.equal(r.status, 503); assert.equal(r.body.reason, "not configured"); assert.equal(h.calls.length, 0);
  assert.equal((await h.hit("/v1/calls")).status, 503);
  const broken = harness({ walmart: async () => ok([corn]), counter: false });
  broken.env.LEARNED = { idFromName: (n) => n, get: () => ({ fetch: async () => { throw new Error("Durable Object unavailable"); } }) };
  const b = await broken.hit("/v1/price/078742054261");
  assert.equal(b.status, 429); assert.equal(broken.calls.length, 0, "a count that cannot be made is a call that is not made");
  const { callReserve } = await import("../../pipeline/src/index.js");
  assert.equal(callReserve({}), 500); assert.equal(callReserve({ WM_DAILY_RESERVE: "250" }), 250); assert.equal(callReserve({ WM_DAILY_RESERVE: "0" }), 0);
  for (const bad of ["many", "-1", "1.5", "99999", "5001", ""]) assert.equal(callReserve({ WM_DAILY_RESERVE: bad }), 500, bad);
  const { readFileSync } = await import("node:fs");
  const toml = readFileSync(new URL("../../pipeline/wrangler.toml", import.meta.url), "utf8");
  const sched = JSON.parse(readFileSync(new URL("../../data/schedule.json", import.meta.url), "utf8"));
  assert.equal(Number(/^WM_DAILY_RESERVE = "(\d+)"$/m.exec(toml)[1]), sched.walmart_calls.reserve, "the Worker's share is the pipeline's reserve");
  assert.ok(sched.walmart_calls.per_day <= 5000);
});
