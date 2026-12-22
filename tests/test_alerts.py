"""crawler/alerts.py: the list of every alert kind and whether it needs the owner personally, and the reminders on the
ones that do: which issues are due, what the comment says, and that the GitHub calls are the expected ones. No network:
gh is a fake."""
import json, re, tempfile, unittest
from datetime import datetime, timedelta, timezone
from pathlib import Path

from crawler import alerts

NOW = datetime(2026, 12, 22, 18, 0, tzinfo=timezone.utc)
CFG = {"remind_after_days": 7, "remind_every_days": 7, "mention": [], "quiet_hours_utc": [1, 12]}
ago = lambda days: (NOW - timedelta(days=days)).isoformat().replace("+00:00", "Z")
REPO = Path(__file__).resolve().parent.parent
issue = lambda n, days, title="[review-credits] the sample review is out of credits", **kw: {"number": n, "title": title, "created_at": ago(days), "state": "open", **kw}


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

    def test_only_what_needs_the_owner_personally_is_ever_said_again(self):
        # owner, 2026-12-22: "I hear about it only when something needs me personally". Every other kind is the automatic
        # repair's; however long its issue is open, nobody is mentioned for it.
        issues = [issue(n, 90, f"[{key}] x") for n, key in enumerate(sorted(alerts.KINDS) + list(alerts.RETIRED) + ["made-up", ""], 1)]
        got = {alerts.key_of(i["title"]) for i, _, _ in alerts.due(issues, {}, NOW, CFG)}
        self.assertEqual(got, set(alerts.OWNER_KINDS))
        self.assertEqual(got, {"review-credits", "review-key-missing", "review-key-invalid", "walmart-key", "cloudflare-token"})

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
        gh = FakeGh([issue(51, 61), issue(60, 14, "[walmart-key] Walmart refuses the key"), issue(61, 2, "[review-key-invalid] x"),
                     issue(62, 400, "[gates-hold] the gates held Toys in two crawls in a row"), issue(63, 400, "[tests-failed] x")],
                    comments={60: [{"body": "a person wrote this", "created_at": ago(1)},
                                   {"body": alerts.MARK + "\nreminder 1", "created_at": ago(3)}]})
        self.assertEqual(alerts.remind(now=NOW, gh=gh, env=self.ENV, cfg=CFG), [51])
        self.assertEqual(len(gh.posted), 1)
        n, body = gh.posted[0]
        self.assertEqual(n, 51); self.assertTrue(body.startswith(alerts.MARK))
        self.assertIn("@someone reminder 1: this alert has been open for **61 days** and it needs you personally", body)
        self.assertIn("**This one needs you (money). On your phone:**", body); self.assertIn("1. Open console.anthropic.com", body)
        self.assertIn("Meanwhile: A price list that passes every other check is published without the sample review after three weeks (`sample_review.unavailable_grace_days`).", body)
        self.assertIn("next reminder comes in 7 days", body)
        paths = [c[3] for c in gh.calls]
        self.assertEqual(paths, ["repos/someone/some-repo/issues", "repos/someone/some-repo/issues/51/comments",
                                 "repos/someone/some-repo/issues/60/comments", "repos/someone/some-repo/issues/51/comments"],
                         "the comments of a young issue, and of one that is not the owner's, are never fetched")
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


