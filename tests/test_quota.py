"""crawler/quota.py: every Walmart call is counted per hour, and the pipeline stops before its share of Walmart's
daily limit (5,000 calls a day in the terms; 500 are left to the app's live check) in any 24 hours in a row."""
import importlib, json, os, shutil, tempfile, unittest
from datetime import datetime, timedelta, timezone
from pathlib import Path
from unittest import mock

import crawler.wm as wm
from test_wm import _client

T0 = datetime(2026, 12, 22, 14, 30, tzinfo=timezone.utc)


class Base(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp())
        self.env = mock.patch.dict(os.environ, {"SFB_STORE": str(self.tmp), "SFB_NO_COMMIT": "1"}); self.env.start()
        import crawler.store, crawler.crawl, crawler.quota
        importlib.reload(crawler.store); importlib.reload(crawler.crawl); importlib.reload(crawler.quota)
        self.store, self.crawl, self.quota = crawler.store, crawler.crawl, crawler.quota
        self.now = T0

    def tearDown(self):
        self.env.stop(); shutil.rmtree(self.tmp)

    def meter(self, cfg=None, hours=None, kind="crawl"):
        return self.quota.Meter(cfg=self.quota.config(cfg or {}), kind=kind, clock=lambda: self.now, hours=hours)


class Config(Base):
    def test_the_defaults_are_walmarts_limit_less_a_reserve_for_the_live_check(self):
        c = self.quota.config({})
        self.assertEqual((c["per_day"], c["reserve"], c["limit"], c["window_hours"]), (5000, 500, 4500, 24))

    def test_the_schedule_file_carries_the_setting(self):
        raw = json.loads(self.quota.SCHEDULE.read_text())["walmart_calls"]
        self.assertEqual(raw["per_day"], 5000, "Walmart's terms: 5,000 calls a day; raising it is the owner's decision")
        self.assertLessEqual(self.quota.config()["limit"], 5000 - 1)

    def test_a_broken_setting_keeps_the_defaults_and_the_reserve_never_reaches_the_limit(self):
        self.assertEqual(self.quota.config({"per_day": "many", "reserve": -3, "window_hours": True})["limit"], 4500)
        self.assertEqual(self.quota.config("nonsense")["limit"], 4500)
        self.assertEqual(self.quota.config({"per_day": 100, "reserve": 500})["limit"], 1)


class Window(Base):
    def test_the_window_is_the_current_hour_and_the_24_before_it(self):
        q = self.quota
        hours = {"2026-12-21T13": {"crawl": 7}, "2026-12-21T14": {"crawl": 100}, "2026-12-22T01": {"crawl": 300, "size": 20},
                 "2026-12-22T14": {"gate": 25}}
        self.assertEqual(q.used(hours, T0), 445, "13:00 yesterday is out, 14:00 yesterday (partly inside the 24 h) counts whole")
        self.assertEqual(q.room(hours, q.config({}), T0), 4500 - 445)
        self.assertEqual(q.used(hours, T0 + timedelta(hours=1)), 345)

    def test_room_at_names_the_hour_the_oldest_calls_leave_the_window(self):
        q = self.quota
        c = q.config({})
        hours = {"2026-12-22T01": {"crawl": 113}, "2026-12-22T02": {"crawl": 388}, "2026-12-22T03": {"crawl": 388},
                 "2026-12-22T04": {"crawl": 4274}}                       # 5,163 in all: over the limit, as on 2026-12-22
        self.assertEqual(q.room(hours, c, T0), 0)
        self.assertEqual(q.room_at(hours, c, 200, T0), datetime(2026, 12, 23, 4, 0, tzinfo=timezone.utc))
        self.assertIn("waits until about 2026-12-23 04:00 UTC", q.blocked("crawl", hours, c, T0))
        self.assertIsNone(q.blocked("identify", hours, c, T0), "a job without Walmart calls never waits")
        self.assertIsNone(q.blocked("crawl", {}, c, T0))
        self.assertIsNone(q.room_at(hours, c, 5000, T0), "more than the limit never fits")

    def test_jobs_that_cannot_stop_half_way_need_their_whole_cost(self):
        q = self.quota
        c = q.config({})
        hours = {"2026-12-22T10": {"crawl": 4450}}                       # room for 50
        self.assertTrue(q.blocked("build", hours, c, T0)); self.assertTrue(q.blocked("audit", hours, c, T0))
        self.assertTrue(q.blocked("crawl", hours, c, T0), "a run is not started for a handful of calls")
        hours = {"2026-12-22T10": {"crawl": 4200}}
        self.assertIsNone(q.blocked("build", hours, c, T0)); self.assertIsNone(q.blocked("crawl", hours, c, T0))

    def test_calls_per_day_by_kind(self):
        d = self.quota.by_day({"2026-12-21T23": {"crawl": 10}, "2026-12-22T00": {"crawl": 5, "gate": 25}, "2026-12-22T09": {"audit": 3}})
        self.assertEqual(d, {"2026-12-21": {"total": 10, "crawl": 10}, "2026-12-22": {"total": 33, "crawl": 5, "gate": 25, "audit": 3}})
        self.assertIn("| 2026-12-22 | 5 | 25 | 3 | 33 |", self.quota.table({"2026-12-22T00": {"crawl": 5, "gate": 25}, "2026-12-22T09": {"audit": 3}}, 2, T0))


