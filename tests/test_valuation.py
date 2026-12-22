"""crawler/valuation.py: implausible prices are withheld and valued at an equivalent; never blank."""
import unittest

from crawler import valuation as V

CFG = {"price_sanity": {"floor": 0.10, "over_p99": 5, "caps": {"Food": 500, "default": 5000}}}


def row(i, name, price, cat="6", dept="Food", qty=None, unit=None, pack=1, flags=None, brand="Great Value", path=None):
    up = round(price / (qty * pack), 4) if qty else None
    return {"id": i, "upc": f"{i:014d}", "name": name, "brand": brand, "price": price, "cat": cat, "dept": dept,
            "base_qty": qty, "base_unit": unit, "pack": pack, "unit_price": up, "flags": list(flags or []),
            "path": path or "Home Page/Food/Pantry/Canned goods/Canned corn"}


def snapshot(extra):
    rows = {i: row(i, f"Great Value Whole Kernel Corn {i}", 1.0 + (i % 7) * 0.1, qty=15.25, unit="oz") for i in range(1, 400)}
    for r in extra:
        rows[r["id"]] = r
    return rows


class Bounds(unittest.TestCase):
    def test_range_is_the_cap_or_a_multiple_of_the_99th_percentile(self):
        rows = [row(i, "x", float(i)) for i in range(1, 101)]          # p99 = 100
        lo, hi, p99 = V.bounds(rows, CFG)["Food"]
        self.assertEqual((lo, hi, p99), (0.10, 500, 100))               # 5 x 100 = 500, the Food cap
        rows = [row(i, "x", i / 10) for i in range(1, 101)]            # p99 = 10
        self.assertEqual(V.bounds(rows, CFG)["Food"][1], 50)

    def test_placeholders_do_not_shape_the_range(self):
        rows = [row(i, "x", 1.0) for i in range(1, 100)] + [row(999, "Merchandise", 9000.0, flags=["placeholder"])]
        self.assertEqual(V.bounds(rows, CFG)["Food"][1], 5.0)


