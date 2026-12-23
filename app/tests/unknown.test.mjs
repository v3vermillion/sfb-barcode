// unknown.js: which barcodes are reported as found nowhere, the once-a-day queue that survives being offline, the tag
// that tells two phones apart, and the Worker's list made safe (docs/DECISIONS.md 2026-12-22).
import { test } from "node:test";
import assert from "node:assert/strict";
import fs from "node:fs";
import { reportable, cleanState, noteUnknown, recordUnknown, nextBatch, markSent, newDeviceId, deviceTag, splitShared, dayOf, UNKNOWN_BATCH, UNKNOWN_QUEUE_MAX } from "../public/js/unknown.js";

const G1 = "00096619261574", G2 = "04099100012347";
const T = Date.parse("2026-12-22T15:00:00Z"), DAY = 86400000;
const unknown = (over = {}) => ({ kind: "unknown", gtin: G1, codeType: "UPC-A", checkOk: true, ...over });

test("only a product barcode nothing knows is reported", () => {
  assert.equal(reportable(unknown()), true);
  assert.equal(reportable(unknown({ checkOk: null })), true, "a scanned code whose check digit the scanner already verified");
  for (const no of [null, { kind: "exact", gtin: G1 }, { kind: "equivalent", gtin: G1 }, { kind: "live", gtin: G1 }, { kind: "not-ready", gtin: G1 },
    unknown({ codeType: "PLU", gtin: undefined }), unknown({ codeType: "store-label", noPrice: true }), unknown({ badDigits: true }), unknown({ noPrice: true }),
    unknown({ checkOk: false }), unknown({ gtin: "123" }), unknown({ gtin: null }), unknown({ gtin: "00201234928759" })]) {
    assert.equal(reportable(no), false, JSON.stringify(no));        // a mistyped digit, a produce code, a store's price label, a store's own number range
  }
});

test("a number is queued once, sent once a day, and waits while the phone is offline", () => {
  let s = noteUnknown({}, G1, T);
  assert.deepEqual(s, { sent: {}, queue: [G1] });
  s = noteUnknown(s, G1, T + 1000);
  assert.deepEqual(s.queue, [G1], "already waiting");
  s = noteUnknown(s, G2, T + 2000);
  assert.deepEqual(nextBatch(s), [G1, G2]);
  s = markSent(s, [G1, G2], T + 3000);
  assert.deepEqual(s, { sent: { [G1]: "2026-12-22", [G2]: "2026-12-22" }, queue: [] });
  assert.deepEqual(noteUnknown(s, G1, T + 5 * 3600000).queue, [], "sent today: not again");
  const next = noteUnknown(s, G1, T + DAY);
  assert.deepEqual(next.queue, [G1], "the next day it may go once more");
  assert.deepEqual(next.sent, {}, "yesterday's record is dropped, so it never grows past a day's scans");
  assert.deepEqual(noteUnknown(s, "12345", T).queue, []);
  assert.equal(dayOf(T), "2026-12-22");
});

test("the queue is bounded and goes out in requests of 20", () => {
  let s = {};
  for (let i = 0; i < UNKNOWN_QUEUE_MAX + 30; i++) s = noteUnknown(s, String(40000000000000 + i), T);
  assert.equal(s.queue.length, UNKNOWN_QUEUE_MAX); assert.equal(s.queue[0], String(40000000000030), "the oldest go");
  assert.equal(nextBatch(s).length, UNKNOWN_BATCH);
  s = markSent(s, nextBatch(s), T);
  assert.equal(s.queue.length, UNKNOWN_QUEUE_MAX - UNKNOWN_BATCH);
  assert.deepEqual(cleanState({ sent: { x: 1, [G1]: "junk", [G2]: "2026-12-22" }, queue: [G1, G1, 7, "abc", G2] }), { sent: { [G2]: "2026-12-22" }, queue: [G1, G2] });
  assert.deepEqual(cleanState("nonsense"), { sent: {}, queue: [] });
});

test("the tag tells phones apart for one barcode and links nothing else", async () => {
  const a = newDeviceId(), b = newDeviceId();
  assert.match(a, /^[0-9a-f]{32}$/); assert.notEqual(a, b);
  const t1 = await deviceTag(a, G1), t2 = await deviceTag(a, G2), t3 = await deviceTag(b, G1);
  for (const t of [t1, t2, t3]) assert.match(t, /^[0-9a-f]{16}$/);
  assert.equal(await deviceTag(a, G1), t1, "the same phone and barcode: the same tag, so a phone counts once");
  assert.notEqual(t1, t3, "another phone: another tag");
  assert.notEqual(t1, t2, "another barcode: another tag, so two of a phone's matches cannot be linked");
  assert.ok(!t1.includes(a.slice(0, 8)) && !a.includes(t1.slice(0, 8)), "the number itself is not in the tag");
  assert.equal(await deviceTag("", G1), ""); assert.equal(await deviceTag(a, "123"), ""); assert.equal(await deviceTag(a, G1, {}), "");
});

