// A barcode keyed where no text box takes it (a keyboard-wedge scanner, or typing with a sheet open): what an Enter means.
import { test } from "node:test";
import assert from "node:assert/strict";
import { keyedRun, keyedVerdict, KEYED_GAP_MS, CODE_MIN_DIGITS } from "../public/js/keyed.js";

/** Feed a string one key at a time, `gap` ms apart, starting at `t0`; returns [the run, the time of the last key]. */
function type(run, text, { gap = 8, t0 = 1000 } = {}) {
  let t = t0;
  for (const ch of text) { assert.equal(run.feed(ch, t), null); t += gap; }
  return t - gap;
}

test("a scanner's burst: digits a few milliseconds apart, then Enter, is the code", () => {
  const run = keyedRun();
  const last = type(run, "036000291452");
  assert.equal(run.feed("Enter", last + 8), "036000291452");
});

test("a slow Bluetooth scanner (60 ms a character) is read the same way: the rule is not a speed test", () => {
  const run = keyedRun();
  const last = type(run, "0078742370910", { gap: 60 });
  assert.equal(run.feed("Enter", last + 60), "0078742370910");
});

test("an Enter with nothing keyed before it is an ordinary Enter", () => {
  const run = keyedRun();
  assert.equal(run.feed("Enter", 1000), null);
  assert.equal(run.feed("Enter", 1100), null);
});

test("the Enter that ended a run is used up: a second Enter is an ordinary one", () => {
  const run = keyedRun();
  const last = type(run, "4011");
  assert.equal(run.feed("Enter", last + 5), "4011");
  assert.equal(run.feed("Enter", last + 10), null);
});

test("a pause longer than the gap ends the run: digits keyed a while ago do not turn a later Enter into a lookup", () => {
  const run = keyedRun();
  const last = type(run, "12345678");
  assert.equal(run.feed("Enter", last + KEYED_GAP_MS + 1), null);
});

test("a pause inside the digits starts the code again from the next digit", () => {
  const run = keyedRun();
  let last = type(run, "999");
  last = type(run, "4011", { t0: last + KEYED_GAP_MS + 50 });
  assert.equal(run.feed("Enter", last + 5), "4011");
});

test("Tab, an arrow, Backspace or Escape ends the run (typing a quantity, Tab to the button, Enter is a button press)", () => {
  for (const key of ["Tab", "ArrowDown", "Backspace", "Escape", "F5"]) {
    const run = keyedRun();
    const last = type(run, "61");
    assert.equal(run.feed(key, last + 20), null);
    assert.equal(run.feed("Enter", last + 40), null, key);
  }
});

test("Shift on its way to a capital letter does not break a run; a Ctrl or Command shortcut does", () => {
  const run = keyedRun();
  run.feed("Shift", 1000); run.feed("A", 1005); run.feed("Shift", 1010); run.feed("B", 1015); run.feed("1", 1020);
  assert.equal(run.feed("Enter", 1025), "AB1");
  const chord = keyedRun();
  chord.feed("1", 1000); chord.feed("r", 1005, true);
  assert.equal(chord.feed("Enter", 1010), null);
  const ctrlEnter = keyedRun();
  ctrlEnter.feed("1", 1000);
  assert.equal(ctrlEnter.feed("Enter", 1005, true), null);
});

test("Space on its own is a button press, never the start of a run", () => {
  const run = keyedRun();
  assert.equal(run.feed(" ", 1000), null);
  assert.equal(run.pending, "");
  assert.equal(run.feed("Enter", 1010), null);
});

test("keys the browser cannot name (an on-screen keyboard's composition) are not part of a run", () => {
  const run = keyedRun();
  run.feed("Unidentified", 1000); run.feed("Process", 1005); run.feed(undefined, 1010);
  assert.equal(run.feed("Enter", 1015), null);
});

test("where the focus was decides what the Enter does", () => {
  // the search box and the scanner's number box read their own Enter
  assert.equal(keyedVerdict("036000291452", "search"), "leave");
  // a quantity box: a few digits are a quantity; a barcode's worth of digits is a scan that landed in it
  assert.equal(keyedVerdict("61", "quantity"), "leave");
  assert.equal(keyedVerdict("999", "quantity"), "leave");
  assert.equal(keyedVerdict("2.75", "quantity"), "leave");
  assert.equal(keyedVerdict("100.25", "quantity"), "leave");
  assert.equal(keyedVerdict("0".repeat(CODE_MIN_DIGITS - 1), "quantity"), "leave");
  assert.equal(keyedVerdict("036000291452", "quantity"), "lookup");
  assert.equal(keyedVerdict("04963406", "quantity"), "lookup");
  // a button, a sheet, the page: the Enter never presses anything, whatever was keyed
  assert.equal(keyedVerdict("036000291452", "elsewhere"), "lookup");
  assert.equal(keyedVerdict("3", "elsewhere"), "lookup");
  assert.equal(keyedVerdict("ABC-123", "elsewhere"), "lookup");
  assert.equal(keyedVerdict("", "elsewhere"), "leave");
});
