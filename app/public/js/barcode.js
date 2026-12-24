// Barcode arithmetic shared by the app and its unit tests. Pure functions, no DOM.
//
// Covers: GS1 check digits, UPC-E expansion, any UPC/EAN -> GTIN-14 key (the crawler's gtin14()),
// store-printed variable-measure labels (UPC-A number system 2: item ref + price verifier + 4-digit price,
// per GS1 General Specifications §2.1.12.2 / §7.9.3, verified against the spec's worked examples),
// and IFPS produce PLU codes (4 digits 3000–4999; organic 9xxxx; 8xxxx are independent codes since 2015).

export const digitsOnly = (s) => String(s ?? "").replace(/\D/g, "");

/** GS1 mod-10 check digit for a body of digits (weights 3,1,3,1... from the right). */
export function checkDigit(body) {
  let total = 0;
  for (let i = 0; i < body.length; i++) {
    const d = body.charCodeAt(body.length - 1 - i) - 48;
    total += i % 2 === 0 ? d * 3 : d;
  }
  return (10 - (total % 10)) % 10;
}

export function hasValidCheckDigit(digits) {
  if (digits.length < 8) return false;
  return checkDigit(digits.slice(0, -1)) === Number(digits.at(-1));
}

/**
 * Expand a UPC-E (8 digits incl. number system + check, or the 6 middle digits) to UPC-A (12 digits).
 * The returned UPC-A always carries the correct check digit; use upcECheckOk() to know whether the
 * 8-digit code's own check digit agreed with it.
 */
export function upcEToUpcA(code) {
  let d = digitsOnly(code);
  if (d.length === 6) d = "0" + d + "0";
  if (d.length === 7) d = d + "0";
  if (d.length !== 8 || (d[0] !== "0" && d[0] !== "1")) return null;
  const ns = d[0], x = d.slice(1, 7);
  const last = x[5];
  let mfr, prod;
  if (last === "0" || last === "1" || last === "2") { mfr = x.slice(0, 2) + last + "00"; prod = "00" + x.slice(2, 5); }
  else if (last === "3") { mfr = x.slice(0, 3) + "00"; prod = "000" + x.slice(3, 5); }
  else if (last === "4") { mfr = x.slice(0, 4) + "0"; prod = "0000" + x[4]; }
  else { mfr = x.slice(0, 5); prod = "0000" + last; }
  const body = ns + mfr + prod;
  return body + checkDigit(body);
}

/** True when an 8-digit UPC-E's check digit matches the check digit of its UPC-A expansion. */
export function upcECheckOk(code) {
  const d = digitsOnly(code);
  const a = d.length === 8 ? upcEToUpcA(d) : null;
  return !!a && a.at(-1) === d.at(-1);
}

/**
 * Normalize a scanned/typed code to the database key.
 * 8-digit codes are ambiguous between UPC-E (number system 0/1) and EAN-8: the scanner's reported format
 * decides; a typed code is read as whichever interpretation has a valid check digit (UPC-E first), and the
 * other interpretation's key is returned as `altKey` so a lookup can try both.
 * An 11-digit code is a UPC-A typed without its check digit (typed input only, never a scan).
 * @returns {{ gtin14: string, key: number, altKey?: number, type: string, checkOk: boolean, digits: string } | null}
 */
