// tally.js — the donation tally's arithmetic: quantities (typed or stepped), which adds share one line, totals, and the
// text that is shared. Pure functions, no DOM; app.js draws the tally and keeps it in localStorage ("sfb.tally").

import { fmtNum } from "./resolve.js";

/** The most one line holds: three digits to type, and far above any single donation line. */
export const QTY_MAX = 999;
/** Above this the app asks before adding (or before a tally line's quantity is raised past it): a typing slip such as
 * 61 for 6 is caught at the moment it is made. The food bank's Donation Inventory asks at the same number. */
export const QTY_ASK_ABOVE = 25;

const round2 = (n) => Math.round(n * 100) / 100;
const isLb = (unit) => unit === "lb";
export const qtyMin = (unit) => (isLb(unit) ? 0.25 : 1);
export const qtyStep = (unit) => (isLb(unit) ? 0.25 : 1);

/** What a quantity box may hold while it is typed in: digits (three at most) for a count; for a weight, up to three
 * digits, one decimal point (a comma is read as one) and two decimals. Everything else is dropped as it is typed. */
export function cleanQtyText(text, unit) {
  const s = String(text ?? "");
  if (!isLb(unit)) return s.replace(/\D/g, "").slice(0, 3);
  const [int, ...rest] = s.replace(/,/g, ".").replace(/[^\d.]/g, "").split(".");
  return int.slice(0, 3) + (rest.length ? `.${rest.join("").slice(0, 2)}` : "");
}

/** The quantity a box's text stands for, or null when it holds no number (empty, a lone point, letters). A number is
 * always brought into range: 0 becomes the least that can be added (1 item, 0.25 lb), anything above QTY_MAX becomes
 * QTY_MAX; a count is whole, a weight keeps two decimals. */
export function parseQty(text, unit) {
  const s = cleanQtyText(text, unit);
  if (!/\d/.test(s)) return null;
  const n = Number(s);
  if (!Number.isFinite(n)) return null;
  return Math.min(QTY_MAX, Math.max(qtyMin(unit), isLb(unit) ? round2(n) : Math.round(n)));
}

/** One tap on − (dir -1) or + (dir 1): a quarter pound for a weight, one for a count, kept in range. */
export function stepQty(qty, dir, unit) {
  return Math.min(QTY_MAX, Math.max(qtyMin(unit), round2(qty + Math.sign(dir) * qtyStep(unit))));
}

/** "61", "2.75": the quantity as a quantity box shows it. */
export const qtyText = (qty, unit) => (isLb(unit) ? fmtNum(qty) : String(qty));
/** "1 item", "61 items", "2.75 lb". */
export const qtyLabel = (qty, unit) => (isLb(unit) ? `${fmtNum(qty)} lb` : `${qty} ${qty === 1 ? "item" : "items"}`);
export const itemsText = (n) => `${n} ${n === 1 ? "item" : "items"}`;

/** Adding this many asks first. */
export const asksFirst = (qty) => qty > QTY_ASK_ABOVE;
/** A tally line's quantity going from at or below the limit to above it asks first; a line already above it does not
 * ask again for every further change. */
export const crossesLimit = (from, to) => from <= QTY_ASK_ABOVE && to > QTY_ASK_ABOVE;

export const lineCents = (unitCents, qty) => Math.round(unitCents * qty);

/**
 * Which adds share one tally line. Two adds are the same line when every part agrees:
 *  - sample or real: a line priced from the test fixture never joins a real one (DECISIONS 2026-10-12);
 *  - the item: the Walmart item number for an exact or closest item (`ident` "i:<id>", the same whether it was scanned
 *    or found by name), else the result's own key (the barcode of an equivalent or a live price, the produce code, the
 *    digits of a store label);
 *  - the label: "Exact item" and "Closest match" for the same listing stay apart, since each line shows its label;
 *  - the unit (each or per lb) and the unit price in cents;
 *  - the pack choice: the whole pack, one of it ("one"), or the listing's pack ("listing");
 *  - the price's source: the price list, or a live price the volunteer chose ("live").
 * A line saved before lines carried `ident` keeps its own key and title, so it never joins a new line by accident.
 */
