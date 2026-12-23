"""The automatic repair (crawler/repair.py): what it decides, what may merge without the owner, and its record.

Owner, 2026-12-22: Claude Code is started when something goes wrong; it merges by itself only when the root cause is
shown with evidence, every test passes and the change touches no gate threshold, test strictness, secret, Cloudflare
setting, crawl scope, published data or workflow permission; it stops after two failed attempts, never runs two fixes
for one problem at once, reverts a merged fix that made things worse, and costs no money.
"""
import json
import unittest
from datetime import datetime, timedelta, timezone

from crawler import repair

NOW = datetime(2026, 12, 23, 12, 0, tzinfo=timezone.utc)
REPO = "owner/repo"
CFG = repair.config()
ON = {**CFG, "enabled": True, "routine_id": "trig_x"}


def iso(hours_ago=0.0):
    return (NOW - timedelta(hours=hours_ago)).isoformat(timespec="seconds").replace("+00:00", "Z")


def bot(entry, hours_ago=0.0):
    return {"user": {"login": repair.BOT}, "created_at": iso(hours_ago), "body": repair.marker(entry, "text")}


def issue(key="pipeline-failed", n=7, hours_ago=1.0, state="open"):
    return {"number": n, "title": f"[{key}] something", "state": state, "created_at": iso(hours_ago), "user": {"login": repair.BOT},
            "body": "report\n<!-- sfb-alert-hash:abc -->"}


class Record(unittest.TestCase):
    def test_a_record_is_read_back_whatever_text_it_carries(self):
        e = {"state": "pr", "attempt": 1, "why": "docs/a --> b.md is not allowed <!-- x -->"}
        body = repair.marker(e, "text")
        self.assertEqual(body.count(" -->"), 1)
        got = repair.ledger([{"user": {"login": repair.BOT}, "created_at": iso(), "body": body}])
        self.assertEqual(got[0]["why"], e["why"])

    def test_an_issue_with_too_many_comments_is_not_read_at_all(self):
        full = [{"user": {"login": "stranger"}, "body": "x"}] * 100
        hub = repair.Hub(REPO, run=lambda args, stdin=None: json.dumps(full))
        with self.assertRaises(RuntimeError):
            hub.comments(7)

    def test_only_the_bots_own_comments_are_the_record(self):
        forged = {"user": {"login": "stranger"}, "created_at": iso(), "body": repair.marker({"state": "failed", "attempt": 1})}
        owner = {"user": {"login": "owner"}, "created_at": iso(), "body": repair.marker({"state": "merged", "attempt": 1})}
        real = bot({"state": "started", "attempt": 1}, 0.5)
        self.assertEqual([e["state"] for e in repair.ledger([forged, owner, real, {"user": {"login": repair.BOT}, "body": "plain"}])], ["started"])

    def test_a_started_attempt_is_busy_then_counts_as_failed_when_it_dies_silently(self):
        s = repair.state(repair.ledger([bot({"state": "started", "attempt": 1}, 1)]), NOW, CFG)
        self.assertTrue(s["busy"]); self.assertEqual(s["failed"], 0)
        s = repair.state(repair.ledger([bot({"state": "started", "attempt": 1}, CFG["stale_hours"] + 1)]), NOW, CFG)
        self.assertFalse(s["busy"]); self.assertEqual(s["failed"], 1)

    def test_a_merged_fix_has_its_time_then_counts_as_failed_while_the_alert_is_open(self):
        e = [bot({"state": "started", "attempt": 1}, 30), bot({"state": "merged", "attempt": 1, "sha": "a" * 40, "check_after_hours": 24}, 20)]
        self.assertEqual(repair.state(repair.ledger(e), NOW, CFG)["waiting"], "check")
        e[1] = bot({"state": "merged", "attempt": 1, "sha": "a" * 40, "check_after_hours": 24}, 25)
        s = repair.state(repair.ledger(e), NOW, CFG)
        self.assertEqual((s["waiting"], s["failed"]), (None, 1))