export function toGtin14(raw, format, { scanned = false } = {}) {
  let d = digitsOnly(raw);
  if (!d) return null;
  const fmt = String(format || "").toUpperCase().replace(/[^A-Z0-9]/g, "");
  let type = "GTIN", checkOk, altKey;
  if (d.length === 8) {
    const upceOk = (d[0] === "0" || d[0] === "1") && upcECheckOk(d);
    const ean8Ok = hasValidCheckDigit(d);
    const asUpcE = fmt === "UPCE" || (fmt !== "EAN8" && (upceOk || (!ean8Ok && (d[0] === "0" || d[0] === "1"))));
    if (asUpcE) {
      const a = upcEToUpcA(d);
      if (!a) return null;
      checkOk = upceOk; altKey = Number(d.padStart(14, "0")); type = "UPC-E"; d = a;
    } else { checkOk = ean8Ok; type = "EAN-8"; }
  } else if (d.length === 12) { type = "UPC-A"; checkOk = hasValidCheckDigit(d); }
  else if (d.length === 13) { type = d.startsWith("0") ? "UPC-A" : "EAN-13"; checkOk = hasValidCheckDigit(d); }
  else if (d.length === 14) { type = "GTIN-14"; checkOk = hasValidCheckDigit(d); }
  else if (d.length === 11 && !scanned) { d = d + checkDigit(d); type = "UPC-A"; checkOk = null; }   // typed without its check digit: unverifiable
  else return null;                                                                            // 9/10 digits etc. are not product codes
  const gtin14 = d.padStart(14, "0");
  return { gtin14, key: Number(gtin14), altKey, type, checkOk, digits: d };
}

// ---- GS1 price verifier (variable measure, number system 2) ---------------------------------
const W2M = [0, 2, 4, 6, 8, 9, 1, 3, 5, 7];   // "2-" weighting
const W3 = [0, 3, 6, 9, 2, 5, 8, 1, 4, 7];    // "3" weighting
const W5P = [0, 5, 1, 6, 2, 7, 3, 8, 4, 9];   // "5+" weighting
const W5M = [0, 5, 9, 4, 8, 3, 7, 2, 6, 1];   // "5-" weighting
const inverse = (t) => { const inv = new Array(10); t.forEach((v, i) => (inv[v] = i)); return inv; };
const INV5P = inverse(W5P), INV5M = inverse(W5M);

/** Price verifier digit for a 4-digit price field (GS1 GenSpecs 7.9.3.1; example 2875 -> 9). */
export function priceVerifier4(p) {
  const [a, b, c, d] = String(p).padStart(4, "0").split("").map(Number);
  const sum = W2M[a] + W2M[b] + W3[c] + W5M[d];
  return INV5P[(sum * 3) % 10];
}

/** Price verifier digit for a 5-digit price field (GS1 GenSpecs 7.9.3.2; example 14685 -> 6). */
export function priceVerifier5(p) {
  const [a, b, c, d, e] = String(p).padStart(5, "0").split("").map(Number);
  const sum = W5P[a] + W2M[b] + W5M[c] + W5P[d] + W2M[e];
  return INV5M[(10 - (sum % 10)) % 10];
}

/**
 * Decode a store-printed price barcode (meat, deli, bakery scale labels).
 * Accepts UPC-A "2IIIIIVPPPPC", its EAN-13 form "02IIIIIVPPPPC", or the 11 digits typed without the check
 * digit. Other 20–29 prefixes (non-US layouts) are decoded as a 5-digit price without a verifier.
 * A price is only read when the digits can be trusted: the price verifier digit protects the 4-digit price (one
 * mistyped price digit always breaks it), the GS1 check digit the whole code. When the verifier does not match,
 * the code is read as a plain 5-digit price only if its check digit is good, and then `needsConfirm` asks the
 * volunteer to compare it with the printed price; otherwise priceCents is null ("check the digits"), so a typo
 * can never turn $5.99 into $206.99. An 11-digit code typed without its check digit is never completed: only the
 * verifier can vouch for it.
 * @returns {null | { itemRef: string, priceCents: number|null, verified: boolean, checkOk: boolean|null, needsConfirm: boolean, layout: string, digits: string }}
 */
