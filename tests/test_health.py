"""crawler/health.py: what the pipeline remembers about its own trouble so that it can get around it instead of asking
a person (owner, 2026-12-22). Pure functions over a dict; the plans that use them are in tests/test_ci.py."""
import tempfile, unittest
from datetime import datetime, timedelta, timezone
from pathlib import Path

from crawler import health, quota

NOW = datetime(2026, 12, 22, 18, 0, tzinfo=timezone.utc)
H = lambda hours: NOW + timedelta(hours=hours)


class Crashes(unittest.TestCase):
    def test_a_job_is_stepped_over_after_two_crashes_in_a_row_and_tried_again_every_six_hours(self):
        h = {}
        health.crashed(h, "audit", "KeyError: 'x'", NOW)
        self.assertIsNone(health.stepped_over(h, "audit", H(0.1)), "one crash: the next run simply tries again")
        rec = health.crashed(h, "audit", "KeyError: 'x'", H(0.5))
        self.assertEqual((rec["count"], rec["first"], rec["last"]), (2, NOW.isoformat(timespec="seconds"), H(0.5).isoformat(timespec="seconds")))
        self.assertTrue(health.stepped_over(h, "audit", H(1)))
        self.assertTrue(health.stepped_over(h, "audit", H(0.5 + health.RETRY_HOURS - 0.01)))
        self.assertIsNone(health.stepped_over(h, "audit", H(0.5 + health.RETRY_HOURS)), "its next try is due")
        self.assertIsNone(health.stepped_over(h, "store", H(1)), "only the job that crashed")
        self.assertEqual(health.any_stepped_over(h, H(1)), ["audit"])
        health.crashed(h, "audit", "again", H(7))                       # the try after six hours crashed too
        self.assertTrue(health.stepped_over(h, "audit", H(8))); self.assertEqual(h["crashes"]["audit"]["count"], 3)
        self.assertTrue(health.worked(h, "audit")); self.assertFalse(health.worked(h, "audit"))
        self.assertIsNone(health.stepped_over(h, "audit", H(8)))

    def test_a_run_that_was_killed_counts_as_a_crash_of_its_job(self):
        h = {"running": {"work": "build", "since": "2026-12-22T12:00:00+00:00"}}
        health.settle(h, NOW)
        self.assertNotIn("running", h); self.assertEqual(h["crashes"]["build"]["count"], 1)
        self.assertIn("ended without finishing", h["crashes"]["build"]["error"])
        self.assertEqual(health.settle({}, NOW), {})

    def test_a_long_error_is_cut_and_unreadable_records_do_no_harm(self):
        h = {"crashes": "junk", "walmart": 7, "holds": [], "archive": "x"}
        self.assertIsNone(health.stepped_over(h, "audit", NOW)); self.assertIsNone(health.blocked("crawl", h, NOW))
        self.assertEqual(health.repeated(h, "holds"), []); self.assertFalse(health.archive_due(h, "v", NOW))
        self.assertEqual(health.describe(h, NOW), "")
        self.assertEqual(len(health.crashed({}, "x", "e" * 900, NOW)["error"]), 300)
        # and writing into a damaged record replaces the damage instead of failing the run a second time
        self.assertEqual(health.crashed(h, "audit", "boom", NOW)["count"], 1)
        self.assertEqual(health.refused(h, "HTTP 401 for /x", NOW)["error"], "HTTP 401 for /x")
        self.assertEqual(health.throttled(h, NOW)["runs"], 1)
        self.assertEqual(health.again(h, "holds", ["Toys"], "run-1", NOW), [])
        self.assertEqual(health.archive_failed(h, "v", "e", NOW)["attempts"], 1)