class Decide(unittest.TestCase):
    def d(self, comments=(), key="pipeline-failed", cfg=ON, **kw):
        return repair.decide(issue(key), list(comments), cfg, NOW, **kw)

    def test_a_new_alert_starts_attempt_one(self):
        d = self.d()
        self.assertEqual((d["action"], d["attempt"]), ("run", 1))

    # Owner, 2026-12-22: "a session that fails because my Claude plan's usage limit was reached shouldn't count as an
    # attempt. It should wait for the reset and try again."
    def test_a_session_cut_off_without_a_word_is_not_an_attempt(self):
        dead = [bot({"state": "started", "attempt": 1}, 7)]
        d = self.d(dead, tried=set())
        self.assertEqual((d["action"], d["attempt"]), ("lost", 1))
        again = self.d(dead + [bot({"state": "lost", "attempt": 1}, 0)], tried=set())
        self.assertEqual((again["action"], again["attempt"]), ("run", 1), "the same attempt number: nothing was used up")
        s = repair.state(repair.ledger(dead + [bot({"state": "lost", "attempt": 1}, 0)]), NOW, ON, tried=set())
        self.assertEqual((s["attempts"], s["failed"], s["lost"]), (0, 0, 1))

    def test_cut_off_sessions_never_add_up_to_two_failed_attempts(self):
        log = []
        for i in range(5):
            log += [bot({"state": "started", "attempt": 1}, 200 - 30 * i), bot({"state": "lost", "attempt": 1}, 194 - 30 * i)]
        d = self.d(log, tried=set())
        self.assertEqual((d["action"], d.get("attempt")), ("run", 1))

    def test_a_session_that_opened_a_pull_request_and_went_quiet_is_a_failed_attempt(self):
        d = self.d([bot({"state": "started", "attempt": 1}, 7)], tried={1})
        self.assertEqual((d["action"], d["attempt"]), ("run", 2))

    def test_cut_off_twice_means_a_longer_limit_so_it_tries_once_a_day(self):
        twice = [bot({"state": "started", "attempt": 1}, 40), bot({"state": "lost", "attempt": 1}, 34),
                 bot({"state": "started", "attempt": 1}, 34), bot({"state": "lost", "attempt": 1}, 2)]
        self.assertEqual(self.d(twice, tried=set())["action"], "wait")
        later = [bot({"state": "started", "attempt": 1}, 70), bot({"state": "lost", "attempt": 1}, 64),
                 bot({"state": "started", "attempt": 1}, 64), bot({"state": "lost", "attempt": 1}, 25)]
        self.assertEqual(self.d(later, tried=set())["action"], "run")

    def test_a_session_that_keeps_dying_for_more_than_a_week_counts_in_the_end(self):
        log = []
        for i in range(ON["lost_max"]):
            log += [bot({"state": "started", "attempt": 1}, 400 - 30 * i), bot({"state": "lost", "attempt": 1}, 394 - 30 * i)]
        log += [bot({"state": "started", "attempt": 1}, 7)]
        d = self.d(log, tried=set())
        self.assertEqual((d["action"], d["attempt"]), ("run", 2), "no limit lasts this long: the ninth silent end is a failed attempt")

    def test_never_two_at_once_for_the_same_problem(self):
        self.assertEqual(self.d([bot({"state": "started", "attempt": 1}, 1)])["action"], "wait")

    def test_it_stops_after_two_failed_attempts_and_tells_the_owner_once(self):
        two = [bot({"state": "failed", "attempt": 1}, 9), bot({"state": "reverted", "attempt": 2, "sha": "a" * 40}, 3)]
        d = self.d(two)
        self.assertEqual((d["action"], d["why"]), ("mention", "attempts"))
        self.assertEqual(self.d(two + [bot({"state": "mention", "why": "attempts"}, 1)])["action"], "wait")
        one = self.d([bot({"state": "failed", "attempt": 1}, 9)])
        self.assertEqual((one["action"], one["attempt"]), ("run", 2))

    def test_nothing_to_change_is_given_its_time_before_it_counts_as_failed(self):
        # an alert that clears by itself must not burn the second attempt the next morning
        e = [bot({"state": "started", "attempt": 1}, 30), bot({"state": "no_change", "attempt": 1, "check_after_hours": 48}, 29)]
        self.assertEqual(self.d(e)["action"], "wait")
        late = [bot({"state": "started", "attempt": 1}, 80), bot({"state": "no_change", "attempt": 1, "check_after_hours": 48}, 79)]
        d = self.d(late)
        self.assertEqual((d["action"], d["attempt"]), ("run", 2))
        # a kind that is only looked at again after days waits at least that long, whatever the session said
        self.assertEqual(self.d(late, key="gates-hold")["action"], "wait")
        self.assertEqual(self.d([bot({"state": "merged", "attempt": 1, "sha": "a" * 40, "check_after_hours": 2}, 100)], key="pipeline-stopped")["action"], "wait")

    def test_a_session_that_was_refused_before_it_began_is_not_an_attempt(self):
        e = [bot({"state": "started", "attempt": 1}, 1), bot({"state": "unstarted", "attempt": 1}, 1)]
        d = self.d(e)
        self.assertEqual((d["action"], d["attempt"]), ("run", 1))

    def test_a_handed_over_pull_request_the_owner_merged_has_its_time_too(self):
        e = [bot({"state": "pr", "attempt": 1, "pr": 70}, 5)]
        self.assertEqual(self.d(e, prs={70: "merged"})["action"], "wait")
        d = self.d([bot({"state": "pr", "attempt": 1, "pr": 70}, 60)], prs={70: "merged"})
        self.assertEqual((d["action"], d["attempt"]), ("run", 2))

    def test_unreadable_settings_stop_everything(self):
        import tempfile
        from pathlib import Path
        with tempfile.TemporaryDirectory() as tmp:
            p = Path(tmp) / "repair.json"
            p.write_text(json.dumps({"enabled": True, "routine_id": "trig_x", "owner_paths": ["crawler/qa.py", None]}))
            c = repair.config(p)
        self.assertEqual(c["invalid"], ["owner_paths"]); self.assertFalse(c["enabled"])
        self.assertEqual(self.d(cfg=c)["action"], "none")
        ok, why = repair.gate([f("docs/RUNBOOK.md")], GOOD, c)
        self.assertFalse(ok); self.assertIn("owner_paths is not readable", " ".join(why))

    def test_the_owners_kinds_start_no_session_and_mention_once(self):
        d = self.d(key="review-credits")
        self.assertEqual((d["action"], d["why"]), ("mention", "owner-kind"))
        self.assertEqual(self.d([bot({"state": "mention", "why": "owner-kind"})], key="review-credits")["action"], "wait")

    def test_switched_off_it_does_nothing_and_tells_nobody(self):
        d = self.d(cfg={**ON, "enabled": False})
        self.assertEqual((d["action"], d["why"]), ("none", "off"))
        self.assertEqual(self.d(cfg={**ON, "enabled": False}, key="review-credits")["action"], "mention", "the owner's kinds are still theirs")

    def test_the_monthly_cap_on_runs(self):
        d = self.d(month_runs=ON["runs_per_month"])
        self.assertEqual((d["action"], d["why"]), ("mention", "usage"))

    def test_a_pull_request_with_the_owner_waits_and_one_they_closed_counts_as_failed(self):
        e = [bot({"state": "pr", "attempt": 1, "pr": 70}, 5)]
        self.assertEqual(self.d(e, prs={70: "open"})["action"], "wait")
        d = self.d(e, prs={70: "closed"})
        self.assertEqual((d["action"], d["attempt"]), ("run", 2))

    def test_a_cleared_alert_needs_nothing(self):
        self.assertEqual(repair.decide(issue(state="closed"), [], ON, NOW)["action"], "none")

    def test_a_repair_merged_shortly_before_a_failure_alert_is_reverted_first(self):
        merges = [{"sha": "b" * 40, "issue": 3, "at": iso(5), "reverted": False}]
        d = self.d(key="tests-failed", merges=merges)                 # the alert was opened 1 h ago, the merge 5 h ago
        self.assertEqual((d["action"], d["sha"], d["of_issue"]), ("revert", "b" * 40, 3))
        self.assertEqual(self.d(key="tests-failed", merges=[{**merges[0], "reverted": True}])["action"], "run")
        self.assertEqual(self.d(key="tests-failed", merges=[{**merges[0], "at": iso(200)}])["action"], "run", "too long ago to blame")
        self.assertEqual(self.d(key="tests-failed", merges=[{**merges[0], "at": iso(0.5)}])["action"], "run", "merged after the alert")
        self.assertEqual(self.d(key="gates-hold", merges=merges)["action"], "run", "only alerts that mean something broke")

    def test_a_report_repeated_on_an_old_alert_reverts_nothing(self):
        # the alert action posts the same report again after any other comment: only the issue's own opening counts
        old = issue("search-gold", hours_ago=290)
        again = {"user": {"login": repair.BOT}, "created_at": iso(0.1), "body": "report\n<!-- sfb-alert-hash:abc -->"}
        merges = [{"sha": "b" * 40, "issue": 3, "at": iso(5), "reverted": False}]
        self.assertEqual(repair.decide(old, [again], ON, NOW, merges=merges)["action"], "run")
        # nor is an alert's own fix ever taken back for the alert staying open
        own = [bot({"state": "started", "attempt": 1}, 6), bot({"state": "merged", "attempt": 1, "sha": "b" * 40}, 5), again]
        mine = [{"sha": "b" * 40, "issue": 7, "at": iso(5), "reverted": False}]
        self.assertEqual(repair.decide(issue("pipeline-failed", hours_ago=8), own, ON, NOW, merges=mine)["action"], "wait")

    def test_one_revert_per_alert_the_newest_repair_before_it(self):
        merges = [{"sha": "c" * 40, "issue": 4, "at": iso(5), "reverted": False}, {"sha": "b" * 40, "issue": 3, "at": iso(40), "reverted": False}]
        self.assertEqual(self.d(key="tests-failed", merges=merges)["sha"], "c" * 40)
        after = [bot({"state": "reverted", "sha": "c" * 40, "attempt": 0}, 0.5)]
        self.assertEqual(self.d(after, key="tests-failed", merges=[{**merges[0], "reverted": True}, merges[1]])["action"], "run",
                         "the older repair is not taken back as well")
        failed = [bot({"state": "revert_failed", "sha": "c" * 40, "attempt": 0}, 0.5)]
        self.assertEqual(self.d(failed, key="tests-failed", merges=merges)["action"], "run", "a revert that could not be made is not tried again")

    def test_a_persons_own_revert_counts(self):
        log = "\x1e".join([f"{'c' * 40}\x1f{iso(1)}\x1fRevert \"Fix it (#9)\"\n\nThis reverts commit {'b' * 40}.\n",
                           f"{'b' * 40}\x1f{iso(5)}\x1fFix it (#9)\n\n{repair.TRAILER}: #3 attempt 1\n"])
        self.assertEqual([(m["issue"], m["reverted"]) for m in repair.repair_merges(log)], [(3, True)])

    def test_revert_trailers_pair_up(self):
        log = "\x1e".join([f"{'c' * 40}\x1f{iso(1)}\x1fRevert repair\n\n{repair.REVERT_TRAILER}: {'b' * 40}\n",
                           f"{'b' * 40}\x1f{iso(5)}\x1fFix it (#9)\n\ncause\n\n{repair.TRAILER}: #3 attempt 1\n",
                           f"{'a' * 40}\x1f{iso(9)}\x1fFix other (#8)\n\n{repair.TRAILER}: #2 attempt 2\n",
                           f"{'9' * 40}\x1f{iso(10)}\x1fA person's commit\n"])
        self.assertEqual([(m["issue"], m["reverted"]) for m in repair.repair_merges(log)], [(3, True), (2, False)])


