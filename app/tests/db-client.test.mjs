// db-client.js runs in a page; here only the storage-persistence policy is exercised, with the browser globals stubbed.
import { test, beforeEach } from "node:test";
import assert from "node:assert/strict";

const DAY = 86_400_000;
const store = new Map();
globalThis.Worker = class { postMessage() {} terminate() {} };
globalThis.localStorage = { getItem: (k) => (store.has(k) ? store.get(k) : null), setItem: (k, v) => store.set(k, String(v)), removeItem: (k) => store.delete(k) };
const nav = { onLine: true, storage: null };
Object.defineProperty(globalThis, "navigator", { configurable: true, value: nav });

const { DbClient } = await import("../public/js/db-client.js");

let calls, persistedNow, persistResult;
beforeEach(() => {
  store.clear();
  calls = []; persistedNow = false; persistResult = true;
  nav.storage = {
    persisted: async () => { calls.push("persisted"); return persistedNow; },
    persist: async () => { calls.push("persist"); return persistResult; },
  };
});
const askedAt = () => JSON.parse(store.get("sfb.persist") || "null")?.askedAt;

test("requestPersistence asks the browser the first time and remembers when it asked", async () => {
  const db = new DbClient();
  assert.equal(db.persisted, undefined);
  assert.equal(await db.requestPersistence(), true);
  assert.deepEqual(calls, ["persisted", "persist"]);
  assert.equal(db.persisted, true);
  assert.ok(Date.now() - askedAt() < 5000);
});

test("requestPersistence records a refusal and does not nag again the same day", async () => {
  const db = new DbClient();
  persistResult = false;
  assert.equal(await db.requestPersistence(), false);
  assert.equal(db.persisted, false);
  calls = [];
  assert.equal(await db.requestPersistence(), false);
  assert.deepEqual(calls, ["persisted"]);                        // checked, not asked
});

test("requestPersistence asks again after a day, and at once when forced (the app was just installed)", async () => {
  const db = new DbClient();
  store.set("sfb.persist", JSON.stringify({ askedAt: Date.now() - DAY - 1000 }));
  assert.equal(await db.requestPersistence(), true);
  assert.deepEqual(calls, ["persisted", "persist"]);
  calls = []; persistedNow = false; persistResult = true;
  store.set("sfb.persist", JSON.stringify({ askedAt: Date.now() - 60_000 }));
  assert.equal(await db.requestPersistence({ force: true }), true);
  assert.deepEqual(calls, ["persisted", "persist"]);
});

test("requestPersistence never re-asks once the browser has granted persistence", async () => {
  const db = new DbClient();
  persistedNow = true;
  assert.equal(await db.requestPersistence({ force: true }), true);
  assert.deepEqual(calls, ["persisted"]);
  assert.equal(askedAt(), undefined);
});

test("requestPersistence copes with a browser that has no storage API or a throwing one", async () => {
  const db = new DbClient();
  nav.storage = undefined;
  assert.equal(await db.requestPersistence(), null);
  assert.equal(db.persisted, null);
  nav.storage = { persist: async () => { throw new Error("blocked"); } };   // no persisted(), persist() throws
  assert.equal(await db.requestPersistence(), null);
});

test("persistenceStatus reports persistent / best-effort / unknown without asking for anything", async () => {
  const db = new DbClient();
  persistedNow = true;
  assert.equal(await db.persistenceStatus(), true);
  persistedNow = false;
  assert.equal(await db.persistenceStatus(), false);
  assert.equal(db.persisted, false);
  assert.deepEqual(calls, ["persisted", "persisted"]);
  nav.storage = {};
  assert.equal(await db.persistenceStatus(), null);
  nav.storage = { persisted: async () => { throw new Error("blocked"); } };
  assert.equal(await db.persistenceStatus(), null);
});

// ---- launch: an installed pack loads offline-first, then the launch looks for a newer snapshot (once)
const MANIFEST = { files: { cols: { path: "c.bin.gz" }, strings: [{ path: "s.bin.gz" }], upc: { path: "u.bin.gz" },
  tokens: { path: "t.bin.gz" }, equiv: { path: "e.bin.gz" }, plu: { path: "p.bin.gz" } } };
