// The pipeline Worker's unknown-barcode loop: POST|GET /v1/unknown, POST|GET /v1/learned, and the cron's reading of the
// pipeline's public answer log (docs/DECISIONS.md 2026-12-22). The Durable Object runs for real on an in-memory SQLite
// (node:sqlite behind the two calls the class uses), so the SQL, the vote rules and the row caps are what is tested; the
// route is tested with the binding the way Cloudflare presents it (idFromName/get -> stub.fetch). No network: fetch is a
// stub that serves the log.
import { test } from "node:test";
import assert from "node:assert/strict";
import { sqlStorage } from "./_do.mjs";

const mod = () => import("../../pipeline/src/index.js");
const BASE = "https://raw.example/o/r/data-store/lookup";
const T0 = Date.parse("2026-12-22T15:00:00Z"), MIN = 60000, DAY = 86400000;
async function harness({ binding = true, per = Infinity, all = Infinity, files = {}, storage = sqlStorage(), broken = null } = {}) {
  const m = await mod();
  const obj = new m.Learned({ storage }, {});
  let t = T0, far = T0;
  Date.now = () => t;                     // the routes stamp what they write with Date.now(): the tests move it
  const fetched = [];
  globalThis.fetch = async (url) => {
    fetched.push(String(url));
    const body = files[String(url).replace(`${BASE}/`, "")];
    return body === undefined ? new Response("not found", { status: 404 }) : new Response(typeof body === "string" ? body : JSON.stringify(body), { status: 200 });
  };
  let nPer = 0, nAll = 0;
  const env = { ADMIN_TOKEN: "secret", ANSWERS_URL: BASE, GH_REPO: "o/r",
    PRICE_LIMITER: { async limit() { return { success: ++nPer <= per }; } },
    PRICE_GLOBAL_LIMITER: { async limit({ key }) { assert.ok(key === "unknown" || key === "learned", key); return { success: ++nAll <= all }; } },
    ...(binding ? { LEARNED: { idFromName: (n) => n, get: () => ({ fetch: (r) => (broken ? broken(r) : obj.fetch(r)) }) } } : {}) };
  const hit = async (method, path, body) => {
    const r = await m.default.fetch(new Request(`https://w.example${path}`, { method, ...(body !== undefined ? { body: typeof body === "string" ? body : JSON.stringify(body), headers: { "content-type": "application/json" } } : {}) }), env, { waitUntil: (p) => p });
    return { status: r.status, cors: r.headers.get("access-control-allow-origin"), methods: r.headers.get("access-control-allow-methods"), cc: r.headers.get("cache-control"), body: r.status === 204 ? null : await r.json() };
  };
  return { m, obj, env, hit, files, fetched, storage, sync: (now) => obj.sync(BASE, now ?? t), later: (ms) => { t += ms; return t; }, now: () => t,
    // the two lists as they would be built now (the routes keep them a minute and 15 minutes)
    list: () => JSON.parse(obj.listJson(null, (far = Math.max(far, t) + 16 * MIN))), waiting: () => JSON.parse(obj.unknownJson((far = Math.max(far, t) + 16 * MIN))),
    restart: () => harness({ binding, per, all, files, storage }) };
}
// a log of answers the way crawler/lookup.py publishes it: lookup/answers.json + lookup/log/g<gen>-<page>.json
function log(files, records, { gen = 1, size = 200 } = {}) {
  for (const k of Object.keys(files)) delete files[k];
  records.forEach((r, i) => { r.seq = i + 1; });
  files["answers.json"] = { gen, seq: records.length, page_size: size };
  for (let p = 0; p * size < records.length; p++) files[`log/g${String(gen).padStart(4, "0")}-${String(p).padStart(6, "0")}.json`] = { gen, page: p, records: records.slice(p * size, (p + 1) * size) };
}
const CLANCYS = "04099100012347", CORN = "00078742054261", CORN2 = "00078742054278", KIRKLAND = "00096619261574";
const tag = (n) => `${n}`.repeat(16).slice(0, 16).replace(/[^0-9a-f]/g, "a");
const gt = (i) => { const b = String(4000000000000 + i); let x = 0; for (let k = 0; k < b.length; k++) x += Number(b[b.length - 1 - k]) * (k % 2 === 0 ? 3 : 1); return (`0${b}${(10 - (x % 10)) % 10}`).slice(-14); };
const count = (h, table, where = "1 = 1", ...a) => h.storage.db.prepare(`SELECT COUNT(*) AS n FROM ${table} WHERE ${where}`).get(...a).n;

test("POST /v1/unknown keeps the number and a count of the days it was reported, and nothing else", async () => {
  const h = await harness();
  const a = await h.hit("POST", "/v1/unknown", { gtins: ["096619261574", "4099100012347", "096619261574"], name: "Kirkland nuts", q: "nuts", tally: 12 });
  assert.equal(a.status, 200); assert.deepEqual(a.body, { ok: true, stored: 2, known: 0 }); assert.equal(a.cors, "*"); assert.equal(a.cc, "no-store");
  assert.deepEqual((await h.hit("POST", "/v1/unknown", { gtin: "00096619261574" })).body, { ok: true, stored: 1, known: 0 }, "one barcode can be sent alone");
  const rows = () => h.storage.db.prepare("SELECT * FROM unknown ORDER BY gtin").all();
  assert.deepEqual(rows().map((r) => [r.gtin, r.n, r.state]), [[KIRKLAND, 1, "waiting"], [CLANCYS, 1, "waiting"]], "the same day again does not raise the count");
  assert.deepEqual(Object.keys(rows()[0]).sort(), ["first", "gtin", "last", "n", "state"], "a barcode, a count, two times and a state: no text, no caller");
  const list = (await h.hit("GET", "/v1/unknown")).body;
  assert.deepEqual(list, { ok: true, count: 2, unknown: [{ gtin: KIRKLAND, n: 1, state: "waiting" }, { gtin: CLANCYS, n: 1, state: "waiting" }], matches: [] }, "the pipeline reads numbers and counts only");
  assert.equal(h.fetched.length, 0, "no Walmart call, no other request");
  // repeating a report cannot move a barcode up the pipeline's order: one count a UTC day, however often it is sent
  for (let i = 0; i < 30; i++) { h.later(MIN); await h.hit("POST", "/v1/unknown", { gtins: [KIRKLAND] }); }
  assert.equal(rows()[0].n, 1);
  h.later(DAY);
  for (let i = 0; i < 3; i++) await h.hit("POST", "/v1/unknown", { gtins: [KIRKLAND] });
  assert.deepEqual(rows().map((r) => [r.gtin, r.n]), [[KIRKLAND, 2], [CLANCYS, 1]], "the next day: one more");
  assert.equal(rows()[0].last, h.now()); assert.equal(rows()[0].first, T0);
});

