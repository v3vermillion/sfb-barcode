// The date of a price (2026-12-22). A department that was not crawled for a price list is carried over from an earlier
// one; tools/build-db.mjs dates those rows per shard from the published manifest (departments[name].crawled, else
// full_published), and resolve.js reads the date for the item on screen. An older pack states no date and the app keeps
// its undated sentence.
import { test } from "node:test";
import assert from "node:assert/strict";
import fs from "node:fs";
import os from "node:os";
import path from "node:path";
import zlib from "node:zlib";
import { execFileSync } from "node:child_process";
import { fileURLToPath } from "node:url";
import { openPack } from "../tools/search-harness.mjs";
import { priceDateOf, priceDatesOf, notesFor, fromItem } from "../public/js/resolve.js";

const APP = path.resolve(path.dirname(fileURLToPath(import.meta.url)), "..");
const SPAN = 16777216;

// ---- the pure selection
const MANIFEST = { priceDate: "2026-10-21", shards: [
  { id: "food", name: "Food", carried: { date: "2026-10-13", items: 3, depts: ["Food"] } },
  { id: "health-and-medicine", name: "Health and Medicine", carried: { date: "2026-10-13", items: 1, depts: ["Pharmacy"] } },
  { id: "baby", name: "Baby" },
  { id: "pets", name: "Pets", carried: { date: "2026-09-30", items: 2, depts: ["Pets"] } },
] };
const item = (shard, rank, carried) => ({ rank: shard * SPAN + rank, id: 1, brand: "", name: "Item", priceCents: 100, carried });

test("a row crawled for the list carries the list's date; a carried-over row the day it was last priced", () => {
  assert.deepEqual(priceDateOf(item(2, 5, false), MANIFEST), { date: "2026-10-21", list: "2026-10-21", carried: false });
  assert.deepEqual(priceDateOf(item(0, 7, true), MANIFEST), { date: "2026-10-13", list: "2026-10-21", carried: true });
  assert.equal(priceDateOf(item(3, 0, true), MANIFEST).date, "2026-09-30", "each shard states its own date");
  // a shard shared by two departments: only the carried-over rows (Pharmacy) take the older date
  assert.equal(priceDateOf(item(1, 2, false), MANIFEST).date, "2026-10-21");
  assert.equal(priceDateOf(item(1, 3, true), MANIFEST).date, "2026-10-13");
  assert.equal(priceDateOf(null, MANIFEST).date, "2026-10-21", "no item (a produce code, a store label): the list's date");
});

test("a pack that states no date for its carried-over rows gives none (never a guess)", () => {
  const old = { priceDate: "2026-10-21", shards: [{ id: "food", name: "Food" }] };
  assert.deepEqual(priceDateOf(item(0, 1, true), old), { date: null, list: "2026-10-21", carried: true });
  assert.equal(priceDateOf(item(0, 1, true), { published: "2026-10-21T16:59:56+00:00", files: {} }).date, null, "a format 2 pack has no shards");
  assert.equal(priceDateOf(item(0, 1, true), { published: "2026-10-21T16:59:56+00:00", files: {} }).list, "2026-10-21");
  assert.equal(priceDateOf(item(9, 1, true), MANIFEST).date, null, "an item id outside the manifest's shards");
  assert.equal(priceDateOf(item(0, 1, true), null).date, null);
  // a date that is not a date, or is after the list's own, is not shown
  for (const bad of ["soon", "2026-10-22", 20261013, ""]) {
    assert.equal(priceDateOf(item(0, 1, true), { priceDate: "2026-10-21", shards: [{ id: "food", carried: { date: bad } }] }).date, null, String(bad));
  }
});

