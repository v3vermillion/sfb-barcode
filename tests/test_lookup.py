"""crawler/lookup.py: the daily lookup of the barcodes the app found nowhere (docs/DECISIONS.md 2026-12-22).
A fake Worker, a fake Walmart client and fake sources: no test touches the network."""
import importlib, json, os, shutil, tempfile, unittest
from datetime import datetime, timedelta, timezone
from pathlib import Path
from unittest import mock

import requests

NOW = datetime(2026, 12, 22, 15, 0, tzinfo=timezone.utc)
WORKER = "https://worker.example"


def row(i, name, price, qty, unit, pack=1, brand="Brand", upc=None):
    return {"id": i, "upc": upc or f"{i:014d}", "name": name, "brand": brand, "size": qty, "unit": unit, "pack": pack, "base_qty": qty,
            "base_unit": unit, "price": price, "unit_price": round(price / (qty * pack), 4), "basis": "each", "cat": "10", "dept": "Food",
            "path": "Home Page/Food/Snacks", "variants": [], "store_brand": False, "stock": "Available", "flags": [], "primary": True}


CORN = "00078742054261"          # in the price list
CRISPS = "04099100012347"        # another chain's store brand: USDA names it
KETTLE = "04099100098765"        # named by Open Facts only, no size
NOWHERE = "00096619261574"       # nothing knows it
CASE = "10078742054268"          # Walmart lists it under the corn's item
THIRD = "00812345678907"         # Walmart knows it, but only another seller offers it
LIST = [
    row(101, "Great Value Golden Sweet Whole Kernel Corn, 15 oz", 0.87, 15, "oz", brand="Great Value", upc=CORN),
    row(102, "Lay's Baked Original Potato Crisps, 6 oz", 4.48, 6, "oz", brand="Lay's"),
    row(103, "Ruffles Baked Cheddar Potato Crisps, 6 oz", 4.28, 6, "oz", brand="Ruffles"),
    row(104, "Great Value Baked Potato Crisps, 6 oz", 2.24, 6, "oz", brand="Great Value"),
    row(105, "Great Value Kettle Cooked Jalapeno Potato Chips, 8 oz", 2.12, 8, "oz", brand="Great Value"),
    row(106, "Pedigree Complete Nutrition Adult Dry Dog Food, 18 lb", 16.98, 288, "oz", brand="Pedigree"),
    row(107, "Rayovac High Energy AA Alkaline Batteries, 8 Count", 6.47, 8, "ct", brand="Rayovac"),
]


class FakeWorker:
    """GET <WORKER>/v1/unknown, and nothing else."""
    def __init__(self, unknown=(), matches=(), status=200):
        self.unknown, self.matches, self.status, self.requests = list(unknown), list(matches), status, []

    def get(self, url, headers=None, timeout=None, params=None):
        self.requests.append((url, dict(headers or {}), params))
        r = mock.Mock(); r.status_code = self.status
        r.json = lambda: {"ok": True, "count": len(self.unknown), "unknown": [{"gtin": g, "n": 1, "state": "waiting"} for g in self.unknown],
                          "matches": [{"gtin": g, "upc": u, "n": 1} for g, u in self.matches]}
        return r


class FakeWalmart:
    """wm.get(path) -> {"items": [...]}; a barcode Walmart does not know is HTTP 400 "UPC not found", as in production."""
    def __init__(self, known=None, fail_after=None, error=None):
        self.known, self.calls, self.paths, self.fail_after, self.error = known or {}, 0, [], fail_after, error

    def get(self, path):
        if self.fail_after is not None and self.calls >= self.fail_after:
            raise self.error
        self.calls += 1; self.paths.append(path)
        code = path.split("=")[1].zfill(14)
        if code not in self.known:
            raise RuntimeError(f"HTTP 400 for {path}: " + '{"errors":[{"code":4023,"message":"UPC not found"}]}')
        return {"items": self.known[code]}


class FakeSource:
    def __init__(self, known=None, asked=True):
        self.known, self.asked, self.calls, self.stopped, self.seen = known or {}, asked, 0, None, []

    def product(self, gtin):
        self.calls += 1; self.seen.append(gtin)
        return self.known.get(gtin), self.asked


class Base(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp())
        self.env = mock.patch.dict(os.environ, {"SFB_STORE": str(self.tmp), "SFB_NO_COMMIT": "1", "LIVE_CHECK_URL": WORKER, "FDC_API_KEY": ""})
        self.env.start()
        import crawler.store, crawler.identify, crawler.lookup
        for m in (crawler.store, crawler.identify, crawler.lookup):
            importlib.reload(m)
        self.store, self.identify, self.lookup = crawler.store, crawler.identify, crawler.lookup
        self.store.write_jsonl_gz(self.tmp / "build" / "published" / "items.jsonl.gz", LIST)
        self.store.write_json(self.tmp / "build" / "published" / "manifest.json", {"version": "run-1"})
        self.store.write_jsonl_gz(self.tmp / "identify" / "products_us.jsonl.gz", [
            {"upc": CRISPS, "name": "Baked Potato Crisps", "brand": "Clancy's", "quantity": "6 oz", "store": "Aldi", "source": "usda"}])
        self.now = NOW
        self.wants = []

    def tearDown(self):
        self.env.stop(); shutil.rmtree(self.tmp)

    def go(self, worker=None, wm=None, room=100, of=None, usda=None, cfg=None):
        self.worker = worker or FakeWorker()
        self.wm = wm or FakeWalmart()
        self.of, self.usda = of or FakeSource(), usda or FakeSource()
        return self.lookup.run(lambda: self.wm, cfg, self.now, session=self.worker, walmart_room=lambda: room, open_facts=self.of,
                               usda=self.usda, want=self.wants.append)

    def read(self, rel):
        return self.store.read_json(self.tmp / rel)

    def log(self):
        idx = self.read("lookup/answers.json")
        recs = []
        for f in sorted((self.tmp / "lookup" / "log").glob(f"g{idx['gen']:04d}-*.json")):
            recs += json.loads(f.read_text())["records"]
        return idx, recs