test("/v1/unknown validates strictly, rate-limits, answers preflight and fails closed", async () => {
  const h = await harness({ per: 1 });
  for (const bad of [{ gtins: ["096619261575"] }, { gtins: ["201234928759"] }, { gtins: ["12345"] }, { gtins: [] }, { gtins: [{ a: 1 }, null, true] }, { gtin: "abc" }, {}]) {
    assert.equal((await h.hit("POST", "/v1/unknown", bad)).status, 400, JSON.stringify(bad));   // wrong check digit, a store label, too short, nothing
  }
  assert.equal((await h.hit("POST", "/v1/unknown", "{not json")).status, 400);
  assert.equal((await h.hit("POST", "/v1/unknown", { gtins: ["096619261574", "096619261575"] })).body.stored, 1, "the valid one of a mixed report is kept");
  const limited = await h.hit("POST", "/v1/unknown", { gtins: ["096619261574"] });
  assert.equal(limited.status, 429, "the caller's limit is charged for valid reports only");
  const g = await harness({ all: 1 });
  assert.equal((await g.hit("POST", "/v1/unknown", { gtins: ["096619261574"] })).status, 200);
  assert.equal((await g.hit("POST", "/v1/unknown", { gtins: ["4099100012347"] })).status, 429, "a limit over all callers bounds the writes");
  const big = await harness();
  const many = Array.from({ length: 60 }, (_, i) => { const b = `0412345${String(i).padStart(4, "0")}`; let s = 0; for (let k = 0; k < b.length; k++) s += Number(b[b.length - 1 - k]) * (k % 2 === 0 ? 3 : 1); return b + ((10 - (s % 10)) % 10); });
  assert.equal((await big.hit("POST", "/v1/unknown", { gtins: many })).body.stored, 20, "at most 20 barcodes a report");
  const pre = await h.hit("OPTIONS", "/v1/unknown");
  assert.equal(pre.status, 204); assert.match(pre.methods, /POST/);
  assert.equal((await h.hit("PUT", "/v1/unknown")).status, 405);
  const none = await harness({ binding: false });
  assert.equal((await none.hit("GET", "/v1/unknown")).status, 503);
  assert.equal((await none.hit("POST", "/v1/unknown", { gtins: ["096619261574"] })).status, 503);
});

test("a volunteer's match is one phone's vote and does not spread by itself", async () => {
  const h = await harness();
  assert.deepEqual((await h.hit("GET", "/v1/learned")).body, { ok: true, version: 0, count: 0, learned: [], found: [], names: [] });
  const a = await h.hit("POST", "/v1/learned", { gtin: "096619261574", upc: CORN, title: "  Great Value   Corn ", tag: tag(1), n: 99 });
  assert.equal(a.status, 200); assert.deepEqual(a.body, { ok: true, gtin: KIRKLAND, votes: 1, learned: null });
  assert.equal((await h.hit("POST", "/v1/learned", { gtin: KIRKLAND, upc: CORN, title: "Great Value Corn", tag: tag(1) })).body.votes, 1, "the same phone again is still one phone");
  assert.equal((await h.hit("GET", "/v1/learned")).body.count, 0);
  assert.deepEqual((await h.hit("GET", "/v1/unknown")).body.matches, [{ gtin: KIRKLAND, upc: CORN, n: 1 }], "the pipeline is given the match to judge: two numbers and a count");
  const v = h.storage.db.prepare("SELECT * FROM votes").all();
  assert.deepEqual({ ...v[0], at: 0 }, { gtin: KIRKLAND, tag: tag(1), upc: CORN, title: "Great Value Corn", at: 0, open: 1 }, "what is kept of a phone is its tag for this barcode (open: no source has judged the match yet)");
});

const vote = (h, n, upc = CORN, extra = {}) => h.hit("POST", "/v1/learned", { gtin: KIRKLAND, upc, title: upc === CORN ? "Great Value Corn" : "Other", tag: tag(n), ...extra });

test("when no source knows the barcode, the match spreads after a second, different phone agrees at least ten minutes later", async () => {
  const h = await harness();
  await h.hit("POST", "/v1/unknown", { gtins: [KIRKLAND] });
  await vote(h, 1);
  h.later(9 * MIN);
  const soon = await vote(h, 2);
  assert.equal(soon.body.votes, 2); assert.equal(soon.body.learned, null);
  log(h.files, [{ gtin: KIRKLAND, kind: "none", retry: true }]);
  assert.equal((await h.sync()).applied, 1);
  assert.equal(h.list().count, 0, "two tags within ten minutes are not yet two volunteers, even when no source knows the barcode");
  assert.deepEqual(h.waiting(), { ok: true, count: 0, unknown: [], matches: [] }, "found nowhere: nothing waits for its first lookup, nothing is left to judge");
  h.later(MIN);                                            // ten minutes after the first vote
  const third = await vote(h, 3);
  assert.deepEqual({ ...third.body.learned, at: 0 }, { gtin: KIRKLAND, kind: "match", upc: CORN, title: "Great Value Corn", why: "two volunteers", at: 0 });
  assert.equal(h.list().count, 1);
  // the other order: the second phone comes ten minutes later, the pipeline's "known nowhere" after that
  const g = await harness();
  await vote(g, 1); g.later(10 * MIN);
  assert.equal((await vote(g, 2)).body.learned, null, "two phones agree, but the pipeline has not looked the barcode up yet");
  log(g.files, [{ gtin: KIRKLAND, kind: "none", retry: false }]); await g.sync();
  assert.equal(g.list().learned[0].why, "two volunteers");
  // phones that send no tag, or one that is not a tag, are one unnamed phone together
  const u = await harness();
  log(u.files, [{ gtin: KIRKLAND, kind: "none", retry: false }]); await u.sync();
  await u.hit("POST", "/v1/learned", { gtin: KIRKLAND, upc: CORN, title: "x" }); u.later(11 * MIN);
  assert.equal((await u.hit("POST", "/v1/learned", { gtin: KIRKLAND, upc: CORN, title: "x", tag: "NOT-HEX" })).body.learned, null);
  assert.equal(count(u, "votes"), 1);
  assert.equal((await u.hit("POST", "/v1/learned", { gtin: KIRKLAND, upc: CORN, title: "x", tag: tag(5) })).body.learned.why, "two volunteers");
});

test("a tie spreads nothing, and the item with more counted votes wins", async () => {
  const h = await harness();
  log(h.files, [{ gtin: KIRKLAND, kind: "none", retry: true }]); await h.sync();
  await vote(h, 1); await vote(h, 2, CORN2); h.later(10 * MIN);
  await vote(h, 3); 
  assert.equal((await vote(h, 4, CORN2)).body.learned.upc, CORN, "it spread when the third vote arrived");
  const g = await harness();
  log(g.files, [{ gtin: KIRKLAND, kind: "none", retry: true }]); await g.sync();
  for (const [n, upc] of [[1, CORN], [2, CORN2]]) g.obj.vote({ gtin: KIRKLAND, upc, tag: tag(n), title: "x", at: T0 });
  g.obj.vote({ gtin: KIRKLAND, upc: CORN, tag: tag(3), title: "x", at: T0 + 10 * MIN - 1 });      // a millisecond too soon
  assert.equal(g.obj.vote({ gtin: KIRKLAND, upc: CORN2, tag: tag(4), title: "x", at: T0 + 10 * MIN }).learned.upc, CORN2, "three phones to two, but only CORN2 has two counted votes");
  const t = g.m.tally([{ upc: "a", at: 0, title: "" }, { upc: "a", at: 10 * MIN, title: "" }, { upc: "b", at: 5, title: "" }, { upc: "b", at: 10 * MIN + 5, title: "" }]);
  assert.deepEqual(t.map((v) => [v.upc, v.n, v.q]), [["b", 2, 2], ["a", 2, 2]]);
  assert.equal(g.m.spreadOf(KIRKLAND, { kind: "none" }, t), null, "two each: nothing spreads");
});

