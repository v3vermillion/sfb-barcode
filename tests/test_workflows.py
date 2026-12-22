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
        self.assertEqual(d["jobs"]["report"].get("permissions"), {"contents": "read", "issues": "write"})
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