class Agreement(unittest.TestCase):
    """The rule a volunteer's match is judged by, on the kinds of pairs the sources really hold."""

    def setUp(self):
        from crawler import lookup
        self.lookup = lookup

    def test_a_multi_pack_a_short_name_and_a_store_brand_without_its_size_do_not_agree(self):
        a = self.lookup.agrees
        pairs = [
            # a multi-pack never agrees with a single: one can against twelve, one can against eight
            ({"brand": "Pedigree", "name": "Dog Food Chicken", "quantity": "13.2 oz"},
             row(5, "Pedigree Chopped Ground Dinner Chicken Wet Dog Food Variety, 12 Count", 15.98, 12, "ct", brand="Pedigree"), "pack"),
            ({"brand": "Bush's", "name": "Beans", "quantity": "16 oz"}, row(7, "Bush's Original Baked Beans, 8 Pack Cans", 15.98, 8, "ct", brand="Bush's"), "pack"),
            ({"brand": "Coca-Cola", "name": "Coca-Cola Classic Cola Soda", "quantity": "12 fl oz"},
             row(1, "Coca-Cola Classic Cola Soda Pop, 24 Pack Cans", 13.98, 24, "ct", brand="Coca-Cola"), "pack"),
            ({"brand": "Nature Valley", "name": "Crunchy Granola Bars Oats Honey", "quantity": "12 pack"},
             row(8, "Nature Valley Crunchy Granola Bars Oats 'n Honey, 1.49 oz", 0.98, 1.49, "oz", brand="Nature Valley"), "pack"),
            # a one- or two-word name says too little without a size that confirms it
            ({"brand": "Tyson", "name": "Chicken", "quantity": ""}, row(3, "Tyson Fully Cooked Chicken Nuggets Family Pack, 5 lb", 14.97, 80, "oz", brand="Tyson"), "short"),
            ({"brand": "Pedigree", "name": "Dog Food", "quantity": ""}, LIST[5], "short"),
            ({"brand": "Snapple", "name": "Peach Tea", "quantity": ""}, row(5, "Snapple Diet Peach Tea, 16 fl oz bottle", 1.68, 16, "fl oz", brand="Snapple"), "short"),
            # another chain's store brand against Walmart's own: the product words and, when both state one, the size
            ({"brand": "Kroger", "name": "Milk", "quantity": ""}, row(2, "Great Value Chocolate Almond Milk, 64 fl oz", 2.98, 64, "fl oz", brand="Great Value"), "short"),
            ({"brand": "Kirkland Signature", "name": "AA Batteries", "quantity": ""},
             row(6, "Great Value Alkaline AA Batteries, 48 Count", 15.97, 48, "ct", brand="Great Value"), "short"),
            ({"brand": "Kirkland Signature", "name": "AA Batteries", "quantity": ""}, row(6, "Great Value AA Batteries, 48 Count", 15.97, 48, "ct", brand="Great Value"), "short"),
            ({"brand": "Clancy's", "name": "Baked Potato Crisps", "quantity": "36 oz"}, LIST[3], "size"),
            ({"brand": "Clancy's", "name": "Baked Potato Crisps", "quantity": "6 count"}, LIST[3], "size"),
        ]
        for p, r, why in pairs:
            self.assertEqual(a(p, r), (False, why), (p["name"], r["name"]))
        # the size is what confirms a short name, and a pack whose total is the product's is the same thing
        self.assertEqual(a({"brand": "Tyson", "name": "Chicken Nuggets", "quantity": "5 lb"}, pairs[4][1]), (True, "ok"))
        self.assertEqual(a({"brand": "Kroger", "name": "Almond Milk", "quantity": "64 fl oz"}, pairs[7][1]), (True, "ok"))
        self.assertEqual(a({"brand": "Coca-Cola", "name": "Coca-Cola Classic Cola Soda", "quantity": "24 x 12 fl oz"},
                           row(1, "Coca-Cola Classic Cola Soda Pop, 12 fl oz Cans, 24 Pack", 13.98, 12, "fl oz", pack=24, brand="Coca-Cola")), (True, "ok"))
        self.assertEqual(self.lookup.name_words({"brand": "Jimmy Dean", "name": "Original Sausage Patties"}), 3)
        self.assertEqual(self.lookup.name_words({"brand": "Bush's", "name": "Bush's Beans, 16 oz"}), 1)

    def test_matches_that_agree_with_the_product_name(self):
        a = self.lookup.agrees
        pairs = [
            ({"brand": "Jimmy Dean", "name": "Original Sausage Patties", "quantity": ""},
             row(1, "Jimmy Dean Frozen Heat 'N Serve Original Pork Breakfast Sausage Patties, 8 Count", 5.98, 8, "ct", brand="Jimmy Dean")),
            ({"brand": "Clancy's", "name": "Baked Potato Crisps", "quantity": "6 oz"}, LIST[3]),          # Aldi's brand -> Walmart's own brand
            ({"brand": "Body armor", "name": "Body Armor Fruit Punch Sports Drink", "quantity": "16 fl oz"},
             row(2, "BODYARMOR Sports Drink Fruit Punch, 16 fl oz Bottle", 1.48, 16, "fl oz", brand="BODYARMOR")),
            ({"brand": "Del Monte", "name": "Whole kernel corn", "quantity": "432 g"},                       # grams against ounces
             row(3, "Del Monte Golden Sweet Whole Kernel Corn, 15.25 oz Can", 1.28, 15.25, "oz", brand="Del Monte")),
            ({"brand": "", "name": "Honey Nut Cheerios Cereal", "quantity": ""},                             # no brand stated
             row(4, "Honey Nut Cheerios Heart Healthy Breakfast Cereal, 10.8 oz", 3.68, 10.8, "oz", brand="Cheerios")),
            ({"brand": "Snapple", "name": "Peach Tea", "quantity": ""},
             row(5, "Snapple Peach Tea, 16 fl oz recycled plastic bottle", 1.68, 16, "fl oz", brand="Snapple")),
        ]
        for p, r in pairs:
            self.assertEqual(a(p, r), (True, "ok"), (p["name"], r["name"]))

    def test_matches_that_disagree(self):
        a = self.lookup.agrees
        pairs = [
            ("brand", {"brand": "Hershey's", "name": "Hershey's Syrup", "quantity": "24 oz"},
             row(1, "Mrs. Butterworth's Original Syrup, 24 fl oz", 3.98, 24, "fl oz", brand="Mrs. Butterworth's")),
            ("brand", {"brand": "Clancy's", "name": "Baked Potato Crisps", "quantity": "6 oz"}, LIST[1]),   # a store brand is not Lay's
            ("size", {"brand": "Del Monte", "name": "Whole Kernel Corn", "quantity": "15.25 oz"},
             row(2, "Del Monte Whole Kernel Corn, 8.75 oz Can", 1.08, 8.75, "oz", brand="Del Monte")),
            ("size", {"brand": "Great Value", "name": "Purified Drinking Water", "quantity": "16.9 fl oz"},     # one bottle against a case
             row(3, "Great Value Purified Drinking Water, 16.9 fl oz, 40 Count", 5.48, 16.9, "fl oz", pack=40, brand="Great Value")),
            ("words", {"brand": "Snapple", "name": "Peach Tea", "quantity": ""},
             row(4, "Snapple Kiwi Strawberry Juice Drink, 16 fl oz", 1.68, 16, "fl oz", brand="Snapple")),
            ("words", {"brand": "Pedigree", "name": "Complete Nutrition Adult Dry Dog Food", "quantity": ""},
             row(5, "Pedigree Dentastix Fresh Dog Treats", 9.98, 25, "ct", brand="Pedigree")),
            ("words", {"brand": "", "name": "Chili", "quantity": ""},                                         # one word and no brand: not enough
             row(6, "Hormel Chili With Beans, 15 oz", 2.18, 15, "oz", brand="Hormel")),
        ]
        for why, p, r in pairs:
            self.assertEqual(a(p, r), (False, why), (p["name"], r["name"]))

    def test_a_name_that_is_only_a_brand_names_no_product(self):
        self.assertFalse(self.lookup.has_name({"brand": "Suave", "name": "Suave", "quantity": ""}))
        self.assertFalse(self.lookup.has_name({"brand": "", "name": "", "quantity": "12 oz"}))
        self.assertTrue(self.lookup.has_name({"brand": "Suave", "name": "Suave Essentials Ocean Breeze Shampoo", "quantity": ""}))


