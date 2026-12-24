// A typed number that is not a whole barcode: the whole barcodes one slip away (barcode.js nearCodes) and the items of
// the price list among them (resolve.js nearMatches). docs/DECISIONS.md 2026-12-24.
import { test } from "node:test";
import assert from "node:assert/strict";
import { nearCodes, isWholeBarcode, digitGroups, hasValidCheckDigit, upcECheckOk } from "../public/js/barcode.js";
import { nearMatches, notesFor, kindLabel, NEAR_MAX } from "../public/js/resolve.js";

const CORN = "078742054261";           // Great Value corn, a real 12-digit barcode
const SODA = "04252614";               // the classic 8-digit UPC-E example
const how = (raw) => nearCodes(raw).map((c) => `${c.how}:${c.digits}`);
const has = (raw, digits) => nearCodes(raw).find((c) => c.digits === digits);

test("a whole barcode is 8, 12, 13 or 14 digits with a good check digit, and has no neighbours", () => {
  for (const ok of [CORN, SODA, "96385074", "5000112637922", "00078742054261"]) { assert.equal(isWholeBarcode(ok), true, ok); assert.deepEqual(nearCodes(ok), [], ok); }
  for (const bad of ["078742054262", "04252615", "0787420542", "07874205426", "", "abc", "078742054261x"]) assert.equal(isWholeBarcode(bad), false, bad);
  // a whole barcode the list does not have is not a typing slip: nothing is offered for it
  assert.deepEqual(nearCodes("012345678905"), []);
});

test("every candidate is a whole barcode, none is the number typed, none comes twice", () => {
  for (const raw of ["0787420542", "07874205426", "78742054261", "078742054262", "078724054261", "0787420542611", "425261", "0425261", "4252614", "042526144", "5000112637923", "00078742054262"]) {
    const c = nearCodes(raw);
    assert.ok(c.length > 0, raw);
    assert.ok(c.every((x) => isWholeBarcode(x.digits)), raw);
    assert.ok(c.every((x) => x.digits !== raw), raw);
    assert.equal(new Set(c.map((x) => x.digits)).size, c.length, raw);
    assert.ok(c.every((x) => x.at.every((i) => i >= 0 && i < x.digits.length)), raw);
  }
});

test("ten digits: the two small digits at the ends were left out", () => {
  const c = nearCodes(CORN.slice(1, 11));
  assert.equal(c.length, 10);                                   // one for each first digit; the last is worked out
  assert.ok(c.every((x) => x.how === "ends" && x.digits.slice(1, 11) === CORN.slice(1, 11)));
  assert.deepEqual(has(CORN.slice(1, 11), CORN).at, [0, 11]);   // the digits to compare with the package
});

test("six digits: the same for the 8-digit barcode of a small package", () => {
  const c = nearCodes(SODA.slice(1, 7));
  assert.deepEqual(c.map((x) => x.how), ["ends", "ends"]);
  assert.equal(c[0].digits, SODA); assert.deepEqual(c[0].at, [0, 7]);
  assert.ok(upcECheckOk(c[1].digits) && c[1].digits[0] === "1");
});

test("eleven digits: the last digit left out comes first, then the first digit left out; nothing from the middle", () => {
  assert.equal(how(CORN.slice(0, 11))[0], `last:${CORN}`);
  const first = nearCodes(CORN.slice(1));
  assert.deepEqual(has(CORN.slice(1), CORN), { digits: CORN, how: "first", at: [0] });
  assert.equal(first.filter((x) => x.how === "first").length, 1);      // exactly one first digit fits the check digit
  assert.equal(first.length, 2);
  // a digit left out of the middle is not offered: it lands on a neighbouring product too often (measured)
  const middle = CORN.slice(0, 7) + CORN.slice(8);
  assert.equal(has(middle, CORN), undefined);
  assert.equal(nearCodes(middle).length, 2);
});

test("seven digits: the check digit or the first digit of an 8-digit barcode left out", () => {
  assert.deepEqual(has(SODA.slice(0, 7), SODA), { digits: SODA, how: "last", at: [7] });
  assert.deepEqual(has(SODA.slice(1), SODA), { digits: SODA, how: "first", at: [0] });
  assert.deepEqual(has("9638507", "96385074"), { digits: "96385074", how: "last", at: [7] });   // an EAN-8
});