GOOD = {"root_cause": "The parser read the page count as text, so the comparison was wrong.", "evidence": ["crawler/crawl.py:120 compares '10' < '9'"]}


def f(path, added=5, deleted=0, status="M"):
    return {"path": path, "added": added, "deleted": deleted, "status": status}


class Gate(unittest.TestCase):
    def ok(self, files, report=GOOD, **kw):
        return repair.gate(files, report, CFG, **kw)

    def test_a_code_fix_with_a_new_test_may_merge(self):
        ok, why = self.ok([f("crawler/crawl.py", 4, 2), f("tests/test_crawl_fix.py", 30, 0, "A"), f("docs/DECISIONS.md", 1, 0)])
        self.assertTrue(ok, why)

    def test_no_root_cause_or_no_evidence_no_merge(self):
        files = [f("docs/RUNBOOK.md")]
        self.assertFalse(self.ok(files, {"root_cause": "broken", "evidence": GOOD["evidence"]})[0])
        self.assertFalse(self.ok(files, {"root_cause": GOOD["root_cause"], "evidence": []})[0])
        self.assertTrue(self.ok(files)[0])

    def test_only_the_listed_files_merge_by_themselves(self):
        # everything the owner reserved, and everything nobody thought of: workflows and their permissions, thresholds,
        # scope, the Worker, the app's Cloudflare file, session settings, the checks' own code, data volunteers see
        for p in (".github/workflows/pipeline.yml", ".github/actions/alert/action.yml", ".github/repair/prompt.md", "data/gates.json",
                  "data/categories.json", "data/sentinels.json", "data/gold-search.json", "data/repair.json", "data/store.json",
                  "pipeline/src/index.js", "pipeline/wrangler.toml", "app/wrangler.toml", "app/package.json", "requirements.txt",
                  ".claude/settings.json", "CLAUDE.md", "crawler/CLAUDE.md", "app/tools/search-harness.mjs", "app/tools/connection.mjs",
                  "app/tools/gold.mjs", "app/tools/build-db.mjs", "app/data/plu.json", "app/public/sw.js", "app/public/index.html",
                  "unittest/__init__.py", "tests/later_clock.py", "tests/_fixtures.py", "tests/fixtures/run-live.json", "tests/json.py",
                  "crawler/sub/x.py", "app/public/js/sub/x.js", "docs/sub/x.md", "README.md"):
            ok, why = self.ok([f(p, 3, 0, "A"), f("tests/test_new.py", 10, 0, "A")])
            self.assertFalse(ok, p)
            self.assertIn(f"{p} is not among the files a repair may change by itself", why, p)
        for p in ("crawler/qa.py", "crawler/review.py", "crawler/quota.py", "crawler/repair.py", "crawler/alerts.py", "crawler/wm.py"):
            ok, why = self.ok([f(p), f("tests/test_new.py", 10, 0, "A")])
            self.assertFalse(ok, p); self.assertIn(f"{p} is the owner's to change", why)
        for p in ("crawler/ci.py", "crawler/health.py", "app/public/js/app.js", "docs/RUNBOOK.md"):
            self.assertTrue(self.ok([f(p), f("tests/test_new.py", 10, 0, "A"), f("app/tests/new.test.mjs", 10, 0, "A")])[0], p)

    def test_the_settings_file_and_the_built_in_lists_say_the_same(self):
        raw = json.loads(repair.SETTINGS.read_text())
        self.assertEqual(CFG["invalid"], [])
        for k in ("auto_paths", "owner_paths", "owner_json_keys", "test_paths", "code_paths", "test_banned", "max_attempts"):
            self.assertEqual(raw[k], repair.DEFAULTS[k], k)

    def test_no_existing_test_changes_at_all_a_repair_adds_new_test_files(self):
        for bad in (f("tests/test_ci.py", 12, 0), f("tests/test_ci.py", 1, 0), f("tests/test_ci.py", 12, 1), f("tests/test_old.py", 0, 40, "D"),
                    f("app/tests/keyed.test.mjs", 0, 0, "R"), f("app/tests/keyed.test.mjs", 2, 0)):
            ok, why = self.ok([f("crawler/ci.py"), bad, f("tests/test_new.py", 5, 0, "A")])
            self.assertFalse(ok, bad); self.assertIn("a repair only adds new test files", " ".join(why))

    def test_a_new_test_that_could_switch_tests_off_goes_to_the_owner(self):
        def new(patch, path="tests/test_new.py"):
            return {"path": path, "added": patch.count("\n+") + 1, "deleted": 0, "status": "A", "patch": patch}
        good = "@@ -0,0 +1,3 @@\n+import unittest\n+class T(unittest.TestCase):\n+    def test_x(self):\n+        self.assertEqual(1, 1)"
        self.assertTrue(self.ok([f("crawler/ci.py"), new(good)])[0])
        for line in ('@unittest.skip("x")', "raise unittest.SkipTest", "def load_tests(loader, tests, pattern):", "sys.exit(0)", "os._exit(0)",
                     "process.exit(0)", "sys.modules['crawler.ci'] = None", "unittest.TestCase.run = lambda *a: None",
                     "setattr(unittest.TestCase, 'run', None)", "__import__('os')", "import importlib", "test.only('x', () => {})"):
            ok, why = self.ok([f("crawler/ci.py"), new(good + "\n+" + line)])
            self.assertFalse(ok, line); self.assertIn("could switch tests off", " ".join(why), line)
        ok, why = self.ok([f("crawler/ci.py"), new("@@ -0,0 +1 @@\n+x = 1")])
        self.assertFalse(ok); self.assertIn("code changed without a new test", why, "a file that asserts nothing is not a test")
        ok, why = self.ok([f("crawler/ci.py"), {"path": "tests/test_big.py", "added": 9000, "deleted": 0, "status": "A", "patch": None}])
        self.assertFalse(ok); self.assertIn("too large to be checked", " ".join(why))

    def test_code_without_a_new_test_no_merge(self):
        ok, why = self.ok([f("crawler/ci.py", 3, 1)])
        self.assertFalse(ok); self.assertIn("code changed without a new test", why)
        ok, why = self.ok([f("app/public/js/app.js", 3, 1), f("app/tests/new.test.mjs", 9, 0, "A")])
        self.assertTrue(ok, why)

    def test_the_call_limit_inside_the_schedule_file_is_the_owners_other_cadence_is_not(self):
        files = [f("data/schedule.json", 1, 1)]
        self.assertFalse(self.ok(files, json_changed=lambda p, keys: ["walmart_calls"])[0])
        self.assertTrue(self.ok(files, json_changed=lambda p, keys: [])[0])
        self.assertEqual(repair.json_keys_changed('{"walmart_calls": {"per_day": 5000}, "x": 1}', '{"walmart_calls": {"per_day": 9000}, "x": 1}', ["walmart_calls", "alerts"]), ["walmart_calls"])
        self.assertEqual(repair.json_keys_changed('{"walmart_calls": 1, "x": 1}', '{"walmart_calls": 1, "x": 2}', ["walmart_calls"]), [])
        self.assertEqual(repair.json_keys_changed("{}", "not json", ["walmart_calls"]), ["walmart_calls"], "unreadable counts as changed")

    def test_too_large_or_binary_no_merge(self):
        self.assertFalse(self.ok([f("docs/a.md", 700, 0)])[0])
        self.assertFalse(self.ok([f(f"docs/{i}.md") for i in range(30)])[0])
        self.assertFalse(self.ok([{"path": "docs/shot.png", "added": None, "deleted": None, "status": "A"}])[0])
        self.assertFalse(self.ok([])[0])

    def test_a_bad_settings_file_cannot_loosen_the_limits(self):
        import tempfile
        from pathlib import Path
        with tempfile.TemporaryDirectory() as d:
            p = Path(d) / "repair.json"
            p.write_text(json.dumps({"max_attempts": 9, "owner_paths": "none", "enabled": "yes", "runs_per_month": -3, "auto_paths": ["**", 3]}))
            c = repair.config(p)
            self.assertEqual(c["max_attempts"], 2, "the owner's rule: stop after two")
            self.assertEqual(c["owner_paths"], repair.DEFAULTS["owner_paths"]); self.assertEqual(c["auto_paths"], repair.DEFAULTS["auto_paths"])
            self.assertFalse(c["enabled"]); self.assertEqual(c["runs_per_month"], repair.DEFAULTS["runs_per_month"])
            self.assertEqual(sorted(c["invalid"]), ["auto_paths", "enabled", "owner_paths", "runs_per_month"])
            self.assertFalse(repair.gate([f("docs/RUNBOOK.md")], GOOD, c)[0], "and while anything is unreadable nothing merges")
            p.write_text("not json")
            self.assertEqual(repair.config(p)["invalid"], ["the file"])

    def test_the_pull_request_description_is_where_the_root_cause_and_evidence_are_read(self):
        body = "## Root cause\nThe count was read as text.\nSo 10 < 9.\n\n## Evidence\n- crawler/crawl.py:120 compares strings\n- state/run.json shows total_pages \"10\"\n\n## What changed\nx\n\ncheck_after_hours: 12\n"
        r = repair.pr_report(body)
        self.assertEqual(r["root_cause"], "The count was read as text.\nSo 10 < 9.")
        self.assertEqual(len(r["evidence"]), 2); self.assertEqual(r["check_after_hours"], 12)
        self.assertEqual(repair.pr_report("no sections")["root_cause"], "")