class Metering(Base):
    def test_the_meter_counts_by_hour_and_kind_and_refuses_the_call_past_the_limit(self):
        m = self.meter({"per_day": 12, "reserve": 2})
        for _ in range(6):
            m.spend()
        m.kind = "gate"; self.now = T0 + timedelta(hours=1)
        for _ in range(4):
            m.spend()
        with self.assertRaises(wm.DailyLimit):
            m.spend()
        self.assertEqual(m.hours, {"2026-12-22T14": {"crawl": 6}, "2026-12-22T15": {"gate": 4}})
        saved = self.store.read_json(self.quota.path())
        self.assertEqual(saved["hours"], m.hours, "the ledger is written when the limit stops a run")
        self.assertEqual(saved["days"]["2026-12-22"]["total"], 10); self.assertEqual(saved["limit"], 10)
        self.now = T0 + timedelta(hours=25)                               # the first hour has left the window
        m.spend()
        self.assertEqual(m.room(), 5)

    def test_the_ledger_is_read_back_by_the_next_run_and_old_hours_are_dropped(self):
        m = self.meter(hours={"2026-10-01T05": {"crawl": 900}, "2026-12-22T13": {"crawl": 40}})
        m.spend(); m.save()
        hours, known = self.quota.load()
        self.assertTrue(known)
        self.assertEqual(hours, {"2026-12-22T13": {"crawl": 40}, "2026-12-22T14": {"crawl": 1}}, "45 days are kept")
        again = self.quota.Meter(cfg=self.quota.config({}), clock=lambda: self.now)
        self.assertEqual(again.room(), 4500 - 41)

    def test_the_file_is_rewritten_every_few_calls_so_a_stopped_run_loses_little(self):
        m = self.meter()
        for _ in range(self.quota.SAVE_EVERY - 1):
            m.spend()
        self.assertFalse(self.quota.path().exists())
        m.spend()
        self.assertEqual(self.store.read_json(self.quota.path())["hours"]["2026-12-22T14"]["crawl"], self.quota.SAVE_EVERY)

    def test_without_a_ledger_the_crawl_request_logs_seed_it(self):
        folder = self.tmp / "throttle"; folder.mkdir()
        t = datetime(2026, 12, 22, 1, 50, tzinfo=timezone.utc).timestamp()
        lines = [[t, 200], [t + 2, 429], [t + 2.5, "sleep", 5.0], [t + 8, 200], [t + 3600, 200]]
        (folder / "20261222-014336-full.events.jsonl").write_text("\n".join(json.dumps(x) for x in lines) + "\nnot json\n")
        hours, known = self.quota.load()
        self.assertTrue(known)
        self.assertEqual(hours, {"2026-12-22T01": {"crawl": 3}, "2026-12-22T02": {"crawl": 1}}, "a 429 is a call, a sleep is not")

    def test_nothing_is_known_without_ledger_or_logs(self):
        self.assertEqual(self.quota.load(), ({}, False))
        (self.tmp / "state").mkdir(); (self.tmp / "state" / "calls.json").write_text("{broken")
        self.assertEqual(self.quota.load(), ({}, False))


