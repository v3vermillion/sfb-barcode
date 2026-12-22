// The first download and the download choice (2026-12-22): which departments may download now, given the volunteer's
// choice, what the browser says about the connection, and what is already on the phone. The core (food and essentials)
// always downloads; the other departments follow the choice. Pure functions of db-client.js; the flows are in
// db-client.test.mjs.
import { test } from "node:test";
import assert from "node:assert/strict";

globalThis.Worker = class { postMessage() {} terminate() {} };
const { DOWNLOAD_CHOICES, DEFAULT_CHOICE, connectionInfo, reportsWifi, moreDecision, downloadPlan } = await import("../public/js/db-client.js");

const MB = 1048576;
const shard = (id, name, tier, items, mb) => ({ id, name, tier, items,
  files: { cols: { path: `files/${id}c`, gzBytes: mb * MB / 2 }, strings: [{ path: `files/${id}s`, gzBytes: mb * MB / 4 }], upc: { path: `files/${id}u`, gzBytes: mb * MB / 8 }, tokens: { path: `files/${id}t`, gzBytes: mb * MB / 8 } } });
// the shape of the live list of 2026-10-21, in round numbers: 56 MB of food and essentials, 79 MB of everything else
const LIST = { shards: [shard("food", "Food", "core", 233_000, 13), shard("health", "Health and Medicine", "core", 134_000, 40),
  shard("home-1", "Home", "more", 373_000, 21), shard("home-2", "Home", "more", 373_000, 21), shard("toys", "Toys", "more", 313_000, 18), shard("office", "Office Supplies", "more", 177_000, 19)],
  files: { equiv: { path: "v/e", gzBytes: 2 * MB }, plu: { path: "v/p", gzBytes: MB } } };
const WIFI = { type: "wifi", saveData: false }, CELL = { type: "cellular", saveData: false };

test("the choices are: everything automatically, ask first (the default), food and essentials only", () => {
  assert.deepEqual(DOWNLOAD_CHOICES, ["auto", "ask", "core"]);
  assert.equal(DEFAULT_CHOICE, "ask");
});

test("connectionInfo reads what the browser says, and says nothing when the browser does not", () => {
  assert.equal(connectionInfo({}), null, "Safari on an iPhone has no navigator.connection");
  assert.equal(connectionInfo(null), null);
  assert.deepEqual(connectionInfo({ connection: { type: "wifi", saveData: false, effectiveType: "4g" } }), WIFI, "Chrome on Android");
  assert.deepEqual(connectionInfo({ connection: { type: "cellular", saveData: true } }), { type: "cellular", saveData: true });
  assert.deepEqual(connectionInfo({ connection: { effectiveType: "4g", downlink: 10 } }), { type: null, saveData: false }, "desktop Chrome: speed, but not the kind of connection");
  assert.deepEqual(connectionInfo({ mozConnection: { type: "wifi" } }), WIFI);
  assert.equal(reportsWifi(WIFI), true); assert.equal(reportsWifi(CELL), true);
  assert.equal(reportsWifi(null), false); assert.equal(reportsWifi({ type: null, saveData: false }), false);
});

test("moreDecision: 'auto' always downloads, 'core' never, 'ask' only on a reported Wi-Fi or after Download now", () => {
  for (const conn of [null, WIFI, CELL, { type: "wifi", saveData: true }, { type: null, saveData: false }]) {
    assert.equal(moreDecision("auto", conn), "download", `auto ${JSON.stringify(conn)}`);
    assert.equal(moreDecision("core", conn), "off", `core ${JSON.stringify(conn)}`);
    assert.equal(moreDecision("core", conn, { consent: true }), "off", "a go-ahead does not override food and essentials only");
  }
  assert.equal(moreDecision("ask", WIFI), "download");
  assert.equal(moreDecision("ask", { type: "ethernet", saveData: false }), "download");
  assert.equal(moreDecision("ask", CELL), "wait");
  assert.equal(moreDecision("ask", null), "wait", "an iPhone never says Wi-Fi: it waits for the go-ahead");
  assert.equal(moreDecision("ask", { type: null, saveData: false }), "wait", "a connection of unknown kind is not assumed to be free");
  for (const type of ["unknown", "none", "bluetooth", "wimax", "other"]) assert.equal(moreDecision("ask", { type, saveData: false }), "wait", type);
  assert.equal(moreDecision("ask", { type: "wifi", saveData: true }), "wait", "Data Saver waits, on Wi-Fi too");
  // the go-ahead ("Download now") is for one price list and holds on any connection
  for (const conn of [null, CELL, { type: "wifi", saveData: true }]) assert.equal(moreDecision("ask", conn, { consent: true }), "download");
});