function stubBrowser({ live }) {
  const buckets = new Map();
  const fetched = [];
  const bucket = (n) => { if (!buckets.has(n)) buckets.set(n, new Map()); return buckets.get(n); };
  const response = (body, ct = "application/json") => ({ ok: true, status: 200, headers: { get: () => ct },
    json: async () => JSON.parse(body), arrayBuffer: async () => new TextEncoder().encode(body).buffer, clone() { return this; } });
  globalThis.caches = {
    keys: async () => [...buckets.keys()],
    delete: async (n) => buckets.delete(n),
    open: async (n) => { const b = bucket(n); return { match: async (u) => b.get(String(u)), put: async (u, r) => { b.set(String(u), r); } }; },
  };
  globalThis.fetch = async (url) => {
    url = String(url); fetched.push(url);
    if (url.endsWith("current.json")) return response(JSON.stringify({ version: live }));
    if (url.endsWith("manifest.json")) return response(JSON.stringify(MANIFEST));
    return response("pack", "application/octet-stream");
  };
  globalThis.location = { href: "https://app.test/" };
  globalThis.performance ??= { now: () => 0 };
  const install = (v) => {
    const b = bucket("sfb-db-" + v);
    b.set(`./db/${v}/manifest.json`, response(JSON.stringify(MANIFEST)));
    for (const f of FILES) b.set(`./db/${v}/${f}`, response("pack"));
  };
  return { buckets, fetched, install };
}
const FILES = ["c.bin.gz", "s.bin.gz", "u.bin.gz", "t.bin.gz", "e.bin.gz", "p.bin.gz"];
function fakeWorker(db) {   // answers every call as the worker would, asynchronously
  db.worker.postMessage = (m) => setTimeout(() => db.worker.onmessage({ data: m.type === "load" ? { id: m.id, type: "ready", stats: {} } : { id: m.id, type: "result", result: null } }));
}

test("start() loads the installed pack and then checks for a newer snapshot on every launch", async () => {
  const b = stubBrowser({ live: "v2" });
  b.install("v1");
  store.set("sfb.db", JSON.stringify({ version: "v1" }));
  const db = new DbClient(); fakeWorker(db);
  const seen = [];
  db.addEventListener("update-available", (e) => seen.push(e.detail.version));
  await db.start();
  assert.equal(db.version, "v1", "the installed pack answers at once");
  for (let i = 0; i < 50 && !seen.length; i++) await new Promise((r) => setTimeout(r, 5));
  assert.ok(b.fetched.some((u) => u.endsWith("current.json")), "the launch asked for db/current.json");
  assert.deepEqual(seen, ["v2"], "the newer snapshot was downloaded in the background");
  assert.equal(JSON.parse(store.get("sfb.db.pending")).version, "v2");
});

test("start() with the live snapshot already installed checks once and stays put", async () => {
  const b = stubBrowser({ live: "v1" });
  b.install("v1");
  store.set("sfb.db", JSON.stringify({ version: "v1" }));
  const db = new DbClient(); fakeWorker(db);
  await db.start();
  for (let i = 0; i < 20; i++) await new Promise((r) => setTimeout(r, 5));
  assert.equal(b.fetched.filter((u) => u.endsWith("current.json")).length, 1);
  assert.equal(db.version, "v1"); assert.equal(store.get("sfb.db.pending"), undefined);
});

// ---- rollback: plan=rollback republishes an OLDER snapshot; any version other than the installed one is an update
test("a rollback to an older snapshot reaches the phone: a different live version is an update even when older", async () => {
  const older = "run-20261001-aaaa1111", newer = "run-20261008-bbbb2222";
  const b = stubBrowser({ live: older });
  b.install(newer);
  store.set("sfb.db", JSON.stringify({ version: newer }));
  const db = new DbClient(); fakeWorker(db);
  const seen = [];
  db.addEventListener("update-available", (e) => seen.push(e.detail.version));
  await db.start();
  assert.equal(db.version, newer);
  for (let i = 0; i < 50 && !seen.length; i++) await new Promise((r) => setTimeout(r, 5));
  assert.deepEqual(seen, [older], "the older live snapshot was downloaded as an update");
  assert.ok(b.fetched.some((u) => u.includes(`/db/${older}/`)), "its pack files were fetched");
  assert.equal(JSON.parse(store.get("sfb.db.pending")).version, older);
  await db.applyUpdate();
  assert.equal(db.version, older, "Update now swaps to the rolled-back snapshot");
  assert.equal(JSON.parse(store.get("sfb.db")).version, older);
  assert.equal(store.get("sfb.db.pending"), undefined);
});

