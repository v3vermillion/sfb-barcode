// scanner.js — camera barcode scanning with a native-first, wasm-fallback engine.
//
// Engine choice: BarcodeDetector when the browser has it AND it passes a self-test (iOS 18 shipped a
// BarcodeDetector that silently detects nothing), otherwise zxing-cpp (wasm) in a dedicated worker so the
// UI stays at 60fps while frames are decoded. Two agreeing reads are required before a result fires, and a
// code that was just accepted is ignored for a couple of seconds so the item still in frame after
// "Add to tally" does not fire again; those seconds start again when reading resumes (see resume()).

import { toGtin14, checkDigit, upcEToUpcA } from "./barcode.js";

// Retail symbologies only: anything else (Code 128 shipping labels, QR) is not a product code.
const FORMATS = ["ean_13", "ean_8", "upc_a", "upc_e", "itf"];
const ZXING_FORMATS = ["EAN-13", "EAN-8", "UPC-A", "UPC-E", "ITF"];
const DETECT_TIMEOUT_MS = 4000;
// The decoder reads the frame at the camera's own resolution, up to this width (2026-10-20: it used to shrink every
// frame to 720 px first, which left a small bottle barcode too few pixels per bar; the camera is asked for 1080p)
const DECODE_MAX_W = 1920;
const ZOOM_LEVEL = 2;
const REFIRE_SUPPRESS_MS = 2500;
const LOST_MUTE_MS = 2000;   // a camera the phone has muted for this long while the app is in front is taken as gone

let enginePromise = null;

// ---------------------------------------------------------------- keeping the camera ready between scans (iPhone)
// iOS keeps no camera decision for a Home Screen web app from one launch to the next (WebKit bug 327237), and within a
// launch WebKit asks again 10 minutes after capture stops (1 minute for a request made outside a tap; 299600@main);
// while capture is ongoing it never asks. So on iPhone the camera track is parked instead of stopped when the scanner
// closes: still running, at the lowest rate and size the camera accepts, attached to nothing and read by nothing, until
// the window ends or iOS ends the track itself. The next scan inside the window takes the parked track back without a
// new request, so nothing is asked. iOS pauses the camera while the app is in the background and resumes the same track
// when it returns. The window lasts only as long as the page: closing the app from the App Switcher, iOS ending it in
// the background, a cold start or the app's own reload (an update, Reset) starts a new page, which asks again, and no
// page can change that. The phone's camera indicator stays on for the whole window: the honest cost.
const FULL_VIDEO = { width: { ideal: 1920 }, height: { ideal: 1080 }, frameRate: { ideal: 30 } };
const IDLE_VIDEO = { width: { ideal: 320 }, height: { ideal: 240 }, frameRate: { ideal: 2 } };
let warm = null;   // { stream, track, until, timer }

/** True while a parked camera track is live and inside its window. */
export function cameraReady() { return !!(warm && warm.track.readyState === "live" && Date.now() < warm.until); }
/** End a parked camera track (the window ended, the setting was turned off, or the page is going away). */
export function releaseCamera() {
  if (!warm) return;
  clearTimeout(warm.timer);
  warm.track.onended = null;
  warm.stream.getTracks().forEach((t) => t.stop());
  warm = null;
}
function parkCamera(stream, track, keepMs, plain = null) {
  releaseCamera();
  if (!(keepMs > 0) || track.readyState !== "live") { stream.getTracks().forEach((t) => t.stop()); return false; }
  track.enabled = true;   // never disabled: a disabled track may not count as capture, and the grant hangs on that
  track.onended = () => { if (warm?.track === track) { clearTimeout(warm.timer); warm = null; } };
  // The normal view and the light off first, then the idle size, as two calls. WebKit applies the calls in order and a
  // call that names no zoom keeps the zoom it finds, but it drops the zoom of a call whose frame rate the camera cannot
  // give at that size, and Chrome refuses a call that mixes zoom or light with size or rate.
  if (plain) track.applyConstraints({ advanced: [plain] }).catch(() => { /* the next scan puts the camera back to the normal view anyway */ });
  track.applyConstraints(IDLE_VIDEO).catch(() => { /* a camera that keeps its size costs more battery, nothing else */ });
  warm = { stream, track, until: Date.now() + keepMs, timer: setTimeout(releaseCamera, keepMs) };
  return true;
}
/** The parked track when there is one inside its window, else a fresh getUserMedia (which may prompt). */
async function takeCamera(constraints) {
  if (cameraReady()) {
    const { stream, track } = warm;
    clearTimeout(warm.timer); track.onended = null; warm = null;
    try { await track.applyConstraints(FULL_VIDEO); } catch { /* keeps the idle size: still readable at arm's length */ }
    return { stream, reused: true };
  }
  releaseCamera();
  return { stream: await navigator.mediaDevices.getUserMedia(constraints), reused: false };
}

