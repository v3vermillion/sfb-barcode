// unknown-check.mjs — the unknown-barcode loop in a real browser, with the Worker faked by route interception (nothing
// leaves the machine): what the app posts for a barcode found nowhere (the number only, once a day, queued offline),
// what it shows for the daily lookup's answers (exact item, equivalent value, a name as a hint), and what a
// volunteer's match carries (barcode, item, a 16-hex tag; never the phone's own random number).
//   node tools/build-site.mjs --live https://worker.invalid      (the sample app, built with a Worker address)
//   node tools/serve.mjs dist 8787
//   node tools/unknown-check.mjs [--url http://127.0.0.1:8787/] [--store build/fixture-store]
import { chromium } from "playwright";
import fs from "node:fs"; import path from "node:path"; import zlib from "node:zlib";
const args = Object.fromEntries(process.argv.slice(2).map((a, i, arr) => (a.startsWith("--") ? [a.slice(2), arr[i + 1] && !arr[i + 1].startsWith("--") ? arr[i + 1] : true] : null)).filter(Boolean));
const BASE = new URL(args.url || "http://127.0.0.1:8787/").href, W = "https://worker.invalid";
const ITEMS = path.join(args.store || "build/fixture-store", "build", "published", "items.jsonl.gz");
const items = zlib.gunzipSync(fs.readFileSync(ITEMS)).toString().split("\n").filter(Boolean).slice(0, 400).map((l) => JSON.parse(l)).filter((r) => r.upc && r.price);
const withCheck = (b) => { let s = 0; [...b].reverse().forEach((d, i) => (s += Number(d) * (i % 2 ? 1 : 3))); return b + ((10 - (s % 10)) % 10); };
const g14 = (u) => u.padStart(14, "0");
const U = { none: withCheck("81234500011"), named: withCheck("81234500012"), found: withCheck("81234500013"), listed: withCheck("81234500014"), offline: withCheck("81234500015"), full: withCheck("81234500016") };
const basis = items[0], listed = items[1];
const posts = [], votes = [], gets = [];
let fails = 0;
const check = (name, ok, detail = "") => { if (!ok) fails++; console.log(`${ok ? "ok  " : "FAIL"} ${name}${detail ? " — " + detail : ""}`); };
const shared = { ok: true, version: 7, count: 1,
  learned: [{ gtin: g14(U.listed), kind: "item", upc: String(listed.upc), id: listed.id, title: listed.name, why: "walmart", at: 1 }],
  found: [{ gtin: g14(U.found), src: "off", brand: "Acme", name: "Acme Crunchy Peanut Butter", quantity: "16 oz", est: 321, conf: "medium", tier: "brand", basis: String(basis.upc), basis_id: basis.id, at: 1 }],
  names: [{ gtin: g14(U.named), src: "usda", brand: "Acme", name: "Acme Sparkling Yuzu Water", quantity: "", at: 1 }] };
const browser = await chromium.launch();
const ctx = await browser.newContext({ viewport: { width: 390, height: 844 }, isMobile: true, hasTouch: true });
const page = await ctx.newPage();
const errors = []; page.on("pageerror", (e) => errors.push(e.message));
await page.route(`${W}/**`, async (route) => {
  const req = route.request(), u = new URL(req.url()), cors = { "access-control-allow-origin": "*", "access-control-allow-headers": "content-type" };
  if (req.method() === "OPTIONS") return route.fulfill({ status: 204, headers: cors });
  if (u.pathname === "/v1/unknown" && req.method() === "POST") { posts.push(req.postData()); return route.fulfill({ status: 200, headers: cors, contentType: "application/json", body: JSON.stringify({ ok: true, stored: 1, known: 0 }) }); }
  if (u.pathname === "/v1/learned" && req.method() === "POST") { votes.push(req.postData()); return route.fulfill({ status: 200, headers: cors, contentType: "application/json", body: JSON.stringify({ ok: true, votes: 1, learned: false }) }); }
  if (u.pathname === "/v1/learned") { gets.push(u.search); return route.fulfill({ status: 200, headers: cors, contentType: "application/json", body: JSON.stringify(u.searchParams.get("v") === "7" ? { ok: true, version: 7, same: true } : shared) }); }
  if (u.pathname.startsWith("/v1/price/")) return route.fulfill({ status: 404, headers: cors, contentType: "application/json", body: JSON.stringify({ ok: false, reason: "not found" }) });
  return route.fulfill({ status: 404, headers: cors, body: "{}" });
});
await page.goto(`${BASE}?nosw=1&tour=0`, { waitUntil: "domcontentloaded" });
await page.waitForSelector("html[data-ready='1']", { timeout: 60000 });
await page.waitForFunction(() => !!localStorage.getItem("sfb.found.v1"), null, { timeout: 15000 });
check("the shared list is fetched at start and kept", gets.length >= 1, `GET /v1/learned${gets[0]} · stored ${await page.evaluate(() => localStorage.getItem("sfb.found.v1").length)} chars`);
const openCode = async (c) => { await page.evaluate((x) => window.__sfb.openCode(x), c); await page.waitForSelector("#sheet[open]"); await page.waitForTimeout(900); return page.evaluate(() => document.getElementById("sheet").innerText.replace(/\s+/g, " ").slice(0, 400)); };
const close = async () => { await page.evaluate(() => document.getElementById("sheet").close?.()); await page.keyboard.press("Escape").catch(() => {}); await page.waitForTimeout(300); };

