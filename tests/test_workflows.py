"""Workflow settings that a mistake would break silently: the deploy's inputs and the test workflow's token."""
import re
import unittest
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
try:
    import yaml
except ImportError:  # pragma: no cover - tests.yml installs pyyaml
    yaml = None


def _load(name):
    d = yaml.safe_load((REPO / ".github" / "workflows" / name).read_text())
    return d, d.get("on", d.get(True))   # pyyaml reads the bare key `on` as True


@unittest.skipUnless(yaml, "needs pyyaml")
class Workflows(unittest.TestCase):
    def test_every_data_file_the_pack_builder_reads_triggers_and_keys_a_deploy(self):
        # audit F-W11-01 (2026-10-21): a change to data/brands.json or data/store.json changes the pack, so it must
        # start a deploy and change the build key, or phones keep the old brand list until an unrelated change
        src = (REPO / "app" / "tools" / "build-db.mjs").read_text()
        files = sorted(set(re.findall(r'path\.join\(APP, "\.\.", "data", "([\w.-]+)"\)', src)))
        self.assertIn("brands.json", files)
        d, on = _load("deploy-app.yml")
        paths = on["push"]["paths"]
        key = next(s["run"] for s in d["jobs"]["build-deploy"]["steps"] if s.get("id") == "code")
        for f in files:
            self.assertIn(f"data/{f}", paths, f"data/{f} is read by build-db.mjs but does not trigger deploy-app")
            self.assertIn(f"HEAD:data/{f}", key, f"data/{f} is read by build-db.mjs but is not in the deploy build key")

    def test_only_the_report_job_can_write_issues(self):
        # audit F-W11-11: the jobs that run pip and npm installs get a read-only token
        d, _ = _load("tests.yml")
        self.assertNotIn("issues", d.get("permissions", {}))
        # actions: write since 2026-12-22: a new alert starts the automatic repair (owner's decision of that date)
        self.assertEqual(d["jobs"]["report"].get("permissions"), {"contents": "read", "issues": "write", "actions": "write"})
        for name, job in d["jobs"].items():
            if name != "report":
                self.assertNotEqual((job.get("permissions") or {}).get("issues"), "write", name)

    def test_the_pipeline_reminds_about_old_alerts_without_being_able_to_fail_on_it(self):
        # 2026-12-22: issue #51 sat for two months; an alert open for a week is said again (crawler/alerts.py)
        d, _ = _load("pipeline.yml")
        steps = d["jobs"]["run"]["steps"]
        step = next(s for s in steps if "crawler.alerts remind" in str(s.get("run")))
        self.assertTrue(step.get("continue-on-error")); self.assertIn("always()", step["if"]); self.assertIn("env.PLAN == 'continue'", step["if"])
        names = [s.get("name") for s in steps]
        self.assertLess(names.index("Resolve cleared alerts"), names.index(step["name"]), "an alert that just cleared is closed first")
        self.assertEqual(d["permissions"].get("issues"), "write")

    def test_the_repair_workflow_never_runs_a_pull_requests_own_code_and_holds_no_paid_key(self):
        # owner, 2026-12-22: the repair costs no money, and what may merge is decided by the code on main
        d, _ = _load("repair.yml")
        text = (REPO / ".github/workflows/repair.yml").read_text()
        self.assertEqual(d["permissions"], {"contents": "read"})
        self.assertNotIn("ANTHROPIC_API_KEY", text, "no paid API key: the session runs on the owner's Claude plan")
        self.assertNotIn("pull_request_target", text)
        land = d["jobs"]["land"]
        self.assertIn("github.event.workflow_run.head_repository.full_name == github.repository", land["if"])
        self.assertIn("startsWith(github.event.workflow_run.head_branch, 'claude/repair-')", land["if"])
        for job in d["jobs"].values():
            for st in job["steps"]:
                if str(st.get("uses", "")).startswith("actions/checkout"):
                    self.assertIn((st.get("with") or {}).get("ref", "main"), ("main",), "only main is ever checked out")
                self.assertNotIn("${{ github.event", str(st.get("run", "")), "event text reaches the shell through env only")
        self.assertIn("github.event.comment.user.login == github.repository_owner", d["jobs"]["result"]["if"])
        self.assertEqual(d["jobs"]["plan"]["concurrency"], {"group": "repair-${{ inputs.issue }}", "cancel-in-progress": False},
                         "never two for the same problem")

    def test_alerts_start_the_repair_and_every_job_that_raises_one_may(self):
        action = (REPO / ".github/actions/alert/action.yml").read_text()
        self.assertIn('gh workflow run repair.yml -R "$REPO" -f issue="$1"', action)
        self.assertEqual(action.count('repair "'), 2, "on a new alert and on a changed one, not on every unchanged run")
        for name, job in (("pipeline.yml", None), ("deploy-app.yml", None), ("tests.yml", "report"), ("watch.yml", "watch")):
            d, _ = _load(name)
            perms = d["jobs"][job]["permissions"] if job else d["permissions"]
            self.assertEqual(perms.get("actions"), "write", name)

    def test_the_watch_runs_daily_and_weekly_with_no_ai_and_keepalive_backs_it_up(self):
        d, on = _load("watch.yml")
        text = (REPO / ".github/workflows/watch.yml").read_text()
        self.assertEqual([c["cron"] for c in on["schedule"]], ["38 9 * * *", "52 10 * * 1"])
        self.assertIn("github.event.schedule == '52 10 * * 1'", text)
        for word in ("ANTHROPIC", "CLAUDE_", "secrets."):
            self.assertNotIn(word, text, "a plain check: no key, no AI, it costs nothing")
        keep = (REPO / ".github/workflows/keepalive.yml").read_text()
        self.assertIn("gh workflow run watch.yml", keep); self.assertIn("tests.yml watch.yml; do", keep)

    def test_the_test_suites_can_be_started_on_main_after_a_merge_made_with_the_workflow_token(self):
        d, on = _load("tests.yml")
        self.assertIn("workflow_dispatch", on)
        self.assertIn("github.event_name != 'pull_request'", d["jobs"]["report"]["if"])

    def test_a_cancelled_test_run_on_main_is_not_a_failed_one(self):
        # 2026-12-22, issue #65: a merge cancelled the suite that was running on main and the report job called that a failure
        d, _ = _load("tests.yml")
        steps = {s["name"]: s for s in d["jobs"]["report"]["steps"] if s.get("name")}
        alert, resolve = steps["Alert tests-failed"]["if"], steps["Resolve tests-failed"]["if"]
        self.assertNotIn("!= 'success'", alert, "cancelled or skipped is not success, and not a failure either")
        self.assertEqual(alert.count("== 'failure'"), 3)
        self.assertEqual(resolve.count("== 'success'"), 3, "only a green run closes the alert")
        self.assertTrue(d["concurrency"]["cancel-in-progress"], "runs on main still replace each other")

    def test_the_peek_reads_the_call_ledger_so_a_full_day_costs_no_checkout(self):
        # 2026-12-22: Walmart's daily call limit (crawler/quota.py); the peek stops a run that has no room for its calls
        d, _ = _load("pipeline.yml")
        peek = next(s for s in d["jobs"]["run"]["steps"] if s.get("id") == "peek")
        self.assertIn("state/calls.json", peek["run"])


if __name__ == "__main__":
    unittest.main()
