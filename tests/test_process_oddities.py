"""Decision of 2026-12-22, the owner's five data oddities traced to their source: a carried-over row is judged by today's
listing rules ("RAGU'" by RAGÚ at $19.49), a size Walmart's size field gives in fl oz is ounces in an aisle sold by weight
(canned green beans), and a listing Walmart no longer sells, priced far above the other listings of the same product, is
not shown as that item's price ("Great Value Fruit Cocktail, 30 oz" at $21.55)."""
import importlib, os, shutil, tempfile, unittest
from pathlib import Path
from unittest import mock

VEG = "Home Page/Food/Pantry/Canned goods/Canned vegetables"
FRUIT = "Home Page/Food/Pantry/Canned goods/Canned fruit"


def prev(i, name, price, brand="Great Value", size=None, unit=None, pack=1, dept="Food", path=VEG, cat="6", stock="Available",
         size_src="name", upc=True, flags=(), **kw):
    r = {"id": i, "upc": f"{78742000000 + i:014d}" if upc else None, "name": name, "brand": brand, "size": size, "unit": unit,
         "pack": pack, "base_qty": size, "base_unit": unit, "price": price,
         "unit_price": round(price / (size * pack), 4) if size else None, "basis": "each", "cat": cat, "dept": dept, "path": path,
         "variants": [], "store_brand": brand == "Great Value", "stock": stock, "online": True, "offer": None,
         "size_src": size_src, "flags": list(flags), "primary": bool(upc)}
    r.update(kw)
    return r


class Base(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp())
        self.env = mock.patch.dict(os.environ, {"SFB_STORE": str(self.tmp), "SFB_NO_COMMIT": "1"}); self.env.start()
        import crawler.store, crawler.process, crawler.storeprice
        importlib.reload(crawler.store); importlib.reload(crawler.storeprice); importlib.reload(crawler.process)
        self.store, self.process = crawler.store, crawler.process
        self.cfg = self.store.config()
        self.depts = {d["name"]: d for d in self.cfg["departments"]}

    def tearDown(self):
        self.env.stop(); shutil.rmtree(self.tmp)