test("a match two volunteers spread is replaced only by the pipeline's answer, never by more votes", async () => {
  const h = await harness();
  log(h.files, [{ gtin: KIRKLAND, kind: "none", retry: true }]); await h.sync();
  await vote(h, 1); h.later(10 * MIN);
  assert.equal((await vote(h, 2)).body.learned.upc, CORN);
  // four more tags for another item, each ten minutes apart: by the count alone the other item would win 4 to 2
  let r;
  for (const n of [3, 4, 5, 6]) { h.later(10 * MIN); r = await vote(h, n, CORN2); }
  assert.equal(r.body.votes, 6);
  assert.deepEqual([r.body.learned.upc, r.body.learned.why], [CORN, "two volunteers"], "it stands");
  assert.equal(h.list().learned[0].upc, CORN);
  await h.sync(h.now() + 4 * DAY);                         // the hourly sweep does not overturn it either
  assert.equal(h.list().learned[0].upc, CORN);
  // the pipeline's "known nowhere" again, or its forgetting the barcode, changes nothing
  log(h.files, [{ gtin: KIRKLAND, kind: "none", retry: true }, { gtin: KIRKLAND, kind: "none", retry: false }, { gtin: KIRKLAND, kind: "gone" }]); await h.sync();
  assert.equal(h.list().learned[0].upc, CORN);
  // an answer of the pipeline that names the product replaces it
  log(h.files, [...Array(3).fill({ gtin: KIRKLAND, kind: "none" }), { gtin: KIRKLAND, kind: "name", src: "usda", brand: "Kirkland Signature", name: "Mixed Nuts", quantity: "40 oz", disagree: [CORN, CORN2] }]);
  await h.sync();
  assert.deepEqual(h.list(), { ok: true, version: h.list().version, count: 1, learned: [], found: [], names: [{ gtin: KIRKLAND, kind: "name", src: "usda", brand: "Kirkland Signature", name: "Mixed Nuts", quantity: "40 oz" }] });
  // its own phones can take it back: Undo by one of the two (a tag nobody else can send: it is a hash of the phone's own number)
  const g = await harness();
  log(g.files, [{ gtin: KIRKLAND, kind: "none", retry: true }]); await g.sync();
  await vote(g, 1); g.later(10 * MIN); await vote(g, 2);
  assert.equal((await vote(g, 9, CORN, { forget: true })).body.votes, 2, "Undo of a match the phone does not hold changes nothing");
  assert.equal((await vote(g, 9, CORN2, { forget: true })).body.learned.upc, CORN);
  const undone = await vote(g, 2, CORN, { forget: true });
  assert.equal(undone.body.votes, 1); assert.equal(undone.body.learned, null, "one of the two took its vote back");
  // ... or move its vote to another item
  g.later(10 * MIN); assert.equal((await vote(g, 2)).body.learned.upc, CORN);
  assert.equal((await vote(g, 2, CORN2)).body.learned, null, "one phone changing its mind moves its vote");
});

test("six phones are remembered for a barcode: a seventh is refused and none is pushed out", async () => {
  const h = await harness();
  log(h.files, [{ gtin: KIRKLAND, kind: "none", retry: true }]); await h.sync();
  await vote(h, 1); h.later(10 * MIN); await vote(h, 2);
  for (const n of [3, 4, 5, 6]) await vote(h, n, CORN2);
  const before = h.storage.db.prepare("SELECT tag, upc, at FROM votes ORDER BY tag").all();
  for (const n of [7, 8, 9]) {
    h.later(10 * MIN);
    const r = await vote(h, n, CORN2);
    assert.equal(r.status, 409); assert.deepEqual([r.body.ok, r.body.reason, r.body.votes, r.body.learned.upc], [false, "full", 6, CORN]);
  }
  assert.deepEqual(h.storage.db.prepare("SELECT tag, upc, at FROM votes ORDER BY tag").all(), before, "the first six stand as they were");
  assert.equal(count(h, "votes", "gtin = ? AND upc = ?", KIRKLAND, CORN), 2, "the real votes are still there");
  // a phone that is remembered can still change or take back its vote; then there is room for one more
  assert.equal((await vote(h, 6, CORN)).status, 200);
  assert.equal((await vote(h, 6, CORN, { forget: true })).body.votes, 5);
  assert.equal((await vote(h, 7, CORN2)).status, 200);
});

test("without any answer from the pipeline for three days, two phones agreeing ten minutes apart are enough", async () => {
  const h = await harness();
  h.obj.vote({ gtin: KIRKLAND, upc: CORN, tag: tag(1), title: "Great Value Corn", at: T0 });
  h.obj.vote({ gtin: KIRKLAND, upc: CORN, tag: tag(2), title: "Great Value Corn", at: T0 + 10 * MIN });
  h.obj.vote({ gtin: CLANCYS, upc: CORN, tag: tag(1), title: "Great Value Corn", at: T0 });
  h.obj.vote({ gtin: CLANCYS, upc: CORN, tag: tag(2), title: "Great Value Corn", at: T0 + 1000 });    // a second later: not two volunteers
  await h.sync(T0 + 2 * DAY);
  assert.equal(h.list().count, 0, "two days: still waiting for the lookup");
  await h.sync(T0 + 3 * DAY + 3600000);
  assert.deepEqual(h.list().learned.map((e) => [e.gtin, e.why]), [[KIRKLAND, "two volunteers"]]);
});

test("the three-day sweep takes the oldest first and goes on from where it ended, so barcodes that never resolve cannot starve the rest", async () => {
  const h = await harness();
  // 120 barcodes with two items at two counted votes each (a tie: they never resolve), all older than the real one
  for (let i = 0; i < 120; i++) for (const [k, upc] of [[0, CORN], [1, CORN2]]) {
    h.obj.vote({ gtin: gt(i), upc, tag: tag(1 + k), title: "x", at: T0 + i });
    h.obj.vote({ gtin: gt(i), upc, tag: tag(3 + k), title: "x", at: T0 + i + 10 * MIN });
  }
  // (the real barcode's number sorts after all of theirs, and its votes are newer: whatever order a sweep of 50 takes, it is not in the first)
  const REAL = "90000000000001";
  assert.ok(REAL > gt(119) && gt(0) > KIRKLAND);
  h.obj.vote({ gtin: REAL, upc: CORN, tag: tag(1), title: "right", at: T0 + 1000 });
  h.obj.vote({ gtin: REAL, upc: CORN, tag: tag(2), title: "right", at: T0 + 1000 + 10 * MIN });
  const seen = [];
  for (let hour = 1; hour <= 6; hour++) { await h.sync(T0 + 3 * DAY + hour * 3600001); seen.push(h.list().count); }
  assert.equal(seen.at(-1), 1, `the real pair is reached: ${seen}`);
  assert.ok(seen.indexOf(1) <= 4, `within a few hourly sweeps of 50: ${seen}`);
  assert.deepEqual(h.list().learned.map((e) => e.gtin), [REAL]);
  // and the sweep starts over when it reached the end: a pair that became due later is found too
  h.obj.vote({ gtin: KIRKLAND, upc: CORN, tag: tag(1), title: "right", at: T0 + DAY });
  h.obj.vote({ gtin: KIRKLAND, upc: CORN, tag: tag(2), title: "right", at: T0 + DAY + 10 * MIN });
  for (let hour = 1; hour <= 8; hour++) await h.sync(T0 + 4 * DAY + 11 * MIN + hour * 3600001);
  assert.deepEqual(h.list().learned.map((e) => e.gtin).sort(), [KIRKLAND, REAL].sort());
});

