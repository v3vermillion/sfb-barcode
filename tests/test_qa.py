"""Acceptance gates: every gate passes and holds on small synthetic snapshots; finalize; publish + history."""
import json, unittest
from unittest import mock

import requests
from cryptography.hazmat.primitives import serialization
from cryptography.hazmat.primitives.asymmetric import rsa

from _fixtures import StoreCase, FakeWM, snapshot_rows, make_state, make_stats, row, RUN_ID, FOOD_ID, PETS_ID
import crawler.wm as wm_mod


class Gates(StoreCase, unittest.TestCase):
    def setUp(self):
        self.setup_store()
        self.rows = snapshot_rows()
        self.write_candidate(self.rows)

    def tearDown(self):
        self.teardown_store()

    # ---- the happy path and the gates.json contract
    def test_all_deterministic_gates_pass_and_review_is_pending(self):
        wm = FakeWM(self.rows)
        self.assertEqual(self.qa.check(wm=wm), "review")
        g = self.gates()
        self.assertEqual(set(g) >= {"run_id", "gates", "passed_deterministic", "status", "config_hash", "checked", "transient", "thresholds"}, True)
        self.assertEqual(g["run_id"], RUN_ID); self.assertTrue(g["passed_deterministic"]); self.assertEqual(g["status"], "review")
        self.assertEqual(len(g["config_hash"]), 64); self.assertFalse(g["transient"])
        for name in self.qa.DETERMINISTIC:
            x = g["gates"][name]
            self.assertTrue(x["pass"], name); self.assertEqual(set(x), {"pass", "value", "threshold", "detail"})
        self.assertIsNone(g["gates"]["sample_review"]["pass"]); self.assertEqual(g["gates"]["sample_review"]["threshold"], 0.05)
        self.assertEqual(g["gates"]["live_match"]["value"], 1.0); self.assertEqual(g["gates"]["sentinels"]["value"], 0)
        self.assertEqual(g["gates"]["size_parse"]["value"], 1.0); self.assertEqual(g["gates"]["unit_outliers"]["value"], 0.0)
        self.assertEqual(g["gates"]["price_drift"]["detail"], "no previous snapshot")
        self.assertEqual(self.state()["status"], "built")
        report = (self.qa.CAND / "report.md").read_text()
        self.assertIn("Status: **review**", report); self.assertIn("PASS live_match", report); self.assertIn("PENDING sample_review", report)
        sample = [json.loads(l) for l in (self.qa.CAND / "review-sample.jsonl").read_text().splitlines()]
        self.assertEqual(len(sample), len(self.rows))
        self.assertEqual(sample[0]["category"], "Canned & Jarred Foods", "sample rows carry the category name")
        # 181 eligible rows -> 10 calls of at most 20 ids
        self.assertEqual(len(wm.requested), 10); self.assertTrue(all(len(c) <= 20 for c in wm.requested))

    def test_review_not_required_returns_ready(self):
        self.write_gates(sample_review={"required": False})
        self.assertEqual(self.qa.check(wm=FakeWM(self.rows)), "ready")
        g = self.gates()
        self.assertTrue(g["gates"]["sample_review"]["pass"]); self.assertIn("not required", g["gates"]["sample_review"]["detail"])
        self.assertTrue(self.qa.publish())

    def test_review_judges_only_rows_new_since_the_reviewed_snapshot(self):
        # the published snapshot passed its review: a candidate with the same rows plus 60 new ones reviews the 60
        prev = self.rows[:]
        self.write_published(prev, version="v-reviewed")
        man = self.store.read_json(self.qa.PUB / "manifest.json")
        man["gates"] = {"status": "ready", "sample_review": {"pass": True, "value": 0.01, "threshold": 0.05, "detail": "ok"}}
        self.store.write_json(self.qa.PUB / "manifest.json", man)
        new_rows = [row(9000 + i) for i in range(60)]
        self.write_candidate(self.rows + new_rows)
        self.assertEqual(self.qa.check(wm=FakeWM(self.rows + new_rows)), "review")
        sample = [json.loads(l) for l in (self.qa.CAND / "review-sample.jsonl").read_text().splitlines()]
        self.assertEqual(len(sample), 60); self.assertTrue(all(9000 <= s["id"] < 9060 for s in sample))
        pool = self.gates()["extras"]["review_pool"]
        self.assertEqual((pool["new"], pool["since"], pool["min_new_rows"]), (60, "v-reviewed", 50))
        # fewer than min_new_rows new rows: no review, the gate passes and says why
        self.write_candidate(self.rows + new_rows[:20])
        self.assertEqual(self.qa.check(wm=FakeWM(self.rows + new_rows[:20])), "ready")
        x = self.gates()["gates"]["sample_review"]
        self.assertTrue(x["pass"]); self.assertIsNone(x["value"]); self.assertIn("only 20 reviewable rows are new", x["detail"])
        self.assertIn("v-reviewed", x["detail"])
        # a deterministic hold still holds; the review is not what decides
        rows = [r for r in self.rows if r["id"] != 15544057] + new_rows[:20]
        self.write_candidate(rows)
        self.assertEqual(self.qa.check(wm=FakeWM(rows)), "hold")
        # the published snapshot was approved over a failed review, or published under the grace: everything is judged
        for gates in ({"status": "hold", "sample_review": {"pass": False, "value": 0.2, "threshold": 0.05, "detail": "junk"}},
                      {"status": "ready", "sample_review": {"pass": True, "value": None, "threshold": 0.05, "detail": "grace"},
                       "review_grace": {"since": "2026-09-01T00:00:00+00:00", "days": 22.0, "grace_days": 21, "kind": "credits"}},
                      None):
            man = self.store.read_json(self.qa.PUB / "manifest.json")
            man.pop("gates", None)
            if gates:
                man["gates"] = gates
            self.store.write_json(self.qa.PUB / "manifest.json", man)
            self.write_candidate(self.rows + new_rows[:20])
            self.assertEqual(self.qa.check(wm=FakeWM(self.rows + new_rows[:20])), "review", gates)
            sample = (self.qa.CAND / "review-sample.jsonl").read_text().splitlines()
            self.assertEqual(len(sample), len(self.rows) + 20)
            self.assertIsNone(self.gates()["extras"]["review_pool"]["since"])
        # new_rows_only false: everything is judged even after a passed review
        man = self.store.read_json(self.qa.PUB / "manifest.json")
        man["gates"] = {"status": "ready", "sample_review": {"pass": True, "value": 0.01, "threshold": 0.05, "detail": "ok"}}
        self.store.write_json(self.qa.PUB / "manifest.json", man)
        self.write_gates(sample_review={"new_rows_only": False})
        self.write_candidate(self.rows + new_rows[:20])
        self.assertEqual(self.qa.check(wm=FakeWM(self.rows + new_rows[:20])), "review")
        self.assertEqual(len((self.qa.CAND / "review-sample.jsonl").read_text().splitlines()), len(self.rows) + 20)
        self.assertEqual(self.qa.reviewed_snapshot({"version": "v", "gates": {"sample_review": {"pass": True}}}), "v")
        self.assertIsNone(self.qa.reviewed_snapshot({"version": "v"})); self.assertIsNone(self.qa.reviewed_snapshot({}))

    def test_check_removes_stale_artifacts_from_a_previous_run(self):
        self.verdict(run_id="older-run")
        (self.qa.CAND / "report.md").write_text("old")
        self.qa.check(wm=FakeWM(self.rows))
        self.assertFalse((self.qa.CAND / "review-verdict.json").exists())
        self.assertNotEqual((self.qa.CAND / "report.md").read_text(), "old")

    def test_config_hash_follows_the_config_files(self):
        h1 = self.qa.config_hash()
        self.write_gates(live_match_min=0.9)
        h2 = self.qa.config_hash()
        self.assertNotEqual(h1, h2); self.assertEqual(h2, self.qa.config_hash())
        self.sent.write_text(json.dumps({"sentinels": []}))
        self.assertNotEqual(h2, self.qa.config_hash())

    # ---- sentinels
    def test_missing_sentinel_holds(self):
        rows = [r for r in self.rows if r["id"] != 15544057]
        self.write_candidate(rows)
        self.assertEqual(self.qa.check(wm=FakeWM(rows)), "hold")
        g = self.gates()
        self.assertFalse(g["gates"]["sentinels"]["pass"]); self.assertEqual(g["gates"]["sentinels"]["value"], 1)
        self.assertIn("gv corn", g["gates"]["sentinels"]["detail"]); self.assertFalse(g["transient"])
        self.assertEqual(self.state()["status"], "needs_review")
        self.assertIn("MISSING: gv corn", (self.qa.CAND / "report.md").read_text())

    def test_sentinel_with_zero_price_does_not_count(self):
        rows = [dict(r, price=0) if r["id"] == 15544057 else r for r in self.rows]
        self.write_candidate(rows)
        self.qa.check(wm=FakeWM(rows))
        self.assertFalse(self.gates()["gates"]["sentinels"]["pass"])

    def test_null_threshold_is_measure_only(self):
        rows = [r for r in self.rows if r["id"] != 15544057]
        self.write_candidate(rows)
        self.write_gates(sentinel_misses_max=None)
        self.assertEqual(self.qa.check(wm=FakeWM(rows)), "review")
        x = self.gates()["gates"]["sentinels"]
        self.assertTrue(x["pass"]); self.assertEqual(x["value"], 1); self.assertIsNone(x["threshold"]); self.assertTrue(x["detail"].startswith("measure-only"))

    # ---- live match
    def test_live_mismatches_hold_and_are_reported(self):
        changed = {r["id"]: round(r["price"] * 1.5, 2) for r in self.rows[:20]}   # 20 of 181 eligible rows -> 89%
        self.assertEqual(self.qa.check(wm=FakeWM(self.rows, prices=changed)), "hold")
        g = self.gates(); x = g["gates"]["live_match"]
        self.assertFalse(x["pass"]); self.assertLess(x["value"], 0.97); self.assertAlmostEqual(x["value"], 161 / 181, places=3)
        self.assertIn("within 5%", x["detail"])
        live = g["extras"]["live"]
        self.assertEqual(live["checked"], 181); self.assertEqual(len(live["examples"]), 20)
        self.assertEqual(live["examples"][0]["live"], changed[live["examples"][0]["id"]])
        self.assertIn("Live price differences", (self.qa.CAND / "report.md").read_text())

    def test_items_walmart_no_longer_lists_are_not_wrong_prices(self):
        # 2026-10-12: a listing that disappeared is reported on its own, never counted against the match rate
        missing = [r["id"] for r in self.rows[:10]]
        self.assertEqual(self.qa.check(wm=FakeWM(self.rows, missing=missing)), "review")
        x = self.gates()["gates"]["live_match"]
        self.assertTrue(x["pass"]); self.assertEqual(x["value"], 1.0)
        self.assertIn("no longer listed: 10 of 181", x["detail"]); self.assertIn("not counted as wrong", x["detail"])
        live = self.gates()["extras"]["live"]
        self.assertEqual((live["found"], live["missing"], live["missing_rate"]), (171, 10, round(10 / 181, 4)))
        self.assertEqual(live["by_tier"]["consumable"]["found"] + live["by_tier"]["durable"]["found"], 171)
        # ... unless the owner sets live_missing_max
        self.write_gates(live_missing_max=0.02)
        self.assertEqual(self.qa.check(wm=FakeWM(self.rows, missing=missing)), "hold")
        x = self.gates()["gates"]["live_match"]
        self.assertFalse(x["pass"]); self.assertIn("live_missing_max", x["detail"])

    def test_another_sellers_offer_is_not_walmarts_price(self):
        # 2026-12-22: the crawl keeps Walmart's own offers; a plain lookup answers with whoever holds the buy box. On the
        # snapshot held on 2026-10-22, 39 of the 51 "wrong" prices were a marketplace seller's offer for a row whose
        # Walmart price had not changed. Such a row is neither right nor wrong: reported on its own, like a gone listing.
        sellers = [r["id"] for r in self.rows[:10]]
        wrong = {i: 99.0 for i in sellers}                                # the marketplace price is nothing like Walmart's
        self.assertEqual(self.qa.check(wm=FakeWM(self.rows, prices=wrong, other_seller=sellers)), "review")
        x = self.gates()["gates"]["live_match"]
        self.assertTrue(x["pass"]); self.assertEqual(x["value"], 1.0)
        self.assertIn("171/171 within", x["detail"]); self.assertIn("another seller's offer: 10 (5.5%, not counted)", x["detail"])
        live = self.gates()["extras"]["live"]
        self.assertEqual((live["found"], live["other_seller"], live["other_seller_rate"], live["missing"]), (171, 10, round(10 / 181, 4), 0))
        self.assertEqual(sum(v == "other_seller" for v in live["by_row"].values()), 10)
        self.assertEqual(live["by_tier"]["consumable"]["found"] + live["by_tier"]["durable"]["found"], 171)
        self.assertFalse(any(e["id"] in sellers for e in live["examples"]), "not listed among the price differences")
        # the same wrong prices from Walmart itself still hold the snapshot
        self.assertEqual(self.qa.check(wm=FakeWM(self.rows, prices=wrong)), "hold")
        # what counts as another seller: the marketplace flag, or a seller named that is not Walmart.com
        o = self.qa.other_seller
        self.assertTrue(o({"marketplace": True})); self.assertTrue(o({"marketplace": False, "sellerInfo": "Pharmapacks"}))
        self.assertFalse(o({"marketplace": False, "sellerInfo": "Walmart.com"})); self.assertFalse(o({"salePrice": 1.0}))
        self.assertFalse(o({"marketplace": "true"}), "only a real true counts")

    def test_small_differences_count_as_matches_within_the_tolerance(self):
        changed = {r["id"]: round(r["price"] + 0.02, 2) for r in self.rows[:3]}
        self.assertEqual(self.qa.check(wm=FakeWM(self.rows, prices=changed)), "review")
        live = self.gates()["extras"]["live"]
        self.assertEqual((live["exact"], live["within_5pct"], live["close"], live["tolerance"]), (178, 181, 181, 0.05))
        x = self.gates()["gates"]["live_match"]
        self.assertEqual(x["value"], 1.0); self.assertIn("within 5%", x["detail"]); self.assertIn("exact 178", x["detail"])
        self.write_gates(live_match_tolerance=0)                           # exact only
        self.qa.check(wm=FakeWM(self.rows, prices=changed))
        x = self.gates()["gates"]["live_match"]
        self.assertAlmostEqual(x["value"], 178 / 181, places=4); self.assertIn("within 0%", x["detail"])
        self.assertEqual(self.gates()["extras"]["live"]["close"], 178)

    def test_consumable_and_durable_rates_are_reported_separately(self):
        rows = self.rows + [row(7000 + i, dept="Toys", cat="21", path="Home Page/Toys/Dolls", size=None, base_qty=None,
                                unit_price=None, price=9.0) for i in range(20)]
        self.write_candidate(rows)
        changed = {7000 + i: 20.0 for i in range(10)}                        # half the durable rows moved a lot
        self.qa.check(wm=FakeWM(rows, prices=changed))
        live = self.gates()["extras"]["live"]
        self.assertEqual(live["by_tier"]["durable"], {"found": 20, "exact": 10, "close": 10, "missing": 0, "close_rate": 0.5})
        self.assertEqual(live["by_tier"]["consumable"]["close_rate"], 1.0)
        self.assertIn("durable 50.0% of 20", self.gates()["gates"]["live_match"]["detail"])

    def test_live_check_not_run_without_credentials_holds(self):
        self.assertEqual(self.qa.check(), "hold")
        x = self.gates()["gates"]["live_match"]
        self.assertFalse(x["pass"]); self.assertIsNone(x["value"]); self.assertIn("WM_CONSUMER_ID", x["detail"])
        self.assertFalse(self.gates()["transient"], "a missing secret is not transient")
        self.write_gates(live_match_min=None)
        self.assertEqual(self.qa.check(), "review")
        self.assertTrue(self.gates()["gates"]["live_match"]["pass"])

    def test_live_check_builds_a_client_when_credentials_exist(self):
        fake = FakeWM(self.rows)
        with mock.patch.dict("os.environ", {"WM_CONSUMER_ID": "cid", "WM_PRIVATE_KEY": "key"}), \
             mock.patch("crawler.wm.Walmart", return_value=fake) as ctor:
            self.assertEqual(self.qa.check(), "review")
        ctor.assert_called_once(); self.assertEqual(fake.calls, 10)

    def test_live_check_unavailable_is_a_transient_hold(self):
        self.assertEqual(self.qa.check(wm=FakeWM(self.rows, fail_after=0)), "hold")
        g = self.gates(); x = g["gates"]["live_match"]
        self.assertFalse(x["pass"]); self.assertIsNone(x["value"]); self.assertIn("unavailable", x["detail"]); self.assertIn("Throttled", x["detail"])
        self.assertTrue(g["transient"]); self.assertIn("transient hold", (self.qa.CAND / "report.md").read_text())
        self.assertEqual(self.qa.check(wm=FakeWM(self.rows, fail_after=0, exc=requests.ConnectionError("reset"))), "hold")
        self.assertIn("ConnectionError", self.gates()["gates"]["live_match"]["detail"])

    def test_live_check_uses_a_partial_result_when_most_rows_were_checked(self):
        self.assertEqual(self.qa.check(wm=FakeWM(self.rows, fail_after=7)), "review")   # 140 of 181 rows checked
        x = self.gates()["gates"]["live_match"]
        self.assertTrue(x["pass"]); self.assertEqual(x["value"], 1.0); self.assertIn("stopped early", x["detail"]); self.assertIn("140/", x["detail"].replace("140/140", "140/"))
        self.assertFalse(self.gates()["transient"])

    def test_transient_flag_needs_every_other_gate_to_pass(self):
        rows = [r for r in self.rows if r["id"] != 15544057]
        self.write_candidate(rows)
        self.qa.check(wm=FakeWM(rows, fail_after=0))
        self.assertFalse(self.gates()["transient"])

    def test_placeholders_and_withheld_prices_stay_out_of_checks_and_rates(self):
        rows = self.rows + [row(6000, flags=["placeholder"], size=None, base_qty=None),
                            row(6001, flags=["price_withheld"], price_withheld=True, price=9000.0)]
        live = {r["id"] for r in self.qa.live_sample_rows(rows, 1000, "seed")}
        self.assertTrue(live.isdisjoint({6000, 6001}))
        g_with = self.qa.gate_size_parse(rows, 0.5)
        g_without = self.qa.gate_size_parse(self.rows, 0.5)
        self.assertEqual(g_with["value"], g_without["value"], "an unsized placeholder does not lower the size-parse rate")

    def test_live_sample_selection(self):
        rows = self.rows + [row(5000, flags=["promo_price"]), row(5001, flags=["carried_over"]), row(5002, upc=None),
                            row(5003, stock="Out of stock"), row(5004, primary=False)]
        ids = {r["id"] for r in self.qa.live_sample_rows(rows, 1000, "seed")}
        self.assertEqual(len(ids), 181); self.assertTrue(ids.isdisjoint({5000, 5001, 5002, 5003, 5004}))
        with_carried = {r["id"] for r in self.qa.live_sample_rows(rows, 1000, "seed", include_carried=True)}
        self.assertEqual(with_carried, ids | {5001}, "the audit keeps carried-over rows; promo/out-of-stock/no-UPC stay out")
        a = [r["id"] for r in self.qa.live_sample_rows(rows, 50, RUN_ID)]
        b = [r["id"] for r in self.qa.live_sample_rows(rows, 50, RUN_ID)]
        c = [r["id"] for r in self.qa.live_sample_rows(rows, 50, "other")]
        self.assertEqual(a, b); self.assertEqual(len(a), 50); self.assertNotEqual(a, c)
        self.write_gates(live_sample=40)
        wm = FakeWM(self.rows)
        self.qa.check(wm=wm)
        self.assertEqual(sum(len(c) for c in wm.requested), 40)

    # ---- size parse
    def test_size_parse_below_threshold_holds(self):
        rows = [dict(r, size=None, unit=None, base_qty=None, base_unit=None, unit_price=None, flags=["no_size"]) if i < 13 else r
                for i, r in enumerate(self.rows)]       # 13 of 121 Food rows unparsed -> 89%
        self.write_candidate(rows)
        self.assertEqual(self.qa.check(wm=FakeWM(rows)), "hold")
        x = self.gates()["gates"]["size_parse"]
        self.assertFalse(x["pass"]); self.assertAlmostEqual(x["value"], 108 / 121, places=3); self.assertIn("108/121", x["detail"])
        self.write_gates(size_parse_min=None)
        self.assertEqual(self.qa.check(wm=FakeWM(rows)), "review")

    def test_review_errors_name_the_fix_and_stay_transient(self):
        for kind, words in (("auth", "replace the repository secret"), ("credits", "add credits"), ("permission", "workspace")):
            gate, transient = self.qa.evaluate_review({"status": "error", "error_kind": kind, "reason": "HTTP 4xx", "run_id": RUN_ID},
                                                      RUN_ID, {"required": True, "max_junk_rate": 0.05})
            self.assertFalse(gate["pass"]); self.assertTrue(transient, "retried every few hours, so a fix clears it by itself")
            self.assertIn(words, gate["detail"])

    def test_size_parse_counts_rows_sized_by_their_basis(self):
        # sold by the pound or sold each: the basis is the size, so these are not parse failures
        rows = [dict(r, size=None, unit=None, base_qty=None, base_unit=None, unit_price=None,
                     basis="lb" if i < 5 else r.get("basis"), flags=(["sold_each", "no_size"] if 5 <= i < 13 else ["no_size"]))
                if i < 15 else r for i, r in enumerate(self.rows)]
        self.write_candidate(rows)
        self.qa.check(wm=FakeWM(rows))
        x = self.gates()["gates"]["size_parse"]
        self.assertAlmostEqual(x["value"], 119 / 121, places=3)
        self.assertIn("5 sold by the pound, 8 sold each", x["detail"])

    def test_size_parse_ignores_other_departments(self):
        rows = [dict(r, base_qty=None, unit_price=None) if r["dept"] == "Pets" else r for r in self.rows]
        self.write_candidate(rows)
        self.qa.check(wm=FakeWM(rows))
        self.assertEqual(self.gates()["gates"]["size_parse"]["value"], 1.0)

    # ---- unit outliers
    def test_unit_outliers_hold(self):
        rows = [dict(r, unit_price=r["unit_price"] * 50) if i < 2 else r for i, r in enumerate(self.rows)]
        self.write_candidate(rows)
        self.assertEqual(self.qa.check(wm=FakeWM(rows)), "hold")
        g = self.gates(); x = g["gates"]["unit_outliers"]
        self.assertFalse(x["pass"]); self.assertAlmostEqual(x["value"], 2 / 181, places=4)
        self.assertEqual({o["id"] for o in g["extras"]["unit_outliers"]}, {1000, 1001})
        self.assertIn("Unit-price outliers", (self.qa.CAND / "report.md").read_text())
        self.write_gates(unit_outliers_max=None)
        self.assertEqual(self.qa.check(wm=FakeWM(rows)), "review")

    def test_unit_outliers_need_a_group_of_50(self):
        rows = [dict(r, unit_price=r["unit_price"] * 50) if r["id"] == 2000 else r for r in self.rows]   # Pets group has 60 rows
        share, total, out = self.qa.unit_outlier_stats(rows, 50)
        self.assertEqual([o["id"] for o in out], [2000]); self.assertEqual(total, 181)
        share, total, out = self.qa.unit_outlier_stats(rows, 61)
        self.assertEqual(out, [])
        self.assertEqual(self.qa.unit_outlier_stats([], 50), (0.0, 0, []))

    # ---- 2026-12-22: three kinds of listing error the build corrects and counts
    def oddity_stats(self):
        stats = make_stats(self.rows)
        stats["line_outliers"] = {"judged": 150, "rows": 3, "withheld": 1, "left": {"current": 1, "several_units": 0, "unconfirmed": 1}, "examples": [
            {"id": 663086260, "name": "Great Value Fruit Cocktail, 30 oz", "dept": "Food", "price": 21.55, "pack": 1, "line": 2.78, "action": "withheld"}]}
        stats["aisle_units"] = {"rows": 1, "flagged": 2, "size_field_rows": 40, "examples": []}
        stats["carried_rejudged"] = {"carried": 100, "changed": 5, "reasons": {"consumable_over_cap": 4, "placeholder": 1}}
        return stats

    def test_oddity_gates_measure_and_hold_only_once_a_threshold_is_set(self):
        self.write_candidate(self.rows, stats=self.oddity_stats())
        self.assertEqual(self.qa.check(wm=FakeWM(self.rows)), "review", "data/gates.json ships all three as null")
        g = self.gates()
        self.assertEqual({n: (g["gates"][n]["pass"], g["gates"][n]["value"], g["gates"][n]["threshold"]) for n in ("line_outliers", "aisle_units", "carried_rejudged")},
                         {"line_outliers": (True, 0.02, None), "aisle_units": (True, 0.05, None), "carried_rejudged": (True, 0.05, None)})
        for n in ("line_outliers", "aisle_units", "carried_rejudged"):
            self.assertIn(n, self.qa.DETERMINISTIC); self.assertTrue(g["gates"][n]["detail"].startswith("measure-only: "), n)
        self.assertIn("3 of 150 judged rows far above the other listings of their line: 1 withheld (not sold today, one unit, far above single units of the same "
                      "product); left as they are: 1 sold today, 0 multipacks or named as several units, 1 not far above three single units of the same product",
                      g["gates"]["line_outliers"]["detail"])
        self.assertIn("consumable_over_cap 4, placeholder 1", g["gates"]["carried_rejudged"]["detail"])
        self.assertIn("2 of 40 size-field sizes in fl oz in aisles sold by weight, relabelled oz (1 by this build)", g["gates"]["aisle_units"]["detail"])
        report = (self.qa.CAND / "report.md").read_text()
        self.assertIn("PASS line_outliers", report); self.assertIn("Far above the other listings of their own line", report)
        self.assertIn("663086260 Great Value Fruit Cocktail, 30 oz: $21.55 as pack 1 vs $2.78 on its line -> withheld", report)
        real = json.loads((self.qa.DATA / "gates.json").read_text())
        self.assertEqual([real[k] for k in ("line_outliers_max", "aisle_units_max", "carried_rejudged_max")], [None, None, None],
                         "a threshold that can hold a snapshot is the owner's decision")
        # each holds on its own once the owner sets a value, and passes at or under it
        for name, low, ok in (("line_outliers", 0.01, 0.02), ("aisle_units", 0.04, 0.05), ("carried_rejudged", 0.049, 0.05)):
            self.write_gates(**{name + "_max": low})
            self.assertEqual(self.qa.check(wm=FakeWM(self.rows)), "hold", name)
            x = self.gates()["gates"][name]
            self.assertEqual((x["pass"], x["threshold"]), (False, low)); self.assertFalse(x["detail"].startswith("measure-only"))
            self.write_gates(**{name + "_max": ok})
            self.assertEqual(self.qa.check(wm=FakeWM(self.rows)), "review", name)

    def test_oddity_gates_read_a_record_that_lacks_a_number(self):
        # a stats.json written by another version of the build (the record of 2026-12-22 had other keys): measured from
        # what is there, "?" where a number is missing, never an exception in the check
        stats = self.oddity_stats()
        stats["line_outliers"] = {"judged": 150, "rows": 3, "pack_resolved": 1, "suspect": 0, "current_left": 1, "examples": [{"id": 1}, "not a row"]}
        stats["aisle_units"] = {"flagged": 2, "size_field_rows": 40}
        stats["carried_rejudged"] = {"carried": 100, "changed": 5}
        self.write_candidate(self.rows, stats=stats)
        self.assertEqual(self.qa.check(wm=FakeWM(self.rows)), "review")
        g = self.gates()["gates"]
        self.assertEqual([g[n]["value"] for n in ("line_outliers", "aisle_units", "carried_rejudged")], [0.02, 0.05, 0.05])
        self.assertIn("? withheld", g["line_outliers"]["detail"]); self.assertIn("? sold today", g["line_outliers"]["detail"])
        self.assertIn("(? by this build)", g["aisle_units"]["detail"]); self.assertIn("rules: none", g["carried_rejudged"]["detail"])
        for broken in ("a string", {"judged": "many", "rows": 3}, {"judged": 150}, {"judged": 0, "rows": 0}, []):
            stats["line_outliers"] = broken
            self.write_candidate(self.rows, stats=stats)
            self.assertEqual(self.qa.check(wm=FakeWM(self.rows)), "review", broken)
            self.assertIn("not measured", self.gates()["gates"]["line_outliers"]["detail"])

    def test_oddity_gates_without_a_record_pass_and_say_so(self):
        # a candidate built before the rules, or a build with nothing to judge: never a hold, even with a threshold
        self.write_gates(line_outliers_max=0.0, aisle_units_max=0.0, carried_rejudged_max=0.0)
        self.assertEqual(self.qa.check(wm=FakeWM(self.rows)), "review")
        g = self.gates()["gates"]
        for n in ("line_outliers", "aisle_units", "carried_rejudged"):
            self.assertEqual((g[n]["pass"], g[n]["value"], g[n]["threshold"]), (True, None, 0.0)); self.assertIn("not measured", g[n]["detail"])
        self.assertNotIn("Far above their own line", (self.qa.CAND / "report.md").read_text())

    # ---- departments complete
    def test_department_with_nothing_kept_holds(self):
        rows = [r for r in self.rows if r["dept"] != "Pets"]
        self.write_candidate(rows)
        self.assertEqual(self.qa.check(wm=FakeWM(rows)), "hold")
        x = self.gates()["gates"]["departments_complete"]
        self.assertFalse(x["pass"]); self.assertEqual(x["value"], 1); self.assertIn("Pets: 0 items kept", x["detail"])

    def test_unfinished_department_holds(self):
        st = make_state(); st["departments"][1]["status"] = "crawling"
        self.write_candidate(self.rows, state=st)
        self.assertEqual(self.qa.check(wm=FakeWM(self.rows)), "hold")
        self.assertIn("Pets: status crawling", self.gates()["gates"]["departments_complete"]["detail"])

    def test_department_dropped_from_scope_is_ignored(self):
        st = make_state(); st["departments"].append({"id": "999", "name": "Gone", "status": "pending", "pages": 0, "items": 0})
        self.write_candidate(self.rows, state=st)
        self.assertEqual(self.qa.check(wm=FakeWM(self.rows)), "review")
        self.assertIn("2 departments checked", self.gates()["gates"]["departments_complete"]["detail"])

    def test_sizing_comparison(self):
        self.store.write_json(self.qa.SIZING, {FOOD_ID: {"name": "Food", "total_pages": 20}, PETS_ID: {"name": "Pets", "total_pages": 4}})
        self.assertEqual(self.qa.check(wm=FakeWM(self.rows)), "hold")       # Food crawled 10 pages of 20 sized
        x = self.gates()["gates"]["departments_complete"]
        self.assertFalse(x["pass"]); self.assertIn("Food: 10 pages vs 20 sized (-50%)", x["detail"]); self.assertIn("sizing used", x["detail"])
        self.store.write_json(self.qa.SIZING, {FOOD_ID: {"total_pages": 12}, PETS_ID: {"total_pages": 4}})
        self.assertEqual(self.qa.check(wm=FakeWM(self.rows)), "review")     # -17% is inside ±30%
        self.store.write_json(self.qa.SIZING, {FOOD_ID: {"total_pages": 20}})
        self.write_gates(dept_size_tolerance=None)
        self.assertEqual(self.qa.check(wm=FakeWM(self.rows)), "review", "null tolerance skips the page comparison")
        rows = [r for r in self.rows if r["dept"] != "Pets"]
        self.write_candidate(rows)
        self.assertEqual(self.qa.check(wm=FakeWM(rows)), "hold", "but an empty department still fails")

    # ---- against the published snapshot
    def test_gates_against_previous_snapshot(self):
        prev = snapshot_rows(n_food=200, n_pets=60)
        self.write_published(prev)
        # same rows -> all three pass
        self.write_candidate(prev)
        self.assertEqual(self.qa.check(wm=FakeWM(prev)), "review")
        g = self.gates()
        self.assertEqual(g["gates"]["item_count"]["value"], 1.0); self.assertEqual(g["gates"]["price_drift"]["value"], 0.0)
        self.assertEqual(g["gates"]["category_counts"]["value"], 0.0)
        # 20% fewer items -> item_count holds (0.8 < 0.9); Food category 201 -> 161 is -20% exactly: within tolerance
        fewer = [r for r in prev if not (1040 <= r["id"] < 1080) and not (2040 <= r["id"] < 2060)]
        self.write_candidate(fewer)
        self.assertEqual(self.qa.check(wm=FakeWM(fewer)), "hold")
        g = self.gates()
        self.assertFalse(g["gates"]["item_count"]["pass"]); self.assertAlmostEqual(g["gates"]["item_count"]["value"], 201 / 261, places=3)
        self.assertTrue(g["gates"]["category_counts"]["pass"])
        # drift: 10 of 261 prices doubled (3.8% > 2%)
        drifted = [dict(r, price=r["price"] * 2) if 1000 <= r["id"] < 1010 else r for r in prev]
        self.write_candidate(drifted)
        self.assertEqual(self.qa.check(wm=FakeWM(drifted)), "hold")
        g = self.gates()
        self.assertFalse(g["gates"]["price_drift"]["pass"]); self.assertAlmostEqual(g["gates"]["price_drift"]["value"], 10 / 261, places=4)
        self.assertEqual(len(g["extras"]["drift"]), 10)
        self.assertIn("Price changes > 50%", (self.qa.CAND / "report.md").read_text())
        # category: Food (201 published rows) down to 160 (-20.4%) while the item count (560 of 601) still passes
        big = snapshot_rows(n_food=200, n_pets=400)
        self.write_published(big)
        cats = [r for r in big if not (1000 <= r["id"] < 1041)]
        self.write_candidate(cats)
        self.assertEqual(self.qa.check(wm=FakeWM(cats)), "hold")
        g = self.gates()
        self.assertFalse(g["gates"]["category_counts"]["pass"]); self.assertTrue(g["gates"]["item_count"]["pass"])
        self.assertAlmostEqual(g["gates"]["category_counts"]["value"], 41 / 201, places=4)
        u = g["extras"]["unstable"][0]
        self.assertEqual({k: u[k] for k in ("cat", "old", "new", "added", "gone", "moved")}, {"cat": "6", "old": 201, "new": 160, "added": 0, "gone": 41, "moved": {}},
                         "rows that left the candidate, none re-classified")
        self.assertIn("Category count changes", (self.qa.CAND / "report.md").read_text())
        self.assertIn("published rows gone 41", (self.qa.CAND / "report.md").read_text())
        # the same drop by re-classification (50 Food rows now Pets): the report says where they went, and from which paths
        moved = [dict(r, cat="19") if 1000 <= r["id"] < 1050 else r for r in big]
        self.write_candidate(moved)
        self.assertEqual(self.qa.check(wm=FakeWM(moved)), "hold")
        u = self.gates()["extras"]["unstable"][0]
        self.assertEqual((u["cat"], u["old"], u["new"], u["moved"], u["gone"]), ("6", 201, 151, {"6->19": 50}, 0))
        self.assertEqual(u["paths"]["6->19"], ["Pantry 50"])   # the path segments after "Home Page/<department>"
        self.assertIn("re-classified: 6->19 50", (self.qa.CAND / "report.md").read_text())
        self.write_gates(category_count_tolerance=None, price_drift_max=None, item_count_min_ratio=None)
        self.assertEqual(self.qa.check(wm=FakeWM(cats)), "review")

    def test_category_gate_ignores_small_categories(self):
        prev = snapshot_rows(n_food=120, n_pets=60)      # every category under 200 rows
        self.write_published(prev)
        cand = [r for r in prev if r["dept"] != "Pets"] + [row(2000, cat="19", dept="Pets")]
        self.write_candidate(cand)
        self.qa.check(wm=FakeWM(cand))
        self.assertTrue(self.gates()["gates"]["category_counts"]["pass"])


