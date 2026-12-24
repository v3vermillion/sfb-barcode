// The search worker on a small real pack (built by tools/build-db.mjs from a handful of rows): relaxation order and
// ranking rules that real queries depend on.
import { test, before } from "node:test";
import assert from "node:assert/strict";
import fs from "node:fs";
import os from "node:os";
import path from "node:path";
import zlib from "node:zlib";
import { execFileSync } from "node:child_process";
import { fileURLToPath } from "node:url";
import { openPack } from "../tools/search-harness.mjs";

const APP = path.resolve(path.dirname(fileURLToPath(import.meta.url)), "..");
let id = 1000;
const row = (name, brand, price, extra = {}) => ({ id: id++, upc: String(70000000000 + id).padStart(14, "0"), name, brand, price, size: null, unit: null, pack: 1,
  cat: "7", dept: "Food", flags: [], primary: true, stock: "Available", ...extra });
const ROWS = [
  row("Great Value Pinto Beans, 32 oz", "Great Value", 2.12, { size: 32, unit: "oz", cat: "7", store_brand: true }),
  row("Great Value Dry Roasted Peanuts, 16 oz", "Great Value", 2.98, { size: 16, unit: "oz", cat: "9", store_brand: true }),
  row("Great Value Active Dry Yeast, 0.75 oz, 3 Count", "Great Value", 1.12, { size: 0.75, unit: "oz", pack: 3, cat: "28", store_brand: true }),
  row("Great Value Dry Black Beans, 2 lb", "Great Value", 2.24, { size: 2, unit: "lb", cat: "7", store_brand: true }),
  row("Huggies Little Movers Baby Diapers, Size 4, 60 Count", "Huggies", 24.97, { size: 60, unit: "ct", cat: "13", dept: "Baby" }),
  row("Huggies Diaper Bag Backpack, Gray", "Huggies", 39.97, { cat: "13", dept: "Baby" }),
  row("Huggies Diaper Pail Refills", "Huggies", 9.97, { cat: "13", dept: "Baby" }),
  row("Jersey Tomato Co. Marinara Sauce, 25 Oz", "Jersey Tomato", 4.98, { size: 25, unit: "oz", cat: "11" }),
  row("Hunt's Tomato Sauce, 15 oz Can", "Hunt's", 0.98, { size: 15, unit: "oz", cat: "11" }),
  row("(6 pack) Hunt's Tomato Sauce, 15 oz Can", "Hunt's", 5.88, { size: 15, unit: "oz", pack: 6, cat: "11" }),
  row("Jell-O Strawberry Gelatin Dessert Mix, 3 oz Box", "Jell-O", 1.12, { size: 3, unit: "oz", cat: "28" }),
  row("Shahia Cherry Jello Cups", "Shahia", 0.66, { cat: "9" }),
  row("Campbell's Condensed Chicken Noodle Soup, 10.75 oz Can", "Campbell's", 1.48, { size: 10.75, unit: "oz", cat: "11" }),
  row("Great Value Chicken Noodle Condensed Soup, 10.5 oz Can", "Great Value", 0.98, { size: 10.5, unit: "oz", cat: "11", store_brand: true }),
  row("Progresso Chicken Noodle Soup, 19 oz Can", "Progresso", 2.48, { size: 19, unit: "oz", cat: "11" }),
  // one unit of a "(200 pack)" bundle listing at a cent: the count must come from the pack, not from the rounded prices
  row("Dixie Bath Cups, 3 oz", "Dixie", 0.01, { size: 3, unit: "oz", cat: "9", listing_price: 2.5, listing_pack: 200, flags: ["pack_listing"] }),
  // the food bank's shelves, 2026-10-21: an Aldi spice brand that shares a word with a Walmart dip brand, a count typed
  // after the name, and Walmart's own brand in a durable department
  row("Stonemill Kitchens Pesto, 7 oz", "Stonemill Kitchens", 5.19, { size: 7, unit: "oz", cat: "4" }),
  row("Stonemill Kitchens Spinach Artichoke Dip, 10 oz", "Stonemill Kitchens", 4.48, { size: 10, unit: "oz", cat: "4" }),
  row("Great Value Rosemary Leaves, 0.8 oz", "Great Value", 1.98, { size: 0.8, unit: "oz", cat: "28", store_brand: true }),
  row("SkinnyPop Skinny Pop Original Popcorn, 4.4 oz", "SkinnyPop", 2.99, { size: 4.4, unit: "oz", cat: "9" }),
  row("Caroline's Treasures Skinny Guinea Pig Kitchen Mat, 28 x 19 in", "Caroline's Treasures", 21.81, { cat: "18", dept: "Home" }),
  row("Mainstays 4pk Dinner_pumpkin", "Mainstays", 12.58, { cat: "17", dept: "Home", store_brand: true }),   // the listing as Walmart names it
  row("Great Value 100% Pure Pumpkin, 15 oz", "Great Value", 1.96, { size: 15, unit: "oz", cat: "6", store_brand: true }),
  // photos 6-10: a soup named "Chili Mac", a brand typed as two words, a product line named without its maker, a brand
  // that makes canned fruit only, and an appliance that shares the product line's words
  row("Campbell's Chunky Chili Mac Soup, 18.8 oz Can", "Chunky", 1.98, { size: 18.8, unit: "oz", cat: "11" }),
  row("Hamburger Helper Chili Macaroni, 5.2 oz Box", "Hamburger Helper", 1.38, { size: 5.2, unit: "oz", cat: "7" }),
  row("Redpack Whole Peeled Plum Tomatoes in Puree, 28 oz Can", "Redpack", 1.98, { size: 28, unit: "oz", cat: "6" }),
  row("(6 pack) Red Gold Whole Peeled Tomatoes, 28 Oz", "Red Gold", 11.76, { size: 28, unit: "oz", pack: 6, cat: "6" }),
  row("Oven Fry Extra Crispy Seasoned Coating Mix for Chicken, 4.2 oz Box", "Kraft Oven Fry", 4.23, { size: 4.2, unit: "oz", cat: "7" }),
  row("Hamilton Beach Sure-Crisp Air Fry Oven", "Hamilton Beach", 44.96, { cat: "17", dept: "Home" }),
  row("Mission Pride Pear Slices 15oz", "Mission Pride", 0.98, { size: 15, unit: "oz", cat: "6" }),
  row("Mission Pride Peach Slices 15oz", "Mission Pride", 0.98, { size: 15, unit: "oz", cat: "6" }),
  row("Great Value Light Syrup Extra Cherry Fruit Mix, 15 oz", "Great Value", 1.08, { size: 15, unit: "oz", cat: "6", store_brand: true }),
  row("Zilla Reptile Munchies Vegetable and Fruit Mix 4 Ounces", "Zilla", 14.95, { size: 4, unit: "oz", cat: "19", dept: "Pets" }),
  // one product in its sizes: a single bar, boxes whose count follows the box's weight, a count size, a bundle of boxes
  row("Rice Krispies Treats Original Chewy Marshmallow Snack Bars, 26.4 oz, 12 Count", "Rice Krispies Treats", 17.57, { size: 26.4, unit: "oz", cat: "9" }),
  row("Rice Krispies Treats Original Chewy Marshmallow Snack Bar, Kids Snacks, 2.2 oz", "Rice Krispies Treats", 1.48, { size: 2.2, unit: "oz", cat: "9" }),
  row("Rice Krispies Treats Original Chewy Marshmallow Snack Bars, Kids Snacks, 26 oz, 20 Count", "Rice Krispies Treats", 14.63, { size: 26, unit: "oz", cat: "9" }),
  row("Rice Krispies Treats Original Chewy Marshmallow Snack Bars, 40 Ct", "Rice Krispies Treats", 13.79, { size: 40, unit: "ct", cat: "9" }),
  row("(2 pack) Rice Krispies Treats Original Chewy Marshmallow Snack Bars, 26.4 oz, 12 Count", "Rice Krispies Treats", 34.0, { size: 26.4, unit: "oz", pack: 2, cat: "9" }),
  row("Rice Krispies Treats Original Breakfast Cereal, 11.6 oz", "Rice Krispies Treats", 6.86, { size: 11.6, unit: "oz", cat: "7" }),
  // photos 11-15: another chain's cereal whose Walmart own-brand twin is named "... Cereal"
  row("Weight Watchers Ww Honey Nut Toasted Oats 12.3 Oz.", "Weight Watchers", 7.78, { size: 12.3, unit: "oz", cat: "7" }),
  row("Great Value Honey Nut Toasted Oats Cereal, 12.25 oz", "Great Value", 3.14, { size: 12.25, unit: "oz", cat: "7", store_brand: true }),
  // photos 16-20: pet food and baby food share the flavour words of people food
  row("Pedigree Adult Complete Nutrition Roasted Chicken, Rice & Vegetable Flavor Dry Dog Food, 14 lb", "Pedigree", 14.98, { cat: "19", dept: "Pets" }),
  row("Great Value Ready-to-Heat 90-Second Roasted Chicken Flavored Rice Pouch, 8.8 oz", "Great Value", 1.37, { size: 8.8, unit: "oz", cat: "7", store_brand: true }),
  row("Parents Choice Sweet Potato & Sweet Corn, 4oz Glass Jar", "Parent's Choice", 0.98, { size: 4, unit: "oz", cat: "13", dept: "Baby", store_brand: true }),
  row("Great Value Golden Sweet Whole Kernel Corn, 15.25 oz", "Great Value", 0.72, { size: 15.25, unit: "oz", cat: "6", store_brand: true }),
  // photos 21-22: Costco calls it bath tissue, Walmart's own brand toilet paper
  row("Charmin Ultra Soft Bath Tissue 2-Ply 213 Sheets 30 Rolls", "Charmin", 32.98, { size: 30, unit: "ct", cat: "16", dept: "Household" }),
  row("Great Value Soft & Strong Premium Toilet Paper, 30 Mega Rolls", "Great Value", 18.93, { size: 30, unit: "ct", cat: "16", dept: "Household", store_brand: true }),
  // the owner's review, 2026-12-22: everyday words. A shelf of canned green beans with a food-service can listed twice
  // under one barcode and a case of 12; peanut butter with a premium jar named in two words; coffee the store cannot sell
  row("Great Value Cut Green Beans, 14.5 oz Can", "Great Value", 0.5, { size: 14.5, unit: "oz", cat: "6", store_brand: true, flags: ["store_price"] }),
  row("Great Value French Style Green Beans, 14.5 oz Can", "Great Value", 0.87, { size: 14.5, unit: "oz", cat: "6", store_brand: true }),
  row("Del Monte Cut Green Beans, 14.5 oz Can", "Del Monte", 1.48, { size: 14.5, unit: "oz", cat: "6" }),
  row("Libby's Cut Green Beans, 14.5 oz Can", "Libby's", 1.12, { size: 14.5, unit: "oz", cat: "6" }),
  row("Green Giant Cut Green Beans, 14.5 oz Can", "Green Giant", 1.38, { size: 14.5, unit: "oz", cat: "6" }),
  row("Allens Green Beans 101Oz", "The Allens", 5.58, { size: 101, unit: "oz", cat: "6", upc: "00034700012247" }),
  row("Allens Canned Green Beans, 101 oz Can", "The Allens", 6.08, { size: 101, unit: "oz", cat: "6", upc: "00034700012247", primary: false }),
  row("Hanover Green Beans, 14.5 oz (Pack of 12)", "Hanover", 55.21, { size: 14.5, unit: "oz", pack: 12, cat: "6" }),
  row("Great Value Creamy Peanut Butter, 16 oz", "Great Value", 2.24, { size: 16, unit: "oz", cat: "7", store_brand: true, flags: ["store_price"] }),
  row("Great Value Crunchy Peanut Butter, 16 oz", "Great Value", 2.24, { size: 16, unit: "oz", cat: "7", store_brand: true }),
  row("Jif Creamy Peanut Butter, 16 oz", "Jif", 2.98, { size: 16, unit: "oz", cat: "7" }),
  row("Skippy Creamy Peanut Butter, 16.3 oz", "Skippy", 2.98, { size: 16.3, unit: "oz", cat: "7" }),
  row("Peter Pan Creamy Peanut Butter, 16.3 oz", "Peter Pan", 2.78, { size: 16.3, unit: "oz", cat: "7" }),
  row("Nuts 'N More Peanut Butter", "Nuts 'N More", 10.42, { size: 16, unit: "oz", cat: "7" }),
  row("Great Value Classic Roast Ground Coffee, 11.3 oz", "Great Value", 5.92, { size: 11.3, unit: "oz", cat: "10", store_brand: true, flags: ["store_price"] }),
  row("Great Value Donut Shop Ground Coffee, 12 oz", "Great Value", 6.64, { size: 12, unit: "oz", cat: "10", store_brand: true }),
  row("Folgers Classic Roast Ground Coffee, 9.6 oz", "Folgers", 5.47, { size: 9.6, unit: "oz", cat: "10" }),
  row("Maxwell House Original Roast Ground Coffee, 11.5 oz", "Maxwell House", 5.24, { size: 11.5, unit: "oz", cat: "10" }),
  row("Cafe Bustelo Espresso Ground Coffee, 10 oz", "Cafe Bustelo", 4.48, { size: 10, unit: "oz", cat: "10" }),
  row("The Original Donut Shop Coffee", "The Original Donut Shop", 15.82, { size: 24, unit: "ct", cat: "10" }),
  row("Hualalai Estate Kona Coffee", "Hualalai Estate", 15.98, { size: 8, unit: "oz", cat: "10", stock: "Not available" }),
  // a word in another sense: a soap dish, a scooter brand, a pet treat brand; a synonym that is another thing
  row("Dawn Ultra Dish Soap, Original Scent, 18 fl oz", "Dawn", 2.97, { size: 18, unit: "fl oz", cat: "16", dept: "Household Essentials" }),
  row("Mainstays Soap Dish", "Mainstays", 1.97, { cat: "16", dept: "Household Essentials", store_brand: true }),
  row("Equate 2-Blade Disposable Razors, 5 Count", "Equate", 1.12, { size: 5, unit: "ct", cat: "15", dept: "Personal Care", store_brand: true }),
  row("Equate Women's 2-Blade Disposable Razors, Pink, 5 Count", "Equate", 1.12, { size: 5, unit: "ct", cat: "15", dept: "Personal Care", store_brand: true }),
  row("BIC Sensitive Single Blade Disposable Razors, 10 Count", "BIC", 3.47, { size: 10, unit: "ct", cat: "15", dept: "Personal Care" }),
  row("Schick Xtreme 3 Sensitive Disposable Razors, 4 Count", "Schick", 6.97, { size: 4, unit: "ct", cat: "15", dept: "Personal Care" }),
  row("Gillette Sensor3 Men's Disposable Razors, 8 Count", "Gillette", 9.97, { size: 8, unit: "ct", cat: "15", dept: "Personal Care" }),
  row("Razor, Sweet Pea, Pad Set, Youth, Pink", "Razor", 16.19, { cat: "15", dept: "Toys" }),             // as Walmart lists them
  row("PUP CORN", "Pup Corn", 5.22, { cat: "19", dept: "Pets", stock: "Not available" }),
  row("Maruchan Ramen Noodles, Beef Flavor, 3 oz", "Maruchan", 0.34, { size: 3, unit: "oz", cat: "7" }),
  row("Great Value Wide Egg Noodles, 16 oz", "Great Value", 1.78, { size: 16, unit: "oz", cat: "7", store_brand: true }),
  // one product listed twice under two barcodes, alike in everything a volunteer sees
  row("Great Value Chicken Stuffing 6oz", "Great Value", 0.97, { size: 6, unit: "oz", cat: "7", store_brand: true, upc: "00406739799503" }),
  row("Great Value Chicken Stuffing 6oz", "Great Value", 0.97, { size: 6, unit: "oz", cat: "7", store_brand: true, upc: "00406739799343" }),
  // spelling: a listing misspelled the same way, a toy brand and a spice that begin like the misspelled word
  row("Great Value Spaghetti, 16 oz", "Great Value", 1.36, { size: 16, unit: "oz", cat: "7", store_brand: true }),
  row("Barilla Spaghetti Pasta, 16 oz", "Barilla", 1.98, { size: 16, unit: "oz", cat: "7" }),
  row("Gia Russa Thin Spagetti, 32 oz", "Gia Russa", 2.34, { size: 32, unit: "oz", cat: "7" }),
  row("Battat Medical Kit Toy", "Barclay Butera", 22.89, { cat: "20", dept: "Toys" }),
  row("Great Value Paprika, 2.5 oz", "Great Value", 1.08, { size: 2.5, unit: "oz", cat: "28", store_brand: true }),
  // ... and the words themselves as common as in the price list (a word is read as a misspelling by listing counts)
  ...Array.from({ length: 520 }, (_, i) => row(`Fridge Fun Kitchen Magnet: Butter, Spaghetti, Paper, Design ${i + 1}`, "Fridge Fun", 3, { cat: "18", dept: "Home", stock: "Not available" })),
  // the fresh aisles (review of 2026-12-23, S1): Walmart ships nothing from them, so every listing there is "Not available"
  row("Great Value Large White Eggs, 12 Count", "Great Value", 1.97, { size: 12, unit: "ct", cat: "2", store_brand: true, stock: "Not available" }),
  row("Marketside Cage Free Large Brown Eggs, 18 Count", "Marketside", 3.93, { size: 18, unit: "ct", cat: "2", stock: "Not available" }),
  row("Reese's Peanut Butter Eggs, 7.2 oz", "Reese's", 4.56, { size: 7.2, unit: "oz", cat: "9" }),
  row("Dubble Bubble Eggs, 5 oz Bag", "Dubble Bubble", 0.98, { size: 5, unit: "oz", cat: "9" }),
  row("Way To Celebrate Plastic Easter Eggs, 48 Count", "Way To Celebrate", 2.98, { size: 48, unit: "ct", cat: "22", dept: "Party & Occasions" }),
  row("Organic Bananas, Bunch", "Fresh Produce", 0.98, { cat: "1", stock: "Not available" }),
  row("Wyler's Light Banana Drink Mix, 8 Count", "Wyler's Light", 1.98, { size: 8, unit: "ct", cat: "10" }),
  row("Gerber 2nd Foods Bananas, 4 oz", "Gerber", 0.98, { size: 4, unit: "oz", cat: "13", dept: "Baby" }),
  row("Red Seedless Grapes, Bag", "Fresh Produce", 4.43, { cat: "1", stock: "Not available" }),
  row("Big Shot Grape, 16 fl oz", "Big Shot", 1.25, { size: 16, unit: "fl oz", cat: "10" }),
  row("Zipfizz Grape, 3 Count", "Zipfizz", 4.88, { size: 3, unit: "ct", cat: "10" }),
  // ... and a word the cans own: four cans of peas to one fresh listing
  row("Great Value Sweet Peas, 15 oz Can", "Great Value", 0.6, { size: 15, unit: "oz", cat: "6", store_brand: true, stock: "Not available" }),
  row("Del Monte Sweet Peas, 15 oz Can", "Del Monte", 1.28, { size: 15, unit: "oz", cat: "6", stock: "Not available" }),
  row("Libby's Sweet Peas, 15 oz Can", "Libby's", 0.98, { size: 15, unit: "oz", cat: "6", stock: "Not available" }),
  row("Green Giant Sweet Peas, 8.5 oz Can", "Green Giant", 1.08, { size: 8.5, unit: "oz", cat: "6", stock: "Not available" }),
  row("Marketside Sugar Snap Peas, 8 oz", "Marketside", 3.77, { size: 8, unit: "oz", cat: "1", stock: "Not available" }),
];