test("twelve digits that fail the check digit: one digit wrong, or two neighbours swapped", () => {
  const wrong = "078742054262";                                  // the last digit mistyped
  const c = nearCodes(wrong);
  assert.deepEqual(has(wrong, CORN), { digits: CORN, how: "wrong", at: [11] });
  assert.equal(c.filter((x) => x.how === "wrong").length, 12);  // exactly one digit fits at each of the 12 places
  assert.deepEqual(has("078742054361", CORN), { digits: CORN, how: "wrong", at: [9] });
  assert.deepEqual(has("078724054261", CORN), { digits: CORN, how: "swapped", at: [4, 5] });
  // two neighbours that differ by five pass the check digit when swapped (the one slip it cannot see): a whole barcode
  assert.equal(isWholeBarcode("078742504261"), true);
  assert.deepEqual(nearCodes("078742504261"), []);
  // a slip in the five digits that number the product comes after a slip anywhere else
  const order = c.filter((x) => x.how === "wrong").map((x) => x.at[0]);
  assert.deepEqual(order, [0, 1, 2, 3, 4, 5, 11, 6, 7, 8, 9, 10]);
  const both = nearCodes("078724054261");                       // one wrong digit is the commoner slip: it comes before a swap
  assert.ok(both.some((x) => x.how === "swapped") && both.findIndex((x) => x.how === "swapped") > both.findLastIndex((x) => x.how === "wrong"));
});

test("eight digits that fail the check digit offer nothing: a slip there is not told from a longer number being typed", () => {
  assert.equal(isWholeBarcode("04252615"), false);
  assert.deepEqual(nearCodes("04252615"), []);
});

test("one digit too many: nine digits for an 8-digit barcode, thirteen for a 12-digit one", () => {
  assert.deepEqual(has("042526614", SODA), { digits: SODA, how: "extra", at: [] });
  const doubled = "0787442054261";                               // the 4 pressed twice
  assert.equal(hasValidCheckDigit(doubled), false);
  const c = nearCodes(doubled);
  assert.equal(c[0].how, "extra"); assert.equal(c[0].digits, CORN);          // before "one digit wrong"
  assert.equal(c.filter((x) => x.digits === CORN).length, 1);    // either of the two 4s gone: one candidate
});

test("too short, too long, and nothing typed offer nothing", () => {
  for (const raw of ["", "0", "07874", "123456789012345", "0787420542610000"]) assert.deepEqual(nearCodes(raw), [], raw);
});

test("a barcode is grouped as it is printed, each digit with its place", () => {
  const txt = (d) => digitGroups(d).map((g) => g.map((x) => x.ch).join("")).join(" ");
  assert.equal(txt(CORN), "0 78742 05426 1");
  assert.equal(txt(SODA), "0 425261 4");
  assert.equal(txt("5000112637922"), "5 000112 637922");
  assert.equal(txt("00078742054261"), "00078742054261");
  assert.deepEqual(digitGroups(CORN).flat().map((x) => x.i), [...Array(12).keys()]);
});

// ---- the price list ------------------------------------------------------------------------------------------
const item = (id, upc, name, priceCents = 100) => ({ rank: id, id, upc, brand: "Great Value", name, priceCents, size: 15, unit: "oz", pack: 1, basis: "each", primary: true });
const mkDb = (rows) => ({
  calls: [],
  async lookupUpc(key) { this.calls.push(key); const hit = rows.filter((r) => Number(r.upc) === key); return { items: hit, equivalent: null }; },
});
const corn = item(1, "00078742054261", "Great Value Golden Sweet Whole Kernel Corn, 15.25 oz Can", 87);

test("the ten large digits find the item, and say which digits to compare", async () => {
  const db = mkDb([corn]);
  const near = await nearMatches(db, "7874205426");
  assert.equal(near.length, 1);
  assert.equal(near[0].item.id, 1); assert.equal(near[0].kind, "exact"); assert.equal(near[0].priceCents, 87);
  assert.deepEqual(near[0].near, { typed: "7874205426", digits: CORN, how: "ends", at: [0, 11] });
  assert.equal(near[0].gtin, "00078742054261");
  assert.equal(db.calls.length, 10);                             // one lookup for each candidate, no search
});