test("a source's name decides: an agreeing match spreads with the source named, a disagreeing one gives way to the source's answer", async () => {
  const h = await harness();
  const equiv = { gtin: CLANCYS, kind: "equiv", src: "usda", brand: "Clancy's", name: "Baked Potato Crisps", quantity: "6 oz", est: 189, conf: "medium", tier: true, basis: CORN2, basis_id: 55, at: "2026-12-22", agree: [], disagree: [] };
  await h.hit("POST", "/v1/unknown", { gtins: [CLANCYS] });
  log(h.files, [equiv]); await h.sync();
  let list = h.list();
  assert.deepEqual(list.found, [{ gtin: CLANCYS, kind: "equiv", src: "usda", brand: "Clancy's", name: "Baked Potato Crisps", quantity: "6 oz", est: 189, conf: "medium", tier: true, basis: CORN2, basis_id: 55, at: "2026-12-22" }], "what the pipeline found reaches every phone");
  assert.equal(h.waiting().count, 0, "an answered barcode no longer waits");
  assert.deepEqual((await h.hit("POST", "/v1/unknown", { gtins: [CLANCYS] })).body, { ok: true, stored: 0, known: 1 }, "and is not queued again");
  // a volunteer matches it: not judged yet, so the source's answer stays
  const v = await h.hit("POST", "/v1/learned", { gtin: CLANCYS, upc: CORN, title: "Great Value Corn", tag: tag(1) });
  assert.equal(v.body.learned.kind, "equiv");
  assert.deepEqual(h.waiting().matches, [{ gtin: CLANCYS, upc: CORN, n: 1 }]);
  // the pipeline judged it: it disagrees with the name, so it does not spread, even with two phones
  log(h.files, [equiv, { ...equiv, disagree: [CORN] }]); await h.sync();
  h.later(10 * MIN);
  await h.hit("POST", "/v1/learned", { gtin: CLANCYS, upc: CORN, title: "Great Value Corn", tag: tag(2) });
  list = h.list();
  assert.equal(list.learned.length, 0); assert.equal(list.found[0].kind, "equiv");
  assert.deepEqual(h.waiting().matches, [], "a judged match is not asked about again");
  assert.equal(count(h, "votes", "open = 1"), 0);
  // another volunteer picks an item that agrees with the name: it spreads at once, with the source as the reason
  await h.hit("POST", "/v1/learned", { gtin: CLANCYS, upc: CORN2, title: "Great Value Baked Potato Crisps", tag: tag(3) });
  log(h.files, [equiv, { ...equiv, disagree: [CORN] }, { ...equiv, disagree: [CORN], agree: [CORN2] }]); await h.sync();
  list = h.list();
  assert.deepEqual(list.found, []);
  assert.deepEqual({ ...list.learned[0], at: 0 }, { gtin: CLANCYS, kind: "match", upc: CORN2, title: "Great Value Baked Potato Crisps", why: "usda", at: 0 });
});

test("a Walmart item in the price list is an exact answer; a name alone is a hint", async () => {
  const h = await harness();
  await h.hit("POST", "/v1/unknown", { gtins: [KIRKLAND, CLANCYS] });
  log(h.files, [
    { gtin: KIRKLAND, kind: "item", src: "walmart", upc: CORN, id: 10315162, title: "Great Value Golden Sweet Whole Kernel Corn, 15 oz", at: "2026-12-22" },
    { gtin: CLANCYS, kind: "name", src: "openfoodfacts", brand: "Clancy's", name: "Kettle Chips", quantity: "", at: "2026-12-22" },
    { gtin: "00012345678905", kind: "bogus" }, { gtin: "123", kind: "none" }, { gtin: CORN2, kind: "equiv", name: "No price", est: 0 },
  ]);
  assert.equal((await h.sync()).applied, 5, "records that are not understood are passed over, not applied");
  const list = (await h.hit("GET", "/v1/learned")).body;
  assert.deepEqual(list.learned, [{ gtin: KIRKLAND, kind: "item", upc: CORN, id: 10315162, title: "Great Value Golden Sweet Whole Kernel Corn, 15 oz", why: "walmart", at: "2026-12-22" }]);
  assert.deepEqual(list.names, [{ gtin: CLANCYS, kind: "name", src: "openfoodfacts", brand: "Clancy's", name: "Kettle Chips", quantity: "" }]);
  assert.equal(count(h, "answers"), 2); assert.equal(count(h, "unknown"), 0, "answered: they wait no longer");
  // a volunteer's different item for a barcode Walmart itself lists never replaces Walmart's, with any number of phones
  assert.equal((await h.hit("POST", "/v1/learned", { gtin: KIRKLAND, upc: CORN2, title: "Other", tag: tag(1) })).body.learned.kind, "item");
  h.later(10 * MIN);
  assert.equal((await h.hit("POST", "/v1/learned", { gtin: KIRKLAND, upc: CORN2, title: "Other", tag: tag(2) })).body.learned.kind, "item");
  // the same version again costs the phone nothing
  assert.deepEqual((await h.hit("GET", `/v1/learned?v=${list.version}`)).body, { ok: true, version: list.version, same: true });
  assert.equal((await h.hit("GET", "/v1/learned?v=0")).body.count, 2);
});

test("a barcode the pipeline forgot starts over: by its 'gone' record, or by a log written afresh without it", async () => {
  const h = await harness();
  await h.hit("POST", "/v1/unknown", { gtins: [KIRKLAND, CLANCYS] });
  const none = (g, retry) => ({ gtin: g, kind: "none", retry });
  log(h.files, [none(KIRKLAND, true), none(CLANCYS, true), none(KIRKLAND, false), none(CLANCYS, false)]); await h.sync();
  assert.deepEqual(h.storage.db.prepare("SELECT gtin, state FROM unknown ORDER BY gtin").all().map((r) => r.state), ["dropped", "dropped"]);
  assert.deepEqual((await h.hit("POST", "/v1/unknown", { gtins: [KIRKLAND] })).body, { ok: true, stored: 1, known: 0 });
  assert.equal(h.waiting().count, 0, "dropped: scanned again, it is still not looked up");
  // 1. the "gone" record
  log(h.files, [none(KIRKLAND, true), none(CLANCYS, true), none(KIRKLAND, false), none(CLANCYS, false), { gtin: KIRKLAND, kind: "gone" }]); await h.sync();
  assert.equal(count(h, "unknown", "gtin = ?", KIRKLAND), 0); assert.equal(count(h, "answers", "gtin = ?", KIRKLAND), 0);
  h.later(DAY);
  assert.deepEqual((await h.hit("POST", "/v1/unknown", { gtins: [KIRKLAND] })).body, { ok: true, stored: 1, known: 0 });
  assert.deepEqual(h.waiting().unknown, [{ gtin: KIRKLAND, n: 1, state: "waiting" }], "it waits for a lookup like a new barcode");
  // 2. generation 2 holds no record for the other one (the pipeline wrote its log afresh in the run that forgot it)
  log(h.files, [], { gen: 2 }); await h.sync();
  assert.equal(count(h, "answers"), 0); assert.equal(count(h, "unknown", "gtin = ?", CLANCYS), 0, "the row that said 'dropped' went with the answer");
  assert.deepEqual((await h.hit("POST", "/v1/unknown", { gtins: [CLANCYS] })).body, { ok: true, stored: 1, known: 0 });
  assert.deepEqual(h.waiting().unknown.map((u) => [u.gtin, u.state]), [[KIRKLAND, "waiting"], [CLANCYS, "waiting"]]);
  // 3. a row that still says "dropped" while its answer is gone (an answer pruned at the cap) waits again on the next report
  h.storage.db.prepare("UPDATE unknown SET state = 'dropped' WHERE gtin = ?").run(CLANCYS);
  h.later(DAY);
  await h.hit("POST", "/v1/unknown", { gtins: [CLANCYS] });
  assert.deepEqual({ ...h.storage.db.prepare("SELECT state, n FROM unknown WHERE gtin = ?").get(CLANCYS) }, { state: "waiting", n: 2 });
  assert.equal(h.obj.stats().unknown, count(h, "unknown")); assert.equal(JSON.parse(h.obj.meta("tally")).unknown, 2, "the kept row count followed every change");
});