class Apply(unittest.TestCase):
    def test_an_absurd_price_is_withheld_and_valued_at_the_closest_comparable(self):
        rows = snapshot([row(1000, "Great Value Whole Kernel Corn 3", 3.26e21, qty=15.25, unit="oz")])
        withheld, bounds, dropped = V.apply(rows, CFG)
        r = rows[1000]
        self.assertTrue(r["price_withheld"]); self.assertIn("price_withheld", r["flags"])
        self.assertEqual(r["price"], 3.26e21, "Walmart's price is kept as listed for history and audits")
        self.assertIsNone(r["unit_price"])
        self.assertEqual(r["equiv"]["method"], "comparable item")
        self.assertTrue(1.0 <= r["equiv"]["price"] <= 1.7)
        self.assertEqual([w["id"] for w in withheld], [1000]); self.assertEqual(withheld[0]["raw_price"], 3.26e21)
        self.assertEqual(dropped, [])

    def test_a_one_cent_listing_is_withheld_too(self):
        rows = snapshot([row(1001, "Great Value Whole Kernel Corn 4", 0.01, qty=15.25, unit="oz")])
        V.apply(rows, CFG)
        self.assertTrue(rows[1001]["price_withheld"])
        self.assertGreater(rows[1001]["equiv"]["price"], 0.10)

    def test_without_a_comparable_the_per_unit_median_then_the_category_median(self):
        odd = row(1002, "Zqxv Unusual Imported Thing", 99999.0, qty=30.5, unit="oz", brand="Zqxv")
        rows = snapshot([odd])
        V.apply(rows, CFG, group_min=50)
        self.assertEqual(rows[1002]["equiv"]["method"], "median per-unit price of comparable items")
        self.assertAlmostEqual(rows[1002]["equiv"]["price"], round(1.3 / 15.25 * 30.5, 2), delta=0.5)
        nosize = row(1003, "Zqxv Unusual Imported Thing", 99999.0, brand="Zqxv")
        rows = snapshot([nosize])
        V.apply(rows, CFG)
        self.assertEqual(rows[1003]["equiv"]["method"], "median price of its category")
        self.assertEqual(rows[1003]["equiv"]["confidence"], "rough")
        self.assertGreater(rows[1003]["equiv"]["price"], 0)

    def test_a_placeholder_with_an_implausible_price_is_dropped(self):
        rows = snapshot([row(1004, "Merchandise", 7009.32, flags=["placeholder"])])
        withheld, _, dropped = V.apply(rows, CFG)
        self.assertNotIn(1004, rows)
        self.assertEqual(dropped, [(1004, "Food", "placeholder_price")]); self.assertEqual(withheld, [])

    def test_a_register_name_priced_like_a_pallet_is_dropped(self):
        rows = snapshot([row(1005, "Old El Paso Bold/Pri", 1042.0), row(1006, "ReadyWise 2160 Serving Emergency Food Bucket", 4599.99)])
        withheld, _, dropped = V.apply(rows, CFG)
        self.assertEqual(dropped, [(1005, "Food", "store_display")])
        self.assertEqual([w["id"] for w in withheld], [1006], "a full product name is withheld and valued, not dropped")

    def test_a_price_far_below_comparable_items_in_price_and_per_unit_is_withheld(self):
        rows = snapshot([])
        for r in rows.values():
            r["_kind"] = "corn"
        cheap = row(1007, "Great Value Whole Kernel Corn 9", 0.04, qty=15.25, unit="oz"); cheap["_kind"] = "corn"
        single = row(1008, "Great Value Whole Kernel Corn Snack Cup", 0.30, qty=1.0, unit="oz"); single["_kind"] = "corn"
        rows[1007], rows[1008] = cheap, single
        withheld, _, _ = V.apply(rows, {"price_sanity": {"floor": 0.01, "over_p99": 5, "caps": {"default": 5000}}})
        self.assertTrue(rows[1007].get("price_withheld"), "$0.04 for 15.25 oz when corn sells at $1.30")
        self.assertEqual(withheld[0]["why"], "far below comparable items")
        self.assertFalse(rows[1008].get("price_withheld"), "a small size is cheap per item but not per ounce")

    def test_a_price_far_above_the_item_s_in_stock_siblings_is_withheld(self):
        # 2026-10-19: one product line, many flavours; Walmart's feed carries stale flavour listings at 3-4x the line's price
        rows = snapshot([])
        for r in rows.values():
            r["_kind"] = "corn"
        flavours = ["Orange", "Grape Rush", "Cherry Cola", "Retro Vibe", "Astro Vibe", "Galaxy Vibe"]
        prices = [2.57, 2.28, 2.57, 2.57, 7.69, 4.40]          # 7.69 is inside the department's range: only the sibling rule sees it
        stock = ["Not available", "Not available", "Available", "Available", "Not available", "Available"]
        for i, (fl, p, st) in enumerate(zip(flavours, prices, stock)):
            r = row(2000 + i, f"CELSIUS Sparkling {fl}, Functional Energy Drink 12 fl oz Single Can", p, cat="10", qty=12.0, unit="fl oz", brand="CELSIUS",
                    path="Home Page/Food/Beverages/Energy Drinks")
            r["_kind"] = "energy drink"; r["stock"] = st
            rows[r["id"]] = r
        withheld, _, _ = V.apply(rows, CFG)
        self.assertTrue(rows[2004].get("price_withheld"), "$7.69 against in-stock siblings at $2.57")
        w = next(x for x in withheld if x["id"] == 2004)
        self.assertEqual(w["why"], "far above the same item's other variants")
        self.assertAlmostEqual(w["value"], 2.57, places=1, msg="valued from a sibling")
        self.assertEqual(w["method"], "comparable item")
        for i in (2000, 2001, 2002, 2003, 2005):
            self.assertFalse(rows[2000 + 0].get("price_withheld")); self.assertFalse(rows[i].get("price_withheld"), f"{i}: within 2.5x stays")
        self.assertNotIn("_why", rows[2004])
        # fewer than three in-stock siblings: no reference, nothing withheld
        rows2 = snapshot([])
        for r in rows2.values():
            r["_kind"] = "corn"
        for i, (p, st) in enumerate([(2.57, "Available"), (2.57, "Available"), (7.69, "Not available")]):
            r = row(3000 + i, f"CELSIUS Sparkling Flavour {i}, Energy Drink 12 fl oz", p, cat="10", qty=12.0, unit="fl oz", brand="CELSIUS"); r["_kind"] = "energy drink"; r["stock"] = st
            rows2[r["id"]] = r
        V.apply(rows2, CFG)
        self.assertFalse(rows2[3002].get("price_withheld"))
        # a count is too coarse a family (an electric and a manual toothbrush are both "1 ct"): never judged
        rows3 = snapshot([])
        for r in rows3.values():
            r["_kind"] = "corn"
        for i, (p, st) in enumerate([(19.97, "Available"), (19.97, "Available"), (19.97, "Available"), (299.94, "Available")]):
            r = row(4000 + i, f"Oral-B Toothbrush {i}", p, cat="15", qty=1.0, unit="ct", brand="Oral-B", dept="Personal Care"); r["_kind"] = "toothbrush"; r["stock"] = st
            rows3[r["id"]] = r
        V.apply(rows3, CFG)
        self.assertFalse(rows3[4003].get("price_withheld"))

    def test_a_price_far_above_the_same_kind_of_item_is_withheld(self):
        # 24 allergy tablets at $460.58 beside forty listings of tablets around $15 (owner's case, 2026-10-19); no size
        # was read from its name, so only the item price can be judged
        rows = snapshot([])
        for i in range(5000, 5040):
            r = row(i, f"Brand {i} Allergy Relief Tablets, 30 Count", 12.0 + (i % 9), cat="14", dept="Health and Medicine", qty=30.0, unit="ct", brand=f"Brand {i}")
            r["_kind"] = "tablets"; rows[i] = r
        big = row(5100, "Kirkland Signature Aller-Tec D 12 Hour, 24 Extended Release Tablets", 460.58, cat="14", dept="Health and Medicine", brand="Kirkland")
        big["_kind"] = "tablets"; rows[5100] = big
        # a large size is not an error: ten times the price, but the same price per tablet
        bulk = row(5101, "Brand Allergy Relief Tablets, 365 Count", 150.0, cat="14", dept="Health and Medicine", qty=365.0, unit="ct", brand="Bulk")
        bulk["_kind"] = "tablets"; rows[5101] = bulk
        cfg = {"price_sanity": {"floor": 0.10, "over_p99": 5, "caps": {"default": 5000}}}
        withheld, _, _ = V.apply(rows, cfg)
        self.assertTrue(rows[5100].get("price_withheld")); self.assertFalse(rows[5101].get("price_withheld"))
        w = next(x for x in withheld if x["id"] == 5100)
        self.assertEqual(w["why"], "far above the same kind of item"); self.assertLess(w["value"], 30.0)
        self.assertNotIn("_why", rows[5100])
        # a durable good (process.build marks it) is a model, not an error: an electric toothbrush beside manual ones
        rows2 = snapshot([])
        for i in range(6000, 6040):
            r = row(i, f"Brand {i} Soft Toothbrush, 1 Count", 2.0 + (i % 5) * 0.5, cat="15", dept="Personal Care", brand=f"Brand {i}"); r["_kind"] = "toothbrush"; rows2[i] = r
        io = row(6100, "Oral-B iO Series 5 Electric Toothbrush", 99.0, cat="15", dept="Personal Care", brand="Oral-B"); io["_kind"] = "toothbrush"; io["_durable"] = True; rows2[6100] = io
        V.apply(rows2, cfg)
        self.assertFalse(rows2[6100].get("price_withheld"))

    def test_an_out_of_stock_variant_takes_the_price_its_in_stock_siblings_agree_on(self):
        # owner's case, 2026-10-20: CELSIUS flavours; every in-stock one at $2.57, the out-of-stock ones stale
        def can(i, flavour, price, stock="Available", **kw):
            r = row(i, f"CELSIUS Sparkling {flavour}, Functional Energy Drink 12 fl oz", price, cat="10", qty=12.0, unit="fl oz", brand="CELSIUS", dept="Food")
            r["stock"] = stock; r.update(kw); return r
        rows = {}
        for i, fl in enumerate(["Orange", "Kiwi Guava", "Cherry Cola", "Playa Vibe", "Pink Lemonade"]):
            rows[7000 + i] = can(7000 + i, fl, 2.57)
        rows[7010] = can(7010, "Grape Rush", 2.28, stock="Not available")
        rows[7011] = can(7011, "Astro Vibe", 9.37, stock="Not available")
        rows[7012] = can(7012, "Wild Berry", 2.57, stock="Not available")                  # already at the line's price
        rows[7013] = can(7013, "Strawberry Passionfruit", 7.69)                             # in stock: its own price stays (the sibling rule judges it)
        rows[7014] = can(7014, "Tropical Vibe", 2.19, stock="Not available", flags=["store_price"])   # the store's shelf price is current
        rows[7015] = can(7015, "Peach Vibe", 2.28, stock="Not available", flags=["pack_listing"], listing_price=27.36, listing_pack=12)
        # a different line of the same brand and size: 12-packs are their own family (pack differs), and two in stock agree on nothing
        rows[7020] = can(7020, "Original Variety Pack", 21.47, pack=12); rows[7021] = can(7021, "Vibe Variety Pack", 21.47, pack=12); rows[7022] = can(7022, "Space Variety Pack", 19.98, stock="Not available", pack=12)
        changed, used = V.apply_family_prices(rows.values(), {"Food"})
        self.assertEqual((changed, used), (3, 1))
        for i in (7010, 7011, 7015):
            self.assertEqual(rows[i]["price"], 2.57); self.assertIn("family_price", rows[i]["flags"]); self.assertAlmostEqual(rows[i]["unit_price"], round(2.57 / 12, 4))
        self.assertEqual(rows[7010]["family_price_from"], 2.28); self.assertEqual(rows[7011]["family_price_from"], 9.37)
        self.assertEqual(rows[7015]["listing_price"], 30.84, "a bundle's price follows its unit")
        for i in (7012, 7013, 7014, 7022):
            self.assertNotIn("family_price", rows[i]["flags"])
        self.assertEqual(rows[7013]["price"], 7.69); self.assertEqual(rows[7014]["price"], 2.19); self.assertEqual(rows[7022]["price"], 19.98)
        # names that differ in more than a flavour are not one line: Lash Blast Fusion and Lash Blast Volume mascaras
        self.assertFalse(V._one_run_diff("covergirl lash blast fusion waterproof mascara 895 black brown".split(), "covergirl lash blast volume waterproof mascara 835 black brown".split()))
        self.assertTrue(V._one_run_diff("celsius sparkling grape rush functional energy drink".split(), "celsius sparkling orange functional energy drink".split()))
        # outside the consumable departments the rule does nothing
        rows2 = {i: can(i, f"Flavour {i}", 2.57 if i < 8005 else 9.0, stock="Available" if i < 8005 else "Not available", dept="Home") for i in range(8000, 8007)}
        self.assertEqual(V.apply_family_prices(rows2.values(), {"Food"}), (0, 0))
        # a line Walmart.com has none of in stock but the store's shelf has (store_price rows): the shelf is the reference,
        # and the shelf-priced rows themselves never change
        rows3 = {i: can(i, f"Shelf {i}", 2.19, stock="Not available", flags=["store_price"]) for i in range(9000, 9003)}
        rows3[9010] = can(9010, "Stale One", 9.37, stock="Not available")
        self.assertEqual(V.apply_family_prices(rows3.values(), {"Food"}), (1, 1))
        self.assertEqual(rows3[9010]["price"], 2.19); self.assertEqual([rows3[i]["price"] for i in range(9000, 9003)], [2.19] * 3)

    def test_a_low_price_two_same_size_listings_agree_on_is_kept(self):
        rows = snapshot([])
        for r in rows.values():
            r["_kind"] = "corn"
        a = row(1009, "Great Value Whole Kernel Corn 9", 0.04, qty=15.25, unit="oz"); a["_kind"] = "corn"
        b = row(1010, "Great Value No Salt Whole Kernel Corn 9", 0.04, qty=15.25, unit="oz"); b["_kind"] = "corn"
        rows[1009], rows[1010] = a, b
        V.apply(rows, {"price_sanity": {"floor": 0.01, "over_p99": 5, "caps": {"default": 5000}}})
        self.assertFalse(rows[1009].get("price_withheld")); self.assertFalse(rows[1010].get("price_withheld"))

    def test_an_equivalent_value_must_be_believable_for_its_kind(self):
        chairs = {i: row(i, f"Brand{i} Shiatsu Massage Chair Model {i}", 900.0 + i, cat="14", dept="Health and Medicine",
                         path="Home Page/Health and Medicine/Massage") for i in range(2000, 2040)}
        pills = {i: row(i, f"Equate Pain Reliever {i}", 5.0, cat="14", dept="Health and Medicine",
                        path="Home Page/Health and Medicine/Pain Relief") for i in range(3000, 3400)}
        rows = {**chairs, **pills}
        for r in chairs.values():
            r["_kind"] = "massage chair"
        odd = row(2100, "Zqxv Deluxe Zero Gravity Massage Chair", 99999.0, cat="14", dept="Health and Medicine",
                  path="Home Page/Health and Medicine/Massage")
        odd["_kind"] = "massage chair"; rows[2100] = odd
        V.apply(rows, CFG)
        self.assertGreater(rows[2100]["equiv"]["price"], 90, "never valued like a bottle of pain reliever")

    # ---- 2026-12-22: far above the other listings of the same product
    WHY = "far above the other listings of the same product"

    @staticmethod
    def can(i, name, price, size=30.0, stock="Not available", **kw):
        return dict(row(i, name, price, qty=size, unit="oz"), _kind="fruit cocktail", stock=stock, variants=[], **kw)

    def cans(self):
        # the owner's line as the list stands on 2026-12-22: every Great Value fruit cocktail out of stock online
        return [self.can(10315436, "Great Value Fruit Cocktail in Heavy Syrup, 30 oz", 2.78), self.can(10315492, "Great Value Fruit Cocktail in Heavy Syrup, 15.25 oz", 1.08, 15.25),
                self.can(10451003, "Great Value Fruit Cocktail in Juice, 15 oz", 1.78, 15.0)]

    def test_a_case_price_under_one_can_s_name_is_withheld(self):
        # owner's case: "Great Value Fruit Cocktail, 30 oz" at $21.55, no longer sold, beside the same can at $2.78
        cans = self.cans()
        odd = self.can(663086260, "Great Value Fruit Cocktail, 30 oz", 21.55)
        stale = self.can(10, "Great Value Fruit Cocktail in Juice, 30 oz", 5.98)          # 2x the line: not this rule's
        res = V.apply_line_outliers(cans + [odd, stale], {"Food"})
        self.assertTrue(odd.get("price_withheld")); self.assertIn("price_withheld", odd["flags"]); self.assertEqual(odd["_why"], self.WHY)
        self.assertEqual(odd["price"], 21.55, "Walmart's price stays on the row"); self.assertIsNone(odd["unit_price"])
        self.assertFalse(stale.get("price_withheld")); self.assertEqual(stale["flags"], [])
        self.assertEqual((res["rows"], res["withheld"], res["left"]), (1, 1, {"current": 0, "several_units": 0, "unconfirmed": 0}))
        self.assertEqual(res["judged"], 5, "the rows that had three references"); self.assertEqual(res["examples"][0]["action"], "withheld")
        for r in cans:
            self.assertFalse(r.get("price_withheld")); self.assertEqual(r["flags"], [])

    def test_one_threshold_six_times_the_median_and_three_times_the_dearest(self):
        def found(rows, i):
            return [r["id"] for r, _, _ in V.line_outliers(rows, {"Food"})[1]] == [i]
        self.assertTrue(found(self.cans() + [self.can(1, "Great Value Fruit Cocktail, 30 oz", 21.55)], 1))
        for price, why in ((16.50, "5.9x the median"), (9.99, "under both")):
            self.assertEqual(V.line_outliers(self.cans() + [self.can(1, "Great Value Fruit Cocktail, 30 oz", price)], {"Food"})[1], [], why)
        wide = self.cans() + [self.can(2, "Great Value Fruit Cocktail Gift Tin, 30 oz", 9.60)]             # the line's dearest: $0.32/oz
        self.assertEqual(V.line_outliers(wide + [self.can(3, "Great Value Fruit Cocktail, 30 oz", 21.55)], {"Food"})[1], [],
                         "2.2x the line's dearest listing: a line holds real differences")
        # the same threshold whether Walmart sells the references today or not (the old rule asked less of current ones)
        fresh = [dict(c, stock="Available") for c in self.cans()]
        self.assertEqual(V.line_outliers(fresh + [self.can(4, "Great Value Fruit Cocktail, 30 oz", 16.50)], {"Food"})[1], [])
        # two other listings are no line
        self.assertEqual(V.line_outliers(self.cans()[:2] + [self.can(5, "Great Value Fruit Cocktail, 30 oz", 21.55)], {"Food"}), (0, []))

    def test_the_same_size_decides_when_it_has_three_references(self):
        # three 30 oz cans at $2.78-$3.10 and three small ones that are cheap per ounce: against the 30 oz cans alone a
        # $17 can is 5.8x their median, so it is not found; the nearby sizes are asked only when the same size has fewer
        same = [self.can(i, f"Great Value Fruit Cocktail in Heavy Syrup {i}, 30 oz", p) for i, p in ((1, 2.78), (2, 2.94), (3, 3.10))]
        small = [self.can(10 + i, f"Great Value Fruit Cocktail in Heavy Syrup {i}, 16 oz", 0.60, 16.0) for i in range(3)]
        odd = self.can(9, "Great Value Fruit Cocktail in Heavy Syrup, 30 oz", 17.00)
        self.assertEqual(V.line_outliers(same + small + [odd], {"Food"})[1], [])
        self.assertEqual([r["id"] for r, _, _ in V.line_outliers(same[:2] + small + [self.can(9, "Great Value Fruit Cocktail in Heavy Syrup, 30 oz", 17.00)], {"Food"})[1]], [9],
                         "two 30 oz references: the five within twice the size decide")

    def test_only_references_that_are_the_same_product_may_withhold(self):
        def shampoo(i, name, price, size=8.5):
            return dict(row(i, name, price, cat="30", dept="Beauty", qty=size, unit="fl oz", brand="Paul Mitchell"), _kind="shampoo", stock="Not available", variants=[])
        others = [shampoo(1, "Paul Mitchell Tea Tree Special Shampoo, 8.5 Fl Oz", 5.10), shampoo(2, "Paul Mitchell Shampoo Two, Clarifying, 8.5 fl. oz.", 4.80),
                  shampoo(3, "Paul Mitchell Extra Body Daily Shampoo, 8.5 fl oz", 5.40), shampoo(4, "Paul Mitchell Forever Blonde Shampoo, 8.5 Fl Oz", 5.90)]
        marula = shampoo(9, "Paul Mitchell Marula Oil Rare Oil Replenishing Shampoo, 8.5 Fl Oz", 42.82)
        res = V.apply_line_outliers(others + [marula], {"Beauty"})
        self.assertFalse(marula.get("price_withheld"), "far above the brand's other shampoos, which are other products")
        self.assertEqual((res["rows"], res["withheld"], res["left"]["unconfirmed"]), (1, 0, 1)); self.assertEqual(res["examples"][0]["action"], "left: unconfirmed")
        # the same product at a seventh of the price, three times: half the product words of each pair are shared
        twins = [shampoo(20 + i, f"Paul Mitchell Marula Oil Rare Oil Replenishing Shampoo {n}, 8.5 Fl Oz", 6.10) for i, n in enumerate(("Travel", "Mini", "Duo"))]
        marula = shampoo(10, "Paul Mitchell Marula Oil Rare Oil Replenishing Shampoo, 8.5 Fl Oz", 42.82)
        res = V.apply_line_outliers(others + twins + [marula], {"Beauty"})
        self.assertTrue(marula.get("price_withheld")); self.assertEqual(res["withheld"], 1)

    def test_same_product_is_a_majority_of_shared_words_or_one_name_inside_the_other(self):
        def same(a, b, brand):
            return V._same_product(V.name_tokens(a, brand), V.name_tokens(b, brand))
        self.assertTrue(same("Great Value Fruit Cocktail, 30 oz", "Great Value Fruit Cocktail in Heavy Syrup, 30 oz", "Great Value"), "one name only says more")
        self.assertTrue(same("Mahatma Ready-to-Heat White Jasmine Rice, 8.8 oz Bag", "Mahatma Ready-to-Heat Chipotle Jasmine Rice, 8.8 oz Bag", "Mahatma"))
        # half the words shared and each name with a word of its own: the word that differs is the product
        self.assertFalse(same("Source Vital Frankincense Essential Oil, 0.23 Fl Oz", "Source Vital Lavender Essential Oil, 0.4 Fl Oz", "Source Vital"))
        self.assertFalse(same("Paul Mitchell Marula Oil Rare Oil Replenishing Shampoo, 7.5 Fl Oz", "Paul Mitchell Tea Tree Special Shampoo, 8.5 Fl Oz", "Paul Mitchell"))
        self.assertFalse(V._same_product(set(), {"soup"})); self.assertFalse(V._same_product(set(), set()))

    def test_one_unit_is_judged_against_single_units_only(self):
        # a pack read from a name can be wrong, and a single costs more per ounce than its multipack: real rows of the
        # 2026-10-21 list, three listings named "12 Pack" at $1.22 (one pouch's price) beside the real 12-pack at $16.85
        def pouch(i, price, pack, name="Wellness CORE Tiny Tasters Pate Adult Wet Cat Food, Natural, Protein-Rich, Grain Free, 1.75 Ounce Pouch, 12 Pack, Chicken"):
            return dict(row(i, name, price, cat="19", dept="Pets", qty=1.75, unit="oz", pack=pack, brand="Wellness"), _kind="wet cat food", stock="Not available", variants=[])
        def refs():
            return [pouch(i, 1.22, 12) for i in (221381188, 258680202, 611026695)]
        real = pouch(528392072, 16.85, 12)
        single = pouch(1, 1.40, 1, name="Wellness CORE Tiny Tasters Pate Adult Wet Cat Food, Natural, Protein-Rich, Grain Free, 1.75 Ounce Pouch, Chicken")
        for odd, reason in ((real, "several_units"), (single, "unconfirmed")):
            before = dict(odd, flags=list(odd["flags"]))
            res = V.apply_line_outliers(refs() + [odd], {"Pets"})
            self.assertEqual(odd, before); self.assertEqual((res["rows"], res["withheld"], res["left"][reason]), (1, 0, 1), reason)
        # the same single beside three single units at a sixth of its price is what the rule is for
        singles = [pouch(10 + i, 0.20, 1, name=single["name"]) for i in range(3)]
        dear = pouch(2, 1.40, 1, name=single["name"])
        self.assertEqual(V.apply_line_outliers(singles + [dear], {"Pets"})["withheld"], 1); self.assertTrue(dear["price_withheld"])

    def test_a_row_is_judged_only_with_a_real_brand_and_a_size_the_build_trusts(self):
        refs = self.cans()
        for change, why in (({"flags": ["size_conflict"]}, "Walmart's size field contradicts the name"), ({"flags": ["unit_price_suspect"], "unit_price": None}, "per-unit price dropped"),
                            ({"unit_price": None}, "no per-unit price: the build did not trust the size"), ({"flags": ["placeholder"]}, "placeholder"),
                            ({"_durable": True}, "a durable good"), ({"base_unit": "ct"}, "a count"), ({"dept": "Home"}, "not a consumable department")):
            odd = dict(self.can(9, "Great Value Fruit Cocktail, 30 oz", 21.55), **change)
            res = V.apply_line_outliers([dict(r, flags=[]) for r in refs] + [odd], {"Food"})
            self.assertFalse(odd.get("price_withheld"), why); self.assertEqual((res["rows"], res["withheld"]), (0, 0), why)
        for brand in ("ONLINE", "Unbranded", "Generic", " unbranded "):
            rows = [dict(r, brand=brand, flags=[]) for r in refs + [self.can(9, "Great Value Fruit Cocktail, 30 oz", 21.55)]]
            self.assertEqual(V.apply_line_outliers(rows, {"Food"})["judged"], 0, f"'{brand}' is no brand: its rows are no line")
        # and a reference whose size is not trusted is no reference: two are left, too few to judge
        rows = [dict(refs[0], flags=["size_conflict"])] + refs[1:] + [self.can(9, "Great Value Fruit Cocktail, 30 oz", 21.55)]
        self.assertEqual(V.line_outliers(rows, {"Food"}), (0, []))

    def test_a_listing_sold_today_or_named_as_several_units_is_counted_and_left(self):
        today = self.can(9, "Great Value Fruit Cocktail, 30 oz", 21.25, stock="Available")
        shelf = self.can(10, "Great Value Fruit Cocktail, 30 oz", 21.25, flags=["store_price"])
        case = self.can(11, "Great Value Fruit Cocktail, 30 oz, Case of 6", 21.55)                 # a count the build did not read
        bundle = self.can(12, "Great Value Fruit Cocktail Variety Bundle, 30 oz", 21.55)
        pack = dict(self.can(13, "Great Value Fruit Cocktail, 30 oz, 6 Pack", 21.55, pack=6), unit_price=round(21.55 / 180, 4))
        pack["price"] = 150.0                      # a multipack far above its line: the build's own pack reading is not this rule's to judge
        cut = self.can(14, "Great Value Fruit Cocktail, 30 oz, (p", 21.55)                        # the name ends where its count began
        comma = self.can(15, "Great Value Fruit Cocktail, 30 Oz, ", 21.55)
        for odd, reason in ((today, "current"), (shelf, "current"), (case, "several_units"), (bundle, "several_units"), (pack, "several_units"),
                            (cut, "several_units"), (comma, "several_units")):
            before = dict(odd, flags=list(odd["flags"]))
            res = V.apply_line_outliers(self.cans() + [odd], {"Food"})
            self.assertEqual(odd, before, "counted, never changed")
            self.assertEqual((res["rows"], res["withheld"], res["left"][reason]), (1, 0, 1), reason)
        # the rule never reads a pack count: the case keeps pack 1 and is not flagged (normalize and resolve_packs read packs)
        self.assertEqual((case["pack"], case["flags"]), (1, []))

    def test_the_next_build_gives_the_same_answer(self):
        def snap(rows):
            return [dict(r, flags=list(r["flags"])) for r in rows]
        # a $60 can and an $18 can on the owner's line: the first is far above everything, the second is not 3x the first
        rows = self.cans() + [self.can(9, "Great Value Fruit Cocktail, 30 oz", 60.00), self.can(13, "Great Value Fruit Cocktail in Juice, 30 oz", 18.00)]
        first = V.apply_line_outliers(rows, {"Food"})
        self.assertEqual((first["rows"], first["withheld"]), (1, 1)); self.assertTrue(rows[3]["price_withheld"]); self.assertFalse(rows[4].get("price_withheld"))
        after = snap(rows)
        second = V.apply_line_outliers(rows, {"Food"})
        self.assertEqual(rows, after, "running the rule on its own output changes nothing")
        self.assertEqual((second["rows"], second["withheld"]), (0, 0))
        self.assertEqual(second["judged"], first["judged"] - 1, "the row withheld before is a reference at its own price, not judged again")
        # were a withheld row dropped from the references, the $18 can would be found on the next build: against the
        # three cheap cans alone it is 6.5x their median and 5x the dearest
        self.assertEqual([r["id"] for r, _, _ in V.line_outliers([r for r in rows if r["id"] != 9], {"Food"})[1]], [13])
        # and a row left alone is found again, and left again, on every build
        rows = self.cans() + [self.can(11, "Great Value Fruit Cocktail, 30 oz", 21.25, stock="Available")]
        before = snap(rows)
        for _ in range(2):
            res = V.apply_line_outliers(rows, {"Food"})
            self.assertEqual((res["rows"], res["withheld"], res["left"]["current"]), (1, 0, 1)); self.assertEqual(rows, before)

    def test_the_rows_of_the_review_with_their_real_references(self):
        # tests/fixtures/line-rows.json: twelve rows of the 2026-12-22 review, each with every listing of its line within
        # twice its size, as the unchanged code's candidate had them (real names, prices, packs, flags and stock)
        import json, pathlib
        lines = json.loads((pathlib.Path(__file__).parent / "fixtures" / "line-rows.json").read_text())
        real = {22790216: ("Sprite Lemon-Lime Caffeine Free Soda Pop Glass Bottle, 355 mL", 2.57), 47520206: ("Paul Mitchell Marula Oil Rare Oil Replenishing Shampoo, 7.5 Fl Oz", 42.82),
                792551120: ("Fruitables Whole Jerky Roasted Chicken Breast Dog Treats, 12oz Dry Jerky Treats", 28.60),
                17235747: ("Resolve Easy Clean Pro Carpet Cleaner Gadget + Foam Spray Refill, 22oz", 26.26), 38435972: ("M&M's Storybook & Puzzles Milk Chocolate Candy, 4 Oz.", 10.51),
                46480207: ("Pure Balance Grain Free Salmon Freeze Dried Cat Treats, 0.7 Oz", 5.23), 132833916: ("Meow Mix Brushing Bites Cat Dental Treats Made with Real Tuna - 2.25-Ounce", 2.80),
                491589683: ("Great Value Collagen Drink Mix, Strawberry Lemonade, 2.2 oz", 5.28), 13281917: ("Six Star Pro 100% Whey Protein Plus, 32g Ultra-Pure Whey Protein Powder, Vanilla, 2lbs", 17.96),
                47236010: ("Quaker Instant Oatmeal Express Cup, Apples & Cinnamon, 1.51 Oz", 1.24),
                # found by reading every withheld row of the first rebuild: a real 12-pack beside three "12 Pack" listings
                # at one pouch's price; an oil that costs more than the brand's other oils; two cases whose names are cut
                528392072: ("Wellness CORE Tiny Tasters Pate Adult Wet Cat Food, Natural, Protein-Rich, Grain Free, 1.75 Ounce Pouch, 12 Pack (Chicken & Turkey)", 16.85),
                904837157: ("Source Vital Frankincense Essential Oil, 0.23 Fl Oz", 42.94),
                19475534: ("Goya Small Red Beans, 15.5 Oz (pack Of 2", 30.88), 37181955: ("Generic Hapi Snacks Hot Wasabi Peas, 4.23 Oz, (p", 26.40),
                # open, not a result to keep: the owner's single can at $3.82 is likely a stale price, but its line's
                # 12 fl oz listings reach $0.21 a fluid ounce (the Coca-Cola Coffee four-packs), so $0.32 is 1.5x the
                # dearest, not 3x; the rule does not find it and it is left alone, not guessed at (DECISIONS 2026-12-22)
                10535208: ("Coca-Cola Soda Pop Can, 12 fl oz", 3.82)}
        for i, (name, price) in real.items():
            rows = lines[str(i)]
            r = next(x for x in rows if x["id"] == i)
            self.assertEqual((r["name"], r["price"], r["stock"]), (name, price, "Not available"))
            before = [dict(x, flags=list(x["flags"])) for x in rows]
            res = V.apply_line_outliers(rows, {r["dept"]})
            self.assertFalse(r.get("price_withheld"), name); self.assertEqual(res["withheld"], 0, f"nor any other row within reach of {name}")
            self.assertEqual(rows, before, "no price withheld, no pack re-read, no flag added")
        # the owner's row is still withheld, beside the same can at $2.78
        rows = lines["663086260"]
        res = V.apply_line_outliers(rows, {"Food"})
        by = {x["id"]: x for x in rows}
        self.assertEqual((by[663086260]["name"], by[663086260]["price"], by[10315436]["price"]), ("Great Value Fruit Cocktail, 30 oz", 21.55, 2.78))
        self.assertTrue(by[663086260].get("price_withheld")); self.assertEqual(by[663086260]["_why"], self.WHY)
        self.assertEqual(res["withheld"], 1); self.assertFalse(by[10315436].get("price_withheld"))

    def test_other_variants_kinds_and_sizes_are_other_lines(self):
        def soup(i, price, **kw):
            return {**row(i, f"Campbell's Tomato Soup {i}, 10.75 oz", price, qty=10.75, unit="oz", brand="Campbell's"),
                    "_kind": "soup", "stock": "Not available", "variants": [], **kw}
        refs = [soup(i, 1.26) for i in range(1, 5)]
        others = [soup(20, 25.00, variants=["low sodium"]), soup(21, 25.00, _kind="chili"), soup(26, 7.40)]     # 5.9x: under LINE_FACTOR
        self.assertEqual(V.line_outliers(refs + others, {"Food", "Pets"})[1], [])
        self.assertEqual([r["id"] for r, _, _ in V.line_outliers(refs + others + [soup(27, 25.00)], {"Food"})[1]], [27])
        # a 5 oz tin is no reference for a 10.75 oz can: more than LINE_SIZE_BAND apart
        tins = [dict(soup(30 + i, 1.0), base_qty=5.0, unit_price=0.2) for i in range(4)]
        self.assertEqual(V.line_outliers(tins + [soup(40, 9.0)], {"Food"}), (4, []), "the tins judge each other; the can is outside their 2x size band")

    def test_plausible_prices_are_untouched(self):
        rows = snapshot([])
        before = {i: dict(r) for i, r in rows.items()}
        withheld, _, _ = V.apply(rows, CFG)
        self.assertEqual(withheld, []); self.assertEqual(rows, before)


if __name__ == "__main__":
    unittest.main()
