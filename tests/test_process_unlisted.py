"""process.build: a published row Walmart returns again without a price of its own keeps its last Walmart price, dated.

The refresh of 2026-12-22 was held because 55,782 Food rows had left the list: Walmart returned 36,393 of them with no
price and 16,301 as another seller's offer (docs/DECISIONS.md 2026-12-23). Donors hand in exactly that stock."""
import importlib, os, shutil, tempfile, unittest
from datetime import date, datetime, timedelta, timezone
from pathlib import Path
from unittest import mock

BEANS = {"itemId": 11, "upc": "078742370019", "name": "Great Value Pinto Beans, 32 oz", "brandName": "Great Value", "size": "32 oz",
         "salePrice": 2.24, "marketplace": False, "stock": "Available", "availableOnline": True,
         "categoryPath": "Home Page/Food/Pantry/Canned goods/Canned beans"}
SALSA = {"itemId": 12, "upc": "041331126687", "name": "GOYA Salsa Verde, 17.6 oz", "brandName": "Goya", "size": "17.6 oz",
         "salePrice": 3.18, "marketplace": False, "stock": "Available", "availableOnline": True,
         "categoryPath": "Home Page/Food/Pantry/Condiments/Salsa"}
CHIPS = {"itemId": 13, "upc": "028400090896", "name": "Santitas Tortilla Chips, 11 oz Bag", "brandName": "Santitas", "size": "11 oz",
         "salePrice": 2.00, "marketplace": False, "stock": "Available", "availableOnline": True,
         "categoryPath": "Home Page/Food/Snacks, Cookies & Chips/Chips"}
NO_PRICE = {k: v for k, v in SALSA.items() if k != "salePrice"} | {"stock": "Not available", "availableOnline": False}
OTHER_SELLER = {**CHIPS, "marketplace": True, "salePrice": 6.89, "stock": "Not available"}
TODAY = datetime.now(timezone.utc).date()


def days_ago(n):
    return (datetime.now(timezone.utc) - timedelta(days=n)).isoformat(timespec="seconds")


