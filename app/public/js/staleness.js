// staleness.js — how old are the prices on this phone, in a volunteer's words.
// Pure functions, no DOM: app.js renders the banner, tests/staleness.test.mjs pins the thresholds.
// The pipeline stamps every snapshot with priceDate (YYYY-MM-DD, UTC). The price list is rebuilt once a month
// (data/schedule.json refresh.fixed_days, 2026-10-19), and a crawl takes a few days, so a list up to ~35 days old is
// the normal state. A snapshot is "amber" from 40 days (a monthly update is late: update when next online) and "red"
// from 60 days (two updates missed: the values may no longer match the shelf; update before trusting them).

export const AMBER_DAYS = 40;
export const RED_DAYS = 60;

const DAY_MS = 86_400_000;

/** Whole days between a YYYY-MM-DD price date (UTC) and `now`; null when the date is missing or not a date. */
export function daysSince(priceDateISO, now = Date.now()) {
  const m = /^(\d{4})-(\d{2})-(\d{2})/.exec(String(priceDateISO ?? "").trim());
  if (!m) return null;
  const t = Date.UTC(Number(m[1]), Number(m[2]) - 1, Number(m[3]));
  const d = new Date(t);
  // reject 2026-02-31 and friends: Date.UTC silently rolls them over
  if (d.getUTCFullYear() !== Number(m[1]) || d.getUTCMonth() !== Number(m[2]) - 1 || d.getUTCDate() !== Number(m[3])) return null;
  const nowMs = now instanceof Date ? now.getTime() : Number(now);
  if (!Number.isFinite(nowMs)) return null;
  return Math.floor((nowMs - t) / DAY_MS);
}

/** "fresh" | "amber" (>= AMBER_DAYS) | "red" (>= RED_DAYS). A missing or unreadable date is "fresh": nothing to say about it. */
export function stalenessLevel(priceDateISO, now = Date.now()) {
  const days = daysSince(priceDateISO, now);
  if (days == null || days < AMBER_DAYS) return "fresh";
  return days >= RED_DAYS ? "red" : "amber";
}

/** The banner's headline for a level; empty when fresh. Plain words, no jargon: amber says how old the price list is,
 * red says what that means (the banner's second line carries the date and the age). some: the price list itself is
 * newer, and only some departments' prices are this old (a list published department by department, 2026-12-22):
 * the headline then speaks of those prices, not of the list. */
export function stalenessText(level, days, { some = false } = {}) {
  if (level !== "amber" && level !== "red") return "";
  const n = Math.max(0, Math.floor(Number(days) || 0));
  if (some) return level === "red" ? "Some prices may be out of date" : `Some prices are ${n} ${n === 1 ? "day" : "days"} old`;
  return level === "red" ? "Price list may be out of date" : `Price list is ${n} ${n === 1 ? "day" : "days"} old`;
}
/** "71 days old", "1 day old": the age beside a date in Settings. */
export function ageWords(days) {
  const n = Math.max(0, Math.floor(Number(days) || 0));
  return `${n} ${n === 1 ? "day" : "days"} old`;
}
/** "51 days ago", "1 day ago", "today" for the banner's second line. */
export function ageText(days) {
  const n = Math.max(0, Math.floor(Number(days) || 0));
  return n === 0 ? "today" : `${n} ${n === 1 ? "day" : "days"} ago`;
}