test("the Worker's list is taken apart and anything not well formed is left out", () => {
  const got = splitShared({ ok: true, version: 7, learned: [{ gtin: G1, kind: "item", upc: "00078742054261", id: 5, title: "Corn", why: "walmart", at: "2026-12-22" }, { gtin: "bad" }, null],
    found: [{ gtin: G2, kind: "equiv", src: "usda", brand: "Clancy's", name: "Baked  Potato Crisps", quantity: "6 oz", est: 189.4, conf: "medium", tier: true, basis: "00078742054278", basis_id: 55, at: "2026-12-22", extra: "<b>" },
      { gtin: G1, est: 0, name: "No price" }, { gtin: G1, est: 100 }, { gtin: "1", est: 100, name: "x" }],
    names: [{ gtin: G1, src: "openfacts", brand: "B", name: "Kettle Chips", quantity: "" }, { gtin: G2 }, "x"] });
  assert.equal(got.matches.length, 1);
  assert.deepEqual(got.found, { [G2]: { src: "usda", brand: "Clancy's", name: "Baked Potato Crisps", quantity: "6 oz", est: 189, conf: "medium", tier: true, basis: "00078742054278", basisId: 55, at: "2026-12-22" } });
  assert.deepEqual(got.names, { [G1]: { src: "openfacts", brand: "B", name: "Kettle Chips", quantity: "" } });
  assert.deepEqual(splitShared(null), { matches: [], found: {}, names: {} });
  assert.equal(splitShared({ found: [{ gtin: G2, est: 5, name: "x", conf: "certain", basis: "abc" }] }).found[G2].conf, "low");
});

// ---- what app.js sends (it runs only in a page, so its source is checked; the Worker tests check what is stored)
const src = fs.readFileSync(new URL("../public/js/app.js", import.meta.url), "utf8");
test("a report carries barcode numbers and nothing else; a match carries the tag, never the phone's number", () => {
  const report = src.match(/async function flushUnknown\(\)[\s\S]*?\n}\n/)?.[0] || "";
  assert.match(report, /\/v1\/unknown/);
  assert.match(report, /body: JSON\.stringify\(\{ gtins \}\)/, "the body is the list of numbers");
  for (const word of ["query", "tally", "title", "deviceId", "recent", "prefs"]) assert.ok(!report.includes(word), word);
  const share = src.match(/async function shareMatch[\s\S]*?\n}\n/)?.[0] || "";
  assert.match(share, /deviceTag\(deviceId\(\), gtin\)/);
  assert.match(share, /JSON\.stringify\(\{ gtin, upc: String\(item\.upc\), title: titleOf\(item\), \.\.\.\(tag \? \{ tag \} : \{\}\), \.\.\.\(forget \? \{ forget: true \} : \{\}\) \}\)/);
  assert.equal((src.match(/deviceId\(\)/g) || []).length, 2, "the phone's number is used to make the tag and nowhere else");
  assert.match(src, /liveCheck\(res\)\.then\(\(out\) => \{ if \(out !== "found"\) reportUnknown\(res\); \}/, "reported only when the live check did not find it");
});

test("Reset app data removes the queue, what the lookup found and the phone's number", () => {
  const reset = src.match(/act === "reset-yes"[\s\S]{0,500}?location\.reload\(\)/)?.[0] || "";
  for (const k of ["LEARNED_KEY", "FOUND_KEY", "UNKNOWN_KEY", "DEVICE_KEY"]) assert.match(reset, new RegExp(k));
});

test("the privacy page says what is sent", () => {
  const page = fs.readFileSync(new URL("../public/privacy.html", import.meta.url), "utf8").replace(/\s+/g, " ");
  assert.match(page, /Barcodes the app cannot find<\/b>/);
  assert.match(page, /Only the number is sent/);
  assert.match(page, /at most once a day from one phone/);
  assert.match(page, /Open Food Facts/);
  assert.match(page, /a second phone made the same match/);
  assert.match(page, /never leaves the phone/);
});

test("a new number is saved when 200 already wait: it takes the oldest one's place", () => {
  const code = (i) => String(40000000000000 + i);
  let kept = { sent: {}, queue: Array.from({ length: UNKNOWN_QUEUE_MAX }, (_, i) => code(i)) }, writes = 0;
  const read = () => JSON.parse(JSON.stringify(kept)), write = (s) => { kept = JSON.parse(JSON.stringify(s)); writes += 1; };
  const after = recordUnknown(read, write, G1, T);
  assert.equal(writes, 1, "the queue is as long as before, and it is still written");
  assert.equal(kept.queue.length, UNKNOWN_QUEUE_MAX);
  assert.equal(kept.queue.at(-1), G1, "the new number waits"); assert.ok(!kept.queue.includes(code(0)), "the oldest went"); assert.equal(kept.queue[0], code(1));
  assert.deepEqual(after, kept);
  recordUnknown(read, write, G1, T + 1000);
  assert.equal(writes, 1, "already waiting: nothing to write");
  // nothing stored yet, a number that is no barcode, one sent today, and yesterday's record of what was sent
  kept = {}; writes = 0;
  recordUnknown(read, write, "123", T); assert.equal(writes, 1); assert.deepEqual(kept, { sent: {}, queue: [] });
  recordUnknown(read, write, G1, T); assert.deepEqual(kept.queue, [G1]);
  kept = markSent(kept, [G1], T); writes = 0;
  recordUnknown(read, write, G1, T + 1000); assert.equal(writes, 0, "sent today: not queued again");
  recordUnknown(read, write, G1, T + DAY); assert.equal(writes, 1); assert.deepEqual(kept, { sent: {}, queue: [G1] });
});

test("app.js keeps the queue through recordUnknown, not by comparing lengths", () => {
  const app = fs.readFileSync(new URL("../public/js/app.js", import.meta.url), "utf8");
  assert.match(app, /recordUnknown\(\(\) => readJson\(UNKNOWN_KEY, \{\}\), \(state\) => writeJson\(UNKNOWN_KEY, state\), res\.gtin\)/);
  assert.doesNotMatch(app, /queue\.length !== before\.queue\.length/);
});
