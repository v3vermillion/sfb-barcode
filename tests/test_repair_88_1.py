"""Repair of alert #88: a department refused for the same thing by two separate crawls is stock that ran out.

Seasonal's published rows were priced on 2026-10-21. The crawl of 2026-12-25 found 1,835 of 4,606 of them without a
price of Walmart's own (40%), the crawl of 2027-01-01 found 1,840 of 4,591 (40%): Easter, Valentine's Day and graduation
stock, every one "Not available", in a complete crawl (39 of 39 pages) that priced 4,568 listings. Past
`unlisted_rule.max_share` (0.35) none was kept and `departments_complete` held the department both times, as it would
have every week after (docs/DECISIONS.md 2027-01-01)."""
import json, os, shutil, tempfile, unittest
from datetime import date, datetime, timedelta, timezone
from pathlib import Path
from unittest import mock

from crawler import ci, identify, process, qa, store, storeprice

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
DETAIL = "2 of 3 published rows came back without Walmart's own price (67%, more than unlisted_rule.max_share): none kept"


def days_ago(n):
    return (datetime.now(timezone.utc) - timedelta(days=n)).isoformat(timespec="seconds")


def day_ago(n):
    return datetime.now(timezone.utc).date() - timedelta(days=n)


class ConfirmedBySecondCrawl(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp())
        cfg = {**store.config(), "unlisted_rule": {"keep_days": 365, "max_share": 0.35, "min_rows": 3}}
        self.patches = [mock.patch.dict(os.environ, {"SFB_NO_COMMIT": "1"}),
                        mock.patch.object(store, "ROOT", self.tmp), mock.patch.object(process, "BUILD", self.tmp / "build"),
                        mock.patch.object(storeprice, "DIR", self.tmp / "store_prices"),
                        mock.patch.object(identify, "OUT", self.tmp / "identify"),
                        mock.patch.object(store, "config", return_value=cfg)]
        for p in self.patches:
            p.start()
        self.n = 0

    def tearDown(self):
        for p in reversed(self.patches):
            p.stop()
        shutil.rmtree(self.tmp)

    def build(self, items, prev=None, held=None, crawled=None):
        """One build of a crawl of Food (`items`) over the published rows `prev`; returns ({id: row}, stats)."""
        self.n += 1
        run = f"run-{self.n}"
        shutil.rmtree(self.tmp / "raw", ignore_errors=True)
        store.write_json(self.tmp / "state" / "run.json", {"run_id": run, "plan": "refresh", "status": "crawled",
                         **({"crawled": crawled} if crawled else {}),
                         "departments": [{"id": "976759", "name": "Food", "status": "done"}]})
        store.write_jsonl_gz(self.tmp / "raw" / run / "976759" / "part-0001.jsonl.gz", items)
        pub = self.tmp / "build" / "published"
        if prev is not None:
            store.write_jsonl_gz(pub / "items.jsonl.gz", list(prev))
            store.write_json(pub / "manifest.json", {"version": "run-0", "published": days_ago(60), "full_published": days_ago(70),
                                                     "departments": {"Food": {"crawled": days_ago(72), "run_id": "run-0"}},
                                                     **({"held": {"Food": held}} if held else {})})
        stats = process.build()
        return {r["id"]: r for r in store.iter_jsonl_gz(self.tmp / "build" / "candidate" / "items.jsonl.gz")}, stats

    def published(self):
        rows, _ = self.build([BEANS, SALSA, CHIPS])
        return [dict(r) for r in rows.values()]

    def problems(self, stats):
        state = {"departments": [{"id": "976759", "name": "Food", "status": "done"}]}
        return qa.department_problems(state, stats, {"976759": {"name": "Food"}}, None, None)[0]

    def test_a_first_crawl_past_the_share_is_refused_as_before(self):
        prev = self.published()
        rows, stats = self.build([BEANS, NO_PRICE, OTHER_SELLER], prev=prev)
        self.assertEqual(set(rows), {11})
        self.assertEqual(stats["unlisted"]["refused"], {"Food": {"published": 3, "unlisted": 2, "share": 0.6667}})
        self.assertNotIn("confirmed", stats["unlisted"])
        self.assertIn("Food", self.problems(stats))

    def test_the_same_finding_in_an_earlier_crawl_the_publish_set_aside_keeps_the_rows(self):
        # the record of 2027-01-01: manifest.held names the run of a week before and what it found
        prev = self.published()
        held = {"since": days_ago(7), "run_id": "run-a-week-ago", "gate": "departments_complete", "detail": DETAIL, "rules": "82842cd51c7f1c1f"}
        rows, stats = self.build([{**BEANS, "salePrice": 2.36}, NO_PRICE, OTHER_SELLER], prev=prev, held=held)
        self.assertEqual(set(rows), {11, 12, 13})
        for i, price in ((12, 3.18), (13, 2.00)):
            self.assertEqual(rows[i]["price"], price)
            self.assertEqual(rows[i]["priced"], day_ago(72).isoformat(), "the day of the price, not of this crawl")
            self.assertTrue({"unlisted", "carried_over"} <= set(rows[i]["flags"]))
        un = stats["unlisted"]
        self.assertEqual((un["kept"], un["refused"], un["shares"]), (2, {}, {"Food": 0.6667}))
        self.assertEqual(un["confirmed"], {"Food": {"published": 3, "unlisted": 2, "share": 0.6667, "earlier_run": "run-a-week-ago",
                                                    "earlier_share": 0.6667, "earlier_day": day_ago(7).isoformat()}})
        self.assertEqual(self.problems(stats), {}, "departments_complete has nothing against the department")

    def test_the_same_finding_in_the_candidate_still_on_disk_keeps_the_rows(self):
        # a held candidate that published nothing leaves no manifest entry: its own stats.json is the record
        prev = self.published()
        _, first = self.build([BEANS, NO_PRICE, OTHER_SELLER], prev=prev)
        self.assertIn("Food", first["unlisted"]["refused"])
        path = self.tmp / "build" / "candidate" / "stats.json"
        path.write_text(json.dumps({**json.loads(path.read_text()), "built": days_ago(7)}))
        rows, stats = self.build([BEANS, NO_PRICE, OTHER_SELLER], prev=prev)
        self.assertEqual(set(rows), {11, 12, 13})
        self.assertEqual(stats["unlisted"]["refused"], {})
        self.assertEqual(stats["unlisted"]["confirmed"]["Food"]["earlier_run"], "run-2")

    def test_the_same_crawl_built_again_or_a_crawl_of_the_same_days_confirms_nothing(self):
        prev = self.published()
        for held in ({"since": days_ago(7), "run_id": "run-2", "gate": "departments_complete", "detail": DETAIL},    # this very run
                     {"since": days_ago(1), "run_id": "other", "gate": "departments_complete", "detail": DETAIL},    # yesterday's
                     {"since": days_ago(7), "run_id": "other", "gate": "category_counts", "detail": "largest category change 56%"},
                     {"since": days_ago(7), "run_id": "other", "gate": "departments_complete", "detail": "status partial"},
                     {"since": days_ago(80), "run_id": "other", "gate": "departments_complete", "detail": DETAIL}):  # before the published prices
            self.n = 1
            rows, stats = self.build([BEANS, NO_PRICE, OTHER_SELLER], prev=prev, held=held)
            self.assertEqual((set(rows), list(stats["unlisted"]["refused"])), ({11}, ["Food"]), held)
        # the crawl's own day counts, not the day of the build: crawled five days ago, two days after the earlier one
        held = {"since": days_ago(7), "run_id": "other", "gate": "departments_complete", "detail": DETAIL}
        rows, stats = self.build([BEANS, NO_PRICE, OTHER_SELLER], prev=prev, held=held, crawled=days_ago(5))
        self.assertEqual(set(rows), {11})

    def test_a_share_that_has_grown_since_or_an_earlier_one_under_the_limit_confirms_nothing(self):
        earlier = lambda share, ago=7: [{"run_id": "other", "share": share, "day": day_ago(ago)}]
        man = {"departments": {"Seasonal": {"crawled": days_ago(72)}}}
        ok = lambda share, e, rule=None, m=man: process.refusal_confirmed("Seasonal", share, day_ago(0), e, m, rule or {})
        self.assertEqual(ok(0.4008, earlier(0.3984))["run_id"], "other", "1,840 of 4,591 after 1,835 of 4,606")
        self.assertIsNotNone(ok(0.44, earlier(0.3984)))
        self.assertIsNone(ok(0.80, earlier(0.3984)), "twice the share is another finding: refused, and judged by the next crawl")
        self.assertIsNone(ok(0.36, earlier(0.34)), "the earlier crawl was under the limit: it refused nothing")
        self.assertIsNone(ok(0.4008, []))
        self.assertIsNone(ok(0.4008, earlier(0.3984, ago=2)))
        self.assertIsNotNone(ok(0.4008, earlier(0.3984, ago=3)))
        self.assertIsNone(ok(0.4008, earlier(0.3984, ago=90)), "older than the published prices")
        self.assertIsNotNone(ok(0.4008, earlier(0.3984), m={}), "no date of the published prices on record")
        for off in (0, None, "3", True):
            self.assertIsNone(ok(0.4008, earlier(0.3984), rule={"confirm_days": off}), off)
        self.assertIsNone(ok(0.4008, earlier(0.3984), rule={"max_share": None}), "no limit, nothing to confirm")
        self.assertIsNotNone(ok(0.4008, earlier(0.3984), rule={"confirm_days": 7, "confirm_margin": 0.01}))
        self.assertIsNone(ok(0.4008, earlier(0.3984), rule={"confirm_days": 8}))

    def test_the_records_of_alert_88_are_read_as_they_were_written(self):
        manifest = {"held": {"Seasonal": {"detail": "1835 of 4606 published rows came back without Walmart's own price (40%, more than "
                                                    "unlisted_rule.max_share): none kept",
                                          "gate": "departments_complete", "rules": "82842cd51c7f1c1f",
                                          "run_id": "20261224-122050-refresh", "since": "2026-12-25T20:00:47+00:00"},
                             "Pets": {"gate": "sample_review", "run_id": "20261223-045243-refresh", "since": "2026-12-23T08:46:36+00:00"}}}
        stats = {"run_id": "20270101-212320-refresh", "built": "2027-01-01T21:31:02+00:00",
                 "unlisted": {"refused": {"Seasonal": {"published": 4591, "share": 0.4008, "unlisted": 1840}}}}
        er = process.earlier_refusals
        self.assertEqual(er("Seasonal", "20270108-221500-refresh", manifest, stats),
                         [{"run_id": "20270101-212320-refresh", "share": 0.4008, "day": date(2027, 1, 1)},
                          {"run_id": "20261224-122050-refresh", "share": 0.3984, "day": date(2026, 12, 25)}])
        self.assertEqual([e["run_id"] for e in er("Seasonal", "20270101-212320-refresh", manifest, stats)], ["20261224-122050-refresh"],
                         "the candidate's own stats are no earlier crawl")
        self.assertEqual(er("Pets", "x", manifest, stats), [])
        self.assertEqual(er("Seasonal", "x", None, None), [])
        self.assertEqual(er("Seasonal", "x", {"held": {"Seasonal": {"gate": "departments_complete", "detail": "0 of 0 published rows came back "
                                                                    "without Walmart's own price", "run_id": "r", "since": "2026-12-25"}}}, {}), [])