export function decodeStoreLabel(raw) {
  let d = digitsOnly(raw);
  if (d.length === 13 && d[0] === "0") d = d.slice(1);
  if ((d.length === 12 || d.length === 11) && d[0] === "2") {
    const checkOk = d.length === 12 ? hasValidCheckDigit(d) : null;       // 11 digits: no check digit to test
    const itemRef = d.slice(1, 6), v = Number(d[6]), price4 = d.slice(7, 11);
    if (priceVerifier4(price4) === v) {
      return { itemRef, priceCents: Number(price4), verified: checkOk !== false, checkOk, needsConfirm: false, layout: "GS1 US · 4-digit price + verifier", digits: d };
    }
    if (checkOk) {
      // some scales print a plain 5-digit price (no verifier digit): readable, but only the label can confirm it
      return { itemRef, priceCents: Number(d.slice(6, 11)), verified: false, checkOk, needsConfirm: true, layout: "5-digit price, no verifier", digits: d };
    }
    return { itemRef, priceCents: null, verified: false, checkOk, needsConfirm: false, layout: "unreadable: a digit is wrong", digits: d };
  }
  if (d.length === 13 && d[0] === "2") {
    // GS1 recommended 20–29 layouts vary by country; use the common "5-digit item · 5-digit value" reading
    const checkOk = hasValidCheckDigit(d);
    return { itemRef: d.slice(2, 7), priceCents: checkOk ? Number(d.slice(7, 12)) : null, verified: false, checkOk, needsConfirm: checkOk, layout: "RCN-13 · 5-digit value, no verifier", digits: d };
  }
  return null;
}

/** IFPS produce PLU: 4 digits 3000–4999; 9xxxx = organic form of the 4-digit code; 8xxxx = its own code. */
export function parsePlu(raw) {
  const d = digitsOnly(raw);
  if (d.length === 4) {
    const n = Number(d);
    if (n >= 3000 && n <= 4999) return { plu: n, organic: false, prefix: null };
  }
  if (d.length === 5 && d[0] === "9") {
    const n = Number(d.slice(1));
    if (n >= 3000 && n <= 4999) return { plu: n, organic: true, prefix: "9" };
  }
  if (d.length === 5 && d[0] === "8") {
    const n = Number(d.slice(1));
    if (n >= 3000 && n <= 4999) return { plu: Number(d), organic: false, prefix: "8" };
  }
  return null;
}

/** Classify any string the user typed or scanned. */
export function classifyCode(raw, format, { scanned = false } = {}) {
  const d = digitsOnly(raw);
  const typed = String(raw ?? "").trim();
  if (!d || d.length !== typed.replace(/[\s-]/g, "").length) return { kind: "text" };   // letters present -> search
  const plu = parsePlu(d);
  if (plu) return { kind: "plu", ...plu, digits: d };
  const label = decodeStoreLabel(d);
  if (label) return { kind: "store-label", ...label };
  const g = toGtin14(d, format, { scanned });
  if (g) return { kind: "gtin", ...g };
  return { kind: "text" };
}

/** A whole product barcode whose check digit is right: 8 digits (UPC-E or EAN-8), 12, 13 or 14. */
export function isWholeBarcode(digits) {
  const d = String(digits ?? "");
  if (!/^\d+$/.test(d)) return false;
  if (d.length === 8) return ((d[0] === "0" || d[0] === "1") && upcECheckOk(d)) || hasValidCheckDigit(d);
  return (d.length === 12 || d.length === 13 || d.length === 14) && hasValidCheckDigit(d);
}

/**
 * The whole barcodes a typed number is one slip away from, most likely first. A barcode's last digit is worked out from
 * the others, so a number that is not a whole barcode narrows to a few that are; the caller keeps the ones the price
 * list has and offers them, never opens one by itself.
 *   ends     6 or 10 digits: the large digits between the two small ones printed outside the bars (UPC-E, UPC-A)
 *   last     7 or 11 digits: the last digit, the check digit, left out
 *   first    7 or 11 digits: the first digit left out
 *   wrong    12, 13 or 14 digits that fail their check digit: one digit mistyped
 *   swapped  the same: two neighbouring digits in the wrong order
 *   extra    9 or 13 digits: one digit that is not on the package (a key pressed twice)
 * Each candidate says where it differs from the number typed (`at`: positions in the candidate), so the screen can
 * mark the digits to compare with the package.
 * What is left out, measured on the 2.37 million barcodes of the list of 2026-12-22 (docs/DECISIONS.md 2026-12-24):
 * a digit left out of the middle, and a slip in an 8-digit barcode. A manufacturer numbers its products one after the
 * other, so those slips land on a neighbouring product too often (a wrong item beside the right one for 16% and 23%
 * of numbers; for 11 digits typed without the check digit, a wrong item for 53%). A whole barcode has no neighbours
 * here either: one the list does not have is not a typing slip (one wrong digit always breaks the check digit).
 * @returns {{digits: string, how: "ends"|"last"|"first"|"wrong"|"swapped"|"extra", at: number[]}[]}
 */