class Walmart(unittest.TestCase):
    def test_the_jobs_that_call_walmart_are_the_quota_s(self):
        self.assertEqual(set(health.WALMART_JOBS), set(quota.WALMART_JOBS))
        self.assertLess(set(health.RUN_JOBS), set(health.WALMART_JOBS))

    def test_a_refusal_is_a_401_or_403_and_nothing_else(self):
        self.assertTrue(health.is_refusal(RuntimeError("HTTP 401 for /paginated/items?category=1: unauthorized")))
        self.assertTrue(health.is_refusal("live check unavailable after 0/500 rows: RuntimeError: HTTP 403 for /items"))
        for other in ("HTTP 400 for /x", "HTTP 404 for /x", "HTTP 429 for /x", "HTTP 500 for /x", "Throttled: 429 persisted", "KeyError: 401"):
            self.assertFalse(health.is_refusal(other), other)

    def test_a_refused_key_makes_walmart_jobs_wait_and_one_call_try_again_every_six_hours(self):
        h = {}
        health.refused(h, "HTTP 401 for /items", NOW)
        for job in health.WALMART_JOBS:
            self.assertIn("published price list stays live", health.blocked(job, h, H(1)), job)
        self.assertIsNone(health.blocked("identify", h, H(1)), "a job that needs no Walmart call goes on")
        self.assertIsNone(health.blocked("none", h, H(1)))
        self.assertIsNone(health.blocked("audit", h, H(health.RETRY_HOURS)), "the try that finds out whether the key is back")
        health.refused(h, "HTTP 401 for /items", H(6))                  # still refused: the first date stays
        self.assertEqual(h["walmart"]["refused"]["since"], NOW.isoformat(timespec="seconds"))
        self.assertIn("waits", health.blocked("audit", h, H(7)))
        self.assertEqual(health.answered(h), ["refused"]); self.assertIsNone(health.blocked("audit", h, H(7)))

    def test_rate_limiting_run_after_run_pauses_the_pipeline_by_itself(self):
        h = {}
        for n in range(1, health.THROTTLE_RUNS):
            self.assertEqual(health.throttled(h, H(n))["runs"], n)
            self.assertIsNone(health.blocked("crawl", h, H(n + 0.1)), "the first runs chain the next one")
        health.throttled(h, H(3))
        self.assertIn("goes on by itself", health.blocked("crawl", h, H(3.5)))
        self.assertIsNone(health.blocked("crawl", h, H(3 + health.THROTTLE_PAUSE_HOURS)))
        self.assertAlmostEqual(health.throttle_days(h, H(1 + 72)), 3.0)
        self.assertIsNone(health.throttle_days({}, NOW))
        self.assertEqual(health.answered(h), ["throttled"]); self.assertEqual(health.answered(h), [])


class Repeats(unittest.TestCase):
    def test_only_the_second_crawl_in_a_row_counts_as_a_repeat(self):
        h = {}
        self.assertEqual(health.again(h, "holds", ["Toys", "Home"], "run-1", NOW), [])
        self.assertEqual(health.again(h, "holds", ["Toys"], "run-1", H(6)), [], "the same crawl checked again")
        self.assertEqual(health.again(h, "holds", ["Toys", "Food"], "run-2", H(200)), ["Toys"])
        self.assertEqual(health.repeated(h, "holds"), ["Toys"]); self.assertEqual(health.repeated(h, "truncated"), [])
        self.assertEqual(h["holds"]["Toys"]["first"], NOW.isoformat(timespec="seconds"))
        self.assertTrue(health.cleared(h, "holds", ["Toys"])); self.assertEqual(health.repeated(h, "holds"), [])
        self.assertEqual(set(h["holds"]), {"Home", "Food"})
        self.assertTrue(health.cleared(h, "holds")); self.assertFalse(health.cleared(h, "holds"))
        self.assertEqual(health.REPEAT_BEFORE_ALERT, 2)

    def test_a_failed_release_upload_is_due_again_after_six_hours(self):
        h = {}
        self.assertFalse(health.archive_due(h, "run-1", NOW))
        health.archive_failed(h, "run-1", "HTTP 403", NOW)
        self.assertFalse(health.archive_due(h, "run-1", H(1))); self.assertTrue(health.archive_due(h, "run-1", H(health.RETRY_HOURS)))
        self.assertFalse(health.archive_due(h, "run-2", H(9)), "another snapshot is live by now: nothing to upload for the old one")
        self.assertEqual(health.archive_failed(h, "run-1", "HTTP 403", H(6))["attempts"], 2)
        self.assertEqual(health.archive_failed(h, "run-2", "HTTP 403", H(7))["attempts"], 1, "a new snapshot starts its own count")
        self.assertTrue(health.archived(h)); self.assertFalse(health.archived(h))


class File(unittest.TestCase):
    def test_save_and_load_round_trip_and_an_empty_record_leaves_no_file(self):
        with tempfile.TemporaryDirectory() as d:
            p = Path(d) / "state" / "health.json"
            self.assertEqual(health.load(p), {})
            h = {"crashes": {}, "walmart": {}}
            health.crashed(h, "audit", "boom", NOW)
            health.save(h, NOW, p)
            got = health.load(p)
            self.assertEqual(got["crashes"]["audit"]["count"], 1); self.assertNotIn("walmart", got); self.assertIn("updated", got)
            self.assertIn("audit crashed 1x", health.describe(got, NOW))
            health.worked(got, "audit"); health.save(got, NOW, p)
            self.assertFalse(p.exists(), "nothing wrong: no file, and the peek's fetch of it simply finds none")
            p.parent.mkdir(exist_ok=True); p.write_text("{broken")
            self.assertEqual(health.load(p), {}, "an unreadable record is no record, never one more failure")


if __name__ == "__main__":
    unittest.main()
