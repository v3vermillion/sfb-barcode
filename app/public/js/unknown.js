// unknown.js — barcodes this phone found nowhere, and what the food bank's service found out about them.
//
// A barcode that is not in the price list, has no match on this phone or from the shared list, and that the live check
// did not find is sent to the pipeline Worker (POST /v1/unknown), the number only: no search text, no name, no tally,
// nothing about the phone. Offline it waits here and goes when the phone is online. A number is sent at most once a
// day from one phone. Once a day the pipeline looks the waiting numbers up (Walmart by barcode, USDA, Open Food Facts)
// and what it finds comes back to every phone in the shared list (GET /v1/learned). docs/DECISIONS.md 2026-12-22.
//
// No DOM and no storage here (the state is a plain object; the caller hands in how it is read and written), so
// everything runs in Node for the tests.
import { liveCheckable } from "./resolve.js";

export const UNKNOWN_BATCH = 20;        // numbers in one request (the Worker takes 20)
export const UNKNOWN_QUEUE_MAX = 200;   // numbers waiting on the phone; the oldest go
const SENT_MAX = 1000;

export const dayOf = (ms) => new Date(ms).toISOString().slice(0, 10);
const isGtin = (g) => typeof g === "string" && /^\d{14}$/.test(g);

/** Whether a resolution is a product barcode nothing here knows: not a produce code, not a store's price label, not a
 *  number whose check digit fails (a mistyped digit is not a product), and one the Worker accepts. */
export function reportable(res) {
  return !!res && res.kind === "unknown" && isGtin(res.gtin) && res.codeType !== "PLU" && res.codeType !== "store-label"
    && !res.badDigits && !res.noPrice && res.checkOk !== false && liveCheckable(res.gtin);
}

/** The stored state, made safe: { sent: {gtin: "YYYY-MM-DD"}, queue: [gtin] }. */
export function cleanState(s) {
  const sent = {};
  for (const [g, d] of Object.entries(s && typeof s.sent === "object" && s.sent ? s.sent : {})) if (isGtin(g) && /^\d{4}-\d\d-\d\d$/.test(String(d))) sent[g] = d;
  const queue = [...new Set((Array.isArray(s?.queue) ? s.queue : []).filter(isGtin))].slice(-UNKNOWN_QUEUE_MAX);
  return { sent, queue };
}

/** A barcode found nowhere joins the queue, unless it was sent today or already waits. Yesterday's record of what was
 *  sent is dropped here, so the list never grows past a day's scans. */
export function noteUnknown(state, gtin, now = Date.now()) {
  const s = cleanState(state), today = dayOf(now);
  for (const g of Object.keys(s.sent)) if (s.sent[g] !== today) delete s.sent[g];
  if (!isGtin(gtin) || s.sent[gtin] === today || s.queue.includes(gtin)) return s;
  s.queue = [...s.queue, gtin].slice(-UNKNOWN_QUEUE_MAX);
  return s;
}

/** Note a barcode found nowhere in the kept state: `read()` gives what is stored, `write(state)` stores it. It is
 *  written whenever anything changed, the full queue included: at UNKNOWN_QUEUE_MAX waiting numbers the new one takes
 *  the oldest one's place, so the queue is as long as before and only its content says that it changed. Returns the
 *  state. */
export function recordUnknown(read, write, gtin, now = Date.now()) {
  const stored = read();
  const after = noteUnknown(stored, gtin, now);
  if (JSON.stringify(after) !== JSON.stringify(stored)) write(after);
  return after;
}

/** The numbers of the next request. */
export const nextBatch = (state) => cleanState(state).queue.slice(0, UNKNOWN_BATCH);

/** After a request the Worker accepted (or refused as not barcodes): those numbers leave the queue and count as sent today. */
export function markSent(state, gtins, now = Date.now()) {
  const s = cleanState(state), today = dayOf(now), gone = new Set(gtins);
  s.queue = s.queue.filter((g) => !gone.has(g));
  for (const g of gtins) if (isGtin(g)) s.sent[g] = today;
  const keys = Object.keys(s.sent);
  for (const g of keys.slice(0, Math.max(0, keys.length - SENT_MAX))) delete s.sent[g];
  return s;
}

// ---- telling two phones apart without naming either
// The Worker spreads a volunteer's match that no source can confirm only after a second, different phone made the same
// match. For that it has to tell phones apart. The phone makes a random number once (kept on the phone, removed by
// Reset app data) and never sends it: with a match it sends the first 16 hex digits of SHA-256(number + ":" + barcode).
// The tag is different for every barcode, so two of a phone's matches cannot be linked to each other, and nothing in
// it says which phone or who.
export function newDeviceId(c = globalThis.crypto) {
  const b = new Uint8Array(16);
  c.getRandomValues(b);
  return [...b].map((x) => x.toString(16).padStart(2, "0")).join("");
}
export async function deviceTag(id, gtin, c = globalThis.crypto) {
  if (!/^[0-9a-f]{32}$/.test(String(id || "")) || !isGtin(gtin) || !c?.subtle) return "";
  const h = new Uint8Array(await c.subtle.digest("SHA-256", new TextEncoder().encode(`${id}:${gtin}`)));
  return [...h.slice(0, 8)].map((x) => x.toString(16).padStart(2, "0")).join("");
}

// ---- what came back
const txt = (v, n) => String(v ?? "").replace(/\s+/g, " ").trim().slice(0, n);
/** The Worker's list (GET /v1/learned) made safe: { matches: the entries mergeLearned takes, found: {gtin: equivalent},
 *  names: {gtin: product name} }. Anything not well formed is left out. */
export function splitShared(d) {
  const out = { matches: [], found: {}, names: {} };
  for (const e of Array.isArray(d?.learned) ? d.learned : []) if (isGtin(e?.gtin)) out.matches.push(e);
  for (const e of Array.isArray(d?.found) ? d.found : []) {
    const est = Math.round(Number(e?.est));
    if (!isGtin(e?.gtin) || !(est > 0) || !txt(e.name, 120)) continue;
    out.found[e.gtin] = { src: txt(e.src, 24), brand: txt(e.brand, 60), name: txt(e.name, 120), quantity: txt(e.quantity, 40), est,
      conf: ["high", "medium", "low"].includes(e.conf) ? e.conf : "low", tier: e.tier === true,
      basis: /^\d{8,14}$/.test(String(e.basis || "")) ? String(e.basis) : null, basisId: Number(e.basis_id) || 0, at: txt(e.at, 10) };
  }
  for (const e of Array.isArray(d?.names) ? d.names : []) {
    if (!isGtin(e?.gtin) || !txt(e.name, 120)) continue;
    out.names[e.gtin] = { src: txt(e.src, 24), brand: txt(e.brand, 60), name: txt(e.name, 120), quantity: txt(e.quantity, 40) };
  }
  return out;
}
