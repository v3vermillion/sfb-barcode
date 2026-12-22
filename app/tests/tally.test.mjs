// The donation tally's arithmetic (public/js/tally.js): typed quantities, which adds share a line, Undo, totals, the
// shared text, and tallies saved by earlier versions.
import { test } from "node:test";
import assert from "node:assert/strict";
import { QTY_MAX, QTY_ASK_ABOVE, cleanQtyText, parseQty, stepQty, qtyText, qtyLabel, asksFirst, crossesLimit, lineKey, addLine, undoAdd, setLineQty, tallyCount, tallyTotal, loadTally, tallyText } from "../public/js/tally.js";

const money = (c) => `$${(c / 100).toFixed(2)}`;
let n = 0;
/** A line as app.js builds it for an exact item. */
const line = (over = {}) => {
  const base = { id: `l${++n}`, title: "Great Value Green Beans, 14.5 oz", unitCents: 124, qty: 1, unit: "each", kind: "exact", at: 1000 + n, key: "g:00078742370910", ident: "i:10001412", ...over };
  return { ...base, cents: Math.round(base.unitCents * base.qty) };
};

test("the limit the app asks above is 25, as the Donation Inventory's", () => {
  assert.equal(QTY_ASK_ABOVE, 25);
  assert.equal(asksFirst(25), false);
  assert.equal(asksFirst(26), true);
  assert.equal(asksFirst(61), true);
  assert.equal(asksFirst(25.25), true);
});

test("a tally line asks when a change crosses the limit, not for every change above it", () => {
  assert.equal(crossesLimit(2, 30), true);
  assert.equal(crossesLimit(25, 26), true);
  assert.equal(crossesLimit(24, 25), false);
  assert.equal(crossesLimit(30, 45), false);
  assert.equal(crossesLimit(30, 2), false);
});

test("a typed count: digits only, three at most", () => {
  assert.equal(cleanQtyText("61", "each"), "61");
  assert.equal(cleanQtyText("6a1 ", "each"), "61");
  assert.equal(cleanQtyText("-5", "each"), "5");
  assert.equal(cleanQtyText("2.5", "each"), "25");
  assert.equal(cleanQtyText("036000291452", "each"), "036");
  assert.equal(cleanQtyText("", "each"), "");
  assert.equal(cleanQtyText(null, "each"), "");
});

test("a typed weight: digits, one decimal point (or a comma), two decimals", () => {
  assert.equal(cleanQtyText("2.75", "lb"), "2.75");
  assert.equal(cleanQtyText("2,5", "lb"), "2.5");
  assert.equal(cleanQtyText("1.2.3", "lb"), "1.23");
  assert.equal(cleanQtyText("12.3456", "lb"), "12.34");
  assert.equal(cleanQtyText("1234.5", "lb"), "123.5");
  assert.equal(cleanQtyText("2.", "lb"), "2.");
  assert.equal(cleanQtyText("lb", "lb"), "");
});

test("empty, zero, letters and huge numbers typed as a quantity", () => {
  assert.equal(parseQty("61", "each"), 61);
  assert.equal(parseQty("007", "each"), 7);
  assert.equal(parseQty("", "each"), null, "empty: no number yet");
  assert.equal(parseQty("abc", "each"), null, "letters: no number");
  assert.equal(parseQty("0", "each"), 1, "zero becomes the least that can be added");
  assert.equal(parseQty("999", "each"), QTY_MAX);
  assert.equal(parseQty("100000", "each"), 100, "a fourth digit never gets in");
  assert.equal(parseQty("2.75", "lb"), 2.75);
  assert.equal(parseQty(".5", "lb"), 0.5);
  assert.equal(parseQty(".", "lb"), null);
  assert.equal(parseQty("0", "lb"), 0.25);
  assert.equal(parseQty("0.1", "lb"), 0.25);
  assert.equal(parseQty("999.99", "lb"), QTY_MAX);
});