class Finalize(StoreCase, unittest.TestCase):
    def setUp(self):
        self.setup_store()
        self.rows = snapshot_rows()
        self.write_candidate(self.rows)
        self.assertEqual(self.qa.check(wm=FakeWM(self.rows)), "review")

    def tearDown(self):
        self.teardown_store()

    def test_pass_verdict_makes_the_candidate_ready(self):
        self.verdict(junk_rate=0.02, junk_examples=[{"id": 1, "why": "x"}], notes="two odd rows")
        self.assertEqual(self.qa.finalize(), "ready")
        g = self.gates(); x = g["gates"]["sample_review"]
        self.assertEqual(g["status"], "ready"); self.assertTrue(x["pass"]); self.assertEqual(x["value"], 0.02)
        self.assertIn("1 examples", x["detail"]); self.assertIn("two odd rows", x["detail"]); self.assertIn("finalized", g)
        self.assertEqual(self.state()["status"], "built"); self.assertFalse(g["transient"])
        self.assertIn("Status: **ready**", (self.qa.CAND / "report.md").read_text())

    def test_fail_verdicts_hold(self):
        self.verdict(status="fail", systematic_junk=True, junk_rate=0.01)
        self.assertEqual(self.qa.finalize(), "hold")
        self.assertIn("systematic junk: yes", self.gates()["gates"]["sample_review"]["detail"])
        self.assertEqual(self.state()["status"], "needs_review"); self.assertFalse(self.gates()["transient"])
        self.verdict(status="pass", junk_rate=0.08)              # an old verdict without counts: its stated rate stands
        self.assertEqual(self.qa.finalize(), "hold")
        # a counted verdict is judged on evidence: 16 of 300 is not above 5% with 95% confidence, 39 of 600 is
        self.verdict(status="fail", junk_rate=0.053, sample_rows=300, junk_count=16, junk_examples=[{"id": i, "why": "x"} for i in range(16)])
        self.assertEqual(self.qa.finalize(), "ready", "the review's own status is recomputed from the counts")
        self.assertIn("junk 16/300 (5.3%), 95% lower bound", self.gates()["gates"]["sample_review"]["detail"])
        self.verdict(status="pass", junk_rate=0.065, sample_rows=600, junk_count=39)
        self.assertEqual(self.qa.finalize(), "hold")
        self.assertIn("hard cap 10%", self.gates()["gates"]["sample_review"]["detail"])
        self.verdict(status="pass", junk_rate=0.10, sample_rows=20, junk_count=2)
        self.assertEqual(self.qa.finalize(), "hold"); self.assertIn("reaches the 10% hard cap", self.gates()["gates"]["sample_review"]["detail"])
        self.write_gates(sample_review={"max_junk_rate": None})
        self.qa.check(wm=FakeWM(self.rows)); self.verdict(status="pass", junk_rate=0.5)
        self.assertEqual(self.qa.finalize(), "ready", "null max_junk_rate: only systematic junk holds")

    def test_missing_or_stale_verdict_holds(self):
        self.assertEqual(self.qa.finalize(), "hold")
        self.assertIn("no review verdict", self.gates()["gates"]["sample_review"]["detail"])
        self.verdict(run_id="some-other-run")
        self.assertEqual(self.qa.finalize(), "hold")
        self.assertIn("no review verdict", self.gates()["gates"]["sample_review"]["detail"])

    def test_skipped_names_the_missing_secret(self):
        self.verdict(status="skipped", reason="ANTHROPIC_API_KEY missing")
        self.assertEqual(self.qa.finalize(), "hold")
        self.assertIn("ANTHROPIC_API_KEY", self.gates()["gates"]["sample_review"]["detail"])
        self.assertTrue(self.gates()["transient"], "rechecked every few hours, so an added key is picked up by itself")
        self.write_gates(sample_review={"required": False})
        self.qa.check(wm=FakeWM(self.rows)); self.verdict(status="skipped", reason="ANTHROPIC_API_KEY missing")
        self.assertEqual(self.qa.finalize(), "ready")

    def test_error_is_a_transient_hold(self):
        self.verdict(status="error", reason="HTTP 529: overloaded")
        self.assertEqual(self.qa.finalize(), "hold")
        g = self.gates()
        self.assertTrue(g["transient"]); self.assertIn("overloaded", g["gates"]["sample_review"]["detail"])
        self.write_gates(sample_review={"required": False})
        self.qa.check(wm=FakeWM(self.rows)); self.verdict(status="error", reason="HTTP 529")
        self.assertEqual(self.qa.finalize(), "ready")

    def test_a_review_unavailable_past_the_grace_publishes_on_the_deterministic_gates(self):
        self.verdict(status="error", error_kind="credits", reason="HTTP 402: add credits")
        self.assertEqual(self.qa.finalize(), "hold")
        g = self.gates(); self.assertTrue(g["transient"]); self.assertNotIn("review_grace", g)
        outage = self.store.read_json(self.qa.OUTAGE)
        self.assertEqual(outage["kind"], "credits"); self.assertEqual(outage["since"], outage["last"])
        since = outage["since"]
        # a later attempt keeps the first date; 1 day in it still holds, 2 days in it publishes without the review
        # (2 days since 2026-12-22: eight tries six hours apart; it was 21)
        self.verdict(status="error", error_kind="auth", reason="HTTP 401")
        self.assertEqual(self.qa.finalize(), "hold")
        self.assertEqual(self.store.read_json(self.qa.OUTAGE)["since"], since)
        self.assertEqual(self.store.read_json(self.qa.OUTAGE)["kind"], "auth")
        day = __import__("datetime").timedelta(days=1)
        t0 = __import__("datetime").datetime.fromisoformat(since)
        self.store.write_json(self.qa.OUTAGE, dict(outage, since=(t0 - 20 * day).isoformat(timespec="seconds")))
        self.assertEqual(self.qa.finalize(), "hold")
        self.store.write_json(self.qa.OUTAGE, dict(outage, since=(t0 - 21 * day).isoformat(timespec="seconds")))
        self.assertEqual(self.qa.finalize(), "ready")
        g = self.gates(); x = g["gates"]["sample_review"]
        self.assertTrue(x["pass"]); self.assertIsNone(x["value"]); self.assertIn("review unavailable since", x["detail"])
        self.assertIn("HTTP 401", x["detail"]); self.assertFalse(g["transient"])
        self.assertEqual((g["review_grace"]["grace_days"], g["review_grace"]["kind"]), (21, "auth"))
        self.assertGreaterEqual(g["review_grace"]["days"], 21)
        self.assertEqual(self.qa.DEFAULTS["sample_review"]["unavailable_grace_days"], 21)
        self.assertEqual(self.qa.gates_config()["sample_review"]["unavailable_grace_days"], 21, "data/gates.json says the same")
        self.assertEqual(self.state()["status"], "built")
        # a missing key counts as unavailable too; a verdict ends the outage and the grace
        self.verdict(status="skipped", reason="ANTHROPIC_API_KEY missing")
        self.assertEqual(self.qa.finalize(), "ready"); self.assertEqual(self.gates()["review_grace"]["kind"], "skipped")
        self.verdict(status="fail", systematic_junk=True)
        self.assertEqual(self.qa.finalize(), "hold"); self.assertFalse(self.qa.OUTAGE.exists()); self.assertNotIn("review_grace", self.gates())
        self.verdict(status="pass")
        self.assertEqual(self.qa.finalize(), "ready"); self.assertFalse(self.qa.OUTAGE.exists()); self.assertNotIn("review_grace", self.gates())
        # grace null: the hold stands however long the review is unavailable
        self.write_gates(sample_review={"unavailable_grace_days": None})
        self.qa.check(wm=FakeWM(self.rows)); self.verdict(status="error", error_kind="credits", reason="HTTP 402")
        self.assertEqual(self.qa.finalize(), "hold")
        self.store.write_json(self.qa.OUTAGE, dict(self.store.read_json(self.qa.OUTAGE), since=(t0 - 400 * day).isoformat(timespec="seconds")))
        self.assertEqual(self.qa.finalize(), "hold"); self.assertNotIn("review_grace", self.gates())

    def test_the_grace_never_overrides_a_deterministic_hold(self):
        rows = [r for r in self.rows if r["id"] != 15544057]          # a sentinel missing: deterministic hold
        self.write_candidate(rows)
        self.assertEqual(self.qa.check(wm=FakeWM(rows)), "hold")
        self.verdict(status="error", error_kind="credits", reason="HTTP 402")
        self.assertEqual(self.qa.finalize(), "hold")
        outage = self.store.read_json(self.qa.OUTAGE)
        day = __import__("datetime").timedelta(days=1)
        t0 = __import__("datetime").datetime.fromisoformat(outage["since"])
        self.store.write_json(self.qa.OUTAGE, dict(outage, since=(t0 - 60 * day).isoformat(timespec="seconds")))
        self.assertEqual(self.qa.finalize(), "hold"); self.assertNotIn("review_grace", self.gates())
        self.assertFalse(self.gates()["gates"]["sample_review"]["pass"])

    def test_finalize_after_a_deterministic_hold_stays_held(self):
        rows = [r for r in self.rows if r["id"] != 15544057]
        self.write_candidate(rows)
        self.assertEqual(self.qa.check(wm=FakeWM(rows)), "hold")
        self.verdict()
        self.assertEqual(self.qa.finalize(), "hold")
        g = self.gates()
        self.assertTrue(g["gates"]["sample_review"]["pass"]); self.assertFalse(g["gates"]["sentinels"]["pass"]); self.assertFalse(g["transient"])