test("the cron reads the log in order, a bounded number at a time, and a rewritten log replaces the old answers", async () => {
  const h = await harness();
  const recs = Array.from({ length: 150 }, (_, i) => ({ gtin: gt(i), kind: "name", src: "usda", brand: "B", name: `Product ${i}`, at: "2026-12-22" }));
  log(h.files, recs, { size: 100 });
  assert.equal((await h.sync(T0)).reason, undefined);
  assert.deepEqual([h.obj.stats().seq, h.obj.stats().answers], [60, 60], "60 answers a tick");
  assert.deepEqual(h.fetched.map((u) => u.replace(`${BASE}/`, "")), ["answers.json", "log/g0001-000000.json"], "two small files a tick");
  await h.sync(T0); assert.equal(h.obj.stats().seq, 100, "to the end of the first page");
  const third = await h.sync(T0); assert.equal(third.applied, 50); assert.equal(third.behind, 0);
  const before = h.fetched.length;
  assert.equal((await h.sync(T0)).applied, 0); assert.equal(h.fetched.length, before + 1, "nothing new: the index alone is read");
  assert.equal(h.list().names.length, 150);
  // a page that is behind its index (the two are cached apart), or has a gap, is taken as far as it goes
  log(h.files, [...recs, { gtin: gt(900), kind: "name", name: "Late", src: "usda" }, { gtin: gt(901), kind: "name", name: "Later", src: "usda" }], { size: 100 });
  h.files["log/g0001-000001.json"].records.splice(50, 1);            // record 151 missing
  assert.equal((await h.sync(T0)).applied, 0); assert.equal(h.obj.stats().seq, 150);
  delete h.files["log/g0001-000001.json"];
  assert.equal((await h.sync(T0)).reason, "page not there yet");
  // generation 2: the pipeline wrote the log afresh with fewer answers; the old ones stay until it is read through
  log(h.files, recs.slice(0, 70).map((r) => ({ ...r, name: `${r.name} again` })), { gen: 2, size: 100 });
  await h.sync(T0);
  assert.deepEqual([h.obj.stats().gen, h.obj.stats().seq, h.obj.stats().answers], [2, 60, 150]);
  await h.sync(T0);
  assert.deepEqual([h.obj.stats().seq, h.obj.stats().answers, h.list().names.length], [70, 70, 70]);
  assert.ok(h.list().names.every((n) => n.name.endsWith("again")));
  // the pipeline lost its state and its log goes on under the same generation with a lower seq: read again from its start
  log(h.files, [{ gtin: gt(5000), kind: "name", src: "usda", brand: "B", name: "After the loss" }], { gen: 2, size: 100 });
  const again = await h.sync();
  assert.deepEqual([again.applied, again.gen, again.seq, again.behind], [1, 2, 1, 0]);
  assert.deepEqual(h.list().names.map((n) => n.name), ["After the loss"], "and what that log no longer holds is gone");
  // the index names the size its pages are cut by: a new generation with another size is read by that size
  log(h.files, recs.slice(0, 130), { gen: 3, size: 50 });
  for (let i = 0; i < 4; i++) await h.sync();
  assert.deepEqual([h.obj.stats().gen, h.obj.stats().seq, h.obj.stats().answers], [3, 130, 130]);
  assert.ok(h.fetched.includes(`${BASE}/log/g0003-000002.json`) && !h.fetched.includes(`${BASE}/log/g0003-000003.json`), "three pages of 50");
  // a copy of an earlier index (the host serves copies up to five minutes old) does not send the reading back
  const idx = { ...h.files["answers.json"], updated: "2026-12-22T16:00:00+00:00" };
  h.files["answers.json"] = idx; await h.sync();
  h.files["answers.json"] = { gen: 2, seq: 1, page_size: 100, updated: "2026-12-22T15:00:00+00:00" };
  assert.equal((await h.sync()).reason, "an older copy of the index"); assert.equal(h.obj.stats().gen, 3); assert.equal(h.obj.stats().answers, 130);
  h.files["answers.json"] = idx;
  assert.deepEqual([(await h.sync()).applied, h.obj.stats().answers], [0, 130]);
  // nothing published yet, an unreadable index and a failing host stop nothing
  const e = await harness();
  assert.equal((await e.sync(T0)).reason, "no answers published yet");
  e.files["answers.json"] = { gen: "x" }; assert.equal((await e.sync(T0)).reason, "index not understood");
  e.files["answers.json"] = { gen: 1, seq: 3, page_size: 9000 }; assert.equal((await e.sync(T0)).reason, "index not understood");
  e.files["answers.json"] = "<html>"; assert.equal((await e.sync(T0)).ok, false);
  globalThis.fetch = async () => new Response("", { status: 500 }); assert.match((await e.sync(T0)).reason, /HTTP 500/);
});

test("a day's new barcodes and votes are bounded whoever sends them: beyond 2,000 the POST answers 429 and writes nothing", async () => {
  const h = await harness();
  const report = (from, n = 20) => h.hit("POST", "/v1/unknown", { gtins: Array.from({ length: n }, (_, k) => gt(from + k)) });
  for (let i = 0; i < 2000; i += 20) assert.equal((await report(i)).status, 200);
  assert.equal(count(h, "unknown"), 2000);
  const over = await report(2000);
  assert.equal(over.status, 429); assert.deepEqual([over.body.ok, over.body.daily, over.body.stored, over.body.refused], [false, true, 0, 20]);
  assert.equal(count(h, "unknown"), 2000, "nothing is written past the day's budget");
  const mixed = await h.hit("POST", "/v1/unknown", { gtins: [gt(0), gt(5000)] });
  assert.equal(mixed.status, 429); assert.deepEqual([mixed.body.stored, mixed.body.refused], [1, 1], "a barcode already stored is still counted in; the phone keeps the report and sends it again");
  assert.equal(count(h, "unknown"), 2000);
  const sql = []; const exec = h.obj.sql.exec.bind(h.obj.sql); h.obj.sql.exec = (q, ...a) => { sql.push(q); return exec(q, ...a); };
  await report(3000);
  assert.ok(sql.every((q) => /^SELECT/.test(q)), `a refused report writes no row: ${sql.filter((q) => !/^SELECT/.test(q))}`);
  h.obj.sql.exec = exec;
  // the next UTC day has its own budget; the table's cap holds over the days and the oldest reports go
  h.later(DAY); for (let i = 2000; i < 4000; i += 20) await report(i);
  h.later(DAY); for (let i = 4000; i < 5080; i += 20) assert.equal((await report(i)).status, 200);
  assert.equal(count(h, "unknown"), 5000); assert.equal(h.obj.stats().max.unknown, 5000);
  assert.equal(count(h, "unknown", "gtin IN (?, ?)", gt(0), gt(79)), 0, "the 80 oldest reports went");
  assert.equal(count(h, "unknown", "gtin = ?", gt(80)), 1);
  assert.equal(h.waiting().unknown.length, 300, "the pipeline is given at most 300 at a time");
  assert.equal(h.waiting().unknown[0].gtin, gt(80), "oldest first");
  assert.deepEqual([JSON.parse(h.obj.meta("tally")).unknown, h.obj.stats().today.new_unknown], [5000, 1080], "the kept row count is the table's");

  // votes: 2,000 a day
  const v = await harness();
  const cast = (i, n = 1) => v.hit("POST", "/v1/learned", { gtin: gt(i), upc: CORN, title: "x", tag: tag(n) });
  for (let i = 0; i < 2000; i++) v.obj.vote({ gtin: gt(i), upc: CORN, tag: tag(1), title: "x", at: v.now() });
  const refused = await cast(2000);
  assert.equal(refused.status, 429); assert.equal(refused.body.daily, true); assert.equal(count(v, "votes"), 2000);
  assert.equal((await cast(0, 2)).status, 429, "a second tag for a stored barcode is a vote like any other");
  assert.equal((await v.hit("POST", "/v1/learned", { gtin: gt(0), upc: CORN, tag: tag(1), forget: true })).status, 200, "Undo is always taken");
  assert.equal(count(v, "votes"), 1999);
  // 5,000 votes in all, over the days: the oldest go, and the kept count stays the table's
  for (const d of [1, 2]) { v.later(DAY); for (let i = 0; i < 2000; i++) v.obj.vote({ gtin: gt(d * 2000 + i), upc: CORN, tag: tag(1), title: "x", at: v.now() + i }); }
  assert.equal(count(v, "votes"), 5000); assert.equal(JSON.parse(v.obj.meta("tally")).votes, 5000);
  assert.equal(count(v, "votes", "gtin = ?", gt(1)), 0); assert.equal(count(v, "votes", "gtin = ?", gt(5999)), 1);
});