class Client(Base):
    def setUp(self):
        super().setUp()
        p = mock.patch("crawler.wm.time.sleep", lambda s: None); p.start(); self.addCleanup(p.stop)

    def test_the_client_stops_before_the_request_that_would_pass_the_limit(self):
        m = self.meter({"per_day": 5, "reserve": 2})
        c, _ = _client([200] * 10, meter=m)
        for _ in range(3):
            c.get("/x")
        with self.assertRaises(wm.DailyLimit):
            c.get("/x")
        self.assertEqual(c.s.requests, 3, "no request leaves once the limit is reached")
        self.assertEqual(c.calls, 3)

    def test_a_429_and_its_retry_are_both_calls(self):
        m = self.meter()
        c, _ = _client([429, 200, 500, 200], meter=m)
        c.get("/x"); c.get("/x")
        self.assertEqual(m.spent, 4); self.assertEqual(c.s.requests, 4)

    def test_a_client_without_a_meter_is_unlimited(self):
        c, _ = _client([200] * 3)
        for _ in range(3):
            c.get("/x")
        self.assertEqual(c.calls, 3)


class CrawlStops(Base):
    CFG = {"departments": [{"id": "1", "name": "Food", "core": True}, {"id": "3", "name": "Toys", "core": False}]}

    def test_a_crawl_pauses_at_the_limit_with_its_pages_and_cursor_saved_and_goes_on_later(self):
        base = "/api-proxy/service/affil/product/v2/paginated/items"
        # room for three calls; min_run_calls 1: a department is begun on whatever room there is (the rule that it is
        # not begun on the day's last crumbs has its own test below)
        meter = self.meter({"per_day": 4, "reserve": 1, "min_run_calls": 1})

        class Paged:
            def __init__(self):
                self.calls = 0; self.throttle_waited = 0; self.paths = []; self.meter = meter

            def get(self, path):
                self.meter.spend()
                self.calls += 1; self.paths.append(path)
                n = int(path.split("page=")[1]) if "page=" in path else 1
                cat = path.split("category=")[1].split("&")[0]
                last = n >= 5
                return {"items": [{"itemId": int(cat) * 1000 + n, "name": f"Item {n}, 10 oz", "salePrice": 1.0}], "totalPages": 5,
                        "nextPage": None if last else f"{base}?category={cat}&soldByWmt=true&page={n + 1}", "nextPageExist": not last}

        with mock.patch.object(self.store, "config", lambda: self.CFG), mock.patch.object(self.crawl, "_tolerance", lambda: 0.3):
            self.crawl.start("full")
            w = Paged()
            self.assertEqual(self.crawl.run(5, wm=w), "quota")
            st = self.store.read_json(self.crawl.STATE)
            food = st["departments"][0]
            self.assertEqual((st["status"], food["status"], food["pages"]), ("crawling", "crawling", 3))
            self.assertTrue(food["next"].endswith("page=4"), "the cursor after the last saved page")
            self.assertEqual(st["calls"], 3)
            self.assertEqual(self.store.read_json(self.quota.path())["hours"], {"2026-12-22T14": {"crawl": 3}})
            self.now = T0 + timedelta(hours=26)                           # a day later there is room again
            self.assertEqual(self.crawl.run(5, wm=w), "quota")
            st = self.store.read_json(self.crawl.STATE)
            self.assertEqual((st["departments"][0]["status"], st["departments"][0]["pages"]), ("done", 5))
            self.assertEqual(st["departments"][1]["pages"], 1)
            self.assertEqual(len(set(w.paths)), len(w.paths), "no page is fetched twice")

    def test_a_department_is_not_begun_on_the_last_crumbs_of_the_days_calls(self):
        # the pause then falls between departments, where the finished ones can be published first
        meter = self.meter({"per_day": 12, "reserve": 2, "min_run_calls": 6})   # room for ten; Food takes five

        class Paged:
            def __init__(self):
                self.calls = 0; self.throttle_waited = 0; self.meter = meter

            def get(self, path):
                self.meter.spend()
                self.calls += 1
                n = int(path.split("page=")[1]) if "page=" in path else 1
                cat = path.split("category=")[1].split("&")[0]
                return {"items": [{"itemId": int(cat) * 1000 + n, "name": f"Item {n}, 10 oz", "salePrice": 1.0}], "totalPages": 5,
                        "nextPage": None if n >= 5 else f"/api-proxy/service/affil/product/v2/paginated/items?category={cat}&soldByWmt=true&page={n + 1}",
                        "nextPageExist": n < 5}

        with mock.patch.object(self.store, "config", lambda: self.CFG), mock.patch.object(self.crawl, "_tolerance", lambda: 0.3):
            self.crawl.start("full")
            w = Paged()
            self.assertEqual(self.crawl.run(5, wm=w), "quota")
            st = self.store.read_json(self.crawl.STATE)
            self.assertEqual([(d["name"], d["status"], d["pages"]) for d in st["departments"]], [("Food", "done", 5), ("Toys", "pending", 0)])
            self.assertEqual(self.crawl.can_close(st), ["Toys"])
            self.assertEqual(self.crawl.close_done(), ["Toys"])
            st = self.store.read_json(self.crawl.STATE)
            self.assertEqual((st["status"], st["plan"], [d["name"] for d in st["departments"]], st["deferred"]), ("crawled", "refresh", ["Food"], ["Toys"]))
            self.assertEqual(self.crawl.close_done(), [], "a finished run is left alone")

    def test_between_two_departments_the_crawl_asks_whether_to_end_there(self):
        # crawler/ci.py finished_first answers: yes while the finished departments' published prices are stale
        meter = self.meter({"per_day": 500, "reserve": 0, "min_run_calls": 1})
        cfg = {"departments": [{"id": "1", "name": "Food"}, {"id": "2", "name": "Home", "split": [{"id": "21", "name": "Bath"}, {"id": "22", "name": "Bedding"}]},
                               {"id": "3", "name": "Toys"}], "exclude_node_ids": []}

        class Paged:
            def __init__(self):
                self.calls = 0; self.throttle_waited = 0; self.meter = meter

            def get(self, path):
                self.meter.spend()
                self.calls += 1
                n = int(path.split("page=")[1]) if "page=" in path else 1
                cat = path.split("category=")[1].split("&")[0]
                return {"items": [{"itemId": int(cat) * 1000 + n, "name": f"Item {n}, 10 oz", "salePrice": 1.0}], "totalPages": 2,
                        "nextPage": None if n >= 2 else f"/api-proxy/service/affil/product/v2/paginated/items?category={cat}&soldByWmt=true&page={n + 1}",
                        "nextPageExist": n < 2}

        with mock.patch.object(self.store, "config", lambda: cfg), mock.patch.object(self.crawl, "_tolerance", lambda: 0.3):
            self.crawl.start("full")
            asked = []

            def between(state):
                asked.append([d["name"] for d in state["departments"] if d["status"] == "done"])
                return len(asked[-1]) == 2
            w = Paged()
            self.assertEqual(self.crawl.run(5, wm=w, between=between), "boundary")
            st = self.store.read_json(self.crawl.STATE)
            self.assertEqual(asked, [["Food"], ["Food", "Home"]], "asked before Home and before Toys, never before the first "
                             "department or between the parts of Home")
            self.assertEqual([(d["name"], d["status"], d["pages"]) for d in st["departments"]],
                             [("Food", "done", 2), ("Home", "done", 4), ("Toys", "pending", 0)])
            self.assertEqual(st["status"], "crawling", "the crawl only stops; ci ends the run")
            self.assertEqual(w.calls, 6)
            # crawler/ci.py asks through the module's hook, for the length of one run
            asked.clear()
            with mock.patch.object(self.crawl, "ASK_BETWEEN", lambda state: asked.append("hook") or True):
                self.assertEqual(self.crawl.run(5, wm=w), "boundary")
            self.assertEqual((asked, w.calls), (["hook"], 6))
            self.assertEqual(self.crawl.close_done(), ["Toys"])