test("− and + keep their steps and stay in range", () => {
  assert.equal(stepQty(1, 1, "each"), 2);
  assert.equal(stepQty(1, -1, "each"), 1);
  assert.equal(stepQty(QTY_MAX, 1, "each"), QTY_MAX);
  assert.equal(stepQty(1, 1, "lb"), 1.25);
  assert.equal(stepQty(0.25, -1, "lb"), 0.25);
  assert.equal(stepQty(0.3, 1, "lb"), 0.55);
  assert.equal(qtyText(2.5, "lb"), "2.5");
  assert.equal(qtyText(61, "each"), "61");
  assert.equal(qtyLabel(1, "each"), "1 item");
  assert.equal(qtyLabel(61, "each"), "61 items");
  assert.equal(qtyLabel(2.75, "lb"), "2.75 lb");
});

test("the same item at the same price, added again, joins its line", () => {
  const first = line({ qty: 2 });
  let r = addLine([], first);
  assert.equal(r.merged, false);
  r = addLine(r.tally, line({ qty: 3 }));
  assert.equal(r.merged, true);
  assert.equal(r.added, 3);
  assert.equal(r.tally.length, 1);
  assert.deepEqual([r.tally[0].id, r.tally[0].qty, r.tally[0].cents], [first.id, 5, 620]);
  assert.equal(tallyCount(r.tally), 5);
  assert.equal(tallyTotal(r.tally), 620);
});

test("found by name or scanned, it is the same line: the item number decides, not the barcode's spelling", () => {
  const scanned = line({ key: "g:00078742370910" }), searched = line({ key: "g:78742370910" });
  assert.equal(lineKey(scanned), lineKey(searched));
  assert.equal(addLine([scanned], searched).tally.length, 1);
});

test("a different price, pack choice, price source, label, unit or item makes a second line", () => {
  const base = line();
  const others = {
    "a different unit price": line({ unitCents: 128 }),
    "one of the pack": line({ pack: "one", unitCents: 21, title: "Great Value Green Beans, 14.5 oz (1 of 6)" }),
    "one of the pack at the same cents": line({ pack: "one" }),
    "the listing's pack": line({ pack: "listing" }),
    "a live price at the same cents": line({ src: "live" }),
    "closest match, same listing": line({ kind: "closest" }),
    "by weight": line({ unit: "lb" }),
    "another item": line({ ident: "i:10001961", key: "g:00012345678905" }),
    "a sample line": line({ sample: true }),
  };
  for (const [what, other] of Object.entries(others)) {
    assert.notEqual(lineKey(other), lineKey(base), what);
    const r = addLine([base], other);
    assert.equal(r.merged, false, what);
    assert.equal(r.tally.length, 2, what);
  }
});

test("results without a Walmart item (equivalent, produce code, store label, live price) join by their own key", () => {
  const plu = (over) => line({ ident: "p:4011", key: "p:4011", kind: "plu", unit: "lb", unitCents: 58, title: "Bananas", ...over });
  const r = addLine([plu({ qty: 1.5 })], plu({ qty: 1.25 }));
  assert.equal(r.merged, true);
  assert.deepEqual([r.tally[0].qty, r.tally[0].cents], [2.75, 160]);
  assert.equal(tallyCount(r.tally), 1, "a weighed line counts as one item");
  assert.equal(addLine([plu()], plu({ ident: "p:94011", key: "p:94011", title: "Organic Bananas" })).tally.length, 2);
});

test("a line saved before this change never joins a new one by accident, and two old lines stay as they were", () => {
  const old = { id: "t1", title: "Great Value Green Beans, 14.5 oz", unitCents: 124, qty: 1, unit: "each", kind: "exact", cents: 124, at: 1, key: "g:00078742370910" };
  assert.notEqual(lineKey(old), lineKey(line()));
  const r = addLine([old, { ...old, id: "t2" }], line());
  assert.equal(r.merged, false);
  assert.equal(r.tally.length, 3);
  // the second add of the new kind joins the new line
  assert.equal(addLine(r.tally, line()).tally.length, 3);
});