test("answers and what phones are given are put back under their caps once a day", async () => {
  const h = await harness();
  const ins = h.storage.db.prepare("INSERT INTO answers (gtin, kind, body, gen, at) VALUES (?, 'name', ?, 0, ?)");
  const sp = h.storage.db.prepare("INSERT INTO spread (gtin, kind, body, at) VALUES (?, 'name', ?, ?)");
  for (let i = 0; i < 5200; i++) { const a = { gtin: gt(90000 + i), kind: "name", src: "usda", brand: "", name: `P${i}`, quantity: "", at: "", agree: [], disagree: [] }; ins.run(a.gtin, JSON.stringify(a), i); sp.run(a.gtin, JSON.stringify({ gtin: a.gtin, kind: "name", name: a.name }), i); }
  h.storage.db.prepare("INSERT INTO unknown (gtin, n, first, last, state) VALUES (?, 1, 1, 1, 'waiting')").run(KIRKLAND);      // a row the kept count does not know of
  await h.sync();
  const t = h.obj.stats();
  assert.ok(t.answers <= 5000 && t.spread <= 5000, JSON.stringify(t));
  assert.equal(count(h, "answers", "gtin = ?", gt(90000)), 0, "the oldest answer went");
  assert.equal(JSON.parse(h.obj.meta("tally")).unknown, 1, "the daily prune counts the tables afresh, so a kept count cannot drift for long");
});

test("no request reads a table through: counts are kept, the caps and lists go by indexes, and the lists are not rebuilt by writes", async () => {
  const h = await harness();
  // fill: 5,000 barcodes over three days, 5,000 votes, answers and a spread list
  for (const d of [0, 1, 2]) { for (let i = 0; i < (d === 2 ? 1000 : 2000); i += 20) h.obj.report({ gtins: Array.from({ length: 20 }, (_, k) => gt(d * 2000 + i + k)), at: T0 + d * DAY + i }); }
  for (const d of [0, 1, 2]) for (let i = 0; i < (d === 2 ? 1000 : 2000); i++) h.obj.vote({ gtin: gt(d * 2000 + i), upc: CORN, tag: tag(1), title: "x", at: T0 + d * DAY + i });
  log(h.files, Array.from({ length: 60 }, (_, i) => ({ gtin: gt(i), kind: "name", src: "usda", brand: "B", name: `Product ${i}` })));
  h.later(3 * DAY); await h.sync();
  assert.deepEqual([count(h, "unknown"), count(h, "votes"), count(h, "answers")], [4940, 5000, 60]);
  await h.hit("GET", "/v1/unknown"); await h.hit("GET", "/v1/learned");           // both lists are built
  // from here on every statement of a request is looked at
  const seen = []; const exec = h.obj.sql.exec.bind(h.obj.sql);
  h.obj.sql.exec = (q, ...a) => { seen.push({ q, plan: h.storage.db.prepare(`EXPLAIN QUERY PLAN ${q}`).all(...a).map((x) => x.detail).join(" | ") }); return exec(q, ...a); };
  const during = async (what, fn, most) => {
    seen.length = 0; await fn();
    for (const { q, plan } of seen) {
      assert.doesNotMatch(plan, /SCAN (unknown|votes|answers|spread|calls|meta)\b(?! USING)/, `${what}: a table read through by\n${q}\n${plan}`);
      assert.doesNotMatch(plan, /TEMP B-TREE/, `${what}: a sort or grouping of a whole result by\n${q}\n${plan}`);
      assert.doesNotMatch(q, /COUNT\(\*\) AS n FROM (unknown|votes|answers|spread)$/, `${what}: a table counted by ${q}`);
      if (/SCAN/.test(plan)) assert.match(q, /LIMIT \?/, `${what}: an index is walked only up to a bound: ${q}`);
    }
    assert.ok(seen.length <= most, `${what}: ${seen.length} statements, at most ${most}`);
    return seen.length;
  };
  h.later(MIN);
  await during("a report of 20 new barcodes at the cap", () => h.hit("POST", "/v1/unknown", { gtins: Array.from({ length: 20 }, (_, k) => gt(9000 + k)) }), 65);
  assert.equal(count(h, "unknown"), 4960);
  for (let i = 0; i < 3; i++) await h.hit("POST", "/v1/unknown", { gtins: Array.from({ length: 20 }, (_, k) => gt(9100 + i * 20 + k)) });
  assert.equal(count(h, "unknown"), 5000, "at its cap: as many of the oldest went as came");
  await during("a report of 20 stored barcodes", () => h.hit("POST", "/v1/unknown", { gtins: Array.from({ length: 20 }, (_, k) => gt(9000 + k)) }), 20);
  await during("a vote at the cap", () => h.hit("POST", "/v1/learned", { gtin: gt(9000), upc: CORN, title: "x", tag: tag(1) }), 16);
  assert.equal(count(h, "votes"), 5000);
  await during("a second vote", () => h.hit("POST", "/v1/learned", { gtin: gt(9000), upc: CORN, title: "x", tag: tag(2) }), 16);
  await during("Undo", () => h.hit("POST", "/v1/learned", { gtin: gt(9000), upc: CORN, tag: tag(2), forget: true }), 16);
  // the lists: writes do not drop them
  const before = (await h.hit("GET", "/v1/unknown")).body;
  assert.equal(await during("GET /v1/unknown within its minute, after writes", () => h.hit("GET", "/v1/unknown"), 0), 0);
  assert.deepEqual((await h.hit("GET", "/v1/unknown")).body, before, "the list of a minute ago, whatever was written since");
  assert.equal(await during("GET /v1/learned?v= for a phone that is up to date", () => h.hit("GET", `/v1/learned?v=${h.obj.version()}`), 0), 0);
  await during("GET /v1/learned within its 15 minutes", () => h.hit("GET", "/v1/learned"), 0);
  h.later(MIN);
  assert.ok(await during("GET /v1/unknown, built again after a minute", () => h.hit("GET", "/v1/unknown"), 3) >= 2, "two index reads and the kept text");
  await during("GET /v1/calls", () => h.hit("GET", "/v1/calls"), 2);
  // an object that starts again (Cloudflare stops an idle one) finds its counts and lists in `meta`: no scan to begin with
  h.obj.sql.exec = exec;
  const r = await h.restart();
  const exec2 = r.obj.sql.exec.bind(r.obj.sql);
  r.later(3 * DAY + 2 * MIN);
  r.obj.sql.exec = (q, ...a) => { seen.push({ q, plan: r.storage.db.prepare(`EXPLAIN QUERY PLAN ${q}`).all(...a).map((x) => x.detail).join(" | ") }); return exec2(q, ...a); };
  const check = async (what, fn, most) => { seen.length = 0; await fn(); for (const { q, plan } of seen) { assert.doesNotMatch(plan, /SCAN (unknown|votes|answers|spread)\b(?! USING)|TEMP B-TREE/, `${what}: ${q} ${plan}`); assert.doesNotMatch(q, /COUNT\(\*\) AS n FROM (unknown|votes|answers|spread)$/, what); } assert.ok(seen.length <= most, `${what}: ${seen.length}`); };
  await check("after a restart: GET /v1/unknown", () => r.hit("GET", "/v1/unknown"), 1);
  await check("after a restart: GET /v1/learned", () => r.hit("GET", "/v1/learned"), 3);
  await check("after a restart: a report", () => r.hit("POST", "/v1/unknown", { gtins: [gt(9000)] }), 6);
});