// ---- boot: the core departments open first and the app is ready on them; the rest on the phone opens right after
const SHARDED = { shards: [
  { id: "food", tier: "core", items: 10, files: { cols: { path: "files/fc" }, strings: [{ path: "files/fs" }], upc: { path: "files/fu" }, tokens: { path: "files/ft" } } },
  { id: "home", tier: "more", items: 10, files: { cols: { path: "files/hc" }, strings: [{ path: "files/hs" }], upc: { path: "files/hu" }, tokens: { path: "files/ht" } } },
], files: { equiv: { path: "v1/e.bin.gz" }, plu: { path: "v1/p.bin.gz" } } };
test("start() opens the core shards first, says ready, then opens the other departments already on the phone", async () => {
  const b = stubBrowser({ live: "v1" });
  globalThis.fetch = async (url) => { url = String(url); b.fetched.push(url); const r = (body, ct) => ({ ok: true, status: 200, headers: { get: () => ct || "application/json" }, json: async () => JSON.parse(body), arrayBuffer: async () => new ArrayBuffer(4), clone() { return this; } });
    return url.endsWith("current.json") ? r(JSON.stringify({ version: "v1" })) : url.endsWith("manifest.json") ? r(JSON.stringify(SHARDED)) : r("pack", "application/octet-stream"); };
  const vb = await caches.open("sfb-db-v1"), fb = await caches.open("sfb-db-files");
  const pack = { ok: true, status: 200, headers: { get: () => "application/octet-stream" }, clone() { return this; } };
  await vb.put("./db/v1/manifest.json", { ...pack, json: async () => SHARDED });
  for (const f of ["v1/e.bin.gz", "v1/p.bin.gz"]) await vb.put("./db/" + f, pack);
  for (const f of ["fc", "fs", "fu", "ft", "hc", "hs", "hu", "ht"]) await fb.put("./db/files/" + f, pack);
  store.set("sfb.db", JSON.stringify({ version: "v1" }));
  const db = new DbClient();
  const loads = [];
  db.worker.postMessage = (m) => setTimeout(() => {
    if (m.type !== "load") { db.worker.onmessage({ data: { id: m.id, type: "result", result: null } }); return; }
    loads.push(m.only);
    const opened = [...new Set(loads.flat())];
    db.worker.onmessage({ data: { id: m.id, type: "ready", stats: { shards: opened, pending: ["food", "home"].filter((id) => !opened.includes(id)), items: 10 * opened.length } } });
  });
  const events = [];
  db.addEventListener("ready", () => events.push("ready"));
  db.addEventListener("more", (e) => events.push(`more:${e.detail.loaded.join("+")}`));
  await db.start();
  assert.deepEqual(loads[0], ["food"], "the first open is the core alone");
  assert.equal(db.version, "v1"); assert.deepEqual(events, ["ready"]);
  assert.deepEqual(db.more, { loaded: ["food"], pending: ["home"] }, "the other department is pending while it opens");
  for (let i = 0; i < 50 && events.length < 2; i++) await new Promise((r) => setTimeout(r, 5));
  assert.deepEqual(loads[1], ["food", "home"], "then everything on the phone, home included");
  assert.deepEqual(events, ["ready", "more:food+home"]); assert.equal(db.more, null);
});

test("a worker call with a deadline rejects when the worker never answers, and the log keeps the steps", async () => {
  const db = new DbClient();
  db.worker.postMessage = () => {};                 // a worker that never answers
  await assert.rejects(db.call({ type: "load" }, null, 30), /took more than 0 s to open/);
  assert.equal(db.pending.size, 0, "the pending entry is dropped with the rejection");
  db.note("hello");
  assert.match(db.log.at(-1), /^\d+\.\ds hello$/);
  assert.deepEqual(JSON.parse(store.get("sfb.boot.log")).slice(-1), [db.log.at(-1)]);
});

// ---- a pack that fails to open is kept until a new copy can be fetched (audit W9-02, 2026-10-21): an offline phone at the
// food bank must not lose its prices to one failed open
function flakyWorker(db, failures) {   // the first `failures` loads fail, then the worker answers as usual
  let n = 0;
  db.worker.postMessage = (m) => setTimeout(() => {
    if (m.type === "load" && n++ < failures) db.worker.onmessage({ data: { id: m.id, type: "error", error: "RangeError: Array buffer allocation failed" } });
    else db.worker.onmessage({ data: m.type === "load" ? { id: m.id, type: "ready", stats: {} } : { id: m.id, type: "result", result: null } });
  });
}