class Publish(StoreCase, unittest.TestCase):
    def setUp(self):
        self.setup_store()
        self.rows = snapshot_rows()
        self.write_candidate(self.rows)

    def tearDown(self):
        self.teardown_store()

    def test_publish_requires_ready_and_records_history(self):
        with self.assertRaises(SystemExit):
            self.qa.publish()
        self.assertEqual(self.qa.check(wm=FakeWM(self.rows)), "review")
        self.assertFalse(self.qa.publish()); self.assertFalse(self.qa.PUB.exists())
        self.verdict(); self.assertEqual(self.qa.finalize(), "ready")
        with mock.patch.object(self.qa.history, "record", wraps=self.qa.history.record) as rec:
            self.assertTrue(self.qa.publish())
        rec.assert_called_once()
        args, kwargs = rec.call_args
        self.assertIsNone(args[0], "no previous rows at the first publish"); self.assertEqual(args[2], RUN_ID)
        self.assertEqual(kwargs["prev_run_id"], None)
        man = self.store.read_json(self.qa.PUB / "manifest.json")
        self.assertEqual(man["version"], RUN_ID); self.assertEqual(man["items"], len(self.rows)); self.assertTrue(man["gates_passed"])
        self.assertFalse(man["approved_manually"]); self.assertEqual(man["file"], "items.jsonl.gz")
        self.assertEqual(man["gates"]["status"], "ready"); self.assertEqual(man["gates"]["failed"], []); self.assertEqual(len(man["gates"]["config_hash"]), 64)
        self.assertEqual(man["history"]["kind"], "baseline"); self.assertEqual(man["history"]["rows"], len(self.rows))
        self.assertTrue((self.store.ROOT / "history" / man["history"]["file"]).exists())
        self.assertTrue((self.qa.PUB / "items.jsonl.gz").exists()); self.assertTrue((self.qa.PUB / "gates.json").exists())
        self.assertEqual(self.state()["status"], "published")

    def test_second_publish_records_changes_and_passes_the_previous_version(self):
        self.qa.check(wm=FakeWM(self.rows)); self.verdict(); self.qa.finalize(); self.assertTrue(self.qa.publish())
        rows2 = [dict(r, price=9.99) if r["id"] == 1000 else r for r in self.rows]
        self.write_candidate(rows2, state=make_state(run_id="run-2"), stats=make_stats(rows2, run_id="run-2"))
        self.qa.check(wm=FakeWM(rows2)); self.verdict(run_id="run-2"); self.qa.finalize()
        with mock.patch.object(self.qa.history, "record", wraps=self.qa.history.record) as rec:
            self.assertTrue(self.qa.publish())
        self.assertEqual(rec.call_args.kwargs["prev_run_id"], RUN_ID)
        man = self.store.read_json(self.qa.PUB / "manifest.json")
        self.assertEqual(man["version"], "run-2"); self.assertEqual(man["history"]["kind"], "changes"); self.assertEqual(man["history"]["rows"], 1)

    def test_full_published_survives_core_publishes(self):
        full = "20261001-060000-full"
        self.write_candidate(self.rows, state=make_state(run_id=full), stats=make_stats(self.rows, run_id=full))
        self.qa.check(wm=FakeWM(self.rows)); self.verdict(run_id=full); self.qa.finalize(); self.assertTrue(self.qa.publish())
        man1 = self.store.read_json(self.qa.PUB / "manifest.json")
        self.assertEqual(man1["full_published"], man1["published"])
        core = "20261008-070000-core"
        self.write_candidate(self.rows, state=make_state(run_id=core), stats=make_stats(self.rows, run_id=core))
        self.qa.check(wm=FakeWM(self.rows)); self.verdict(run_id=core); self.qa.finalize()
        with mock.patch.object(self.qa, "_now", lambda: "2026-10-08T07:30:00+00:00"):
            self.assertTrue(self.qa.publish())
        man2 = self.store.read_json(self.qa.PUB / "manifest.json")
        self.assertEqual(man2["published"], "2026-10-08T07:30:00+00:00")
        self.assertEqual(man2["full_published"], man1["full_published"], "a core publish keeps the last full date")

    def test_manifest_records_when_each_department_was_crawled(self):
        st = make_state(run_id=RUN_ID)
        st["departments"][0]["done_at"] = "2026-10-07T11:00:00+00:00"
        self.write_candidate(self.rows, state=st)
        self.qa.check(wm=FakeWM(self.rows)); self.verdict(); self.qa.finalize(); self.assertTrue(self.qa.publish())
        man = self.store.read_json(self.qa.PUB / "manifest.json")
        self.assertEqual(man["departments"]["Food"], {"crawled": "2026-10-07T11:00:00+00:00", "run_id": RUN_ID})
        self.assertEqual(man["departments"]["Pets"]["crawled"], man["published"], "no stamp: the publish time")
        # a later run that crawled only Pets keeps Food's date
        st2 = make_state(run_id="run-2"); st2["departments"] = [dict(st2["departments"][1], done_at="2026-10-14T09:00:00+00:00")]
        self.write_candidate(self.rows, state=st2, stats=make_stats(self.rows, run_id="run-2"))
        self.qa.check(wm=FakeWM(self.rows)); self.verdict(run_id="run-2"); self.qa.finalize(); self.assertTrue(self.qa.publish())
        man2 = self.store.read_json(self.qa.PUB / "manifest.json")
        self.assertEqual(man2["departments"]["Food"]["crawled"], "2026-10-07T11:00:00+00:00")
        self.assertEqual(man2["departments"]["Pets"], {"crawled": "2026-10-14T09:00:00+00:00", "run_id": "run-2"})

    def test_publish_refuses_gates_from_another_run(self):
        self.qa.check(wm=FakeWM(self.rows)); self.verdict(); self.assertEqual(self.qa.finalize(), "ready")
        self.write_candidate(self.rows, state=make_state(run_id="run-2"), stats=make_stats(self.rows, run_id="run-2"))
        with self.assertRaises(SystemExit) as cm:
            self.qa.publish(approve=True)
        self.assertIn("run `check` first", str(cm.exception)); self.assertFalse(self.qa.PUB.exists())

    def test_approve_overrides_a_hold(self):
        rows = [r for r in self.rows if r["id"] != 15544057]
        self.write_candidate(rows)
        self.assertEqual(self.qa.check(wm=FakeWM(rows)), "hold")
        self.assertFalse(self.qa.publish())
        self.assertTrue(self.qa.publish(approve=True))
        man = self.store.read_json(self.qa.PUB / "manifest.json")
        self.assertFalse(man["gates_passed"]); self.assertTrue(man["approved_manually"]); self.assertEqual(man["gates"]["failed"], ["sentinels"])

    def test_cli(self):
        self.qa.main(["check"])
        self.assertEqual(self.gates()["status"], "hold", "no credentials: live check cannot run")
        self.qa.main(["finalize"])
        self.qa.main(["publish", "--approve"])
        self.assertTrue((self.qa.PUB / "manifest.json").exists())