/** Draw a UPC-A barcode (for the native self-test). Returns an ImageBitmap. */
async function syntheticUpcA(digits12) {
  const L = ["0001101", "0011001", "0010011", "0111101", "0100011", "0110001", "0101111", "0111011", "0110111", "0001011"];
  const R = L.map((p) => p.replace(/[01]/g, (c) => (c === "0" ? "1" : "0")));
  let bits = "101";
  for (let i = 0; i < 6; i++) bits += L[+digits12[i]];
  bits += "01010";
  for (let i = 6; i < 12; i++) bits += R[+digits12[i]];
  bits += "101";
  const mod = 4, quiet = 12 * mod, h = 120;
  const w = bits.length * mod + quiet * 2;
  const c = new OffscreenCanvas(w, h + 40);
  const g = c.getContext("2d");
  g.fillStyle = "#fff"; g.fillRect(0, 0, c.width, c.height);
  g.fillStyle = "#000";
  for (let i = 0; i < bits.length; i++) if (bits[i] === "1") g.fillRect(quiet + i * mod, 20, mod, h);
  return createImageBitmap(c);
}

async function nativeWorks() {
  try {
    if (!("BarcodeDetector" in window)) return false;
    const supported = await window.BarcodeDetector.getSupportedFormats?.();
    if (supported && !supported.includes("upc_a") && !supported.includes("ean_13")) return false;
    const det = new window.BarcodeDetector({ formats: FORMATS.filter((f) => !supported || supported.includes(f)) });
    const body = "07874205426";
    const bmp = await syntheticUpcA(body + checkDigit(body));
    const res = await det.detect(bmp);
    return Array.isArray(res) && res.some((r) => (r.rawValue || "").replace(/\D/g, "").endsWith("78742054261"));
  } catch {
    return false;
  }
}

function makeZxingWorker() {
  // module worker built from a Blob: relative imports are rewritten to absolute URLs so the vendored
  // reader (and its wasm, via locateFile) resolve from any page URL
  const vendor = new URL("../vendor/", new URL("./js/", location.href)).href;
  const code = `
    import { readBarcodes, prepareZXingModule } from ${JSON.stringify(vendor + "zxing-reader.js")};
    prepareZXingModule({ overrides: { locateFile: (f) => ${JSON.stringify(vendor)} + f }, fireImmediately: true });
    self.onmessage = async (e) => {
      const { id, bitmap, width, height } = e.data;
      try {
        const c = new OffscreenCanvas(width, height); const g = c.getContext("2d", { willReadFrequently: true });
        g.drawImage(bitmap, 0, 0, width, height); bitmap.close?.();
        const img = g.getImageData(0, 0, width, height);
        const res = await readBarcodes(img, { formats: ${JSON.stringify(ZXING_FORMATS)}, tryHarder: true, tryRotate: true, tryInvert: false, maxNumberOfSymbols: 1 });
        postMessage({ id, results: res.filter((r) => r.isValid).map((r) => ({ rawValue: r.text, format: r.format, points: r.position ? [r.position.topLeft, r.position.topRight, r.position.bottomRight, r.position.bottomLeft] : null })) });
      } catch (err) { postMessage({ id, error: String(err && err.message || err) }); }
    };`;
  return new Worker(URL.createObjectURL(new Blob([code], { type: "text/javascript" })), { type: "module" });
}