class Unlisted(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp())
        self.env = mock.patch.dict(os.environ, {"SFB_STORE": str(self.tmp), "SFB_NO_COMMIT": "1"}); self.env.start()
        import crawler.store, crawler.process
        importlib.reload(crawler.store); importlib.reload(crawler.process)
        self.store, self.process = crawler.store, crawler.process
        self.n = 0

    def tearDown(self):
        self.env.stop(); shutil.rmtree(self.tmp)

    def build(self, items, prev=None, manifest=None, departments=("Food",)):
        """One build of a crawl of Food (`items`) over the published rows `prev`; returns ({id: row}, stats)."""
        self.n += 1
        run = f"run-{self.n}"
        ids = {"Food": "976759", "Pets": "5440"}
        shutil.rmtree(self.tmp / "raw", ignore_errors=True)
        self.store.write_json(self.tmp / "state" / "run.json", {"run_id": run, "plan": "refresh", "status": "crawled",
                              "departments": [{"id": ids[d], "name": d, "status": "done"} for d in departments]})
        self.store.write_jsonl_gz(self.tmp / "raw" / run / ids[departments[0]] / "part-0001.jsonl.gz", items)
        pub = self.tmp / "build" / "published"
        if prev is not None:
            self.store.write_jsonl_gz(pub / "items.jsonl.gz", list(prev))
            self.store.write_json(pub / "manifest.json", manifest if manifest is not None else
                                  {"version": "run-0", "published": days_ago(60), "full_published": days_ago(70),
                                   "departments": {"Food": {"crawled": days_ago(62), "run_id": "run-0"}}})
        stats = self.process.build()
        return {r["id"]: r for r in self.store.iter_jsonl_gz(self.tmp / "build" / "candidate" / "items.jsonl.gz")}, stats

    def published(self):
        rows, _ = self.build([BEANS, SALSA, CHIPS])
        return [dict(r) for r in rows.values()]

    def test_a_row_returned_without_a_price_or_as_another_sellers_offer_keeps_its_last_walmart_price(self):
        prev = self.published()
        rows, stats = self.build([{**BEANS, "salePrice": 2.36}, NO_PRICE, OTHER_SELLER], prev=prev)
        self.assertEqual(set(rows), {11, 12, 13})
        self.assertEqual(rows[11]["price"], 2.36); self.assertNotIn("unlisted", rows[11]["flags"]); self.assertNotIn("priced", rows[11])
        for i, price in ((12, 3.18), (13, 2.00)):                # the last Walmart price, never the other seller's $6.89
            r = rows[i]
            self.assertEqual(r["price"], price)
            self.assertEqual(r["priced"], (TODAY - timedelta(days=62)).isoformat(), "the day of its department's last crawl")
            self.assertEqual((r["stock"], r["online"]), ("Not available", False))
            self.assertTrue({"unlisted", "carried_over"} <= set(r["flags"]), r["flags"])
        self.assertEqual(stats["unlisted"], {"kept": 2, "expired": 0, "keep_days": 365, "reasons": {"no_price": 1, "marketplace": 1},
                                             "departments": {"Food": 2}, "in_list": 2})
        self.assertEqual(stats["kept_by_department"], {"Food": 3})
        self.assertEqual(stats["rejects_by_department"]["Food"], {"no_price": 1, "marketplace": 1}, "the listings are still counted as rejected")

    def test_the_day_stays_the_day_of_the_price_through_later_crawls_and_the_row_leaves_when_it_is_too_old(self):
        prev = self.published()
        rows, _ = self.build([BEANS, NO_PRICE, CHIPS], prev=prev)
        day = rows[12]["priced"]
        man = {"version": "run-2", "published": days_ago(30), "departments": {"Food": {"crawled": days_ago(31), "run_id": "run-2"}}}
        again, stats = self.build([BEANS, NO_PRICE, CHIPS], prev=[dict(r) for r in rows.values()], manifest=man)
        self.assertEqual(again[12]["priced"], day, "not the day of the crawl that found no price")
        self.assertEqual(again[12]["flags"].count("unlisted"), 1); self.assertEqual(again[12]["flags"].count("carried_over"), 1)
        self.assertEqual(stats["unlisted"]["in_list"], 1)
        # priced again: an ordinary row of this crawl
        back, _ = self.build([BEANS, {**SALSA, "salePrice": 3.48}, CHIPS], prev=[dict(r) for r in again.values()], manifest=man)
        self.assertEqual(back[12]["price"], 3.48); self.assertNotIn("priced", back[12])
        self.assertFalse({"unlisted", "carried_over"} & set(back[12]["flags"]))
        self.assertEqual(back[12]["prev_price"], 3.18)
        # a year after its last Walmart price it leaves the list
        old = [{**dict(r), **({"priced": (TODAY - timedelta(days=366)).isoformat()} if r["id"] == 12 else {})} for r in again.values()]
        gone, stats = self.build([BEANS, NO_PRICE, CHIPS], prev=old, manifest=man)
        self.assertNotIn(12, gone); self.assertEqual(stats["unlisted"]["expired"], 1)
        kept, _ = self.build([BEANS, NO_PRICE, CHIPS], manifest=man,
                             prev=[{**r, **({"priced": (TODAY - timedelta(days=365)).isoformat()} if r["id"] == 12 else {})} for r in old])
        self.assertIn(12, kept)

    def test_a_row_the_crawl_does_not_return_or_rejects_by_another_rule_leaves_the_list(self):
        prev = self.published()
        beer = {**SALSA, "name": "Modelo Especial Mexican Lager Beer, 12 fl oz Can", "brandName": "Modelo",
                "categoryPath": "Home Page/Food/Beverages/Beer"}
        rows, stats = self.build([BEANS, beer], prev=prev)        # the chips are not returned, the salsa's listing is now a beer
        self.assertEqual(set(rows), {11})
        self.assertEqual(stats["unlisted"]["kept"], 0)

    def test_a_row_of_a_department_that_was_not_crawled_is_carried_as_before(self):
        prev = self.published()
        dog = {"itemId": 31, "upc": "017800149419", "name": "Purina Dog Chow Complete Adult Dry Dog Food, 18.5 lb Bag", "brandName": "Purina",
               "salePrice": 16.98, "marketplace": False, "stock": "Available", "categoryPath": "Home Page/Pets/Dogs/Dog Food/Dry Dog Food"}
        rows, stats = self.build([dog], prev=prev, departments=("Pets",))
        self.assertEqual(set(rows), {11, 12, 13, 31})
        for i in (11, 12, 13):
            self.assertIn("carried_over", rows[i]["flags"]); self.assertNotIn("unlisted", rows[i]["flags"]); self.assertNotIn("priced", rows[i])
        self.assertEqual(stats["unlisted"]["kept"], 0)
        # an unlisted row keeps its flag and its day while its department waits for the next crawl
        un, _ = self.build([BEANS, NO_PRICE, CHIPS], prev=prev)
        later, stats = self.build([dog], prev=[dict(r) for r in un.values()], departments=("Pets",))
        self.assertIn("unlisted", later[12]["flags"]); self.assertEqual(later[12]["priced"], un[12]["priced"])
        self.assertEqual(stats["unlisted"], {**stats["unlisted"], "kept": 0, "in_list": 1})

    def test_keep_days_zero_switches_the_rule_off(self):
        prev = self.published()
        cfg = {**self.store.config(), "unlisted_rule": {"keep_days": 0}}
        with mock.patch.object(self.store, "config", return_value=cfg):
            rows, stats = self.build([BEANS, NO_PRICE, OTHER_SELLER], prev=prev)
        self.assertEqual(set(rows), {11}); self.assertEqual(stats["unlisted"]["kept"], 0)

    def test_last_priced_reads_the_row_then_the_department_then_the_last_full_list(self):
        lp, man = self.process.last_priced, {"published": "2026-10-21T16:59:56+00:00", "full_published": "2026-10-13T15:31:00+00:00",
                                             "departments": {"Baby": {"crawled": "2026-10-21T01:17:27+00:00"}}}
        self.assertEqual(lp({"dept": "Baby"}, man), date(2026, 10, 21))
        self.assertEqual(lp({"dept": "Food"}, man), date(2026, 10, 13), "no date of its own: the last full list")
        self.assertEqual(lp({"dept": "Baby", "priced": "2026-08-02"}, man), date(2026, 8, 2))
        self.assertEqual(lp({"dept": "Food"}, {"published": "2026-10-09T00:00:00Z"}), date(2026, 10, 9))
        self.assertIsNone(lp({"dept": "Food"}, None)); self.assertIsNone(lp({"dept": "Food", "priced": "soon"}, {}))

    def test_the_build_hash_follows_the_listing_rules_and_the_build_code(self):
        h = self.process.build_hash()
        self.assertEqual(h, self.process.build_hash()); self.assertEqual(len(h), 16)
        with mock.patch.object(self.process, "rules_hash", return_value="other"):
            self.assertNotEqual(self.process.build_hash(), h)


if __name__ == "__main__":
    unittest.main()
