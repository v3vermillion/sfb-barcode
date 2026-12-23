"""process.build: a published row Walmart returns again without a price of its own keeps its last Walmart price, dated.

The refresh of 2026-12-22 was held because 55,782 Food rows had left the list: Walmart returned 36,393 of them with no
price and 16,301 as another seller's offer (docs/DECISIONS.md 2026-12-23). Donors hand in exactly that stock."""
import importlib, json, os, shutil, tempfile, unittest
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
        self.assertEqual(stats["unlisted"], {"kept": 2, "expired": 0, "keep_days": 365, "max_share": 0.35, "min_rows": 200,
                                             "reasons": {"no_price": 1, "marketplace": 1}, "departments": {"Food": 2},
                                             "shares": {"Food": 0.6667}, "refused": {}, "line_priced": 0,
                                             "in_list": 2, "in_list_by_department": {"Food": 2}})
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

    def test_a_department_that_comes_back_mostly_without_prices_keeps_none_of_them(self):
        # Walmart answering a department without prices is not stock running out: past max_share nothing is kept, the
        # rows leave as they did before the rule and the count gates judge the crawl (review of this rule, 2026-12-23)
        prev = self.published()
        rule = lambda **kw: {**self.store.config(), "unlisted_rule": {"keep_days": 365, "max_share": 0.35, "min_rows": 3, **kw}}
        with mock.patch.object(self.store, "config", return_value=rule()):
            rows, stats = self.build([BEANS, NO_PRICE, OTHER_SELLER], prev=prev)              # 2 of 3 published rows
        self.assertEqual(set(rows), {11})
        self.assertEqual(stats["unlisted"]["refused"], {"Food": {"published": 3, "unlisted": 2, "share": 0.6667}})
        self.assertEqual((stats["unlisted"]["kept"], stats["unlisted"]["in_list"], stats["kept_by_department"]), (0, 0, {"Food": 1}))
        with mock.patch.object(self.store, "config", return_value=rule()):
            rows, stats = self.build([BEANS, NO_PRICE, CHIPS], prev=prev)                     # 1 of 3: under the bound
        self.assertEqual(set(rows), {11, 12, 13}); self.assertEqual(stats["unlisted"]["refused"], {})
        self.assertEqual(stats["unlisted"]["shares"], {"Food": 0.3333})
        with mock.patch.object(self.store, "config", return_value=rule(min_rows=4)):          # too small a department to judge
            rows, stats = self.build([BEANS, NO_PRICE, OTHER_SELLER], prev=prev)
        self.assertEqual(set(rows), {11, 12, 13})
        # the share counts what came back so for the first time, among the rows Walmart had priced: the rows kept by
        # earlier builds do not add up to a refusal month after month, and a refusal does not take them
        with mock.patch.object(self.store, "config", return_value=rule(min_rows=2)):
            kept, _ = self.build([BEANS, NO_PRICE, CHIPS], prev=prev)                         # the salsa: 1 of 3
            again, stats = self.build([BEANS, NO_PRICE, CHIPS], prev=[dict(r) for r in kept.values()])
            self.assertEqual((set(again), stats["unlisted"]["shares"], stats["unlisted"]["refused"]), ({11, 12, 13}, {"Food": 0.0}, {}))
            half, stats = self.build([BEANS, NO_PRICE, OTHER_SELLER], prev=[dict(r) for r in kept.values()])   # now the chips: 1 of the 2 priced
        self.assertEqual(set(half), {11, 12}, "the chips are refused, the salsa kept before stays")
        self.assertEqual(stats["unlisted"]["refused"], {"Food": {"published": 2, "unlisted": 1, "share": 0.5}})
        self.assertEqual((stats["unlisted"]["kept"], stats["unlisted"]["in_list"]), (1, 1))

    def test_the_gates_see_a_department_without_prices_as_they_did_before_the_rule(self):
        from crawler import qa
        state = {"departments": [{"id": "976759", "name": "Food", "status": "done", "pages": 2}]}
        depts = {"976759": {"id": "976759", "name": "Food"}}
        problems = lambda stats: qa.department_problems(state, stats, depts, None, None)[0]
        self.assertEqual(problems({"kept_by_department": {"Food": 9}, "unlisted": {"in_list_by_department": {"Food": 4}}}), {})
        self.assertEqual(problems({"kept_by_department": {"Food": 0}}), {"Food": ["0 items kept"]})
        self.assertEqual(problems({"kept_by_department": {"Food": 4}, "unlisted": {"in_list_by_department": {"Food": 4}}}),
                         {"Food": ["0 items priced by Walmart (4 kept at their last Walmart price)"]})
        refused = problems({"kept_by_department": {"Food": 60}, "unlisted": {"refused": {"Food": {"published": 300, "unlisted": 240, "share": 0.8}}}})
        self.assertIn("240 of 300 published rows came back without Walmart's own price (80%", refused["Food"][0])
        # a sentinel must be priced by Walmart for this list: a row kept from an earlier crawl does not answer for it
        row = {"id": 1, "name": "Great Value Whole Vitamin D Milk, Gallon, 128 fl oz", "brand": "Great Value", "price": 3.12, "flags": [],
               "base_qty": 128.0, "base_unit": "floz"}
        first = json.loads(Path(qa.SENTINELS).read_text())["sentinels"][0]
        hit = lambda r: next(x for x in qa.sentinel_check([r]) if x["q"] == first["q"])["ok"]
        probe = {**row, "name": " ".join(first["all"]), "brand": ""}
        if first.get("size"):
            q, u = qa.to_base(float(first["size"][0]), first["size"][1]); probe.update(base_qty=q, base_unit=u)
        self.assertTrue(hit(probe)); self.assertFalse(hit({**probe, "flags": ["unlisted", "carried_over"]}))

    def test_rows_that_reach_the_end_of_the_rule_are_not_a_crawl_that_lost_them(self):
        # every row kept in December 2026 carries an October day: a year on they leave in one build, and the count gates
        # must not read that as a lost department (review of this rule, 2026-12-23)
        from crawler import qa
        cfg = {"price_drift_max": 0.02, "item_count_min_ratio": 0.9, "category_count_tolerance": 0.2, "category_count_min_rows": 4}
        fresh = [{"id": i, "price": 2.0, "name": f"item {i}", "cat": "1", "dept": "Food", "flags": []} for i in range(8)]
        old = [{"id": 100 + i, "price": 2.0, "name": f"old {i}", "cat": "1", "dept": "Food", "flags": ["unlisted", "carried_over"]} for i in range(4)]
        prev = {r["id"]: r for r in fresh + old}
        g, _, unstable = qa.gates_vs_previous(fresh, {"kept_by_category": {"1": 8}}, prev, {"kept_by_category": {"1": 12}}, cfg)
        self.assertTrue(g["item_count"]["pass"]); self.assertTrue(g["category_counts"]["pass"]); self.assertEqual(unstable, [])
        self.assertEqual(g["item_count"]["value"], 1.0); self.assertIn("4 no longer sold by Walmart itself", g["item_count"]["detail"])
        # the same number of rows Walmart priced last time, gone: a crawl that lost them, as before
        prev = {r["id"]: {**r, "flags": []} for r in fresh + old}
        g, _, unstable = qa.gates_vs_previous(fresh, {"kept_by_category": {"1": 8}}, prev, {"kept_by_category": {"1": 12}}, cfg)
        self.assertFalse(g["item_count"]["pass"]); self.assertFalse(g["category_counts"]["pass"])
        # and a kept row that is still in the list counts on both sides
        g, _, _ = qa.gates_vs_previous(fresh + old, {"kept_by_category": {"1": 12}}, {r["id"]: r for r in fresh + old}, {"kept_by_category": {"1": 12}}, cfg)
        self.assertEqual((g["item_count"]["value"], g["category_counts"]["value"]), (1.0, 0.0))

    def test_another_sellers_listing_under_walmarts_name_is_kept_like_the_others(self):
        prev = self.published()
        reseller = {**CHIPS, "sellerInfo": "Pantry Deals LLC", "salePrice": 7.49}
        row, why = self.process.normalize(reseller, {"id": "976759", "name": "Food", "consumable": True}, self.store.config())
        self.assertEqual(why, "third_party_seller")
        rows, stats = self.build([BEANS, SALSA, reseller], prev=prev)
        self.assertEqual((rows[13]["price"], stats["unlisted"]["reasons"]), (2.00, {"third_party_seller": 1}))

    def test_the_unit_of_a_bundle_walmart_sells_today_replaces_a_kept_single_only_under_its_barcode(self):
        prev = self.published()
        # the bundle listing carries the item's own barcode: its unit is today's price for that barcode
        bundle = {**SALSA, "itemId": 22, "name": "(6 pack) GOYA Salsa Verde, 17.6 oz", "salePrice": 22.68}
        rows, stats = self.build([BEANS, NO_PRICE, CHIPS, bundle], prev=prev)
        self.assertNotIn(12, rows); self.assertEqual(rows[22]["price"], 3.78); self.assertIn("pack_listing", rows[22]["flags"])
        self.assertEqual(rows[22]["upc"], "00041331126687")
        self.assertEqual(stats["rejects_by_department"]["Food"]["unlisted_bundle_sold"], 1)
        self.assertEqual(stats["unlisted"]["in_list"], 0)
        # a bundle listing without the barcode (measured 2026-12-22: the 12-pack of a canned fruit mix) must not take the
        # kept single out of the list: a volunteer scans the can, and only the single has its barcode
        nameless = {k: v for k, v in bundle.items() if k != "upc"}
        rows, stats = self.build([BEANS, NO_PRICE, CHIPS, nameless], prev=prev)
        self.assertIn(12, rows); self.assertNotIn(22, rows); self.assertEqual(rows[12]["upc"], "00041331126687")
        self.assertIn("unlisted", rows[12]["flags"]); self.assertEqual(stats["rejects_by_department"]["Food"]["multipack_listing"], 1)
        # while Walmart prices the single itself, the bundle's unit is the redundant one, as before
        for b in (bundle, nameless):
            rows, _ = self.build([BEANS, SALSA, CHIPS, b], prev=prev)
            self.assertIn(12, rows); self.assertNotIn(22, rows)

    def test_a_kept_row_its_product_line_prices_today_is_dated_today(self):
        # the family rule gives an out-of-stock flavour the price its in-stock flavours agree on: that price is today's
        flav = lambda i, name, **kw: {"itemId": i, "upc": f"0889392{i:05d}", "name": f"CELSIUS Sparkling {name}, 12 fl oz Can", "brandName": "CELSIUS",
                                      "size": "12 fl oz", "salePrice": 2.57, "marketplace": False, "stock": "Available", "availableOnline": True,
                                      "categoryPath": "Home Page/Food/Beverages/Energy Drinks", **kw}
        line = [flav(41, "Arctic Vibe"), flav(42, "Cosmic Vibe"), flav(43, "Astro Vibe"), flav(44, "Fantasy Vibe", salePrice=4.40)]
        prev, _ = self.build(line)
        gone = {k: v for k, v in line[3].items() if k != "salePrice"} | {"stock": "Not available", "availableOnline": False}
        rows, stats = self.build(line[:3] + [gone], prev=[dict(r) for r in prev.values()])
        r = rows[44]
        self.assertTrue({"unlisted", "carried_over"} <= set(r["flags"]))
        self.assertIn("family_price", r["flags"], "the four listings are one line")
        self.assertEqual((r["price"], r["family_price_from"], r["priced"]), (2.57, 4.40, TODAY.isoformat()))
        self.assertEqual(stats["unlisted"]["line_priced"], 1)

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
