// ui-check.mjs — the layout, status and walkthrough rules of the real app, checked in a browser. Every check carries the
// id of the defect it guards (docs/UI-AUDIT.md lists them), so a regression names what broke. It runs the built site
// (dist/ with a fixture or real pack) at phone, tablet and landscape sizes with emulated safe areas, and drives the
// price states (downloading, offline, server error, stale, unsupported browser) by routing and by the page clock.
// Exit code 1 when any check fails.
//   node tools/ui-check.mjs [--url http://127.0.0.1:8787/] [--only F15,F24] [--json build/ui-check.json]
// CHROMIUM_EXECUTABLE points at a preinstalled Chromium when Playwright's own browser is not downloaded.
import { chromium, devices } from "playwright";
import fs from "node:fs";
import path from "node:path";
import { emulateConnection, ON_WIFI } from "./connection.mjs";

const args = Object.fromEntries(process.argv.slice(2).map((a, i, arr) => (a.startsWith("--") ? [a.slice(2), arr[i + 1] && !arr[i + 1].startsWith("--") ? arr[i + 1] : true] : [])).filter((x) => x.length));
const BASE = new URL(args.url || "http://127.0.0.1:8787/");
const ONLY = args.only ? new Set(String(args.only).split(",").map((s) => s.trim())) : null;
const exe = process.env.CHROMIUM_EXECUTABLE ? { executablePath: process.env.CHROMIUM_EXECUTABLE } : {};
const browser = await chromium.launch({ args: ["--no-sandbox"], ...exe });
const IPHONE_UA = devices["iPhone 14"]?.userAgent || "Mozilla/5.0 (iPhone; CPU iPhone OS 18_0 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/18.0 Mobile/15E148 Safari/604.1";
const ANDROID_UA = devices["Pixel 7"]?.userAgent || "Mozilla/5.0 (Linux; Android 14; Pixel 7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Mobile Safari/537.36";

const results = [];
const check = (id, name, ok, detail = "") => {
  results.push({ id, name, ok: !!ok, detail });
  console.log(`${ok ? "ok  " : "FAIL"} ${id} ${name}${detail ? ` — ${detail}` : ""}`);
};
const want = (...ids) => !ONLY || ids.some((id) => ONLY.has(id));
const settle = (page, ms = 300) => page.waitForTimeout(ms);
const PORTRAIT_SAFE = { top: 47, bottom: 34, left: 0, right: 0 };
const LANDSCAPE_SAFE = { top: 0, bottom: 21, left: 47, right: 47 };
const DAY = 86_400_000;

/** A fresh context and page (empty storage, so the pack downloads), with optional safe areas, screen size, clock and routes.
 *  conn: what the page is told about its connection (tools/connection.mjs): a phone on Wi-Fi unless a check says
 *  otherwise, so every department downloads by itself; null is a browser that reports nothing (Safari on an iPhone). */
async function open({ w = 390, h = 844, safe = undefined, scheme = "light", query = "tour=0", init = null, routes = null, wait = true, clock = null, ios = false, android = false, screen = null, offline = false, conn = ON_WIFI } = {}) {
  const phone = Math.min(w, h) < 600;
  const ctx = await browser.newContext({ viewport: { width: w, height: h }, deviceScaleFactor: 2, isMobile: phone, hasTouch: true, colorScheme: scheme, ...(ios ? { userAgent: IPHONE_UA } : android ? { userAgent: ANDROID_UA } : {}) });
  await ctx.addInitScript(() => addEventListener("unhandledrejection", (e) => console.error(`Unhandled promise rejection: ${e.reason?.message || e.reason}`)));
  await emulateConnection(ctx, conn);
  if (init) await ctx.addInitScript(init.fn, init.arg);
  const page = await ctx.newPage();
  const errors = [];
  page.on("pageerror", (e) => errors.push(e.message));
  page.on("console", (m) => { if (m.type() === "error" && !/Failed to load resource|ERR_|net::/.test(m.text())) errors.push(m.text()); });
  const insets = safe === undefined ? (phone ? (w > h ? LANDSCAPE_SAFE : PORTRAIT_SAFE) : null) : safe;
  const cdp = await ctx.newCDPSession(page);
  if (insets) await cdp.send("Emulation.setSafeAreaInsetsOverride", { insets });
  if (screen) await cdp.send("Emulation.setDeviceMetricsOverride", { width: w, height: h, deviceScaleFactor: 2, mobile: true, screenWidth: screen.w, screenHeight: screen.h });
  if (clock) await page.clock.install({ time: clock });
  if (routes) for (const [pattern, handler] of routes) await page.route(pattern, handler);
  if (offline) await ctx.setOffline(true);
  const u = new URL(BASE.href); u.search = `nosw=1&${query}`;
  await page.goto(u.href, { waitUntil: "domcontentloaded" });
  if (wait) await page.waitForSelector("html[data-ready='1']", { timeout: 60000 });
  await settle(page);
  return { ctx, page, errors, cdp };
}
/** Run one scenario; a scenario that throws is a failed check of its own, and the context always closes. */
async function scenario(ids, name, fn) {
  if (!want(...ids)) return;
  let env = null;
  try { await fn((e) => (env = e)); }
  catch (err) { check(ids[0], `${name} (scenario)`, false, String(err?.message || err).split("\n")[0]); }
  finally {
    if (env?.errors?.length) check("E0", `${name}: no page errors`, false, env.errors.slice(0, 3).join(" | "));
    await env?.ctx?.close().catch(() => {});
  }
}
const rect = (page, sel) => page.evaluate((s) => { const e = document.querySelector(s); if (!e || !e.getClientRects().length) return null; const r = e.getBoundingClientRect(); return { l: r.left, t: r.top, r: r.right, b: r.bottom, w: r.width, h: r.height }; }, sel);
const vp = (page) => page.evaluate(() => ({ w: innerWidth, h: innerHeight }));
const fmt = (r) => (r ? `${Math.round(r.l)},${Math.round(r.t)}–${Math.round(r.r)},${Math.round(r.b)}` : "none");
const inside = (r, v, m = 0) => r && r.l >= -0.5 + m && r.t >= -0.5 && r.r <= v.w + 0.5 - m && r.b <= v.h + 0.5;
const overlap = (a, b) => a && b && a.l < b.r - 0.5 && b.l < a.r - 0.5 && a.t < b.b - 0.5 && b.t < a.b - 0.5;
const tourNext = (page) => page.evaluate(() => document.querySelector("#tourCard [data-tour=next]").click());
const tourOpen = (page) => page.evaluate(() => !document.getElementById("tour").hidden);
/** True when the element sits in an inert subtree (or is inert itself). */
const isInert = (page, sel) => page.evaluate((s) => { const e = document.querySelector(s); if (!e) return null; for (let n = e; n; n = n.parentElement) if (n.inert) return true; return false; }, sel);
const visibleText = (page, sel) => page.evaluate((s) => { const e = document.querySelector(s); return e && e.getClientRects().length ? e.innerText.replace(/\s+/g, " ").trim() : ""; }, sel);

// ---------------------------------------------------------------- walkthrough geometry at every size and orientation
const TOUR_SIZES = [[390, 844], [375, 667], [320, 568], [360, 780], [430, 932], [768, 1024], [1280, 800], [844, 390], [740, 360], [667, 375], [568, 320]];
for (const [w, h] of TOUR_SIZES) {
  await scenario(["F15", "F3"], `walkthrough ${w}x${h}`, async (set) => {
    const env = set(await open({ w, h, query: "tour=1" }));
    const { page } = env;
    await page.waitForSelector("#tour:not([hidden])");
    const v = await vp(page);
    for (let step = 1; step <= 4; step++) {
      await settle(page, 350);
      const card = await rect(page, "#tourCard"), next = await rect(page, "#tourCard [data-tour=next]"), spot = await rect(page, "#tourSpot");
      check("F15", `${w}x${h} step ${step}: card and Next on screen`, inside(card, v) && inside(next, v), `card ${fmt(card)} next ${fmt(next)} vp ${v.w}x${v.h}`);
      if (spot) {
        check("F3", `${w}x${h} step ${step}: spotlight inside the screen`, inside(spot, v), `spot ${fmt(spot)}`);
        check("F15", `${w}x${h} step ${step}: card clear of the spotlight`, !overlap(card, spot), `card ${fmt(card)} spot ${fmt(spot)}`);
      }
      if (step < 4) await tourNext(page);
    }
  });
}

await scenario(["F4", "F5", "F6", "F7", "F20"], "walkthrough card details", async (set) => {
  const env = set(await open({ query: "tour=1" }));
  const { page } = env;
  await page.waitForSelector("#tour:not([hidden])");
  await settle(page, 350);
  check("F4", "step 1: no keyboard focus ring drawn on Next after an automatic open", !(await page.evaluate(() => document.querySelector("#tourCard [data-tour=next]").matches(":focus-visible"))));
  const s1 = await page.evaluate(() => { const d = document.querySelector(".tour-dots").getBoundingClientRect(); const n = document.querySelector("[data-tour=next]").getBoundingClientRect(); return { dots: d.left, next: n.left }; });
  const align = await page.evaluate(() => {
    const t = document.getElementById("tourTitle").getBoundingClientRect().left;
    const skip = document.querySelector("[data-tour=skip]"); const range = document.createRange(); range.selectNodeContents(skip);
    return { title: t, skipText: range.getBoundingClientRect().left };
  });
  check("F5", "Skip's label lines up with the card text", Math.abs(align.title - align.skipText) <= 1, `title x ${align.title.toFixed(1)} skip text x ${align.skipText.toFixed(1)}`);
  await tourNext(page); await settle(page, 350);
  const s2 = await page.evaluate(() => { const d = document.querySelector(".tour-dots").getBoundingClientRect(); const n = document.querySelector("[data-tour=next]").getBoundingClientRect(); return { dots: d.left, next: n.left }; });
  check("F5", "dots and Next keep their place from step 1 to step 2", Math.abs(s1.dots - s2.dots) <= 0.5 && Math.abs(s1.next - s2.next) <= 0.5, `dots ${s1.dots.toFixed(1)}→${s2.dots.toFixed(1)} next ${s1.next.toFixed(1)}→${s2.next.toFixed(1)}`);
  check("F6", "step 2 illustration uses the real Add to tally button (receipt icon)", await page.evaluate(() => !!document.querySelector('#tourCard .tour-demo use[href="#i-receipt"]')));
  check("F7", "step 2 copy reads cleanly", !/there when there/i.test(await visibleText(page, "#tourText")));
  const focus = await page.evaluate(() => { const a = document.activeElement; return { id: a?.id, labelled: a?.getAttribute("aria-labelledby"), title: document.getElementById("tourTitle")?.textContent }; });
  check("F20", "a new step moves focus to the step itself, so a screen reader reads its title and text", focus.id === "tourCard" && focus.labelled === "tourTitle", JSON.stringify(focus));
});

await scenario(["F16"], "walkthrough replayed over search results", async (set) => {
  const env = set(await open({}));
  const { page } = env;
  await page.fill("#q", "peanut"); await settle(page, 500);
  await page.click("#settingsBtn"); await page.waitForSelector("#settings[open]"); await settle(page, 600);
  await page.click("#settings [data-act=tour]");
  await page.waitForSelector("#tour:not([hidden])"); await settle(page, 400);
  for (let s = 1; s <= 4; s++) {
    const spot = await rect(page, "#tourSpot");
    if (s >= 3 || s === 1) check("F16", `replay step ${s}: its subject is on screen and spotlit`, !!spot, `spot ${fmt(spot)}`);
    if (s < 4) { await tourNext(page); await settle(page, 350); }
  }
});

await scenario(["F18"], "Escape after tapping the card text", async (set) => {
  const env = set(await open({ query: "tour=1" }));
  const { page } = env;
  await page.waitForSelector("#tour:not([hidden])"); await settle(page, 300);
  await page.click("#tourText");
  await page.keyboard.press("Escape"); await settle(page, 400);
  check("F18", "Escape closes the walkthrough wherever the focus is", !(await tourOpen(page)));
});

await scenario(["F19", "F11"], "background while the walkthrough is open", async (set) => {
  const env = set(await open({ query: "tour=1", clock: Date.now() + 60 * DAY }));
  const { page } = env;
  await page.waitForSelector("#tour:not([hidden])"); await settle(page, 300);
  check("F19", "Skip to search link is out of reach", await isInert(page, ".skip"));
  check("F19", "prices banner is out of reach", await isInert(page, "#stale"));
  check("F11", "toasts stay usable above the walkthrough", (await isInert(page, "#toasts")) === false);
});

await scenario(["F47", "F11"], "background while the scanner is open", async (set) => {
  const env = set(await open({ clock: Date.now() + 60 * DAY }));
  const { page } = env;
  await page.click("#scanBtn"); await page.waitForSelector("#scanner:not([hidden])"); await settle(page, 800);
  check("F47", "Skip to search link is out of reach behind the scanner", await isInert(page, ".skip"));
  check("F47", "prices banner is out of reach behind the scanner", await isInert(page, "#stale"));
  check("F11", "toasts stay usable above the scanner", (await isInert(page, "#toasts")) === false);
});

await scenario(["F21"], "focus after the first-launch walkthrough", async (set) => {
  const env = set(await open({ query: "tour=1" }));
  const { page } = env;
  await page.waitForSelector("#tour:not([hidden])");
  for (let i = 0; i < 4; i++) { await tourNext(page); await settle(page, 300); }
  const a = await page.evaluate(() => ({ tag: document.activeElement?.tagName, id: document.activeElement?.id }));
  check("F21", "focus lands on the page content, not nowhere", a.tag !== "BODY" && a.tag != null, JSON.stringify(a));
  check("F21", "focus does not open the keyboard", a.id !== "q");
});

await scenario(["F23"], "Back then Forward during the walkthrough", async (set) => {
  const env = set(await open({ query: "tour=1" }));
  const { page } = env;
  await page.waitForSelector("#tour:not([hidden])"); await settle(page, 300);
  await page.goBack(); await settle(page, 400);
  check("F23", "Back closes the walkthrough", !(await tourOpen(page)));
  await page.goForward(); await settle(page, 400);
  const st = await page.evaluate(() => ({ modal: history.state?.modal || null, open: !document.getElementById("tour").hidden }));
  check("F23", "Forward leaves no dead history entry", st.open || st.modal !== "tour", JSON.stringify(st));
});

await scenario(["F12"], "Scan shortcut on a first launch", async (set) => {
  const env = set(await open({ query: "scan=1" }));
  const { page } = env;
  await page.waitForSelector("#scanner:not([hidden])", { timeout: 10000 }); await settle(page, 600);
  check("F12", "the scanner opens without the walkthrough on top", !(await tourOpen(page)));
  await page.click("#scanClose"); await settle(page, 500);
  check("F12", "closing the scanner leaves the screen usable", (await isInert(page, "#main")) === false && !(await tourOpen(page)));
});

await scenario(["F8"], "tapping the spotlit Scan button", async (set) => {
  const env = set(await open({ query: "tour=1" }));
  const { page } = env;
  await page.waitForSelector("#tour:not([hidden])"); await settle(page, 400);
  const b = await rect(page, "#scanBtn");
  await page.mouse.click(b.l + b.w / 2, b.t + b.h / 2); await settle(page, 700);
  const st = await page.evaluate(() => ({ tour: !document.getElementById("tour").hidden, scanner: !document.getElementById("scanner").hidden }));
  check("F8", "a tap on the spotlit Scan button opens the scanner and ends the walkthrough", !st.tour && st.scanner, JSON.stringify(st));
});

await scenario(["F10"], "spotlight follows its subject", async (set) => {
  const env = set(await open({ query: "tour=1" }));
  const { page } = env;
  await page.waitForSelector("#tour:not([hidden])");
  await tourNext(page); await tourNext(page); await settle(page, 400);
  const sel = await page.evaluate(() => (document.getElementById("tallyStrip") ? "#tallyStrip" : "#tallyCard"));
  await page.evaluate(() => { const d = document.createElement("div"); d.style.height = "60px"; d.id = "pushdown"; document.getElementById("home").prepend(d); });
  await settle(page, 600);
  const t = await rect(page, sel), s = await rect(page, "#tourSpot");
  check("F10", "the spotlight moves with the element it points at", t && s && Math.abs((s.t + s.b) / 2 - (t.t + t.b) / 2) <= 1, `target ${fmt(t)} spot ${fmt(s)}`);
});

// ---------------------------------------------------------------- geometry: header, banner, dock, toasts, scanner
await scenario(["F24"], "header and what sits under it", async (set) => {
  const env = set(await open({ clock: Date.now() + 60 * DAY }));
  const { page } = env;
  await page.waitForSelector("#stale:not([hidden])");
  const top = await rect(page, "#top"), stale = await rect(page, "#stale");
  check("F24", "the prices banner starts at the header's bottom edge", top && stale && Math.abs(stale.t - top.b) <= 0.5, `header bottom ${top?.b} banner top ${stale?.t}`);
  await page.evaluate(() => { document.getElementById("progress").hidden = false; });
  const prog = await rect(page, "#progress");
  check("F24", "the progress bar sits on the header's bottom edge", prog && Math.abs(prog.t - top.b) <= 0.5, `progress top ${prog?.t}`);
  await page.fill("#q", "peanut"); await settle(page, 500);
  const res = await rect(page, "#results"), s2 = await rect(page, "#stale");
  check("F24", "the results start below the banner", res && s2 && res.t >= s2.b - 0.5, `results top ${res?.t} banner bottom ${s2?.b}`);
});

for (const [w, h] of [[768, 1024], [1280, 800], [844, 390]]) {
  await scenario(["F42"], `toast position ${w}x${h}`, async (set) => {
    const env = set(await open({ w, h }));
    const { page } = env;
    await page.evaluate(() => dispatchEvent(new Event("offline"))); await settle(page, 500);
    // centred on the app's column (the dock's centre; a desktop scrollbar gutter is not page)
    const t = await rect(page, ".toast"), d = await rect(page, "#dock");
    check("F42", `${w}x${h}: toast centred and on screen`, t && d && t.l >= 0 && Math.abs((t.l + t.r) / 2 - (d.l + d.r) / 2) <= 1, `toast ${fmt(t)} column ${fmt(d)}`);
  });
}

await scenario(["F43", "F44"], "scanner in phone landscape", async (set) => {
  const env = set(await open({ w: 844, h: 390 }));
  const { page } = env;
  await page.click("#scanBtn"); await page.waitForSelector("#scanner:not([hidden])"); await settle(page, 1200);
  // a phone with a camera shows the reticle and the "Enter the barcode manually" button (headless has no camera, so the
  // denied state is put back to the camera layout before measuring)
  await page.evaluate(() => { document.querySelector(".scan-denied")?.remove(); document.getElementById("reticle").hidden = false; document.getElementById("scanTypeForm").hidden = true; document.getElementById("scanTypeBtn").hidden = false; document.getElementById("scanHint").textContent = "Center the barcode in the frame"; });
  await settle(page, 200);
  const v = await vp(page);
  const ret = await rect(page, "#reticle"), bottom = await rect(page, ".scan-bottom"), topBar = await rect(page, ".scan-top");
  check("F43", "the reticle fits between the controls in landscape", ret && bottom && topBar && ret.t >= topBar.b - 0.5 && ret.b <= bottom.t + 0.5 && bottom.b <= v.h + 0.5, `reticle ${fmt(ret)} top bar ${fmt(topBar)} bottom ${fmt(bottom)}`);
  const ctl = await page.evaluate(() => [...document.querySelectorAll("#scanner button, #scanner input")].filter((e) => e.getClientRects().length && !e.closest("[hidden]")).map((e) => { const r = e.getBoundingClientRect(); return { id: e.id || e.className, l: r.left, t: r.top, r: r.right, b: r.bottom }; }));
  const off = ctl.filter((r) => !inside(r, v));
  check("F43", "every scanner control is on screen in landscape", ctl.length > 0 && off.length === 0, off.map((r) => `${r.id} ${fmt(r)}`).join("; ") || `${ctl.length} controls`);
  const notch = ctl.filter((r) => r.l < 47 - 0.5 || r.r > v.w - 47 + 0.5);
  check("F44", "no scanner control under the side safe areas", notch.length === 0, notch.map((r) => `${r.id} ${fmt(r)}`).join("; "));
});

await scenario(["F9", "F48"], "dock and results", async (set) => {
  const env = set(await open({}));
  const { page } = env;
  check("F48", "the search bar is not announced as the page footer", await page.evaluate(() => { const d = document.getElementById("dock"); return d.tagName !== "FOOTER" && d.getAttribute("role") !== "contentinfo"; }));
  await page.fill("#q", "peanut"); await settle(page, 500);
  const res = await rect(page, "#results"), dock = await rect(page, "#dock");
  check("F9", "the results end where the dock starts", res && dock && Math.abs(res.b - dock.t) <= 0.5, `results bottom ${res?.b} dock top ${dock?.t}`);
});

const FAKE_VV = {
  fn: () => {
    const fake = new EventTarget(); let h = null, top = 0;
    Object.defineProperties(fake, { height: { get: () => h ?? innerHeight }, width: { get: () => innerWidth }, offsetTop: { get: () => top }, offsetLeft: { get: () => 0 }, pageTop: { get: () => 0 }, scale: { get: () => 1 } });
    window.__setVV = (nh, nt = 0) => { h = nh; top = nt; fake.dispatchEvent(new Event("resize")); };
    Object.defineProperty(window, "visualViewport", { get: () => fake, configurable: true });
  },
};
await scenario(["F45"], "keyboard open on an iPhone", async (set) => {
  const env = set(await open({ init: FAKE_VV }));
  const { page } = env;
  await page.focus("#q"); await settle(page, 100);
  const ih = (await vp(page)).h;
  await page.evaluate((nh) => window.__setVV(nh), ih - 300); await settle(page, 400);
  const d = await page.evaluate(() => { const e = document.getElementById("dock"); const r = e.getBoundingClientRect(); return { pb: getComputedStyle(e).paddingBottom, bottom: r.bottom }; });
  check("F45", "no home-indicator padding above the keyboard", d.pb === "10px", `padding-bottom ${d.pb}`);
  check("F45", "the dock sits on the keyboard", Math.abs(d.bottom - (ih - 300)) <= 1, `dock bottom ${d.bottom} keyboard top ${ih - 300}`);
});