class Kinds(unittest.TestCase):
    """One table for every alert the system can raise: nothing is raised that is not in it, and it says for each kind
    whether the owner is ever needed."""

    def raised(self):
        """Every alert key the code can open: alert("key", ...) and the review keys in crawler/, `key:` inputs of the
        alert action in the workflows."""
        keys = set()
        for f in sorted((REPO / "crawler").glob("*.py")):
            text = f.read_text()
            keys |= set(re.findall(r'\balert\(\s*"([a-z0-9-]+)"', text))
        from crawler import ci
        keys |= set(ci.REVIEW_ALERTS)
        for f in sorted((REPO / ".github" / "workflows").glob("*.yml")):
            for line in f.read_text().splitlines():
                m = re.match(r"\s+key:\s*(.+)$", line)
                if m and "steps.result.outputs" not in m.group(1):       # (those are the keys crawler/ci.py raised)
                    keys |= set(re.findall(r"&& '([a-z0-9-]+)'|\|\| '([a-z0-9-]+)'", m.group(1))) and {
                        k for pair in re.findall(r"&& '([a-z0-9-]+)'|\|\| '([a-z0-9-]+)'", m.group(1)) for k in pair if k} or {m.group(1).strip()}
        return keys

    def test_every_alert_that_can_be_raised_is_in_the_table_and_nothing_else_is(self):
        raised = self.raised()
        self.assertGreaterEqual(len(raised), 15)
        self.assertEqual(raised, set(alerts.KINDS), "a new alert kind needs a line in crawler/alerts.py KINDS (owner or auto)")
        self.assertEqual(raised & set(alerts.RETIRED), set(), "a retired kind is never opened again")

    def test_resolved_keys_are_known_too(self):
        from crawler import ci
        text = (REPO / "crawler" / "ci.py").read_text()
        resolved = set(re.findall(r'\bresolve\(\s*"([a-z0-9-]+)"', text)) | set(ci.PUBLISH_RESOLVES)
        self.assertLessEqual(resolved, set(alerts.KINDS) | set(alerts.RETIRED))

    def test_owner_or_auto(self):
        self.assertEqual({v["who"] for v in alerts.KINDS.values()}, {"owner", "auto"})
        self.assertEqual(set(alerts.OWNER_KINDS), {k for k in alerts.KINDS if alerts.needs_owner(k)})
        for key in alerts.OWNER_KINDS:
            k = alerts.KINDS[key]
            self.assertRegex(k["why"], "money|credential|Walmart decision", key)
            self.assertTrue(2 <= len(k["steps"]) <= 4, key)
            self.assertTrue(all(len(step) <= 260 for step in k["steps"]), f"{key}: steps short enough for a phone")
            text = alerts.do(key)
            self.assertTrue(text.startswith("**This one needs you (")); self.assertIn("On your phone", text); self.assertIn("\n1. ", text)
            self.assertTrue(k["meanwhile"])
        for key in set(alerts.KINDS) - set(alerts.OWNER_KINDS):
            self.assertFalse(alerts.needs_owner(key)); self.assertEqual(alerts.do(key), alerts.AUTO_NOTE)
            self.assertTrue(alerts.KINDS[key]["meanwhile"], key)
        for key in alerts.RETIRED + ("made-up", "", None):
            self.assertFalse(alerts.needs_owner(key), "an unknown kind is nobody's until it is listed")
        self.assertNotIn("@", json.dumps(alerts.KINDS) + alerts.AUTO_NOTE, "no login is ever written into an alert text")

    def test_the_workflows_say_nobody_is_asked_on_every_alert_that_is_not_the_owners(self):
        note = alerts.AUTO_NOTE
        for name, keys in (("pipeline.yml", ["pipeline-failed"]), ("tests.yml", ["tests-failed"]), ("retry.yml", ["pipeline-failed"]),
                           ("deploy-app.yml", ["deploy-mismatch", "deploy-failed", "search-gold"])):
            text = (REPO / ".github" / "workflows" / name).read_text()
            for key in keys:
                i = text.index(f"key: {key}") if f"key: {key}" in text else text.index("key: ${{")
                step = text[i:i + 1500].split("\n      - ")[0]
                self.assertIn(note, step, f"{name}: {key}")
        deploy = (REPO / ".github" / "workflows" / "deploy-app.yml").read_text()
        step = deploy[deploy.index("key: cloudflare-token"):].split("\n      - ")[0]
        self.assertIn("This one needs you", step); self.assertIn("On your phone", step); self.assertNotIn(note, step)
        body = "\n".join(l.strip() for l in step.splitlines())
        self.assertIn(alerts.do("cloudflare-token"), body, "the same steps as the table, word for word")

    def test_the_runbook_lists_every_kind_with_who_is_needed(self):
        book = (REPO / "docs" / "RUNBOOK.md").read_text()
        table = book[book.index("### Alerts"):]
        table = table[:table.index("\n### ", 5)]
        for key, k in alerts.KINDS.items():
            row = next((l for l in table.splitlines() if l.startswith(f"| `[{key}]`")), None)
            self.assertIsNotNone(row, f"[{key}] is missing from the alerts table in docs/RUNBOOK.md")
            cell = row.rstrip("|").split("|")[-1].strip().lower()
            self.assertEqual(cell.startswith("the owner"), k["who"] == "owner", f"[{key}]: the last column says who is needed")
        for key in alerts.RETIRED:
            self.assertIn(f"`[{key}]`", table, f"retired [{key}] is still explained")
        self.assertIn("### Phone steps", book)


if __name__ == "__main__":
    unittest.main()
