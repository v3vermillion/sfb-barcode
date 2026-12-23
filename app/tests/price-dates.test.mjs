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

test("build-db: an item Walmart returned without a price of its own states the day of its own price, whatever its department's date", async () => {
  // crawler/process.py keep_unlisted (2026-12-23): Food was crawled for this list, yet two of its rows keep an older price
  const unlisted = (priced) => ({ flags: ["carried_over", "unlisted"], priced, stock: "Not available" });
  const beans = row("Great Value Pinto Beans, 32 oz", "Food"), salsa = row("GOYA Salsa Verde, 17.6 oz", "Food", unlisted("2026-10-13")),
    chips = row("Santitas Tortilla Chips, 11 oz Bag", "Food", unlisted("2026-08-02")), toy = row("Adventure Force Toy Car", "Toys", old),
    blocks = row("Spark Create Imagine Wooden Blocks", "Toys", unlisted("2026-09-01")), future = row("Great Value Black Beans, 15 oz", "Food", unlisted("2027-01-05")),
    undated = row("Great Value Kidney Beans, 15 oz", "Food", { flags: ["carried_over", "unlisted"] }),
    shelf = row("Great Value Corn Tortillas, 30 Count", "Food", { flags: ["carried_over", "unlisted", "store_price"], priced: "2026-10-13", online_price: 2.1, store_checked: "2026-12-01", store_stock: "Available" }),
    line = row("Great Value Sparkling Water Lime, 12 fl oz", "Food", { flags: ["unlisted", "carried_over", "family_price"], priced: "2026-12-23" });
  const db = await build([beans, salsa, chips, toy, blocks, future, undated, shelf, line], { published: "2026-12-23T16:00:00+00:00", full_published: "2026-10-13T15:31:00+00:00",
    departments: { Food: { crawled: "2026-12-22T12:00:00+00:00", run_id: "this-run" }, Toys: { crawled: "2026-10-21T09:00:42+00:00", run_id: "earlier" } } });
  assert.deepEqual(priceDateOf(await itemOf(db, beans), db.manifest), { date: "2026-12-23", list: "2026-12-23", carried: false });
  assert.deepEqual(priceDateOf(await itemOf(db, salsa), db.manifest), { date: "2026-10-13", list: "2026-12-23", carried: true, unlisted: true });
  assert.equal(priceDateOf(await itemOf(db, chips), db.manifest).date, "2026-08-02", "each row its own day");
  assert.equal((await itemOf(db, salsa)).pricedOn, "2026-10-13"); assert.equal((await itemOf(db, beans)).pricedOn, null);
  // the shard's own date is for the rows of a department that was not crawled, and counts only those
  assert.deepEqual(shard(db, "toys").carried, { date: "2026-10-21", items: 1, depts: ["Toys"] });
  assert.equal(priceDateOf(await itemOf(db, toy), db.manifest).date, "2026-10-21");
  assert.equal(priceDateOf(await itemOf(db, blocks), db.manifest).date, "2026-09-01");
  assert.equal(shard(db, "food").carried, undefined, "Food was crawled for this list: no department date, and the kept rows do not make one");
  // never a day after the list's own, never a guess: such a row falls back to what the pack says of its department
  assert.deepEqual(priceDateOf(await itemOf(db, future), db.manifest), { date: null, list: "2026-12-23", carried: true });
  assert.equal((await itemOf(db, undated)).pricedOn, null);
  assert.equal(priceDateOf(await itemOf(db, shelf), db.manifest).date, "2026-12-01", "the store's shelf price is what shows: its day, when newer");
  // a kept row its product line priced in this build (priced = the list's day) is an ordinary row of this list
  const lined = await itemOf(db, line);
  assert.deepEqual(priceDateOf(lined, db.manifest), { date: "2026-12-23", list: "2026-12-23", carried: false });
  assert.equal(lined.pricedOn, null); assert.equal(lined.carried, false);
  assert.doesNotMatch(notesFor(fromItem(lined), { priceDateLong: "December 23, 2026", carriedDateLong: "" }).map((n) => n.text).join(" "), /no price of its own|previous price list|not part of/);
  // the note says why this one item is older than its department
  const notes = (it, d) => notesFor(fromItem(it), { priceDateLong: "December 23, 2026", carriedDateLong: d }).map((n) => n.text).join(" ");
  assert.match(notes(await itemOf(db, salsa), "October 13, 2026"), /Walmart had no price of its own for this item at the December 23, 2026 update\. Its price was last updated on October 13, 2026\./);
  assert.doesNotMatch(notes(await itemOf(db, salsa), "October 13, 2026"), /department was not part/);
  assert.match(notes(await itemOf(db, toy), "October 21, 2026"), /This item's department was not part of the December 23, 2026 update\. Its price was last updated on October 21, 2026\./);
  assert.doesNotMatch(notes(await itemOf(db, beans), ""), /update/);
});

test("a pack built before items stated their own day opens as before", () => {
  assert.deepEqual(priceDateOf({ ...item(0, 7, true), pricedOn: null }, MANIFEST), { date: "2026-10-13", list: "2026-10-21", carried: true });
  assert.deepEqual(priceDateOf({ ...item(2, 5, false), pricedOn: "2026-11-30" }, MANIFEST), { date: "2026-10-21", list: "2026-10-21", carried: false }, "a day after the list's own is not believed");
  assert.deepEqual(priceDateOf({ ...item(2, 5, true), pricedOn: "2026-09-01" }, MANIFEST), { date: "2026-09-01", list: "2026-10-21", carried: true, unlisted: true });
});

test("build-db: a published manifest without department dates yields a pack without them, and the app says nothing it does not know", async () => {
  const beans = row("Great Value Black Beans, 15 oz", "Food", old);
  const db = await build([beans], { published: "2026-10-09T00:00:00Z" });
  assert.equal(shard(db, "food").carried, undefined);
  const it = await itemOf(db, beans);
  assert.equal(it.carried, true);
  assert.deepEqual(priceDateOf(it, db.manifest), { date: null, list: "2026-10-09", carried: true });
});
