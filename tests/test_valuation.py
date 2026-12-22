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

    # ---- 2026-12-22: far above the other listings of its own line
    def line(self, current, stale):
        """One product line: `current` listings Walmart sells today, `stale` ones it no longer does."""
        for rows, stock in ((current, "Available"), (stale, "Not available")):
            for r in rows:
                r.setdefault("_kind", "fruit cocktail"); r.setdefault("stock", stock); r.setdefault("variants", [])
        return current + stale

    def test_a_case_price_under_one_can_s_name_is_withheld(self):
        # owner's case: "Great Value Fruit Cocktail, 30 oz" at $21.55, no longer sold, beside the same can at $2.78
        cans = [row(1, "Great Value Fruit Cocktail in Heavy Syrup, 30 oz", 2.78, qty=30.0, unit="oz"),
                row(2, "Great Value Fruit Cocktail, 15 oz", 1.42, qty=15.0, unit="oz"),
                row(3, "Great Value No Sugar Added Fruit Cocktail, 15 oz", 1.48, qty=15.0, unit="oz"),
                row(4, "Great Value Fruit Cocktail, 15 oz, 4 Count", 5.24, qty=15.0, unit="oz", pack=4)]
        odd = row(9, "Great Value Fruit Cocktail, 30 oz", 21.55, qty=30.0, unit="oz")
        stale = row(10, "Great Value Fruit Cocktail in Juice, 30 oz", 5.98, qty=30.0, unit="oz")     # 2x the line: not this rule's
        rows = self.line(cans, [odd, stale])
        res = V.apply_line_outliers(rows, {"Food"})
        self.assertTrue(odd.get("price_withheld")); self.assertIn("price_withheld", odd["flags"])
        self.assertEqual(odd["_why"], "far above the other listings of its own line")
        self.assertEqual(odd["price"], 21.55, "Walmart's price stays on the row"); self.assertIsNone(odd["unit_price"])
        self.assertFalse(stale.get("price_withheld")); self.assertEqual(stale["flags"], [])
        self.assertEqual((res["rows"], res["withheld"], res["pack_resolved"], res["suspect"], res["current_left"]), (1, 1, 0, 0, 0))
        self.assertEqual(res["judged"], 6); self.assertEqual(res["examples"][0]["action"], "withheld")
        for r in cans:
            self.assertFalse(r.get("price_withheld")); self.assertEqual(r["flags"], [])

    def test_a_single_can_is_judged_against_its_multipacks(self):
        # owner's case: a single "Coca-Cola Soda Pop Can, 12 fl oz" at $3.82 while the twelve-pack is $7.57
        def coke(i, name, price, pack=1, **kw):
            return dict(row(i, name, price, cat="10", qty=12.0, unit="fl oz", pack=pack, brand="Coca-Cola"), _kind="soda pop", **kw)
        packs = [coke(1, "Coca-Cola Soda Pop, 12 fl oz, 12 Pack Cans", 7.57, 12), coke(2, "Coca-Cola Soda Pop, 12 fl oz, 24 Pack Cans", 15.24, 24),
                 coke(3, "Coca-Cola Soda Pop, 12 fl oz, 6 Pack Bottles", 5.48, 6), coke(4, "Coca-Cola Mexican Soda Pop, 12 fl oz, 4 Pack Glass Bottles", 7.34, 4)]
        can = coke(9, "Coca-Cola Soda Pop Can, 12 fl oz", 3.82)
        cheap = coke(10, "Coca-Cola Soda Pop Can, 12 fl oz", 1.78)                   # 2.8x a can of the twelve-pack: a single costs more
        rows = self.line(packs, [can, cheap])
        V.apply_line_outliers(rows, {"Food"})
        self.assertTrue(can.get("price_withheld")); self.assertFalse(cheap.get("price_withheld"))
        # with a glass bottle sold alone today at $2.57 the single can is within 1.5x of the line's dearest: left
        packs = [dict(p, flags=[]) for p in packs]
        can2, glass = coke(11, "Coca-Cola Soda Pop Can, 12 fl oz", 3.82), coke(5, "Coca-Cola Mexican Soda Pop Glass Bottle, 12 fl oz", 2.57)
        V.apply_line_outliers(self.line(packs + [glass], [can2]), {"Food"})
        self.assertFalse(can2.get("price_withheld"), "a line holds real differences")

    def test_a_pack_the_name_states_is_read_instead_of_withholding(self):
        def spray(i, name, price, pack=1, **kw):
            return dict(row(i, name, price, cat="16", dept="Household Essentials", qty=32.0, unit="oz", pack=pack, brand="Dawn"), _kind="dish spray", **kw)
        refs = [spray(i, f"Dawn Professional Dish Dissolver {i}, 32 Ounce Spray Bottle", 9.0 + i * 0.25) for i in range(1, 5)]
        carton = spray(9, "Dawn Professional Dish Dissolver, 32 Ounce Spray Bottle, 6/Carton", 57.00)
        bundle = spray(10, "Dawn Professional Dish Dissolver Variety Bundle, 32 Ounce", 61.00)
        truncated = spray(11, "Dawn Professional Dish Dissolver, 32 Ounce Spray Bottle (Pack of", 44.00, flags=["pack_truncated"])
        rows = self.line(refs, [carton, bundle, truncated])
        res = V.apply_line_outliers(rows, {"Household Essentials"})
        self.assertEqual((carton["pack"], carton["price"], carton["unit_price"]), (6, 57.00, round(57.0 / 192, 4)))
        self.assertIn("pack_resolved", carton["flags"]); self.assertFalse(carton.get("price_withheld"))
        # a name that calls itself a bundle, with no count to read: the price stays, flagged as a likely multipack
        self.assertFalse(bundle.get("price_withheld")); self.assertIn("unit_price_suspect", bundle["flags"]); self.assertIsNone(bundle["unit_price"])
        self.assertEqual(bundle["price"], 61.00)
        self.assertEqual(truncated["pack"], 4, "a name cut off inside '(Pack of' takes the usual case count that fits")
        self.assertEqual((res["pack_resolved"], res["suspect"], res["withheld"]), (2, 1, 0))

    def test_a_listing_walmart_sells_today_is_never_touched(self):
        refs = [row(i, f"Great Value Fruit Cocktail {i}, 15 oz", 1.40 + i * 0.02, qty=15.0, unit="oz") for i in range(1, 5)]
        today = dict(row(9, "Great Value Fruit Cocktail, 15 oz", 21.25, qty=15.0, unit="oz"), stock="Available")
        shelf = dict(row(10, "Great Value Fruit Cocktail Cups, 15 oz", 21.25, qty=15.0, unit="oz", flags=["store_price"]), stock="Not available")
        for odd in (today, shelf):                # in stock on Walmart.com; priced from the store's shelf
            before = dict(odd, flags=list(odd["flags"]))
            res = V.apply_line_outliers(self.line([dict(r) for r in refs], [odd]), {"Food"})
            self.assertEqual(odd, dict(before, _kind="fruit cocktail", variants=[]), "counted, never changed: it is what Walmart charges today")
            self.assertEqual((res["rows"], res["current_left"], res["withheld"], res["suspect"]), (1, 1, 0, 0))

    def test_a_line_walmart_sells_none_of_is_judged_by_its_other_listings(self):
        # the owner's row as the list stands on 2026-12-22: every Great Value fruit cocktail is out of stock online and
        # the October shelf prices are past their age limit, so nothing on the line is current
        def can(i, name, price, size):
            return dict(row(i, name, price, qty=size, unit="oz"), _kind="fruit cocktail", stock="Not available", variants=[])
        def cans():
            return [can(10315436, "Great Value Fruit Cocktail in Heavy Syrup, 30 oz", 2.78, 30.0), can(10315492, "Great Value Fruit Cocktail in Heavy Syrup, 15.25 oz", 1.08, 15.25),
                    can(10415642, "Great Value No Sugar Added Fruit Cocktail in Water, 14.5 oz", 1.72, 14.5), can(10451003, "Great Value Fruit Cocktail in Juice, 15 oz", 1.78, 15.0),
                    can(10315217, "Great Value Fruit Cocktail in Heavy Syrup, 8.75 oz", 1.32, 8.75)]
        odd = can(663086260, "Great Value Fruit Cocktail, 30 oz", 21.55, 30.0)
        res = V.apply_line_outliers(cans() + [odd], {"Food"})
        self.assertTrue(odd.get("price_withheld")); self.assertEqual(odd["_why"], "far above the other listings of its own line")
        self.assertEqual((res["rows"], res["withheld"]), (1, 1))
        # stricter than with current references: 6x the line's median and 3x its dearest listing
        for price, why in ((16.50, "5.9x the median"), (9.99, "under both")):
            r = can(1, "Great Value Fruit Cocktail, 30 oz", price, 30.0)
            self.assertEqual(V.line_outliers(cans() + [r], {"Food"}), [], why)
        wide = cans() + [can(2, "Great Value Fruit Cocktail Gift Tin, 30 oz", 9.60, 30.0)]            # the line's dearest: $0.32/oz
        r = can(3, "Great Value Fruit Cocktail, 30 oz", 21.55, 30.0)
        self.assertEqual(V.line_outliers(wide + [r], {"Food"}), [], "2.2x the line's dearest listing: a line holds real differences")
        # two other listings are no line; and current listings, when there are three, are the only judges
        self.assertEqual(V.line_outliers(cans()[:2] + [can(4, "Great Value Fruit Cocktail, 30 oz", 21.55, 30.0)], {"Food"}), [])
        fresh = [dict(can(20 + i, f"Great Value Fruit Cocktail {i}, 30 oz", 8.0, 30.0), stock="Available") for i in range(3)]
        r = can(5, "Great Value Fruit Cocktail, 30 oz", 21.55, 30.0)
        self.assertEqual(V.line_outliers(cans() + fresh + [r], {"Food"}), [], "2.7x what Walmart sells the can for today")

    def test_a_line_needs_three_listings_and_its_own_kind(self):
        def soup(i, price, stock, **kw):
            return {**row(i, f"Campbell's Tomato Soup {i}, 10.75 oz", price, qty=10.75, unit="oz", brand="Campbell's"),
                    "_kind": "soup", "stock": stock, "variants": [], **kw}
        # two listings are no reference
        rows = [soup(1, 1.26, "Available"), soup(2, 1.28, "Available"), soup(9, 12.60, "Not available")]
        self.assertEqual(V.line_outliers(rows, {"Food"}), [])
        # other variants, other kinds, durable goods, counts and other departments are other lines
        refs = [soup(i, 1.26, "Available") for i in range(1, 5)]
        others = [soup(20, 12.60, "Not available", variants=["low sodium"]),
                  dict(soup(21, 12.60, "Not available"), _kind="chili"),
                  dict(soup(22, 12.60, "Not available"), _durable=True),
                  dict(soup(23, 12.60, "Not available"), base_unit="ct"),
                  dict(soup(24, 12.60, "Not available"), dept="Home"),
                  dict(soup(25, 12.60, "Not available"), flags=["placeholder"]),
                  dict(soup(26, 4.90, "Not available"))]                                 # 3.9x: under LINE_FACTOR
        self.assertEqual(V.line_outliers(refs + others, {"Food", "Pets"}), [])
        hit = soup(27, 12.60, "Not available")
        self.assertEqual([r["id"] for r, _, _ in V.line_outliers(refs + others + [hit], {"Food"})], [27])
        # a 5 oz tin is no reference for a 10.75 oz can: more than LINE_SIZE_BAND apart
        tins = [dict(soup(30 + i, 1.0, "Available"), base_qty=5.0, unit_price=0.2) for i in range(4)]
        big = dict(soup(40, 9.0, "Not available"), base_qty=10.75)
        self.assertEqual(V.line_outliers(tins + [big], {"Food"}), [], "outside the 2x size band")

    def test_plausible_prices_are_untouched(self):
        rows = snapshot([])
        before = {i: dict(r) for i, r in rows.items()}
        withheld, _, _ = V.apply(rows, CFG)
        self.assertEqual(withheld, []); self.assertEqual(rows, before)


if __name__ == "__main__":
    unittest.main()