test("a sum past the most a line holds starts a new line instead of dropping items", () => {
  const r = addLine([line({ qty: 990 })], line({ qty: 20 }));
  assert.equal(r.merged, false);
  assert.deepEqual(r.tally.map((t) => t.qty), [990, 20]);
});

test("Undo after an add: a new line goes, a joined line gets its earlier quantity back", () => {
  const a = addLine([], line({ qty: 2 }));
  assert.deepEqual(undoAdd(a.tally, { id: a.line.id, merged: a.merged, added: a.added }), []);
  const b = addLine(a.tally, line({ qty: 30 }));
  const back = undoAdd(b.tally, { id: b.line.id, merged: b.merged, added: b.added });
  assert.deepEqual(back.map((t) => [t.qty, t.cents]), [[2, 248]]);
  // a change made between the add and its Undo is kept: only what was added is taken off
  const changed = setLineQty(b.tally, b.line.id, 40);
  assert.equal(undoAdd(changed, { id: b.line.id, merged: true, added: 30 })[0].qty, 10);
  // never below the least a line holds
  assert.equal(undoAdd(setLineQty(b.tally, b.line.id, 5), { id: b.line.id, merged: true, added: 30 })[0].qty, 1);
});

test("changing a line's quantity changes its total and the tally's", () => {
  const t = [line({ qty: 2 }), line({ ident: "i:2", unitCents: 300 })];
  const next = setLineQty(t, t[0].id, 61);
  assert.deepEqual(next.map((x) => [x.qty, x.cents]), [[61, 7564], [1, 300]]);
  assert.equal(tallyTotal(next), 7864);
  assert.equal(tallyCount(next), 62);
  assert.deepEqual(t.map((x) => x.qty), [2, 1], "the tally passed in is not changed");
});

test("the shared text lists every line with its quantity, in the order added, and the total with the item count", () => {
  const t = [line({ qty: 61 }), { ...line({ ident: "p:4011", kind: "plu", unit: "lb", unitCents: 58, qty: 2.75, title: "Bananas" }) }];
  const text = tallyText(t, { money, heading: "Strongsville Emergency Food Bank · Donation value · 12/22/2026", footer: ["Price list updated December 22, 2026", "1 John 4:19"] });
  assert.equal(text, [
    "Strongsville Emergency Food Bank · Donation value · 12/22/2026",
    "61× Great Value Green Beans, 14.5 oz — $75.64",
    "2.75 lb Bananas — $1.60",
    "Total: $77.24 (62 items)",
    "Price list updated December 22, 2026",
    "1 John 4:19",
  ].join("\n"));
});

test("a tally saved by an earlier version loads as it is; broken entries are dropped, not the tally", () => {
  const saved = [
    { id: "1766000000000-abc12", title: "Item 1", unitCents: 123456, qty: 1, unit: "each", kind: "exact", cents: 123456, at: 1, key: "g:1" },
    { id: "1766000000001-def34", title: "Bananas", unitCents: 58, qty: 1.5, unit: "lb", kind: "plu", cents: 87, at: 2, key: "p:4011", sample: true },
  ];
  assert.deepEqual(loadTally(saved), saved);
  assert.deepEqual(loadTally(null), []);
  assert.deepEqual(loadTally("[]"), []);
  assert.deepEqual(loadTally({ 0: saved[0] }), []);
  const rough = loadTally([null, 7, { title: "No price" }, { title: "Total only", qty: 2, cents: 250 }, { unitCents: 99 }]);
  assert.deepEqual(rough.map((t) => [t.id, t.title, t.qty, t.unitCents, t.cents, t.unit, t.kind]), [["line-3", "Total only", 2, 125, 250, "each", "exact"], ["line-4", "Item", 1, 99, 99, "each", "exact"]]);
});