class CarriedRows(Base):
    def judge(self, r):
        return self.process.rejudge_carried(r, self.depts.get(r["dept"]), self.cfg)

    def test_a_name_that_is_only_the_brand_becomes_a_placeholder(self):
        # the owner's row: id 26923478, carried since the first crawl, six days before the one-bare-word rule
        ragu = prev(26923478, "RAGU'", 19.49, brand="RAGÚ", path="Home Page/Food/Pantry/Bulk food/Institutional Food", cat="7",
                    stock="Not available", flags=["no_size", "carried_over"])
        self.assertIsNone(self.judge(ragu), "kept: its barcode still answers a scan")
        self.assertEqual(ragu["flags"], ["no_size", "carried_over", "placeholder"]); self.assertIsNone(ragu["unit_price"])
        self.assertIsNone(self.judge(ragu)); self.assertEqual(ragu["flags"].count("placeholder"), 1, "judged once")
        huggies = prev(2, "HUGGIES", 9.97, brand="Huggies", dept="Baby", path="Home Page/Baby/Diapering", upc=False)
        self.assertEqual(self.judge(huggies), "placeholder_no_barcode", "a placeholder is kept for its barcode only")

    def test_a_real_product_is_left_exactly_as_it_was(self):
        for r in (prev(3, "Great Value Whole Kernel Sweet Corn, 15.25 oz Can", 0.87, size=15.25, unit="oz", flags=["carried_over"]),
                  prev(4, "RAGÚ Old World Style Traditional Pasta Sauce, 24 oz", 2.48, brand="RAGÚ", size=24.0, unit="oz"),
                  prev(5, "Coca-Cola Soda Pop Can, 12 fl oz", 3.82, brand="Coca-Cola", size=12.0, unit="fl oz", stock="Not available"),
                  prev(6, "Purina ONE Dry Dog Food, 31.1 lb", 149.99, brand="Purina ONE", dept="Pets", path="Home Page/Pets/Dogs/Dog Food", cat="19")):
            before = {**r, "flags": list(r["flags"])}
            self.assertIsNone(self.judge(r), r["name"]); self.assertEqual(r, before, r["name"])

    def test_todays_ceilings_and_exclusions_reach_a_carried_row(self):
        coop = prev(7, "Backyard Chicken Coop with Nesting Box, Wooden Hen House", 219.99, brand="ANPPORT", dept="Pets",
                    path="Home Page/Pets/Farm Animals/Chicken Supplies", cat="19")
        self.assertEqual(self.judge(coop), "consumable_over_cap")
        toy = prev(8, "Power Wheels Ride-On Truck", 129.0, brand="Power Wheels", dept="Toys", path="Home Page/Toys/Ride-Ons", cat="24")
        self.assertEqual(self.judge(toy), "durable_over_cap")
        self.assertEqual(self.judge(prev(9, "Lego Classic Bricks Set, 484 Pieces", 29.97, brand="LEGO", dept="Toys", path="Home Page/Toys/Building Sets",
                                         cat="24", upc=False)), "durable_without_upc")
        display = prev(10, "12PCOREO DSTUF COOK", 35.76, brand="OREO", path="Home Page/Food/Snacks, Cookies & Chips/Cookies")
        self.assertEqual(self.judge(display), "store_display")

    def test_the_price_judged_is_walmart_com_s_as_at_the_crawl(self):
        # the shelf price replaced the row's price (storeprice.apply); the ceiling was, and is, judged on Walmart.com's
        shelf = dict(dept="Pets", path="Home Page/Pets/Dogs/Dog Food", cat="19", brand="Purina", flags=["store_price"])
        self.assertIsNone(self.judge(prev(11, "Purina Dog Chow, 44 lb", 155.0, online_price=140.0, **shelf)))
        self.assertEqual(self.judge(prev(12, "Purina Dog Chow, 44 lb", 140.0, online_price=180.0, **shelf)), "consumable_over_cap")

    def test_a_bundle_listing_is_judged_under_the_name_walmart_gave_it(self):
        # normalize() judged "(2 pack) The Dodo: ..." with its wrapper; the row carries the item inside. Judged again
        # without the wrapper, "The Dodo: ..." read as the title of a film: 19 bundle rows left the list as "media"
        for i, name, brand, n, price, kw in (
                (13511966048, "The Dodo: Adjustable Blue Mesh Dog Harness - Large", "The Dodo", 2, 13.99, dict(dept="Pets", path="Home Page/Pets/Dogs/Dog Collars, Leashes & Harnesses", cat="19")),
                (5008812250, "Star Wars: The Mandalorian The Black Series Koska Reeves Kids Toy Action Figure for Boys and Girls", "Star Wars", 2, 26.04,
                 dict(dept="Toys", path="Home Page/Toys/Action Figures", cat="24")),
                (15322674609, "Copper Compression PRO+ Performance Full Arm Sleeve: Compression for Tendonitis, Arthritis", "Copper Compression", 2, 14.88,
                 dict(dept="Health and Medicine", path="Home Page/Health and Medicine/Home Health Care/Braces & Supports", cat="13"))):
            r = prev(i, name, price, brand=brand, flags=["no_size", "pack_listing", "carried_over"], listing_pack=n, listing_price=round(price * n, 2), **kw)
            before = dict(r, flags=list(r["flags"]))
            self.assertIsNone(self.judge(r), name); self.assertEqual(r, before)
            from crawler.normalize import junk_reason
            item = {"name": name, "brandName": brand, "categoryPath": r["path"], "upc": r["upc"], "salePrice": price, "size": True}
            self.assertEqual(junk_reason(item, r["dept"], self.cfg, self.depts[r["dept"]].get("consumable", True), price=price), "media",
                             "the name inside the wrapper alone is what the media rule reads as a title")

    def test_rows_already_judged_or_outside_the_scope_are_left(self):
        named = prev(13, "(name not provided)", 4.0, brand="RAGÚ", flags=["placeholder"], listed_name="RAGU'")
        before = dict(named, flags=list(named["flags"]))
        self.assertIsNone(self.judge(named)); self.assertEqual(named, before)
        gone = prev(14, "SEASONS", 5.0, dept="Electronics", path="Home Page/Electronics/x")       # a department no longer crawled
        self.assertIsNone(self.judge(gone)); self.assertEqual(gone["flags"], [])