let db, packDir;
before(async () => {
  const tmp = fs.mkdtempSync(path.join(os.tmpdir(), "sfb-search-"));
  const pub = path.join(tmp, "store", "build", "published");
  fs.mkdirSync(pub, { recursive: true });
  fs.writeFileSync(path.join(pub, "items.jsonl.gz"), zlib.gzipSync(ROWS.map((r) => JSON.stringify(r)).join("\n") + "\n"));
  fs.writeFileSync(path.join(pub, "manifest.json"), JSON.stringify({ version: "test-1", published: "2026-10-09T00:00:00Z" }));
  // two equivalents (barcodes Walmart does not sell): one valued at the store-brand tier
  const idn = path.join(tmp, "store", "identify"); fs.mkdirSync(idn, { recursive: true });
  const eqs = [{ upc: "00196633831439", name: "Energy Drink", brand: "Kirkland", quantity: "12 oz", base_qty: 12, base_unit: "fl oz", pack: 1, est_price: 1.3, basis_id: ROWS[0].id, basis_name: ROWS[0].name, basis_price: ROWS[0].price, basis_count: 6, store_brand_factor: 0.5, confidence: "high", score: 1.1 },
               { upc: "00012345678905", name: "Sparkling Water", brand: "LaCroix", quantity: "12 fl oz", base_qty: 12, base_unit: "fl oz", pack: 1, est_price: 0.8, basis_id: ROWS[0].id, basis_name: ROWS[0].name, basis_price: ROWS[0].price, basis_count: 4, store_brand_factor: null, confidence: "medium", score: 0.8 }];
  fs.writeFileSync(path.join(idn, "equivalents.jsonl.gz"), zlib.gzipSync(eqs.map((e) => JSON.stringify(e)).join("\n") + "\n"));
  execFileSync(process.execPath, [path.join(APP, "tools", "build-db.mjs"), "--store", path.join(tmp, "store"), "--out", path.join(tmp, "db")], { stdio: "ignore" });
  packDir = path.join(tmp, "db");
  db = await openPack(packDir);
});

