"""Decision of 2026-12-22: a row carried over from the last snapshot is judged by today's listing rules at every build
("RAGU'" by RAGÚ at $19.49, carried since the first crawl as a product: a name that is only the brand)."""
import importlib, os, shutil, tempfile, unittest
from pathlib import Path
from unittest import mock

VEG = "Home Page/Food/Pantry/Canned goods/Canned vegetables"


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


if __name__ == "__main__":
    unittest.main()