class RulesHash(Base):
    """Re-judging 2.2 million carried rows takes about ten minutes of a build: it is skipped while the listing rules are
    the ones the published snapshot was built under."""
    def build(self, published_stats):
        run = "run-x"
        self.store.write_json(self.tmp / "state" / "run.json", {"run_id": run, "plan": "refresh", "status": "crawled",
                              "departments": [{"id": "1115193", "name": "Household Essentials", "status": "done"}]})
        self.store.write_jsonl_gz(self.tmp / "raw" / run / "1115193" / "part-0001.jsonl.gz", [
            {"itemId": 1, "upc": "013700433856", "name": "Hefty Ultra Strong 13 Gallon Trash Bags, 40 Bags", "brandName": "Hefty", "salePrice": 10.52,
             "marketplace": False, "stock": "Available", "categoryPath": "Home Page/Household Essentials/Paper & Plastic/Trash Bags"}])
        self.store.write_jsonl_gz(self.tmp / "build" / "published" / "items.jsonl.gz", [
            prev(26923478, "RAGU'", 19.49, brand="RAGÚ", cat="7", stock="Not available", flags=["no_size", "carried_over"]),
            prev(3, "Great Value Whole Kernel Sweet Corn, 15.25 oz Can", 0.87, size=15.25, unit="oz"),
            prev(4, "Folgers Classic Roast Ground Coffee, 25.9 oz", 9.97, brand="Folgers", size=25.9, unit="oz", cat="10")])
        if published_stats is not None:
            self.store.write_json(self.tmp / "build" / "published" / "stats.json", published_stats)
        stats = self.process.build()
        return {r["id"]: r for r in self.store.iter_jsonl_gz(self.tmp / "build" / "candidate" / "items.jsonl.gz")}, stats

    def test_carried_rows_are_judged_again_only_when_the_rules_changed(self):
        today = self.process.rules_hash()
        self.assertRegex(today, r"^[0-9a-f]{16}$")
        for published, judged in ((None, True), ({"items": 2}, True), ({"rules_hash": "0" * 16}, True), ({"rules_hash": today}, False)):
            rows, stats = self.build(published)
            self.assertEqual("placeholder" in rows[26923478]["flags"], judged, published)
            self.assertEqual(stats["carried_rejudged"], {"carried": 3, "judged": judged, "changed": int(judged),
                                                         "reasons": {"placeholder": 1} if judged else {}})
            self.assertEqual(stats["rules_hash"], today, "the candidate records the rules it was built under")

    def test_the_hash_follows_the_rule_files(self):
        today = self.process.rules_hash()
        self.assertEqual(self.process.rules_hash(), today)
        with mock.patch.object(self.process, "REJUDGE_VERSION", self.process.REJUDGE_VERSION + 1):
            self.assertNotEqual(self.process.rules_hash(), today)
        other = self.tmp / "categories.json"
        other.write_text(self.store.CONFIG.read_text().replace('"max_price": 150', '"max_price": 120'))
        with mock.patch.object(self.store, "CONFIG", other):
            self.assertNotEqual(self.process.rules_hash(), today, "a ceiling or an exclusion edited in data/categories.json")