const top = (q) => db.search(q, 10);

test("a word that matches nothing together is dropped by how little it says, not how rare it is", () => {
  const r = top("great value dry pinto beans");
  assert.equal(r.relaxed, true);
  assert.deepEqual(r.dropped, ["dry"]);
  assert.equal(r.items[0].name, "Great Value Pinto Beans, 32 oz");
});

test("the item a query names (its head noun) comes before things that merely carry the word", () => {
  const r = top("huggies diapers");
  assert.equal(r.items[0].name, "Huggies Little Movers Baby Diapers, Size 4, 60 Count");
});

test("every query still returns something", () => {
  for (const q of ["pinto", "dry beans", "zzzz", "huggies size 4", "yeast packets"]) {
    const r = top(q);
    if (q !== "zzzz") assert.ok(r.items.length > 0, q);
  }
});

test("a query word that is only part of a brand does not earn the brand bonus", () => {
  const r = top("tomato sauce");
  assert.match(r.items[0].name, /^Hunt's Tomato Sauce/);
});

test("the single item ranks before its (6 pack) listing", () => {
  const names = top("hunts tomato sauce").items.map((it) => it.name);
  assert.ok(names.indexOf("Hunt's Tomato Sauce, 15 oz Can") < names.indexOf("(6 pack) Hunt's Tomato Sauce, 15 oz Can"));
});

test("hyphenated brands are found typed joined: jello finds Jell-O first", () => {
  const r = top("jello");
  assert.equal(r.items[0].brand, "Jell-O");
});

// ---- other chains' store brands (data/brands.json, 2026-10-19): the brand words are set aside and Walmart's own brand ranks first
test("a query naming another store's brand ranks Walmart's own brand first and says so", () => {
  const r = top("kirkland chicken noodle soup");
  assert.deepEqual(r.otherBrand, { brand: "Kirkland", store: "Costco" });
  assert.equal(r.relaxed, false); assert.deepEqual(r.dropped, []);
  assert.equal(r.items[0].name, "Great Value Chicken Noodle Condensed Soup, 10.5 oz Can");
  assert.ok(r.items.some((it) => /Campbell/.test(it.name)), "the national brands still follow");
  const two = top("clancys chicken noodle soup");              // typed without its apostrophe
  assert.equal(two.otherBrand.store, "Aldi"); assert.equal(two.items[0].name, "Great Value Chicken Noodle Condensed Soup, 10.5 oz Can");
  const three = top("simply nature chicken noodle soup");       // a two-word brand
  assert.equal(three.otherBrand.brand, "Simply Nature");
  assert.equal(top("members mark chicken noodle soup").otherBrand, null, "Member's Mark is Walmart-owned: searched as typed");
  const plain = top("chicken noodle soup");                   // without a brand the usual ranking holds (store brand +0.3 only)
  assert.equal(plain.otherBrand, null);
  assert.equal(top("kirkland").otherBrand, null, "a brand alone is still searched for as typed");
});

test("an equivalent valued at the store-brand tier says so through the pack", () => {
  const k = db.lookupEquivalent(196633831439), l = db.lookupEquivalent(12345678905);
  assert.equal(k.storeTier, true); assert.equal(k.confidence, "high"); assert.equal(k.estCents, 130);
  assert.equal(l.storeTier, false); assert.equal(l.confidence, "medium");
});

test("the pack manifest carries the brands, the barcode prefixes and the price ceiling", () => {
  const m = db.manifest;
  assert.equal(m.brands["kirkland signature"], "Costco"); assert.equal(m.brands["heinen's"], "Heinen's"); assert.equal(m.brands["happy belly"], "Amazon");
  assert.deepEqual(m.prefixes["0096619"], { store: "Costco", brand: "Kirkland Signature" });
  assert.equal(m.prefixes["0030034"].store, "Giant Eagle");
  assert.equal(m.priceCeiling, 15000);
});

test("a bundle listing's count is read from the pack, never derived from rounded prices", () => {
  const it = db.search("dixie bath cups", 5).items[0];
  assert.equal(it.packListing, true); assert.equal(it.listingCents, 250); assert.equal(it.listingPack, 200);   // 250 / 1 would say 250
  const hunts = db.search("hunts tomato sauce", 10).items.find((x) => x.name.startsWith("(6 pack)"));
  assert.equal(hunts.packListing, false, "a row without the flag is not a bundle unit");
});

test("when no item has every word, a count goes first, then a brand word, and the product stays (food-bank photos, 2026-10-21)", () => {
  const pop = top("skinny pop 28");
  assert.deepEqual(pop.dropped, ["28"], "the 28 bags, not the word pop");
  assert.match(pop.items[0].name, /^SkinnyPop/);
  const spice = top("stonemill rosemary");
  assert.deepEqual(spice.dropped, ["stonemill"], "Aldi's Stonemill rosemary is valued as rosemary, not as a Stonemill Kitchens dip");
  assert.match(spice.items[0].name, /Rosemary/);
});

test("Walmart's own brand ranks first for another chain's brand only among the things the food bank receives", () => {
  const r = top("giant eagle pumpkin");
  assert.equal(r.otherBrand?.store, "Giant Eagle");
  assert.equal(r.items[0].name, "Great Value 100% Pure Pumpkin, 15 oz", "canned pumpkin, not Mainstays pumpkin plates");
});

test("words the shelves typed differently from the listing: Chili Mac, Red Pack, Oven Fry (food-bank photos 6-10, 2026-10-21)", () => {
  const mac = top("chunky chili mac");
  assert.deepEqual(mac.dropped, [], "mac is a word of the listing, not only short for macaroni");
  assert.match(mac.items[0].name, /Chunky Chili Mac/);
  assert.match(top("red pack whole peeled tomatoes").items[0].name, /^Redpack/, "the brand typed as two words, not a Red Gold 6 pack");
  assert.match(top("oven fry").items[0].name, /Coating Mix/, "Kraft Oven Fry, not an air fry oven");
});

test("a brand Walmart has, set aside, still says what kind of item it is", () => {
  const r = top("mission pride fruit mix");
  assert.ok(r.dropped.includes("pride") && r.dropped.includes("mission"));
  assert.match(r.items[0].name, /Fruit Mix, 15 oz/, "Mission Pride makes canned fruit: the canned fruit mix, not a reptile food");
});

test("a box priced as one of its pieces, and the product's other sizes (owner, 2026-10-21: individual, box, count of)", () => {
  const box = top("rice krispies treats 26.4 oz 12 count").items.find((x) => x.name.startsWith("Rice Krispies Treats Original Chewy Marshmallow Snack Bars, 26.4"));
  assert.equal(box.pack, 1, "the box is one listing");
  assert.equal(box.pieces, 12, "its 12 bars, for pricing one of them");
  const find = (q, re) => top(q).items.find((x) => re.test(x.name));
  assert.equal(find("rice krispies treats 40 ct", /40 Ct/).pieces, 40, "a count size is its pieces");
  assert.equal(find("rice krispies treats 2.2 oz", /2\.2 oz/).pieces, 1, "a single bar");
  assert.equal(find("rice krispies treats 26.4 oz 12 count", /^\(2 pack\)/).pieces, 2, "a bundle is priced one box at a time");
  const sizes = db.sizes(box.rank).map((x) => x.name);
  assert.ok(sizes.some((n) => /2\.2 oz/.test(n)), "the single bar");
  assert.ok(sizes.some((n) => /20 Count/.test(n)) && sizes.some((n) => /40 Ct/.test(n)), "the other boxes");
  assert.ok(!sizes.some((n) => /^\(2 pack\)/.test(n)), "not a bundle of the same box");
  assert.ok(!sizes.some((n) => /Cereal/.test(n)), "not the cereal of the same brand");
  assert.ok(!sizes.some((n) => n === box.name), "not the item itself");
});

test("another chain's brand: Walmart's own brand first when it carries every other word, not only when it is named by them", () => {
  const r = top("giant eagle honey nut toasted oats");
  assert.equal(r.otherBrand?.store, "Giant Eagle");
  assert.match(r.items[0].name, /^Great Value Honey Nut Toasted Oats Cereal/, "the store-brand twin, not Weight Watchers");
});

test("pet food and baby food come first only when the query is for a pet or a baby (food-bank photos 16-20)", () => {
  assert.match(top("earthly grains roasted chicken rice").items[0].name, /Rice Pouch/, "Aldi's rice side is valued as the rice pouch, not dog food");
  assert.match(top("dog food roasted chicken").items[0].name, /Dog Food/);
  assert.match(top("sweet corn").items[0].name, /Whole Kernel Corn/, "canned corn, not a baby-food jar");
  assert.match(top("baby sweet corn").items[0].name, /Glass Jar/);
});

test("bath tissue is toilet paper: Kirkland's 30 rolls are valued as Walmart's own 30 rolls (food-bank photos 21-22)", () => {
  const r = top("kirkland bath tissue 30 rolls");
  assert.equal(r.otherBrand?.store, "Costco");
  assert.match(r.items[0].name, /^Great Value .*Toilet Paper, 30/);
  assert.ok(top("toilet paper").items.some((x) => /Bath Tissue/.test(x.name)), "and the other way round");
});

// ---- everyday words (owner's review, 2026-12-22): what a donor most likely gave comes first
const price = (it) => it.priceCents / 100;

test("a plain word leads with the ordinary single unit: no food-service can, no case of 12 in the first three", () => {
  const r = top("green beans");
  assert.equal(r.items[0].name, "Great Value Cut Green Beans, 14.5 oz Can", "the store brand's ordinary can, on the home store's shelf");
  for (const it of r.items.slice(0, 3)) {
    assert.ok(it.size < 20 && it.pack <= 1, `${it.name}: a single ordinary can`);
    assert.ok(price(it) <= 1.5, `${it.name}: an ordinary price`);
  }
  const names = r.items.map((it) => it.name);
  assert.ok(names.indexOf("Hanover Green Beans, 14.5 oz (Pack of 12)") > 4 && names.indexOf("Allens Green Beans 101Oz") > 4, "the case and the 101 oz can follow every ordinary can");
});

test("a size or a count typed says which one is meant: the big can and the case are found as before", () => {
  assert.equal(top("allens green beans 101 oz").items[0].name, "Allens Green Beans 101Oz");
  assert.equal(top("green beans 101 oz").items[0].size, 101);
  assert.equal(top("green beans pack of 12").items[0].pack, 12);
  assert.equal(top("great value green beans 14.5 oz").items[0].name, "Great Value Cut Green Beans, 14.5 oz Can");
});

test("a premium jar named in two words does not lead the shelf it stands on", () => {
  const r = top("peanut butter");
  assert.match(r.items[0].name, /^Great Value Creamy Peanut Butter/);
  assert.ok(r.items.slice(0, 3).every((it) => price(it) < 3), "the first three are ordinary jars");
  assert.ok(r.items.findIndex((it) => it.brand === "Nuts 'N More") >= 5, "the $10.42 jar after the five ordinary ones");
  assert.equal(top("nuts n more peanut butter").items[0].brand, "Nuts 'N More", "named, it is still first");
});

test("what the store can sell today, at an ordinary price, before a listing nobody can buy and a box at twice the price", () => {
  const r = top("coffee");
  assert.equal(r.items[0].name, "Great Value Classic Roast Ground Coffee, 11.3 oz");
  assert.ok(r.items.slice(0, 3).every((it) => price(it) < 8 && !it.unavailable), "ordinary bags first");
  const names = r.items.map((it) => it.name);
  assert.ok(names.indexOf("The Original Donut Shop Coffee") >= 5 && names.indexOf("Hualalai Estate Kona Coffee") >= 5);
});

test("the fresh aisles: eggs are eggs before candy eggs, bananas before a banana drink, and a word the cans own stays with them", () => {
  // Walmart ships nothing from Produce and Dairy & Eggs, so "Not available" is not counted against a listing there
  assert.equal(top("eggs").items[0].name, "Great Value Large White Eggs, 12 Count");
  assert.ok(top("eggs").items.findIndex((it) => it.cat === 22) > top("eggs").items.findIndex((it) => it.name.startsWith("Marketside")), "the other carton before the plastic eggs");
  assert.equal(top("bananas").items[0].name, "Organic Bananas, Bunch");
  assert.equal(top("grapes").items[0].name, "Red Seedless Grapes, Bag", "the plural typed is the fruit, not a Grape drink");
  // four cans of peas to one fresh listing: the can a food bank is given stays first
  assert.equal(top("peas").items[0].cat, 6);
  assert.match(top("peas").items[0].name, /Sweet Peas/);
  // elsewhere a listing nobody can buy today still goes after one in stock (the rule of 2026-12-22 stands)
  assert.ok(!top("coffee").items[0].unavailable);
  assert.match(top("peanut butter eggs").items[0].name, /^Reese's Peanut Butter Eggs/, "named, the candy is still first");
});

test("word order: dish soap is a soap, a soap dish a dish", () => {
  assert.match(top("dish soap").items[0].name, /^Dawn Ultra Dish Soap/);
  assert.equal(top("soap dish").items[0].name, "Mainstays Soap Dish");
});

test("a word that is only part of a brand, or a brand in another department, does not lead", () => {
  assert.match(top("razors").items[0].name, /Disposable Razors/, "razors, not the scooter brand Razor");
  assert.match(top("corn").items[0].name, /Whole Kernel Corn/, "canned corn, not the pet treat brand Pup Corn");
  assert.match(top("pup corn").items[0].name, /^PUP CORN/, "the brand named whole still finds it");
});

test("the word as typed comes before a listed synonym of it", () => {
  assert.match(top("ramen").items[0].name, /Ramen Noodles/, "ramen, not egg noodles");
  assert.match(top("egg noodles").items[0].name, /Egg Noodles/);
});

test("one product shows once: a barcode listed twice, and two barcodes nobody could tell apart", () => {
  const beans = top("green beans").items.filter((it) => it.brand === "The Allens");
  assert.equal(beans.length, 1, "one row for the two listings of barcode 00034700012247");
  assert.equal(beans[0].name, "Allens Green Beans 101Oz", "its primary listing, the one a scan answers with");
  const stuffing = db.search("chicken stuffing", 40).items.filter((it) => it.name === "Great Value Chicken Stuffing 6oz");
  assert.equal(stuffing.length, 1, "same brand, name, size and price: one row");
  // nothing is removed from the pack: every barcode still answers a scan
  for (const upc of [406739799503, 406739799343]) assert.equal(db.lookupUpc(upc).length, 1, `barcode ${upc}`);
  assert.deepEqual(db.lookupUpc(34700012247).map((it) => it.name), ["Allens Green Beans 101Oz", "Allens Canned Green Beans, 101 oz Can"], "both listings, the primary first");
});

test("spelling: a misspelled word is corrected before a correctly spelled one is dropped", () => {
  const r = top("peanut buter");
  assert.deepEqual(r.corrected, [{ from: "buter", to: "butter" }]);
  assert.deepEqual(r.dropped, [], "peanut is spelled correctly: never dropped to keep the toy brand Butera");
  assert.equal(r.relaxed, false);
  assert.match(r.items[0].name, /Peanut Butter/);
  const tp = top("toilet papr");
  assert.deepEqual(tp.corrected, [{ from: "papr", to: "paper" }]);
  assert.deepEqual(tp.dropped, []);
  assert.match(tp.items[0].name, /Toilet Paper/, "toilet paper, not paprika without the word toilet");
});

test("spelling: a word only a few listings carry, one letter from a common one, searches the common one as well", () => {
  const r = top("spagetti");
  assert.deepEqual(r.corrected, [{ from: "spagetti", to: "spaghetti" }]);
  assert.equal(r.items[0].name, "Great Value Spaghetti, 16 oz");
  assert.ok(r.items.some((it) => it.name === "Gia Russa Thin Spagetti, 32 oz"), "the listing spelled as typed is still there");
  assert.match(top("tomatoe sauce").items[0].name, /^Hunt's Tomato Sauce/, "tomatoe is tomato, not only the start of tomatoes");
  const none = top("spagheti");                                  // matches nothing as typed
  assert.deepEqual(none.corrected, [{ from: "spagheti", to: "spaghetti" }]);
  assert.equal(none.fuzzy, true);
  assert.deepEqual(top("spaghetti").corrected, [], "a correctly spelled word is left alone");
  assert.deepEqual(top("butera").corrected, [], "and so is a rare word typed whole (the brand Butera)");
});

test("spelling: with nothing to correct it to, the word that is not a word goes, not the real one", () => {
  const r = top("peanut bute");
  assert.deepEqual(r.dropped, ["bute"]);
  assert.match(r.items[0].name, /Peanut Butter/);
  const two = top("peanut papir");                              // one letter from "paper", which no peanut listing carries
  assert.deepEqual(two.dropped, ["papir"], "the guess goes, peanut stays");
  assert.deepEqual(two.corrected, []);
  assert.match(two.items[0].name, /Peanut/);
});

test("the gold set can say how high and how plain the right item must be: top, first, top3, distinct (tools/gold.mjs)", () => {
  const dir = fs.mkdtempSync(path.join(os.tmpdir(), "sfb-gold-"));
  const queries = [
    { q: "green beans", all: ["green beans"], top: 1, first: { max_price: 1.5 }, top3: { single: true, max_size: [16, "oz"], not: ["allens"] }, distinct: true },
    { q: "tomato sauce", all: ["tomato sauce"] },                                               // an entry without the new keys: the top 3, as before
    { q: "green beans 101 oz", all: ["green beans"], top: 1, first: { max_price: 1.5 }, top3: { max_size: [16, "oz"], not: ["allens"] } },
    { q: "hunts tomato sauce", all: ["(6 pack)"], top: 1 },
    { q: "green beans pack of 12", all: ["green beans"], top3: { single: true } },
  ];
  fs.writeFileSync(path.join(dir, "gold.json"), JSON.stringify({ queries }));
  execFileSync(process.execPath, [path.join(APP, "tools", "gold.mjs"), "--db", packDir, "--gold", path.join(dir, "gold.json"), "--json", path.join(dir, "out.json"), "--block", "0"], { stdio: "ignore" });
  const out = JSON.parse(fs.readFileSync(path.join(dir, "out.json"), "utf8"));
  assert.equal(out.total, 5); assert.equal(out.passed, 2, "the ordinary can first passes; so does the plain entry");
  const why = Object.fromEntries(out.misses.map((m) => [m.q, m.why.join("; ")]));
  assert.match(why["green beans 101 oz"], /the first result \$5\.58 is over \$1\.5/);
  assert.match(why["green beans 101 oz"], /result 1 101 oz is over 16 oz/);
  assert.match(why["green beans 101 oz"], /result 1 contains “allens”/);
  assert.equal(why["hunts tomato sauce"], "found at 2, wanted in the top 1");
  assert.match(why["green beans pack of 12"], /result 1 is a multipack or case/);
});
