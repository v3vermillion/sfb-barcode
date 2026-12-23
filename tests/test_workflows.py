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
        self.assertEqual([c["cron"] for c in on["schedule"]], ["38 3,9,15,21 * * *", "52 10 * * 1"])
        self.assertIn("github.event.schedule == '52 10 * * 1'", text)
        for word in ("ANTHROPIC", "CLAUDE_", "secrets."):
            self.assertNotIn(word, text, "a plain check: no key, no AI, it costs nothing")
        keep = (REPO / ".github/workflows/keepalive.yml").read_text()
        self.assertIn("gh workflow run watch.yml", keep); self.assertIn("watch.yml repair.yml; do", keep)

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

    # 2026-12-22, "nobody should have to answer alerts": a failure is repeated before anything is said
    def test_a_failed_run_is_run_again_once_before_anyone_hears_of_it(self):
        d, on = _load("retry.yml")
        names = {n: _load(n)[0]["name"] for n in ("pipeline.yml", "tests.yml", "deploy-app.yml")}
        self.assertEqual(sorted(on["workflow_run"]["workflows"]), sorted(names.values()), "workflow_run matches on the workflow's name")
        self.assertEqual(on["workflow_run"]["types"], ["completed"]); self.assertNotIn("schedule", on)
        self.assertEqual(d["permissions"], {"contents": "read", "actions": "write", "issues": "write"})
        job = d["jobs"]["rerun"]
        cond = " ".join(job["if"].split())
        self.assertIn("github.event.workflow_run.conclusion == 'failure'", cond, "a cancelled run is not a failed one")
        self.assertIn("github.event.workflow_run.run_attempt == 1", cond, "once: the second attempt is never run a third time")
        self.assertIn("github.event.workflow_run.event != 'pull_request'", cond)
        rerun = next(st for st in job["steps"] if st.get("id") == "rerun")
        self.assertIn('gh run rerun "$RUN_ID" --failed', rerun["run"])
        alert = next(st for st in job["steps"] if str(st.get("uses", "")).endswith("actions/alert"))
        self.assertEqual(alert["if"], "steps.rerun.outputs.started != 'true'", "a failure that cannot be repeated is still said")
        for key in ("pipeline-failed", "tests-failed", "deploy-failed"):
            self.assertIn(f"'{key}'", alert["with"]["key"])

    def test_failure_alerts_wait_for_the_second_attempt(self):
        d, _ = _load("pipeline.yml")
        steps = {st["name"]: st for st in d["jobs"]["run"]["steps"] if st.get("name")}
        self.assertEqual(steps["Alert on failure"]["if"], "failure() && github.run_attempt > 1")
        d, _ = _load("tests.yml")
        alert = next(st for st in d["jobs"]["report"]["steps"] if st.get("name") == "Alert tests-failed")["if"]
        self.assertTrue(alert.startswith("github.run_attempt > 1 && ("), alert)
        d, _ = _load("deploy-app.yml")
        steps = [st for st in d["jobs"]["build-deploy"]["steps"] if str(st.get("uses", "")).endswith("actions/alert")]
        opened = {st["with"]["key"]: st["if"] for st in steps if st["with"].get("mode", "open") == "open" and st["with"]["key"] != "search-gold"}
        self.assertEqual(set(opened), {"cloudflare-token", "deploy-mismatch", "deploy-failed"})
        self.assertIn("github.run_attempt > 1", opened["deploy-mismatch"]); self.assertIn("github.run_attempt > 1", opened["deploy-failed"])
        self.assertIn("steps.deploy.outputs.token != 'bad'", opened["deploy-failed"])
        # the exception: a token only the owner can renew is said at once, since running again cannot help
        self.assertEqual(opened["cloudflare-token"], "failure() && steps.deploy.outputs.token == 'bad'")
        closed = {st["with"]["key"]: st["if"] for st in steps if st["with"].get("mode") == "resolve"}
        self.assertIn("cloudflare-token", closed); self.assertIn("success()", closed["cloudflare-token"])

    def test_the_deploy_step_tells_a_bad_token_from_any_other_failure(self):
        d, _ = _load("deploy-app.yml")
        run = next(st for st in d["jobs"]["build-deploy"]["steps"] if st.get("id") == "deploy")["run"]
        self.assertLess(run.index('echo "token=bad"'), run.index("npx --yes wrangler@4 deploy"), "missing secrets: before wrangler runs")
        self.assertIn("PIPESTATUS[0]", run, "the step fails with wrangler's own status, not tee's")
        for words in ("Authentication error", "Invalid API Token"):
            self.assertIn(words, run)

    def test_missing_walmart_secrets_never_fail_a_pipeline_run(self):
        # they used to stop every run at "Check secrets" and open [pipeline-failed] every 30 minutes; now the Walmart jobs
        # wait, the others go on, and crawler/ci.py opens the owner's [walmart-key] (tests/test_ci.py NobodyIsNeeded)
        d, _ = _load("pipeline.yml")
        steps = d["jobs"]["run"]["steps"]
        check = next(st for st in steps if st.get("name") == "Check secrets")["run"]
        self.assertNotIn("exit 1", check); self.assertIn("::warning::", check)
        peek = next(st for st in steps if st.get("id") == "peek")
        self.assertIn("state/health.json", peek["run"], "the peek reads the health record without a checkout")
        collect = next(st for st in steps if st.get("id") == "result")
        code = "\n".join(l for l in collect["run"].splitlines() if not l.lstrip().startswith("#"))
        self.assertNotIn("pipeline-failed", code, "crawler/ci.py closes it, when no job is left failing")

    def run_step(self, workflow, step_name, gh_script, env=None):
        """Run one `run:` step of a workflow under bash with `gh` replaced by a script; returns (exit, output, GITHUB_OUTPUT, gh calls)."""
        import os, subprocess, tempfile
        d, _ = _load(workflow)
        step = next(st for job in d["jobs"].values() for st in job["steps"] if st.get("name") == step_name)
        with tempfile.TemporaryDirectory() as tmp:
            t = Path(tmp)
            (t / "bin").mkdir()
            gh = t / "bin" / "gh"
            gh.write_text("#!/bin/bash\necho \"$*\" >> \"$GH_LOG\"\n" + gh_script)
            gh.chmod(0o755)
            out, log = t / "out", t / "log"
            out.write_text(""); log.write_text("")
            e = {**os.environ, "PATH": f"{t / 'bin'}:{os.environ['PATH']}", "GITHUB_OUTPUT": str(out), "GH_LOG": str(log),
                 "GITHUB_REPOSITORY": "someone/some-repo", **{k: str(v) for k, v in (step.get("env") or {}).items()}, **(env or {})}
            r = subprocess.run(["bash", "-e", "-o", "pipefail", "-c", step["run"]], env=e, capture_output=True, text=True, timeout=60)
            return r.returncode, r.stdout + r.stderr, out.read_text(), log.read_text().splitlines()

    def test_keepalive_never_switches_on_a_workflow_a_person_switched_off(self):
        # until 2026-12-22 the weekly keepalive enabled every disabled workflow, so a pipeline switched off on purpose
        # came back within a week. Only GitHub's own 60-day switch-off is undone.
        gh = """case "$*" in
          *workflows/pipeline.yml*enable*|*workflows/tests.yml*enable*) exit 0 ;;
          *workflows/pipeline.yml*) echo disabled_manually ;;
          *workflows/tests.yml*) echo disabled_inactivity ;;
          *workflows/retry.yml*) exit 1 ;;
          *) echo active ;;
        esac"""
        code, text, out, calls = self.run_step("keepalive.yml", "Re-enable workflows GitHub disabled for inactivity", gh)
        self.assertEqual(code, 0, text)
        enabled = [c for c in calls if c.endswith("/enable")]
        self.assertEqual(enabled, ["api -X PUT repos/someone/some-repo/actions/workflows/tests.yml/enable"])
        self.assertIn("pipeline.yml: switched off by a person; left off", text); self.assertIn("tests.yml: was disabled for inactivity, enabled again", text)
        self.assertEqual(out.strip(), "pipeline=disabled_manually")
        d, on = _load("keepalive.yml")
        kick = next(st for st in d["jobs"]["keepalive"]["steps"] if st.get("name") == "Start the pipeline when it has not run for six hours")
        self.assertEqual(kick["if"], "steps.enable.outputs.pipeline == 'active'"); self.assertTrue(kick["continue-on-error"])
        self.assertEqual(on["schedule"], [{"cron": "23 5 * * 1"}], "the cron line is unchanged")
        # disabled for inactivity and enabled again: it counts as active for the next step
        gh2 = gh.replace("*workflows/pipeline.yml*) echo disabled_manually ;;", "*workflows/pipeline.yml*) echo disabled_inactivity ;;")
        _, _, out, _ = self.run_step("keepalive.yml", "Re-enable workflows GitHub disabled for inactivity", gh2)
        self.assertEqual(out.strip(), "pipeline=active")

    def test_keepalive_starts_the_pipeline_only_when_it_has_been_idle_six_hours(self):
        import subprocess
        name = "Start the pipeline when it has not run for six hours"
        # the step reads the machine's clock through `date`, so the test does too (tests/later_clock.py moves Python's only)
        ago = lambda h: subprocess.run(["date", "-u", "-d", f"{h} hours ago", "+%Y-%m-%dT%H:%M:%SZ"], capture_output=True, text=True).stdout.strip()
        started = lambda calls: [c for c in calls if c.startswith("workflow run")]
        gh = lambda last: f"""case "$*" in api*) echo "{last}" ;; esac"""
        code, text, _, calls = self.run_step("keepalive.yml", name, gh(ago(1)))
        self.assertEqual((code, started(calls)), (0, [])); self.assertIn("nothing to do", text)
        code, text, _, calls = self.run_step("keepalive.yml", name, gh(ago(7)))
        self.assertEqual(code, 0, text)
        self.assertEqual(started(calls), ["workflow run pipeline.yml -R someone/some-repo -f plan=continue"])
        code, _, _, calls = self.run_step("keepalive.yml", name, gh(""))               # never ran: start one
        self.assertEqual((code, len(started(calls))), (0, 1))
        code, text, _, calls = self.run_step("keepalive.yml", name, "exit 1")            # the runs cannot be listed: do nothing
        self.assertEqual((code, started(calls)), (0, [])); self.assertIn("could not list pipeline runs", text)


if __name__ == "__main__":
    unittest.main()