_KEY = rsa.generate_private_key(public_exponent=65537, key_size=2048).private_bytes(
    serialization.Encoding.PEM, serialization.PrivateFormat.PKCS8, serialization.NoEncryption()).decode()


class SetAside(StoreCase, unittest.TestCase):
    """A hold that belongs to some of the run's departments only (2026-12-22): they keep their published rows and the
    rest of the run is built and judged again, so one department cannot hold the others' fresh prices back."""
    def setUp(self):
        self.setup_store()
        self.rows = snapshot_rows()                       # Food 121 rows, Pets 60
        self.write_candidate(self.rows)

    def tearDown(self):
        self.teardown_store()

    def far_pets(self):
        return FakeWM(self.rows, prices={r["id"]: r["price"] * 2 for r in self.rows if r["dept"] == "Pets"})

    def test_blame_departments(self):
        blame = self.qa.blame_departments
        d = lambda **kw: {k: {"found": f, "close": c} for k, (f, c) in kw.items()}
        self.assertEqual(blame(d(Food=(100, 97), Office=(40, 20)), 0.9), ["Office"])
        self.assertEqual(blame(d(Food=(100, 97), Office=(40, 20), Toys=(30, 15), Pets=(60, 58)), 0.9), ["Office", "Toys"], "worst first")
        self.assertEqual(blame(d(Food=(100, 97), Office=(40, 38)), 0.9), [], "the check passed: nobody to blame")
        self.assertEqual(blame(d(Food=(100, 85), Office=(40, 34)), 0.9), [], "every department a little short: the crawl's problem")
        self.assertEqual(blame(d(Food=(100, 80), Office=(19, 0)), 0.9), [], "under 20 compared rows is never singled out")
        self.assertEqual(blame(d(Food=(40, 39), Office=(60, 30)), 0.9), [], "more than half the sample: not a department's problem")
        self.assertEqual(blame(d(Office=(60, 30)), 0.9), [], "nothing would remain")
        self.assertEqual(blame({}, 0.9), []); self.assertEqual(blame(d(Food=(10, 1)), None), [])

    def test_a_live_check_one_department_fails_suggests_setting_it_aside(self):
        self.assertEqual(self.qa.check(wm=self.far_pets()), "hold")
        g = self.gates()
        self.assertFalse(g["gates"]["live_match"]["pass"])
        self.assertEqual(g["extras"]["live_by_department"], {"Food": {"found": 121, "close": 121}, "Pets": {"found": 60, "close": 0}})
        self.assertEqual(set(g["set_aside_suggested"]), {"Pets"})
        self.assertEqual(g["set_aside_suggested"]["Pets"]["gate"], "live_match"); self.assertIn("0/60", g["set_aside_suggested"]["Pets"]["detail"])
        report = (self.qa.CAND / "report.md").read_text()
        self.assertIn("This hold belongs to some departments only", report); self.assertIn("| Pets | 60 | 0 | 0.0% |", report)
        self.assertEqual(set(g["crawled"]), {"Food", "Pets"})

    def test_the_rest_publishes_and_the_manifest_remembers_what_was_set_aside(self):
        self.write_published(self.rows)
        self.assertEqual(self.qa.check(wm=self.far_pets()), "hold")
        # what ci._set_aside and the rebuild do: the state names the department, its rows come back carried over
        st = self.state()
        st["set_aside"] = {"Pets": {**self.gates()["set_aside_suggested"]["Pets"], "at": "2026-10-07T12:30:00+00:00"}}
        st["held_over"] = {"Toys": {"since": "2026-10-05T00:00:00+00:00", "run_id": "run-0", "gate": "live_match"}}
        rows = [dict(r, flags=["carried_over"]) if r["dept"] == "Pets" else r for r in self.rows]
        self.write_candidate(rows, state=st, stats=make_stats(rows))
        wm = self.far_pets()
        self.assertEqual(self.qa.check(wm=wm), "review")
        g = self.gates()
        self.assertEqual(sum(len(c) for c in wm.requested), 121, "only the rows crawled into this snapshot are compared")
        self.assertNotIn("set_aside_suggested", g); self.assertEqual(set(g["set_aside"]), {"Pets"}); self.assertEqual(set(g["crawled"]), {"Food"})
        self.assertIn("set aside (published rows kept): Pets", g["gates"]["departments_complete"]["detail"])
        self.assertIn("## Departments set aside", (self.qa.CAND / "report.md").read_text())
        self.verdict(); self.assertEqual(self.qa.finalize(), "ready"); self.assertTrue(self.qa.publish())
        man = self.store.read_json(self.qa.PUB / "manifest.json")
        self.assertEqual(set(man["departments"]), {"Food"}, "the set-aside department keeps its old crawl date")
        self.assertEqual(man["held"]["Pets"], {"since": "2026-10-07T12:30:00+00:00", "run_id": RUN_ID, "gate": "live_match",
                                               "detail": g["set_aside"]["Pets"]["detail"]})
        self.assertEqual(man["held"]["Toys"]["run_id"], "run-0", "held over from the candidate this crawl replaced")
        # the next run crawls Pets and Toys is still waiting: Pets leaves the list, Toys stays
        st2 = make_state(run_id="run-2"); st2["departments"] = [st2["departments"][1]]
        self.write_candidate(self.rows, state=st2, stats=make_stats(self.rows, run_id="run-2"))
        self.assertEqual(self.qa.check(wm=FakeWM(self.rows)), "ready", "nothing new to review")
        self.assertTrue(self.qa.publish())
        man2 = self.store.read_json(self.qa.PUB / "manifest.json")
        self.assertEqual(set(man2["held"]), {"Toys"}); self.assertEqual(set(man2["departments"]), {"Food", "Pets"})

    def test_a_check_records_the_build_rules_and_a_set_aside_department_remembers_them(self):
        # ci.rules_changed: a hold judged by rules that were fixed since is built or crawled again without waiting a week
        from crawler import process
        self.write_published(self.rows)
        stats = {**make_stats(self.rows), "build_hash": "rules-of-the-build",
                 "unlisted": {"kept": 3, "expired": 1, "keep_days": 365, "reasons": {"no_price": 2, "marketplace": 1},
                              "departments": {"Food": 3}, "in_list": 5}}
        st = self.state(); st["set_aside"] = {"Pets": {"gate": "live_match", "detail": "0/60", "at": "2026-10-07T12:30:00+00:00"}}
        rows = [dict(r, flags=["carried_over"]) if r["dept"] == "Pets" else r for r in self.rows]
        self.write_candidate(rows, state=st, stats={**stats, **{k: v for k, v in make_stats(rows).items() if k.startswith("kept")}})
        self.assertEqual(self.qa.check(wm=self.far_pets()), "review")
        g = self.gates()
        self.assertEqual((g["rules"], g["rules_checked"]), ("rules-of-the-build", process.build_hash()))
        report = (self.qa.CAND / "report.md").read_text()
        self.assertIn("- no longer sold by Walmart itself, kept at their last Walmart price for 365 days: 5 in the list; this build kept 3 "
                      "(marketplace 1, no_price 2) and let 1 go as too old; by department: Food 3", report)
        self.verdict(); self.assertEqual(self.qa.finalize(), "ready"); self.assertTrue(self.qa.publish())
        self.assertEqual(self.store.read_json(self.qa.PUB / "manifest.json")["held"]["Pets"]["rules"], "rules-of-the-build")

    def test_a_full_run_with_a_department_set_aside_is_not_a_full_publish(self):
        full = "20261101-060000-full"
        st = make_state(run_id=full); st["set_aside"] = {"Pets": {"gate": "departments_complete", "detail": "status truncated", "at": "x"}}
        rows = [dict(r, flags=["carried_over"]) if r["dept"] == "Pets" else r for r in self.rows]
        self.write_published(self.rows)
        self.write_candidate(rows, state=st, stats=make_stats(rows, run_id=full))
        self.write_gates(sample_review={"required": False})
        self.assertEqual(self.qa.check(wm=FakeWM(rows)), "ready"); self.assertTrue(self.qa.publish())
        man = self.store.read_json(self.qa.PUB / "manifest.json")
        self.assertEqual(man["full_published"], "2026-09-01T00:00:00+00:00", "the previous full date stays")

    def test_an_unfinished_department_is_set_aside_and_the_gate_then_ignores_it(self):
        st = make_state(); st["departments"][1]["status"] = "truncated"
        self.write_candidate(self.rows, state=st)
        self.assertEqual(self.qa.check(wm=FakeWM(self.rows)), "hold")
        g = self.gates()
        self.assertFalse(g["gates"]["departments_complete"]["pass"])
        self.assertEqual(g["set_aside_suggested"], {"Pets": {"gate": "departments_complete", "detail": "status truncated"}})
        st["set_aside"] = {"Pets": {"gate": "departments_complete", "detail": "status truncated", "at": "x"}}
        self.write_candidate(self.rows, state=st)
        self.qa.check(wm=FakeWM(self.rows))
        self.assertTrue(self.gates()["gates"]["departments_complete"]["pass"])

    def test_no_set_aside_when_the_hold_is_not_a_departments_alone(self):
        # another gate fails too (the corn sentinel is gone)
        rows = [r for r in self.rows if r["id"] != 15544057]
        self.write_candidate(rows)
        self.assertEqual(self.qa.check(wm=FakeWM(rows, prices={r["id"]: r["price"] * 2 for r in rows if r["dept"] == "Pets"})), "hold")
        self.assertNotIn("set_aside_suggested", self.gates())
        # the run crawled one department only: nothing would be left to publish
        st = make_state(); st["departments"] = [st["departments"][1]]
        rows = [dict(r, flags=["carried_over"]) if r["dept"] == "Food" else r for r in self.rows]
        self.write_candidate(rows, state=st, stats=make_stats(rows))
        self.assertEqual(self.qa.check(wm=self.far_pets()), "hold")
        self.assertNotIn("set_aside_suggested", self.gates())
        # prices off everywhere: the whole candidate holds, as before
        self.write_candidate(self.rows)
        self.assertEqual(self.qa.check(wm=FakeWM(self.rows, prices={r["id"]: r["price"] * 2 for r in self.rows[::3]})), "hold")
        self.assertNotIn("set_aside_suggested", self.gates())
        # a run that already set departments aside is never trimmed a second time
        st = make_state(); st["set_aside"] = {"Toys": {"gate": "live_match", "detail": "x", "at": "x"}}
        self.write_candidate(self.rows, state=st)
        self.assertEqual(self.qa.check(wm=self.far_pets()), "hold")
        self.assertNotIn("set_aside_suggested", self.gates())
        # the live check could not run: a transient hold, nothing to blame
        self.write_candidate(self.rows)
        self.assertEqual(self.qa.check(wm=FakeWM(self.rows, fail_after=0)), "hold")
        self.assertTrue(self.gates()["transient"]); self.assertNotIn("set_aside_suggested", self.gates())