test("downloadPlan: the real totals, and which shards download now, wait, or are left out", () => {
  const first = downloadPlan(LIST, { choice: "ask", conn: null, present: [], budgetBytes: 640 * MB });
  assert.equal(first.decision, "wait");
  assert.deepEqual(first.core, ["food", "health"]);
  assert.deepEqual(first.fetch, []);
  assert.deepEqual(first.waiting.map((s) => [s.id, s.name, s.bytes / MB]), [["home-1", "Home", 21], ["home-2", "Home", 21], ["toys", "Toys", 18], ["office", "Office Supplies", 19]]);
  assert.deepEqual(first.off, []);
  assert.deepEqual({ core: first.bytes.core / MB, more: first.bytes.more / MB, total: first.bytes.total / MB }, { core: 56, more: 79, total: 135 }, "the per-version files count with the core");

  const wifi = downloadPlan(LIST, { choice: "ask", conn: WIFI, present: ["food", "health"], budgetBytes: 640 * MB });
  assert.deepEqual([wifi.decision, wifi.fetch, wifi.waiting], ["download", ["home-1", "home-2", "toys", "office"], []]);

  const core = downloadPlan(LIST, { choice: "core", conn: WIFI, present: ["food", "health", "toys"], budgetBytes: 640 * MB });
  assert.equal(core.decision, "off");
  assert.deepEqual(core.keep, ["toys"], "a department already on the phone is kept whatever the choice: nothing is removed by choosing");
  assert.deepEqual(core.off.map((s) => s.id), ["home-1", "home-2", "office"]);
  assert.deepEqual(core.fetch, []);
  assert.equal(core.bytes.total / MB, 135, "the totals describe the list, not the choice");

  const resumed = downloadPlan(LIST, { choice: "ask", conn: CELL, consent: true, present: ["food", "health", "home-1"], budgetBytes: 640 * MB });
  assert.deepEqual([resumed.decision, resumed.keep, resumed.fetch], ["download", ["home-1"], ["home-2", "toys", "office"]]);
});

test("downloadPlan composes with the memory budget: a department past it is never downloaded, whatever the choice", () => {
  // core = 367k items = 51 MB of worker memory; 160 MB leaves room for the two Home shards (104 MB), not Toys or Office
  const plan = downloadPlan(LIST, { choice: "auto", conn: null, present: [], budgetBytes: 160 * MB });
  assert.deepEqual(plan.fetch, ["home-1", "home-2"]);
  assert.deepEqual(plan.skipped.map((s) => s.id), ["toys", "office"]);
  assert.equal(plan.bytes.more / MB, 42, "the total is what this phone can hold");
  assert.equal(plan.bytes.total / MB, 98);
  const ask = downloadPlan(LIST, { choice: "ask", conn: CELL, present: [], budgetBytes: 160 * MB });
  assert.deepEqual(ask.waiting.map((s) => s.id), ["home-1", "home-2"], "only what could be downloaded waits");
  assert.deepEqual(ask.skipped.map((s) => s.id), ["toys", "office"]);
});

test("downloadPlan on a pack without tiers (format 2) is all core", () => {
  const v2 = { files: { cols: { path: "c", gzBytes: 3 * MB }, strings: [{ path: "s", gzBytes: MB }], upc: { path: "u", gzBytes: MB }, tokens: { path: "t", gzBytes: MB }, equiv: { path: "e", gzBytes: MB }, plu: { path: "p", gzBytes: MB } } };
  const plan = downloadPlan(v2, { choice: "ask", conn: null });
  assert.deepEqual([plan.core, plan.fetch, plan.waiting, plan.off], [["all"], [], [], []]);
  assert.deepEqual([plan.bytes.core / MB, plan.bytes.more, plan.bytes.total / MB], [8, 0, 8]);
});

test("an unknown barcode says which departments are not on the phone, and only where that can be the reason", async () => {
  const { notesFor } = await import("../public/js/resolve.js");
  const unknown = { kind: "unknown", code: "012345678905", gtin: "00012345678905", codeType: "UPC-A", checkOk: true };
  const texts = (res, ctx) => notesFor(res, ctx).map((n) => n.text).join(" | ");
  const waiting = texts(unknown, { missing: "Home and Toys are not on this phone yet", liveCheck: true });
  assert.match(waiting, /Home and Toys are not on this phone yet, so an item from there is not found here\. When online, its Walmart price is checked live\. Settings has the download\./);
  const off = texts(unknown, { missing: "Home and Toys are not kept on this phone", liveCheck: false });
  assert.match(off, /not kept on this phone, so an item from there is not found here\. Settings has the download\./);
  assert.doesNotMatch(off, /checked live/, "no promise of a live check that is switched off");
  assert.doesNotMatch(texts(unknown, {}), /on this phone yet|kept on this phone/, "every department is on the phone: nothing to add");
  // a produce code or a store label that cannot be read is not explained by a missing department
  for (const res of [{ kind: "unknown", code: "4011", codeType: "PLU" }, { ...unknown, codeType: "store-label", badDigits: true }, { ...unknown, codeType: "store-label", noPrice: true }]) {
    assert.doesNotMatch(texts(res, { missing: "Home and Toys are not on this phone yet", liveCheck: true }), /not on this phone yet/, res.codeType);
  }
});