class AisleUnits(Base):
    def aisle(self, n=60, volume=0, path=VEG, dept="Food", start=1000):
        rows = [prev(start + i, f"Del Monte Cut Green Beans {i}, 14.5 oz Can", 1.28, brand="Del Monte", size=14.5, unit="oz", path=path, dept=dept)
                for i in range(n - volume)]
        return rows + [prev(start + 500 + i, f"V8 Vegetable Juice {i}, 11.5 fl oz", 1.0, brand="V8", size=11.5, unit="fl oz", path=path, dept=dept)
                       for i in range(volume)]

    def field(self, i, name, size=14.5, unit="fl oz", **kw):
        return prev(i, name, 1.52, brand="Libby's", size=size, unit=unit, size_src="size_field", **kw)

    def test_a_size_field_in_fluid_ounces_is_ounces_in_an_aisle_sold_by_weight(self):
        beans = self.field(10312181, "Libby's Whole Green Beans")          # the owner's row: Walmart's size field says "14.5 fl oz"
        rows = self.aisle() + [beans]
        res = self.process.relabel_aisle_units(rows, {"Food"})
        self.assertEqual((beans["size"], beans["unit"], beans["base_qty"], beans["base_unit"]), (14.5, "oz", 14.5, "oz"))
        self.assertEqual(beans["flags"], ["unit_by_aisle"]); self.assertEqual(beans["unit_price"], round(1.52 / 14.5, 4))
        self.assertEqual((res["rows"], res["flagged"], res["size_field_rows"]), (1, 1, 1)); self.assertEqual(res["examples"][0]["id"], 10312181)
        again = self.process.relabel_aisle_units(rows, {"Food"})
        self.assertEqual((again["rows"], again["flagged"]), (0, 1), "a carried row is relabelled once and still counted")

    def test_what_is_left_alone(self):
        named = prev(1, "Great Value Vegetable Broth, 14.5 fl oz", 1.0, size=14.5, unit="fl oz")           # the name says fl oz
        sauce = self.field(2, "Contadina Roma Style Pizza Sauce", size=8.0)                               # the name says liquid
        metric = self.field(3, "Goya Green Beans", size=411.0, unit="ml")
        metric["base_qty"], metric["base_unit"] = 13.897, "fl oz"
        home = self.field(4, "Mainstays Green Glass Vase", dept="Home", path="Home Page/Home/Decor/Vases")
        rows = self.aisle() + self.aisle(dept="Home", path="Home Page/Home/Decor/Vases", start=3000) + [named, sauce, metric, home]
        before = [dict(r) for r in (named, sauce, metric, home)]
        self.assertEqual(self.process.relabel_aisle_units(rows, {"Food"})["rows"], 0)
        self.assertEqual([named, sauce, metric, home], before)
        # liquids the review found relabelled as weights (2026-12-22): each stays in fluid ounces
        liquids = [self.field(20 + i, name, size=size) for i, (name, size) in enumerate((
            ("HIGH BREW COLD-BREW COFFEE, MEXICAN VANILLA, 4 EACH", 8.0), ("Dr. Woods Baby Mild Castile Soap with Fair Trade Shea Butter-Unscented", 32.0),
            ("Out! Litter Box Cleaner", 32.0), ("SmartMouth Clinical DDS Oral Rinse and Premium Toothpaste", 16.0), ("Memmi Noodle Soup Base", 20.0),
            ("Mio Green Thunder (Pack of 6)", 1.62), ("nutpods Non Dairy Coffee Creamer", 25.4), ("Sour Skittles Drink 6pk", 14.0)))]
        solids = [self.field(40 + i, name) for i, name in enumerate(("Great Value Lemonade Drink Mix", "Dial Gold Bar Soap", "Folgers Classic Roast Ground Coffee"))]
        res = self.process.relabel_aisle_units(self.aisle() + liquids + solids, {"Food"})
        self.assertEqual([r["unit"] for r in liquids], ["fl oz"] * len(liquids)); self.assertEqual([r["flags"] for r in liquids], [[]] * len(liquids))
        self.assertEqual([r["unit"] for r in solids], ["oz"] * 3, "a drink mix, a bar of soap and ground coffee are weights"); self.assertEqual(res["rows"], 3)
        # an aisle where more than 5% of the names state a volume does not say "weight" (soup, sauces, canned milk)
        beans = self.field(5, "Libby's Whole Green Beans")
        self.assertEqual(self.process.relabel_aisle_units(self.aisle(60, volume=6) + [beans], {"Food"})["rows"], 0)
        self.assertEqual(beans["unit"], "fl oz")

    def test_a_small_aisle_asks_the_level_above(self):
        deep = VEG + "/Canned green beans"
        beans = self.field(6, "Libby's Whole Green Beans", path=deep)
        rows = self.aisle(20, path=deep) + self.aisle(40, start=2000) + [beans]       # 20 under the leaf, 60 under "Canned vegetables"
        self.assertEqual(self.process.relabel_aisle_units(rows, {"Food"})["rows"], 1)
        self.assertEqual(self.process.relabel_aisle_units(self.aisle(20, path=deep) + [self.field(7, "Libby's Whole Green Beans", path=deep)],
                                                          {"Food"})["rows"], 0, "fewer than 50 sized names anywhere: no verdict")