class _Resp:
    def __init__(self, payload):
        self.status_code, self.payload, self.text = 200, payload, ""

    def json(self):
        return self.payload


class _Session:
    def __init__(self):
        self.urls = []

    def get(self, url, headers=None, timeout=None):
        self.urls.append(url)
        ids = url.split("ids=")[1].split(",")
        return _Resp({"items": [{"itemId": int(i), "salePrice": 1.0} for i in ids]})


class GetItems(unittest.TestCase):
    def test_chunks_of_20_through_get(self):
        s = _Session()
        c = wm_mod.Walmart(consumer_id="cid", private_key=_KEY, key_version="1", session=s, log=lambda *_: None, min_interval=0)
        items = c.get_items(list(range(1, 46)) + ["", " 46 "])
        self.assertEqual(len(s.urls), 3); self.assertEqual(c.calls, 3)
        self.assertTrue(all(u.startswith(wm_mod.API + "/items?ids=") for u in s.urls))
        self.assertEqual([len(u.split("ids=")[1].split(",")) for u in s.urls], [20, 20, 6])
        self.assertEqual([i["itemId"] for i in items], list(range(1, 47)))
        self.assertEqual(c.get_items([]), []); self.assertEqual(len(s.urls), 3)

    def test_list_responses_and_junk_are_tolerated(self):
        c = wm_mod.Walmart(consumer_id="cid", private_key=_KEY, key_version="1", session=_Session(), log=lambda *_: None, min_interval=0)
        with mock.patch.object(c, "get", return_value=[{"itemId": 1}, "junk", None]):
            self.assertEqual(c.get_items([1]), [{"itemId": 1}])
        with mock.patch.object(c, "get", return_value={"items": None}):
            self.assertEqual(c.get_items([1]), [])