test("offline, a pack that fails to open stays on the phone and opens at the next try, with nothing downloaded", async () => {
  const b = stubBrowser({ live: "v1" });
  b.install("v1");
  store.set("sfb.db", JSON.stringify({ version: "v1" }));
  nav.onLine = false;
  try {
    const db = new DbClient(); flakyWorker(db, 1);
    const states = [];
    db.addEventListener("state", (e) => states.push(e.detail));
    await db.start();
    assert.equal(db.version, null);
    assert.equal(states.at(-1).state, "error", "an error the volunteer can retry, not 'no prices on this phone yet'");
    assert.match(states.at(-1).message, /could not be opened/);
    assert.ok(b.buckets.has("sfb-db-v1"), "the pack is kept");
    assert.equal(JSON.parse(store.get("sfb.db")).version, "v1", "and still recorded as installed");
    assert.ok(db.log.some((l) => /installed v1 failed to open: RangeError/.test(l)), "Diagnostics says why");
    await db.start();                               // the next launch, a tap on the card, or the "online" event
    assert.equal(db.version, "v1", "the same pack opens on the next try");
    assert.equal(b.fetched.length, 0, "offline: nothing was fetched");
  } finally { nav.onLine = true; }
});

test("online, a pack that fails to open is replaced once the server answers", async () => {
  const b = stubBrowser({ live: "v1" });
  b.install("v1");
  store.set("sfb.db", JSON.stringify({ version: "v1" }));
  const db = new DbClient(); flakyWorker(db, 1);
  await db.start();
  assert.equal(db.version, "v1", "re-downloaded and opened");
  assert.ok(b.fetched.some((u) => u.endsWith("v1/manifest.json")), "the version's files were fetched again");
  assert.ok(db.log.some((l) => /reinstalling v1 in place of v1/.test(l)));
});

test("online with no answer from the server, a pack that fails to open is kept for the next try", async () => {
  const b = stubBrowser({ live: "v1" });
  b.install("v1");
  store.set("sfb.db", JSON.stringify({ version: "v1" }));
  const realFetch = globalThis.fetch;
  globalThis.fetch = async () => { throw new TypeError("Failed to fetch"); };   // a Wi-Fi with no internet
  try {
    const db = new DbClient(); flakyWorker(db, 1);
    const states = [];
    db.addEventListener("state", (e) => states.push(e.detail));
    await db.start();
    assert.equal(states.at(-1).state, "error");
    assert.ok(b.buckets.has("sfb-db-v1"), "kept: nothing was deleted before a new copy could be fetched");
    assert.equal(JSON.parse(store.get("sfb.db")).version, "v1");
  } finally { globalThis.fetch = realFetch; }
});

// ---- the first download and the download choice (2026-12-22): the core always downloads; the other departments follow
// the volunteer's choice and what the browser says about the connection (pure rules: download-plan.test.mjs)
const KB = 1024;
const file = (path, kb) => ({ path, gzBytes: kb * KB });
const dept = (id, name, tier, tag, kb) => ({ id, name, tier, items: 10,
  files: { cols: file(`files/${id}-c${tag}`, kb), strings: [file(`files/${id}-s`, 0)], upc: file(`files/${id}-u`, 0), tokens: file(`files/${id}-t`, 0) } });
/** A price list of three departments: Food (core, 500 KB), Home (300 KB) and Toys (200 KB), plus 10 KB of per-version
 *  files. `changed`: the departments whose prices differ from the first list (their columns file has new bytes). */
const priceList = (v, changed = []) => ({ version: v,
  shards: [dept("food", "Food", "core", changed.includes("food") ? v : "", 500), dept("home", "Home", "more", changed.includes("home") ? v : "", 300), dept("toys", "Toys", "more", changed.includes("toys") ? v : "", 200)],
  files: { equiv: file(`${v}/e.bin.gz`, 10), plu: file(`${v}/p.bin.gz`, 0) } });
/** A phone: the server's lists, what the browser says about its connection (undefined: nothing, as Safari), and a Cache
 *  Storage that can delete and list (what #cleanup and removeRest use). */