// iOS 26 (WebKit 301108) gives a Home Screen app a viewport one status bar short while the page is shorter than the
// screen, and paints nothing below that edge, so anything placed past it is cut off. Chromium cannot produce the short
// viewport; what is checked here is the remedy's two halves: in standalone mode the page is made as tall as the screen
// (the rule that makes iOS give the full viewport), and nothing fixed is ever laid out past the viewport's edge.
const standaloneRule = (page) => page.evaluate(() => {
  for (const sh of document.styleSheets) for (const r of sh.cssRules) {
    if (r.media && /display-mode:\s*standalone/.test(r.media.mediaText) && /min-height:\s*min\(100lvh,\s*calc\(100% \+ env\(safe-area-inset-top/.test(r.cssText) && /\bhtml\b/.test(r.cssText)) return true;
  }
  return false;
});
await scenario(["F1", "F2", "F13"], "iPhone Home Screen app (standalone)", async (set) => {
  const env = set(await open({ ios: true, init: { fn: () => Object.defineProperty(navigator, "standalone", { get: () => true }) }, query: "tour=1" }));
  const { page, cdp } = env;
  await cdp.send("Emulation.setEmulatedMedia", { features: [{ name: "display-mode", value: "standalone" }] });
  await page.waitForSelector("#tour:not([hidden])"); await settle(page, 400);
  check("F1", "standalone: the page is made as tall as the screen, so iOS 26 gives it the full viewport", await standaloneRule(page));
  const v = await vp(page), dock = await rect(page, "#dock"), tour = await rect(page, "#tour");
  check("F1", "the dock ends at the viewport's edge, never past it (iOS draws nothing lower)", dock && Math.abs(dock.b - v.h) <= 0.5, `dock bottom ${dock?.b} viewport ${v.h}`);
  check("F2", "the walkthrough dims exactly the viewport", tour && Math.abs(tour.b - v.h) <= 0.5 && tour.t <= 0.5, `dim ${fmt(tour)} viewport ${v.h}`);
  await page.keyboard.press("Escape"); await settle(page, 300);
  const sc = await page.evaluate(() => document.documentElement.scrollHeight - innerHeight);
  check("F13", "standalone: the home screen does not scroll when its content fits", sc <= 0, `overflow ${sc}px`);
  await page.focus("#q"); await settle(page, 300);
  const d = await rect(page, "#dock");
  check("R8", "standalone: the dock stays on the viewport's edge while the search box has the focus (hardware keyboard)", d && Math.abs(d.b - v.h) <= 0.5, `dock bottom ${d?.b}`);
});

// A page given parts of two builds (the previous page with this stylesheet, say) reloads once, and never loops
await scenario(["U1"], "page and stylesheet from different builds", async (set) => {
  const env = set(await open({ wait: false, init: { fn: () => { try { sessionStorage.setItem("loads", String(+(sessionStorage.getItem("loads") || 0) + 1)); } catch { /* none */ } } }, routes: [["**/app.css", async (route) => { const r = await route.fetch(); route.fulfill({ response: r, body: `${await r.text()}\n:root { --shell-build: "0000000000"; }\n` }); }]] }));
  const { page } = env;
  await page.waitForSelector("html[data-ready='1']", { timeout: 60000 }); await settle(page, 800);
  const { stamped, loads } = await page.evaluate(() => ({ stamped: sessionStorage.getItem("sfb.buildReload"), loads: +sessionStorage.getItem("loads") }));
  check("U1", "the mismatch is noticed and the page reloads once", !!stamped && loads === 2, `page loads ${loads}, noted ${stamped}`);
  check("U1", "a mismatch that persists after the reload does not loop; the app still starts", await page.evaluate(() => document.documentElement.dataset.ready === "1"));
});

// A camera with a light: the flashlight shows while it runs, and never outlives it. Leaving the app releases the camera;
// iOS can refuse the restart on return, and the button then had no camera behind it (owner's iPhone, 2026-10-19).
const FAKE_CAMERA = {
  fn: () => {
    window.__camAllow = true; window.__torch = [];
    navigator.mediaDevices.getUserMedia = async () => {
      if (!window.__camAllow) throw new DOMException("denied", "NotAllowedError");
      const c = document.createElement("canvas"); c.width = 640; c.height = 480; c.getContext("2d").fillRect(0, 0, 640, 480);
      const stream = c.captureStream(5), track = stream.getVideoTracks()[0];
      track.getCapabilities = () => ({ torch: true, zoom: { min: 1, max: 3, step: 0.1 } });
      const apply = track.applyConstraints.bind(track);
      window.__zoom = [];
      track.applyConstraints = async (k) => { const t = k?.advanced?.[0]?.torch, z = k?.advanced?.[0]?.zoom; if (t !== undefined) { window.__torch.push(t); return; } if (z !== undefined) { window.__zoom.push(z); return; } return apply(k).catch(() => {}); };
      return stream;
    };
    let hidden = false;
    Object.defineProperty(document, "hidden", { get: () => hidden, configurable: true });
    window.__setHidden = (h) => { hidden = h; document.dispatchEvent(new Event("visibilitychange")); };
  },
};
const NO_READ_HINT = "Can't read it? Type the numbers under the bars";   // owner, 2026-12-23: this, not the small-barcode advice
await scenario(["F53", "F54"], "scanner: automatic zoom for a small barcode; no selection on a long press", async (set) => {
  const env = set(await open({ init: FAKE_CAMERA }));
  const { page } = env;
  await page.click("#scanBtn"); await page.waitForSelector("#scanner:not([hidden])"); await settle(page, 1500);
  const early = await page.evaluate(() => ({ zoom: window.__zoom.slice(), ctl: !!document.getElementById("zoomBtn") }));
  check("F53", "nothing zooms in while a read may still come, and there is no 2x control to find", early.zoom.every((z) => z <= 1) && !early.ctl, JSON.stringify(early));
  await settle(page, 3200);
  const late = await page.evaluate(() => ({ zoom: window.__zoom.slice(), hint: document.getElementById("scanHint").textContent }));
  check("F53", "after four seconds without a read the camera zooms in by itself and the hint says to type the numbers", late.zoom.at(-1) === 2 && late.hint === NO_READ_HINT, JSON.stringify(late));
  const sel = await page.evaluate(() => ({ view: getComputedStyle(document.getElementById("overlay")).userSelect, hint: getComputedStyle(document.getElementById("scanHint")).userSelect, input: getComputedStyle(document.getElementById("scanTypeInput")).userSelect }));
  check("F54", "a long press on the camera view selects nothing; the typed number still can be", sel.view === "none" && sel.hint === "none" && sel.input === "text", JSON.stringify(sel));
});

await scenario(["S1"], "scanner flashlight", async (set) => {
  const env = set(await open({ init: FAKE_CAMERA }));
  const { page } = env;
  await page.click("#scanBtn"); await page.waitForSelector("#scanner:not([hidden])"); await settle(page, 1500);
  const shown = await page.evaluate(() => !document.getElementById("torchBtn").hidden);
  check("S1", "the flashlight shows while a camera with a light runs", shown);
  if (shown) {
    await page.click("#torchBtn"); await settle(page, 200);
    const st = await page.evaluate(() => ({ pressed: document.getElementById("torchBtn").getAttribute("aria-pressed"), calls: window.__torch }));
    check("S1", "tapping it turns the light on", st.pressed === "true" && st.calls.at(-1) === true, JSON.stringify(st));
  }
  await page.evaluate(() => { window.__setHidden(true); }); await settle(page, 200);
  await page.evaluate(() => { window.__camAllow = false; window.__setHidden(false); }); await settle(page, 800);
  const after = await page.evaluate(() => ({ torch: !document.getElementById("torchBtn").hidden, denied: !!document.querySelector("#scanner .scan-denied") }));
  check("S1", "back from the background with the camera refused: no flashlight without a camera", after.denied && !after.torch, JSON.stringify(after));
});

// iPhone asks for the camera again about a minute after capture stops (no stored decision for a Home Screen web app), so
// closing the scanner or leaving the app parks the camera track for four hours instead of ending it, and the next scan
// inside the window takes it back without asking (owner, 2026-10-23: one prompt per shift, automatic, no setting).
const COUNTED_CAMERA = {
  fn: () => {
    window.__cams = []; window.__constraints = [];
    navigator.mediaDevices.getUserMedia = async () => {
      const c = document.createElement("canvas"); c.width = 640; c.height = 480; c.getContext("2d").fillRect(0, 0, 640, 480);
      const stream = c.captureStream(5), track = stream.getVideoTracks()[0];
      track.getCapabilities = () => ({ torch: true, zoom: { min: 1, max: 3, step: 0.1 } });
      track.applyConstraints = async (k) => { window.__constraints.push(k); };
      window.__cams.push(track);
      return stream;
    };
    let hidden = false;
    Object.defineProperty(document, "hidden", { get: () => hidden, configurable: true });
    window.__setHidden = (h) => { hidden = h; document.dispatchEvent(new Event("visibilitychange")); };
  },
};
const camState = (page) => page.evaluate(() => ({ asked: window.__cams.length, live: window.__cams.map((t) => t.readyState), enabled: window.__cams.map((t) => t.enabled), ready: window.__sfb.cameraReady(), src: !!document.getElementById("video").srcObject, open: !document.getElementById("scanner").hidden }));
await scenario(["F68"], "iPhone: the camera is kept ready between scans", async (set) => {
  const env = set(await open({ ios: true, init: COUNTED_CAMERA }));
  const { page } = env;
  await page.click("#scanBtn"); await page.waitForSelector("#scanner:not([hidden])"); await settle(page, 1200);
  let st = await camState(page);
  check("F68", "the first scan asks for the camera once", st.asked === 1 && st.src && !st.ready, JSON.stringify(st));
  await page.click("#scanClose"); await settle(page, 500);
  st = await camState(page);
  check("F68", "closing the scanner parks the camera: still live and running, detached, kept ready", st.asked === 1 && st.live[0] === "live" && st.enabled[0] === true && !st.src && st.ready && !st.open, JSON.stringify(st));
  const idle = await page.evaluate(() => window.__constraints.at(-1));
  check("F68", "the parked camera is asked for its smallest, slowest picture", idle?.frameRate?.ideal === 2 && idle?.width?.ideal === 320, JSON.stringify(idle));
  await page.click("#scanBtn"); await page.waitForSelector("#scanner:not([hidden])"); await settle(page, 1200);
  st = await camState(page);
  const full = await page.evaluate(() => window.__constraints.findLast((k) => k?.width)?.width?.ideal);
  check("F68", "the next scan takes the parked camera back without asking, at the full picture size", st.asked === 1 && st.enabled[0] === true && st.src && !st.ready && full === 1920, JSON.stringify({ ...st, full }));
  const noted = await page.evaluate(() => window.__sfb.db.log.filter((l) => /camera/.test(l)).map((l) => l.replace(/^[\d.]+s /, "")));
  check("F68", "diagnostics say whether the camera was opened or taken back", noted.join("|") === "camera opened|camera taken back (kept ready)", noted.join("|"));
  await page.evaluate(() => window.__setHidden(true)); await settle(page, 300);
  st = await camState(page);
  check("F68", "leaving the app with the scanner open parks the camera too", st.asked === 1 && st.live[0] === "live" && st.enabled[0] === true && !st.src && st.ready, JSON.stringify(st));
  await page.evaluate(() => window.__setHidden(false)); await settle(page, 1200);
  st = await camState(page);
  check("F68", "back in the app, the scanner resumes on the same camera", st.asked === 1 && st.enabled[0] === true && st.src && st.open, JSON.stringify(st));
  await page.click("#scanClose"); await settle(page, 400);
  const offered = await page.evaluate(async () => { document.getElementById("settingsBtn").click(); await new Promise((r) => setTimeout(r, 400)); return !!document.querySelector("#settings [data-keep]"); });
  check("F68", "nothing to set: the camera is kept ready on its own (owner, 2026-10-23)", !offered);
});
await scenario(["F68"], "Android keeps no camera between scans (the grant persists there)", async (set) => {
  const env = set(await open({ android: true, init: COUNTED_CAMERA }));
  const { page } = env;
  await page.click("#scanBtn"); await page.waitForSelector("#scanner:not([hidden])"); await settle(page, 1200);
  await page.click("#scanClose"); await settle(page, 400);
  const st = await camState(page);
  const offered = await page.evaluate(async () => { document.getElementById("settingsBtn").click(); await new Promise((r) => setTimeout(r, 400)); return !!document.querySelector("#settings [data-keep]"); });
  check("F68", "Android: the camera ends when the scanner closes (its grant persists)", st.live[0] === "ended" && !st.ready && !offered, JSON.stringify({ ...st, offered }));
});

// The zoom never stays (owner, 2026-10-26: after a read, or a barcode that would not read, the camera stayed zoomed with
// no way out, even after closing and reopening the app). The camera keeps its own zoom, as a phone's does: it can come
// back zoomed (the kept-ready track, a phone that kept its last zoom), so the scanner reads the zoom from the camera and
// puts it back to the full view at the start, on a read, after a few seconds zoomed without one, on a pause and when
// it is parked, and the small-barcode zoom cycles instead of sticking.
const ZOOM_CAMERA = {
  fn: () => {
    window.__cam = { zoom: 2, calls: [], tracks: [] };   // the first camera is handed over already zoomed in
    const upc = (canvas, digits) => {
      const L = ["0001101", "0011001", "0010011", "0111101", "0100011", "0110001", "0101111", "0111011", "0110111", "0001011"];
      const R = L.map((p) => p.replace(/[01]/g, (c) => (c === "0" ? "1" : "0")));
      let bits = "101"; for (let i = 0; i < 6; i++) bits += L[+digits[i]]; bits += "01010"; for (let i = 6; i < 12; i++) bits += R[+digits[i]]; bits += "101";
      const g = canvas.getContext("2d"); g.fillStyle = "#fff"; g.fillRect(0, 0, canvas.width, canvas.height); g.fillStyle = "#000";
      const mod = 4, x0 = (canvas.width - bits.length * mod) / 2;
      for (let i = 0; i < bits.length; i++) if (bits[i] === "1") g.fillRect(x0 + i * mod, 90, mod, 300);
    };
    navigator.mediaDevices.getUserMedia = async () => {
      const c = document.createElement("canvas"); c.width = 640; c.height = 480; c.getContext("2d").fillRect(0, 0, 640, 480);
      const stream = c.captureStream(10), track = stream.getVideoTracks()[0];
      track.getCapabilities = () => ({ torch: true, zoom: { min: 1, max: 3, step: 0.1 } });
      track.getSettings = () => ({ width: 640, height: 480, zoom: window.__cam.zoom });
      // as the engines do: Chrome refuses a call that mixes image-capture settings (zoom, light, focus) with size or rate,
      // and WebKit applies only the first advanced set of a call
      track.applyConstraints = async (k) => {
        window.__cam.calls.push({ t: Math.round(performance.now()), k });
        const capture = (k?.advanced || []).some((a) => "zoom" in a || "torch" in a || "focusMode" in a);
        const size = ["width", "height", "frameRate", "aspectRatio"].some((key) => key in (k || {}));
        if (capture && size) { window.__cam.mixed = (window.__cam.mixed || 0) + 1; throw new DOMException("Mixing ImageCapture and non-ImageCapture constraints is not currently supported", "NotSupportedError"); }
        const set = k?.advanced?.[0];
        if (typeof set?.zoom === "number") window.__cam.zoom = Math.min(3, Math.max(1, set.zoom));
        if (typeof set?.torch === "boolean") window.__cam.torch = set.torch;
      };
      window.__cam.tracks.push(track);
      window.__showBarcode = (digits) => upc(c, digits);
      window.__hideBarcode = () => { const g = c.getContext("2d"); g.fillStyle = "#000"; g.fillRect(0, 0, c.width, c.height); };
      return stream;
    };
    let hidden = false;
    Object.defineProperty(document, "hidden", { get: () => hidden, configurable: true });
    window.__setHidden = (h) => { hidden = h; document.dispatchEvent(new Event("visibilitychange")); };
  },
};
await scenario(["F76"], "scanner: the camera never stays zoomed in", async (set) => {
  const env = set(await open({ ios: true, init: ZOOM_CAMERA }));
  const { page } = env;
  const cam = () => page.evaluate(() => ({ zoom: window.__cam.zoom, hint: document.getElementById("scanHint").textContent, sheet: document.getElementById("sheet").open, asked: window.__cam.tracks.length }));
  await page.click("#scanBtn"); await page.waitForSelector("#scanner:not([hidden])"); await settle(page, 1200);
  let st = await cam();
  check("F76", "a camera handed over zoomed in starts at the full view", st.zoom === 1, JSON.stringify(st));
  await settle(page, 3400);
  st = await cam();
  check("F76", "after four seconds without a read it zooms in, and the hint says to type the numbers", st.zoom === 2 && st.hint === NO_READ_HINT, JSON.stringify(st));
  await settle(page, 6200);
  st = await cam();
  check("F76", "after six more seconds zoomed in without a read it goes back to the full view, and still says how to go on", st.zoom === 1 && st.hint === NO_READ_HINT, JSON.stringify(st));
  await settle(page, 4200);
  st = await cam();
  check("F76", "the cycle repeats: zoomed in again four seconds later", st.zoom === 2, JSON.stringify(st));
  await page.evaluate(() => window.__showBarcode("036000291452"));
  await page.waitForFunction(() => document.getElementById("scanner").classList.contains("is-hit") || document.getElementById("sheet").open, null, { timeout: 15000 });
  await settle(page, 300);
  st = await cam();
  check("F76", "a read puts the camera back to the full view at once, behind the price", st.zoom === 1, JSON.stringify(st));
  await page.evaluate(() => window.__hideBarcode());
  await page.waitForSelector("#sheet[open]", { timeout: 10000 }).catch(() => {});
  await page.keyboard.press("Escape"); await settle(page, 700);
  st = await cam();
  check("F76", "back to scanning after the price: still the full view", st.zoom === 1 && !st.sheet, JSON.stringify(st));
  await settle(page, 4000);
  await page.click("#scanClose"); await settle(page, 500);
  const park = await page.evaluate(() => window.__cam.calls.slice(-2).map((c) => c.k));
  st = await cam();
  check("F76", "closing the scanner zoomed in parks the camera at the full view with the light off (one set), then at its idle size", st.zoom === 1 && park[0]?.advanced?.length === 1 && park[0].advanced[0].zoom === 1 && park[0].advanced[0].torch === false && park[1]?.width?.ideal === 320, JSON.stringify({ zoom: st.zoom, park }));
  await page.evaluate(() => { window.__cam.zoom = 2.5; });   // whatever left the kept-ready camera zoomed
  await page.click("#scanBtn"); await page.waitForSelector("#scanner:not([hidden])"); await settle(page, 1200);
  st = await cam();
  check("F76", "the kept-ready camera taken back zoomed starts at the full view (closing and reopening never keeps a zoom)", st.zoom === 1 && st.asked === 1, JSON.stringify(st));
  await settle(page, 3400);
  await page.evaluate(() => window.__setHidden(true)); await settle(page, 300);
  const hiddenZoom = await page.evaluate(() => window.__cam.zoom);
  await settle(page, 6500);
  const later = await page.evaluate(() => window.__cam.zoom);
  check("F76", "leaving the app zoomed in parks the camera at the full view, and no timer zooms it while away", hiddenZoom === 1 && later === 1, JSON.stringify({ hiddenZoom, later }));
  await page.evaluate(() => window.__setHidden(false)); await settle(page, 1200);
  st = await cam();
  check("F76", "back in the app the scanner starts at the full view", st.zoom === 1, JSON.stringify(st));
  const mixed = await page.evaluate(() => window.__cam.mixed || 0);
  check("F76", "no call mixes the zoom, light or focus with size or rate (Chrome refuses those)", mixed === 0, `${mixed} refused calls`);
  check("F76", "no page errors", env.errors.length === 0, env.errors.join(" | "));
});

// The item just priced is usually still in front of the camera when its sheet closes. The "just scanned" window ran
// from the scan only, so a sheet open longer than the window (2.5 s) came straight back: after Add, and after closing
// without adding (owner's walkthrough, 2026-12-23). The window starts again when scanning resumes.
await scenario(["F77"], "scanner: the item just priced does not come back while it is still in view", async (set) => {
  const env = set(await open({ ios: true, init: ZOOM_CAMERA }));
  const { page } = env;
  const item = await page.evaluate(async () => { const it = await window.__sfb.db.item(0); return { upc: String(it.upc).padStart(14, "0").slice(-12), name: it.name }; });   // the 12 digits printed under a UPC-A
  const st = () => page.evaluate(() => ({ sheet: document.getElementById("sheet").open, hint: document.getElementById("scanHint").textContent, scanner: !document.getElementById("scanner").hidden, tally: JSON.parse(localStorage.getItem("sfb.tally") || "[]").reduce((n, l) => n + (l.qty || 1), 0) }));
  await page.click("#scanBtn"); await page.waitForSelector("#scanner:not([hidden])"); await settle(page, 800);
  await page.evaluate((c) => window.__showBarcode(c), item.upc);
  await page.waitForSelector("#sheet[open]", { timeout: 15000 });
  const added = await page.evaluate(() => !!document.querySelector("#sheet [data-act=add]"));
  check("F77", "the scanned sample item opens with Add to tally", added, item.upc);
  await settle(page, 5000);   // the walkthrough: about five seconds on the sheet, the item still held to the camera
  await page.click("#sheet [data-act=add]");
  await page.waitForFunction(() => !document.getElementById("sheet").open, null, { timeout: 5000 });
  await settle(page, 6000);
  let s1 = await st();
  check("F77", "after Add, the same item still in view does not reopen its sheet, and is counted once", s1.scanner && !s1.sheet && s1.tally === 1, JSON.stringify(s1));
  const zoomHeld = await page.evaluate(() => window.__cam.zoom);
  check("F77", "while that item is in view the hint says it was just scanned, and nothing zooms in", s1.hint === "Just scanned. Move it away to scan it again" && zoomHeld === 1, JSON.stringify({ hint: s1.hint, zoom: zoomHeld }));
  await page.evaluate(() => window.__hideBarcode()); await settle(page, 3200);
  s1 = await st();
  check("F77", "taken away, the hint asks for a barcode again", s1.hint === "Center the barcode in the frame", s1.hint);
  await page.evaluate((c) => window.__showBarcode(c), item.upc);
  const again = await page.waitForSelector("#sheet[open]", { timeout: 15000 }).then(() => true, () => false);
  check("F77", "taken away and shown again, the same item reads again", again);
  await settle(page, 4000);
  await page.keyboard.press("Escape");
  await page.waitForFunction(() => !document.getElementById("sheet").open, null, { timeout: 5000 });
  await settle(page, 4000);
  s1 = await st();
  check("F77", "after closing without adding, the same item still in view does not reopen either", s1.scanner && !s1.sheet && s1.tally === 1, JSON.stringify(s1));
  await page.evaluate(() => window.__showBarcode("036000291452"));
  const other = await page.waitForFunction(() => document.getElementById("scanner").classList.contains("is-hit") || document.getElementById("sheet").open, null, { timeout: 15000 }).then(() => true, () => false);
  check("F77", "a different item reads at once", other);
});

// The camera taken away while the scanner is open (another app or a call takes it, the phone ends the capture): the
// viewfinder went black with no message (owner, 2026-12-23). It is started again once, and says so when that is no use.
await scenario(["F78"], "scanner: a camera that is taken away is started again, or says what to do", async (set) => {
  const env = set(await open({ ios: true, init: ZOOM_CAMERA }));
  const { page } = env;
  const st = () => page.evaluate(() => ({ asked: window.__cam.tracks.length, hint: document.getElementById("scanHint").textContent, said: document.querySelector(".scan-denied")?.textContent || "", typed: !document.getElementById("scanTypeForm").hidden, src: !!document.getElementById("video").srcObject }));
  await page.click("#scanBtn"); await page.waitForSelector("#scanner:not([hidden])"); await settle(page, 1000);
  await page.evaluate(() => { const t = window.__cam.tracks.at(-1); t.stop(); t.dispatchEvent(new Event("ended")); });
  await settle(page, 1200);
  let s1 = await st();
  check("F78", "the first time the camera is started again by itself, with a picture and no error", s1.asked === 2 && s1.src && !s1.said && s1.hint === "Center the barcode in the frame", JSON.stringify(s1));
  await page.evaluate(() => window.__showBarcode("036000291452"));
  const reads = await page.waitForFunction(() => document.getElementById("scanner").classList.contains("is-hit") || document.getElementById("sheet").open, null, { timeout: 15000 }).then(() => true, () => false);
  check("F78", "the new camera reads a barcode", reads);
  await page.waitForSelector("#sheet[open]", { timeout: 10000 }).catch(() => {});
  await page.evaluate(() => window.__hideBarcode());
  await page.keyboard.press("Escape"); await settle(page, 700);
  await page.evaluate(() => { const t = window.__cam.tracks.at(-1); t.stop(); t.dispatchEvent(new Event("ended")); });
  await settle(page, 800);
  s1 = await st();
  check("F78", "taken away again within moments: the scanner says the camera stopped and the typed number takes over", s1.asked === 2 && /The camera stopped/.test(s1.said) && /type the numbers under the bars/.test(s1.said) && s1.typed, JSON.stringify(s1));
  await page.click("#scanClose"); await settle(page, 600);
  await page.click("#scanBtn"); await page.waitForSelector("#scanner:not([hidden])"); await settle(page, 1000);
  s1 = await st();
  check("F78", "closing and opening the scanner starts a camera again, without the message", s1.src && !s1.said && !s1.typed, JSON.stringify(s1));
  // muted by the phone and left muted (a call, another app in front of the camera): the same, after two seconds
  await page.evaluate(() => { const t = window.__cam.tracks.at(-1); Object.defineProperty(t, "muted", { get: () => true, configurable: true }); t.dispatchEvent(new Event("mute")); });
  await settle(page, 800);
  const early = await st();
  await settle(page, 2000);
  s1 = await st();
  check("F78", "a camera the phone mutes and leaves muted is treated the same, not at once but after two seconds", !early.said && early.typed === false && /The camera stopped/.test(s1.said) && s1.typed, JSON.stringify({ early, late: s1 }));
});

// Typing a barcode into search ran a name search for every digit: unrelated items, "No results" and half-typed codes
// "not in the price list" showed for a moment with each one (owner, 2026-12-23). A number runs no name search.
await scenario(["F79", "F81"], "search: typing a barcode shows nothing unrelated on the way", async (set) => {
  const env = set(await open());
  const { page } = env;
  const item = await page.evaluate(async () => { const it = await window.__sfb.db.item(0); return { upc: String(it.upc).padStart(14, "0").slice(-12), name: it.name }; });
  const seen = () => page.evaluate(() => ({ q: document.getElementById("q").value, names: document.querySelectorAll("#list [data-rank]").length, codes: [...document.querySelectorAll("#list [data-code]")].map((b) => b.textContent.slice(0, 40)), text: document.getElementById("list").textContent.slice(0, 90), meta: document.getElementById("resultsMeta").textContent }));
  await page.click("#q");
  const steps = [];
  for (const ch of item.upc.slice(0, 10)) { await page.keyboard.type(ch); await settle(page, 250); steps.push(await seen()); }
  check("F79", "no name result shows for any of the first ten digits", steps.every((x) => x.names === 0 && !x.meta), JSON.stringify(steps.filter((x) => x.names || x.meta).slice(0, 2)));
  check("F79", "no \"No results\" and no half-typed code \"not in the price list\" shows between digits typed a quarter second apart", steps.every((x) => !/No results/.test(x.text) && x.codes.length === 0), JSON.stringify(steps.filter((x) => /No results/.test(x.text) || x.codes.length).slice(0, 2)));
  check("F81", "nothing is said about a number while it is typed", steps.every((x) => x.text === ""), steps.map((x) => x.text.slice(0, 40)).join(" | "));
  for (const ch of item.upc.slice(10)) await page.keyboard.type(ch);
  await settle(page, 300);
  let last = await seen();
  check("F79", "the whole number shows its item at once, without waiting for a pause", last.codes.length === 1 && last.text.includes(item.name.slice(0, 16)), JSON.stringify(last));
  await page.fill("#q", ""); await settle(page, 300);
  await page.click("#q"); await page.keyboard.type("012345678905", { delay: 60 });
  await settle(page, 250);
  const before = await seen();
  await settle(page, 900);
  const after = await seen();
  check("F79", "a whole barcode the list does not have shows as not in the price list once the typing has paused, not before", before.codes.length === 0 && after.codes.length === 1 && /Not in price list/i.test(after.text), JSON.stringify({ before, after }));
  await page.keyboard.press("Enter");
  const opened = await page.waitForSelector("#sheet[open]", { timeout: 5000 }).then(() => true, () => false);
  check("F79", "Enter opens a typed number whether or not its row has appeared", opened);
  await page.keyboard.press("Escape"); await settle(page, 400);
  await page.fill("#q", ""); await settle(page, 200);
  await page.click("#q"); await page.keyboard.type("3 ct", { delay: 60 }); await settle(page, 500);
  last = await seen();
  check("F79", "a number with a word is a name search as before", last.names > 0 && /match/.test(last.meta), JSON.stringify(last).slice(0, 200));
});

// A typed number that is not an item (owner, 2026-12-24): nothing is said while it is typed; once the typing has stopped
// the screen says what the number is ("Barcode incomplete.", "Barcode not valid.", "Number too long.") and offers the
// items of the list one slip away from it, never opening or adding one by itself.
await scenario(["F81"], "search: a typed number that is not an item", async (set) => {
  const env = set(await open({ ios: true, init: ZOOM_CAMERA }));
  const { page } = env;
  const item = await page.evaluate(async () => { for (let r = 0; r < 400; r++) { const it = await window.__sfb.db.item(r); const u = String(it.upc).padStart(14, "0"); if (u.startsWith("00") && u[2] !== "2" && it.priceCents) return { upc: u.slice(2), name: it.name }; } return null; });
  const seen = () => page.evaluate(() => ({
    text: document.getElementById("list").innerText.replace(/\s+/g, " ").trim(), note: document.querySelector("#list .empty--number")?.innerText.replace(/\s+/g, " ").trim() || "",
    near: [...document.querySelectorAll("#list [data-near]")].map((b) => ({ title: b.querySelector(".code-title").textContent, code: b.querySelector(".mono").textContent, marked: [...b.querySelectorAll(".digit-diff")].map((m) => m.textContent).join(""), words: b.querySelector(".sr-only")?.textContent.trim() || "" })),
    codes: document.querySelectorAll("#list [data-code]").length, live: document.getElementById("resultsLive").textContent, sheet: document.getElementById("sheet").open, toast: document.querySelector(".toast")?.textContent || "",
    tally: JSON.parse(localStorage.getItem("sfb.tally") || "[]").length, q: document.getElementById("q").value,
  }));
  const type = async (digits, ms) => { await page.fill("#q", ""); await settle(page, 150); await page.click("#q"); await page.keyboard.type(digits, { delay: 40 }); await settle(page, ms); return seen(); };
  const grouped = `${item.upc[0]} ${item.upc.slice(1, 6)} ${item.upc.slice(6, 11)} ${item.upc[11]}`;

  // too few digits: quiet through the short pause, the guidance once the person has stopped
  let s = await type(item.upc.slice(0, 5), 1500);
  check("F81", "five digits and a pause of a second and a half: still nothing said", s.text === "" && !s.toast, JSON.stringify(s));
  await settle(page, 1900);
  s = await seen();
  check("F81", "after three seconds without a key: \"Barcode incomplete.\" and what to do, in the owner's words", s.note === "Barcode incomplete. Continue entering digits, or type the product name." && s.near.length === 0 && s.codes === 0, JSON.stringify(s));
  check("F81", "the same is announced to a screen reader", /Barcode incomplete\. Continue entering digits/.test(s.live), s.live);
  await page.keyboard.type(item.upc[5]); await settle(page, 300);
  s = await seen();
  check("F81", "the next digit takes the guidance away again", s.text === "", JSON.stringify(s));

  // the ten large digits (the small digit at each end left out): the item is offered after the short pause
  s = await type(item.upc.slice(1, 11), 300);
  check("F81", "ten digits: nothing for the first moment", s.text === "", JSON.stringify(s));
  await settle(page, 1000);
  s = await seen();
  check("F81", "ten digits: the item whose barcode has them between its two end digits is offered as a possible match", s.near.length === 1 && s.near[0].title.includes(item.name.slice(0, 14)) && s.near[0].code === grouped, JSON.stringify(s));
  check("F81", "its barcode is shown as printed, the two digits that were not typed marked", s.near[0]?.marked === item.upc[0] + item.upc[11], JSON.stringify(s.near));
  check("F81", "the screen says the number is incomplete and how to choose", s.note === "Barcode incomplete. Select the item above if its barcode matches the one on the package, or continue entering digits." && /1 possible match/.test(s.live), JSON.stringify({ note: s.note, live: s.live }));
  check("F81", "the marks are also said in words for a screen reader", s.near[0]?.words === "The first and last digits were not entered.", JSON.stringify(s.near));
  // the statement sits by the search box and the item over it: with the keyboard up, the statement is what stays in view
  const lay = await page.evaluate(() => { const n = document.querySelector("#list .empty--number").getBoundingClientRect(), r = document.querySelector("#list [data-near]").getBoundingClientRect(), dock = document.getElementById("q").getBoundingClientRect(); return { note: [Math.round(n.top), Math.round(n.bottom)], row: [Math.round(r.top), Math.round(r.bottom)], dock: Math.round(dock.top) }; });
  check("F81", "the statement is under the possible match, just over the search box", lay.row[1] <= lay.note[0] + 1 && lay.note[1] <= lay.dock + 1 && lay.dock - lay.note[1] < 80, JSON.stringify(lay));
  check("F81", "nothing opened and nothing was added by itself", !s.sheet && s.tally === 0, JSON.stringify(s));
  const mark = await page.evaluate(() => { const m = document.querySelector("#list .digit-diff"); const c = getComputedStyle(m), p = getComputedStyle(m.parentElement); return { weight: Number(c.fontWeight), parent: Number(p.fontWeight), line: c.textDecorationLine }; });
  check("F81", "a marked digit differs by weight and an underline, not by colour alone", mark.weight >= 700 && mark.weight > mark.parent && /underline/.test(mark.line), JSON.stringify(mark));
  const row = await rect(page, "#list [data-near]"), v = await vp(page);
  check("F81", "the possible match is a full row inside the screen, at least 44px tall", inside(row, v) && row.h >= 44, fmt(row));
  await page.click("#list [data-near]");
  await page.waitForSelector("#sheet[open]", { timeout: 5000 }).catch(() => {});
  await settle(page, 600);
  const sheet = await page.evaluate(() => ({ open: document.getElementById("sheet").open, text: document.getElementById("sheet").innerText.replace(/\s+/g, " "), kind: document.getElementById("sheetKind")?.textContent || "", tally: JSON.parse(localStorage.getItem("sfb.tally") || "[]").length }));
  check("F81", "the opened item is labelled \"Possible match\", not \"Exact item\"", sheet.kind === "Possible match", sheet.kind);
  check("F81", "a tap opens the item with a note to compare the barcode and the name with the package", sheet.open && sheet.text.includes(`This item was suggested for the number entered (${item.upc.slice(1, 11)}). Confirm that the barcode ${grouped} and the name match the package before adding.`) && sheet.tally === 0, sheet.text.slice(0, 300));
  await page.keyboard.press("Escape"); await settle(page, 500);

  // Enter says at once what the pause would say, and opens nothing
  await page.fill("#q", ""); await settle(page, 150); await page.click("#q"); await page.keyboard.type(item.upc.slice(0, 9), { delay: 40 }); await page.keyboard.press("Enter"); await settle(page, 400);
  s = await seen();
  check("F81", "Enter on too few digits says \"Barcode incomplete.\" at once, with no sheet and no toast", /^Barcode incomplete\./.test(s.note) && !s.sheet && !s.toast && s.tally === 0, JSON.stringify(s));
  await page.keyboard.press("Enter"); await settle(page, 400);
  s = await seen();
  check("F81", "a second Enter changes nothing and adds nothing", /^Barcode incomplete\./.test(s.note) && !s.sheet && s.tally === 0, JSON.stringify(s));

  // digits and Enter in the very same instant (a keyboard-wedge scanner): still at once, not after the pause
  await page.fill("#q", ""); await settle(page, 150); await page.click("#q");
  await page.evaluate((d) => { const q = document.getElementById("q"); q.value = d; q.dispatchEvent(new Event("input", { bubbles: true })); q.form.requestSubmit(); }, item.upc.slice(1, 11));
  await settle(page, 350);
  s = await seen();
  check("F81", "digits and Enter in one instant: the possible match shows at once, not after the pause", s.near.length === 1 && /^Barcode incomplete\./.test(s.note) && !s.sheet, JSON.stringify(s));
  // Enter with a possible match on screen: it stays offered, nothing opens, nothing is added, however often
  for (let k = 0; k < 3; k++) { await page.keyboard.press("Enter"); await settle(page, 200); }
  s = await seen();
  check("F81", "Enter three times with a possible match on screen: nothing opens and nothing is added", s.near.length === 1 && !s.sheet && s.tally === 0 && !s.toast, JSON.stringify(s));
  // a space after the number, Enter, and the search run again as when more of the price list arrives: the statement stays
  await page.fill("#q", ""); await settle(page, 150); await page.click("#q"); await page.keyboard.type(item.upc.slice(0, 4) + "9 ", { delay: 40 }); await page.keyboard.press("Enter"); await settle(page, 300);
  await page.evaluate(() => window.__sfb.runSearch(window.__sfb.state.query)); await settle(page, 300);
  s = await seen();
  check("F81", "the same number searched again by the app keeps what it said, a space after it or not", /^Barcode incomplete\./.test(s.note), JSON.stringify(s));
  // a pause that ends under another layer is not announced there
  await page.fill("#q", ""); await settle(page, 150); await page.click("#q"); await page.keyboard.type("12345678", { delay: 40 });   // eight digits that fail the check digit: spoken of after the long pause
  const liveBefore = (await seen()).live;
  await page.tap("#settingsBtn"); await page.waitForSelector("#settings[open]"); await settle(page, 3300);
  s = await seen();
  check("F81", "a pause that ends while Settings is open announces nothing behind it", s.live === liveBefore && !/Barcode not valid/.test(s.live), JSON.stringify({ liveBefore, live: s.live }));
  await page.keyboard.press("Escape"); await settle(page, 500);

  // a store's price label and a produce code are read as before and get no possible match
  s = await type("212345" + "6" + "0599", 1100);
  const label = { near: s.near.length, note: s.note };
  s = await type("3999", 1100);
  check("F81", "a store's price label and a produce code get no possible match and no statement", label.near === 0 && label.note === "" && s.near.length === 0 && s.note === "", JSON.stringify({ label, plu: s }));

  // eleven digits, the first one left out: the item, and no "Not in price list" row for a number that was not typed
  s = await type(item.upc.slice(1), 1100);
  check("F81", "eleven digits without the first: the item is offered, its first digit marked, and no row for the number with a check digit added", s.near.length === 1 && s.near[0].code === grouped && s.near[0].marked === item.upc[0] && s.codes === 0, JSON.stringify(s));
  await page.keyboard.press("Enter"); await settle(page, 400);
  s = await seen();
  check("F81", "Enter on them keeps the item offered and opens nothing", s.near.length === 1 && !s.sheet && s.tally === 0, JSON.stringify(s));
  // the first eleven digits of the item (its last digit left out) are the item, as before: Enter opens it and adds nothing
  await page.fill("#q", ""); await settle(page, 150); await page.click("#q"); await page.keyboard.type(item.upc.slice(0, 11), { delay: 40 }); await page.keyboard.press("Enter");
  await page.waitForSelector("#sheet[open]", { timeout: 5000 }).catch(() => {}); await settle(page, 400);
  s = await seen();
  check("F81", "eleven digits without the last are read with it added, as before: Enter opens the item and adds nothing", s.sheet && s.tally === 0, JSON.stringify(s));
  await page.keyboard.press("Escape"); await settle(page, 500);

  // twelve digits, the last one wrong
  const wrong = item.upc.slice(0, 11) + ((Number(item.upc[11]) + 1) % 10);
  s = await type(wrong, 1100);
  check("F81", "twelve digits that fail the check digit: \"Barcode not valid.\" with the item first among the possible matches, the wrong digit marked", /^Barcode not valid\. Select (the|an) item above if its barcode matches the one on the package, or check the digits entered\.$/.test(s.note) && s.near[0]?.code === grouped && s.near[0]?.marked === item.upc[11] && s.near.length <= 3 && s.codes === 0, JSON.stringify(s));
  s = await type("123456789013", 1100);
  check("F81", "the same with nothing near in the list: what to do, and no \"Not in price list\" row for a number that is not a barcode", s.note === "Barcode not valid. Check the digits entered, or type the product name." && s.near.length === 0 && s.codes === 0, JSON.stringify(s));
  await page.keyboard.press("Enter"); await settle(page, 400);
  s = await seen();
  check("F81", "Enter on it opens nothing", !s.sheet && !s.toast && /^Barcode not valid\./.test(s.note), JSON.stringify(s));

  // eight digits that fail the check may be a longer number on its way: said only after the long pause
  s = await type("04252615", 1500);
  const early8 = s.text;
  await settle(page, 1900);
  s = await seen();
  check("F81", "eight digits that fail the check digit: nothing after the short pause, \"Barcode not valid.\" after the long one", early8 === "" && s.note === "Barcode not valid. Check the digits entered, or type the product name.", JSON.stringify({ early8, s }));

  s = await type("1234567890123456", 1100);
  check("F81", "more than 14 digits: \"Number too long.\"", s.note === "Number too long. A barcode has no more than 14 digits. Check the digits entered." && s.codes === 0, JSON.stringify(s));

  // a whole barcode is untouched by all this
  s = await type(item.upc, 500);
  check("F81", "the whole barcode shows its item at once, with nothing said", s.codes === 1 && s.note === "" && s.near.length === 0 && s.text.includes(item.name.slice(0, 14)), JSON.stringify(s));
  s = await type("012345678905", 1100);
  check("F81", "a whole barcode the list does not have: \"Not in price list\" as before, and no possible match", s.codes === 1 && /Not in price list/i.test(s.text) && s.note === "" && s.near.length === 0, JSON.stringify(s));

  // the scanner's typed-number box: the same possible match, shown where results are shown
  await page.fill("#q", ""); await settle(page, 200);
  await page.click("#scanBtn"); await page.waitForSelector("#scanner:not([hidden])"); await settle(page, 800);
  await page.click("#scanTypeBtn"); await settle(page, 200);
  await page.fill("#scanTypeInput", "12345"); await page.keyboard.press("Enter"); await settle(page, 500);
  s = await seen();
  const stillOpen = await page.evaluate(() => !document.getElementById("scanner").hidden);
  check("F81", "the scanner's typed box, too few digits and nothing near: the scanner stays and says so, with what to do", stillOpen && s.toast === "Barcode incomplete. 5 digits entered; most barcodes have 12. Continue entering digits.", JSON.stringify(s));
  await page.fill("#scanTypeInput", "123456789013"); await page.keyboard.press("Enter"); await settle(page, 500);
  s = await seen();
  check("F81", "twelve digits that fail the check digit there, nothing near: \"Barcode not valid.\", no sheet, the number kept", !s.sheet && /Barcode not valid\. Check the digits entered\./.test(await page.evaluate(() => [...document.querySelectorAll(".toast")].map((t) => t.textContent).join(" "))) && (await page.inputValue("#scanTypeInput")) === "123456789013" && (await page.evaluate(() => !document.getElementById("scanner").hidden)), JSON.stringify(s));
  const depth = await page.evaluate(() => history.length);
  // Enter twice in one instant, then a third time a moment later: one close, the app not left, the scanner not opened again
  await page.fill("#scanTypeInput", item.upc.slice(1, 11));
  await page.evaluate(() => { const f = document.getElementById("scanTypeForm"); f.requestSubmit(); f.requestSubmit(); });
  await page.waitForFunction(() => document.getElementById("scanner").hidden, null, { timeout: 5000 }).catch(() => {});
  await settle(page, 150);
  await page.keyboard.press("Enter");
  await settle(page, 600);
  s = await seen();
  check("F81", "the ten large digits typed there: the scanner closes and the search shows the number with its possible match", s.q === item.upc.slice(1, 11) && s.near.length === 1 && s.near[0].code === grouped && /^Barcode incomplete\./.test(s.note) && !s.sheet && s.tally === 0, JSON.stringify(s));
  const back = await page.evaluate(() => ({ modal: history.state?.modal || null, inert: document.querySelector("main")?.inert || false, url: location.pathname, scanner: !document.getElementById("scanner").hidden, focus: document.activeElement?.id || "", depth: history.length }));
  check("F81", "the scanner left no history entry and no inert page behind", back.modal === null && !back.inert, JSON.stringify(back));
  check("F81", "Enter pressed again and again there closes the scanner once: the app is not left and the scanner does not come back", back.url === "/" && !back.scanner && back.depth === depth, JSON.stringify({ back, depth }));
  check("F81", "the search box has the focus afterwards, so the next key goes on with the number", back.focus === "q", JSON.stringify(back));
});

// Sheets close by a drag on their whole header, not only the 21px handle; a short drag springs back without moving the
// content; a tap on the header is a tap; a re-render mid-drag (Settings refreshes its price card) is harmless.
const touchDrag = async (cdp, page, x, y0, y1, { steps = 8, ms = 16, hold = false } = {}) => {
  await cdp.send("Input.dispatchTouchEvent", { type: "touchStart", touchPoints: [{ x, y: y0 }] });
  for (let i = 1; i <= steps; i++) { await cdp.send("Input.dispatchTouchEvent", { type: "touchMove", touchPoints: [{ x, y: y0 + ((y1 - y0) * i) / steps }] }); await page.waitForTimeout(ms); }
  if (!hold) await cdp.send("Input.dispatchTouchEvent", { type: "touchEnd", touchPoints: [] });
};
await scenario(["S4"], "dragging a sheet down by its header", async (set) => {
  const env = set(await open({}));
  const { page, cdp } = env;
  const openSettings = async () => { await page.tap("#settingsBtn"); await page.waitForSelector("#settings[open]"); await settle(page, 700); };
  const isOpen = () => page.evaluate(() => document.getElementById("settings").open);
  await openSettings();
  const title = await rect(page, "#settings .sheet-title"), grab = await rect(page, "#settings .grab");
  check("S4", "the drag area is the whole header, not the handle alone", title && grab && title.t > grab.b - 1, `handle ${fmt(grab)} title ${fmt(title)}`);
  // a slow drag from the title, past a quarter of the sheet
  await touchDrag(cdp, page, title.l + 10, title.t + 8, title.t + 260, { steps: 20, ms: 20 }); await settle(page, 700);
  check("S4", "a drag from the title closes Settings", !(await isOpen()));
  check("S4", "the close leaves no history entry behind", await page.evaluate(() => history.state?.modal == null), JSON.stringify(await page.evaluate(() => history.state)));
  // a quick flick, shorter than the distance threshold
  await openSettings();
  await touchDrag(cdp, page, 195, title.t + 8, title.t + 70, { steps: 3, ms: 8 }); await settle(page, 700);
  check("S4", "a quick downward flick closes it", !(await isOpen()));
  // a short slow drag springs back; the content keeps its scroll position
  await openSettings();
  await page.evaluate(() => { document.querySelector("#settings .sheet-inner").scrollTop = 200; }); await settle(page, 100);
  const y0 = await page.evaluate(() => document.querySelector("#settings .sheet-inner").scrollTop);
  await touchDrag(cdp, page, 195, title.t + 8, title.t + 48, { steps: 10, ms: 40 }); await settle(page, 600);
  const back = await page.evaluate(() => ({ open: document.getElementById("settings").open, tr: document.getElementById("settings").style.translate, y: document.querySelector("#settings .sheet-inner").scrollTop }));
  check("S4", "a short drag springs back and stays open, at the same scroll position", back.open && !back.tr && Math.abs(back.y - y0) <= 1, JSON.stringify({ ...back, before: y0 }));
  check("S4", "at rest the sheet gives its layer back (no full-screen bitmap held while it sits open)", await page.evaluate(() => getComputedStyle(document.getElementById("settings")).willChange === "auto"));
  // a tap on the header is not a drag; the close button still closes
  await page.touchscreen.tap(title.l + 10, title.t + 8); await settle(page, 500);
  check("S4", "a tap on the header leaves the sheet open", await isOpen());
  // a re-render while the finger is down
  await touchDrag(cdp, page, 195, title.t + 8, title.t + 60, { steps: 6, ms: 20, hold: true });
  // moved without its own layer, every frame repainted the whole screen and the drag stuttered on the iPhone
  check("S4", "while dragged the sheet is on its own compositing layer", await page.evaluate(() => getComputedStyle(document.getElementById("settings")).willChange === "transform"));
  await page.evaluate(() => window.__sfb.refreshSettings());
  for (let i = 1; i <= 8; i++) { await cdp.send("Input.dispatchTouchEvent", { type: "touchMove", touchPoints: [{ x: 195, y: title.t + 60 + i * 30 }] }); await page.waitForTimeout(20); }
  await cdp.send("Input.dispatchTouchEvent", { type: "touchEnd", touchPoints: [] }); await settle(page, 700);
  check("S4", "a re-render mid-drag does not strand the sheet: the drag still closes it", !(await isOpen()) && await page.evaluate(() => !document.getElementById("settings").style.translate && !document.getElementById("settings").style.willChange));
  await openSettings();
  await page.tap("#settings .x-btn"); await settle(page, 600);
  check("S4", "the close button still closes", !(await isOpen()));
});

await scenario(["F13"], "home screen height", async (set) => {
  const env = set(await open({}));
  const { page } = env;
  const sc = await page.evaluate(() => document.documentElement.scrollHeight - innerHeight);
  check("F13", "the home screen does not scroll when its content fits (390x844)", sc <= 0, `overflow ${sc}px`);
});

// ---------------------------------------------------------------- price status: one story in the pill, card, dot and announcement
const probe = (page, cssVar) => page.evaluate((v) => { const d = document.createElement("div"); d.style.background = `var(${v})`; document.body.append(d); const c = getComputedStyle(d).backgroundColor; d.remove(); return c; }, cssVar);
await scenario(["F25", "F26"], "prices 60 days old", async (set) => {
  const env = set(await open({ clock: Date.now() + 60 * DAY }));
  const { page } = env;
  await page.waitForSelector("#stale:not([hidden])");
  const dot = await page.evaluate(() => getComputedStyle(document.querySelector("#status .dot")).backgroundColor);
  check("F25", "the status dot turns red", dot === (await probe(page, "--danger")), `dot ${dot}`);
  const home = await visibleText(page, "#home");
  check("F26", "nothing on the home screen calls old prices ready", !/Prices ready/i.test(home), home.slice(0, 120));
});

const TALLY3 = { fn: () => localStorage.setItem("sfb.tally", JSON.stringify([1, 2, 3].map((i) => ({ id: `t${i}`, title: `Item ${i}`, unitCents: 123456, qty: 1, unit: "each", kind: "exact", cents: 123456, at: Date.now() })))) };
for (const [w, h] of [[320, 568], [360, 780], [390, 844], [430, 932]]) {
  await scenario(["F27"], `status pill ${w}x${h}`, async (set) => {
    const env = set(await open({ w, h, init: TALLY3 }));
    const { page } = env;
    for (const where of ["home", "results"]) {
      if (where === "results") { await page.fill("#q", "peanut"); await settle(page, 500); }
      const s = await page.evaluate(() => { const st = document.getElementById("status"), t = document.getElementById("statusText"); const shown = t.getClientRects().length > 0 && t.clientWidth > 0; return { shown, sw: t.scrollWidth, cw: t.clientWidth, text: t.textContent, label: st.getAttribute("aria-label") || "" }; });
      const ok = s.shown ? s.sw <= s.cw + 1 : /\d/.test(s.label);
      check("F27", `${w}x${h} ${where}: the pill's text is whole (or a deliberate dot with a full label)`, ok && !/%/.test(s.text), JSON.stringify(s));
    }
  });
}

await scenario(["F28", "F27"], "other departments cannot download", async (set) => {
  // the core shards download; every file of a "more" shard fails, so the background download stops (more-paused)
  // read from the served site, so the check works from any directory and against --url (audit W10-08)
  const cur = await (await fetch(new URL("db/current.json", BASE))).json();
  const manifest = await (await fetch(new URL(`db/${cur.version}/manifest.json`, BASE))).json();
  const moreFiles = new Set(manifest.shards.filter((s) => s.tier === "more").flatMap((s) => [s.files.cols, s.files.upc, s.files.tokens, ...s.files.strings]).map((f) => f.path.split("/").pop()));
  const env = set(await open({ routes: [["**/db/files/**", (route) => (moreFiles.has(route.request().url().split("/").pop()) ? route.abort("failed") : route.continue())]] }));
  const { page } = env;
  await page.waitForTimeout(9000);
  const pill = await visibleText(page, "#status"), home = await visibleText(page, "#home");
  check("F28", "after the download stops, nothing claims it is still loading", !/loading/i.test(pill) && !/loading/i.test(home), `pill "${pill}" home "${home.slice(0, 160)}"`);
  check("F27", "no download percentage in the pill", !/%/.test(pill), pill);
  await env.ctx.setOffline(true); await settle(page, 500);
  const home2 = await visibleText(page, "#home");
  check("F28", "offline, the home screen says the rest arrives when online", !/loading/i.test(home2), home2.slice(0, 160));
});

await scenario(["F29"], "progress bar and a background update", async (set) => {
  const env = set(await open({}));
  const { page } = env;
  await page.evaluate(() => window.__sfb.db.dispatchEvent(new CustomEvent("progress", { detail: { phase: "download", background: true, tier: "all", doneBytes: 5, totalBytes: 10 } })));
  await settle(page, 200);
  check("F29", "a background update download does not show the progress bar", await page.evaluate(() => document.getElementById("progress").hidden));
});

await scenario(["F30"], "price server errors", async (set) => {
  const env = set(await open({ routes: [["**/db/files/**", (route) => route.fulfill({ status: 503, body: "busy" })]], wait: false }));
  const { page } = env;
  await page.waitForFunction(() => /error|offline/.test(document.getElementById("status").dataset.state || ""), null, { timeout: 45000 });
  await settle(page, 300);
  const pill = await visibleText(page, "#status"), card = await visibleText(page, "#home");
  check("F30", "a server error is not reported as a lost connection", !/connection/i.test(pill + card), `pill "${pill}" card "${card.slice(0, 140)}"`);
});

await scenario(["F31"], "search worker failure after the prices opened", async (set) => {
  const env = set(await open({}));
  const { page } = env;
  await page.evaluate(() => window.__sfb.db.dispatchEvent(new CustomEvent("state", { detail: { state: "error", message: "worker failed" } })));
  await settle(page, 300);
  const st = await page.evaluate(() => ({ pill: document.getElementById("status").dataset.state, card: document.getElementById("readyCard")?.dataset.tone, cardShown: !!document.getElementById("readyCard")?.getClientRects().length }));
  check("F31", "the pill and the card tell the same story", st.pill === "error" && st.cardShown && st.card === "problem", JSON.stringify(st));
});

await scenario(["F32"], "browser too old for offline prices", async (set) => {
  let fetched = 0;
  const env = set(await open({ init: { fn: () => { delete window.DecompressionStream; } }, wait: false, routes: [["**/db/current.json", (route) => { fetched++; route.continue(); }]] }));
  const { page } = env;
  await settle(page, 800);
  await page.evaluate(() => { dispatchEvent(new Event("offline")); dispatchEvent(new Event("online")); });
  await settle(page, 800);
  const pill = await visibleText(page, "#status");
  check("F32", "coming back online keeps “Update required”", /update required/i.test(pill) && fetched === 0, `pill "${pill}" current.json fetched ${fetched}x`);
});

// ---------------------------------------------------------------- Android: the same app, in its own words
// Every iPhone browser is WebKit and every Android browser that matters is Chromium (the engine these checks run in), so the
// layout is the same; what differs is the wording that names the platform (install steps, camera permission, what to update).
const IOS_WORDS = /iPhone|iOS|Safari|Add to Home Screen/;
await scenario(["F55"], "Android phone: no iPhone words, the install steps for its browser, the vibration setting", async (set) => {
  const env = set(await open({ w: 360, h: 780, android: true }));
  const { page } = env;
  const body = await visibleText(page, "body");
  check("F55", "nothing on the home screen speaks of an iPhone or Safari", !IOS_WORDS.test(body), body.match(IOS_WORDS)?.[0] || "");
  const hint = await visibleText(page, "#installHint");
  check("F55", "an Android browser without an install prompt is told the menu steps", /Install the app/.test(hint) && /menu/.test(hint) && /Add to Home screen/.test(hint), hint.slice(0, 120));
  await page.click("#settingsBtn"); await page.waitForSelector("#settings[open]"); await settle(page, 600);
  await page.evaluate(() => { document.querySelector("#settings details.about").open = true; }); await settle(page, 200);
  const settings = await visibleText(page, "#settings");
  check("F55", "Settings offers the vibration switch where the browser can vibrate", /Vibrate on scan/.test(settings) === (await page.evaluate(() => typeof navigator.vibrate === "function")));
  check("F55", "About names both platforms", /iPhone \(iOS 16\.4 or later\) and Android/.test(settings));
});
await scenario(["F56"], "Android phone on a browser too old for the app", async (set) => {
  const env = set(await open({ w: 360, h: 780, android: true, init: { fn: () => { delete window.DecompressionStream; } }, wait: false }));
  const { page } = env;
  await settle(page, 800);
  const card = await visibleText(page, "#readyCard");
  check("F56", "the status card tells an Android phone to update its browser from the Play Store, not iOS", /Update Chrome/.test(card) && /Play Store/.test(card) && !IOS_WORDS.test(card), card.slice(0, 160));
  const pill = await visibleText(page, "#status");
  check("F56", "the pill says Update required", /update required/i.test(pill), pill);
});
await scenario(["F56"], "iPhone on a browser too old for the app", async (set) => {
  const env = set(await open({ ios: true, init: { fn: () => { delete window.DecompressionStream; } }, wait: false }));
  const { page } = env;
  await settle(page, 800);
  const card = await visibleText(page, "#readyCard");
  check("F56", "the status card tells an iPhone to update iOS", /iOS 16\.4/.test(card) && !/Play Store/.test(card), card.slice(0, 160));
});
await scenario(["F56"], "a browser that unpacks the database but cannot draw the layout is told to update too", async (set) => {
  const env = set(await open({ android: true, init: { fn: () => { const sup = CSS.supports.bind(CSS); CSS.supports = (a, b) => (/oklch/.test(String(a) + String(b)) ? false : sup(a, b)); } }, wait: false }));
  const { page } = env;
  await settle(page, 800);
  const pill = await visibleText(page, "#status");
  check("F56", "no oklch colours: Update required, nothing downloaded", /update required/i.test(pill), pill);
});

// ---------------------------------------------------------------- a first open that stalls is never an endless spinner
await scenario(["F57"], "download that stops making progress: the card says so, offers a retry, and the page retries itself once", async (set) => {
  const env = set(await open({ wait: false, clock: Date.now(), routes: [["**/db/files/**", () => new Promise(() => {})]] }));   // pack files never arrive
  const { page } = env;
  await settle(page, 600);
  check("F57", "while files still arrive the card shows the download", /Downloading prices/.test(await visibleText(page, "#readyCard")), await visibleText(page, "#readyCard"));
  await page.clock.runFor(36_000); await settle(page, 300);
  const card = await visibleText(page, "#readyCard"), pill = await visibleText(page, "#status");
  check("F57", "after 30 s without progress the card says it is taking longer and offers a retry", /Taking longer than expected/.test(card) && /Tap to retry/.test(card), card.slice(0, 160));
  check("F57", "the pill says so too (its long or short label)", /Taking longer than expected|Retry/.test(pill), pill);
  const diag = await page.evaluate(() => JSON.parse(localStorage.getItem("sfb.boot.log") || "[]").join(" | "));
  check("F57", "the diagnostics log records the stall", /no progress for 3\d s in state downloading/.test(diag), diag.slice(-200));
  const retried = await page.evaluate(() => sessionStorage.getItem("sfb.bootRetry"));
  check("F57", "no reload before two minutes", retried === null, String(retried));
  await Promise.all([page.waitForNavigation({ waitUntil: "domcontentloaded", timeout: 15_000 }).catch(() => null), page.clock.runFor(95_000)]);
  await settle(page, 500);
  check("F57", "after two minutes the page reloaded itself once", (await page.evaluate(() => sessionStorage.getItem("sfb.bootRetry"))) === "1");
});

// ---------------------------------------------------------------- audit follow-ups (2026-10-21)
await scenario(["F59"], "Reset app data also removes the barcode matches remembered on this phone (privacy page)", async (set) => {
  const seed = { "00096619261574": { key: 78742054261, title: "Great Value Corn", at: 1 } };
  const env = set(await open({ init: { fn: (s) => { if (!sessionStorage.getItem("seeded")) { sessionStorage.setItem("seeded", "1"); localStorage.setItem("sfb.learned.v1", JSON.stringify(s)); } }, arg: seed } }));
  const { page } = env;
  check("F59", "the seeded match is on the phone before Reset", await page.evaluate(() => !!JSON.parse(localStorage.getItem("sfb.learned.v1") || "{}")["00096619261574"]));
  await page.click("#settingsBtn"); await page.waitForSelector("#settings[open]"); await settle(page, 500);
  await page.click("#settings [data-act=reset]"); await settle(page, 300);
  const q = await visibleText(page, "#resetQ");
  check("F59", "the confirmation names the remembered matches", /barcode matches/.test(q), q);
  await Promise.all([page.waitForNavigation({ waitUntil: "domcontentloaded" }), page.click("#settings [data-act=reset-yes]")]);
  await page.waitForSelector("html[data-ready='1']", { timeout: 60000 });
  const own = await page.evaluate(() => Object.values(JSON.parse(localStorage.getItem("sfb.learned.v1") || "{}")).filter((m) => !m.shared).length);
  check("F59", "after Reset no match made on this phone remains", own === 0, `${own} left`);
});
await scenario(["F60"], "two open copies of the app keep each other's tally lines", async (set) => {
  const env = set(await open());
  const { page, ctx } = env;
  const b = await ctx.newPage();
  const u = new URL(BASE.href); u.search = "nosw=1&tour=0";
  await b.goto(u.href, { waitUntil: "domcontentloaded" }); await b.waitForSelector("html[data-ready='1']", { timeout: 60000 }); await settle(b);
  const add = async (p, rank) => { await p.evaluate((r) => window.__sfb.openRank(r), rank); await p.waitForSelector("#sheet[open]"); await settle(p, 400); await p.click("#sheet [data-act=add]"); await settle(p, 600); };
  await add(page, 0);
  await add(b, 1);
  const stored = await page.evaluate(() => JSON.parse(localStorage.getItem("sfb.tally") || "[]").length);
  check("F60", "both lines are stored", stored === 2, `${stored} stored`);
  const card = await visibleText(page, "#tallyCardSub");
  check("F60", "the first copy shows the line the second added", /2 items/.test(card), card);
  await b.close();
});
await scenario(["F61"], "offline with no prices yet: the toast does not promise search", async (set) => {
  const env = set(await open({ wait: false, routes: [["**/db/**", (r) => r.abort()]] }));
  const { page } = env;
  await settle(page, 1500);
  await page.evaluate(() => dispatchEvent(new Event("offline"))); await settle(page, 400);
  const t = await visibleText(page, ".toast");
  check("F61", "no pack: the offline toast says prices download when the connection returns", /download when the connection returns/.test(t) && !/search continue/.test(t), t);
});
await scenario(["F61"], "offline with prices: scanning and search keep working", async (set) => {
  const env = set(await open());
  const { page } = env;
  await page.evaluate(() => dispatchEvent(new Event("offline"))); await settle(page, 400);
  const t = await visibleText(page, ".toast");
  check("F61", "with a pack: the offline toast says search keeps working", /search continue to work/.test(t), t);
});
await scenario(["F62"], "Settings: departments left out by the memory limit are described as they work", async (set) => {
  const env = set(await open());
  const { page } = env;
  await page.click("#settingsBtn"); await page.waitForSelector("#settings[open]"); await settle(page, 500);
  await page.evaluate(() => { window.__sfb.db.skipped = [{ id: "home", name: "Home", items: 1 }]; window.__sfb.refreshSettings(); });
  await settle(page, 300);
  const t = await visibleText(page, "#settings");
  check("F62", "the note says search by name does not find them and a scanned barcode is checked live", /search by name does not find/.test(t) && /scanned barcode/.test(t) && !/priced live when online/.test(t), (t.match(/Not stored on this phone[^.]*\.[^.]*\./) || [""])[0]);
});

await scenario(["F63"], "iOS launch screens: served with the page, not precached by the service worker (owner, 2026-10-22)", async (set) => {
  const env = set(await open());
  const { page } = env;
  const links = await page.evaluate(() => [...document.querySelectorAll('link[rel="apple-touch-startup-image"]')].map((l) => ({ href: l.href, media: l.media })));
  check("F63", "the page names a launch image for every iPhone and iPad size, light and dark", links.length === 62 && links.filter((l) => /prefers-color-scheme: dark/.test(l.media)).length === 31, `${links.length} links`);
  const sample = [links[0], links.find((l) => /device-width: 402px/.test(l.media) && /dark/.test(l.media))].filter(Boolean);
  const got = await Promise.all(sample.map(async (l) => { const r = await fetch(l.href); return `${r.status} ${r.headers.get("content-type")}`; }));
  check("F63", "the launch images are served as PNG", got.length === 2 && got.every((g) => /^200 image\/png/.test(g)), got.join(", "));
  const sw = await (await fetch(new URL("sw.js", BASE))).text();
  check("F63", "the service worker precaches none of them (iOS fetches its own once, when the app is added)", !/splash\//.test(sw) && /icons\/icon-512\.png/.test(sw), sw.match(/splash\/[^"]+/)?.[0] || "none listed");
});

await scenario(["F64"], "boot screen: the launch image carries on as a layer until the price list is open (owner, 2026-10-22)", async (set) => {
  const env = set(await open({ wait: false }));
  const { page } = env;
  const first = await page.evaluate(() => { const b = document.getElementById("boot"); if (!b) return null; const cs = getComputedStyle(b); return { shown: b.getClientRects().length > 0, hidden: b.getAttribute("aria-hidden"), z: Number(cs.zIndex), pos: cs.position, sweep: getComputedStyle(b.querySelector(".boot-bar i")).animationName, fill: window.__sfb?.perf?.boot?.fill, icon: b.querySelector(".boot-icon")?.getAttribute("src") }; });
  check("F64", "the layer is on screen before the price list opens: fixed, above everything, hidden from screen readers, the app icon itself", !!first?.shown && first.hidden === "true" && first.pos === "fixed" && first.z >= 1000 && /icon-512\.png$/.test(first.icon), JSON.stringify(first));
  check("F64", "its bar never sweeps", first?.sweep === "none", first?.sweep);
  await page.waitForSelector("html[data-ready='1']", { timeout: 60000 }); await settle(page, 1500);
  const after = await page.evaluate(() => ({ boot: !!document.getElementById("boot"), why: window.__sfb.perf.boot.splashWhy, at: window.__sfb.perf.boot.splashMs, fills: window.__sfb.perf.boot.fills }));
  check("F64", "once the prices are open the layer is gone from the page (not just hidden), and the boot log says why", !after.boot && typeof after.why === "string" && after.at >= 650, JSON.stringify(after));
  const mono = (f) => Array.isArray(f) && f.length > 0 && f.every(([, v], i) => i === 0 || v > f[i - 1][1]);
  check("F72", "first launch: the bar starts at the script's mark and only ever grows, and the layer gives way to the download card", mono(after.fills) && after.fills[0][1] === 0.48 && after.why === "downloading", JSON.stringify(after));
  // a warm launch (the pack is on the phone): the bar follows the shards opening and is full before the fade
  await page.reload({ waitUntil: "domcontentloaded" });
  await page.waitForSelector("html[data-ready='1']", { timeout: 60000 }); await settle(page, 1500);
  const warm = await page.evaluate(() => ({ boot: !!document.getElementById("boot"), why: window.__sfb.perf.boot.splashWhy, fills: window.__sfb.perf.boot.fills }));
  check("F72", "warm launch: the bar fills from the script's mark to full as the price list opens, then the layer goes", mono(warm.fills) && warm.fills[0][1] === 0.48 && warm.fills.at(-1)[1] === 1 && warm.why === "ready" && !warm.boot, JSON.stringify(warm));
  check("F64", "no page errors", env.errors.length === 0, env.errors.join(" | "));
});
// The layer stayed up for minutes on the owner's iPhone (2026-10-23): the page was the new build's, the script the
// previous build's (the old worker served from both builds' caches), and the old script knew no boot layer. The worker
// now reads its own cache only (sw.test), and the layer leaves by itself when no script takes it down.
await scenario(["F71"], "boot screen: without the app script the layer still leaves on its own", async (set) => {
  const env = set(await open({ wait: false, routes: [["**/js/app.js", (route) => route.abort()]] }));
  const { page } = env;
  await settle(page, 1500);
  const up = await page.evaluate(() => { const b = document.getElementById("boot"); const cs = b && getComputedStyle(b); return b ? { vis: cs.visibility, op: Number(cs.opacity), anim: cs.animationName, delay: cs.animationDelay } : null; });
  check("F71", "the layer is up and armed to expire at 12 s, with no script at all", !!up && up.vis === "visible" && up.op === 1 && up.anim === "boot-expire" && up.delay === "12s", JSON.stringify(up));
  await settle(page, 11500);
  const down = await page.evaluate(() => { const b = document.getElementById("boot"); const cs = b && getComputedStyle(b); return b ? { vis: cs.visibility, op: Number(cs.opacity) } : null; });
  check("F71", "after 12 s it is out of the way (hidden, no pointer target) so the page underneath can be seen", !!down && down.vis === "hidden" && down.op === 0, JSON.stringify(down));
});
await scenario(["F64"], "boot screen: ?splash=1 holds it still (the launch-image renderer, a preview on a phone); reduced motion holds its motion too", async (set) => {
  const env = set(await open({ query: "tour=0&splash=1" }));
  const { page } = env;
  await settle(page, 1200);
  const held = await page.evaluate(() => { const b = document.getElementById("boot"); return { boot: !!b, flag: document.documentElement.dataset.splash, sweep: b && getComputedStyle(b.querySelector(".boot-bar i")).animationName, bloom: b && getComputedStyle(b.querySelector(".boot-bloom")).animationName, bar: b && Math.round(100 * parseFloat(getComputedStyle(b.querySelector(".boot-bar i")).width) / b.querySelector(".boot-bar").getBoundingClientRect().width), expire: b && getComputedStyle(b).animationName }; });
  check("F64", "with ?splash=1 the layer stays after the prices open, with nothing moving and the bar where the launch image draws it", held.boot && held.flag === "1" && held.sweep === "none" && held.bloom === "none" && held.bar === 40 && held.expire === "none", JSON.stringify(held));
  // let go of the hold: the motion starts; then prefers-reduced-motion stops it again
  const motion = await page.evaluate(() => { delete document.documentElement.dataset.splash; return getComputedStyle(document.querySelector("#boot .boot-bloom")).animationName; });
  await page.emulateMedia({ reducedMotion: "reduce" }); await settle(page, 200);
  const still = await page.evaluate(() => getComputedStyle(document.querySelector("#boot .boot-bloom")).animationName);
  check("F64", "under prefers-reduced-motion nothing moves either", motion === "boot-breathe" && still === "none", `${motion} -> ${still}`);
});

await scenario(["F65"], "privacy page: the app's Appearance setting and a Back control (owner, 2026-10-22)", async (set) => {
  // the app set to dark while the system is light: the page must be dark too, and offer a way back besides the edge swipe
  const ctx = await browser.newContext({ viewport: { width: 390, height: 844 }, deviceScaleFactor: 2, isMobile: true, hasTouch: true, colorScheme: "light" });
  await ctx.addInitScript(() => { try { localStorage.setItem("sfb.prefs", JSON.stringify({ theme: "dark" })); } catch { /* none */ } });
  const page = await ctx.newPage();
  const errors = [];
  page.on("pageerror", (e) => errors.push(e.message));
  set({ ctx, page, errors, cdp: null });
  await page.goto(new URL("privacy.html", BASE).href, { waitUntil: "load" }); await settle(page, 300);
  const got = await page.evaluate(() => {
    // the background is an oklch() string: a canvas turns it into the bytes the screen shows
    const g = document.createElement("canvas").getContext("2d"); g.fillStyle = getComputedStyle(document.body).backgroundColor; g.fillRect(0, 0, 1, 1); const bg = Array.from(g.getImageData(0, 0, 1, 1).data);
    const back = document.getElementById("back"), r = back?.getBoundingClientRect();
    return { theme: document.documentElement.dataset.theme, dark: bg[0] < 40 && bg[1] < 40 && bg[2] < 40, font: getComputedStyle(document.body).fontFamily.split(",")[0], back: !!back && r.height >= 44 && r.width >= 44 && back.textContent.trim() === "Back" && back.getAttribute("href") === "./", reset: /Reset app data in Settings removes them/.test(document.body.textContent) };
  });
  check("F65", "with the app set to dark on a light system, the page is dark, in the app's own face", got.theme === "dark" && got.dark && /Geist/.test(got.font), JSON.stringify(got));
  check("F65", "a Back control at the top (44 px, the app's accent) leads to the app", got.back, JSON.stringify(got));
  check("F65", "the privacy text still says Reset app data removes the remembered matches", got.reset);
  check("F65", "no page errors", errors.length === 0, errors.join(" | "));
});

await scenario(["F58"], "a box: one of its pieces, and the product's other sizes in the sheet (owner, 2026-10-21)", async (set) => {
  const env = set(await open({ w: 390, h: 844 }));
  const { page } = env;
  // an item counted in pieces (eggs, 6 ct) whose product comes in other sizes
  const found = await page.evaluate(async () => {
    for (let i = 0; i < 3000; i++) {
      const it = await window.__sfb.db.item(i);
      if (!it || it.pack !== 1 || !(it.pieces > 1) || it.priceCents == null || it.priceWithheld || it.basis === "lb") continue;
      const sizes = await window.__sfb.db.sizes(i);
      if (sizes.length) return { i, pieces: it.pieces, name: it.name, other: sizes[0].name };
    }
    return null;
  });
  check("F58", "the sample pack has a counted item with other sizes", !!found, JSON.stringify(found));
  if (!found) return;
  await page.evaluate((i) => window.__sfb.openRank(i), found.i); await page.waitForSelector("#sheet[open]"); await settle(page, 900);
  const seg = await visibleText(page, "#sheet .pack-seg");
  check("F58", `the sheet offers one of its ${found.pieces}`, new RegExp(`1 of ${found.pieces}`).test(seg), seg);
  await page.click("#sheet [data-pack=one]"); await settle(page, 300);
  const basis = await visibleText(page, "#sheet .price-basis");
  check("F58", "pricing one piece says so beside the price", basis === `1 of ${found.pieces}`, basis);
  const head = await visibleText(page, "#sheet .sizes-slot h2");
  const rows = await page.evaluate(() => document.querySelectorAll("#sheet .sizes-slot [data-rank]").length);
  check("F58", "the sheet lists the product's other sizes", /Other sizes/i.test(head) && rows >= 1, `${head} · ${rows} rows`);
  const o = await page.evaluate(() => { const i = document.querySelector("#sheet .sheet-inner"); return i.scrollWidth - i.clientWidth; });
  check("F58", "the list never scrolls the sheet sideways", o <= 0, `overflow ${o}px`);
  const order = await page.evaluate(() => [...document.querySelectorAll("#sheet .sizes-slot [data-rank]")].map((b) => b.getBoundingClientRect().top));
  check("F58", "the sizes read top-down, smallest count first", order.every((t, i) => i === 0 || t > order[i - 1]), JSON.stringify(order.map(Math.round)));
  await page.click("#sheet .sizes-slot [data-rank]"); await settle(page, 700);
  const title = await visibleText(page, "#sheetTitle");
  check("F58", "tapping another size opens it in the sheet", title && title !== found.name && !/1 of/.test(await visibleText(page, "#sheet .price-basis")), title);
});

await scenario(["F33", "F34"], "Recent", async (set) => {
  const env = set(await open({}));
  const { page } = env;
  const items = await page.evaluate(async () => [await window.__sfb.db.item(0), await window.__sfb.db.item(1)]);
  await page.evaluate(() => window.__sfb.openRank(0)); await page.waitForSelector("#sheet[open]"); await settle(page, 500);
  await page.keyboard.press("Escape"); await settle(page, 500);
  await page.evaluate(() => window.__sfb.openRank(1)); await page.waitForSelector("#sheet[open]"); await settle(page, 500);
  await page.keyboard.press("Escape"); await settle(page, 600);
  const first = await page.evaluate(() => { const rows = [...document.querySelectorAll("#recentList .row")]; rows.sort((a, b) => a.getBoundingClientRect().top - b.getBoundingClientRect().top); return rows[0]?.querySelector(".name")?.textContent || ""; });
  check("F33", "the newest Recent item is shown first", first && items[1] && first.includes(items[1].name.slice(0, 20)), `first "${first}" newest "${items[1]?.name}"`);
  // a recent saved under an older snapshot with an old price shows today's price
  await page.evaluate((it) => { localStorage.setItem("sfb.recent", JSON.stringify([{ key: `g:${it.upc}`, kind: "exact", title: it.name, priceCents: 1, unit: "each", code: it.upc, id: it.id, rank: null, version: "old-snapshot", at: Date.now() }])); }, items[0]);
  await page.reload({ waitUntil: "domcontentloaded" }); await page.waitForSelector("html[data-ready='1']"); await settle(page, 800);
  const price = await visibleText(page, "#recentList .price");
  const wantPrice = (items[0].priceCents / 100).toLocaleString("en-US", { style: "currency", currency: "USD" });
  check("F34", "a Recent item shows the current price, not the one saved weeks ago", price.startsWith(wantPrice), `shown "${price}" current ${wantPrice}`);
});

await scenario(["F49", "F50", "F51"], "Recent: swipe left to remove, Clear", async (set) => {
  const env = set(await open({}));
  const { page } = env;
  const items = await page.evaluate(async () => [await window.__sfb.db.item(0), await window.__sfb.db.item(1)]);
  await page.evaluate((its) => localStorage.setItem("sfb.recent", JSON.stringify(its.map((it) => ({ key: `g:${it.upc}`, kind: "exact", title: it.name, priceCents: it.priceCents, unit: "each", code: it.upc, id: it.id, rank: it.rank, version: window.__sfb.db.version, at: Date.now() })))), items);
  await page.reload({ waitUntil: "domcontentloaded" }); await page.waitForSelector("html[data-ready='1']"); await settle(page, 800);
  const before = await page.evaluate(() => document.querySelectorAll("#recentList .row").length);
  const box = await page.evaluate(() => { const r = document.querySelector("#recentList .row").getBoundingClientRect(); return { x: r.left + r.width * 0.7, y: r.top + r.height / 2 }; });
  await page.mouse.move(box.x, box.y); await page.mouse.down(); await page.mouse.move(box.x - 60, box.y, { steps: 6 }); await page.mouse.move(box.x - 140, box.y, { steps: 6 }); await page.mouse.up(); await settle(page, 400);
  const revealed = await page.evaluate(() => { const li = document.querySelector("#recentList .swipe[data-open]"); if (!li) return null; const rm = li.querySelector(".swipe-remove").getBoundingClientRect(), row = li.querySelector(".row").getBoundingClientRect(); return { removeRight: rm.right, rowRight: row.right, w: rm.width }; });
  check("F49", "a swipe left on a Recent row uncovers a Remove button of a thumb's width", !!revealed && revealed.rowRight <= revealed.removeRight - revealed.w + 1 && revealed.w >= 44, JSON.stringify(revealed));
  await page.click("#recentList .swipe[data-open] .swipe-remove"); await settle(page, 400);
  const after = await page.evaluate(() => document.querySelectorAll("#recentList .row").length);
  const toastText = await visibleText(page, "#toasts .toast");
  check("F50", "Remove takes the row off the home screen, with an Undo toast", after === before - 1 && /Removed .* from Recent/.test(toastText) && /Undo/.test(toastText), `rows ${before} -> ${after}, toast "${toastText}"`);
  await page.click("#recentClear"); await settle(page, 400);
  const cleared = await page.evaluate(() => ({ rows: document.querySelectorAll("#recentList .row").length, hidden: document.getElementById("recent").hidden, empty: !document.getElementById("homeEmpty").hidden }));
  check("F51", "Clear empties Recent and the home screen shows its empty state", cleared.rows === 0 && cleared.hidden && cleared.empty, JSON.stringify(cleared));
  await page.click("#toasts .toast button"); await settle(page, 400);
  check("F51", "Undo brings the cleared rows back", (await page.evaluate(() => document.querySelectorAll("#recentList .row").length)) === after);
});

await scenario(["F52"], "no page zoom", async (set) => {
  const env = set(await open({}));
  const { page } = env;
  const meta = await page.evaluate(() => document.querySelector('meta[name="viewport"]')?.content || "");
  check("F52", "the viewport pins the scale, so rapid taps or a pinch cannot zoom the home-screen app", /maximum-scale=1/.test(meta) && /user-scalable=no/.test(meta), meta);
  // a browser tab ignores that meta: two quick taps on plain text are swallowed before Safari can zoom
  const swallowed = await page.evaluate(() => new Promise((res) => {
    const h = document.querySelector("#homeEmpty h2, #homeEmpty .h1, #homeEmpty") || document.body;
    const fire = () => { const e = new Event("touchend", { bubbles: true, cancelable: true }); h.dispatchEvent(e); return e.defaultPrevented; };
    const first = fire(); setTimeout(() => res({ first, second: fire() }), 60);
  }));
  check("F52", "the second of two quick taps on plain text is swallowed; the first is not", swallowed.first === false && swallowed.second === true, JSON.stringify(swallowed));
  const onButton = await page.evaluate(() => new Promise((res) => {
    const b = document.getElementById("scanBtn") || document.querySelector("button");
    const fire = () => { const e = new Event("touchend", { bubbles: true, cancelable: true }); b.dispatchEvent(e); return e.defaultPrevented; };
    fire(); setTimeout(() => res(fire()), 60);
  }));
  check("F52", "quick taps on a button are never swallowed", onButton === false);
});

await scenario(["F35"], "tapping the logo", async (set) => {
  const env = set(await open({}));
  const { page } = env;
  let navs = 0;
  page.on("framenavigated", (f) => { if (f === page.mainFrame()) navs++; });
  await page.fill("#q", "peanut"); await settle(page, 400);
  await page.click(".brand"); await settle(page, 700);
  const st = await page.evaluate(() => ({ home: !document.getElementById("home").hidden, q: document.getElementById("q").value }));
  check("F35", "the logo returns home without reloading the app", navs === 0 && st.home && st.q === "", `navigations ${navs} ${JSON.stringify(st)}`);
});

await scenario(["F36"], "status announcements", async (set) => {
  const env = set(await open({}));
  const { page } = env;
  const live = await page.evaluate(() => document.getElementById("statusLive").textContent);
  check("F36", "the announcement does not repeat “Prices”", !/Prices:?\s+Prices/i.test(live), live);
  await env.ctx.setOffline(true); await settle(page, 500);
  const live2 = await page.evaluate(() => document.getElementById("statusLive").textContent);
  check("F36", "going offline is announced", /offline/i.test(live2), live2);
});

for (const [w, h] of [[320, 568], [360, 780], [390, 844]]) {
  await scenario(["F38", "F9b", "F14", "F39", "F41", "C1"], `home screen content ${w}x${h}`, async (set) => {
    const env = set(await open({ w, h }));
    const { page } = env;
    const org = await page.evaluate(() => { const e = document.querySelector("#heroEyebrow > :first-child"); return e ? { h: e.getBoundingClientRect().height, lh: parseFloat(getComputedStyle(e).lineHeight) || 18 } : null; });
    check("F38", `${w}: the food bank's name sits on one line`, org && org.h <= org.lh * 1.25, JSON.stringify(org));
    const names = await page.evaluate(() => [...document.querySelectorAll("#home button")].filter((b) => b.getClientRects().length).map((b) => ({ label: b.getAttribute("aria-label") || "", text: b.innerText.replace(/\s+/g, " ").trim() })));
    const bad = names.filter((n) => n.label && n.text && !n.label.toLowerCase().includes(n.text.split(" ")[0].toLowerCase()));
    check("F9b", `${w}: home buttons are announced with their visible words`, bad.length === 0, JSON.stringify(bad));
    const date = await page.evaluate(() => { const iso = window.__sfb.db.manifest.priceDate; const d = new Date(`${iso}T12:00:00`); return [d.toLocaleDateString(undefined, { month: "short", day: "numeric" }), d.toLocaleDateString(undefined, { month: "long", day: "numeric" })]; });
    const shown = await page.evaluate((ds) => [...document.querySelectorAll("#top, #home")].map((e) => e.innerText).join(" \n ").split(/\n/).filter((line) => ds.some((d) => line.includes(d))).length, date);
    check("F14", `${w}: the price date appears once`, shown === 1, `${shown} lines carry the date`);
    check("F39", `${w}: no name on an unnamed container`, await page.evaluate(() => ![...document.querySelectorAll("div[aria-labelledby], span[aria-labelledby]")].some((e) => !e.getAttribute("role"))));
    const pill = await visibleText(page, "#statusText");
    if (w >= 360) check("F41", `${w}: the pill says the price list's date`, /^Prices /.test(pill), pill);
    const text = await visibleText(page, "#home");
    const casual = ["even offline", "works offline", "common items", "tally is empty", "one moment", "here, even"].filter((p) => text.toLowerCase().includes(p));
    check("C1", `${w}: no sample shortcuts or casual wording on the home screen`, casual.length === 0 && !(await page.evaluate(() => document.getElementById("quick"))), casual.join(", "));
  });
}

await scenario(["F17"], "walkthrough while prices download", async (set) => {
  let release;
  const gate = new Promise((r) => (release = r));
  const env = set(await open({ query: "tour=1", wait: false, routes: [["**/db/files/**", async (route) => { await gate; route.continue(); }]] }));
  const { page } = env;
  await page.waitForSelector("#tour:not([hidden])");
  for (let i = 0; i < 3; i++) { await tourNext(page); await settle(page, 300); }
  const text = await visibleText(page, "#tourText"), spot = await rect(page, "#tourSpot");
  check("F17", "step 4 points at something on screen and its words fit any price state", !!spot && !/this card shows the date/i.test(text), `spot ${fmt(spot)} text "${text}"`);
  release();
});

// ---------------------------------------------------------------- independent review findings (R = code, A = accessibility, D = design)
await scenario(["R1"], "header between 441 and 520px with the tally pill", async (set) => {
  for (const w of [441, 460, 500]) {
    const env = set(await open({ w, h: 900, init: TALLY3 }));
    const { page } = env;
    await page.fill("#q", "peanut"); await settle(page, 500);
    const st = await page.evaluate(() => { const r = (e) => e && e.getClientRects().length ? e.getBoundingClientRect() : null; const wm = r(document.querySelector(".wordmark")), s = r(document.getElementById("status")); return { wm: wm && [wm.left, wm.right], s: s && [s.left, s.right] }; });
    check("R1", `${w}: the wordmark never runs under the status pill`, !st.wm || st.wm[1] <= st.s[0], JSON.stringify(st));
    await env.ctx.close();
  }
});

await scenario(["R2"], "Recent after a refresh changes an entry's kind", async (set) => {
  const env = set(await open({}));
  const { page } = env;
  const it = await page.evaluate(async () => window.__sfb.db.item(2));
  await page.evaluate((it) => localStorage.setItem("sfb.recent", JSON.stringify([{ key: `v:${it.upc}`, kind: "live", title: it.name, priceCents: 1, unit: "each", code: it.upc, id: null, rank: null, version: "old", at: Date.now() }])), it);
  await page.reload({ waitUntil: "domcontentloaded" }); await page.waitForSelector("html[data-ready='1']"); await settle(page, 800);
  await page.evaluate((c) => window.__sfb.openCode(c, { source: "recent" }), it.upc); await page.waitForSelector("#sheet[open]"); await settle(page, 400);
  await page.keyboard.press("Escape"); await settle(page, 600);
  const n = await page.evaluate(() => document.querySelectorAll("#recentList .row").length);
  check("R2", "reopening a refreshed Recent item leaves one row, not two", n === 1, `${n} rows`);
});

await scenario(["R4"], "walkthrough: a tap on the spotlit search box", async (set) => {
  const env = set(await open({ query: "tour=1" }));
  const { page } = env;
  await page.waitForSelector("#tour:not([hidden])"); await settle(page, 400);
  const f = await rect(page, "#searchForm");
  await page.mouse.click(f.l + 40, f.t + f.h / 2); await settle(page, 600);
  const st = await page.evaluate(() => ({ focus: document.activeElement?.id, tour: !document.getElementById("tour").hidden, modal: history.state?.modal || null }));
  check("R4", "the search box has the focus in the same tap and the walkthrough is gone", st.focus === "q" && !st.tour && st.modal !== "tour", JSON.stringify(st));
});

await scenario(["R5"], "search worker failure before the prices open", async (set) => {
  let release;
  const gate = new Promise((r) => (release = r));
  const env = set(await open({ wait: false, routes: [["**/db/files/**", async (route) => { await gate; route.continue().catch(() => {}); }]] }));
  const { page } = env;
  await settle(page, 1200);
  await page.evaluate(() => window.__sfb.db.worker.onerror({ message: "worker crashed" }));
  await settle(page, 300);
  const st = await page.evaluate(() => ({ pill: document.getElementById("status").dataset.state, card: document.getElementById("readyCard").dataset.tone }));
  check("R5", "the pill and card say the price list could not be opened", st.pill === "error" && st.card === "problem", JSON.stringify(st));
  release();
});

await scenario(["R6", "R7"], "browser too old: Settings", async (set) => {
  let dbRequests = 0;
  const env = set(await open({ init: { fn: () => { delete window.DecompressionStream; } }, wait: false, routes: [["**/db/**", (route) => { dbRequests++; route.continue(); }]] }));
  const { page } = env;
  await settle(page, 800);
  await page.click("#settingsBtn"); await page.waitForSelector("#settings[open]"); await settle(page, 600);
  const sub = await visibleText(page, "#settings .data-sub");
  check("R7", "Settings explains it once", (sub.match(/update/gi) || []).length <= 2 && !/Details:/.test(sub), sub);
  await page.click("#settings [data-act=update]"); await settle(page, 1500);
  check("R6", "Check for new prices downloads nothing on a browser that cannot unpack it", dbRequests === 0, `${dbRequests} requests`);
});

await scenario(["R9", "A2"], "keyboard flow: type a code, Enter, then Tab", async (set) => {
  const env = set(await open({}));
  const { page } = env;
  await page.click("#q"); await page.keyboard.type("201234928751"); await page.keyboard.press("Enter");
  await page.waitForSelector("#sheet[open]"); await settle(page, 600);
  // the sheet itself has the focus when it opens, never "Add to tally" (K1): the rings stay off, on the sheet too
  const st = await page.evaluate(() => { const b = document.querySelector("#sheet [data-act=add]"), a = document.activeElement; return { kbd: document.documentElement.hasAttribute("data-kbd"), focused: a?.id || a?.tagName, outline: a && getComputedStyle(a).outlineStyle, label: b?.getAttribute("aria-label") }; });
  check("R9", "typing and the keyboard's Go key do not turn the focus rings on (a phone)", !st.kbd && st.focused === "sheet" && st.outline === "none", JSON.stringify(st));
  check("A2", "the Add button's name is its visible words", !st.label, JSON.stringify(st));
  await page.keyboard.press("Tab"); await settle(page, 200);
  const t = await page.evaluate(() => ({ kbd: document.documentElement.hasAttribute("data-kbd"), outline: getComputedStyle(document.activeElement).outlineStyle, on: document.activeElement?.dataset?.act || document.activeElement?.tagName }));
  check("R9", "Tab turns them on: the focused control is ringed", t.kbd && t.outline !== "none", JSON.stringify(t));
});

await scenario(["V1"], "Add to tally: the confirmation outlives the sheet", async (set) => {
  const env = set(await open({}));
  const { page } = env;
  await page.evaluate(() => window.__sfb.openRank(0)); await page.waitForSelector("#sheet[open]"); await settle(page, 500);
  await page.click("#sheet [data-act=add]"); await settle(page, 700);
  const t = await rect(page, "#toasts .toast"), txt = await visibleText(page, "#toasts .toast");
  check("V1", "the Added toast with Undo is on screen after the sheet closed", !!t && /Added/.test(txt) && /Undo/.test(txt), `${fmt(t)} "${txt}"`);
  await page.click("#toasts .toast button"); await settle(page, 300);
  check("V1", "Undo takes the line back out", (await page.evaluate(() => JSON.parse(localStorage.getItem("sfb.tally") || "[]").length)) === 0);
});

await scenario(["V2", "V4"], "tally: toasts in the sheet", async (set) => {
  const env = set(await open({ init: TALLY3 }));
  const { page } = env;
  await page.click("#tallyCard"); await page.waitForSelector("#tallySheet[open]"); await settle(page, 700);
  await page.locator("#tallySheet [data-remove]").first().click(); await settle(page, 300);
  await page.locator("#tallySheet [data-remove]").first().click(); await settle(page, 300);
  const x = await rect(page, "#tallySheet .x-btn"), toasts = await page.evaluate(() => [...document.querySelectorAll("#tallySheet .toasts-dlg .toast")].map((t) => { const r = t.getBoundingClientRect(); return { t: r.top, b: r.bottom, l: r.left, r: r.right }; }));
  check("V4", "toasts in a sheet leave its close button clear", toasts.length > 0 && toasts.every((r) => !overlap(r, x)), `${toasts.length} toasts, close ${fmt(x)}`);
  check("V4", "both removals keep their Undo", toasts.length === 2, `${toasts.length} toasts`);
  for (const b of await page.$$("#tallySheet .toasts-dlg .toast button")) await b.click();
  await settle(page, 300);
  check("V4", "both lines come back", (await page.evaluate(() => JSON.parse(localStorage.getItem("sfb.tally")).length)) === 3);
  await page.click("#tallySheet [data-act=clear]"); await settle(page, 200);
  await page.click("#tallySheet [data-act=clear-yes]"); await settle(page, 800);
  const txt = await visibleText(page, "#toasts");
  check("V2", "Tally cleared is shown after the sheet closed", /Tally cleared/.test(txt), `"${txt}"`);
});

await scenario(["V3"], "Settings: Check for new prices", async (set) => {
  const env = set(await open({}));
  const { page } = env;
  await page.click("#settingsBtn"); await page.waitForSelector("#settings[open]"); await settle(page, 600);
  await page.focus("#settings [data-act=update]"); await page.keyboard.press("Enter"); await settle(page, 1500);
  const st = await page.evaluate(() => ({ toast: [...document.querySelectorAll("#settings .toasts-dlg .toast")].map((t) => t.textContent).join(" | "), focus: document.activeElement?.dataset?.act || document.activeElement?.tagName }));
  check("V3", "the result toast stays and the focus stays on the button", /up to date|price list/i.test(st.toast) && st.focus === "update", JSON.stringify(st));
});

// <html data-theme> carries the chosen theme, and the Settings tap handler looked for the nearest [data-theme] from the
// tap: with Light or Dark chosen that was the page itself, so every other control in the sheet went dead (owner's
// iPhone, 2026-10-23: the live-check switch would not move until System was chosen again).
await scenario(["F69"], "Settings: the switches and buttons still answer while Light or Dark is chosen", async (set) => {
  const env = set(await open({}));
  const { page } = env;
  await page.click("#settingsBtn"); await page.waitForSelector("#settings[open]"); await settle(page, 600);
  const sw = '#settings [data-pref="haptics"]';
  const state = () => page.evaluate((sel) => ({ theme: document.documentElement.dataset.theme || "auto", aria: document.querySelector(sel)?.getAttribute("aria-checked"), stored: JSON.parse(localStorage.getItem("sfb.prefs") || "{}").haptics ?? true, pressed: document.querySelector("#settings [data-theme][aria-pressed=true]")?.dataset.theme }), sw);
  await page.click(sw); await settle(page, 200);
  const a = await state();
  check("F69", "System: the switch moves", a.aria === "false" && a.stored === false, JSON.stringify(a));
  await page.click('#settings [data-theme="dark"]'); await settle(page, 400);
  await page.click(sw); await settle(page, 200);
  const b = await state();
  check("F69", "Dark: the switch moves and is stored", b.theme === "dark" && b.aria === "true" && b.stored === true && b.pressed === "dark", JSON.stringify(b));
  await page.click("#settings [data-act=update]"); await settle(page, 1500);
  const toast = await visibleText(page, "#settings .toasts-dlg");
  check("F69", "Dark: Check for new prices still checks", /up to date|price list/i.test(toast), toast);
  await page.click('#settings [data-theme="light"]'); await settle(page, 400);
  await page.click(sw); await settle(page, 200);
  const c = await state();
  check("F69", "Light: the switch moves and is stored", c.theme === "light" && c.aria === "false" && c.stored === false && c.pressed === "light", JSON.stringify(c));
  await page.click('#settings [data-theme="auto"]'); await settle(page, 300);
  check("F69", "System again: the page carries no theme attribute", (await state()).theme === "auto");
});

// The result toast of Check for new prices blinked: the re-render that follows the check took the sheet's toast
// region out and put it back, which restarts the entry animation of every toast in it (owner's iPhone, 2026-10-23).
await scenario(["F70"], "Settings: the result toast of Check for new prices shows once, without a blink", async (set) => {
  const env = set(await open({}));
  const { page } = env;
  await page.click("#settingsBtn"); await page.waitForSelector("#settings[open]"); await settle(page, 600);
  await page.evaluate(() => { window.__hostMoves = 0; new MutationObserver((ms) => { for (const m of ms) if ([...m.removedNodes].some((n) => n.classList?.contains("toasts-dlg"))) window.__hostMoves++; }).observe(document.getElementById("settings"), { childList: true }); });
  await page.click("#settings [data-act=update]"); await settle(page, 1500);
  const st = await page.evaluate(() => { const t = document.querySelector("#settings .toasts-dlg .toast"); const a = t?.getAnimations()[0]; return { moves: window.__hostMoves, toasts: document.querySelectorAll("#settings .toasts-dlg .toast").length, text: t?.textContent, anim: a ? { state: a.playState, t: Math.round(a.currentTime) } : null, host: document.getElementById("settings").firstElementChild?.className }; });
  check("F70", "the toast region stays in place through the re-render, so the toast animates in once", st.moves === 0 && st.toasts === 1 && /up to date|price list/i.test(st.text || "") && st.host === "toasts-dlg" && (!st.anim || st.anim.state === "finished"), JSON.stringify(st));
});

await scenario(["V6"], "result sheet in phone landscape shows the item and the button together", async (set) => {
  const env = set(await open({ w: 844, h: 390 }));
  const { page } = env;
  await page.evaluate(() => window.__sfb.openRank(0)); await page.waitForSelector("#sheet[open]"); await settle(page, 800);
  const t = await rect(page, "#sheetTitle"), add = await rect(page, "#sheet [data-act=add]"), v = await vp(page);
  check("V6", "the item's title and Add to tally are both on screen and apart", inside(t, v) && inside(add, v) && !overlap(t, add), `title ${fmt(t)} add ${fmt(add)}`);
});

await scenario(["V8"], "no results shown once", async (set) => {
  const env = set(await open({}));
  const { page } = env;
  await page.fill("#q", "zzqqxx"); await settle(page, 600);
  const n = await page.evaluate(() => (document.getElementById("results").innerText.match(/No results/g) || []).length);
  check("V8", "the message appears once on screen", n === 1, `${n} times`);
});

await scenario(["A3"], "Update now keeps the focus", async (set) => {
  const env = set(await open({ clock: Date.now() + 60 * DAY }));
  const { page } = env;
  await page.waitForSelector("#stale:not([hidden])");
  await page.focus("#stale [data-act=update]"); await page.keyboard.press("Enter"); await settle(page, 300);
  const st = await page.evaluate(() => ({ act: document.activeElement?.dataset?.act || document.activeElement?.tagName }));
  check("A3", "the focus stays on the banner's button while it checks", st.act === "update", JSON.stringify(st));
});

await scenario(["A6", "D4", "Q1"], "results: announcements and the meta line", async (set) => {
  const env = set(await open({}));
  const { page } = env;
  await page.fill("#q", "zzqqxx"); await settle(page, 1100);
  check("A6", "no results is announced", /No results/.test(await page.evaluate(() => document.getElementById("resultsLive").textContent)));
  await page.fill("#q", "corn 99 oz"); await settle(page, 900);
  const m = await rect(page, "#resultsMeta"), r = await rect(page, "#results");
  check("D4", "the closest-match line is not clipped by the dock", m && r && m.b <= r.b + 0.5, `meta bottom ${m?.b} results bottom ${r?.b}`);
  // a misspelled word: the line names the word typed and the word searched in its place, and the results are for that word
  await page.fill("#q", "cherios"); await settle(page, 1100);
  const sp = await page.evaluate(() => ({ meta: document.getElementById("resultsMeta").textContent, first: document.querySelector("#list .row")?.textContent || "", live: document.getElementById("resultsLive").textContent }));
  check("Q1", "a corrected spelling names both words: what was typed and what was searched", /“cherios” corrected to “cheerios”/.test(sp.meta) && /cheerios/i.test(sp.first), `${sp.meta} | ${sp.first.slice(0, 60)}`);
  const m2 = await rect(page, "#resultsMeta"), r2 = await rect(page, "#results");
  check("Q1", "the line fits above the dock and is announced with the count", m2 && r2 && m2.b <= r2.b + 0.5 && /“cherios” corrected to “cheerios”/.test(sp.live), `meta bottom ${m2?.b} results bottom ${r2?.b} | ${sp.live}`);
});

for (const [w, h] of [[320, 568], [390, 844]]) {
  await scenario(["D1", "D2"], `settings ${w}x${h}`, async (set) => {
    const env = set(await open({ w, h }));
    const { page } = env;
    await page.click("#settingsBtn"); await page.waitForSelector("#settings[open]"); await settle(page, 700);
    const o = await page.evaluate(() => { const i = document.querySelector("#settings .sheet-inner"); return i.scrollWidth - i.clientWidth; });
    check("D1", `${w}: Settings never scrolls sideways`, o <= 0, `overflow ${o}px`);
    await page.evaluate(() => { document.querySelector("#settings .sheet-inner").scrollTop = 400; }); await settle(page, 200);
    const x = await rect(page, "#settings .x-btn"), sh = await rect(page, "#settings");
    check("D2", `${w}: the close button stays in view while Settings scrolls`, x && sh && x.t >= sh.t - 0.5 && x.b <= sh.b, `x ${fmt(x)} sheet ${fmt(sh)}`);
  });
}

await scenario(["D3", "D16"], "result sheet in phone landscape", async (set) => {
  const env = set(await open({ w: 844, h: 390 }));
  const { page } = env;
  const idx = await page.evaluate(async () => { for (let i = 0; i < 200; i++) { const it = await window.__sfb.db.item(i); if (it && it.priceCents < 100) return i; } return 0; });
  await page.evaluate((i) => window.__sfb.openRank(i), idx); await page.waitForSelector("#sheet[open]"); await settle(page, 800);
  const add = await rect(page, "#sheet [data-act=add]"), v = await vp(page);
  check("D3", "Add to tally is on screen without scrolling the sheet", inside(add, v), `add ${fmt(add)}`);
  check("D16", "a price under $1 is one size (no small cents)", await page.evaluate(() => !document.querySelector("#sheet .price-big .cents")));
});

// ---------------------------------------------------------------- the date of a price (2026-12-22)
// A department that was not crawled for the price list is carried over from an earlier one. Its items say which day
// their price was last updated, in the note and in the line under the price; an older pack that states no such date
// keeps the undated sentence. The fixture carries one department over (tools/make_fixture.py CARRIED_DEPT).
const longDate = (page, iso) => page.evaluate((d) => new Date(`${d}T12:00:00`).toLocaleDateString(undefined, { month: "long", day: "numeric", year: "numeric" }), iso);
const midDate = (page, iso) => page.evaluate((d) => new Date(`${d}T12:00:00`).toLocaleDateString(undefined, { month: "short", day: "numeric", year: "numeric" }), iso);
/** The first shard with carried-over rows, once it is open: { si, id, name, date, list } (null when the pack has none). */
const carriedShard = async (page) => {
  await page.waitForFunction(() => { const db = window.__sfb.db, sh = db.manifest?.shards?.find((s) => s.carried); return !sh || db.stats?.shards?.includes(sh.id); }, null, { timeout: 30000 });
  return page.evaluate(() => { const m = window.__sfb.db.manifest, si = m.shards.findIndex((s) => s.carried); return si < 0 ? null : { si, id: m.shards[si].id, name: m.shards[si].name, date: m.shards[si].carried.date, list: m.priceDate }; });
};
/** Settings' list of price dates: [{ date, old (the age in words, when old enough for the banner), age, depts }]. */
const settingsDates = (page) => page.evaluate(() => [...document.querySelectorAll("#settings .data-dates li")].map((li) => ({ date: li.querySelector(".dd-date").firstChild.textContent.trim(), old: li.querySelector(".dd-date small")?.textContent.trim() || "", age: li.dataset.age, depts: li.querySelector(".dd-depts").textContent.trim() })));
const sheetDates = (page) => page.evaluate(() => ({ line: document.getElementById("sheetPriceNote")?.innerText.replace(/\s+/g, " ").trim() || "", notes: document.getElementById("sheetNotes")?.innerText.replace(/\s+/g, " ").trim() || "" }));
await scenario(["PD1"], "a carried-over item says which day its price was last updated", async (set) => {
  const env = set(await open());
  const { page } = env;
  const sh = await carriedShard(page);
  check("PD1", "the fixture carries one department over, dated before the price list", !!sh && sh.date < sh.list, JSON.stringify(sh));
  if (!sh) return;
  const [dLong, dMid, listLong, listMid] = [await longDate(page, sh.date), await midDate(page, sh.date), await longDate(page, sh.list), await midDate(page, sh.list)];
  await page.evaluate((r) => window.__sfb.openRank(r), sh.si * 16777216); await page.waitForSelector("#sheet[open]"); await settle(page, 600);
  const old = await sheetDates(page);
  check("PD1", "the note names the update the department was not part of and the day its price was last updated", old.notes.includes(`was not part of the ${listLong} update. Its price was last updated on ${dLong}.`) && !/previous price list/.test(old.notes), old.notes.slice(0, 200));
  check("PD1", "the line under the price carries that day, not the price list's", old.line.includes(`Updated ${dMid}`) && !old.line.includes(listMid), old.line);
  const v = await vp(page), add = await rect(page, "#sheet [data-act=add]");
  check("PD1", "with the note the primary action is still on screen", inside(add, v), `add ${fmt(add)}`);
  await page.click("#sheet .x-btn"); await settle(page, 500);
  // an item of a department that was crawled for this list keeps the list's date and has no such note
  await page.evaluate(() => window.__sfb.openRank(0)); await page.waitForSelector("#sheet[open]"); await settle(page, 600);
  const fresh = await sheetDates(page);
  check("PD1", "an item crawled for this list shows the list's date and no carried-over note", fresh.line.includes(`Updated ${listMid}`) && !/last updated on|previous price list/.test(fresh.notes), `${fresh.line} | ${fresh.notes.slice(0, 80)}`);
  await page.click("#sheet .x-btn"); await settle(page, 500);
  // Settings and the tally state the older date beside the list's own
  await page.click("#settingsBtn"); await page.waitForSelector("#settings[open]"); await settle(page, 500);
  // (since 2026-12-23 a list of dates, newest first, each with its departments: V-W1)
  const note = await visibleText(page, "#settings [data-note=carried]");
  const rows = await settingsDates(page);
  check("PD1", "Settings lists the dates the prices are from, the list's own first, each with its departments", rows.length === 2 && rows[0].date === listMid && rows[1].date === dMid && rows[1].depts.includes(sh.name) && !rows[0].depts.includes(sh.name), note);
  check("V-W1", "a date too recent for the banner carries no age; the card's title is the date the header shows", rows.every((r) => r.age === "fresh" && !r.old) && (await visibleText(page, "#settings .data-title")) === `Prices from ${listMid}`, JSON.stringify(rows));
  await page.click("#settings .x-btn"); await settle(page, 500);
  await page.click("#tallyCard"); await page.waitForSelector("#tallySheet[open]"); await settle(page, 500);
  const fine = await visibleText(page, "#tallySheet .fine");
  check("PD1", "the tally says which date the other departments' prices are from", fine.includes(`price list updated ${listLong}.`) && fine.includes(`Departments not in that update use prices from ${dLong}.`), fine);
});
await scenario(["PD3"], "an item Walmart no longer prices itself says so and shows the day of its last Walmart price", async (set) => {
  const env = set(await open());
  const { page } = env;
  // the fixture keeps two Food rows at their last Walmart price (tools/make_fixture.py); Food itself was crawled for the list
  const at = await page.evaluate(async () => {
    const db = window.__sfb.db, m = db.manifest, si = m.shards.findIndex((s) => s.id === "food");
    for (let r = 0; r < m.shards[si].items; r++) { const it = await db.item(si * 16777216 + r); if (it?.pricedOn) return { rank: it.rank, day: it.pricedOn, list: m.priceDate, shardDate: m.shards[si].carried?.date || null, name: it.name }; }
    return null;
  });
  check("PD3", "the fixture has such an item, dated before the price list, in a department that was crawled for it", !!at && at.day < at.list && at.shardDate === null, JSON.stringify(at));
  if (!at) return;
  const [dLong, dMid, listLong, listMid] = [await longDate(page, at.day), await midDate(page, at.day), await longDate(page, at.list), await midDate(page, at.list)];
  await page.evaluate((r) => window.__sfb.openRank(r), at.rank); await page.waitForSelector("#sheet[open]"); await settle(page, 600);
  const sheet = await sheetDates(page);
  check("PD3", "the note says Walmart had no price of its own at the update and names the day of the price shown", sheet.notes.includes(`Walmart had no price of its own for this item at the ${listLong} update. Its price was last updated on ${dLong}.`) && !/department was not part|previous price list/.test(sheet.notes), sheet.notes.slice(0, 220));
  check("PD3", "the line under the price carries that day, not the price list's", sheet.line.includes(`Updated ${dMid}`) && !sheet.line.includes(listMid), sheet.line);
  const v = await vp(page), add = await rect(page, "#sheet [data-act=add]");
  check("PD3", "with the note the primary action is still on screen", inside(add, v), `add ${fmt(add)}`);
  await page.click("#sheet .x-btn"); await settle(page, 500);
  // Settings speaks of departments only: one item's older price does not make its department "not part of the update"
  await page.click("#settingsBtn"); await page.waitForSelector("#settings[open]"); await settle(page, 500);
  const rows = await settingsDates(page);
  check("PD3", "Settings does not list Food among the departments that were not part of the update", rows.length > 0 && rows.slice(1).every((r) => !/\bFood\b/.test(r.depts)) && /\bFood\b/.test(rows[0].depts), JSON.stringify(rows));
});

// ---- review of 2026-12-23 (docs/UI-AUDIT.md, ids V-…)
// V-P1: a list published department by department (2026-12-22) carries the others over. The list of 2026-12-23 repriced
// Pets alone; the header said "Prices Dec 23" with a green dot over food prices from October 13, and no banner came.
const isoDay = (ms) => new Date(ms).toISOString().slice(0, 10);
const partialList = (daysOld, pick = (sh) => sh.id === "food") => async (route) => {
  const res = await route.fetch(); const m = await res.json();
  const day = isoDay(Date.parse(`${m.priceDate}T12:00:00Z`) - daysOld * DAY);
  for (const sh of m.shards || []) if (pick(sh)) sh.carried = { date: day, items: sh.items, depts: sh.depts?.length ? sh.depts : [sh.name] };
  await route.fulfill({ response: res, json: m });
};
for (const [daysOld, level, dot, headline] of [[71, "red", "stale", "Some prices may be out of date"], [45, "amber", "aging", "Some prices are 45 days old"]]) {
  await scenario(["V-P1"], `a new list that carries the food prices over from ${daysOld} days before goes by the food prices' date`, async (set) => {
    const env = set(await open({ scheme: "dark", routes: [["**/db/*/manifest.json", partialList(daysOld)]] }));
    const { page } = env;
    const at = await page.evaluate(() => { const m = window.__sfb.db.manifest, f = m.shards.find((s) => s.id === "food"); return { list: m.priceDate, old: f.carried.date, name: f.name }; });
    await page.clock.install({ time: new Date(`${at.list}T15:00:00`) }).catch(() => {});
    await page.evaluate(() => { document.dispatchEvent(new Event("visibilitychange")); window.dispatchEvent(new Event("online")); }); await settle(page, 700);
    const short = (iso) => page.evaluate((d) => new Date(`${d}T12:00:00`).toLocaleDateString(undefined, { month: "short", day: "numeric" }), iso);
    const [oldShort, listShort, oldMid, listMid] = [await short(at.old), await short(at.list), await midDate(page, at.old), await midDate(page, at.list)];
    const got = await page.evaluate(() => ({ pill: document.getElementById("statusText").innerText.trim(), state: document.getElementById("status").dataset.state, banner: (() => { const b = document.getElementById("stale"); return b.hidden ? null : { level: b.dataset.level, text: b.innerText.replace(/\s+/g, " ").trim() }; })() }));
    check("V-P1", "the header shows the day the food prices are from, not the list's own", got.pill.includes(oldShort) && !got.pill.includes(listShort), JSON.stringify(got));
    check("V-P1", `the banner comes (${level}) and speaks of some prices, naming the department and its day`, got.banner?.level === level && got.banner.text.startsWith(headline) && got.banner.text.includes(`${at.name} from ${oldMid}`) && (level !== "red" || got.banner.text.includes(`${daysOld} days ago`)), JSON.stringify(got.banner));
    await page.click("#settingsBtn"); await page.waitForSelector("#settings[open]"); await settle(page, 500);
    const rows = await settingsDates(page), title = await visibleText(page, "#settings .data-title");
    const head = await page.evaluate(() => { const h = document.querySelector("#settings .data-head"); return { cls: h.className, icon: h.querySelector("use")?.getAttribute("href") }; });
    check("V-P1", "Settings is titled by that day and no longer shows a green tick over it", title === `Prices from ${oldMid}` && head.icon === "#i-clock" && / data-head--(old|warn)/.test(head.cls), `${title} ${JSON.stringify(head)}`);
    const oldRow = rows.find((r) => r.date === oldMid);
    check("V-W1", "the list of dates marks the old one with its age in words", rows[0]?.date === listMid && !rows[0].old && oldRow?.old === `${daysOld} days old` && oldRow.age === level && oldRow.depts.includes(at.name), JSON.stringify(rows));
    const colour = await page.evaluate(() => { const li = [...document.querySelectorAll("#settings .data-dates li")].find((x) => x.dataset.age !== "fresh"); const sm = li.querySelector(".dd-date small"); return { c: getComputedStyle(sm).color, ink: getComputedStyle(li.querySelector(".dd-depts")).color }; });
    check("V-W1", "... and in the banner's colour, not the body text's", colour.c !== colour.ink, JSON.stringify(colour));
  });
}
await scenario(["V-P6"], "an item carried over on the day the header already shows has no note of its own", async (set) => {
  // the food prices are from the same earlier day as the fixture's carried-over department: the header shows that day,
  // so a note on every such item ("was not part of the update … last updated on …") would only repeat it
  const sameDay = async (route) => { const res = await route.fetch(); const m = await res.json(); const day = m.shards.find((x) => x.carried).carried.date; for (const sh of m.shards) if (sh.id === "food") sh.carried = { date: day, items: sh.items, depts: [sh.name] }; await route.fulfill({ response: res, json: m }); };
  const env = set(await open({ routes: [["**/db/*/manifest.json", sameDay]] }));
  const { page } = env;
  await carriedShard(page);
  // the department the fixture itself carries over (its rows carry the flag), not Food, which only the manifest dates here
  const sh = await page.evaluate(() => { const m = window.__sfb.db.manifest, si = m.shards.findIndex((x) => x.carried && x.id !== "food"); return { si, date: m.shards[si].carried.date, id: m.shards[si].id }; });
  await page.waitForFunction((id) => window.__sfb.db.stats?.shards?.includes(id), sh.id, { timeout: 30000 });
  const dMid = await midDate(page, sh.date);
  const pill = await page.evaluate(() => document.getElementById("statusText").innerText.trim());
  await page.evaluate((r) => window.__sfb.openRank(r), sh.si * 16777216); await page.waitForSelector("#sheet[open]"); await settle(page, 600);
  const sheet = await sheetDates(page);
  check("V-P6", "it says that day under its price and nothing about the update", sheet.line.includes(`Updated ${dMid}`) && !/was not part of|last updated on|previous price list/.test(sheet.notes) && pill.includes(dMid.replace(/, \d{4}$/, "")), `${pill} | ${sheet.line} | ${sheet.notes.slice(0, 120)}`);
});
await scenario(["V-P1"], "a sliver of the essentials carried over does not date the whole list", async (set) => {
  // under 5% of the food-and-essentials items: the header stays on the list's date (those items say their own)
  const env = set(await open({ routes: [["**/db/*/manifest.json", async (route) => { const res = await route.fetch(); const m = await res.json(); const core = m.shards.filter((s) => s.tier !== "more"); const small = core.slice().sort((a, b) => a.items - b.items)[0];
    const total = core.reduce((n, s) => n + s.items, 0); small.carried = { date: isoDay(Date.parse(`${m.priceDate}T12:00:00Z`) - 80 * DAY), items: Math.max(1, Math.min(small.items, Math.floor(total * 0.04))), depts: [small.name] }; await route.fulfill({ response: res, json: m }); }]] }));
  const { page } = env;
  const got = await page.evaluate(() => { const m = window.__sfb.db.manifest, d = new Date(`${m.priceDate}T12:00:00`); return { pill: document.getElementById("statusText").innerText.trim(), want: d.toLocaleDateString(undefined, { month: "short", day: "numeric" }), carried: m.shards.filter((s) => s.carried).map((s) => `${s.id} ${s.carried.items}/${s.items}`) }; });
  check("V-P1", "the header keeps the list's date", got.pill.includes(got.want), JSON.stringify(got));
});

await scenario(["V-G1", "V-G4", "V-G5", "V-G9", "V-D1"], "dark: the halo is tight, a sheet's backdrop is a plain dim, strips are solid, switches read on and off", async (set) => {
  const env = set(await open({ scheme: "dark" }));
  const { page } = env;
  await page.fill("#q", "great value"); await page.waitForSelector("#list .row"); await settle(page, 600);
  const meta = await page.evaluate(() => { const m = document.getElementById("resultsMeta"), cs = getComputedStyle(m); return { bg: cs.backgroundColor, blur: cs.backdropFilter || cs.webkitBackdropFilter || "none", bodyBg: getComputedStyle(document.body).backgroundColor, scheme: getComputedStyle(document.documentElement).colorScheme, bar: getComputedStyle(document.documentElement).scrollbarColor }; });
  const alpha = (c) => { const m = /rgba?\(([^)]+)\)|oklch\(([^)]+)\)|color\(([^)]+)\)/.exec(c); const parts = (m?.[1] || m?.[2] || m?.[3] || "").split(/[\s,/]+/).filter(Boolean); return /\//.test(c) || (c.startsWith("rgba") && parts.length === 4) ? Number(parts[parts.length - 1]) : 1; };
  check("V-G5", "the count line over the results is solid: no row ghosts through it, and nothing is blurred behind it", alpha(meta.bg) === 1 && /none/.test(meta.blur), JSON.stringify(meta));
  check("V-D1", "the page tells the browser it is dark, and its scrollbar takes the page's colours", /dark/.test(meta.scheme) && meta.bar && meta.bar !== "auto", JSON.stringify(meta));
  await page.click("#list .row"); await page.waitForSelector("#sheet[open]"); await settle(page, 700);
  const sheet = await page.evaluate(() => { const d = document.getElementById("sheet"), b = getComputedStyle(d, "::backdrop"), add = document.querySelector("#sheet [data-act=add]"), cs = getComputedStyle(add);
    // the widest blur radius among the button's outer shadows, in px
    const outer = cs.boxShadow.split(/,(?![^(]*\))/).filter((x) => !/inset/.test(x)).map((x) => (x.replace(/(rgba?|oklch|oklab|color|color-mix)\([^)]*(\([^)]*\)[^)]*)*\)/g, "").match(/-?[\d.]+px/g) || []).map(parseFloat));
    return { backdrop: b.backgroundColor, blur: b.backdropFilter || b.webkitBackdropFilter || "none", halo: Math.max(0, ...outer.map((v) => (v[2] || 0) + (v[3] || 0))), shadow: cs.boxShadow.slice(0, 200) }; });
  check("V-G4", "the backdrop behind a sheet is a plain dim with no blur", /none/.test(sheet.blur) && alpha(sheet.backdrop) >= 0.6, JSON.stringify(sheet));
  check("V-G1", "the halo on Add to tally reaches at most 10 px past its edge (it was 24)", sheet.halo > 0 && sheet.halo <= 10, `${sheet.halo}px · ${sheet.shadow}`);
  await page.click("#sheet [data-act=add]"); await settle(page, 600);
  await page.click("#settingsBtn"); await page.waitForSelector("#settings[open]"); await settle(page, 500);
  const sw = await page.evaluate(() => { const lum = (c) => { const k = document.createElement("canvas").getContext("2d"); k.fillStyle = c; k.fillRect(0, 0, 1, 1); const [r, g, b] = k.getImageData(0, 0, 1, 1).data; const f = (v) => { v /= 255; return v <= 0.03928 ? v / 12.92 : ((v + 0.055) / 1.055) ** 2.4; }; return 0.2126 * f(r) + 0.7152 * f(g) + 0.0722 * f(b); };
    const ratio = (a, b) => { const [x, y] = [lum(a), lum(b)].sort((p, q) => q - p); return Math.round(((x + 0.05) / (y + 0.05)) * 10) / 10; };
    const still = document.createElement("style"); still.textContent = "#settings .switch, #settings .switch::after { transition: none !important; }"; document.head.appendChild(still);
    const panel = getComputedStyle(document.getElementById("settings")).backgroundColor, out = [];
    // each switch as it is, and as it would be the other way round
    for (const b of document.querySelectorAll("#settings .switch")) for (const on of ["true", "false"]) { const was = b.getAttribute("aria-checked"); b.setAttribute("aria-checked", on); const t = getComputedStyle(b), k = getComputedStyle(b, "::after");
      out.push({ name: b.getAttribute("aria-label"), on, track: ratio(t.backgroundColor, panel), knob: ratio(k.backgroundColor, t.backgroundColor), glow: /0px 0px (1[2-9]|[2-9]\d)px/.test(t.boxShadow) }); b.setAttribute("aria-checked", was); }
    still.remove();
    return out; });
  check("V-G9", "every switch, on or off, stands 3:1 off the panel and its knob 3:1 off its track, with no glow", sw.length >= 2 && sw.every((x) => x.track >= 3 && x.knob >= 3 && !x.glow), JSON.stringify(sw));
});