if __name__ == "__main__":
    unittest.main()


class UnitOutlierExtremes(unittest.TestCase):
    def test_extreme_low_ratio_does_not_divide_by_zero(self):
        from crawler.qa import unit_outlier_stats
        rows = [{"id": i, "name": f"row {i}", "cat": "7", "base_unit": "oz", "unit_price": 1.0} for i in range(60)]
        rows.append({"id": 998, "name": "tiny", "cat": "7", "base_unit": "oz", "unit_price": 0.0001})   # ratio 0.0001
        rows.append({"id": 999, "name": "huge", "cat": "7", "base_unit": "oz", "unit_price": 50.0})
        share, total, outliers = unit_outlier_stats(rows, group_min=50)
        self.assertEqual(total, 62)
        self.assertEqual([o["id"] for o in outliers], [998, 999], "the 10000x-low row sorts before the 50x-high row")
        self.assertAlmostEqual(share, 2 / 62, places=5)
        zero = [{"id": 1, "cat": "7", "base_unit": "oz", "unit_price": 0.0}] * 60
        self.assertEqual(unit_outlier_stats(zero, group_min=50)[1], 0, "zero unit prices are not unit-priced rows")

    def test_counts_compare_only_within_their_aisle(self):
        from crawler.qa import unit_outlier_stats
        swabs = [{"id": i, "name": "Cotton Swabs, 500 ct", "cat": "15", "base_unit": "ct", "unit_price": 0.01,
                  "path": "Home Page/Personal Care/Ear Care/Cotton Swabs"} for i in range(60)]
        pills = [{"id": 100 + i, "name": "Vitamin C, 100 ct", "cat": "15", "base_unit": "ct", "unit_price": 0.12,
                  "path": "Home Page/Personal Care/Vitamins/Vitamin C"} for i in range(60)]
        odd = [{"id": 999, "name": "Gauze, 200 ct", "cat": "15", "base_unit": "ct", "unit_price": 0.005,
                "path": "Home Page/Personal Care/First Aid/Gauze"}]
        _, _, outliers = unit_outlier_stats(swabs + pills + odd, group_min=50)
        self.assertEqual(outliers, [], "gauze is not judged against vitamins: its aisle has too few items to judge")