class FakeHub(repair.Hub):
    """Answers the GitHub calls from a table and keeps what was sent."""

    def __init__(self, table):
        super().__init__(REPO, run=self._call)
        self.table, self.sent, self.asked, self.refuse_merges = table, [], [], 0

    def _call(self, args, stdin=None):
        method = args[args.index("-X") + 1] if "-X" in args else "GET"
        path = next(a for a in args if a.startswith("repos/"))[len(f"repos/{REPO}/"):]
        if method != "GET":
            self.sent.append((method, path, json.loads(stdin) if stdin else None))
            if path.endswith("/merge") and self.refuse_merges > 0:
                self.refuse_merges -= 1
                raise RuntimeError("HTTP 405: Base branch was modified")
            return json.dumps({"sha": "m" * 40}) if path.endswith("/merge") else "{}"
        q = dict(a.split("=", 1) for a in args[args.index("-f") + 1::2]) if "-f" in args else {}
        self.asked.append((path, q))
        for k, v in self.table.items():
            if path == k:
                if isinstance(v, dict) and "workflow_runs" in v:          # as GitHub does: only the runs that were asked for
                    v = {"workflow_runs": [r for r in v["workflow_runs"] if all(str(r.get(x, q[x])) == q[x] for x in ("head_sha", "event") if x in q)]}
                if isinstance(v, Exception):
                    raise v
                return v if isinstance(v, str) else json.dumps(v)
        raise RuntimeError(f"no answer for {path}")

    def records(self):
        return [json.loads(b["body"][len(repair.MARK):b["body"].index(" -->")]) for m, p, b in self.sent if m == "POST" and "/comments" in p]