class Run(Base):
    def test_each_kind_of_answer(self):
        wm = FakeWalmart({
            CASE: [{"itemId": 101, "name": "Great Value Golden Sweet Whole Kernel Corn, 15 oz", "salePrice": 0.87, "upc": "078742054261"}],
            THIRD: [{"itemId": 999, "name": "Acme Kettle Corn Popcorn, 7 oz", "brandName": "Acme", "size": "7 oz", "salePrice": 5.99, "marketplace": True}],
        })
        of = FakeSource({KETTLE: {"name": "Kettle Chips", "brand": "Clancy's", "quantity": "", "src": "openfacts"}})
        res = self.go(FakeWorker([CORN, CRISPS, KETTLE, NOWHERE, CASE, THIRD]), wm, of=of)
        self.assertEqual(res["status"], "ok"); self.assertEqual(res["looked_up"], 6)
        self.assertEqual(res["found"], {"item": 2, "equiv": 1, "name": 2, "none": 1, "pending": 0})
        idx, recs = self.log()
        by = {r["gtin"]: r for r in recs}
        self.assertEqual(idx, {"gen": 1, "seq": 6, "page_size": 200, "updated": NOW.isoformat(timespec="seconds")})
        self.assertEqual([r["seq"] for r in recs], [1, 2, 3, 4, 5, 6])
        # 1. in the price list: no Walmart call for it
        self.assertEqual(by[CORN], {"seq": by[CORN]["seq"], "gtin": CORN, "kind": "item", "src": "list", "upc": CORN, "id": 101,
                                    "title": "Great Value Golden Sweet Whole Kernel Corn, 15 oz", "at": "2026-12-22", "agree": [], "disagree": []})
        self.assertNotIn(f"/items?upc={CORN[2:]}", wm.paths)
        # 2. Walmart lists the barcode under an item of the price list: that exact item
        self.assertEqual((by[CASE]["kind"], by[CASE]["src"], by[CASE]["upc"], by[CASE]["id"]), ("item", "walmart", CORN, 101))
        # Walmart knows it but the item is not in the list (another seller's offer): its name only, never a price of Walmart's
        self.assertEqual((by[THIRD]["kind"], by[THIRD]["src"], by[THIRD]["name"]), ("name", "walmart", "Acme Kettle Corn Popcorn, 7 oz"))
        self.assertNotIn("est", by[THIRD])
        # 3. USDA names another chain's store brand: identify's matcher values it, like the monthly equivalents
        e = by[CRISPS]
        self.assertEqual((e["kind"], e["src"], e["brand"], e["name"], e["quantity"]), ("equiv", "usda", "Clancy's", "Baked Potato Crisps", "6 oz"))
        m = self.identify.Matcher(LIST).one({"upc": CRISPS, "name": "Baked Potato Crisps", "brand": "Clancy's", "quantity": "6 oz"})[1]
        self.assertEqual(e["est"], round(m["est_price"] * 100)); self.assertEqual(e["conf"], m["confidence"])
        self.assertEqual(e["basis_id"], m["basis_id"]); self.assertEqual(e["basis"], f"{m['basis_id']:014d}", "the basis item by its own barcode")
        self.assertEqual(e["tier"], m["store_brand_factor"] is not None)
        # a name without a size cannot be valued: a hint only
        self.assertEqual((by[KETTLE]["kind"], by[KETTLE]["src"], by[KETTLE]["name"]), ("name", "openfacts", "Kettle Chips"))
        # nothing knows it
        self.assertEqual(by[NOWHERE], {"seq": by[NOWHERE]["seq"], "gtin": NOWHERE, "kind": "none", "retry": True})
        # cost: one Walmart call for each barcode the list did not have; the API sources only for what the files lack
        self.assertEqual(wm.calls, 5); self.assertEqual(res["walmart_calls"], 5)
        self.assertEqual(sorted(self.of.seen), sorted([KETTLE, NOWHERE])); self.assertEqual(sorted(self.usda.seen), sorted([KETTLE, NOWHERE]))
        self.assertIn(f"/items?gtin={CRISPS}", wm.paths, "an EAN-13 goes by gtin")
        self.assertIn(f"/items?gtin={CASE}", wm.paths, "a 14-digit case code goes by gtin, a UPC-A by upc, as in the live check")
        self.assertIn(f"/items?upc={NOWHERE[2:]}", wm.paths)
        self.assertEqual(self.wants, [0])
        latest = self.read("lookup/latest.json")
        self.assertEqual((latest["status"], latest["published"], latest["followed"]), ("ok", 6, 6))
        self.assertIn("6 looked up", self.lookup.summary_line(res))

    def test_only_the_number_list_is_read_from_the_worker_and_nothing_is_sent(self):
        self.go(FakeWorker([NOWHERE]))
        self.assertEqual([u for u, _, _ in self.worker.requests], [f"{WORKER}/v1/unknown"])
        ua = self.worker.requests[0][1]["user-agent"]
        self.assertEqual(ua, "barcode-lookup/1.0")
        for word in ("sfb", "strongsville", "food", "github", "@"):
            self.assertNotIn(word, ua.lower())

    def test_a_second_run_publishes_nothing_new_and_asks_nothing_again(self):
        self.go(FakeWorker([CORN, CRISPS, NOWHERE]))
        res = self.go(FakeWorker([NOWHERE]))            # the Worker still lists the one found nowhere (state retry)
        self.assertEqual((res["looked_up"], res["published"], res["walmart_calls"]), (0, 0, 0))
        self.assertEqual(self.log()[0]["seq"], 3)

    def test_a_barcode_nothing_knows_is_retried_on_a_slowing_schedule_then_dropped_then_forgotten(self):
        self.go(FakeWorker([NOWHERE]))
        st = lambda: self.read("lookup/state.json")["barcodes"].get(NOWHERE)
        self.assertEqual((st()["tries"], st()["next"]), (1, "2026-12-23"))
        calls = []
        for day, tries, nxt in ((1, 2, "2026-12-26"), (4, 3, "2027-01-02"), (11, 4, "2027-01-16"), (25, 5, "2027-02-15")):
            self.now = NOW + timedelta(days=day - 1, hours=5)
            self.assertEqual(self.go(FakeWorker([NOWHERE]))["looked_up"], 0, "not before its day")
            self.now = NOW + timedelta(days=day)
            res = self.go(FakeWorker([NOWHERE]))
            calls.append(res["walmart_calls"])
            self.assertEqual((st()["tries"], st()["next"]), (tries, nxt))
        self.assertEqual(calls, [1, 1, 1, 1])
        self.now = NOW + timedelta(days=55)
        self.go(FakeWorker([NOWHERE]))
        self.assertTrue(st()["dropped"]); self.assertEqual(self.log()[1][-1], {"seq": 2, "gtin": NOWHERE, "kind": "none", "retry": False})
        self.now = NOW + timedelta(days=100)
        self.assertEqual(self.go(FakeWorker())["looked_up"], 0); self.assertIsNotNone(st(), "dropped: no longer looked up")
        self.now = NOW + timedelta(days=146)
        self.go(FakeWorker())
        self.assertIsNone(st()); self.assertEqual(self.log()[1][-1], {"seq": 3, "gtin": NOWHERE, "kind": "gone"})
        # found later: the next retry answers it
        self.go(FakeWorker([KETTLE]))
        self.now += timedelta(days=1)
        self.go(FakeWorker([KETTLE]), of=FakeSource({KETTLE: {"name": "Kettle Chips", "brand": "Clancy's", "quantity": "8 oz", "src": "openfacts"}}))
        self.assertEqual(self.log()[1][-1]["kind"], "equiv")

    def test_without_room_for_walmart_the_barcodes_wait_and_the_job_does_not_fail(self):
        res = self.go(FakeWorker([CORN, CRISPS, NOWHERE]), room=0)
        self.assertEqual(res["status"], "waiting"); self.assertEqual(res["waiting_for_walmart"], 2); self.assertEqual(self.wm.calls, 0)
        self.assertEqual(self.wants, [2], "the call ledger is told how many calls wait")
        self.assertEqual([r["gtin"] for r in self.log()[1]], [CORN], "the price list answered what it could")
        self.assertEqual(self.read("lookup/state.json")["barcodes"][NOWHERE]["tries"], 0, "a barcode that could not be asked is not a try")
        self.assertTrue(self.lookup.due(res, None, NOW + timedelta(hours=3)), "it comes back in hours, not tomorrow")
        self.assertFalse(self.lookup.due(res, None, NOW + timedelta(hours=2)))
        res = self.go(FakeWorker([CRISPS, NOWHERE]), room=1)
        self.assertEqual((self.wm.calls, res["waiting_for_walmart"], res["status"]), (1, 1, "waiting"))
        res = self.go(FakeWorker([CRISPS, NOWHERE]), room=50)
        self.assertEqual((res["status"], res["waiting_for_walmart"]), ("ok", 0)); self.assertEqual(self.wants, [2, 1, 0])
        self.assertEqual(sorted(r["kind"] for r in self.log()[1]), ["equiv", "item", "none"])

    def test_walmarts_limit_or_an_outage_in_the_middle_leaves_the_rest_waiting(self):
        from crawler.wm import DailyLimit, Throttled
        for err in (DailyLimit("4500 Walmart calls in the last 24 hours"), Throttled("429 persisted"), requests.ConnectionError("down"), RuntimeError("HTTP 500 for /items")):
            shutil.rmtree(self.tmp / "lookup", ignore_errors=True)
            res = self.go(FakeWorker([CRISPS, NOWHERE, KETTLE]), FakeWalmart(fail_after=1, error=err))
            self.assertEqual((res["status"], res["waiting_for_walmart"], self.wm.calls), ("waiting", 2, 1), type(err).__name__)
            self.assertTrue(any("Walmart lookups stopped" in n for n in res["notes"]))
            self.assertIn(type(err).__name__, res["walmart_error"], "the caller is told what stopped Walmart")
            self.assertEqual(len(self.log()[1]), 1)

    def test_a_refused_key_is_reported_to_the_caller_and_the_barcodes_wait(self):
        res = self.go(FakeWorker([CRISPS, NOWHERE]), FakeWalmart(fail_after=0, error=RuntimeError("HTTP 401 for /items?upc=1: unauthorized")))
        self.assertIn("HTTP 401 ", res["walmart_error"]); self.assertEqual((res["status"], res["waiting_for_walmart"]), ("waiting", 2))
        self.assertEqual(self.read("lookup/latest.json")["walmart_error"], res["walmart_error"])
        self.assertNotIn("walmart_error", self.go(FakeWorker([CRISPS, NOWHERE])), "answered again: nothing to report")

    def test_an_api_that_could_not_be_asked_leaves_the_barcode_pending_not_unknown(self):
        res = self.go(FakeWorker([NOWHERE]), of=FakeSource(asked=False))
        self.assertEqual((res["status"], res["found"]["pending"], res["published"]), ("waiting", 1, 0))
        self.assertEqual(self.read("lookup/state.json")["barcodes"][NOWHERE]["tries"], 0)
        self.assertEqual(self.wm.calls, 1)
        self.assertEqual(self.read("lookup/state.json")["barcodes"][NOWHERE]["wm"], "2026-12-22", "Walmart answered: not found")
        res = self.go(FakeWorker([NOWHERE]))
        self.assertEqual((res["status"], res["found"]["none"]), ("ok", 1))
        self.assertEqual((self.wm.calls, res["walmart_calls"], self.of.calls), (0, 0, 1), "Walmart already said no: only the source still owed is asked")
        self.assertNotIn("wm", self.read("lookup/state.json")["barcodes"][NOWHERE])
        self.now += timedelta(days=1)
        self.assertEqual(self.go(FakeWorker([NOWHERE]))["walmart_calls"], 1, "its retry day: Walmart is asked again, once")

    def test_walmart_is_not_asked_twice_for_barcodes_the_other_sources_could_not_finish(self):
        # the Open Facts cap leaves 3 of 5 for the next run; the retry day's round is no different
        codes = [f"{40000000000000 + i}" for i in range(5)]
        calls = []
        for _ in range(3):
            res = self.go(FakeWorker(codes), of=self.lookup.OpenFacts(self.lookup.config({"open_facts_calls": 6}), mock.Mock(get=lambda *a, **k: mock.Mock(status_code=404)), sleep=lambda x: None))
            calls.append((res["walmart_calls"], res["found"]["pending"]))
        self.assertEqual(calls, [(5, 3), (0, 1), (0, 0)], "5 barcodes, 5 Walmart calls")
        self.now += timedelta(days=1)
        calls = []
        for _ in range(3):
            res = self.go(FakeWorker(codes), of=self.lookup.OpenFacts(self.lookup.config({"open_facts_calls": 6}), mock.Mock(get=lambda *a, **k: mock.Mock(status_code=404)), sleep=lambda x: None))
            calls.append(res["walmart_calls"])
        self.assertEqual(calls, [5, 0, 0], "the retry day: one call each again, not one a run")
        self.assertEqual({e["tries"] for e in self.read("lookup/state.json")["barcodes"].values()}, {2})

    def test_a_volunteers_match_is_judged_against_the_source_name(self):
        good, bad = LIST[3]["upc"], LIST[5]["upc"]             # Great Value Baked Potato Crisps; dog food
        self.go(FakeWorker([CRISPS], [(CRISPS, bad)]))
        rec = self.log()[1][-1]
        self.assertEqual((rec["kind"], rec["agree"], rec["disagree"]), ("equiv", [], [bad]), "the source's answer spreads, the match does not")
        res = self.go(FakeWorker([], [(CRISPS, good)]))
        rec = self.log()[1][-1]
        self.assertEqual((rec["seq"], rec["agree"], rec["disagree"]), (2, [good], [bad]))
        self.assertEqual(res["walmart_calls"], 0, "judging a match costs no Walmart call")
        self.assertEqual(self.go(FakeWorker([], [(CRISPS, good)]))["published"], 0, "a verdict is published once")
        # a barcode Walmart itself lists: only that item agrees
        self.go(FakeWorker([], [(CORN, bad), (CORN, CORN)]))
        rec = self.log()[1][-1]
        self.assertEqual((rec["gtin"], rec["kind"], rec["agree"], rec["disagree"]), (CORN, "item", [CORN], [bad]))
        # no source knows the barcode: nothing to judge by, the Worker waits for a second phone
        self.go(FakeWorker([], [(NOWHERE, good)]))
        rec = self.log()[1][-1]
        self.assertEqual(rec, {"seq": rec["seq"], "gtin": NOWHERE, "kind": "none", "retry": True})
        # a match with an item that is not in the price list disagrees (no phone could show it), so the Worker stops
        # offering it; when a new list has the item, it is judged again
        new = "00000000000109"
        self.go(FakeWorker([], [(CRISPS, new)]))
        self.assertEqual(self.read("lookup/state.json")["barcodes"][CRISPS]["votes"][new], "disagree")
        self.assertIn(new, self.log()[1][-1]["disagree"])
        self.store.write_jsonl_gz(self.tmp / "build" / "published" / "items.jsonl.gz", LIST + [row(109, "Great Value Baked Potato Crisps Family Size, 6.25 oz", 2.5, 6.25, "oz", brand="Great Value")])
        self.store.write_json(self.tmp / "build" / "published" / "manifest.json", {"version": "run-2"})
        self.go(FakeWorker())
        self.assertEqual(self.read("lookup/state.json")["barcodes"][CRISPS]["votes"], {good: "agree", bad: "disagree", new: "agree"})

    def test_a_new_price_list_rechecks_every_followed_barcode_for_free(self):
        self.go(FakeWorker([NOWHERE, CRISPS]))
        first = {r["gtin"]: r for r in self.log()[1]}
        rows = LIST + [row(108, "Kirkland Signature Mixed Nuts, 40 oz", 17.98, 40, "oz", brand="Kirkland Signature", upc=NOWHERE)]
        rows[3] = {**rows[3], "price": 4.48, "unit_price": round(4.48 / 6, 4)}
        self.store.write_jsonl_gz(self.tmp / "build" / "published" / "items.jsonl.gz", rows)
        self.store.write_json(self.tmp / "build" / "published" / "manifest.json", {"version": "run-2"})
        res = self.go(FakeWorker())
        self.assertEqual(res["walmart_calls"], 0)
        last = {r["gtin"]: r for r in self.log()[1]}
        self.assertEqual((last[NOWHERE]["kind"], last[NOWHERE]["src"], last[NOWHERE]["id"]), ("item", "list", 108))
        self.assertGreater(last[CRISPS]["est"], first[CRISPS]["est"], "the equivalent follows the new prices")
        self.assertEqual(self.go(FakeWorker())["published"], 0, "the same list again: nothing to do")

    def test_the_log_is_paged_and_written_afresh_when_most_of_it_is_superseded(self):
        codes = [f"{40000000000000 + i}" for i in range(7)]
        cfg = {"page_size": 3, "retry_days": [1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1]}
        self.go(FakeWorker(codes), cfg=cfg)
        idx, recs = self.log()
        self.assertEqual((idx["gen"], idx["seq"], idx["page_size"]), (1, 7, 3))
        self.assertEqual(sorted(f.name for f in (self.tmp / "lookup" / "log").iterdir()), ["g0001-000000.json", "g0001-000001.json", "g0001-000002.json"])
        self.assertEqual([len(json.loads((self.tmp / "lookup" / "log" / f"g0001-00000{i}.json").read_text())["records"]) for i in range(3)], [3, 3, 1])
        # found one by one: records are appended to the last page, earlier pages are left as they are
        page0 = (self.tmp / "lookup" / "log" / "g0001-000000.json").read_text()
        of = FakeSource({codes[0]: {"name": "Kettle Chips", "brand": "Clancy's", "quantity": "", "src": "openfacts"}})
        self.now += timedelta(days=1)
        self.go(FakeWorker(codes), of=of, cfg=cfg)
        idx, recs = self.log()
        self.assertEqual((idx["gen"], idx["seq"]), (1, 8)); self.assertEqual([r["seq"] for r in recs], list(range(1, 9)))
        self.assertEqual((recs[-1]["gtin"], recs[-1]["kind"]), (codes[0], "name"))
        self.assertEqual((self.tmp / "lookup" / "log" / "g0001-000000.json").read_text(), page0)
        # ... until the log is mostly superseded records: one fresh generation with every answer once
        for i in range(1, 7):
            self.now += timedelta(days=1)
            of.known[codes[i]] = {"name": f"Kettle Chips Flavor {i}", "brand": "Clancy's", "quantity": "", "src": "openfacts"}
            self.go(FakeWorker(codes), of=of, cfg=cfg)
        self.assertEqual(self.log()[0], {**self.log()[0], "gen": 1, "seq": 14})
        # every volunteer match judged is one more record for its barcode: 14 more
        for upc in (LIST[1]["upc"], LIST[4]["upc"]):
            self.go(FakeWorker(codes, [(c, upc) for c in codes]), of=of, cfg=cfg)
        idx, recs = self.log()
        self.assertEqual(idx["gen"], 2); self.assertEqual(len(recs), 7); self.assertEqual([r["seq"] for r in recs], list(range(1, 8)))
        self.assertEqual({r["kind"] for r in recs}, {"name"}); self.assertTrue(all(len(r["agree"]) + len(r["disagree"]) == 2 for r in recs))
        self.assertTrue(all(f.name.startswith("g0002-") for f in (self.tmp / "lookup" / "log").iterdir()), "the earlier generation's pages are removed")

    def test_only_barcodes_still_waiting_for_an_answer_count_against_the_cap(self):
        inlist = [r["upc"] for r in LIST[:5]]
        cfg = {"max_waiting": 2, "max_answers": 6}
        res = self.go(FakeWorker(inlist + [CRISPS]), cfg=cfg)
        self.assertEqual((res["found"]["item"], res["found"]["equiv"], res["followed"], res["waiting"], res["not_taken"]), (5, 1, 6, 0, 0),
                         "six answers, none of them waits: the cap of 2 is not touched")
        codes = [f"{40000000000000 + i}" for i in range(6)]
        res = self.go(FakeWorker(codes[:2]), cfg=cfg)
        self.assertEqual((res["looked_up"], res["waiting"], res["not_taken"], res["followed"]), (2, 2, 0, 6), "answered barcodes hold no place: both new ones are taken")
        st = self.read("lookup/state.json")["barcodes"]
        self.assertEqual(sum(1 for g in inlist if g in st), 3, "kept in all: max_answers; the answers checked longest ago made room")
        self.assertEqual(sorted(r["gtin"] for r in self.log()[1] if r["kind"] == "gone"), sorted(g for g in inlist if g not in st))
        self.assertTrue(all(g in st for g in codes[:2]), "a barcode that waits is never forgotten for room")

    def test_a_full_waiting_list_gives_the_place_of_the_most_tried_barcode_to_a_new_one(self):
        codes = [f"{40000000000000 + i}" for i in range(6)]
        cfg = {"max_waiting": 3}
        self.go(FakeWorker(codes[:1]), cfg=cfg)
        self.now += timedelta(days=1)
        self.go(FakeWorker(codes[:3]), cfg=cfg)                 # codes[0] is tried a second time
        st = lambda: self.read("lookup/state.json")["barcodes"]
        self.assertEqual([st()[c]["tries"] for c in codes[:3]], [2, 1, 1])
        wm = FakeWalmart({CASE: [{"itemId": 101, "name": "corn", "salePrice": 1.0}]})
        res = self.go(FakeWorker([CASE, codes[3]]), wm, cfg=cfg)
        self.assertEqual((res["found"]["item"], res["found"]["none"], res["gave_way"], res["not_taken"]), (1, 1, 2, 0), "junk that waits does not keep a real barcode out")
        self.assertTrue(st()[codes[0]]["dropped"], "the one tried most often went first")
        self.assertEqual(sum(1 for c in codes[:3] if st()[c].get("dropped")), 2)
        self.assertEqual(res["waiting"], 2)
        dropped = [r for r in self.log()[1] if r["kind"] == "none" and r["retry"] is False]
        self.assertEqual(len(dropped), 2, "the Worker is told they are no longer tried")
        self.assertIn("gave their place", " ".join(res["notes"]))

    def test_new_barcodes_that_find_no_room_are_counted_in_the_summary(self):
        codes = [f"{40000000000000 + i}" for i in range(8)]
        cfg = {"max_waiting": 3, "max_per_run": 6}
        res = self.go(FakeWorker(codes[:3]), room=0, cfg=cfg)   # no Walmart call possible: three wait to be asked
        self.assertEqual((res["waiting"], res["not_taken"]), (3, 0))
        self.assertNotIn("NOT taken", self.lookup.summary_line(res))
        res = self.go(FakeWorker(codes), room=0, cfg=cfg)
        self.assertEqual((res["not_taken"], res["gave_way"], res["waiting"], res["followed"]), (5, 0, 3, 3), "a barcode not yet asked anywhere keeps its place")
        self.assertIn("5 new barcodes NOT taken for lack of room", self.lookup.summary_line(res))
        self.assertEqual(self.read("lookup/latest.json")["not_taken"], 5)
        res = self.go(FakeWorker(codes), cfg=cfg)
        self.assertEqual((res["looked_up"], res["not_taken"], res["found"]["none"]), (3, 5, 3), "the three are asked; the others still find no room")
        res = self.go(FakeWorker(codes), cfg=cfg)
        self.assertEqual((res["looked_up"], res["gave_way"], res["not_taken"]), (3, 3, 2), "asked and known nowhere: they give way to the next three")
        self.assertIn("2 new barcodes NOT taken", self.lookup.summary_line(res))

    def test_settings_out_of_range_keep_their_bounds(self):
        self.assertEqual(self.lookup.config({"max_answers": 99999, "page_size": 0, "retry_days": "x", "every_hours": 0})["max_answers"], 4500)
        c = self.lookup.config({"page_size": 0, "retry_days": "x", "every_hours": 0, "worker_url": 7, "max_answers": 50})
        self.assertEqual((c["page_size"], c["retry_days"], c["every_hours"], c["worker_url"], c["max_waiting"]), (1, [1, 3, 7, 14, 30], 1, "", 50))
        self.assertEqual(self.lookup.config(None)["max_waiting"], 1000)

    def test_a_log_written_afresh_keeps_the_runs_gone_records_and_an_empty_one_still_moves_the_index(self):
        codes = [f"{40000000000000 + i}" for i in range(8)]
        cfg = {"page_size": 3}
        self.go(FakeWorker(codes), cfg=cfg)
        for d in (1, 4, 11, 25, 55):
            self.now = NOW + timedelta(days=d)
            self.go(FakeWorker(), cfg=cfg)
        self.assertEqual((self.log()[0]["gen"], self.log()[0]["seq"]), (1, 16))
        self.now = NOW + timedelta(days=146)                    # forget day: 8 "gone" records would overflow the log
        res = self.go(FakeWorker(), cfg=cfg)
        idx, recs = self.log()
        self.assertEqual((idx["gen"], idx["seq"], res["published"], res["followed"]), (2, 8, 8, 0))
        self.assertEqual([(r["seq"], r["kind"]) for r in recs], [(i, "gone") for i in range(1, 9)], "the Worker is told to forget each one")
        self.assertEqual(self.read("lookup/state.json")["seq"], 8, "state and index agree")
        self.assertEqual(self.go(FakeWorker(), cfg=cfg)["published"], 0); self.assertEqual(self.log()[0]["gen"], 2)

    def test_a_lost_state_or_another_page_size_starts_a_generation_that_was_never_used(self):
        codes = [f"{40000000000000 + i}" for i in range(5)]
        self.go(FakeWorker(codes), cfg={"page_size": 4})
        self.assertEqual(self.log()[0], {"gen": 1, "seq": 5, "page_size": 4, "updated": NOW.isoformat(timespec="seconds")})
        # lookup/state.json is lost: the next log must not go on as generation 1 with a lower seq (the Worker would read nothing)
        (self.tmp / "lookup" / "state.json").unlink()
        self.now += timedelta(days=1)
        self.go(FakeWorker([NOWHERE]), cfg={"page_size": 4})
        idx, recs = self.log()
        self.assertEqual((idx["gen"], idx["seq"]), (2, 1)); self.assertEqual([(r["seq"], r["gtin"]) for r in recs], [(1, NOWHERE)])
        self.assertEqual([f.name for f in (self.tmp / "lookup" / "log").iterdir()], ["g0002-000000.json"])
        # lost again with nothing to publish: the index still names a new, empty generation
        (self.tmp / "lookup" / "state.json").unlink()
        self.go(FakeWorker(), cfg={"page_size": 4})
        self.assertEqual((self.log()[0]["gen"], self.log()[0]["seq"], self.log()[1]), (3, 0, []))
        # a state put back from before the last runs: neither its generation nor a used one
        self.store.write_json(self.tmp / "lookup" / "state.json", {"version": 1, "gen": 1, "seq": 5, "barcodes": {}})
        self.go(FakeWorker(), cfg={"page_size": 4})
        self.assertEqual(self.log()[0]["gen"], 4)
        # the page size changes: a new generation cut by the new size, and the index says which size its pages have
        self.go(FakeWorker(codes), cfg={"page_size": 4})
        self.assertEqual((self.log()[0]["gen"], self.log()[0]["seq"], self.log()[0]["page_size"]), (4, 5, 4))
        self.now += timedelta(days=1)
        res = self.go(FakeWorker(), cfg={"page_size": 2})
        idx, recs = self.log()
        self.assertEqual((idx["gen"], idx["seq"], idx["page_size"], res["published"]), (5, 5, 2, 5))
        self.assertEqual(sorted(f.name for f in (self.tmp / "lookup" / "log").iterdir()), ["g0005-000000.json", "g0005-000001.json", "g0005-000002.json"])
        self.assertEqual([len(json.loads(f.read_text())["records"]) for f in sorted((self.tmp / "lookup" / "log").iterdir())], [2, 2, 1])
        self.assertEqual(self.go(FakeWorker(), cfg={"page_size": 2})["published"], 0); self.assertEqual(self.log()[0]["gen"], 5, "the same size again: nothing to do")

    def test_an_unreachable_worker_or_no_address_stops_nothing(self):
        for worker in (FakeWorker(status=503), mock.Mock(get=mock.Mock(side_effect=requests.ConnectionError("down")))):
            res = self.go(worker)
            self.assertEqual(res["status"], "unreachable"); self.assertTrue(self.lookup.due(res, None, NOW + timedelta(hours=3)))
        with mock.patch.dict(os.environ, {"LIVE_CHECK_URL": ""}):
            res = self.go(FakeWorker([CORN]))
            self.assertEqual((res["status"], res["looked_up"], self.worker.requests), ("no worker address", 0, []))
            self.assertFalse(self.lookup.due(res, None, NOW + timedelta(hours=3)))
            self.assertEqual(self.lookup.worker_url({"worker_url": "https://w.example/"}), "https://w.example")
            for bad in ("http://w.example", "w.example", "https://w.example/?x=1", "javascript:alert(1)"):
                self.assertEqual(self.lookup.worker_url({"worker_url": bad}), "", bad)

    def test_due(self):
        d = self.lookup.due
        self.assertTrue(d(None, None, NOW)); self.assertTrue(d({"checked": "junk"}, None, NOW))
        ok = {"checked": NOW.isoformat(), "status": "ok"}
        self.assertFalse(d(ok, None, NOW + timedelta(hours=23))); self.assertTrue(d(ok, None, NOW + timedelta(hours=24)))
        self.assertTrue(d(ok, {"every_hours": 6}, NOW + timedelta(hours=6)))
        self.assertTrue(d({"checked": (NOW + timedelta(days=2)).isoformat()}, None, NOW), "a date in the future is not trusted")