class Build(Base):
    def build(self, published):
        run = "run-x"
        self.store.write_json(self.tmp / "state" / "run.json", {"run_id": run, "plan": "refresh", "status": "crawled",
                              "departments": [{"id": "1115193", "name": "Household Essentials", "status": "done"}]})
        self.store.write_jsonl_gz(self.tmp / "raw" / run / "1115193" / "part-0001.jsonl.gz", [
            {"itemId": 1, "upc": "013700433856", "name": "Hefty Ultra Strong 13 Gallon Trash Bags, 40 Bags", "brandName": "Hefty", "salePrice": 10.52,
             "marketplace": False, "stock": "Available", "categoryPath": "Home Page/Household Essentials/Paper & Plastic/Trash Bags"}])
        self.store.write_jsonl_gz(self.tmp / "build" / "published" / "items.jsonl.gz", published)
        stats = self.process.build()
        return {r["id"]: r for r in self.store.iter_jsonl_gz(self.tmp / "build" / "candidate" / "items.jsonl.gz")}, stats

    def test_the_owner_s_rows_through_a_build_that_only_carries_them_over(self):
        # the line as published: every listing out of stock online, the October shelf prices past their age limit
        cocktail = [prev(i, name, price, size=size, unit="oz", path=FRUIT, stock="Not available", flags=["carried_over"]) for i, name, price, size in (
            (10315436, "Great Value Fruit Cocktail in Heavy Syrup, 30 oz", 2.78, 30.0), (10315492, "Great Value Fruit Cocktail in Heavy Syrup, 15.25 oz", 1.08, 15.25),
            (10415642, "Great Value No Sugar Added Fruit Cocktail in Water, 14.5 oz", 1.72, 14.5), (10451003, "Great Value Fruit Cocktail in Juice, 15 oz", 1.78, 15.0))]
        odd = prev(663086260, "Great Value Fruit Cocktail, 30 oz", 21.55, size=30.0, unit="oz", path=FRUIT, stock="Not available", flags=["carried_over"])
        ragu = prev(26923478, "RAGU'", 19.49, brand="RAGÚ", path="Home Page/Food/Pantry/Bulk food/Institutional Food", cat="7",
                    stock="Not available", flags=["no_size", "carried_over"])
        beans = prev(10312181, "Libby's Whole Green Beans", 1.52, brand="Libby's", size=14.5, unit="fl oz", size_src="size_field", flags=["carried_over"])
        shelf = [prev(1000 + i, f"Del Monte Cut Green Beans {i}, 14.5 oz Can", 1.28, brand="Del Monte", size=14.5, unit="oz") for i in range(55)]
        coop = prev(30, "Backyard Chicken Coop with Nesting Box, Wooden Hen House", 219.99, brand="ANPPORT", dept="Pets",
                    path="Home Page/Pets/Farm Animals/Chicken Supplies", cat="19")
        rows, stats = self.build(cocktail + [odd, ragu, beans, coop] + shelf)

        r = rows[663086260]                                   # the case price is not shown as the can's
        self.assertTrue(r["price_withheld"]); self.assertEqual(r["price"], 21.55); self.assertIn("price_withheld", r["flags"])
        self.assertTrue(2.0 <= r["equiv"]["price"] <= 4.0, "valued from the cans of its line: the 30 oz can is $2.78")
        self.assertTrue(all(not rows[c["id"]].get("price_withheld") for c in cocktail))
        self.assertEqual({k: stats["line_outliers"][k] for k in ("judged", "rows", "withheld", "left")},
                         {"judged": 59, "rows": 1, "withheld": 1, "left": {"current": 0, "several_units": 0, "unconfirmed": 0}})
        # judged: the 55 cans of beans and four of the five fruit cocktails (the 14.5 oz can has two references in reach)
        self.assertEqual(stats["line_outliers"]["examples"][0]["id"], 663086260)

        r = rows[26923478]                                    # the brand alone: barcode only, out of typed search
        self.assertIn("placeholder", r["flags"]); self.assertEqual(r["listed_name"], "RAGU'"); self.assertNotEqual(r["name"], "RAGU'")
        self.assertEqual(r["flags"].count("carried_over"), 1, "flagged once however many builds carry it"); self.assertEqual(r["price"], 19.49)

        r = rows[10312181]                                    # a can of beans is sized by weight
        self.assertEqual((r["size"], r["unit"], r["base_unit"]), (14.5, "oz", "oz")); self.assertIn("unit_by_aisle", r["flags"])
        self.assertEqual((stats["aisle_units"]["rows"], stats["aisle_units"]["flagged"]), (1, 1))

        self.assertNotIn(30, rows)                            # above the $150 ceiling set after its crawl
        self.assertEqual(stats["rejects_by_department"]["Pets"], {"consumable_over_cap": 1})
        self.assertEqual(stats["carried_rejudged"], {"carried": 63, "judged": True, "changed": 2, "reasons": {"consumable_over_cap": 1, "placeholder": 1}})
        self.assertEqual(stats["carried_over"], 62); self.assertEqual(stats["rules_hash"], self.process.rules_hash())
        for k in ("_kind", "_durable", "_why", "pack_options"):
            self.assertFalse(any(k in x for x in rows.values()), k)


if __name__ == "__main__":
    unittest.main()