/** Resolve the detection engine once per session (reset on a fatal failure so the next open retries). */
export function getEngine() {
  if (!enginePromise) {
    enginePromise = (async () => {
      if (await nativeWorks()) {
        const supported = await window.BarcodeDetector.getSupportedFormats?.().catch(() => null);
        const det = new window.BarcodeDetector({ formats: FORMATS.filter((f) => !supported || supported.includes(f)) });
        return { name: "native", detect: async (source) => (await det.detect(source)).map((r) => ({ rawValue: r.rawValue, format: r.format, points: r.cornerPoints })) };
      }
      const w = makeZxingWorker();
      let seq = 0, broken = null; const pending = new Map();
      const failAll = (err) => { broken = err; for (const p of pending.values()) { clearTimeout(p.timer); p.reject(err); } pending.clear(); };
      w.onmessage = (e) => { const p = pending.get(e.data.id); if (!p) return; pending.delete(e.data.id); clearTimeout(p.timer); e.data.error ? p.reject(new Error(e.data.error)) : p.resolve(e.data.results); };
      w.onerror = (e) => failAll(new Error(e.message || "barcode decoder failed to start"));
      return {
        name: "zxing",
        // stop the worker (and the wasm it is fetching or compiling); a later detect fails as "failed to start", so a
        // scanner still holding this engine gives up on it and the next open builds a fresh one
        close: () => { w.terminate(); failAll(new Error("barcode decoder failed to start (closed)")); },
        detect: async (video) => {
          if (broken) throw broken;
          const vw = video.videoWidth, vh = video.videoHeight;
          if (!vw) return [];
          const scale = Math.min(1, DECODE_MAX_W / vw);
          const width = Math.round(vw * scale), height = Math.round(vh * scale);
          // no resize options here: Safari ignores/rejects them for video sources; the worker scales when it draws
          const bitmap = await createImageBitmap(video);
          const id = ++seq;
          const pr = new Promise((resolve, reject) => pending.set(id, { resolve, reject, timer: setTimeout(() => { pending.delete(id); reject(new Error("decoder timed out")); }, DETECT_TIMEOUT_MS) }));
          w.postMessage({ id, bitmap, width, height }, [bitmap]);
          const res = await pr;
          // points are in the downscaled frame; map back to video pixels
          return res.map((r) => ({ ...r, points: r.points ? r.points.map((p) => ({ x: p.x / scale, y: p.y / scale })) : null }));
        },
      };
    })();
  }
  return enginePromise;
}

/** Only retail product codes, as the symbology reports them: no digit scraping from other formats. */
function productDigits(r) {
  const v = String(r.rawValue || "");
  if (!/^\d+$/.test(v)) return null;
  const f = String(r.format || "").toLowerCase().replace(/[^a-z0-9]/g, "");
  if (f === "ean13" || f === "upca") return v.length === 12 || v.length === 13 ? v : null;
  if (f === "ean8") return v.length === 8 ? v : null;
  // UPC-E (the short 8-digit code on a water bottle) comes back as 8 digits from zxing, as the expanded 12-digit UPC-A
  // from some native detectors, and as the 6 or 7 inner digits from others (2026-10-20: a Pure Life bottle never read
  // because only the 8-digit form was accepted); every form becomes the product's barcode
  if (f === "upce") return v.length === 8 || v.length === 12 ? v : v.length === 6 || v.length === 7 ? upcEToUpcA(v) : null;
  if (f === "itf") return v.length === 14 ? v : null;
  return [8, 12, 13, 14].includes(v.length) ? v : null;
}