let text = await openCode(U.none);
check("a barcode nothing knows shows Not in price list", /not in price list/i.test(text), text.slice(0, 120));
check("it is posted once, the number only", posts.length === 1 && posts[0] === JSON.stringify({ gtins: [g14(U.none)] }), posts.join(" | "));
await close(); await openCode(U.none); await close();
check("a second look the same day posts nothing", posts.length === 1, `${posts.length} posts`);

text = await openCode(U.named);
check("a barcode a source only names shows the name as a hint", /Acme Sparkling Yuzu Water/.test(text) && /USDA/i.test(text), text.slice(0, 260));
await close();
text = await openCode(U.listed);
check("a barcode Walmart lists under an item opens that exact item", /exact item/i.test(text) && text.includes(listed.name.slice(0, 20)), text.slice(0, 200));
await close();
text = await openCode(U.found);
check("a barcode with a looked-up equivalent shows an equivalent value", /equivalent value/i.test(text) && /\$3\.21/.test(text), text.slice(0, 260));
await close();
const afterKnown = posts.length;

await ctx.setOffline(true);
text = await openCode(U.offline); await close();
const queued = await page.evaluate(() => JSON.parse(localStorage.getItem("sfb.unknown.v1") || "{}"));
check("offline: nothing is posted and the number waits on the phone", posts.length === afterKnown && (queued.queue || []).includes(g14(U.offline)), JSON.stringify(queued).slice(0, 200));
await ctx.setOffline(false);
await page.evaluate(() => dispatchEvent(new Event("online")));
await page.waitForTimeout(2500);
const last = posts[posts.length - 1] || "";
check("online again: the waiting number goes at once, although the list was fetched a minute ago", posts.length > afterKnown && JSON.parse(last).gtins.includes(g14(U.offline)) && Object.keys(JSON.parse(last)).join() === "gtins", last);

// a volunteer's match: search by name from the unknown sheet, add the item
await openCode(U.none);
await page.click("#sheet [data-act=find]"); await page.waitForTimeout(500);
await page.fill("#q", "peanut"); await page.waitForTimeout(900);
await page.evaluate(() => window.__sfb.openRank(0)); await page.waitForSelector("#sheet[open]"); await page.waitForTimeout(500);
await page.click("#sheet [data-act=add]"); await page.waitForTimeout(1500);
const v = votes.length ? JSON.parse(votes[votes.length - 1]) : null;
check("a match is posted with the barcode, the item and a 16-hex tag, nothing else", !!v && v.gtin === g14(U.none) && /^[0-9a-f]{16}$/.test(v.tag) && Object.keys(v).sort().join() === "gtin,tag,title,upc", JSON.stringify(v));
const id = await page.evaluate(() => JSON.parse(localStorage.getItem("sfb.device.v1") || '""'));
check("the tag is not the phone's number and the number is in no request", !!v && !!id && !id.includes(v.tag) && ![...posts, ...votes, ...gets].some((b) => String(b).includes(id)), `tag ${v?.tag}`);
text = await openCode(U.none);
check("the phone uses its own match at once", !/not in price list/i.test(text), text.slice(0, 160));

// 200 numbers already wait (a long day offline): the next one is still saved, in the oldest one's place
await close();
await ctx.setOffline(true);
const full = Array.from({ length: 200 }, (_, i) => g14(withCheck(String(81234600000 + i))));
await page.evaluate((q) => localStorage.setItem("sfb.unknown.v1", JSON.stringify({ sent: {}, queue: q })), full);
await openCode(U.full); await close();
const kept = await page.evaluate(() => JSON.parse(localStorage.getItem("sfb.unknown.v1") || "{}"));
check("with 200 numbers waiting, a new one is saved and the oldest goes", (kept.queue || []).length === 200 && kept.queue[199] === g14(U.full) && !kept.queue.includes(full[0]) && kept.queue[0] === full[1],
  `${(kept.queue || []).length} waiting, last ${(kept.queue || []).at(-1)}`);
await page.evaluate(() => localStorage.setItem("sfb.unknown.v1", JSON.stringify({ sent: {}, queue: [] })));
await ctx.setOffline(false);
// Settings on the build with the live price check: each switch sits beside its text, also on a narrow phone (owner,
// 2026-12-23: "Live price check" sat under its text while "Vibrate on scan" sat beside it)
for (const width of [390, 320]) {
  await page.setViewportSize({ width, height: 844 });
  await page.click("#settingsBtn"); await page.waitForSelector("#settings[open]"); await page.waitForTimeout(500);
  const rows = await page.evaluate(() => [...document.querySelectorAll("#settings .setting .switch")].map((sw) => { const lab = sw.parentElement.querySelector(".lab").getBoundingClientRect(), r = sw.getBoundingClientRect(), box = sw.parentElement.getBoundingClientRect(); return { name: sw.getAttribute("aria-label"), beside: r.left >= lab.right - 0.5 && r.top >= lab.top - 0.5 && r.bottom <= lab.bottom + 0.5, inside: r.right <= box.right + 0.5 && lab.left >= box.left - 0.5 }; }));
  check(`Settings at ${width} px: the Live price check switch is there, and every switch sits beside its text`, rows.some((r) => r.name === "Live price check") && rows.every((r) => r.beside && r.inside), JSON.stringify(rows));
  await page.keyboard.press("Escape"); await page.waitForTimeout(400);
}
check("no page errors", errors.length === 0, errors.join(" | ").slice(0, 300));
await browser.close();
console.log(fails ? `unknown-check: ${fails} FAILED` : "unknown-check: all passed");
process.exit(fails ? 1 : 0);