class LookupAllowance(Base):
    """The daily barcode lookup (crawler/lookup.py) has a small allowance of its own inside the same limit."""
    CFG = {"lookup_per_day": 200}

    def test_the_allowance_is_inside_the_limit_and_off_without_the_setting(self):
        q = self.quota
        self.assertEqual(q.config({})["lookup_per_day"], 0)
        self.assertEqual(json.loads(q.SCHEDULE.read_text())["walmart_calls"]["lookup_per_day"], 200)
        c = q.config(self.CFG)
        self.assertEqual((c["limit"], c["lookup_per_day"], c["lookup_wants"]), (4500, 200, 0))
        self.assertEqual(q.config({"per_day": 100, "reserve": 50, "lookup_per_day": 999})["lookup_per_day"], 50, "never more than the limit")
        self.assertIn("lookup", q.KINDS)
        hours = {"2026-12-22T10": {"crawl": 1000, "lookup": 150}}
        self.assertEqual(q.room(hours, c, T0, "lookup"), 50, "what is left of its 200")
        self.assertEqual(q.room(hours, c, T0), 3350, "nothing waits: nothing is held back from the other jobs")
        self.assertEqual(q.room({"2026-12-22T10": {"crawl": 4480}}, c, T0, "lookup"), 20, "and never past the limit")
        self.assertEqual(q.room(hours, q.config({}), T0, "lookup"), 0)

    def test_calls_the_lookup_waits_to_make_are_kept_back_from_the_other_jobs(self):
        q = self.quota
        c = q.config(self.CFG, wants=120)
        hours = {"2026-12-22T10": {"crawl": 4300}}
        self.assertEqual(q.held(hours, c, T0), 120); self.assertEqual(q.room(hours, c, T0), 80); self.assertEqual(q.room(hours, c, T0, "lookup"), 200)
        self.assertEqual(q.held({"2026-12-22T10": {"lookup": 150}}, c, T0), 50, "only what is left of the allowance")
        self.assertEqual(q.held(hours, q.config(self.CFG, wants=5000), T0), 200)
        self.assertIn(", 120 for the daily barcode lookup", q.blocked("crawl", hours, c, T0))
        self.assertIn("Walmart call limit: 4300 of 4500 calls used in the last 24 hours", q.blocked("crawl", hours, c, T0))
        self.assertIsNone(q.blocked("crawl", hours, q.config(self.CFG), T0), "with nothing waiting the crawl has its room")
        # a crawl's meter stops that many calls short; the lookup's meter then finds its room
        m = self.quota.Meter(cfg=c, kind="crawl", clock=lambda: self.now, hours={"2026-12-22T10": {"crawl": 4378}})
        m.cfg["lookup_wants"] = 120
        m.spend(); m.spend()
        with self.assertRaises(wm.DailyLimit) as e:
            m.spend()
        self.assertIn("120 of them kept for the daily barcode lookup", str(e.exception)); self.assertEqual(m.spent, 2)
        m.kind = "lookup"
        for _ in range(120):
            m.spend()
        with self.assertRaises(wm.DailyLimit):
            m.spend()                                                    # the limit itself
        self.assertEqual(q.used(m.hours, T0), 4500)

    def test_the_lookup_stops_at_its_allowance_while_the_other_jobs_go_on(self):
        m = self.meter(self.CFG, kind="lookup", hours={"2026-12-22T10": {"lookup": 198}})
        m.spend(); m.spend()
        with self.assertRaises(wm.DailyLimit) as e:
            m.spend()
        self.assertIn("the barcode lookup's 200 Walmart calls", str(e.exception))
        m.kind = "crawl"; m.spend()
        self.assertEqual(self.quota.by_day(m.hours)["2026-12-22"], {"total": 201, "lookup": 200, "crawl": 1})
        self.assertIn(" lookup ", self.quota.table(m.hours, days=1, now=T0).splitlines()[0], "the calls-per-day table has its column")

    def test_the_waiting_count_travels_in_the_ledger_file(self):
        m = self.meter(self.CFG, kind="lookup", hours={})
        m.want(37); m.save()
        self.assertEqual(self.store.read_json(self.quota.path())["lookup_wants"], 37)
        self.assertEqual(self.quota.lookup_wants(), 37)
        again = self.quota.Meter(clock=lambda: self.now)                  # the next run: settings and the count from the files
        self.assertEqual((again.wants, again.cfg["lookup_wants"], again.cfg["lookup_per_day"]), (37, 37, 200))
        self.assertEqual(self.quota.config()["lookup_wants"], 37)
        again.want(0); again.save()
        self.assertNotIn("lookup_wants", self.store.read_json(self.quota.path()))
        self.assertEqual(self.quota.lookup_wants(), 0)
        self.store.write_json(self.quota.path(), {"hours": {}, "lookup_wants": "many"})
        self.assertEqual(self.quota.lookup_wants(), 0)


if __name__ == "__main__":
    unittest.main()