function phone({ live, lists, conn }) {
  const b = stubBrowser({ live });
  globalThis.caches.open = async (n) => {
    if (!b.buckets.has(n)) b.buckets.set(n, new Map());
    const m = b.buckets.get(n);
    return { match: async (u) => m.get(String(u)), put: async (u, r) => { m.set(String(u), r); },
      delete: async (u) => m.delete(typeof u === "string" ? u : [...m.keys()].find((k) => new URL(k, location.href).href === u.url)),
      keys: async () => [...m.keys()].map((k) => ({ url: new URL(k, location.href).href })) };
  };
  const server = { live, onFetch: null };
  globalThis.fetch = async (url) => {
    url = String(url); b.fetched.push(url); server.onFetch?.(url);
    const r = (body, ct = "application/json") => ({ ok: true, status: 200, headers: { get: () => ct }, json: async () => JSON.parse(body), clone() { return this; } });
    if (url.endsWith("current.json")) return r(JSON.stringify({ version: server.live }));
    const m = /\/db\/([^/]+)\/manifest\.json$/.exec(url);
    return m ? r(JSON.stringify(lists[m[1]])) : r("pack", "application/octet-stream");
  };
  if (conn === undefined) delete nav.connection; else nav.connection = conn;
  return { ...b, server, got: (re) => b.fetched.filter((u) => u.includes("/db/files/") && re.test(u)).map((u) => u.split("/").pop()).sort(),
    has: (name) => b.buckets.get("sfb-db-files")?.has(`./db/files/${name}`) || false };
}
/** Put a list on the phone as an earlier launch left it: its manifest and per-version files, and the named departments. */
async function onPhone(list, ids) {
  const vb = await caches.open("sfb-db-" + list.version), fb = await caches.open("sfb-db-files");
  const pack = { ok: true, status: 200, headers: { get: () => "application/octet-stream" }, clone() { return this; } };
  await vb.put(`./db/${list.version}/manifest.json`, { ...pack, json: async () => list });
  for (const f of [list.files.equiv, list.files.plu]) await vb.put("./db/" + f.path, pack);
  for (const sh of list.shards) if (ids.includes(sh.id)) for (const f of [sh.files.cols, sh.files.upc, sh.files.tokens, ...sh.files.strings]) await fb.put("./db/" + f.path, pack);
  store.set("sfb.db", JSON.stringify({ version: list.version }));
}
/** The search worker as the client sees it: it opens the shards it is told to and reports the rest as pending. */
function shardWorker(db, ids = ["food", "home", "toys"]) {
  const w = { loads: [], opened: new Set(), version: null, unloads: 0 };
  db.worker.postMessage = (m) => setTimeout(() => {
    if (m.type === "unload") { w.opened.clear(); w.version = null; w.unloads++; db.worker.onmessage({ data: { id: m.id, type: "result", result: true } }); return; }
    if (m.type !== "load") { db.worker.onmessage({ data: { id: m.id, type: "result", result: null } }); return; }
    if (w.version !== m.manifest.version) { w.opened.clear(); w.version = m.manifest.version; }
    for (const id of m.only) w.opened.add(id);
    w.loads.push(`${m.manifest.version}:${m.only.join("+")}`);
    db.worker.onmessage({ data: { id: m.id, type: "ready", stats: { shards: [...w.opened], pending: ids.filter((id) => !w.opened.has(id)), items: 10 * w.opened.size } } });
  });
  return w;
}
const until = async (fn, ms = 1000) => { for (let i = 0; i < ms / 5 && !fn(); i++) await new Promise((r) => setTimeout(r, 5)); return fn(); };
const quiet = () => new Promise((r) => setTimeout(r, 60));     // the launch's background steps (open the rest, check for an update) have run
const choice = () => JSON.parse(store.get("sfb.download") || "null");
const MORE = /\/(home|toys)-/;