def pr(n=70, branch="claude/repair-7-1", author="owner", body=None, **kw):
    body = body if body is not None else "## Root cause\n" + GOOD["root_cause"] + "\n\n## Evidence\n- " + GOOD["evidence"][0] + "\n\ncheck_after_hours: 6\n"
    return {"number": n, "state": "open", "title": "Fix the page count", "body": body, "draft": False, "user": {"login": author},
            "head": {"ref": branch, "sha": "h" * 40, "repo": {"full_name": REPO}}, "base": {"ref": "main", "sha": "b" * 40}, **kw}


def table(pull, files, tests="success", comments=None, run=None, alert="open"):
    run = {"status": "completed", "conclusion": tests, "head_sha": "h" * 40, "event": "pull_request", "head_branch": "claude/repair-7-1", **(run or {})}
    return {"pulls/70": pull, "issues/7/comments": comments if comments is not None else [bot({"state": "started", "attempt": 1}, 1)],
            "actions/workflows/tests.yml/runs": {"workflow_runs": [run]}, "issues/7": issue(state=alert),
            "pulls/70/files": files}


GOOD_FILES = [{"filename": "crawler/crawl.py", "status": "modified", "additions": 4, "deletions": 2, "patch": "@@"},
              {"filename": "tests/test_fix.py", "status": "added", "additions": 20, "deletions": 0, "patch": "@@ -0,0 +1 @@\n+        self.assertEqual(a, b)"}]
ENV = {"GITHUB_REPOSITORY": REPO, "GITHUB_REPOSITORY_OWNER": "owner"}