test("priceDatesOf lists every older date in the list with its departments, oldest first", () => {
  assert.deepEqual(priceDatesOf(MANIFEST), { list: "2026-10-21", carried: [
    { date: "2026-09-30", depts: ["Pets"] }, { date: "2026-10-13", depts: ["Food", "Pharmacy"] }] });
  assert.deepEqual(priceDatesOf({ priceDate: "2026-10-21", shards: [{ id: "food" }] }), { list: "2026-10-21", carried: [] });
  assert.deepEqual(priceDatesOf(null), { list: "", carried: [] });
});

test("the carried-over note names the day the price was last updated, and keeps the undated sentence without one", () => {
  const res = fromItem({ ...item(0, 7, true), upc: "00078742054261" });
  const dated = notesFor(res, { priceDateLong: "October 21, 2026", carriedDateLong: "October 13, 2026" }).map((n) => n.text).join(" ");
  assert.match(dated, /was not part of the October 21, 2026 update\. Its price was last updated on October 13, 2026\./);
  assert.doesNotMatch(dated, /previous price list/);
  const undated = notesFor(res, { priceDateLong: "October 21, 2026" }).map((n) => n.text).join(" ");
  assert.match(undated, /was not part of the October 21, 2026 update, so its price is from the previous price list\./);
  assert.equal(notesFor(res, { priceDateLong: "October 21, 2026", carriedDateLong: "October 13, 2026" }).find((n) => /last updated/.test(n.text)).tone, "equiv");
  assert.ok(!notesFor(fromItem(item(2, 5, false)), { priceDateLong: "October 21, 2026", carriedDateLong: "October 13, 2026" }).some((n) => /update/.test(n.text)), "a row crawled for the list has no such note");
});

// ---- the pack builder dates the shards from the published manifest
let id = 5000;
const row = (name, dept, extra = {}) => ({ id: id++, upc: String(71000000000 + id).padStart(14, "0"), name, brand: "Great Value", price: 1.5, size: 10, unit: "oz", pack: 1,
  cat: "7", dept, flags: [], primary: true, stock: "Available", ...extra });
const old = { flags: ["carried_over"] };
let builds = 0;
function build(rows, manifest) {
  const tmp = fs.mkdtempSync(path.join(os.tmpdir(), "sfb-dates-"));
  const version = `test-dates-${++builds}`;   // a snapshot id of its own, as every published list has: the worker keeps the open shards of a version it already holds
  const pub = path.join(tmp, "store", "build", "published");
  fs.mkdirSync(pub, { recursive: true });
  fs.writeFileSync(path.join(pub, "items.jsonl.gz"), zlib.gzipSync(rows.map((r) => JSON.stringify(r)).join("\n") + "\n"));
  fs.writeFileSync(path.join(pub, "manifest.json"), JSON.stringify({ version, ...manifest }));
  execFileSync(process.execPath, [path.join(APP, "tools", "build-db.mjs"), "--store", path.join(tmp, "store"), "--out", path.join(tmp, "db")], { stdio: "ignore" });
  return openPack(path.join(tmp, "db"));
}
const shard = (db, sid) => db.manifest.shards.find((s) => s.id === sid);
const itemOf = async (db, r) => db.lookupUpc(Number(r.upc))[0];   // the harness calls the worker directly: an array of items

