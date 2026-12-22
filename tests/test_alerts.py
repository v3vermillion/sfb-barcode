"""Reminders on alert issues nobody has acted on (crawler/alerts.py): which issues are due, what the comment says,
and that the GitHub calls are the expected ones. No network: gh is a fake."""
import json, tempfile, unittest
from datetime import datetime, timedelta, timezone
from pathlib import Path

from crawler import alerts

NOW = datetime(2026, 12, 22, 18, 0, tzinfo=timezone.utc)
CFG = {"remind_after_days": 7, "remind_every_days": 7, "mention": [], "quiet_hours_utc": [1, 12]}
ago = lambda days: (NOW - timedelta(days=days)).isoformat().replace("+00:00", "Z")
issue = lambda n, days, title="[gates-hold] snapshot held", **kw: {"number": n, "title": title, "created_at": ago(days), "state": "open", **kw}


class FakeGh:
    def __init__(self, issues, comments=None, fail=None):
        self.issues, self.comments, self.fail, self.calls, self.posted = issues, comments or {}, fail, [], []

    def __call__(self, *args, stdin=None):
        self.calls.append(args)
        if self.fail:
            raise RuntimeError(self.fail)
        path = args[3]
        if args[2] == "POST":
            self.posted.append((int(path.split("/")[-2]), json.loads(stdin)["body"]))
            return "{}"
        if path.endswith("/comments"):
            return json.dumps(self.comments.get(int(path.split("/")[-2]), []))
        return json.dumps(self.issues)


class Due(unittest.TestCase):
    def test_an_alert_is_reminded_after_a_week_and_then_weekly(self):
        issues = [issue(51, 61), issue(60, 6.9), issue(61, 12), issue(70, 30, pull_request={}), issue(71, 30, state="closed"),
                  {"number": 72, "title": "x", "created_at": "junk"}, "junk"]
        got = alerts.due(issues, {}, NOW, CFG)
        self.assertEqual([(i["number"], int(d), n) for i, d, n in got], [(51, 61, 0), (61, 12, 0)])
        last = {51: (ago(6.5), 3), 61: (ago(7.5), 1)}
        self.assertEqual([(i["number"], n) for i, _, n in alerts.due(issues, last, NOW, CFG)], [(61, 1)])
        self.assertEqual(alerts.due(None, {}, NOW, CFG), [])
        self.assertEqual(len(alerts.due(issues, {}, NOW, {**CFG, "remind_after_days": 1})), 3)

    def test_quiet_hours(self):
        at = lambda h: NOW.replace(hour=h)
        self.assertTrue(alerts.quiet(at(1), [1, 12])); self.assertTrue(alerts.quiet(at(11), [1, 12]))
        self.assertFalse(alerts.quiet(at(12), [1, 12])); self.assertFalse(alerts.quiet(at(0), [1, 12]))
        self.assertTrue(alerts.quiet(at(23), [22, 6])); self.assertTrue(alerts.quiet(at(5), [22, 6])); self.assertFalse(alerts.quiet(at(6), [22, 6]))
        self.assertFalse(alerts.quiet(at(3), [0, 0]), "from == to: never quiet")

    def test_config_reads_the_schedule_file_and_falls_back(self):
        with tempfile.TemporaryDirectory() as d:
            p = Path(d) / "schedule.json"
            self.assertEqual(alerts.config(p), alerts.DEFAULTS)
            p.write_text("{broken"); self.assertEqual(alerts.config(p), alerts.DEFAULTS)
            p.write_text(json.dumps({"alerts": {"remind_after_days": 3, "remind_every_days": -1, "mention": ["@someone", 5, " "],
                                                "quiet_hours_utc": [22, 30]}}))
            self.assertEqual(alerts.config(p), {**alerts.DEFAULTS, "remind_after_days": 3, "mention": ["someone"]})
            p.write_text(json.dumps({"alerts": "weekly"})); self.assertEqual(alerts.config(p), alerts.DEFAULTS)
        real = alerts.config()                 # the repo file carries the documented defaults
        self.assertEqual(real, alerts.DEFAULTS)

    def test_key_of(self):
        self.assertEqual(alerts.key_of("[gates-hold] snapshot x held"), "gates-hold")
        self.assertEqual(alerts.key_of("no key"), ""); self.assertEqual(alerts.key_of(None), "")


class Remind(unittest.TestCase):
    ENV = {"GITHUB_REPOSITORY": "someone/some-repo", "GITHUB_REPOSITORY_OWNER": "someone"}

    def test_posts_one_comment_per_due_issue_and_mentions_the_owner(self):
        gh = FakeGh([issue(51, 61), issue(60, 14, "[stale-prices] prices are 61 days old"), issue(61, 2, "[tests-failed] x")],
                    comments={60: [{"body": "a person wrote this", "created_at": ago(1)},
                                   {"body": alerts.MARK + "\nreminder 1", "created_at": ago(3)}]})
        self.assertEqual(alerts.remind(now=NOW, gh=gh, env=self.ENV, cfg=CFG), [51])
        self.assertEqual(len(gh.posted), 1)
        n, body = gh.posted[0]
        self.assertEqual(n, 51); self.assertTrue(body.startswith(alerts.MARK))
        self.assertIn("@someone reminder 1: this alert has been open for **61 days**", body)
        self.assertIn("Other departments are still crawled and published", body); self.assertIn("next reminder comes in 7 days", body)
        paths = [c[3] for c in gh.calls]
        self.assertEqual(paths, ["repos/someone/some-repo/issues", "repos/someone/some-repo/issues/51/comments",
                                 "repos/someone/some-repo/issues/60/comments", "repos/someone/some-repo/issues/51/comments"],
                         "the young issue's comments are never fetched")
        # a week later the second reminder counts on, and the configured logins replace the owner
        gh2 = FakeGh([issue(51, 68)], comments={51: [{"body": body, "created_at": ago(7.1)}]})
        alerts.remind(now=NOW, gh=gh2, env=self.ENV, cfg={**CFG, "mention": ["a", "b"]})
        self.assertIn("@a @b reminder 2:", gh2.posted[0][1])

    def test_nothing_is_posted_in_quiet_hours_on_a_dry_run_or_without_a_repository(self):
        gh = FakeGh([issue(51, 61)])
        self.assertEqual(alerts.remind(now=NOW.replace(hour=3), gh=gh, env=self.ENV, cfg=CFG), []); self.assertEqual(gh.calls, [])
        self.assertEqual(alerts.remind(now=NOW, gh=gh, env={}, cfg=CFG), []); self.assertEqual(gh.calls, [])
        self.assertEqual(alerts.remind(now=NOW, dry_run=True, gh=gh, env=self.ENV, cfg=CFG), [51]); self.assertEqual(gh.posted, [])

    def test_a_failure_never_fails_the_run(self):
        import contextlib, io
        from unittest import mock
        buf = io.StringIO()
        with mock.patch.object(alerts, "remind", side_effect=RuntimeError("gh api: HTTP 502")), contextlib.redirect_stdout(buf):
            self.assertEqual(alerts.main(["remind"]), 0)
        self.assertIn("alert reminders failed: RuntimeError: gh api: HTTP 502", buf.getvalue())


if __name__ == "__main__":
    unittest.main()