class Land(unittest.TestCase):
    def land(self, t, cfg=ON, refuse=0):
        hub = FakeHub(t)
        hub.refuse_merges = refuse
        return repair.land(70, hub, cfg, NOW, ENV, sleep=lambda s: None), hub

    def test_only_a_test_run_of_exactly_this_commit_and_pull_request_counts(self):
        for other in ({"head_sha": "x" * 40}, {"event": "workflow_dispatch"}, {"head_branch": "claude/other"}, {"status": "in_progress"}):
            out, hub = self.land(table(pr(), GOOD_FILES, run=other))
            self.assertEqual(out, "wait", other); self.assertEqual(hub.sent, [])
        out, hub = self.land(table(pr(), GOOD_FILES))
        self.assertIn(("actions/workflows/tests.yml/runs", {"head_sha": "h" * 40, "event": "pull_request", "per_page": "20"}), hub.asked)

    def test_switched_off_nothing_is_merged(self):
        out, hub = self.land(table(pr(), GOOD_FILES), cfg={**ON, "enabled": False})
        self.assertEqual(out, "skip"); self.assertEqual(hub.sent, [])

    def test_an_alert_that_cleared_meanwhile_leaves_the_fix_to_the_owner(self):
        out, hub = self.land(table(pr(), GOOD_FILES, alert="closed"))
        self.assertEqual(out, "pr"); self.assertFalse(any(p.endswith("/merge") for m, p, b in hub.sent))

    def test_a_protected_key_whose_file_cannot_be_read_counts_as_changed(self):
        files = [{"filename": "data/schedule.json", "status": "modified", "additions": 1, "deletions": 1, "patch": "@@"}]
        t = table(pr(), files)
        t["contents/data/schedule.json"] = RuntimeError("HTTP 500")
        out, hub = self.land(t)
        self.assertEqual(out, "pr"); self.assertIn("walmart_calls, alerts is the owner's to change", hub.sent[-1][2]["body"])
        t["contents/data/schedule.json"] = json.dumps({"walmart_calls": {"per_day": 5000}, "alerts": {}, "refresh": 1})
        self.assertEqual(self.land(t)[0], "merged", "the same file on both sides: no protected key changed")

    def test_a_momentary_refusal_of_the_merge_is_tried_again(self):
        out, hub = self.land(table(pr(), GOOD_FILES), refuse=2)
        self.assertEqual(out, "merged")
        out, hub = self.land(table(pr(), GOOD_FILES), refuse=3)
        self.assertEqual(out, "pr"); self.assertIn("GitHub refused the merge", hub.sent[-1][2]["body"])

    def test_a_branch_for_an_attempt_that_never_was_is_left_alone(self):
        out, hub = self.land(table(pr(branch="claude/repair-7-0"), GOOD_FILES))
        self.assertEqual(out, "skip")
        out, hub = self.land(table(pr(branch="claude/repair-7-1"), GOOD_FILES, comments=[]))
        self.assertEqual(out, "skip")

    def test_green_tests_and_an_allowed_change_are_merged_and_recorded(self):
        out, hub = self.land(table(pr(), GOOD_FILES))
        self.assertEqual(out, "merged")
        merge = next(b for m, p, b in hub.sent if p == "pulls/70/merge")
        self.assertEqual((merge["merge_method"], merge["sha"]), ("squash", "h" * 40), "exactly the commit that was tested")
        self.assertIn(f"{repair.TRAILER}: #7 attempt 1", merge["commit_message"])
        rec = hub.records()[-1]
        self.assertEqual((rec["state"], rec["attempt"], rec["pr"], rec["check_after_hours"]), ("merged", 1, 70, 6.0))
        self.assertTrue(any(p == "actions/workflows/tests.yml/dispatches" for m, p, b in hub.sent), "a merge with the workflow token starts nothing by itself")
        self.assertFalse(any("@" in (b or {}).get("body", "") for m, p, b in hub.sent if "/comments" in p), "nobody is mentioned for a merged fix")

    def test_red_tests_merge_nothing_and_say_nothing(self):
        out, hub = self.land(table(pr(), GOOD_FILES, tests="failure"))
        self.assertEqual(out, "red"); self.assertEqual(hub.sent, [])

    def test_a_change_to_what_is_the_owners_is_left_open_and_the_owner_is_mentioned(self):
        files = GOOD_FILES + [{"filename": "data/gates.json", "status": "modified", "additions": 1, "deletions": 1, "patch": "@@"}]
        out, hub = self.land(table(pr(), files))
        self.assertEqual(out, "pr")
        self.assertFalse(any(p.endswith("/merge") for m, p, b in hub.sent))
        text = next(b["body"] for m, p, b in hub.sent if p == "issues/7/comments")
        self.assertIn("@owner", text); self.assertIn("data/gates.json is not among the files a repair may change by itself", text)
        self.assertEqual(hub.records()[-1]["state"], "pr")

    def test_only_the_owners_own_repair_branch_in_this_repository_is_ever_landed(self):
        for bad in (pr(author="stranger"), pr(branch="claude/other"), pr(head={"ref": "claude/repair-7-1", "sha": "h" * 40, "repo": {"full_name": "fork/repo"}}),
                    pr(base={"ref": "release", "sha": "b" * 40}), pr(state="closed")):
            out, hub = self.land(table(bad, GOOD_FILES))
            self.assertEqual(out, "skip"); self.assertEqual(hub.sent, [])

    def test_a_pull_request_of_an_attempt_that_is_over_is_left_alone(self):
        done = [bot({"state": "started", "attempt": 1}, 9), bot({"state": "failed", "attempt": 1}, 8), bot({"state": "started", "attempt": 2}, 1)]
        out, hub = self.land(table(pr(), GOOD_FILES, comments=done))
        self.assertEqual(out, "skip"); self.assertEqual(hub.sent, [])

    def test_a_draft_or_a_description_without_evidence_goes_to_the_owner(self):
        self.assertEqual(self.land(table(pr(draft=True), GOOD_FILES))[0], "pr")
        self.assertEqual(self.land(table(pr(body="fixed it"), GOOD_FILES))[0], "pr")


class Result(unittest.TestCase):
    def run_result(self, body, author="owner"):
        hub = FakeHub({"issues/7/comments": [bot({"state": "started", "attempt": 1}, 1)]})
        return repair.result(7, {"user": {"login": author}, "body": body}, hub, ON, NOW, ENV), hub

    def test_needs_the_owner_becomes_one_mention_with_the_steps(self):
        body = repair.RESULT_MARK + json.dumps({"attempt": 1, "outcome": "needs_owner", "why": "The Anthropic credits are used up.", "steps": ["Open console", "Add credits"]}) + " -->"
        out, hub = self.run_result(body)
        self.assertEqual(out, "owner")
        text = hub.sent[-1][2]["body"]
        self.assertIn("@owner this needs you: The Anthropic credits are used up.", text); self.assertIn("1. Open console\n2. Add credits", text)

    def test_no_change_is_recorded_without_a_mention_and_counts_as_an_attempt(self):
        out, hub = self.run_result(repair.RESULT_MARK + json.dumps({"attempt": 1, "outcome": "no_change", "why": "It cleared at 04:10."}) + " -->")
        self.assertEqual(out, "no_change"); self.assertNotIn("@", hub.sent[-1][2]["body"])
        self.assertEqual(hub.records()[-1]["state"], "no_change")

    def test_anyone_elses_comment_or_another_attempt_is_ignored(self):
        body = repair.RESULT_MARK + json.dumps({"attempt": 1, "outcome": "no_change", "why": "x"}) + " -->"
        self.assertEqual(self.run_result(body, author="stranger")[0], "skip")
        self.assertEqual(self.run_result(body.replace('"attempt": 1', '"attempt": 2'))[0], "skip")
        self.assertEqual(self.run_result(body.replace('"attempt": 1', '"attempt": "1"'))[0], "skip")
        self.assertEqual(self.run_result(repair.RESULT_MARK + "[1] -->")[0], "skip")
        self.assertEqual(self.run_result("hello")[0], "skip")


