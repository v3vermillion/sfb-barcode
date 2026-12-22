// The pipeline Worker's unknown-barcode loop: POST|GET /v1/unknown, POST|GET /v1/learned, and the cron's reading of the
// pipeline's public answer log (docs/DECISIONS.md 2026-12-22). The Durable Object runs for real on an in-memory SQLite
// (node:sqlite behind the two calls the class uses), so the SQL, the vote rules and the row caps are what is tested; the
// route is tested with the binding the way Cloudflare presents it (idFromName/get -> stub.fetch). No network: fetch is a
// stub that serves the log.
import { test } from "node:test";
import assert from "node:assert/strict";
import { DatabaseSync } from "node:sqlite";

const mod = () => import("../../pipeline/src/index.js");
function sqlStorage() {
  const db = new DatabaseSync(":memory:");
  return { db, sql: { exec(q, ...a) { const rows = db.prepare(q).all(...a); return { toArray: () => rows.map((r) => ({ ...r })) }; } } };
}
const BASE = "https://raw.example/o/r/data-store/lookup";
async function harness({ binding = true, per = Infinity, all = Infinity, files = {}, storage = sqlStorage() } = {}) {
  const m = await mod();
  const obj = new m.Learned({ storage }, {});
  const fetched = [];
  globalThis.fetch = async (url) => {
    fetched.push(String(url));
    const body = files[String(url).replace(`${BASE}/`, "")];
    return body === undefined ? new Response("not found", { status: 404 }) : new Response(typeof body === "string" ? body : JSON.stringify(body), { status: 200 });
  };
  let nPer = 0, nAll = 0;
  const env = { ADMIN_TOKEN: "secret", ANSWERS_URL: BASE, GH_REPO: "o/r",
    PRICE_LIMITER: { async limit() { return { success: ++nPer <= per }; } },
    PRICE_GLOBAL_LIMITER: { async limit({ key }) { assert.equal(key, "unknown"); return { success: ++nAll <= all }; } },
    ...(binding ? { LEARNED: { idFromName: (n) => n, get: () => ({ fetch: (r) => obj.fetch(r) }) } } : {}) };
  const hit = async (method, path, body) => {
    const r = await m.default.fetch(new Request(`https://w.example${path}`, { method, ...(body !== undefined ? { body: typeof body === "string" ? body : JSON.stringify(body), headers: { "content-type": "application/json" } } : {}) }), env, { waitUntil: (p) => p });
    return { status: r.status, cors: r.headers.get("access-control-allow-origin"), methods: r.headers.get("access-control-allow-methods"), cc: r.headers.get("cache-control"), body: r.status === 204 ? null : await r.json() };
  };
  return { m, obj, env, hit, files, fetched, storage, sync: (now) => obj.sync(BASE, now) };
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
const T0 = Date.parse("2026-12-22T15:00:00Z"), DAY = 86400000;

test("POST /v1/unknown keeps the number and a count, and nothing else", async () => {
  const h = await harness();
  const a = await h.hit("POST", "/v1/unknown", { gtins: ["096619261574", "4099100012347", "096619261574"], name: "Kirkland nuts", q: "nuts", tally: 12 });
  assert.equal(a.status, 200); assert.deepEqual(a.body, { ok: true, stored: 2, known: 0 }); assert.equal(a.cors, "*"); assert.equal(a.cc, "no-store");
  assert.deepEqual((await h.hit("POST", "/v1/unknown", { gtin: "00096619261574" })).body, { ok: true, stored: 1, known: 0 }, "one barcode can be sent alone");
  const rows = h.storage.db.prepare("SELECT * FROM unknown ORDER BY gtin").all();
  assert.deepEqual(rows.map((r) => [r.gtin, r.n, r.state]), [[KIRKLAND, 2, "waiting"], [CLANCYS, 1, "waiting"]]);
  assert.deepEqual(Object.keys(rows[0]).sort(), ["first", "gtin", "last", "n", "state"], "a barcode, a count, two times and a state: no text, no caller");
  const list = (await h.hit("GET", "/v1/unknown")).body;
  assert.deepEqual(list, { ok: true, count: 2, unknown: [{ gtin: KIRKLAND, n: 2, state: "waiting" }, { gtin: CLANCYS, n: 1, state: "waiting" }], matches: [] }, "the pipeline reads numbers and counts only");
  assert.equal(h.fetched.length, 0, "no Walmart call, no other request");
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
  assert.deepEqual({ ...v[0], at: 0 }, { gtin: KIRKLAND, tag: tag(1), upc: CORN, title: "Great Value Corn", at: 0 }, "what is kept of a phone is its tag for this barcode");
});

test("when no source knows the barcode, the match spreads after a second, different phone agrees", async () => {
  const h = await harness();
  await h.hit("POST", "/v1/unknown", { gtins: [KIRKLAND] });
  await h.hit("POST", "/v1/learned", { gtin: KIRKLAND, upc: CORN, title: "Great Value Corn", tag: tag(1) });
  const second = await h.hit("POST", "/v1/learned", { gtin: KIRKLAND, upc: CORN, title: "Great Value Corn", tag: tag(2) });
  assert.equal(second.body.votes, 2); assert.equal(second.body.learned, null, "two phones agree, but the pipeline has not looked the barcode up yet");
  log(h.files, [{ gtin: KIRKLAND, kind: "none", retry: true }]);
  assert.equal((await h.sync(T0)).applied, 1);
  const list = (await h.hit("GET", "/v1/learned")).body;
  assert.equal(list.count, 1);
  assert.deepEqual({ ...list.learned[0], at: 0 }, { gtin: KIRKLAND, kind: "match", upc: CORN, title: "Great Value Corn", why: "two volunteers", at: 0 });
  assert.deepEqual((await h.hit("GET", "/v1/unknown")).body, { ok: true, count: 1, unknown: [{ gtin: KIRKLAND, n: 1, state: "retry" }], matches: [] }, "found nowhere: the pipeline retries it, nothing is left to judge");
  // a third phone disagrees: two to one, it still stands; a fourth makes it two each and nothing spreads
  assert.equal((await h.hit("POST", "/v1/learned", { gtin: KIRKLAND, upc: CORN2, title: "Other", tag: tag(3) })).body.learned.upc, CORN);
  assert.equal((await h.hit("POST", "/v1/learned", { gtin: KIRKLAND, upc: CORN2, title: "Other", tag: tag(4) })).body.learned, null, "a tie spreads nothing");
  // Undo takes a phone's vote back
  assert.equal((await h.hit("POST", "/v1/learned", { gtin: KIRKLAND, upc: CORN, tag: tag(4), forget: true })).body.votes, 4, "Undo of a match the phone does not hold changes nothing");
  const undone = await h.hit("POST", "/v1/learned", { gtin: KIRKLAND, upc: CORN2, tag: tag(4), forget: true });
  assert.equal(undone.body.votes, 3); assert.equal(undone.body.learned.upc, CORN);
  // one phone changing its mind moves its vote
  assert.equal((await h.hit("POST", "/v1/learned", { gtin: KIRKLAND, upc: CORN2, title: "Other", tag: tag(2) })).body.learned.upc, CORN2);
  // phones that send no tag are one unnamed phone together
  const g = await harness();
  log(g.files, [{ gtin: KIRKLAND, kind: "none", retry: false }]); await g.sync(T0);
  await g.hit("POST", "/v1/learned", { gtin: KIRKLAND, upc: CORN, title: "x" });
  assert.equal((await g.hit("POST", "/v1/learned", { gtin: KIRKLAND, upc: CORN, title: "x", tag: "NOT-HEX" })).body.learned, null);
  assert.equal((await g.hit("POST", "/v1/learned", { gtin: KIRKLAND, upc: CORN, title: "x", tag: tag(5) })).body.learned.why, "two volunteers");
});

test("without any answer from the pipeline for three days, two agreeing phones are enough", async () => {
  const h = await harness();
  h.obj.vote({ gtin: KIRKLAND, upc: CORN, tag: tag(1), title: "Great Value Corn", at: T0 });
  h.obj.vote({ gtin: KIRKLAND, upc: CORN, tag: tag(2), title: "Great Value Corn", at: T0 + 1000 });
  await h.sync(T0 + 2 * DAY);
  assert.equal(JSON.parse(h.obj.listJson()).count, 0, "two days: still waiting for the lookup");
  await h.sync(T0 + 3 * DAY + 3600000);
  assert.equal(JSON.parse(h.obj.listJson()).learned[0].why, "two volunteers");
});

test("a source's name decides: an agreeing match spreads with the source named, a disagreeing one gives way to the source's answer", async () => {
  const h = await harness();
  const equiv = { gtin: CLANCYS, kind: "equiv", src: "usda", brand: "Clancy's", name: "Baked Potato Crisps", quantity: "6 oz", est: 189, conf: "medium", tier: true, basis: CORN2, basis_id: 55, at: "2026-12-22", agree: [], disagree: [] };
  await h.hit("POST", "/v1/unknown", { gtins: [CLANCYS] });
  log(h.files, [equiv]); await h.sync(T0);
  let list = (await h.hit("GET", "/v1/learned")).body;
  assert.deepEqual(list.found, [{ gtin: CLANCYS, kind: "equiv", src: "usda", brand: "Clancy's", name: "Baked Potato Crisps", quantity: "6 oz", est: 189, conf: "medium", tier: true, basis: CORN2, basis_id: 55, at: "2026-12-22" }], "what the pipeline found reaches every phone");
  assert.equal((await h.hit("GET", "/v1/unknown")).body.count, 0, "an answered barcode no longer waits");
  assert.deepEqual((await h.hit("POST", "/v1/unknown", { gtins: [CLANCYS] })).body, { ok: true, stored: 0, known: 1 }, "and is not queued again");
  // a volunteer matches it: not judged yet, so the source's answer stays
  const v = await h.hit("POST", "/v1/learned", { gtin: CLANCYS, upc: CORN, title: "Great Value Corn", tag: tag(1) });
  assert.equal(v.body.learned.kind, "equiv");
  h.obj.cache = {};
  assert.deepEqual((await h.hit("GET", "/v1/unknown")).body.matches, [{ gtin: CLANCYS, upc: CORN, n: 1 }]);
  // the pipeline judged it: it disagrees with the name, so it does not spread, even with two phones
  log(h.files, [equiv, { ...equiv, disagree: [CORN] }]); await h.sync(T0);
  await h.hit("POST", "/v1/learned", { gtin: CLANCYS, upc: CORN, title: "Great Value Corn", tag: tag(2) });
  list = (await h.hit("GET", "/v1/learned")).body;
  assert.equal(list.learned.length, 0); assert.equal(list.found[0].kind, "equiv");
  h.obj.cache = {};
  assert.deepEqual((await h.hit("GET", "/v1/unknown")).body.matches, [], "a judged match is not asked about again");
  // another volunteer picks an item that agrees with the name: it spreads at once, with the source as the reason
  await h.hit("POST", "/v1/learned", { gtin: CLANCYS, upc: CORN2, title: "Great Value Baked Potato Crisps", tag: tag(3) });
  log(h.files, [equiv, { ...equiv, disagree: [CORN] }, { ...equiv, disagree: [CORN], agree: [CORN2] }]); await h.sync(T0);
  list = (await h.hit("GET", "/v1/learned")).body;
  assert.deepEqual(list.found, []);
  assert.deepEqual({ ...list.learned[0], at: 0 }, { gtin: CLANCYS, kind: "match", upc: CORN2, title: "Great Value Baked Potato Crisps", why: "usda", at: 0 });
});

test("a Walmart item in the price list is an exact answer; a name alone is a hint; a forgotten barcode starts over", async () => {
  const h = await harness();
  await h.hit("POST", "/v1/unknown", { gtins: [KIRKLAND, CLANCYS] });
  log(h.files, [
    { gtin: KIRKLAND, kind: "item", src: "walmart", upc: CORN, id: 10315162, title: "Great Value Golden Sweet Whole Kernel Corn, 15 oz", at: "2026-12-22" },
    { gtin: CLANCYS, kind: "name", src: "openfoodfacts", brand: "Clancy's", name: "Kettle Chips", quantity: "", at: "2026-12-22" },
    { gtin: "00012345678905", kind: "bogus" }, { gtin: "123", kind: "none" }, { gtin: CORN2, kind: "equiv", name: "No price", est: 0 },
  ]);
  assert.equal((await h.sync(T0)).applied, 5, "records that are not understood are passed over, not applied");
  const list = (await h.hit("GET", "/v1/learned")).body;
  assert.deepEqual(list.learned, [{ gtin: KIRKLAND, kind: "item", upc: CORN, id: 10315162, title: "Great Value Golden Sweet Whole Kernel Corn, 15 oz", why: "walmart", at: "2026-12-22" }]);
  assert.deepEqual(list.names, [{ gtin: CLANCYS, kind: "name", src: "openfoodfacts", brand: "Clancy's", name: "Kettle Chips", quantity: "" }]);
  assert.equal(h.storage.db.prepare("SELECT COUNT(*) AS n FROM answers").get().n, 2);
  // a volunteer's different item for a barcode Walmart itself lists never replaces Walmart's
  assert.equal((await h.hit("POST", "/v1/learned", { gtin: KIRKLAND, upc: CORN2, title: "Other", tag: tag(1) })).body.learned.kind, "item");
  // the same version again costs the phone nothing
  assert.deepEqual((await h.hit("GET", `/v1/learned?v=${list.version}`)).body, { ok: true, version: list.version, same: true });
  assert.equal((await h.hit("GET", "/v1/learned?v=0")).body.count, 2);
  // gone: the pipeline dropped the barcode after its last retry and later forgot it
  log(h.files, [...Array(5).fill({ gtin: "00012345678905", kind: "bogus" }), { gtin: CLANCYS, kind: "gone" }]);
  await h.sync(T0);
  assert.deepEqual((await h.hit("GET", "/v1/learned")).body.names, []);
  assert.deepEqual((await h.hit("POST", "/v1/unknown", { gtins: [CLANCYS] })).body, { ok: true, stored: 1, known: 0 });
});

test("the cron reads the log in order, a bounded number at a time, and a rewritten log replaces the old answers", async () => {
  const h = await harness();
  const gt = (i) => { const b = `0412345${String(i).padStart(5, "0")}`.padStart(13, "0"); let s = 0; for (let k = 0; k < b.length; k++) s += Number(b[b.length - 1 - k]) * (k % 2 === 0 ? 3 : 1); return b + ((10 - (s % 10)) % 10); };
  const recs = Array.from({ length: 150 }, (_, i) => ({ gtin: gt(i), kind: "name", src: "usda", brand: "B", name: `Product ${i}`, at: "2026-12-22" }));
  log(h.files, recs, { size: 100 });
  assert.equal((await h.sync(T0)).reason, undefined);
  assert.deepEqual([h.obj.stats().seq, h.obj.stats().answers], [60, 60], "60 answers a tick");
  assert.deepEqual(h.fetched.map((u) => u.replace(`${BASE}/`, "")), ["answers.json", "log/g0001-000000.json"], "two small files a tick");
  await h.sync(T0); assert.equal(h.obj.stats().seq, 100, "to the end of the first page");
  const third = await h.sync(T0); assert.equal(third.applied, 50); assert.equal(third.behind, 0);
  const before = h.fetched.length;
  assert.equal((await h.sync(T0)).applied, 0); assert.equal(h.fetched.length, before + 1, "nothing new: the index alone is read");
  assert.equal(JSON.parse(h.obj.listJson()).names.length, 150);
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
  assert.deepEqual([h.obj.stats().seq, h.obj.stats().answers, JSON.parse(h.obj.listJson()).names.length], [70, 70, 70]);
  assert.ok(JSON.parse(h.obj.listJson()).names.every((n) => n.name.endsWith("again")));
  // nothing published yet, an unreadable index and a failing host stop nothing
  const e = await harness();
  assert.equal((await e.sync(T0)).reason, "no answers published yet");
  e.files["answers.json"] = { gen: "x" }; assert.equal((await e.sync(T0)).reason, "index not understood");
  e.files["answers.json"] = "<html>"; assert.equal((await e.sync(T0)).ok, false);
  globalThis.fetch = async () => new Response("", { status: 500 }); assert.match((await e.sync(T0)).reason, /HTTP 500/);
});

test("every table is bounded: the oldest rows go", async () => {
  const h = await harness();
  const gt = (i) => String(40000000000000 + i);
  for (let i = 0; i < 5080; i += 20) h.obj.report({ gtins: Array.from({ length: 20 }, (_, k) => gt(i + k)), at: T0 + i });
  const s = h.obj.stats();
  assert.equal(s.unknown, 5000); assert.equal(s.max.unknown, 5000);
  assert.equal(h.storage.db.prepare("SELECT MIN(gtin) AS g FROM unknown").get().g, gt(80), "the 80 oldest reports went");
  assert.equal((await h.hit("GET", "/v1/unknown")).body.unknown.length, 1000, "the pipeline is given at most 1,000 at a time, oldest first");
  // six phones are remembered for one barcode
  for (let i = 0; i < 9; i++) h.obj.vote({ gtin: KIRKLAND, upc: CORN, tag: `phone${i}`.padEnd(16, "0"), title: "x", at: T0 + i });
  assert.equal(h.storage.db.prepare("SELECT COUNT(*) AS n FROM votes WHERE gtin = ?").get(KIRKLAND).n, 6);
  // 5,000 votes in all
  for (let i = 0; i < 5010; i++) h.obj.vote({ gtin: gt(i), upc: CORN, tag: "a".repeat(16), title: "x", at: T0 + 100 + i });
  assert.equal(h.obj.stats().votes, 5000);
  // answers and what phones are given: capped by the daily prune of the sync
  const ins = h.storage.db.prepare("INSERT INTO answers (gtin, kind, body, gen, at) VALUES (?, 'name', ?, 0, ?)");
  const sp = h.storage.db.prepare("INSERT INTO spread (gtin, kind, body, at) VALUES (?, 'name', ?, ?)");
  for (let i = 0; i < 5200; i++) { const a = { gtin: gt(90000 + i), kind: "name", src: "usda", brand: "", name: `P${i}`, quantity: "", at: "", agree: [], disagree: [] }; ins.run(a.gtin, JSON.stringify(a), i); sp.run(a.gtin, JSON.stringify({ gtin: a.gtin, kind: "name", name: a.name }), i); }
  await h.sync(T0);
  const t = h.obj.stats();
  assert.ok(t.answers <= 5000 && t.spread <= 5000 && t.unknown <= 5000 && t.votes <= 5000, JSON.stringify(t));
  assert.equal(h.storage.db.prepare("SELECT COUNT(*) AS n FROM answers WHERE gtin = ?").get(gt(90000)).n, 0, "the oldest answer went");
});

test("the first version's table becomes votes: nothing it held spreads without a source or a second phone", async () => {
  const storage = sqlStorage();
  storage.db.exec("CREATE TABLE learned (gtin TEXT PRIMARY KEY, upc TEXT NOT NULL, title TEXT NOT NULL DEFAULT '', n INTEGER NOT NULL DEFAULT 1, at INTEGER NOT NULL)");
  storage.db.prepare("INSERT INTO learned VALUES (?, ?, ?, 3, ?)").run(KIRKLAND, CORN, "Great Value Corn", T0);
  const h = await harness({ storage });
  assert.equal(storage.db.prepare("SELECT COUNT(*) AS n FROM sqlite_master WHERE name = 'learned'").get().n, 0);
  assert.deepEqual((await h.hit("GET", "/v1/learned")).body.learned, []);
  assert.deepEqual((await h.hit("GET", "/v1/unknown")).body.matches, [{ gtin: KIRKLAND, upc: CORN, n: 1 }]);
  await harness({ storage });   // a second start changes nothing
  assert.equal(storage.db.prepare("SELECT COUNT(*) AS n FROM votes").get().n, 1);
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