await scenario(["V-P10", "V-P14", "V-C3", "V-S9", "V-S6"], "the tally's total stays in reach, Undo stays long enough, a wrong number says why", async (set) => {
  const env = set(await open({ query: "tour=0" }));
  const { page } = env; const v = page.viewportSize(), vp = { w: v.width, h: v.height };
  // twelve different items: more lines than the sheet shows at once
  for (let r = 0; r < 12; r++) { await page.evaluate((x) => window.__sfb.openRank(x), r); await page.waitForSelector("#sheet[open]"); await settle(page, 250); await page.click("#sheet [data-act=add]"); await settle(page, 350); }
  const t0 = Date.now();
  await settle(page, 5200);
  const undoAt5 = await page.evaluate(() => [...document.querySelectorAll(".toast button")].some((b) => /undo/i.test(b.innerText)));
  check("V-P14", "five seconds after an add its Undo is still there (it left after four)", undoAt5, `${Date.now() - t0} ms`);
  await page.click("#tallyCard"); await page.waitForSelector("#tallySheet[open]"); await settle(page, 600);
  const foot = () => page.evaluate(() => { const box = (e) => { if (!e) return null; const q = e.getBoundingClientRect(); return { l: q.left, t: q.top, r: q.right, b: q.bottom }; }; const sc = document.querySelector("#tallySheet .sheet-inner"); return { total: box(document.querySelector("#tallySheet .tally-total-row b")), share: box(document.querySelector("#tallySheet [data-act=share]")), clear: box(document.querySelector("#tallySheet [data-act=clear]")), scrolls: sc.scrollHeight - sc.clientHeight, top: sc.scrollTop, lines: document.querySelectorAll("#tallySheet .tally-list li").length }; });
  const first = await foot();
  check("V-P10", "with a tally longer than the sheet, the total, Share and Clear are on screen without scrolling", first.lines >= 12 && first.scrolls > 100 && first.top === 0 && [first.total, first.share, first.clear].every((r) => inside(r, vp)), JSON.stringify(first));
  await page.evaluate(() => { const sc = document.querySelector("#tallySheet .sheet-inner"); sc.scrollTop = sc.scrollHeight; }); await settle(page, 300);
  const end = await foot();
  const lastLine = await page.evaluate(() => { const li = [...document.querySelectorAll("#tallySheet .tally-list li")].pop().getBoundingClientRect(); return { b: li.bottom }; });
  check("V-P10", "scrolled to the end, the last line is above the total, not under it", lastLine.b <= end.total.t + 1 && inside(end.share, vp), `${Math.round(lastLine.b)} <= ${Math.round(end.total.t)}`);
  await page.click("#tallySheet .x-btn"); await settle(page, 500);
  // a number that is not a barcode: the reason, with the caution icon
  await page.evaluate(() => window.__sfb.openCode("12345")); await settle(page, 400);
  const bad = await page.evaluate(() => { const t = [...document.querySelectorAll(".toast")].pop(); return t ? { text: t.innerText.replace(/\s+/g, " ").trim(), warn: t.classList.contains("toast--warn"), icon: t.querySelector("use")?.getAttribute("href"), colour: getComputedStyle(t.querySelector(".ico")).color, ok: (() => { const o = document.createElement("div"); o.className = "toast"; o.innerHTML = '<svg class="ico"></svg>'; t.parentElement.appendChild(o); const c = getComputedStyle(o.firstChild).color; o.remove(); return c; })() } : null; });
  check("V-C3", "a number that is not a barcode says how many digits it has and how many a barcode has", !!bad && bad.text === "Barcode incomplete. 5 digits entered; most barcodes have 12. Continue entering digits.", JSON.stringify(bad));
  check("V-C3", "... under the caution icon in the caution colour, not the tick of a success", bad?.warn && bad.icon === "#i-alert" && bad.colour !== bad.ok, JSON.stringify(bad));
  // S9: a brand typed without its apostrophe is marked in the name that has one
  const brand = await page.evaluate(async () => { for (let r = 0; r < 600; r++) { const it = await window.__sfb.db.item(r); const m = it && /^([A-Za-z]{4,})['’]s\b/.exec(it.brand || ""); if (m && new RegExp(`^${m[1]}['’]s\\b`, "i").test(it.name)) return m[1]; } return null; });
  if (brand) {
    await page.fill("#q", `${brand.toLowerCase()}s`); await page.waitForSelector("#list .row"); await settle(page, 700);
    const marked = await page.evaluate(() => [...document.querySelectorAll("#list .row .name mark")].map((m) => m.textContent).slice(0, 6));
    check("V-S9", `“${brand.toLowerCase()}s” typed without the apostrophe marks “${brand}'s” in the names`, marked.some((m) => /['’]s$/i.test(m) && m.toLowerCase().replace(/['’]/g, "") === `${brand.toLowerCase()}s`), JSON.stringify(marked));
  } else check("V-S9", "the fixture has a brand with an apostrophe to try", false, "none found in the first 600 items");
});

await scenario(["V-L5"], "a saved Dark theme is applied before the first paint, not when the script has loaded", async (set) => {
  // the script never arrives: whatever theme the page has, the document itself set it
  const env = set(await open({ scheme: "light", wait: false, init: { fn: () => { try { localStorage.setItem("sfb.prefs", JSON.stringify({ theme: "dark" })); } catch { /* none */ } } }, routes: [["**/js/app.js", (route) => route.abort()]] }));
  const { page } = env; await settle(page, 600);
  const got = await page.evaluate(() => ({ theme: document.documentElement.dataset.theme || "", bg: getComputedStyle(document.body).backgroundColor, meta: [...document.querySelectorAll('meta[name="theme-color"]')].map((m) => m.content) }));
  check("V-L5", "the page is dark, and so is the browser's bar, without app.js", got.theme === "dark" && got.meta.every((c) => c === "#0a0d0b"), JSON.stringify(got));
});
await scenario(["V-L2"], "the boot screen leaves only after its bar has been seen full", async (set) => {
  const env = set(await open({ scheme: "dark" }));
  const { page } = env;
  // a second open, with the price list already on the phone: the launch every volunteer sees after the first
  await page.reload(); await page.waitForSelector("html[data-ready='1']", { timeout: 60000 }); await settle(page, 1200);
  const b = await page.evaluate(() => window.__sfb.perf.boot);
  const full = (b.fills || []).find((f) => f[1] >= 1);
  check("V-L2", "the bar reaches the end, and the fade starts at least the bar's own 180 ms later", b.splashWhy === "ready" && !!full && b.splashMs >= full[0] + 180, JSON.stringify({ fills: b.fills, splashMs: b.splashMs, why: b.splashWhy }));
});
await scenario(["V-S7"], "a message of two or three lines over the results never covers the best match", async (set) => {
  const env = set(await open({ w: 320, h: 568 }));
  const { page } = env;
  await page.fill("#q", "great value peanut buter qzxqzxqzxqzx"); await page.waitForSelector("#list .row"); await settle(page, 900);
  const got = await page.evaluate(() => { const m = document.getElementById("resultsMeta").getBoundingClientRect(), rows = [...document.querySelectorAll("#list .row")].map((r) => r.getBoundingClientRect()); const best = rows.reduce((a, r) => (r.bottom <= window.innerHeight && r.bottom > a.bottom ? r : a), { bottom: -1 });
    return { meta: Math.round(m.height), metaTop: Math.round(m.top), best: Math.round(best.bottom), pad: parseFloat(getComputedStyle(document.getElementById("results")).paddingBottom), text: document.getElementById("resultsMeta").innerText.replace(/\s+/g, " ") }; });
  check("V-S7", "the message takes more than one line here, and the list leaves its whole height free under the best match", got.meta > 40 && got.pad >= got.meta && got.best <= got.metaTop + 1, JSON.stringify(got));
});

await scenario(["PD2"], "a pack that states no date for its carried-over rows keeps the undated wording", async (set) => {
  // the manifest as a pack built before 2026-12-22 has it: no `carried` on any shard
  const strip = async (route) => { const res = await route.fetch(); const m = await res.json(); for (const sh of m.shards || []) delete sh.carried; await route.fulfill({ response: res, json: m }); };
  const env = set(await open({ routes: [["**/db/*/manifest.json", strip]] }));
  const { page } = env;
  await page.waitForFunction(() => window.__sfb.db.stats?.shards?.includes("office-supplies"), null, { timeout: 30000 });
  const at = await page.evaluate(() => { const m = window.__sfb.db.manifest; return { si: m.shards.findIndex((s) => s.id === "office-supplies"), list: m.priceDate, dated: m.shards.some((s) => s.carried) }; });
  const listMid = await midDate(page, at.list);
  await page.evaluate((r) => window.__sfb.openRank(r), at.si * 16777216); await page.waitForSelector("#sheet[open]"); await settle(page, 600);
  const got = await sheetDates(page);
  check("PD2", "the sheet still opens, with the undated sentence and the price list's date", !at.dated && /so its price is from the previous price list\./.test(got.notes) && got.line.includes(`Updated ${listMid}`), `${got.line} | ${got.notes.slice(0, 160)}`);
  await page.click("#sheet .x-btn"); await settle(page, 500);
  await page.click("#settingsBtn"); await page.waitForSelector("#settings[open]"); await settle(page, 500);
  check("PD2", "Settings says nothing about dates the pack does not state", !(await page.evaluate(() => !!document.querySelector("#settings [data-note=carried]"))));
});

// ---------------------------------------------------------------- the first download and the download choice (2026-12-22)
// Food and essentials always download; the other departments download by themselves only when the browser reports
// Wi-Fi, and otherwise wait for "Download now" (the card on the home screen, or Settings). Every other scenario in this
// file runs as a phone on Wi-Fi (open()'s conn); these say what the page is told instead.
const IPHONE = null;                                            // Safari on an iPhone reports nothing about the connection
const ON_CELL = { type: "cellular", saveData: false };          // Chrome on Android on mobile data
const dlText = (b) => (b < 52429 ? `${Math.max(1, Math.round(b / 1024))} KB` : `${(b / 1048576).toFixed(b >= 10 * 1048576 ? 0 : 1)} MB`);
/** The list as the page has it: sizes, the other departments' files and names, and the choice on record. */
const dlState = (page) => page.evaluate(() => {
  const db = window.__sfb.db, m = db.manifest, more = m.shards.filter((s) => s.tier === "more");
  return { version: db.version, bytes: db.listBytes(), held: db.held, more: db.more, choice: JSON.parse(localStorage.getItem("sfb.download") || "null"),
    open: db.stats.shards, moreIds: more.map((s) => s.id), names: [...new Set(more.map((s) => s.name))],
    files: more.flatMap((s) => [s.files.cols, s.files.upc, s.files.tokens, ...s.files.strings].map((f) => f.path.split("/").pop())), rest: db.restShards() };
});
/** The pack files of the other departments the page has asked the server for. */
const watchFiles = (page) => { const got = []; page.on("request", (r) => { const m = /\/db\/files\/([^/?]+)/.exec(r.url()); if (m) got.push(m[1]); }); return got; };
const restOpen = (page) => page.waitForFunction(() => { const db = window.__sfb.db; return !db.more && !db.held && db.restShards().every((s) => s.state === "open"); }, null, { timeout: 30000 });
/** A barcode from a department outside food and essentials (asked of a phone that has every department). */
let moreItemP = null;
const moreItem = () => (moreItemP ||= (async () => {
  const { ctx, page } = await open();
  try {
    await restOpen(page);
    return await page.evaluate(async () => { const db = window.__sfb.db, si = db.manifest.shards.findIndex((s) => s.id === "toys"); const it = await db.item(si * 16777216); return { upc: String(it.upc).padStart(12, "0"), dept: db.manifest.shards[si].name }; });
  } finally { await ctx.close(); }
})());
const slowFiles = [["**/db/files/**", async (route) => { await new Promise((r) => setTimeout(r, 1500)); await route.continue().catch(() => {}); }]];

await scenario(["DL1"], "first download: the card says the real totals and what happens to the other departments", async (set) => {
  // a browser that reports nothing (an iPhone): the card says what is downloading, and that the rest waits
  const env = set(await open({ wait: false, conn: IPHONE, routes: slowFiles }));
  const { page } = env;
  await page.waitForFunction(() => /Food and essentials: /.test(document.querySelector("#readyCard")?.innerText || ""), null, { timeout: 20000 });
  const card = await visibleText(page, "#readyCard");
  await page.waitForSelector("html[data-ready='1']", { timeout: 60000 }); await settle(page, 400);
  const st = await dlState(page);
  check("DL1", "the download card names what is downloading and its size", card.includes("Downloading prices") && new RegExp(`Food and essentials: [\\d.]+ of ${dlText(st.bytes.core).replace(".", "\\.")} \\(\\d+%\\)\\.`).test(card), card);
  check("DL1", "it says how large the other departments are and that they wait for a go-ahead", card.includes(`The other departments (${dlText(st.bytes.more)}) wait for your go-ahead.`), card);
  // the same download on a phone that reports Wi-Fi: everything follows, and the card says the total
  const wifi = await open({ wait: false, routes: slowFiles });
  try {
    await wifi.page.waitForFunction(() => /Food and essentials: /.test(document.querySelector("#readyCard")?.innerText || ""), null, { timeout: 20000 });
    const c2 = await visibleText(wifi.page, "#readyCard");
    check("DL1", "on Wi-Fi the card says the other departments follow and the total of the whole list", c2.includes(`Then the other departments (${dlText(st.bytes.more)}): ${dlText(st.bytes.total)} in all.`), c2);
  } finally { await wifi.ctx.close(); }
});

await scenario(["DL2"], "the other departments wait for a go-ahead where the browser cannot report Wi-Fi", async (set) => {
  const item = await moreItem();
  const env = set(await open({ conn: IPHONE }));
  const { page } = env;
  const got = watchFiles(page);
  await settle(page, 800);
  const st = await dlState(page);
  const fetched = await page.evaluate((files) => performance.getEntriesByType("resource").filter((r) => files.some((f) => r.name.endsWith("/" + f))).length, st.files);
  check("DL2", "food and essentials are open and nothing of the other departments was downloaded", st.open.length > 0 && !st.open.some((id) => st.moreIds.includes(id)) && fetched === 0 && st.held?.why === "ask", `open ${st.open.join(",")} · ${fetched} files of the rest fetched · held ${JSON.stringify(st.held?.why)}`);
  check("DL2", "the default choice is on record: ask first", st.choice?.choice === "ask" && st.choice.ok == null, JSON.stringify(st.choice));
  const card = await visibleText(page, "#restCard");
  check("DL2", "a card says food and essentials are ready, which departments are not on the phone, and how large they are", card.includes("Food and essentials are ready") && card.includes(st.names[0]) && card.includes(`not on this phone yet (${dlText(st.held.bytes)})`), card);
  check("DL2", "it says why in words that are true for this browser", card.includes("This browser cannot tell Wi-Fi from mobile data"), card);
  const btns = await page.evaluate(() => [...document.querySelectorAll("#restCard button")].map((b) => ({ t: b.innerText.trim(), h: Math.round(b.getBoundingClientRect().height) })));
  check("DL2", "with two answers, each a full-size button: Download now (with the size) and Food and essentials only", btns.length === 2 && btns[0].t === `Download now (${dlText(st.held.bytes)})` && btns[1].t === "Food and essentials only" && btns.every((b) => b.h >= 44), JSON.stringify(btns));
  check("DL2", "the status card itself stays out of the way", !(await visibleText(page, "#readyCard")));

  // a barcode from a department that is not on the phone: the sheet says why it was not found
  await page.evaluate((c) => window.__sfb.openCode(c), item.upc); await page.waitForSelector("#sheet[open]"); await settle(page, 600);
  const notes = await page.evaluate(() => document.getElementById("sheetNotes")?.innerText.replace(/\s+/g, " ").trim() || "");
  check("DL2", "a barcode from one of them says those departments are not on this phone yet", /not in the price list/.test(notes) && notes.includes(item.dept) && /not on this phone yet, so an item from there is not found here\./.test(notes) && /Settings has the download\./.test(notes), notes);
  await page.click("#sheet .x-btn"); await settle(page, 500);
  await page.fill("#q", "zzqqxxjj"); await page.waitForSelector("#list .empty", { timeout: 10000 }); await settle(page, 300);
  const empty = await visibleText(page, "#list .empty");
  check("DL2", "a search that finds nothing says so too", empty.includes("No results") && empty.includes("not on this phone yet. Settings has the download."), empty);
  await page.fill("#q", ""); await settle(page, 400);

  // Settings: the three choices, the sizes, and Download now
  await page.click("#settingsBtn"); await page.waitForSelector("#settings[open]"); await settle(page, 500);
  const rows = await page.evaluate(() => [...document.querySelectorAll("#settings .dl-opt")].map((b) => ({ k: b.dataset.dl, on: b.getAttribute("aria-pressed"), t: b.querySelector("b").innerText.trim(), sub: b.querySelector("small").innerText.trim(), h: Math.round(b.getBoundingClientRect().height) })));
  check("DL2", "Settings offers three choices, the default pressed", rows.map((r) => `${r.k}:${r.on}`).join(" ") === "auto:false ask:true core:false" && rows.every((r) => r.h >= 44), JSON.stringify(rows.map((r) => [r.k, r.on, r.h])));
  check("DL2", "the middle choice is worded for a browser that cannot report Wi-Fi: no promise of Wi-Fi only", rows[1].t === "All departments, when I say" && /cannot tell Wi-Fi from mobile data/.test(rows[1].sub) && !rows.some((r) => /Wi-Fi only/.test(r.t)), `${rows[1].t} | ${rows[1].sub}`);
  const sizes = await visibleText(page, "#settings [data-note=rest-sizes]");
  check("DL2", "Settings states the real sizes: the core, the other departments, and the whole list", sizes.includes(`Food and essentials (${dlText(st.bytes.core)}) always download`) && sizes.includes(`are ${dlText(st.bytes.more)} more: ${dlText(st.bytes.total)} in all.`) && st.names.every((n) => sizes.includes(n)), sizes);
  const waiting = await visibleText(page, "#settings [data-note=rest-waiting]");
  check("DL2", "and what is not on the phone yet", waiting.includes(`Not on this phone yet: the other departments (${dlText(st.held.bytes)})`), waiting);
  check("DL2", "nothing has been downloaded by looking", !got.some((f) => st.files.includes(f)), got.filter((f) => st.files.includes(f)).join(","));

  // Download now: the go-ahead for this price list
  await page.click("#settings [data-act=rest-now]");
  await restOpen(page); await settle(page, 500);
  const after = await dlState(page);
  check("DL2", "Download now fetches the other departments and adds them to the search", st.files.every((f) => got.includes(f)) && after.moreIds.every((id) => after.open.includes(id)), `${got.filter((f) => st.files.includes(f)).length}/${st.files.length} files · open ${after.open.length}`);
  check("DL2", "the go-ahead is remembered for this price list", after.choice?.choice === "ask" && after.choice.ok === after.version, JSON.stringify(after.choice));
  check("DL2", "Settings no longer offers the download", !(await page.evaluate(() => !!document.querySelector("#settings [data-act=rest-now], #settings [data-note=rest-waiting]"))));
  await page.click("#settings .x-btn"); await settle(page, 500);
  check("DL2", "the card is gone from the home screen", !(await visibleText(page, "#restCard")) && !(await visibleText(page, "#readyCard")), `${await visibleText(page, "#restCard")} | ${await visibleText(page, "#readyCard")}`);
  await page.evaluate((c) => window.__sfb.openCode(c), item.upc); await page.waitForSelector("#sheet[open]"); await settle(page, 600);
  check("DL2", "and the barcode is now found", /^exact item$/i.test(await page.evaluate(() => document.getElementById("sheetKind")?.innerText.trim())), await page.evaluate(() => document.getElementById("sheetKind")?.innerText.trim()));
  await page.click("#sheet .x-btn"); await settle(page, 400);

  // a phone that held every department before the choice existed (no choice on record): it keeps receiving them
  await page.evaluate(() => localStorage.removeItem("sfb.download"));
  await page.reload({ waitUntil: "domcontentloaded" }); await page.waitForSelector("html[data-ready='1']", { timeout: 60000 }); await restOpen(page); await settle(page, 400);
  const old = await dlState(page);
  check("DL2", "a phone that already had every department is recorded as 'all departments' and is not asked", old.choice?.choice === "auto" && !old.held && !(await visibleText(page, "#restCard")), JSON.stringify(old.choice));
});

await scenario(["DL3"], "Chrome on Android: mobile data and Data Saver wait, Wi-Fi downloads by itself", async (set) => {
  const env = set(await open({ conn: ON_CELL, android: true }));
  const { page } = env;
  const got = watchFiles(page);
  await settle(page, 800);
  const st = await dlState(page);
  const card = await visibleText(page, "#restCard");
  check("DL3", "on mobile data the other departments wait, and the card says Wi-Fi downloads them", st.held?.why === "ask" && card.includes("They download by themselves on Wi-Fi; on mobile data they wait for your go-ahead."), card);
  await page.click("#settingsBtn"); await page.waitForSelector("#settings[open]"); await settle(page, 500);
  const mid = await page.evaluate(() => { const b = document.querySelector("#settings .dl-opt[data-dl=ask]"); return `${b.querySelector("b").innerText.trim()} | ${b.querySelector("small").innerText.trim()}`; });
  check("DL3", "where the browser reports the connection the middle choice is Wi-Fi only", mid.startsWith("All departments, on Wi-Fi only") && /Data Saver/.test(mid), mid);
  await page.click("#settings .x-btn"); await settle(page, 500);
  // Data Saver on Wi-Fi still waits
  await page.evaluate(() => window.__conn.set({ type: "wifi", saveData: true })); await settle(page, 600);
  const saver = await visibleText(page, "#restCard");
  check("DL3", "with Data Saver on, Wi-Fi does not start the download", saver.includes("Data Saver is on, so they wait for your go-ahead.") && !got.some((f) => st.files.includes(f)), saver);
  // the phone joins Wi-Fi with Data Saver off: the download starts by itself
  await page.evaluate(() => window.__conn.set({ type: "wifi", saveData: false }));
  await restOpen(page); await settle(page, 400);
  check("DL3", "joining Wi-Fi downloads the other departments without a tap", st.files.every((f) => got.includes(f)) && !(await visibleText(page, "#restCard")), `${got.filter((f) => st.files.includes(f)).length}/${st.files.length} files`);
  check("DL3", "no go-ahead was recorded: the choice is still Wi-Fi only", (await dlState(page)).choice?.ok == null);
});

await scenario(["DL4"], "choosing 'Food and essentials only': nothing is removed by choosing, and removing asks first", async (set) => {
  const item = await moreItem();
  const env = set(await open());                                // a phone on Wi-Fi: every department is on it
  const { page } = env;
  const got = watchFiles(page);
  await restOpen(page); await settle(page, 300);
  const st = await dlState(page);
  await page.click("#settingsBtn"); await page.waitForSelector("#settings[open]"); await settle(page, 500);
  const before = await page.evaluate(() => window.__sfb.db.installedBytes());
  await page.click("#settings .dl-opt[data-dl=core]"); await settle(page, 500);
  const pressed = await page.evaluate(() => [...document.querySelectorAll("#settings .dl-opt")].filter((b) => b.getAttribute("aria-pressed") === "true").map((b) => b.dataset.dl).join(","));
  const kept = await visibleText(page, "#settings [data-note=rest-kept]");
  const focus = await page.evaluate(() => document.activeElement?.dataset.dl || "");
  check("DL4", "the choice is pressed and keeps the focus", pressed === "core" && focus === "core", `pressed ${pressed}, focus ${focus}`);
  check("DL4", "the departments stay on the phone, and Settings says for how long", kept.includes("Still on this phone: the other departments") && kept.includes("They stay until a new price list replaces them, or until you remove them.") && (await dlState(page)).rest.every((r) => r.state === "open"), kept);
  await page.click("#settings [data-act=rest-remove]"); await settle(page, 400);
  const q = await visibleText(page, "#settings #restQ");
  const onKeep = await page.evaluate(() => document.activeElement?.dataset.act || "");
  check("DL4", "removing asks first, names the departments and their size, and rests on Keep", st.names.every((n) => q.includes(n)) && q.includes(`(${dlText(st.bytes.more)})`) && /Food and essentials stay/.test(q) && onKeep === "rest-remove-no", `${q} | focus ${onKeep}`);
  await page.click("#settings [data-act=rest-remove-no]"); await settle(page, 400);
  check("DL4", "Keep removes nothing", (await dlState(page)).rest.every((r) => r.state === "open") && !!(await visibleText(page, "#settings [data-act=rest-remove]")));
  await page.click("#settings [data-act=rest-remove]"); await settle(page, 300);
  await page.click("#settings [data-act=rest-remove-yes]");
  await page.waitForFunction(() => window.__sfb.db.held?.why === "choice", null, { timeout: 20000 }); await settle(page, 600);
  const gone = await dlState(page);
  const cached = await page.evaluate(async (files) => { const c = await caches.open("sfb-db-files"); const keys = (await c.keys()).map((r) => r.url.split("/").pop()); return files.filter((f) => keys.includes(f)).length; }, st.files);
  const after = await page.evaluate(() => window.__sfb.db.installedBytes()), off = await visibleText(page, "#settings [data-note=rest-off]");
  check("DL4", "Remove deletes their files and reopens the search on food and essentials", cached === 0 && !gone.open.some((id) => gone.moreIds.includes(id)) && gone.open.length > 0, `${cached} files left · open ${gone.open.join(",")}`);
  check("DL4", "Settings says they are not on this phone, and the saved size went down", off.includes("Not on this phone: the other departments") && before - after === st.bytes.more && /saved on this phone/.test(await visibleText(page, "#settings .data-sub")), `${before} -> ${after} bytes (the other departments: ${st.bytes.more}) | ${off}`);
  await page.click("#settings .x-btn"); await settle(page, 500);
  check("DL4", "the home screen does not ask about a download the volunteer turned off", !(await visibleText(page, "#restCard")));
  await page.evaluate((c) => window.__sfb.openCode(c), item.upc); await page.waitForSelector("#sheet[open]"); await settle(page, 600);
  const notes = await page.evaluate(() => document.getElementById("sheetNotes")?.innerText.replace(/\s+/g, " ").trim() || "");
  check("DL4", "a barcode from them says the departments are not kept on this phone", notes.includes(item.dept) && /not kept on this phone, so an item from there is not found here\./.test(notes), notes);
  await page.click("#sheet .x-btn"); await settle(page, 400);
  // the next launch keeps it that way: on Wi-Fi too, nothing of the other departments is fetched
  got.length = 0;
  await page.reload({ waitUntil: "domcontentloaded" }); await page.waitForSelector("html[data-ready='1']", { timeout: 60000 }); await settle(page, 1200);
  check("DL4", "the next launch downloads nothing of them, on Wi-Fi too", !got.some((f) => st.files.includes(f)) && (await dlState(page)).held?.why === "choice", got.filter((f) => st.files.includes(f)).join(","));
  // and the choice can be changed back: all departments download again
  await page.click("#settingsBtn"); await page.waitForSelector("#settings[open]"); await settle(page, 500);
  await page.click("#settings .dl-opt[data-dl=auto]");
  await restOpen(page); await settle(page, 400);
  check("DL4", "choosing all departments again downloads them", st.files.every((f) => got.includes(f)) && !(await page.evaluate(() => !!document.querySelector("#settings [data-note=rest-off]"))), `${got.filter((f) => st.files.includes(f)).length}/${st.files.length} files`);
});

await scenario(["D7", "A1", "D6"], "tally sheet", async (set) => {
  const env = set(await open({ init: TALLY3 }));
  const { page } = env;
  await page.click("#tallyCard"); await page.waitForSelector("#tallySheet[open]"); await settle(page, 700);
  check("D7", "the tally counts items, as the home card does", /3 items/.test(await visibleText(page, "#tallySheet .tally-total-row")));
  await page.locator("#tallySheet [data-remove]").first().click(); await settle(page, 400);
  const toastIn = await page.evaluate(() => { const t = document.querySelector("#tallySheet .toasts-dlg .toast"); if (!t) return null; let inert = false; for (let n = t; n; n = n.parentElement) if (n.inert) inert = true; return { text: t.textContent, inert }; });
  check("A1", "a toast while the tally is open shows inside it, reachable", toastIn && !toastIn.inert, JSON.stringify(toastIn));
  await page.click("#tallySheet .toasts-dlg .toast button"); await settle(page, 400);
  check("D6", "Undo puts the removed line back", (await page.evaluate(() => JSON.parse(localStorage.getItem("sfb.tally")).length)) === 3);
  await page.click("#tallySheet [data-act=clear]"); await settle(page, 200);
  check("D6", "Clear asks inside the sheet before clearing", await page.evaluate(() => !!document.querySelector("#tallySheet .confirm-row") && JSON.parse(localStorage.getItem("sfb.tally")).length === 3));
});

// ---------------------------------------------------------------- review of the live app, 2026-12: Enter never adds an item
/** Barcodes of the list that open as an exact single item priced each (typed as 12 digits or more), with the item's id. */
const someCodes = (page, n = 3) => page.evaluate(async (want) => {
  const out = [];
  for (let i = 0; i < 600 && out.length < want; i++) {
    const it = await window.__sfb.db.item(i);
    if (!it?.upc || !(it.priceCents > 0)) continue;
    const code = String(it.upc).padStart(12, "0");
    const res = await window.__sfb.resolveCode(code);
    if (res?.kind === "exact" && res.item?.id === it.id && res.unit === "each" && !res.listing && !res.others?.length && !out.some((o) => o.id === it.id)) out.push({ code, id: it.id, cents: res.priceCents });
  }
  return out;
}, n);
const tallyLines = (page) => page.evaluate(() => JSON.parse(localStorage.getItem("sfb.tally") || "[]"));
const sheetNow = (page) => page.evaluate(() => { const s = document.getElementById("sheet"), a = document.activeElement; return { open: s.open && !s.classList.contains("is-closing"), id: s.open ? window.__sfb.state.sheetRes?.item?.id ?? null : null, focus: a === s ? "sheet" : a?.dataset?.act || a?.id || a?.tagName, modal: history.state?.modal || null, n: history.state?.n || 0 }; });
/** Type a barcode in the search box and press Enter, as a volunteer at a keyboard does. */
const typeCode = async (page, code) => { await page.click("#q"); await page.keyboard.type(code); await page.keyboard.press("Enter"); await page.waitForSelector("#sheet[open]"); await settle(page, 600); };
/** A keyboard-wedge scanner: the digits a few milliseconds apart, then Enter, wherever the focus is. */
const wedge = async (page, code, delay = 4) => { await page.keyboard.type(code, { delay }); await page.keyboard.press("Enter"); await settle(page, 900); };

await scenario(["K1", "K3", "K4", "K7"], "a second Enter never adds the item; Tab then Enter, or a click, adds it once", async (set) => {
  const env = set(await open({}));
  const { page } = env;
  const [a] = await someCodes(page, 1);
  await typeCode(page, a.code);
  let st = await sheetNow(page);
  check("K1", "the sheet opens with the focus on the sheet itself, not on Add to tally", st.open && st.id === a.id && st.focus === "sheet", JSON.stringify(st));
  const armed = await page.evaluate(() => ({ auto: document.querySelectorAll("#sheet [autofocus]").length, name: document.getElementById("sheet").getAttribute("aria-labelledby"), desc: document.getElementById("sheet").getAttribute("aria-describedby"), price: document.getElementById("sheetPrice")?.textContent || "" }));
  check("K1", "nothing in the sheet asks for the focus, and the dialog is named by the item and described by its label and price", armed.auto === 0 && armed.name === "sheetTitle" && /sheetKind/.test(armed.desc) && /sheetPrice/.test(armed.desc) && /\$/.test(armed.price), JSON.stringify(armed));
  for (let i = 0; i < 5; i++) { await page.keyboard.press("Enter"); await settle(page, 120); }
  st = await sheetNow(page);
  check("K1", "Enter pressed five more times adds nothing and leaves the sheet open", st.open && (await tallyLines(page)).length === 0, `${JSON.stringify(st)} tally ${(await tallyLines(page)).length}`);
  await page.keyboard.press("Tab"); await settle(page, 150);
  st = await sheetNow(page);
  check("K3", "the first Tab goes to Add to tally", st.focus === "add", JSON.stringify(st));
  await page.keyboard.press("Enter"); await settle(page, 700);
  let lines = await tallyLines(page);
  check("K3", "Tab, then Enter, adds the item once", lines.length === 1 && lines[0].qty === 1 && lines[0].cents === a.cents && !(await sheetNow(page)).open, JSON.stringify(lines.map((l) => [l.qty, l.cents])));
  await page.evaluate(() => localStorage.setItem("sfb.tally", "[]")); await page.reload(); await page.waitForSelector("html[data-ready='1']"); await settle(page);
  await typeCode(page, a.code);
  await page.click("#sheet [data-act=add]"); await settle(page, 700);
  lines = await tallyLines(page);
  check("K4", "a click on Add to tally adds the item once", lines.length === 1 && lines[0].qty === 1, JSON.stringify(lines.map((l) => [l.qty, l.cents])));
  // Escape closes the sheet and the focus goes back to the page (the heading, never the search box: no keyboard uninvited)
  await typeCode(page, a.code);
  await page.keyboard.press("Escape"); await settle(page, 700);
  const back = await page.evaluate(() => ({ open: document.getElementById("sheet").open, focus: document.activeElement?.id || document.activeElement?.tagName }));
  check("K7", "Escape closes the sheet and the focus returns to the page", !back.open && back.focus !== "BODY" && back.focus !== "sheet", JSON.stringify(back));
});

await scenario(["K2", "K5", "K6"], "a keyboard-wedge scanner's Enter never adds: the code is looked up", async (set) => {
  const env = set(await open({}));
  const { page } = env;
  const [a, b, c] = await someCodes(page, 3);
  await typeCode(page, a.code);
  const before = await sheetNow(page);
  await wedge(page, b.code);
  let st = await sheetNow(page);
  check("K2", "a scan with a result on screen adds nothing and opens the scanned item", st.open && st.id === b.id && (await tallyLines(page)).length === 0, `${JSON.stringify(st)} wanted ${b.id}, tally ${(await tallyLines(page)).length}`);
  check("K2", "the new result takes the old one's place: still one history entry, and the focus is on the sheet", st.n === before.n && st.modal === "sheet" && st.focus === "sheet", `${JSON.stringify(before)} -> ${JSON.stringify(st)}`);
  // the volunteer moved to Add to tally (Tab), then scanned the next item instead of pressing Enter
  await page.keyboard.press("Tab"); await settle(page, 150);
  const onAdd = (await sheetNow(page)).focus;
  await wedge(page, c.code);
  st = await sheetNow(page);
  check("K5", "a scan with the focus on Add to tally still adds nothing and opens the scanned item", onAdd === "add" && st.open && st.id === c.id && (await tallyLines(page)).length === 0, `focus ${onAdd}, ${JSON.stringify(st)} wanted ${c.id}, tally ${(await tallyLines(page)).length}`);
  // a slow scanner (60 ms a character) is read the same way
  await page.keyboard.press("Tab"); await settle(page, 150);
  await wedge(page, a.code, 60);
  st = await sheetNow(page);
  check("K5", "a slow scanner (60 ms a character) is read the same way", st.open && st.id === a.id && (await tallyLines(page)).length === 0, `${JSON.stringify(st)} wanted ${a.id}`);
  await page.click("#sheet [data-act=add]"); await settle(page, 700);
  check("K2", "the item on screen is the one a click then adds", (await tallyLines(page)).length === 1 && (await tallyLines(page))[0].cents === a.cents, JSON.stringify(await tallyLines(page)));
  // no sheet open and the focus on the page (not in the search box): the scan is looked up, not lost
  await page.evaluate(() => document.getElementById("pageTitle").focus());
  await wedge(page, b.code);
  st = await sheetNow(page);
  check("K6", "a scan from the home screen opens the item", st.open && st.id === b.id, JSON.stringify(st));
  await page.keyboard.press("Escape"); await settle(page, 600);
  // the tally is open: it closes and the item opens (a result is never stacked on the tally), and Clear is not pressed
  await page.click("#tallyCard"); await page.waitForSelector("#tallySheet[open]"); await settle(page, 600);
  await page.focus("#tallySheet [data-act=clear]");
  await wedge(page, c.code);
  st = await sheetNow(page);
  const tallyOpen = await page.evaluate(() => document.getElementById("tallySheet").open);
  check("K6", "a scan with the tally open closes it and opens the item; nothing in the tally is pressed", st.open && st.id === c.id && !tallyOpen && (await tallyLines(page)).length === 1, `${JSON.stringify(st)} tally open ${tallyOpen}, lines ${(await tallyLines(page)).length}`);
});

// ---------------------------------------------------------------- review of the live app, 2026-12: quantities and the tally
const usd = (cents) => (cents / 100).toLocaleString("en-US", { style: "currency", currency: "USD" });
const addTotal = (page) => page.evaluate(() => document.getElementById("addTotal")?.textContent || "");
const qtyBox = (page, root = "#sheet") => page.evaluate((r) => { const i = document.querySelector(`${r} .qty-input`); return i ? { value: i.value, size: parseFloat(getComputedStyle(i).fontSize), mode: i.inputMode, h: i.getBoundingClientRect().height } : null; }, root);
/** Type into a quantity box as a volunteer does: tap it (its number is selected), type, leave it by tapping the title. */
const typeQty = async (page, text, { root = "#sheet", leave = true } = {}) => {
  await page.locator(`${root} .qty-input`).first().click(); await page.keyboard.press("Control+A");
  if (text === "") await page.keyboard.press("Backspace"); else await page.keyboard.type(text);
  if (leave) { await page.evaluate(() => document.activeElement?.blur()); await settle(page, 150); }
};
/** What the open tally shows, newest line first, and what is stored. */
const tallyShown = (page) => page.evaluate(() => ({
  lines: [...document.querySelectorAll("#tallySheet .tally-list li")].map((li) => ({ title: li.querySelector(".tn")?.firstChild?.textContent || "", qty: li.querySelector(".qty-input")?.value, total: li.querySelector(".tp")?.textContent, ask: !!li.querySelector(".ask-row") })),
  count: document.querySelector("#tallySheet .tally-total-row span")?.textContent, total: document.querySelector("#tallySheet .tally-total-row b")?.textContent,
  stored: JSON.parse(localStorage.getItem("sfb.tally") || "[]").map((l) => [l.qty, l.cents]),
}));
const openTallySheet = async (page) => { await settle(page, 4800); await page.click("#tallyCard"); await page.waitForSelector("#tallySheet[open]"); await settle(page, 600); };   // after the Added toast has gone from over the card

await scenario(["Q1", "Q2", "Q3"], "a quantity can be typed; more than 25 asks first", async (set) => {
  const env = set(await open({}));
  const { page } = env;
  const [a, b, c] = await someCodes(page, 3);
  await typeCode(page, a.code);
  const box = await qtyBox(page);
  check("Q1", "the quantity is a box to type in, with the number pad, at a size iOS does not zoom into", box && box.value === "1" && box.mode === "numeric" && box.size >= 17 && box.h >= 44, JSON.stringify(box));
  await typeQty(page, "61", { leave: false });
  check("Q1", "the Add button's total follows the number as it is typed", (await addTotal(page)) === usd(61 * a.cents), `${await addTotal(page)} wanted ${usd(61 * a.cents)}`);
  // empty, letters, zero and a fourth digit
  await typeQty(page, "");
  const empty = (await qtyBox(page)).value;
  await typeQty(page, "abc");
  const letters = (await qtyBox(page)).value;
  await typeQty(page, "0");
  const zero = [(await qtyBox(page)).value, await addTotal(page)];
  await typeQty(page, "1234");
  const huge = [(await qtyBox(page)).value, await addTotal(page)];
  check("Q3", "an emptied box, or letters, keep the quantity; 0 becomes 1; a fourth digit never gets in", empty === "61" && letters === "61" && zero[0] === "1" && zero[1] === usd(a.cents) && huge[0] === "123" && huge[1] === usd(123 * a.cents), JSON.stringify({ empty, letters, zero, huge }));
  await page.click("#sheet [data-step='-1']"); await page.click("#sheet [data-step='1']"); await page.click("#sheet [data-step='1']");
  check("Q3", "− and + still step from the typed number", (await qtyBox(page)).value === "124" && (await addTotal(page)) === usd(124 * a.cents), `${(await qtyBox(page)).value} ${await addTotal(page)}`);
  // 61: asked first, then added; the tally line shows 61
  await typeQty(page, "61");
  await page.click("#sheet [data-act=add]"); await settle(page, 300);
  let ask = await page.evaluate(() => ({ q: document.querySelector("#sheet .ask-row")?.textContent || "", focus: document.activeElement?.dataset?.act, open: document.getElementById("sheet").open, addHidden: document.querySelector("#sheet [data-act=add]")?.closest(".actions")?.hidden }));
  check("Q2", "adding 61 asks first, in the sheet, with the focus on Cancel", /Add 61 items\?/.test(ask.q) && ask.q.includes(usd(61 * a.cents)) && ask.focus === "ask-no" && ask.open && ask.addHidden && (await tallyLines(page)).length === 0, JSON.stringify(ask));
  await page.click("#sheet [data-act=ask-yes]"); await settle(page, 700);
  await openTallySheet(page);
  let t = await tallyShown(page);
  check("Q1", "typing 61 and confirming gives one tally line of 61 with its total", t.lines.length === 1 && t.lines[0].qty === "61" && t.lines[0].total === usd(61 * a.cents) && t.count === "61 items" && t.total === usd(61 * a.cents) && t.stored[0][0] === 61, JSON.stringify(t));
  await page.click("#tallySheet .x-btn"); await settle(page, 600);
  // 30: Cancel keeps the sheet and adds nothing; Confirm adds
  await typeCode(page, b.code);
  await typeQty(page, "30");
  await page.click("#sheet [data-act=add]"); await settle(page, 300);
  await page.click("#sheet [data-act=ask-no]"); await settle(page, 300);
  ask = await page.evaluate(() => ({ row: !!document.querySelector("#sheet .ask-row"), open: document.getElementById("sheet").open, addShown: !document.querySelector("#sheet [data-act=add]")?.closest(".actions")?.hidden, qty: document.querySelector("#sheet .qty-input")?.value, focus: document.activeElement?.id }));
  check("Q2", "30 asks first; Cancel keeps the sheet and its quantity, and adds nothing", !ask.row && ask.open && ask.addShown && ask.qty === "30" && ask.focus === "sheet" && (await tallyLines(page)).length === 1, JSON.stringify(ask));
  await page.click("#sheet [data-act=add]"); await settle(page, 300);
  await page.click("#sheet [data-act=ask-yes]"); await settle(page, 700);
  let lines = await tallyLines(page);
  check("Q2", "Confirm adds the 30", lines.length === 2 && lines[1].qty === 30 && lines[1].cents === 30 * b.cents && !(await sheetNow(page)).open, JSON.stringify(lines.map((l) => [l.qty, l.cents])));
  // 25 is not unusual: no question
  await typeCode(page, c.code);
  await typeQty(page, "25");
  await page.click("#sheet [data-act=add]"); await settle(page, 700);
  lines = await tallyLines(page);
  check("Q2", "25 is added without a question", lines.length === 3 && lines[2].qty === 25 && !(await sheetNow(page)).open, JSON.stringify(lines.map((l) => [l.qty, l.cents])));
  // Enter in the quantity box finishes the number; it never adds. Tab then goes to Add to tally.
  await typeCode(page, c.code);
  await typeQty(page, "4", { leave: false });
  await page.keyboard.press("Enter"); await settle(page, 200);
  await page.keyboard.press("Enter"); await settle(page, 200);
  const afterEnter = { ...(await sheetNow(page)), lines: (await tallyLines(page)).length, total: await addTotal(page) };
  await page.keyboard.press("Tab"); await settle(page, 150);
  check("Q3", "Enter in the quantity box keeps the number and adds nothing; the next Tab goes to Add to tally", afterEnter.open && afterEnter.focus === "sheet" && afterEnter.lines === 3 && afterEnter.total === usd(4 * c.cents) && (await sheetNow(page)).focus === "add", JSON.stringify(afterEnter));
});

await scenario(["Q4", "Q6"], "the same item added again joins its line; a different price or pack choice makes a second line", async (set) => {
  const env = set(await open({}));
  const { page } = env;
  const [a] = await someCodes(page, 1);
  await typeCode(page, a.code);
  await typeQty(page, "2");
  await page.click("#sheet [data-act=add]"); await settle(page, 700);
  await typeCode(page, a.code);
  await typeQty(page, "3");
  await page.click("#sheet [data-act=add]"); await settle(page, 700);
  let lines = await tallyLines(page);
  const toastText = await visibleText(page, "#toasts .toast:last-child");
  check("Q4", "added twice, the item is one line with the summed quantity", lines.length === 1 && lines[0].qty === 5 && lines[0].cents === 5 * a.cents, JSON.stringify(lines.map((l) => [l.qty, l.cents])));
  check("Q4", "the toast says the line's new quantity and offers Undo", /now 5 items of this item/.test(toastText) && /Undo/.test(toastText), toastText);
  await page.click("#toasts .toast:last-child button"); await settle(page, 300);
  lines = await tallyLines(page);
  check("Q4", "Undo restores the earlier quantity", lines.length === 1 && lines[0].qty === 2 && lines[0].cents === 2 * a.cents, JSON.stringify(lines.map((l) => [l.qty, l.cents])));
  // the same listing found by name (not by its barcode) is the same line
  const rank = await page.evaluate(async (id) => { for (let i = 0; i < 600; i++) { const it = await window.__sfb.db.item(i); if (it?.id === id) return i; } return -1; }, a.id);
  await page.evaluate((r) => window.__sfb.openRank(r), rank); await page.waitForSelector("#sheet[open]"); await settle(page, 600);
  await page.click("#sheet [data-act=add]"); await settle(page, 700);
  lines = await tallyLines(page);
  check("Q4", "found by name or by barcode, it is the same line", lines.length === 1 && lines[0].qty === 3, JSON.stringify(lines.map((l) => [l.qty, l.ident, l.key])));
  // a different price for the same item (a line from an earlier price list) stays its own line
  await page.evaluate(({ id, cents }) => { const t = JSON.parse(localStorage.getItem("sfb.tally")); t.push({ ...t[0], id: "earlier", qty: 1, unitCents: cents + 10, cents: cents + 10 }); localStorage.setItem("sfb.tally", JSON.stringify(t)); }, a);
  await page.reload(); await page.waitForSelector("html[data-ready='1']"); await settle(page);
  await typeCode(page, a.code);
  await page.click("#sheet [data-act=add]"); await settle(page, 700);
  lines = await tallyLines(page);
  check("Q6", "the same item at a different price is a second line; the add joins the line with its own price", lines.length === 2 && lines[0].qty === 4 && lines[1].qty === 1 && lines[1].unitCents === a.cents + 10, JSON.stringify(lines.map((l) => [l.qty, l.unitCents])));
  // a pack: the whole pack and one of it are two lines; the whole pack again joins the first
  await page.evaluate(() => localStorage.setItem("sfb.tally", "[]")); await page.reload(); await page.waitForSelector("html[data-ready='1']"); await settle(page);
  const pack = await page.evaluate(async () => { for (let i = 0; i < 900; i++) { const it = await window.__sfb.db.item(i); if (it && it.priceCents > 0 && (it.pieces > 1 || it.pack > 1) && it.basis !== "lb") return i; } return -1; });
  const openPack = async () => { await page.evaluate((r) => window.__sfb.openRank(r), pack); await page.waitForSelector("#sheet[open]"); await settle(page, 600); };
  await openPack();
  const hasToggle = await page.evaluate(() => !!document.querySelector("#sheet [data-pack=one]"));
  await page.click("#sheet [data-act=add]"); await settle(page, 700);
  await openPack();
  if (hasToggle) await page.click("#sheet [data-pack=one]");
  await page.click("#sheet [data-act=add]"); await settle(page, 700);
  await openPack();
  await page.click("#sheet [data-act=add]"); await settle(page, 700);
  lines = await tallyLines(page);
  check("Q6", "the whole pack and one of the pack are two lines; the whole pack again joins the first", hasToggle && lines.length === 2 && lines[0].qty === 2 && !lines[0].pack && lines[1].qty === 1 && lines[1].pack === "one" && /\(1 of \d+\)$/.test(lines[1].title), `toggle ${hasToggle} ${JSON.stringify(lines.map((l) => [l.qty, l.pack || "whole", l.unitCents, l.title.slice(-12)]))}`);
});

await scenario(["Q5", "Q7", "Q8"], "a tally line's quantity can be changed in the tally", async (set) => {
  // a tally saved by the version before this one (no ident, pack or src on its lines), and Share captured
  const env = set(await open({ init: { fn: () => {
    if (!localStorage.getItem("sfb.tally")) localStorage.setItem("sfb.tally", JSON.stringify([{ id: "t1", title: "Green Beans", unitCents: 124, qty: 2, unit: "each", kind: "exact", cents: 248, at: 1, key: "g:1", sample: true }, { id: "t2", title: "Bananas", unitCents: 58, qty: 1.5, unit: "lb", kind: "plu", cents: 87, at: 2, key: "p:4011", sample: true }]));
    Object.defineProperty(navigator, "share", { value: async (d) => { window.__shared = d.text; }, configurable: true });
  } } }));
  const { page } = env;
  await page.click("#tallyCard"); await page.waitForSelector("#tallySheet[open]"); await settle(page, 600);
  let t = await tallyShown(page);
  check("Q7", "a tally saved before this change loads as it was, each line with its quantity control", t.lines.length === 2 && t.lines[0].qty === "1.5" && t.lines[1].qty === "2" && t.count === "3 items" && t.total === "$3.35", JSON.stringify(t));
  const line = (title) => page.locator("#tallySheet .tally-list li", { hasText: title });
  await line("Green Beans").locator("[data-step='1']").click(); await settle(page, 150);
  t = await tallyShown(page);
  check("Q5", "+ on a line changes its quantity, its total, the item count and the tally total, and is saved", t.lines[1].qty === "3" && t.lines[1].total === "$3.72" && t.count === "4 items" && t.total === "$4.59" && t.stored[0][0] === 3 && t.stored[0][1] === 372, JSON.stringify(t));
  check("Q5", "a tap on − or + shows no toast (the other button undoes it)", (await page.evaluate(() => document.querySelectorAll("#tallySheet .toasts-dlg .toast").length)) === 0);
  // a typed number: the totals follow while it is typed, it is saved when the box is left, and it offers Undo
  await line("Green Beans").locator(".qty-input").click(); await page.keyboard.press("Control+A"); await page.keyboard.type("7"); await settle(page, 100);
  const typing = await tallyShown(page);
  await page.evaluate(() => document.activeElement.blur()); await settle(page, 300);
  t = await tallyShown(page);
  const undoText = await visibleText(page, "#tallySheet .toasts-dlg .toast");
  check("Q5", "a typed quantity shows in the totals as it is typed and is saved when the box is left", typing.lines[1].total === "$8.68" && typing.total === "$9.55" && typing.stored[0][0] === 3 && t.stored[0][0] === 7 && t.stored[0][1] === 868 && t.count === "8 items", JSON.stringify({ typing, t }));
  check("Q5", "a typed change offers Undo, which restores the quantity", /changed from 3 to 7 items/.test(undoText) && /Undo/.test(undoText), undoText);
  await page.click("#tallySheet .toasts-dlg .toast button"); await settle(page, 300);
  t = await tallyShown(page);
  check("Q5", "Undo puts the earlier quantity back", t.lines[1].qty === "3" && t.stored[0][0] === 3 && t.total === "$4.59", JSON.stringify(t));
  // crossing 25 asks first: Cancel restores, Confirm changes
  await line("Green Beans").locator(".qty-input").click(); await page.keyboard.press("Control+A"); await page.keyboard.type("30");
  await page.evaluate(() => document.activeElement.blur()); await settle(page, 300);
  t = await tallyShown(page);
  const q = await visibleText(page, "#tallySheet .ask-row");
  check("Q5", "raising a line past 25 asks first and saves nothing yet", t.lines[1].ask && /Change the quantity to 30\?/.test(q) && q.includes("$37.20") && t.stored[0][0] === 3, `${q} ${JSON.stringify(t.stored)}`);
  await page.click("#tallySheet [data-act=qty-no]"); await settle(page, 200);
  t = await tallyShown(page);
  check("Q5", "Cancel restores the line and the totals", !t.lines[1].ask && t.lines[1].qty === "3" && t.lines[1].total === "$3.72" && t.total === "$4.59" && t.stored[0][0] === 3, JSON.stringify(t));
  await line("Green Beans").locator(".qty-input").click(); await page.keyboard.press("Control+A"); await page.keyboard.type("30");
  await page.evaluate(() => document.activeElement.blur()); await settle(page, 300);
  await page.click("#tallySheet [data-act=qty-yes]"); await settle(page, 300);
  t = await tallyShown(page);
  check("Q5", "Confirm changes it; a line already above 25 changes without another question", !t.lines[1].ask && t.lines[1].qty === "30" && t.stored[0][0] === 30 && t.stored[0][1] === 3720 && t.count === "31 items", JSON.stringify(t));
  await line("Green Beans").locator("[data-step='1']").click(); await settle(page, 150);
  t = await tallyShown(page);
  check("Q5", "31 from 30 asks nothing", !t.lines[1].ask && t.stored[0][0] === 31, JSON.stringify(t));
  // a weighed line steps by a quarter pound and takes a typed weight; − stops at the least a line holds
  await line("Bananas").locator("[data-step='1']").click(); await settle(page, 100);
  await line("Bananas").locator(".qty-input").click(); await page.keyboard.press("Control+A"); await page.keyboard.type("2,5x"); await page.evaluate(() => document.activeElement.blur()); await settle(page, 300);
  for (let i = 0; i < 12; i++) await line("Bananas").locator("[data-step='-1']").click();
  await settle(page, 150);
  t = await tallyShown(page);
  check("Q5", "a weight is typed with a decimal point (a comma is read as one) and − stops at a quarter pound", t.lines[0].qty === "0.25" && t.stored[1][0] === 0.25 && t.stored[1][1] === 15 && t.count === "32 items", JSON.stringify(t));
  // Share: the text carries the changed quantities and the total
  await page.click("#tallySheet [data-act=share]"); await settle(page, 300);
  const shared = await page.evaluate(() => window.__shared || "");
  check("Q7", "the shared text carries each line's quantity and the totals", shared.includes("31× Green Beans — $38.44") && shared.includes("0.25 lb Bananas — $0.15") && shared.includes("Total: $38.59 (32 items)") && shared.endsWith("1 John 4:19"), shared.replace(/\n/g, " | "));
  // Remove still offers Undo, and the line comes back with its quantity
  await line("Green Beans").locator("[data-remove]").click(); await settle(page, 300);
  await page.click("#tallySheet .toasts-dlg .toast:last-child button"); await settle(page, 300);
  t = await tallyShown(page);
  check("Q5", "Remove still offers Undo and the line comes back as it was", t.lines.length === 2 && t.lines[1].qty === "31" && t.stored[0][0] === 31, JSON.stringify(t));
  // a scan that lands in a quantity box: the box keeps its number, nothing is added or changed, the item opens
  const [a] = await someCodes(page, 1);
  await line("Green Beans").locator(".qty-input").click();
  await wedge(page, a.code);
  let st = await sheetNow(page);
  const stored = (await tallyLines(page)).map((l) => l.qty);
  check("Q8", "a scan into a tally line's quantity box changes nothing in the tally and opens the item", st.open && st.id === a.id && stored.length === 2 && stored[0] === 31 && !(await page.evaluate(() => document.getElementById("tallySheet").open)), `${JSON.stringify(st)} ${JSON.stringify(stored)}`);
  await page.locator("#sheet .qty-input").click();
  await wedge(page, a.code);
  st = await sheetNow(page);
  check("Q8", "a scan into the sheet's quantity box leaves the quantity at 1 and adds nothing", st.open && st.id === a.id && (await qtyBox(page)).value === "1" && (await addTotal(page)) === usd(a.cents) && (await tallyLines(page)).length === 2, `${JSON.stringify(st)} ${JSON.stringify(await qtyBox(page))} ${await addTotal(page)}`);
});

for (const [w, h] of [[320, 568], [390, 844]]) {
  await scenario(["Q9"], `tally line controls ${w}x${h}`, async (set) => {
    const env = set(await open({ w, h, init: TALLY3 }));
    const { page } = env;
    await page.click("#tallyCard"); await page.waitForSelector("#tallySheet[open]"); await settle(page, 700);
    const g = await page.evaluate(() => {
      const li = document.querySelector("#tallySheet .tally-list li"), r = (e) => { const b = e.getBoundingClientRect(); return { l: b.left, r: b.right, t: b.top, b: b.bottom, w: b.width, h: b.height }; };
      const ctl = [...li.querySelectorAll("button, input")].map(r), inner = document.querySelector("#tallySheet .sheet-inner");
      return { ctl, li: r(li), over: inner.scrollWidth - inner.clientWidth, size: parseFloat(getComputedStyle(li.querySelector(".qty-input")).fontSize), tp: r(li.querySelector(".tp")), tn: r(li.querySelector(".tn")) };
    });
    const apart = g.ctl.every((a, i) => g.ctl.every((b, j) => i >= j || a.r <= b.l + 0.5 || b.r <= a.l + 0.5 || a.b <= b.t + 0.5 || b.b <= a.t + 0.5));
    check("Q9", `${w}: a tally line's −, box, + and Remove are 44 px targets, apart, inside the line; the box is 17 px or more; nothing scrolls sideways`, g.ctl.length === 4 && g.ctl.every((c) => c.w >= 44 && c.h >= 44 && c.l >= g.li.l - 0.5 && c.r <= g.li.r + 0.5) && apart && g.size >= 17 && g.over <= 0 && g.tn.r <= g.tp.l + 0.5, JSON.stringify({ ctl: g.ctl.map((c) => `${Math.round(c.l)}-${Math.round(c.r)}x${Math.round(c.h)}`), size: g.size, over: g.over }));
  });
}

// ---------------------------------------------------------------- summary
const failed = results.filter((r) => !r.ok);
const ids = [...new Set(results.map((r) => r.id))].sort();
console.log(`\n${results.length - failed.length}/${results.length} checks passed; ${failed.length ? `failing ids: ${[...new Set(failed.map((r) => r.id))].join(", ")}` : "all ids pass"} (${ids.length} ids)`);
if (args.json) { fs.mkdirSync(path.dirname(path.resolve(args.json)), { recursive: true }); fs.writeFileSync(path.resolve(args.json), JSON.stringify(results, null, 2)); }
await browser.close();
process.exit(failed.length ? 1 : 0);