test("first install where the browser says nothing about the connection (an iPhone): the core downloads, the other departments wait and say how much they are", async () => {
  const b = phone({ live: "v1", lists: { v1: priceList("v1") } });
  const db = new DbClient(); const w = shardWorker(db);
  const steps = [];
  db.addEventListener("progress", (e) => { if (e.detail.phase === "download") steps.push(e.detail); });
  await db.start(); await quiet();
  assert.equal(db.version, "v1");
  assert.deepEqual(w.loads, ["v1:food"], "the app is ready on food and essentials");
  assert.deepEqual(b.got(MORE), [], "not one file of the other departments was fetched");
  assert.deepEqual(db.held, { why: "ask", shards: [{ id: "home", name: "Home" }, { id: "toys", name: "Toys" }], bytes: 500 * KB });
  assert.equal(db.more, null, "nothing is on its way by itself");
  // the card can say the real totals from the first moment: what is downloading, what the whole list is, what happens to the rest
  assert.deepEqual(steps[0].plan, { coreBytes: 510 * KB, moreBytes: 500 * KB, totalBytes: 1010 * KB, decision: "wait" });
  assert.deepEqual([steps[0].doneBytes, steps[0].totalBytes, steps.at(-1).doneBytes], [0, 510 * KB, 510 * KB]);
  assert.deepEqual(db.listBytes(), { core: 510 * KB, more: 500 * KB, total: 1010 * KB });
  assert.deepEqual(db.restShards().map((s) => [s.name, s.state, s.bytes]), [["Home", "waiting", 300 * KB], ["Toys", "waiting", 200 * KB]]);
  assert.equal(db.installedBytes(), 510 * KB);
  assert.deepEqual(choice(), { choice: "ask", ok: null }, "the default is on record from the first download");

  // "Download now": the go-ahead for this price list, on whatever connection the phone has
  const events = [];
  for (const ev of ["rest", "more"]) db.addEventListener(ev, () => events.push(ev));
  assert.equal(await db.downloadRest(), true);
  await until(() => !db.more && !db.held);
  assert.deepEqual(b.got(MORE), ["home-c", "home-s", "home-t", "home-u", "toys-c", "toys-s", "toys-t", "toys-u"]);
  assert.deepEqual(w.loads, ["v1:food", "v1:food+home+toys"]);
  assert.deepEqual([db.held, db.more], [null, null]);
  assert.deepEqual(events, ["rest", "more"], "the app hears that they are on their way, then that they joined the search");
  assert.deepEqual(choice(), { choice: "ask", ok: "v1" }, "the go-ahead is remembered for this price list only");
  assert.deepEqual(db.restShards().map((s) => s.state), ["open", "open"]);
  assert.equal(db.installedBytes(), 1010 * KB);
});

test("a go-ahead survives an interrupted download: the next launch resumes it without asking again", async () => {
  const v1 = priceList("v1");
  const b = phone({ live: "v1", lists: { v1 } });
  await onPhone(v1, ["food", "home"]);                         // Toys had not arrived when the app was closed
  store.set("sfb.download", JSON.stringify({ choice: "ask", ok: "v1" }));
  const db = new DbClient(); const w = shardWorker(db);
  await db.start();
  assert.deepEqual(db.more, { loaded: ["food"], pending: ["home", "toys"] });
  assert.deepEqual(db.restShards().map((s) => [s.name, s.state]), [["Home", "opening"], ["Toys", "arriving"]], "Home is on the phone and joining the search; Toys is still to download");
  await until(() => !db.more);
  assert.deepEqual(b.got(MORE), ["toys-c", "toys-s", "toys-t", "toys-u"]);
  assert.deepEqual(w.loads, ["v1:food", "v1:food+home+toys"]);
  assert.equal(db.held, null);
});

test("the default follows what the browser reports: Wi-Fi downloads the rest, mobile data and Data Saver wait", async () => {
  for (const [conn, downloads] of [[{ type: "wifi", saveData: false }, true], [{ type: "ethernet" }, true], [{ type: "cellular", saveData: false }, false],
    [{ type: "wifi", saveData: true }, false], [{ effectiveType: "4g" }, false]]) {
    store.clear();
    const b = phone({ live: "v1", lists: { v1: priceList("v1") }, conn });
    const db = new DbClient(); shardWorker(db);
    const steps = [];
    db.addEventListener("progress", (e) => { if (e.detail.phase === "download" && !e.detail.background) steps.push(e.detail.plan.decision); });
    await db.start(); await until(() => !db.more); await quiet();
    assert.equal(b.got(MORE).length, downloads ? 8 : 0, JSON.stringify(conn));
    assert.equal(steps[0], downloads ? "download" : "wait", JSON.stringify(conn));
    assert.equal(db.held?.why, downloads ? undefined : "ask", JSON.stringify(conn));
    assert.deepEqual(choice(), { choice: "ask", ok: null });
  }
  delete nav.connection;
});