export function nearCodes(raw) {
  const d = digitsOnly(raw);
  const n = d.length, out = [], seen = new Set();
  if (n < 6 || n > 14 || isWholeBarcode(d)) return out;
  const add = (c, how, at) => { if (!seen.has(c) && isWholeBarcode(c)) { seen.add(c); out.push({ digits: c, how, at }); } };
  if (n === 6) for (const ns of "01") { const a = upcEToUpcA(ns + d + "0"); if (a) add(ns + d + a.at(-1), "ends", [0, 7]); }
  if (n === 10) for (let ns = 0; ns < 10; ns++) add(ns + d + checkDigit(ns + d), "ends", [0, 11]);
  if (n === 7) {
    if (d[0] === "0" || d[0] === "1") add(d + upcEToUpcA(d).at(-1), "last", [7]);      // UPC-E: the check digit of its 12-digit form
    add(d + checkDigit(d), "last", [7]);                                                  // EAN-8
    for (let x = 0; x < 10; x++) add(x + d, "first", [0]);
  }
  if (n === 11) {
    add(d + checkDigit(d), "last", [11]);
    for (let x = 0; x < 10; x++) add(x + d, "first", [0]);
  }
  // one digit too many comes before one digit wrong: it leaves one or two candidates, and nearly all barcodes here have 12 digits
  if (n === 9 || n === 13) for (let i = 0; i < n; i++) if (i === 0 || d[i] !== d[i - 1]) add(d.slice(0, i) + d.slice(i + 1), "extra", []);   // a doubled digit is one candidate, not two
  if (n === 12 || n === 13 || n === 14) {
    // the five digits before the check digit number the product within its manufacturer: a slip there is the one that
    // lands on a neighbouring product, so those candidates come after the others
    const inRef = (i) => i >= n - 6 && i <= n - 2;
    const places = [...Array(n).keys()];
    for (const i of [...places.filter((i) => !inRef(i)), ...places.filter(inRef)]) for (let x = 0; x < 10; x++) if (String(x) !== d[i]) add(d.slice(0, i) + x + d.slice(i + 1), "wrong", [i]);
    for (let i = 0; i + 1 < n; i++) if (d[i] !== d[i + 1]) add(d.slice(0, i) + d[i + 1] + d[i] + d.slice(i + 2), "swapped", [i, i + 1]);
  }
  return out;
}

/** A barcode as it is printed, in the groups it is read in ("0 78742 37105 3", "0 123456 5"), each digit with its place
 *  in the number: the screen marks the digits that differ from what was typed. */
export function digitGroups(digits) {
  const d = digitsOnly(digits), n = d.length;
  const cuts = n === 12 ? [1, 6, 11] : n === 13 ? [1, 7] : n === 8 ? [1, 7] : [];
  const out = []; let from = 0;
  for (const to of [...cuts, n]) { out.push([...d.slice(from, to)].map((ch, k) => ({ ch, i: from + k }))); from = to; }
  return out;
}

export function formatGtin(gtin14) {
  // show the familiar 12/13-digit form, grouped for reading
  const d = String(gtin14).replace(/^0+(?=\d{12})/, "");
  if (d.length === 12) return `${d[0]} ${d.slice(1, 6)} ${d.slice(6, 11)} ${d[11]}`;
  if (d.length === 13) return `${d[0]} ${d.slice(1, 7)} ${d.slice(7, 13)}`;
  return d;
}