test("build-db: a carried-over department is dated by its last crawl, else by the last full list; a crawled one is not dated", async () => {
  const beans = row("Great Value Pinto Beans, 32 oz", "Food", old), wipes = row("Parent's Choice Baby Wipes, 100 Count", "Baby"),
    aspirin = row("Equate Aspirin 325 mg, 100 Count", "Health and Medicine", old), toy = row("Adventure Force Toy Car", "Toys", old);
  const db = await build([beans, wipes, aspirin, toy], { published: "2026-11-20T16:00:00+00:00", full_published: "2026-10-13T15:31:00+00:00",
    departments: { Baby: { crawled: "2026-11-20T01:17:27+00:00", run_id: "this-run" }, "Health and Medicine": { crawled: "2026-11-05T19:34:16+00:00", run_id: "earlier" } } });
  assert.equal(db.manifest.priceDate, "2026-11-20");
  assert.deepEqual(shard(db, "food").carried, { date: "2026-10-13", items: 1, depts: ["Food"] }, "no date of its own: the last full list");
  assert.deepEqual(shard(db, "health-and-medicine").carried, { date: "2026-11-05", items: 1, depts: ["Health and Medicine"] }, "its own last crawl");
  assert.equal(shard(db, "toys").carried.date, "2026-10-13");
  assert.equal(shard(db, "baby").carried, undefined, "crawled for this list: the list's date");
  // the app reads the same dates for the items themselves
  assert.deepEqual(priceDateOf(await itemOf(db, beans), db.manifest), { date: "2026-10-13", list: "2026-11-20", carried: true });
  assert.deepEqual(priceDateOf(await itemOf(db, aspirin), db.manifest), { date: "2026-11-05", list: "2026-11-20", carried: true });
  assert.deepEqual(priceDateOf(await itemOf(db, wipes), db.manifest), { date: "2026-11-20", list: "2026-11-20", carried: false });
  assert.deepEqual(priceDatesOf(db.manifest).carried.map((c) => c.date), ["2026-10-13", "2026-11-05"]);
});

test("build-db: a department that shares a shard keeps it while one date covers the shard's carried-over rows", async () => {
  // as in the list of 2026-10-21: Health and Medicine crawled, Pharmacy (in its shard) carried over
  const aspirin = row("Equate Aspirin 325 mg, 100 Count", "Health and Medicine"), strips = row("ReliOn Test Strips, 50 Count", "Pharmacy", old);
  const db = await build([aspirin, strips], { published: "2026-10-21T16:59:56+00:00", full_published: "2026-10-13T15:31:00+00:00",
    departments: { "Health and Medicine": { crawled: "2026-10-20T19:34:16+00:00", run_id: "this-run" } } });
  assert.deepEqual(db.manifest.shards.map((s) => s.id), ["health-and-medicine"]);
  assert.deepEqual(shard(db, "health-and-medicine").carried, { date: "2026-10-13", items: 1, depts: ["Pharmacy"] });
  assert.equal(priceDateOf(await itemOf(db, strips), db.manifest).date, "2026-10-13");
  assert.equal(priceDateOf(await itemOf(db, aspirin), db.manifest).date, "2026-10-21", "the crawled rows of the same shard keep the list's date");
});

test("build-db: two departments of one shard carried over from different lists get a shard each, so every row has its date", async () => {
  const aspirin = row("Equate Aspirin 325 mg, 100 Count", "Health and Medicine", old), strips = row("ReliOn Test Strips, 50 Count", "Pharmacy", old);
  const db = await build([aspirin, strips], { published: "2026-11-20T16:00:00+00:00", full_published: "2026-10-13T15:31:00+00:00",
    departments: { "Health and Medicine": { crawled: "2026-11-05T19:34:16+00:00", run_id: "earlier" } } });
  assert.deepEqual(db.manifest.shards.map((s) => [s.id, s.tier, s.carried?.date]), [["health-and-medicine", "core", "2026-11-05"], ["pharmacy", "core", "2026-10-13"]]);
  assert.equal(priceDateOf(await itemOf(db, aspirin), db.manifest).date, "2026-11-05");
  assert.equal(priceDateOf(await itemOf(db, strips), db.manifest).date, "2026-10-13");
});

test("build-db: a published manifest without department dates yields a pack without them, and the app says nothing it does not know", async () => {
  const beans = row("Great Value Black Beans, 15 oz", "Food", old);
  const db = await build([beans], { published: "2026-10-09T00:00:00Z" });
  assert.equal(shard(db, "food").carried, undefined);
  const it = await itemOf(db, beans);
  assert.equal(it.carried, true);
  assert.deepEqual(priceDateOf(it, db.manifest), { date: null, list: "2026-10-09", carried: true });
});