export function lineKey(line) {
  return [
    line.sample ? "sample" : "real",
    line.ident || `old:${line.key || ""}:${line.title || ""}`,
    line.kind || "",
    isLb(line.unit) ? "lb" : "each",
    line.unitCents,
    line.pack || "whole",
    line.src || "list",
  ].join("|");
}

const withQty = (line, qty) => ({ ...line, qty, cents: lineCents(line.unitCents, qty) });

/** Add a line. When the tally already holds the same line (lineKey) the quantity is added to it, in its place;
 * otherwise, or when the sum would pass QTY_MAX, the line goes at the end. Returns the new tally, the line as it now
 * stands, whether it joined a line, and the quantity that was added (what an Undo takes back). */
export function addLine(tally, line) {
  const key = lineKey(line);
  const i = tally.findIndex((t) => lineKey(t) === key);
  if (i < 0 || round2(tally[i].qty + line.qty) > QTY_MAX) return { tally: [...tally, line], line, merged: false, added: line.qty };
  const now = { ...withQty(tally[i], round2(tally[i].qty + line.qty)), at: line.at ?? tally[i].at };
  return { tally: tally.map((t, j) => (j === i ? now : t)), line: now, merged: true, added: line.qty };
}

/** Take an add back: a new line goes; a line that was added to gets its earlier quantity back (what was added is taken
 * off, so a change made in between is kept). */
export function undoAdd(tally, { id, merged, added }) {
  if (!merged) return tally.filter((t) => t.id !== id);
  return tally.map((t) => (t.id === id ? withQty(t, Math.max(qtyMin(t.unit), round2(t.qty - added))) : t));
}

/** Set one line's quantity (the line's total follows). */
export function setLineQty(tally, id, qty) {
  return tally.map((t) => (t.id === id ? withQty(t, qty) : t));
}

/** Items in the tally: a count line counts its quantity, a weighed line counts once. */
export const tallyCount = (tally) => tally.reduce((a, t) => a + (isLb(t.unit) ? 1 : t.qty), 0);
export const tallyTotal = (tally) => tally.reduce((a, t) => a + t.cents, 0);

/** The saved tally as the app uses it. Lines saved by earlier versions load as they are (they had no `ident`, `pack`
 * or `src`); anything that is not a priced line is dropped instead of breaking the tally. */
export function loadTally(raw) {
  if (!Array.isArray(raw)) return [];
  const out = [];
  raw.forEach((t, i) => {
    if (!t || typeof t !== "object") return;
    const unit = isLb(t.unit) ? "lb" : "each";
    const qty = Number(t.qty) > 0 ? Number(t.qty) : 1;
    const saved = Number.isFinite(t.cents) ? t.cents : null;
    const unitCents = Number.isFinite(t.unitCents) ? t.unitCents : saved != null ? Math.round(saved / qty) : null;
    if (unitCents == null) return;
    out.push({ ...t, id: t.id != null && t.id !== "" ? String(t.id) : `line-${i}`, title: String(t.title ?? "Item"), unit, qty, unitCents, cents: saved ?? lineCents(unitCents, qty), kind: t.kind || "exact" });
  });
  return out;
}

/** The tally as text, for Share and the clipboard: the heading, a line per tally line in the order added, the total
 * with the item count, then the footer lines. `money` formats cents. */
export function tallyText(tally, { money, heading = "", footer = [] } = {}) {
  const lines = tally.map((t) => `${isLb(t.unit) ? `${fmtNum(t.qty)} lb` : `${t.qty}×`} ${t.title} — ${money(t.cents)}`);
  return [heading, ...lines, `Total: ${money(tallyTotal(tally))} (${itemsText(tallyCount(tally))})`, ...footer].filter((x) => x !== "").join("\n");
}