test("'All departments' downloads the rest on any connection; 'Food and essentials only' never does", async () => {
  store.set("sfb.download", JSON.stringify({ choice: "auto", ok: null }));
  let b = phone({ live: "v1", lists: { v1: priceList("v1") }, conn: { type: "cellular", saveData: true } });
  let db = new DbClient(); let w = shardWorker(db);
  await db.start(); await until(() => !db.more);
  assert.equal(b.got(MORE).length, 8);
  assert.deepEqual(w.loads, ["v1:food", "v1:food+home+toys"]); assert.equal(db.held, null);

  store.clear(); store.set("sfb.download", JSON.stringify({ choice: "core", ok: null }));
  b = phone({ live: "v1", lists: { v1: priceList("v1") }, conn: { type: "wifi", saveData: false } });
  db = new DbClient(); w = shardWorker(db);
  await db.start(); await quiet();
  assert.deepEqual(b.got(MORE), []);
  assert.deepEqual(db.held, { why: "choice", shards: [{ id: "home", name: "Home" }, { id: "toys", name: "Toys" }], bytes: 500 * KB });
  assert.deepEqual(db.restShards().map((s) => s.state), ["off", "off"]);
  assert.equal(await db.downloadRest(), false, "there is no Download now under food and essentials only: the choice is changed instead");
  assert.deepEqual(b.got(MORE), []);
  delete nav.connection;
});

test("changing the choice later: 'All departments' starts the download, 'Food and essentials only' stops asking and removes nothing", async () => {
  const b = phone({ live: "v1", lists: { v1: priceList("v1") } });
  const db = new DbClient(); const w = shardWorker(db);
  await db.start(); await quiet();
  assert.equal(db.held.why, "ask");
  await db.setDownloadChoice("core");
  assert.equal(db.downloadChoice, "core"); assert.equal(db.held.why, "choice"); assert.deepEqual(b.got(MORE), []);
  await db.setDownloadChoice("auto");
  await until(() => !db.more && !db.held);
  assert.equal(b.got(MORE).length, 8);
  assert.deepEqual(w.loads, ["v1:food", "v1:food+home+toys"]);
  // back to food and essentials only: what is on the phone stays, in the search, until it is removed on purpose
  await db.setDownloadChoice("core");
  assert.deepEqual(db.restShards().map((s) => s.state), ["open", "open"]);
  assert.ok(b.has("home-c") && b.has("toys-c"));
  assert.equal(db.held, null);
  await db.setDownloadChoice("sometimes");                      // not a choice: ignored
  assert.equal(db.downloadChoice, "core");
});

test("removing the other departments is its own deliberate step: their files go, the search reopens on the core", async () => {
  const v1 = priceList("v1");
  const b = phone({ live: "v1", lists: { v1 } });
  await onPhone(v1, ["food", "home", "toys"]);
  store.set("sfb.download", JSON.stringify({ choice: "auto", ok: null }));
  const db = new DbClient(); const w = shardWorker(db);
  await db.start(); await until(() => !db.more); await quiet();
  assert.equal(await db.removeRest(), false, "refused while the choice would only download them again");
  assert.ok(b.has("home-c"));
  await db.setDownloadChoice("core");
  assert.equal(await db.removeRest(), true);
  for (const f of ["home-c", "home-s", "home-u", "home-t", "toys-c", "toys-s", "toys-u", "toys-t"]) assert.equal(b.has(f), false, f);
  for (const f of ["food-c", "food-s", "food-u", "food-t"]) assert.equal(b.has(f), true, f);
  assert.equal(w.unloads, 1); assert.equal(w.loads.at(-1), "v1:food");
  assert.equal(db.version, "v1");
  assert.deepEqual(db.held, { why: "choice", shards: [{ id: "home", name: "Home" }, { id: "toys", name: "Toys" }], bytes: 500 * KB });
  assert.equal(db.installedBytes(), 510 * KB);
  await quiet();
  assert.deepEqual(b.got(MORE), [], "and nothing fetches them back");
});

test("a phone that held every department before the choice existed keeps receiving them: nothing is removed or asked at an update", async () => {
  const v1 = priceList("v1"), v2 = priceList("v2", ["food", "home"]);       // Toys was not re-crawled: its files are the same
  const b = phone({ live: "v2", lists: { v1, v2 } });                        // no navigator.connection: an iPhone
  await onPhone(v1, ["food", "home", "toys"]);                               // installed before 2026-12-22: no choice on record
  const db = new DbClient(); const w = shardWorker(db);
  const seen = [];
  db.addEventListener("update-available", (e) => seen.push(e.detail.version));
  await db.start();
  assert.deepEqual(choice(), { choice: "auto", ok: null }, "recorded as the choice that matches what the phone has");

  await until(() => seen.length);
  assert.deepEqual(b.got(/-c/), ["food-cv2", "home-cv2"], "the update fetched only the files that changed, the other departments' included");
  await db.applyUpdate(); await until(() => !db.more);
  assert.equal(db.version, "v2");
  assert.deepEqual(w.loads.slice(-2), ["v2:food", "v2:food+home+toys"], "after the swap the other departments open right behind the core");
  assert.equal(db.held, null);
});