class HeldCandidateIsBuiltAgain(unittest.TestCase):
    """The candidate of 2027-01-01 is on disk with its raw pages: once the build can keep the rows, it is built again
    instead of waiting for the crawl of a week later."""
    REFUSED = ("1 departments checked; sizing used: Seasonal: 1840 of 4591 published rows came back without Walmart's own price "
               "(40%, more than unlisted_rule.max_share): none kept")

    def gates(self, detail, **more):
        return {"status": "hold", "config_hash": "h", "checked": "2027-01-01T21:44:35+00:00", "transient": False,
                "rules": "7d7af90073757a44", "rules_checked": "7d7af90073757a44",
                "gates": {"departments_complete": {"pass": False, "detail": detail, "threshold": 0.3, "value": 1},
                          "item_count": {"pass": True}, **more}}

    def decide(self, gates, rules):
        state = {"run_id": "20270101-212320-refresh", "plan": "refresh", "status": "needs_review", "updated": "2027-01-01T21:29:29+00:00",
                 "departments": [{"id": "1085632", "name": "Seasonal", "status": "done", "pages": 39, "total_pages": 39}]}
        manifest = {"version": "20261227-143139-refresh", "published": "2026-12-27T21:34:40+00:00",
                    "departments": {"Seasonal": {"crawled": "2026-10-21T02:20:59+00:00", "run_id": "20261020-172046-refresh"}}}
        now = datetime(2027, 1, 1, 23, 17, tzinfo=timezone.utc)
        return ci.decide(state, manifest, None, None, gates, {}, now, current_hash="h", rules=rules)

    def test_a_refusal_for_rows_without_walmarts_price_is_the_builds_to_decide(self):
        g = self.gates(self.REFUSED)
        self.assertFalse(ci.walmart_cut_short(g))
        self.assertEqual(self.decide(g, "328da939dd0c4ef0"), "recheck", "the build rules changed: the same crawl is built again")
        self.assertNotEqual(self.decide(g, "7d7af90073757a44"), "recheck", "the rules that held it: nothing to build")
        self.assertNotEqual(self.decide({**g, "rules_checked": "328da939dd0c4ef0"}, "328da939dd0c4ef0"), "recheck", "once")

    def test_a_crawl_walmart_cut_short_is_still_not_built_again(self):
        for detail in ("1 departments checked; sizing used: Seasonal: status partial", "Seasonal: 12 pages vs 39 sized (-69%)", "", None):
            g = self.gates(detail)
            self.assertTrue(ci.walmart_cut_short(g), detail)
            self.assertNotEqual(self.decide(g, "328da939dd0c4ef0"), "recheck", detail)
        self.assertTrue(ci.walmart_cut_short({"gates": {"departments_complete": {"pass": False}}}))
        self.assertFalse(ci.walmart_cut_short(self.gates("status partial", item_count={"pass": False})), "another gate failed too")


if __name__ == "__main__":
    unittest.main()