class Plan(unittest.TestCase):
    def plan(self, comments=(), token="tok", status=200, cfg=ON):
        hub = FakeHub({"issues/7": issue(), "issues/7/comments": list(comments), "issues": [], "pulls": []})
        fired = []

        def post(req):
            fired.append((req.full_url, dict(req.header_items()), json.loads(req.data)))
            if status != 200:
                import urllib.error
                raise urllib.error.HTTPError(req.full_url, status, "no", {}, None)
            return 200, json.dumps({"claude_code_session_url": "https://example.invalid/s"})
        d = repair.plan(7, hub, cfg, NOW, {**ENV, **({"CLAUDE_ROUTINE_TOKEN": token} if token else {})}, post,
                        git=lambda *a, **k: "")
        return d, hub, fired

    def test_a_cut_off_session_is_recorded_as_not_counted_and_started_again_at_once(self):
        d, hub, fired = self.plan([bot({"state": "started", "attempt": 1}, 7)])
        self.assertEqual((d["action"], d["attempt"]), ("run", 1)); self.assertEqual(len(fired), 1)
        self.assertEqual([(r["state"], r["attempt"]) for r in hub.records()], [("lost", 1), ("started", 1)])
        self.assertIn("branch to use: claude/repair-7-1", fired[0][2]["text"])
        said = [b["body"] for m, p, b in hub.sent if m == "POST" and "/comments" in p][0]
        self.assertIn("not counted as an attempt", said); self.assertNotIn("@", said, "nobody is mentioned for it")

    def test_a_cut_off_session_does_not_count_toward_the_month(self):
        hub = FakeHub({"issues": [issue()], "issues/7/comments": [bot({"state": "started", "attempt": 1}, 30), bot({"state": "lost", "attempt": 1}, 24),
                                                                  bot({"state": "started", "attempt": 1}, 24)]})
        self.assertEqual(repair.month_runs(hub, NOW), 1)

    def test_an_attempt_starts_one_session_and_records_it(self):
        d, hub, fired = self.plan()
        self.assertEqual(d["action"], "run"); self.assertEqual(len(fired), 1)
        url, headers, body = fired[0]
        self.assertEqual(url, "https://api.anthropic.com/v1/claude_code/routines/trig_x/fire")
        self.assertEqual(headers["Authorization"], "Bearer tok")
        self.assertIn("alert issue: #7 [pipeline-failed] something", body["text"]); self.assertIn("branch to use: claude/repair-7-1", body["text"])
        self.assertEqual([(r["state"], r["attempt"]) for r in hub.records()], [("started", 1)])
        self.assertLess([p for m, p, b in hub.sent].index("issues/7/comments"), 1, "the record is written before the session is asked for")

    def test_without_the_token_the_owner_gets_the_phone_steps_once_and_no_attempt_is_used(self):
        d, hub, fired = self.plan(token=None)
        self.assertEqual((d["action"], d["why"]), ("mention", "token")); self.assertEqual(fired, [])
        text = hub.sent[-1][2]["body"]
        self.assertIn("@owner", text); self.assertIn("CLAUDE_ROUTINE_TOKEN", text); self.assertIn("Generate token", text)
        self.assertEqual([r["state"] for r in hub.records()], ["mention"])
        d, hub, _ = self.plan([bot({"state": "mention", "why": "token"}, 2)], token=None)
        self.assertEqual(d["action"], "wait"); self.assertEqual(hub.sent, [])

    def test_a_refused_token_is_the_owners_too_and_a_busy_service_just_waits(self):
        d, hub, _ = self.plan(status=401)
        self.assertEqual(d["why"], "token")
        self.assertEqual([r["state"] for r in hub.records()], ["started", "unstarted", "mention"])
        d, hub, _ = self.plan(status=503)
        self.assertEqual(d["action"], "wait"); self.assertEqual([r["state"] for r in hub.records()], ["started", "unstarted"])
        self.assertEqual(repair.state(hub.records(), NOW, ON)["attempts"], 0, "a refused start is not an attempt")

    def test_no_answer_counts_as_started_and_the_owner_is_not_asked_for_a_token(self):
        hub = FakeHub({"issues/7": issue(), "issues/7/comments": [], "issues": [], "pulls": []})

        def post(req):
            raise TimeoutError("timed out")
        d = repair.plan(7, hub, ON, NOW, {**ENV, "CLAUDE_ROUTINE_TOKEN": "tok"}, post, git=lambda *a, **k: "")
        self.assertEqual(d["action"], "run"); self.assertEqual([r["state"] for r in hub.records()], ["started"])

    def test_the_monthly_count_is_read_from_the_records(self):
        this, last = NOW.replace(day=2), NOW.replace(day=1) - timedelta(days=3)

        def at(t, e):
            return {"user": {"login": repair.BOT}, "created_at": t.isoformat(), "body": repair.marker({**e, "at": t.isoformat()})}
        hub = FakeHub({"issues": [issue(n=7), issue(n=8)],
                       "issues/7/comments": [at(last, {"state": "started", "attempt": 1}), at(this, {"state": "started", "attempt": 2})],
                       "issues/8/comments": [at(this, {"state": "started", "attempt": 1}), at(this, {"state": "unstarted", "attempt": 1}),
                                             at(this, {"state": "started", "attempt": 1}), at(this, {"state": "mention", "why": "token"})]})
        self.assertEqual(repair.month_runs(hub, NOW), 2)

    def test_a_revert_that_cannot_be_made_is_said_once_and_not_tried_again(self):
        hub = FakeHub({"issues/7/comments": []})
        calls = []

        def git(*a, check=True, **k):
            calls.append(a)
            if a[0] == "revert" and "--abort" not in a:
                raise RuntimeError("conflict")
            return "sha parent"
        ok = repair.revert(7, {"sha": "b" * 40, "why": "opened 4.0 h after", "of_issue": 3}, hub, ON, ENV, git)
        self.assertFalse(ok); self.assertIn(("revert", "--abort"), calls); self.assertNotIn("push", [c[0] for c in calls])
        self.assertEqual([r["state"] for r in hub.records()], ["revert_failed"]); self.assertIn("@owner", hub.sent[-1][2]["body"])

    def test_a_revert_is_recorded_on_both_alerts_and_counts_against_the_fix_that_was_taken_back(self):
        hub = FakeHub({"issues/3/comments": [bot({"state": "started", "attempt": 1}, 9), bot({"state": "merged", "attempt": 1, "sha": "b" * 40}, 5)]})
        ok = repair.revert(7, {"sha": "b" * 40, "why": "opened 4.0 h after", "of_issue": 3}, hub, ON, ENV,
                           lambda *a, **k: "crawler/ci.py\n" if a[0] == "diff" else "sha parent")
        self.assertTrue(ok)
        posts = [(p, b) for m, p, b in hub.sent]
        self.assertEqual([p for p, b in posts], ["issues/7/comments", "issues/3/comments", "actions/workflows/repair.yml/dispatches", "actions/workflows/tests.yml/dispatches"])
        rec = json.loads(posts[1][1]["body"][len(repair.MARK):posts[1][1]["body"].index(" -->")])
        self.assertEqual((rec["state"], rec["attempt"]), ("reverted", 1))

    def test_switched_off_no_session_is_started(self):
        d, hub, fired = self.plan(cfg={**ON, "enabled": False})
        self.assertEqual((d["action"], d["why"]), ("none", "off")); self.assertEqual(fired, []); self.assertEqual(hub.sent, [])

    def test_the_token_steps_are_given_once_not_on_every_open_alert(self):
        other = issue("gates-hold", n=8)
        hub = FakeHub({"issues/7": issue(), "issues/7/comments": [], "issues": [issue(), other], "pulls": [],
                       "issues/8/comments": [bot({"state": "mention", "why": "token"}, 30)]})
        d = repair.plan(7, hub, ON, NOW, ENV, lambda req: (200, "{}"), git=lambda *a, **k: "")
        self.assertEqual(d["action"], "wait"); self.assertEqual(hub.sent, [])