test("when the object cannot answer, the public routes answer a clean 503 and never throw", async () => {
  for (const broken of [() => { throw new Error("Exceeded allowed rows read in Durable Objects free tier."); }, async () => new Response("internal error", { status: 500 }), async () => { throw new TypeError("Network connection lost."); }]) {
    const h = await harness({ broken });
    for (const [method, path, body] of [["GET", "/v1/learned"], ["GET", "/v1/learned?v=3"], ["GET", "/v1/unknown"], ["GET", "/v1/calls"],
      ["POST", "/v1/learned", { gtin: KIRKLAND, upc: CORN, tag: tag(1) }], ["POST", "/v1/unknown", { gtins: [KIRKLAND] }]]) {
      const r = await h.hit(method, path, body);
      assert.equal(r.status, 503, `${method} ${path}`); assert.deepEqual(r.body, { ok: false, reason: "unavailable" }); assert.equal(r.cors, "*"); assert.equal(r.cc, "no-store");
    }
  }
});

test("a deploy brings an object that already holds rows to the new shape in place: every row is kept and no table is dropped", async () => {
  // the tables as the Worker of 2026-12-22 made them (no `open` column, no index), with rows in each
  const storage = sqlStorage();
  for (const q of [
    "CREATE TABLE unknown (gtin TEXT PRIMARY KEY, n INTEGER NOT NULL DEFAULT 1, first INTEGER NOT NULL, last INTEGER NOT NULL, state TEXT NOT NULL DEFAULT 'waiting') WITHOUT ROWID",
    "CREATE TABLE votes (gtin TEXT NOT NULL, tag TEXT NOT NULL, upc TEXT NOT NULL, title TEXT NOT NULL DEFAULT '', at INTEGER NOT NULL, PRIMARY KEY (gtin, tag)) WITHOUT ROWID",
    "CREATE TABLE answers (gtin TEXT PRIMARY KEY, kind TEXT NOT NULL, body TEXT NOT NULL, gen INTEGER NOT NULL, at INTEGER NOT NULL) WITHOUT ROWID",
    "CREATE TABLE spread (gtin TEXT PRIMARY KEY, kind TEXT NOT NULL, body TEXT NOT NULL, at INTEGER NOT NULL) WITHOUT ROWID",
    "CREATE TABLE meta (k TEXT PRIMARY KEY, v TEXT NOT NULL) WITHOUT ROWID",
    "CREATE TABLE calls (hour TEXT PRIMARY KEY, n INTEGER NOT NULL DEFAULT 0) WITHOUT ROWID"]) storage.db.exec(q);
  const equiv = { gtin: CLANCYS, kind: "equiv", src: "usda", brand: "Clancy's", name: "Baked Potato Crisps", quantity: "6 oz", est: 189, conf: "medium", tier: true, basis: CORN2, basis_id: 55, at: "2026-12-22", agree: [], disagree: [CORN] };
  const run = (q, ...a) => storage.db.prepare(q).run(...a);
  run("INSERT INTO unknown VALUES (?, 3, ?, ?, 'waiting')", KIRKLAND, T0 - DAY, T0 - 1000);
  run("INSERT INTO votes VALUES (?, ?, ?, 'Great Value Corn', ?)", CLANCYS, tag(1), CORN, T0 - 5000);       // judged by the answer: disagrees
  run("INSERT INTO votes VALUES (?, ?, ?, 'Other', ?)", CLANCYS, tag(2), CORN2, T0 - 4000);                 // not judged yet
  run("INSERT INTO votes VALUES (?, ?, ?, 'Great Value Corn', ?)", KIRKLAND, tag(1), CORN, T0 - 3000);      // no answer yet
  run("INSERT INTO answers VALUES (?, 'equiv', ?, 1, ?)", CLANCYS, JSON.stringify(equiv), T0 - 2000);
  run("INSERT INTO spread VALUES (?, 'equiv', ?, ?)", CLANCYS, JSON.stringify({ gtin: CLANCYS, kind: "equiv", src: "usda", name: "Baked Potato Crisps", est: 189 }), T0 - 2000);
  for (const [k, v] of [["version", "4"], ["gen", "1"], ["seq", "1"], ["swept", "1"], ["graced", String(T0 - 60000)], ["pruned", "2026-12-22"]]) run("INSERT INTO meta VALUES (?, ?)", k, v);
  run("INSERT INTO calls VALUES ('2026-12-22T14', 7)");
  const before = Object.fromEntries(["unknown", "answers", "spread", "calls"].map((t) => [t, storage.db.prepare(`SELECT * FROM ${t}`).all().map((r) => ({ ...r }))]));
  const tables = () => storage.db.prepare("SELECT name FROM sqlite_master WHERE type = 'table' ORDER BY name").all().map((r) => r.name);
  const was = tables();

  const h = await harness({ storage });
  assert.deepEqual(tables(), was, "the same tables");
  for (const t of Object.keys(before)) assert.deepEqual(storage.db.prepare(`SELECT * FROM ${t}`).all().map((r) => ({ ...r })), before[t], `${t}: every row as it was`);
  assert.deepEqual(storage.db.prepare("SELECT gtin, tag, upc, title, at, open FROM votes ORDER BY at").all().map((r) => [r.gtin, r.tag, r.upc, r.open]),
    [[CLANCYS, tag(1), CORN, 0], [CLANCYS, tag(2), CORN2, 1], [KIRKLAND, tag(1), CORN, 1]], "votes kept; the one a source already judged is not offered to the lookup again");
  assert.deepEqual(storage.db.prepare("SELECT name FROM sqlite_master WHERE type = 'index' AND sql IS NOT NULL ORDER BY name").all().map((r) => r.name),
    ["answers_at", "spread_at", "unknown_last", "unknown_wait", "votes_at", "votes_open"]);
  assert.equal(h.obj.meta("schema"), "2"); assert.equal(h.obj.version(), 4); assert.equal(h.obj.stats().seq, 1);
  assert.deepEqual([h.obj.tally(T0).unknown, h.obj.tally(T0).votes], [1, 3], "the row counts are counted once");
  // it goes on working: the calls of before count toward the limit, the lists hold what was there, the log is read on from where it was
  assert.deepEqual(JSON.parse(h.obj.callsJson(T0)), { days: { "2026-12-22": 7 }, last24h: 7 });
  assert.deepEqual(h.waiting(), { ok: true, count: 1, unknown: [{ gtin: KIRKLAND, n: 3, state: "waiting" }], matches: [{ gtin: CLANCYS, upc: CORN2, n: 1 }, { gtin: KIRKLAND, upc: CORN, n: 1 }] });
  assert.equal(h.list().found[0].gtin, CLANCYS);
  log(h.files, [equiv, { gtin: KIRKLAND, kind: "none", retry: true }]);
  assert.deepEqual([(await h.sync()).applied, h.obj.stats().answers, h.obj.stats().seq], [1, 2, 2], "the answer it held is not applied again");
  // a second start, and a third after a deploy of the same code, change nothing and run no statement that alters a table
  const sqlBefore = storage.db.prepare("SELECT name, sql FROM sqlite_master ORDER BY name").all().map((r) => ({ ...r }));
  const again = await harness({ storage });
  assert.deepEqual(storage.db.prepare("SELECT name, sql FROM sqlite_master ORDER BY name").all().map((r) => ({ ...r })), sqlBefore);
  assert.equal(count(again, "votes"), 3); assert.equal(count(again, "unknown"), 1);
  const src = (await import("node:fs")).readFileSync(new URL("../../pipeline/src/index.js", import.meta.url), "utf8");
  assert.doesNotMatch(src, /DROP\s+TABLE|DROP\s+INDEX|deleteAll\(/i, "nothing in the Worker drops a table");
  assert.match((await import("node:fs")).readFileSync(new URL("../../pipeline/wrangler.toml", import.meta.url), "utf8"), /new_sqlite_classes = \["Learned"\]/);
});

test("the first version's table becomes votes once and is left in place: nothing it held spreads without a source or a second phone", async () => {
  const storage = sqlStorage();
  storage.db.exec("CREATE TABLE learned (gtin TEXT PRIMARY KEY, upc TEXT NOT NULL, title TEXT NOT NULL DEFAULT '', n INTEGER NOT NULL DEFAULT 1, at INTEGER NOT NULL)");
  storage.db.prepare("INSERT INTO learned VALUES (?, ?, ?, 3, ?)").run(KIRKLAND, CORN, "Great Value Corn", T0);
  const h = await harness({ storage });
  assert.equal(count(h, "learned"), 1, "the old table and its row are not removed");
  assert.deepEqual((await h.hit("GET", "/v1/learned")).body.learned, []);
  assert.deepEqual((await h.hit("GET", "/v1/unknown")).body.matches, [{ gtin: KIRKLAND, upc: CORN, n: 1 }]);
  await harness({ storage });   // a second start changes nothing
  assert.equal(count(h, "votes"), 1);
  // a vote taken back does not come back from the old table at the next start
  h.obj.vote({ gtin: KIRKLAND, upc: CORN, tag: "", forget: true, at: T0 + 1000 });
  storage.db.prepare("DELETE FROM meta WHERE k = 'schema'").run();          // even if the shape is brought up again
  await harness({ storage });
  assert.equal(count(h, "votes"), 0);
});

test("/v1/learned validates, rate-limits, answers preflight, and fails closed without its binding", async () => {
  const h = await harness({ per: 0 });
  assert.equal((await h.hit("POST", "/v1/learned", { gtin: "123", upc: CORN })).status, 400);
  assert.equal((await h.hit("POST", "/v1/learned", { gtin: KIRKLAND, upc: "abc" })).status, 400);
  assert.equal((await h.hit("POST", "/v1/learned", { gtin: KIRKLAND, upc: KIRKLAND })).status, 400, "a barcode is never remembered as itself");
  assert.equal((await h.hit("POST", "/v1/learned", { gtin: KIRKLAND, upc: CORN })).status, 429, "the limit is charged for a valid write, not for the rejected ones");
  const pre = await h.hit("OPTIONS", "/v1/learned");
  assert.equal(pre.status, 204); assert.equal(pre.cors, "*"); assert.match(pre.methods, /POST/);
  assert.equal((await h.hit("PUT", "/v1/learned")).status, 405);
  const long = await harness();
  await long.hit("POST", "/v1/learned", { gtin: KIRKLAND, upc: CORN, title: "x".repeat(300), tag: tag(1) });
  assert.equal(long.storage.db.prepare("SELECT title FROM votes").get().title.length, 120);
  const none = await harness({ binding: false });
  assert.equal((await none.hit("GET", "/v1/learned")).status, 503);
  assert.equal((await none.hit("POST", "/v1/learned", { gtin: KIRKLAND, upc: CORN })).status, 503);
});

test("the cron reads the answers from the repository's data-store branch; /health and /lookup show where from and how far", async () => {
  const h = await harness();
  assert.equal(h.m.answersBase({ GH_REPO: "v3vermillion/sfb-barcode" }), "https://raw.githubusercontent.com/v3vermillion/sfb-barcode/data-store/lookup");
  assert.equal(h.m.answersBase({ GH_REPO: "not a repo" }), null);
  assert.equal(h.m.answersBase({}), null);
  log(h.files, [{ gtin: KIRKLAND, kind: "none" }]);
  await h.m.default.scheduled({ cron: "*/20 * * * *" }, h.env, {});     // no GH_DISPATCH_TOKEN: the watchdog does nothing, the answers are still read
  assert.equal(h.obj.stats().answers, 1);
  assert.equal((await h.hit("GET", "/health?token=secret")).body.ANSWERS, BASE);
  const look = (await h.hit("GET", "/lookup?token=secret&sync=1")).body;
  assert.equal(look.answers_from, BASE); assert.equal(look.synced.ok, true); assert.equal(look.seq, 1); assert.equal(look.max.unknown, 5000);
  assert.equal((await h.hit("GET", "/lookup")).status, 401);
  assert.deepEqual(await h.m.syncAnswers({ GH_REPO: "o/r" }), { ok: false, reason: "LEARNED not bound" });
});

test("wrangler.toml names this repository, so the watchdog starts its runs and the answers are read from its branch", async () => {
  const { readFileSync } = await import("node:fs");
  const toml = readFileSync(new URL("../../pipeline/wrangler.toml", import.meta.url), "utf8");
  assert.match(toml, /^GH_REPO = "v3vermillion\/sfb-barcode"$/m);
  assert.doesNotMatch(toml, /\[\[(kv_namespaces|r2_buckets|d1_databases|queues)/, "SQLite Durable Object only: nothing that is not on the free plan");
  assert.equal((toml.match(/new_sqlite_classes/g) || []).length, 1, "the same class and migration: no new one is needed");
  assert.match(toml, /crons = \["\*\/20 \* \* \* \*"\]/, "one cron, as before");
});
