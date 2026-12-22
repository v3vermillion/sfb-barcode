import { test } from "node:test";
import assert from "node:assert/strict";
import { tokenize, uniqueTokens, normalizeText, headNoun } from "../public/js/tokenize.js";

test("tokenizer splits sizes, keeps decimals, drops punctuation", () => {
  assert.deepEqual(tokenize("Great Value Golden Sweet Whole Kernel Corn, Canned Corn, 15.25 oz Can"), ["great", "value", "golden", "sweet", "whole", "kernel", "corn", "canned", "corn", "15.25", "oz", "can"]);
  assert.deepEqual(tokenize("Bush's Best 16oz"), ["bushs", "best", "16", "oz"]);
  assert.deepEqual(tokenize("Pen+Gear  2-Pack"), ["pen", "gear", "2", "pack"]);
  assert.deepEqual(tokenize("Café Bustelo"), ["cafe", "bustelo"]);
});

test("percent stays a word so '2% milk' finds 2% milk", () => {
  assert.deepEqual(tokenize("Great Value 2% Reduced Fat Milk, 1 Gallon"), ["great", "value", "2", "percent", "reduced", "fat", "milk", "1", "gallon"]);
  assert.deepEqual(tokenize("2% milk"), ["2", "percent", "milk"]);
});

test("unique tokens are sorted and deduplicated", () => {
  assert.deepEqual(uniqueTokens("corn Corn CORN 15.25 oz"), ["15.25", "corn", "oz"]);
  assert.equal(normalizeText("A&W Root Beer"), "a and w root beer");
});

// what a listing is (its head noun): the search ranks the thing a query names before things that carry the word
test("head noun: what it is packed in, what it is free of and the form it comes in are not what it is (owner's review, 2026-12-22)", () => {
  const is = (name, head) => assert.equal(headNoun(name), head, name);
  is("Great Value Cut Green Beans, 14.5 oz Can", "beans");
  is("Great Value Chunk Light Tuna in Water, 5 oz", "tuna");
  is("Valley Fresh 100% Natural White and Dark Canned Chicken in Water, 10 Ounce", "chicken");
  is("Great Value Sliced Peaches in Heavy Syrup, 15 oz", "peaches");
  is("Van Camp's Pork and Beans in Tomato Sauce, 15 oz", "beans");
  is("Hunt's Tomato Sauce, 15 oz Can", "sauce");
  is("Great Value Olive Oil, 17 fl oz", "oil");
  is("Suave Kids 3 in 1 Shampoo Conditioner Body Wash", "wash");
  is("Great Value 0 Sugar, Chocolate Reduced Fat Ice Cream, 48 fl oz", "cream");
  is("Monster Energy Zero Sugar, Sugar Free Energy Drink, 16 fl oz", "drink");
  is("Hunt's No Salt Added Tomato Sauce, 8 oz", "sauce");
  is("Great Value Iodized Salt, 26 oz", "salt");
  is("Coca-Cola Zero Sugar", "sugar");
  is("Equate Ibuprofen Tablets, 200 mg, Pain Reliever and Fever Reducer, 100 Count", "ibuprofen");
});