test("spaces and dashes in the number are ignored", async () => {
  const near = await nearMatches(mkDb([corn]), "78742-05426");
  assert.equal(near[0]?.near.typed, "7874205426");
});

test("a number with one wrong digit finds the item; a neighbouring product is offered after it, three at most", async () => {
  // products numbered one after the other by the same manufacturer: each is one digit away from the number typed
  const siblings = nearCodes("078742054262").filter((c) => c.how === "wrong" && c.at[0] >= 6 && c.at[0] <= 10).map((c, i) => item(10 + i, c.digits.padStart(14, "0"), `Great Value neighbour ${i}`));
  assert.equal(siblings.length, 5);
  const near = await nearMatches(mkDb([...siblings, corn]), "078742054262");
  assert.equal(near.length, NEAR_MAX);
  assert.equal(near[0].item.id, 1);                              // the slip outside the product number comes first
  assert.deepEqual(near[0].near.at, [11]);
});

test("a number that is whole, or nowhere near an item, offers nothing and asks the list nothing it need not", async () => {
  const db = mkDb([corn]);
  assert.deepEqual(await nearMatches(db, CORN), []);
  assert.deepEqual(await nearMatches(db, "012345678905"), []);   // a whole barcode the list does not have
  assert.deepEqual(await nearMatches(db, "12345"), []);
  assert.equal(db.calls.length, 0);
  assert.deepEqual(await nearMatches(db, "1234567890"), []);     // ten digits, no item at either end
});

test("an 8-digit barcode found under the 12-digit number the list keeps it by", async () => {
  const soda = item(5, "00042100005264", "Cola, 12 fl oz Can", 75);
  const near = await nearMatches(mkDb([soda]), "425261");
  assert.equal(near.length, 1);
  assert.equal(near[0].near.digits, SODA);                       // shown as printed on the can, not as the list keeps it
  assert.equal(near[0].item.id, 5);
});

test("the 8-digit barcode the crawler keyed as 8 zero-padded digits is found too", async () => {
  const soda8 = item(6, "00000004252614", "Cola, 12 fl oz Can", 75);
  const db = mkDb([soda8]);
  const near = await nearMatches(db, "0425261");                 // the check digit left out
  assert.equal(near.length, 1); assert.equal(near[0].item.id, 6);
  assert.equal(near[0].gtin, "00000004252614");
  assert.ok(db.calls.includes(42100005264) && db.calls.includes(4252614));   // the 12-digit form first, then the 8 digits as keyed
});

test("an item that two candidates reach is offered once", async () => {
  // the 7 pressed twice: the barcode is one digit too many away as 12 digits, and one wrong digit away as 13 with a 0 in front
  const typed = "0778742054261";
  const reach = nearCodes(typed).filter((c) => c.digits === CORN || c.digits === "0" + CORN).map((c) => c.how);
  assert.deepEqual(reach, ["extra", "wrong"]);
  const near = await nearMatches(mkDb([corn]), typed);
  assert.equal(near.length, 1);
  assert.equal(near[0].item.id, 1); assert.equal(near[0].near.how, "extra"); assert.equal(near[0].near.digits, CORN);
});

test("an item opened from a suggestion is labelled a possible match, not an exact item", async () => {
  const [res] = await nearMatches(mkDb([corn]), "7874205426");
  assert.equal(kindLabel(res), "Possible match");
  assert.equal(kindLabel({ ...res, near: undefined }), "Exact item");
});

test("the list still opening offers nothing", async () => {
  const db = { async lookupUpc() { return { notReady: true }; } };
  assert.deepEqual(await nearMatches(db, "7874205426"), []);
});

test("an item opened from a suggestion says so, and asks for the barcode and name to be compared", async () => {
  const [res] = await nearMatches(mkDb([corn]), "7874205426");
  const notes = notesFor(res, {});
  const note = notes.find((n) => /suggested for the number entered/.test(n.text));
  assert.equal(note.tone, "warn");
  assert.equal(note.text, "This item was suggested for the number entered (7874205426). Confirm that the barcode 0 78742 05426 1 and the name match the package before adding.");
  // the same item opened by its whole barcode carries no such note
  assert.equal(notesFor({ ...res, near: undefined }, {}).some((n) => /suggested/.test(n.text)), false);
});