class Weekly(unittest.TestCase):
    def test_calls_above_the_limit_on_any_day_count_the_pipeline_and_the_worker_together(self):
        pipeline = {"2026-12-21": {"total": 4400, "crawl": 4400}, "2026-12-22": {"total": 5163}, "2026-12-10": {"total": 9000}}
        worker = {"2026-12-21": 700, "2026-12-22": 40}
        over = repair.calls_over(pipeline, worker, 5000, 8, NOW)
        self.assertEqual(over, [("2026-12-21", 4400, 700, 5100), ("2026-12-22", 5163, 40, 5203)], "the 10th is outside the eight days")
        edge = {"2026-12-15": {"total": 9000}, "2026-12-16": {"total": 9000}}
        self.assertEqual([d[0] for d in repair.calls_over(edge, {}, 5000, 8, NOW)], ["2026-12-16"], "eight calendar days, today included: no day is reported by two weekly looks")
        self.assertEqual(repair.calls_over({"2026-12-22": {"total": 4500}}, {"2026-12-22": 500}, 5000, 8, NOW), [], "at the limit is not above it")
        self.assertEqual(repair.calls_over(pipeline, None, 5000, 8, NOW), [("2026-12-22", 5163, None, 5163)], "the Worker's count unknown")

    def test_a_pipeline_that_has_stopped_entirely(self):
        self.assertIsNone(repair.stopped("active", iso(1), NOW, 6))
        self.assertIn("switched off", repair.stopped("disabled_manually", iso(1), NOW, 6))
        self.assertIn("no pipeline run has started for 9 hours", repair.stopped("active", iso(9), NOW, 6))
        self.assertIn("no run on record", repair.stopped("active", None, NOW, 6))

    def stopped_hub(self, state, runs):
        answers = iter(runs)
        hub = FakeHub({"actions/workflows/pipeline.yml": {"state": state}})
        call = hub._call

        def run(args, stdin=None):
            if any("pipeline.yml/runs" in a for a in args):
                return json.dumps({"workflow_runs": [{"created_at": next(answers)}]})
            return call(args, stdin)
        hub._run = run
        return hub

    def test_a_stopped_pipeline_is_started_first_and_is_an_alert_only_when_that_does_not_take(self):
        import tempfile
        from pathlib import Path
        w = CFG["watch"]
        with tempfile.TemporaryDirectory() as d:
            hub = self.stopped_hub("active", [iso(9), iso(0)])
            self.assertEqual(repair._watch_stopped(hub, w, NOW, Path(d), lambda s: None), "clear")
            self.assertEqual([p for m, p, b in hub.sent], ["actions/workflows/pipeline.yml/dispatches"])
            hub = self.stopped_hub("active", [iso(9), iso(9)])
            self.assertEqual(repair._watch_stopped(hub, w, NOW, Path(d), lambda s: None), "alert")
            self.assertIn("started a run", (Path(d) / "pipeline-stopped.md").read_text())

    def test_a_pipeline_a_person_switched_off_is_never_switched_back_on(self):
        import tempfile
        from pathlib import Path
        with tempfile.TemporaryDirectory() as d:
            hub = self.stopped_hub("disabled_manually", [iso(1), iso(1)])
            self.assertEqual(repair._watch_stopped(hub, CFG["watch"], NOW, Path(d), lambda s: None), "alert")
            self.assertEqual(hub.sent, [], "neither enabled nor started")
            self.assertIn("switched off by a person", (Path(d) / "pipeline-stopped.md").read_text())

    def test_the_daily_follow_up_starts_what_is_due_and_nothing_else(self):
        waiting = issue("gates-hold", n=8)
        hub = FakeHub({"issues": [issue(), waiting], "issues/7/comments": [], "issues/8/comments": [bot({"state": "started", "attempt": 1}, 1)], "pulls": []})
        res = repair.watch(False, hub, ON, NOW, ENV)
        self.assertEqual(res["started"], [7])
        self.assertEqual([(p, b["inputs"]) for m, p, b in hub.sent], [("actions/workflows/repair.yml/dispatches", {"issue": "7"})])

    def test_the_follow_up_starts_a_cut_off_session_again(self):
        hub = FakeHub({"issues": [issue()], "issues/7/comments": [bot({"state": "started", "attempt": 1}, 7)], "pulls": []})
        self.assertEqual(repair.watch(False, hub, ON, NOW, ENV)["started"], [7])
        tried = FakeHub({"issues": [issue()], "issues/7/comments": [bot({"state": "started", "attempt": 1}, 7)],
                         "pulls": [pr(branch="claude/repair-7-1", state="closed")]})
        self.assertEqual(repair.watch(False, tried, ON, NOW, ENV)["started"], [7], "its pull request never passed: attempt 2 is due")


if __name__ == "__main__":
    unittest.main()
