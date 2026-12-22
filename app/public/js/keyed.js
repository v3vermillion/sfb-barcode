// keyed.js — characters keyed where no text box takes them, ended by Enter: a USB or Bluetooth barcode scanner (a
// "keyboard wedge": it types the digits and presses Enter after every code), or a volunteer typing the next barcode
// while a sheet is open. app.js feeds every keydown here; this file only decides what an Enter means.
//
// The rule is about what was keyed, not how fast: scanners differ too much for a speed test (a USB wedge sends a
// character every few milliseconds, a Bluetooth one can take 50 ms or more, and both can be slowed in their settings),
// and a miss would let a scanner's Enter press whatever button has the focus. So: characters keyed one after the other
// (each within KEYED_GAP_MS of the last), then Enter, are a code. That Enter is never a button press; the code is looked
// up. A pause, or any other key (Tab, an arrow, Backspace), ends the run, and the next Enter is an ordinary Enter again.

/** The longest pause inside one keyed code. Scanners stay far below it; a volunteer who stops this long has stopped. */
export const KEYED_GAP_MS = 300;
/** A run of digits this long is a barcode even inside a quantity box (UPC-E has 6 digits, EAN-8 has 8, UPC-A 12, EAN-13
 * 13, a case code 14); a quantity has at most three. */
export const CODE_MIN_DIGITS = 6;

const MODIFIER_KEYS = new Set(["Shift", "Control", "Alt", "Meta", "AltGraph", "CapsLock", "NumLock", "Fn"]);

/** Collects keydowns. `feed(key, time, chord)` returns the keyed text when Enter ends a run, and null for every other
 * key (and for an Enter with nothing keyed just before it). `time` is the event's timeStamp in ms; `chord` is true
 * while Ctrl, Alt or the Command key is held (a shortcut, never part of a code). */
export function keyedRun({ gapMs = KEYED_GAP_MS } = {}) {
  let text = "", last = -Infinity;
  return {
    feed(key, time, chord = false) {
      if (typeof key !== "string" || MODIFIER_KEYS.has(key)) return null;   // Shift on its way to a capital letter
      const inRun = text !== "" && time - last <= gapMs;
      if (key === "Enter") {
        const run = inRun && !chord ? text : null;
        text = "";
        return run;
      }
      // one printable character; a space only inside a run (Space on its own presses the focused button)
      if (key.length === 1 && !chord && (key !== " " || inRun)) { text = inRun ? text + key : key; last = time; return null; }
      text = "";
      return null;
    },
    get pending() { return text; },
  };
}

/** What the Enter that ended a run means, by where the focus was:
 *  - "search": the search box or the scanner's own number box. They read their own Enter: "leave".
 *  - "quantity": a quantity box. A few digits are a quantity ("leave"); CODE_MIN_DIGITS or more are a barcode that
 *    landed in it ("lookup": the box gets its number back and the code is looked up).
 *  - anywhere else (a button, a sheet, the page): "lookup". The Enter never reaches the button. */
export function keyedVerdict(text, where) {
  if (!text || where === "search") return "leave";
  if (where === "quantity") return new RegExp(`^\\d{${CODE_MIN_DIGITS},}$`).test(text) ? "lookup" : "leave";
  return "lookup";
}