/** Forget an engine nobody will use (the camera was refused) and stop its worker, so the 0.9 MB wasm decoder is not
 *  compiled for nothing while the volunteer types the digits instead. */
function dropEngine(p) {
  if (enginePromise === p) enginePromise = null;
  p.then((engine) => engine.close?.(), () => {});
}

/**
 * Start the camera + detection loop.
 * @param {HTMLVideoElement} video
 * @param {HTMLCanvasElement} overlay
 * @param {(hit:{gtin:object, raw:string, format:string, ms:number}) => void} onHit
 * @param {(info) => void} onStatus   {engine} | {torch} | {error} | {fatal, error}
 */
export async function startScanner(video, overlay, onHit, onStatus) {
  const constraints = { audio: false, video: { facingMode: { ideal: "environment" }, ...FULL_VIDEO } };
  // Ask for the camera first and build the decoder alongside it. A refused or missing camera answers at once (the
  // typed path takes over without waiting for the decoder's self-test or worker), and a granted camera does not wait
  // for the decoder either: the two start together, as before. A camera parked by the last scan is taken back instead.
  const streamP = takeCamera(constraints);
  const engineP = getEngine();
  engineP.catch(() => {});   // a decoder that fails while the camera is still starting is reported below, not as unhandled
  let stream, reused;
  try { ({ stream, reused } = await streamP); } catch (err) { dropEngine(engineP); throw err; }
  let engine;
  try { engine = await engineP; } catch (err) { stream.getTracks().forEach((t) => t.stop()); throw err; }
  onStatus?.({ engine: engine.name, reused });
  video.srcObject = stream;
  await video.play().catch(() => {});
  const track = stream.getVideoTracks()[0];
  let running = true, stopped = false, busy = false, torchOn = false, zoomed = false, errors = 0;
  let hasTorch = false, zoomCap = null, zoomLevel = 1, baseZoom = 1, zoomWant = null;
  // The camera's own zoom (iOS 17+, Android): a small barcode fills more of the frame while the phone stays at a distance
  // the lens can focus on; the app zooms in by itself after a few seconds without a read. The zoom belongs to the camera,
  // not to this scanner: a kept-ready track (parkCamera) or a phone that kept its last zoom can hand over a camera that is
  // already zoomed, and a flag of this scanner's own said nothing about that, so nothing ever zoomed it back out (owner,
  // 2026-10-26: zoomed for good, even after closing and reopening the app). So the zoom is read from the camera where the
  // browser reports it, and the camera is put back to the normal view whenever it is not reading: at the start, on a
  // read, on a pause, on a resume and when it is parked.
  const zoomNow = () => { const z = track.getSettings?.().zoom; return typeof z === "number" ? z : null; };
  async function zoomTo(z) {
    if (!zoomCap || stopped) return false;
    zoomWant = z;
    // The zoom alone: WebKit keeps the picture size for a call that names no size, and Chrome refuses a call that mixes
    // the zoom (an image-capture setting, like the light and focus) with size or frame rate. WebKit's getSettings()
    // reports the zoom it was asked for rather than the lens, so the check below catches a call the browser dropped,
    // not a lens that did not move; the resets at every start, read, pause and resume cover that.
    for (let attempt = 0; attempt < 2; attempt++) {
      try { await track.applyConstraints({ advanced: [{ zoom: z }] }); } catch { /* checked below */ }
      if (zoomWant !== z || stopped) return false;   // a newer request took over, or the scanner closed
      const now = zoomNow();
      if (now == null || Math.abs(now - z) < 0.05) { zoomed = z > baseZoom + 0.05; return true; }   // not reported: trust the call
    }
    zoomed = (zoomNow() ?? baseZoom) > baseZoom + 0.05;
    return false;
  }
  const zoomOut = () => { if (zoomCap) zoomTo(baseZoom).catch(() => {}); };
  const readCaps = () => {
    const caps = track.getCapabilities?.() || {};
    hasTorch = hasTorch || !!caps.torch;
    if (!zoomCap && caps.zoom && typeof caps.zoom.max === "number" && caps.zoom.max >= 1.5) {
      zoomCap = caps.zoom; zoomLevel = Math.min(ZOOM_LEVEL, zoomCap.max);
      // The normal view is 1x. It is not the range's minimum: on an iPhone with an ultra-wide lens WebKit reports 0.5
      // (the ultra-wide), and the old zoom-out aimed there.
      baseZoom = zoomCap.min <= 1 ? 1 : zoomCap.min;
      zoomOut();   // whatever zoom the camera came with
    }
    onStatus?.({ engine: engine.name, torch: hasTorch, zoom: !!zoomCap });
  };
  // try to focus continuously (Chrome; WebKit has no focusMode constraint and ignores the call), alone in its call
  try { await track.applyConstraints({ advanced: [{ focusMode: "continuous" }] }); } catch { /* optional */ }
  readCaps();
  // Chrome on Android reports torch and zoom only once the track has run for a moment: read them again shortly, without
  // holding the first frames back
  setTimeout(() => { if (!stopped && (!hasTorch || !zoomCap)) readCaps(); }, 900);

  // The camera can be taken away while it reads: another app or a call takes it, or the phone ends the capture. The
  // track then ends, or stays muted, and the viewfinder went black with nothing said (owner, 2026-12-23). The app is
  // told once ({lost}); it starts the camera again or says what to do (app.js cameraLost). A track this scanner stops
  // or parks itself fires none of this, and leaving the app is handled by the app before the phone mutes anything.
  let lostTimer = 0, lostSaid = false;
  const sayLost = () => { if (stopped || lostSaid || document.hidden) return; lostSaid = true; running = false; drawPoints(null); onStatus?.({ lost: true }); };
  const onMute = () => { clearTimeout(lostTimer); lostTimer = setTimeout(() => { if (track.muted) sayLost(); }, LOST_MUTE_MS); };
  const onUnmute = () => clearTimeout(lostTimer);
  track.addEventListener("ended", sayLost); track.addEventListener("mute", onMute); track.addEventListener("unmute", onUnmute);
  if (track.muted) onMute();   // handed over muted: no event will say so
  const unwatch = () => { clearTimeout(lostTimer); track.removeEventListener("ended", sayLost); track.removeEventListener("mute", onMute); track.removeEventListener("unmute", onUnmute); };

  let lastValue = null, lastCount = 0, lastT = 0;
  let acceptedValue = null, acceptedT = 0;
  let repeatSaid = false;   // the app was told that the item just priced is the one in view (onStatus {repeat})
  const sayRepeat = (on) => { if (repeatSaid !== on) { repeatSaid = on; onStatus?.({ repeat: on }); } };
  const g = overlay.getContext("2d");

  function drawPoints(points) {
    const vw = video.videoWidth, vh = video.videoHeight;
    if (!vw) return;
    const rect = video.getBoundingClientRect();
    overlay.width = rect.width * devicePixelRatio; overlay.height = rect.height * devicePixelRatio;
    g.setTransform(devicePixelRatio, 0, 0, devicePixelRatio, 0, 0);
    g.clearRect(0, 0, rect.width, rect.height);
    if (!points || points.length < 4) return;
    // object-fit: cover mapping
    const s = Math.max(rect.width / vw, rect.height / vh);
    const ox = (rect.width - vw * s) / 2, oy = (rect.height - vh * s) / 2;
    g.beginPath();
    points.forEach((p, i) => { const x = ox + p.x * s, y = oy + p.y * s; i ? g.lineTo(x, y) : g.moveTo(x, y); });
    g.closePath();
    g.lineWidth = 3; g.strokeStyle = "oklch(85% 0.2 150)"; g.fillStyle = "oklch(85% 0.2 150 / .18)";
    g.fill(); g.stroke();
  }

  async function tick() {
    if (!running || stopped) return;
    if (!busy && video.readyState >= 2) {
      busy = true;
      const t0 = performance.now();
      try {
        const res = await engine.detect(video);
        errors = 0;
        if (!running || stopped) return;                     // stopped or paused while the frame was decoding
        let hit = null, digits = null;
        for (const r of res) { const d = productDigits(r); if (d) { hit = r; digits = d; break; } }
        if (hit) {
          const now = performance.now();
          if (digits === acceptedValue && now - acceptedT < REFIRE_SUPPRESS_MS) { acceptedT = now; lastT = now; drawPoints(hit.points); sayRepeat(true); }   // the item just priced is still in frame
          else {
            sayRepeat(false);
            if (digits === lastValue && now - lastT < 1500) lastCount++; else { lastValue = digits; lastCount = 1; }
            lastT = now;
            drawPoints(hit.points);
            if (lastCount >= 2) {                              // two agreeing reads, whichever engine
              const gtin = toGtin14(digits, hit.format, { scanned: true });
              acceptedValue = digits; acceptedT = now;
              running = false;
              zoomOut();   // the read is in: the camera goes back to the normal view behind the price
              onHit({ gtin, raw: digits, format: hit.format, points: hit.points, ms: Math.round(now - t0), engine: engine.name });
              return;
            }
          }
        } else if (performance.now() - lastT > 600) {
          drawPoints(null);
          sayRepeat(false);
        }
      } catch (err) {
        errors++;
        if (errors >= 8 || /failed to start|timed out/.test(String(err?.message))) {
          running = false; enginePromise = null;             // let the next open rebuild the engine
          onStatus?.({ fatal: true, error: String(err?.message || err) });
          return;
        }
        onStatus?.({ error: String(err?.message || err) });
      } finally { busy = false; }
    }
    if (running && !stopped) setTimeout(tick, engine.name === "native" ? 90 : 70);
  }
  tick();

  return {
    engine: engine.name,
    get hasTorch() { return hasTorch; },
    async setTorch(on) { try { await track.applyConstraints({ advanced: [{ torch: !!on }] }); torchOn = !!on; return torchOn; } catch { return torchOn; } },
    get torch() { return torchOn; },
    get hasZoom() { return !!zoomCap; },
    get zoomLevel() { return zoomLevel; },
    /** Zoom in (true) or back to the normal view (false). Resolves with whether the camera is zoomed in afterwards. */
    async setZoom(on) { if (!zoomCap) return false; await zoomTo(on ? zoomLevel : baseZoom); return this.zoom; },
    /** Zoomed in, as the camera reports it where it can. */
    get zoom() { const z = zoomNow(); return z != null && zoomCap ? z > baseZoom + 0.05 : zoomed; },
    get running() { return running && !stopped; },
    pause() { running = false; drawPoints(null); zoomOut(); },
    /** Reading goes on after a price was shown. The item just priced is usually still in front of the camera, so its
     *  "just scanned" window starts again here, not only at the scan (owner's walkthrough, 2026-12-23: added after about
     *  5 s, the same sheet came straight back; closing without adding did the same). It is read again once it has been
     *  out of view for the length of the window. */
    resume() { if (stopped) return; zoomOut(); if (!running) { running = true; lastValue = null; lastCount = 0; if (acceptedValue != null) acceptedT = performance.now(); repeatSaid = false; drawPoints(null); tick(); } },
    /** Stop reading. With keepMs the camera is parked for that long (see parkCamera) instead of released; it is parked
     *  plain: light off, the normal view, then its idle size. */
    stop({ keepMs = 0 } = {}) {
      running = false; video.srcObject = null; drawPoints(null);
      // one advanced set with every key: WebKit applies only one advanced set per call, so a second set (the light) was lost
      const plain = zoomCap || hasTorch ? { ...(zoomCap ? { zoom: baseZoom } : {}), ...(hasTorch ? { torch: false } : {}) } : null;
      stopped = true; zoomWant = null; torchOn = false; zoomed = false;
      unwatch();
      parkCamera(stream, track, keepMs, plain);
    },
  };
}
