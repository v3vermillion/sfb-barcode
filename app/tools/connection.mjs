// What the page is told about its connection (navigator.connection), for the browser tools.
//
// The app downloads the departments other than food and essentials by itself only when the browser reports Wi-Fi
// (docs/DECISIONS.md 2026-12-22). Chrome on Android reports the connection; desktop Chromium has navigator.connection
// without a type, and WebKit has none, so without this every tool would test a phone whose other departments wait for
// "Download now". The tools therefore emulate a phone on Wi-Fi unless a check says otherwise:
//   await emulateConnection(ctx)                                        a phone on Wi-Fi (the default of every tool)
//   await emulateConnection(ctx, { type: "cellular", saveData: false }) Chrome on Android on mobile data
//   await emulateConnection(ctx, null)                                  a browser that reports nothing (Safari on an iPhone)
// In the page, window.__conn.set({ type, saveData }) changes it and fires the "change" event, as walking onto Wi-Fi does.
export const ON_WIFI = { type: "wifi", saveData: false };

function install(conn) {
  const listeners = new Set();
  const c = conn && { type: conn.type, saveData: !!conn.saveData, effectiveType: "4g",
    addEventListener: (t, fn) => { if (t === "change") listeners.add(fn); }, removeEventListener: (t, fn) => listeners.delete(fn) };
  Object.defineProperty(Navigator.prototype, "connection", { configurable: true, get: () => c || undefined });
  window.__conn = { set(next) { if (!c) return; Object.assign(c, next); for (const fn of listeners) fn(new Event("change")); } };
}
/** Tell every page of a context (or one page) what its connection is; call before the page loads. */
export const emulateConnection = (target, conn = ON_WIFI) => target.addInitScript(install, conn);