class Sources(Base):
    def session(self, answers):
        calls = []

        def get(url, params=None, headers=None, timeout=None):
            calls.append((url, dict(params or {}), dict(headers or {})))
            status, body = answers(url)
            r = mock.Mock(); r.status_code = status; r.json = lambda: body
            return r
        return mock.Mock(get=get), calls

    def test_open_facts_is_asked_slowly_without_a_key_and_stops_at_its_cap_or_a_refusal(self):
        slept, t = [], [1000.0]
        s, calls = self.session(lambda url: (200, {"status": 1, "product": {"product_name": "Kettle Chips", "brands": "Clancy's, Aldi", "quantity": "8 oz"}})
                                if "openbeautyfacts" in url else (404, {}))
        of = self.lookup.OpenFacts(self.lookup.config({"open_facts_calls": 5}), s, sleep=lambda x: (slept.append(x), t.__setitem__(0, t[0] + x)), clock=lambda: t[0])
        p, asked = of.product(KETTLE)
        self.assertEqual((p, asked), ({"name": "Kettle Chips", "brand": "Clancy's", "quantity": "8 oz", "src": "openfacts"}, True))
        self.assertEqual([c[0] for c in calls], ["https://world.openfoodfacts.org/api/v2/product/4099100098765.json", "https://world.openbeautyfacts.org/api/v2/product/4099100098765.json"])
        self.assertEqual(calls[0][2]["user-agent"], "barcode-lookup/1.0"); self.assertNotIn("api_key", calls[0][1])
        of.product(NOWHERE)                                     # two more calls, then the third host
        self.assertEqual(calls[2][0], "https://world.openfoodfacts.org/api/v2/product/096619261574.json", "a UPC-A is asked as 12 digits")
        self.assertTrue(slept and all(7 <= x <= 7.5 for x in slept), "8 a minute to one host: under the limit of 15")
        self.assertEqual(of.product(CRISPS), (None, False), "the run's cap is reached: not asked, so not counted as unknown")
        self.assertEqual(of.calls, 5)
        s, calls = self.session(lambda url: (429, {}))
        of = self.lookup.OpenFacts(self.lookup.config(None), s, sleep=lambda x: None)
        self.assertEqual(of.product(KETTLE), (None, False)); self.assertEqual(of.product(CRISPS), (None, False))
        self.assertEqual(len(calls), 1, "a refusal ends the calls of the run"); self.assertIn("429", of.stopped)

    def test_usda_is_asked_only_with_a_key(self):
        s, calls = self.session(lambda url: (200, {"foods": [
            {"gtinUpc": "000000000000", "description": "OTHER"}, {"gtinUpc": "4099100012347", "description": "BAKED POTATO CRISPS", "brandName": "CLANCY'S", "packageWeight": "6 oz/170 g"}]}))
        none = self.lookup.Usda(self.lookup.config(None), key="", session=s)
        self.assertEqual(none.product(CRISPS), (None, True)); self.assertEqual(calls, [], "no key: no call, and the barcode is not held back")
        fdc = self.lookup.Usda(self.lookup.config({"usda_calls": 1}), key="k123", session=s)
        p, asked = fdc.product(CRISPS)
        self.assertEqual((p["name"], p["brand"], p["quantity"], p["src"], asked), ("Baked Potato Crisps", "Clancy's", "6 oz", "usda", True))
        self.assertEqual(calls[0][1]["api_key"], "k123"); self.assertEqual(calls[0][2]["user-agent"], "barcode-lookup/1.0")
        self.assertEqual(fdc.product(KETTLE), (None, False), "past the run's cap")
        bad = self.lookup.Usda(self.lookup.config(None), key="k123", session=mock.Mock(get=mock.Mock(side_effect=requests.ConnectionError("https://api.nal.usda.gov/x?api_key=k123 failed"))))
        self.assertEqual(bad.product(CRISPS), (None, False)); self.assertNotIn("k123", bad.stopped)

    def test_the_real_sources_are_used_when_none_is_given(self):
        s, calls = self.session(lambda url: (200, {"ok": True, "unknown": [{"gtin": KETTLE, "n": 2}], "matches": []}) if url.startswith(WORKER)
                                else (200, {"status": 1, "product": {"product_name": "Kettle Chips", "brands": "Clancy's", "quantity": "8 oz"}}))
        with mock.patch.object(self.lookup.time, "sleep", lambda x: None):
            res = self.lookup.run(lambda: FakeWalmart(), None, NOW, session=s, walmart_room=lambda: 10)
        self.assertEqual((res["status"], res["found"]["equiv"], res["open_facts_calls"], res["usda_calls"]), ("ok", 1, 1, 0))
        self.assertEqual([c[0].split("/")[2] for c in calls], ["worker.example", "world.openfoodfacts.org"])


if __name__ == "__main__":
    unittest.main()