test("an update follows the same choice: under 'ask' without Wi-Fi the new list opens on its core, unchanged departments stay, and the changed ones wait for a go-ahead", async () => {
  const v1 = priceList("v1"), v2 = priceList("v2", ["food", "home"]);
  const b = phone({ live: "v2", lists: { v1, v2 }, conn: { type: "cellular", saveData: false } });
  await onPhone(v1, ["food", "home", "toys"]);
  store.set("sfb.download", JSON.stringify({ choice: "ask", ok: "v1" }));    // the go-ahead was for the first list
  const db = new DbClient(); const w = shardWorker(db);
  const seen = [];
  db.addEventListener("update-available", (e) => seen.push(e.detail.version));
  await db.start(); await until(() => seen.length);
  assert.deepEqual(b.got(/-c/), ["food-cv2"], "the new list's food and essentials, and nothing of the other departments");
  await db.applyUpdate(); await until(() => !db.more);
  assert.equal(db.version, "v2");
  assert.deepEqual(w.loads.slice(-2), ["v2:food", "v2:food+toys"], "Toys did not change, so it is still on the phone and in the search");
  assert.deepEqual(db.held, { why: "ask", shards: [{ id: "home", name: "Home" }], bytes: 300 * KB }, "Home's new prices wait, and the app can say they are 300 KB");
  assert.deepEqual(db.restShards().map((s) => [s.name, s.state]), [["Home", "waiting"], ["Toys", "open"]]);
  await db.downloadRest(); await until(() => !db.more && !db.held);
  assert.deepEqual(b.got(/home-c/), ["home-cv2"]);
  assert.deepEqual(w.loads.at(-1), "v2:food+home+toys");
  assert.deepEqual(choice(), { choice: "ask", ok: "v2" });
  delete nav.connection;
});

test("leaving Wi-Fi during the download stops it: the files on their way finish, no new one starts, and the rest waits", async () => {
  const conn = { type: "wifi", saveData: false };
  const b = phone({ live: "v1", lists: { v1: priceList("v1") }, conn });
  b.server.onFetch = (url) => { if (MORE.test(url)) conn.type = "cellular"; };     // the phone walks out of range at the first of these files
  const db = new DbClient(); const w = shardWorker(db);
  await db.start(); await until(() => !db.more); await quiet();
  const got = b.got(MORE).length;
  assert.ok(got >= 1 && got <= 3, `${got} of 8 files fetched (three download at a time)`);
  assert.equal(db.held?.why, "ask");
  assert.ok(db.held.shards.length >= 1 && db.held.bytes > 0);
  assert.deepEqual(w.loads[0], "v1:food");
  // back on Wi-Fi (the browser's "change" event, or the next launch): it resumes by itself
  conn.type = "wifi"; b.server.onFetch = null;
  await db.checkForUpdate(); await until(() => !db.more && !db.held);
  assert.equal(b.got(MORE).length, 8);
  assert.equal(db.held, null);
  delete nav.connection;
});

test("an older install that had only food and essentials (its first download was cut short) gets the default, decided once", async () => {
  const v1 = priceList("v1");
  const b = phone({ live: "v1", lists: { v1 }, conn: { type: "wifi", saveData: false } });
  await onPhone(v1, ["food"]);                                   // installed before 2026-12-22: no choice on record
  let db = new DbClient(); shardWorker(db);
  await db.start(); await until(() => !db.more && !db.held);
  assert.deepEqual(choice(), { choice: "ask", ok: null });
  assert.equal(b.got(MORE).length, 8, "on Wi-Fi the default downloads the rest");
  // the next launch finds every department and a choice on record: it is not turned into 'all departments'
  db = new DbClient(); shardWorker(db);
  await db.start(); await until(() => !db.more);
  assert.deepEqual(choice(), { choice: "ask", ok: null });
  delete nav.connection;
});