if __name__ == "__main__":
    unittest.main()


class PublishDuringCrawl(unittest.TestCase):
    """plan=approve while a newer crawl runs must publish the candidate without touching that crawl's state."""
    def setUp(self):
        import importlib, os, tempfile
        from pathlib import Path
        self.tmp = tempfile.mkdtemp()
        os.environ["SFB_STORE"] = self.tmp; os.environ["SFB_NO_COMMIT"] = "1"
        import crawler.store, crawler.qa, crawler.history
        for m in (crawler.store, crawler.history, crawler.qa):
            importlib.reload(m)
        self.store, self.qa = crawler.store, crawler.qa
        root = Path(self.tmp)
        self.store.write_jsonl_gz(root / "build" / "candidate" / "items.jsonl.gz",
                                  [{"id": 1, "upc": "00078742054261", "name": "corn", "price": 0.87, "flags": [], "cat": "6", "dept": "Food"}])
        self.store.write_json(root / "build" / "candidate" / "stats.json", {"run_id": "run-A", "items": 1, "upcs": 1, "built": "x", "plan": "full"})
        self.store.write_json(root / "build" / "candidate" / "gates.json", {"run_id": "run-A", "status": "hold", "passed_deterministic": False,
                                                                          "gates": {}, "config_hash": "h", "checked": "x"})
        self.store.write_json(root / "state" / "run.json", {"run_id": "run-B", "plan": "full", "status": "crawling",
                                                            "departments": [{"id": "976759", "name": "Food", "status": "crawling", "pages": 649,
                                                                             "items": 129800, "parts": 6, "next": "/x", "total_pages": 1579}]})

    def tearDown(self):
        import shutil; shutil.rmtree(self.tmp)

    def test_approve_publishes_candidate_and_leaves_the_running_crawl_alone(self):
        from pathlib import Path
        self.assertTrue(self.qa.publish(approve=True))
        manifest = self.store.read_json(Path(self.tmp) / "build" / "published" / "manifest.json")
        self.assertEqual(manifest["version"], "run-A")
        state = self.store.read_json(Path(self.tmp) / "state" / "run.json")
        self.assertEqual(state["run_id"], "run-B"); self.assertEqual(state["status"], "crawling")
        self.assertEqual(state["departments"][0]["pages"], 649)

    def test_an_approved_candidate_dates_its_departments_from_its_own_record(self):
        # the state belongs to the newer crawl; gates.json (written by check) says what the candidate crawled and when
        from pathlib import Path
        root = Path(self.tmp)
        g = self.store.read_json(root / "build" / "candidate" / "gates.json")
        g["crawled"] = {"Office Supplies": "2026-10-21T17:00:00+00:00", "Toys": None}; g["checked"] = "2026-10-22T08:00:00+00:00"
        self.store.write_json(root / "build" / "candidate" / "gates.json", g)
        self.assertTrue(self.qa.publish(approve=True))
        man = self.store.read_json(root / "build" / "published" / "manifest.json")
        self.assertEqual(man["departments"], {"Office Supplies": {"crawled": "2026-10-21T17:00:00+00:00", "run_id": "run-A"},
                                              "Toys": {"crawled": "2026-10-22T08:00:00+00:00", "run_id": "run-A"}})
        self.assertNotIn("Food", man["departments"], "the newer run's department is not this snapshot's")

    def test_publish_marks_its_own_run(self):
        from pathlib import Path
        self.store.write_json(Path(self.tmp) / "state" / "run.json", {"run_id": "run-A", "plan": "full", "status": "needs_review", "departments": []})
        self.assertTrue(self.qa.publish(approve=True))
        self.assertEqual(self.store.read_json(Path(self.tmp) / "state" / "run.json")["status"], "published")
