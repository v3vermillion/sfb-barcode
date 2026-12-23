"""The automatic repair: what decides, what may merge, and the record of every attempt.

Owner, 2026-12-22: "the app runs itself. When something goes wrong, Claude Code is started automatically, finds the
cause, fixes it fully and confirms it's resolved. I never get summaries. I hear about it only when something needs me
personally: money, a credential only I can create, a Walmart decision, or a fix it isn't allowed to merge on its own."
And: "I don't want to spend money for the automated self check/fix system."

So nothing here costs money. GitHub Actions is free for this public repository, and Claude Code runs as a session on the
owner's Claude plan (a scheduled task with an API trigger, started by one HTTPS request from .github/workflows/repair.yml).
The session investigates, opens a pull request from a `claude/repair-<issue>-<attempt>` branch, or says in a comment
that the problem is the owner's or needs no change. It never merges. This module is everything else, and it runs
without AI:

    plan      decide what happens for an alert issue: start an attempt, wait, revert a repair that made things worse,
              or mention the owner (their kind of problem, switched off, two attempts failed, the monthly cap, no token)
    land      when the test suites have finished on a repair pull request: merge it if gate() allows, otherwise
              leave it and mention the owner
    result    turn the session's "needs the owner" / "no change needed" comment into the record and the mention
    watch     the no-AI follow-up: start what was missed or is overdue; weekly: Walmart calls above the limit on any
              day, and a pipeline that has stopped entirely
    gate      print the merge decision for the working tree against a base (for a person or a test)

The record is kept on the alert issue itself, as comments by github-actions[bot] that start with MARK and carry one
JSON object; comments by anyone else are never read as the record (the repository is public, anyone may comment).
Settings: data/repair.json. Pure decisions: ledger(), state(), decide(), gate(), pr_report(), calls_over(), stopped().
"""
import argparse
import fnmatch
import json
import os
import re
import subprocess
import sys
import time
import urllib.error
import urllib.request
from datetime import datetime, timedelta, timezone
from pathlib import Path

from . import alerts

ROOT = Path(__file__).resolve().parent.parent
SETTINGS = ROOT / "data" / "repair.json"
BOT = "github-actions[bot]"
MARK = "<!-- sfb-repair "
TRAILER = "Repair-Issue"                       # commit trailer on a merged repair: "Repair-Issue: #123 attempt 1"
REVERT_TRAILER = "Repair-Reverts"
WORKFLOW = "repair.yml"
RESULT_MARK = "<!-- sfb-repair-result "       # the session's comment when it opens no pull request
BRANCH = re.compile(r"^claude/repair-(\d+)-(\d+)$")
FIRE_URL = "https://api.anthropic.com/v1/claude_code/routines/{id}/fire"
DEFAULTS = {
    "enabled": False, "routine_id": "", "max_attempts": 2, "runs_per_month": 20,
    "stale_hours": 6, "lost_max": 8, "lost_wait_hours": 24, "check_after_hours": 48, "check_after_hours_max": 336, "revert_window_hours": 72,
    "worse_kinds": ["tests-failed", "pipeline-failed", "deploy-failed", "deploy-mismatch", "search-gold"],
    # kinds whose condition is only looked at again after days: a fix or a "no change" is not judged before this many hours
    "slow_kinds": {"gates-hold": 240, "crawl-truncated": 240, "calls-over-limit": 192, "pipeline-stopped": 192, "stale-prices": 72, "review-junk": 48},
    "max_files": 25, "max_lines": 600,
    # the only files a repair may change by itself (`*` stays inside one folder); everything else goes to the owner
    "auto_paths": ["crawler/*.py", "app/public/js/*.js", "tests/test_*.py", "app/tests/*.test.mjs", "docs/*.md", "data/schedule.json"],
    # and of those, never these
    "owner_paths": ["crawler/qa.py", "crawler/review.py", "crawler/planreview.py", "crawler/quota.py", "crawler/repair.py", "crawler/alerts.py", "crawler/wm.py"],
    "owner_json_keys": {"data/schedule.json": ["walmart_calls", "alerts"]},
    "test_paths": ["tests/**", "app/tests/**"], "code_paths": ["crawler/**", "app/public/js/**"],
    # a new test file with one of these in it could switch tests off: it goes to the owner
    "test_banned": [r"(?i)skip", r"load_tests", r"exit\s*\(", r"sys\.modules", r"\.only\b", r"TestCase\.\w+\s*=", r"setattr\s*\(",
                    r"\bmock\.patch\.object\(\s*unittest", r"process\.on\(", r"__import__", r"importlib"],
    "watch": {"calls_per_day": 5000, "days": 8, "stopped_hours": 6, "worker_calls_url": ""},
}
# alert kinds a person has to answer (money, a credential only the owner can create, a Walmart decision): no attempt
# is spent on them. crawler/alerts.py owns the list when it has one.
def needs_owner(key):
    """Money, a credential only the owner can create, a Walmart decision: crawler/alerts.py KINDS says which."""
    return alerts.needs_owner(key)


def config(path=None):
    """data/repair.json over the defaults. A value of the wrong type keeps the default and is listed in cfg["invalid"]:
    while anything is listed nothing merges by itself and no session starts, so a bad edit can only stop the repair."""
    cfg = json.loads(json.dumps(DEFAULTS))
    cfg["invalid"] = []
    try:
        raw = json.loads((path or SETTINGS).read_text())
    except (OSError, ValueError):
        raw = None
    if not isinstance(raw, dict):
        cfg["invalid"].append("the file")
        raw = {}
    for k, d in DEFAULTS.items():
        if k not in raw:
            continue
        v = raw[k]
        if k == "watch":
            ok = isinstance(v, dict) and all(isinstance(v.get(wk, wd), type(wd)) and not isinstance(v.get(wk, wd), bool) for wk, wd in d.items())
            if ok:
                cfg["watch"].update({wk: v[wk] for wk in d if wk in v})
        elif isinstance(d, bool):
            ok = isinstance(v, bool)
        elif isinstance(d, (int, float)):
            ok = isinstance(v, (int, float)) and not isinstance(v, bool) and v >= 0
        elif isinstance(d, str):
            ok = isinstance(v, str)
        elif isinstance(d, list):
            ok = isinstance(v, list) and all(isinstance(x, str) and x for x in v)
        elif k == "slow_kinds":
            ok = isinstance(v, dict) and all(isinstance(x, (int, float)) and not isinstance(x, bool) for x in v.values())
        else:
            ok = isinstance(v, dict) and all(isinstance(x, list) and all(isinstance(y, str) for y in x) for x in v.values())
        if not ok:
            cfg["invalid"].append(k)
        elif k != "watch":
            cfg[k] = v
    for pat in cfg["test_banned"]:
        try:
            re.compile(pat)
        except re.error:
            cfg["invalid"].append("test_banned")
            cfg["test_banned"] = list(DEFAULTS["test_banned"])
            break
    cfg["max_attempts"] = int(min(cfg["max_attempts"], 2)) or 1          # the owner's rule: stop after two
    if cfg["invalid"]:
        cfg["enabled"] = False
    return cfg


def _ts(s):
    try:
        dt = datetime.fromisoformat(str(s).replace("Z", "+00:00"))
        return dt if dt.tzinfo else dt.replace(tzinfo=timezone.utc)
    except (TypeError, ValueError):
        return None


def _iso(dt):
    return dt.astimezone(timezone.utc).isoformat(timespec="seconds").replace("+00:00", "Z")


def _now():
    return datetime.now(timezone.utc)


# ------------------------------------------------------------------ the record
def marker(entry, text=""):
    """A record comment: the JSON on the first line (hidden on GitHub), then one plain sentence for a reader."""
    data = json.dumps(entry, sort_keys=True, separators=(",", ":")).replace("<", "\\u003c").replace(">", "\\u003e")
    return MARK + data + " -->\n" + text.strip()


def ledger(comments):
    """The record entries, oldest first, from the bot's own comments only."""
    out = []
    for c in comments or []:
        if not isinstance(c, dict) or ((c.get("user") or {}).get("login")) != BOT:
            continue
        body = str(c.get("body") or "")
        if not body.startswith(MARK):
            continue
        try:
            e = json.loads(body[len(MARK):body.index(" -->")])
        except ValueError:
            continue
        if isinstance(e, dict) and isinstance(e.get("state"), str):
            e.setdefault("at", c.get("created_at"))
            out.append(e)
    return out


def state(entries, now, cfg, prs=None, key=None, tried=None):
    """What the record says about a problem. `prs`: {number: "open" | "merged" | "closed"} for pull requests it names.
    `tried`: the attempt numbers that opened a pull request (None: not known: every silent end counts as failed).

    failed       attempts that are over without fixing it (failed, reverted, crashed, a pull request the owner closed,
                 a fix or a "nothing to change" the alert outlived)
    busy         an attempt is running now (started less than stale_hours ago)
    cut          the attempt whose session ended without a pull request or a word: it was cut off, most likely by the
                 Claude plan's usage limit (owner, 2026-12-22: that is not an attempt; wait for the reset and try
                 again). `lost`/`lost_at`: how many sessions of this alert ended so, and when the last was recorded;
                 past lost_max the next one counts as failed, since a limit resets within a week
    waiting      "owner" (a pull request or a question is with the owner) or "check" (a merged fix, or a "nothing to
                 change", has not had its time: check_after_hours, and for a kind in slow_kinds at least its hours)
    """
    prs = prs or {}
    last = {}
    for e in entries:
        if isinstance(e.get("attempt"), int) and e["attempt"] > 0:
            if e["state"] in ("unstarted", "lost"):
                last.pop(e["attempt"], None)                  # refused before it began, or cut off: not an attempt
            else:
                last[e["attempt"]] = e
    floor = float((cfg.get("slow_kinds") or {}).get(key, 0))
    failed, busy, waiting, merged, cut = 0, False, None, None, None
    lost = [e for e in entries if e["state"] == "lost"]

    def had_its_time(e, at):
        hours = min(max(float(e.get("check_after_hours") or cfg["check_after_hours"]), floor), max(cfg["check_after_hours_max"], floor))
        return now - at >= timedelta(hours=hours)

    for n, e in sorted(last.items()):
        st, at = e["state"], _ts(e.get("at")) or now
        if st == "started":
            if now - at < timedelta(hours=cfg["stale_hours"]):
                busy = True
            elif tried is not None and n not in tried and len(lost) < cfg["lost_max"]:
                cut = n                                       # no pull request, no word: cut off, not an attempt
            else:
                failed += 1                                   # its pull request never passed, or it keeps dying
        elif st in ("failed", "reverted"):
            failed += 1
        elif st == "pr":
            ps = prs.get(e.get("pr"))
            if ps == "closed":
                failed += 1
            elif ps != "merged":
                waiting = "owner"
            elif had_its_time(e, at):
                failed += 1                                   # the owner merged it and the alert is still open
            else:
                merged, waiting = e, waiting or "check"
        elif st == "owner":
            waiting = "owner"
        elif st in ("merged", "no_change"):
            merged = e if st == "merged" else merged
            if had_its_time(e, at):
                failed += 1                                   # the alert is still open after the fix had its time
            else:
                waiting = waiting or "check"
    return {"attempts": len(last), "failed": failed, "busy": busy, "waiting": waiting, "merged": merged, "last": last,
            "cut": cut, "lost": len(lost), "lost_at": (_ts(lost[-1].get("at")) or now) if lost else None,
            "mentions": {e.get("why") for e in entries if e["state"] == "mention"},
            "reverts": {e.get("sha") for e in entries if e["state"] in ("reverted", "revert_failed")}}


def decide(issue, comments, cfg, now, month_runs=0, prs=None, merges=None, tried=None):
    """One decision for one alert issue. No side effects.

    `merges`: repair merges on main, newest first: {"sha", "issue", "at", "reverted": bool}.
    `tried`: the attempt numbers of this alert that opened a pull request (see state()).
    Returns {"action", "why", ...}: run (attempt) | revert (sha) | mention (why: owner-kind | attempts | usage)
    | lost (attempt: its session was cut off; it is recorded and does not count) | wait | none.
    """
    key = alerts.key_of(issue.get("title"))
    entries = ledger(comments)
    s = state(entries, now, cfg, prs, key, tried)
    if issue.get("state") == "closed":
        return {"action": "none", "why": "the alert has cleared"}
    if not key:
        return {"action": "none", "why": "not an alert issue"}
    if s["busy"]:
        return {"action": "wait", "why": "an attempt is running"}

    def mention(why):
        return {"action": "wait", "why": f"the owner has been told ({why})"} if why in s["mentions"] \
            else {"action": "mention", "why": why}

    if needs_owner(key):
        return mention("owner-kind")
    if not cfg["enabled"]:
        return {"action": "none", "why": "off"}      # switched off by a person: the alert stays an open issue, nobody is told
    # A repair merged shortly before one of these alerts was OPENED made things worse: take it back first. Only the
    # newest repair merged before the issue was opened, once per alert; a report repeated on an old issue reverts nothing.
    if key in cfg["worse_kinds"] and not s["reverts"]:
        born = _ts(issue.get("created_at"))
        for m in merges or []:
            mt = _ts(m.get("at"))
            if not mt or not born or mt > born or m.get("reverted"):
                continue
            if born - mt <= timedelta(hours=cfg["revert_window_hours"]) and m.get("issue") != issue.get("number"):
                return {"action": "revert", "sha": m["sha"], "of_issue": m.get("issue"),
                        "why": f"opened {(born - mt).total_seconds() / 3600:.1f} h after repair {m['sha'][:9]} was merged"}
            break
    if s["cut"]:
        return {"action": "lost", "attempt": s["cut"],
                "why": "its session ended without a pull request or an answer, most likely at the Claude plan's usage limit"}
    if s["waiting"] == "owner":
        return {"action": "wait", "why": "a pull request or a question is with the owner"}
    if s["failed"] >= cfg["max_attempts"]:
        return mention("attempts")
    if s["waiting"] == "check":
        return {"action": "wait", "why": "a merged fix has not had its time yet"}
    if month_runs >= cfg["runs_per_month"]:
        return mention("usage")
    if s["lost"] >= 2 and now - s["lost_at"] < timedelta(hours=cfg["lost_wait_hours"]):
        # cut off twice or more: a weekly limit, not the five-hour one. One try a day until it has reset.
        return {"action": "wait", "why": f"{s['lost']} sessions were cut off; the next try is {cfg['lost_wait_hours']:g} h after the last"}
    return {"action": "run", "attempt": s["attempts"] + 1, "key": key,
            "why": f"attempt {s['attempts'] + 1} of {cfg['max_attempts']}"}


# ------------------------------------------------------------------ what may merge by itself
def _match(path, patterns):
    """The first pattern the path matches. `**` crosses folders, `*` does not; nothing else is special."""
    for p in patterns:
        rx = "".join(".*" if part == "**" else "[^/]*" if part == "*" else re.escape(part) for part in re.split(r"(\*\*|\*)", p))
        if re.fullmatch(rx, path):
            return p
    return None


def json_keys_changed(old_text, new_text, keys):
    """The protected top-level keys whose value differs between two versions of a JSON file (all, when either is unreadable)."""
    try:
        old, new = json.loads(old_text or "{}"), json.loads(new_text or "{}")
        return [k for k in keys if old.get(k) != new.get(k)]
    except (ValueError, AttributeError):
        return list(keys)


def gate(files, report, cfg, json_changed=None):
    """May this change be merged without the owner? Returns (ok, reasons it may not).

    `files`: [{"path", "added", "deleted", "status", "patch"}] against main (status: A M D R; binary files have added
    None; `patch` is the diff text where known, None where GitHub gave none).
    The owner's rule: the root cause is shown with evidence; every test and check passes (checked by the caller, on the
    pushed commit); and the change touches no gate threshold, test strictness, secret, Cloudflare setting, crawl scope,
    published data or workflow permission. A file is the unit: only files in `auto_paths` may merge by themselves and
    never one in `owner_paths`; no existing test changes at all (a repair adds new test files, and one that could
    switch tests off goes to the owner); code never changes without a new test.
    """
    why = [f"data/repair.json: {k} is not readable, so nothing merges by itself" for k in cfg.get("invalid") or []]
    report = report if isinstance(report, dict) else {}
    if len(str(report.get("root_cause") or "").strip()) < 40:
        why.append("no root cause is stated")
    ev = [e for e in (report.get("evidence") or []) if isinstance(e, str) and len(e.strip()) >= 20]
    if not ev:
        why.append("no evidence is given for the root cause")
    if not files:
        why.append("no file changed")
    if len(files) > cfg["max_files"]:
        why.append(f"{len(files)} files changed (more than {cfg['max_files']})")
    lines = sum((f.get("added") or 0) + (f.get("deleted") or 0) for f in files)
    if lines > cfg["max_lines"]:
        why.append(f"{lines} lines changed (more than {cfg['max_lines']})")
    code = tests_added = False
    for f in files:
        p = f["path"]
        hit = _match(p, cfg["owner_paths"])
        if hit:
            why.append(f"{p} is the owner's to change")
            continue
        if not _match(p, cfg["auto_paths"]):
            why.append(f"{p} is not among the files a repair may change by itself")
            continue
        if f.get("added") is None:
            why.append(f"{p} is a binary file")
        if p in cfg["owner_json_keys"]:
            changed = json_changed(p, cfg["owner_json_keys"][p]) if json_changed else list(cfg["owner_json_keys"][p])
            if changed:
                why.append(f"{p}: {', '.join(changed)} is the owner's to change")
        if _match(p, cfg["test_paths"]):
            patch = f["patch"] if "patch" in f else ""
            added = "\n".join(ln[1:] for ln in (patch or "").splitlines() if ln.startswith("+") and not ln.startswith("+++"))
            bad = next((pat for pat in cfg["test_banned"] if re.search(pat, added)), None)
            if f.get("status") != "A":
                why.append(f"{p}: an existing test was changed or removed (a repair only adds new test files)")
            elif patch is None:
                why.append(f"{p}: the new test is too large to be checked")
            elif bad:
                why.append(f"{p}: the new test contains `{bad}`, which could switch tests off")
            elif (f.get("added") or 0) > 0 and ("patch" not in f or "assert" in added):
                tests_added = True
        elif _match(p, cfg["code_paths"]):
            code = True
    if code and not tests_added:
        why.append("code changed without a new test")
    return (not why), why


# ------------------------------------------------------------------ the weekly look at what no alert covers
def calls_over(pipeline_days, worker_days, limit, days, now):
    """UTC days in the last `days` on which the pipeline's and the Worker's Walmart calls together passed `limit`.

    pipeline_days: {"YYYY-MM-DD": {"total": n, ...}} (state/calls.json `days`); worker_days: {"YYYY-MM-DD": n} or None
    when the Worker's count could not be read. Returns [(day, pipeline, worker or None, total)].
    """
    out = []
    first = (now - timedelta(days=max(int(days), 1) - 1)).date().isoformat()        # `days` calendar days, today included
    for day in sorted(set(pipeline_days or {}) | set(worker_days or {})):
        if day < first:
            continue
        p = pipeline_days.get(day) if isinstance(pipeline_days, dict) else None
        p = int(p.get("total") or 0) if isinstance(p, dict) else int(p or 0)
        w = (worker_days or {}).get(day)
        w = int(w) if isinstance(w, (int, float)) and not isinstance(w, bool) else None
        if p + (w or 0) > limit:
            out.append((day, p, w, p + (w or 0)))
    return out


def stopped(workflow_state, newest_run_at, now, hours):
    """Why the pipeline counts as stopped entirely, or None: its workflow is switched off, or no run has started in `hours`."""
    if workflow_state and workflow_state != "active":
        return f"the pipeline workflow is switched off (state: {workflow_state})"
    t = _ts(newest_run_at)
    if t is None:
        return "the pipeline has no run on record"
    if now - t > timedelta(hours=hours):
        return f"no pipeline run has started for {(now - t).total_seconds() / 3600:.0f} hours (it should every 30 minutes)"
    return None


# ------------------------------------------------------------------ GitHub and git
class Hub:
    """The few GitHub calls the repair makes, through the gh CLI (GH_TOKEN, GITHUB_REPOSITORY)."""

    def __init__(self, repo=None, run=None):
        self.repo = repo or os.environ.get("GITHUB_REPOSITORY", "")
        self._run = run or self._gh

    @staticmethod
    def _gh(args, stdin=None):
        r = subprocess.run(["gh", *args], input=stdin, capture_output=True, text=True, timeout=120)
        if r.returncode:
            raise RuntimeError(f"gh {' '.join(args[:4])}: {(r.stderr or r.stdout).strip()[:400]}")
        return r.stdout

    def get(self, path, raw=False, **q):
        args = ["api", "-X", "GET", f"repos/{self.repo}/{path}"]
        if raw:
            args += ["-H", "Accept: application/vnd.github.raw"]
        for k, v in q.items():
            args += ["-f", f"{k}={v}"]
        out = self._run(args)
        return out if raw else json.loads(out or "null")

    def send(self, method, path, body=None):
        out = self._run(["api", "-X", method, f"repos/{self.repo}/{path}", "--input", "-"], stdin=json.dumps(body or {}))
        return json.loads(out) if out.strip() else None

    def issue(self, n):
        return self.get(f"issues/{n}")

    def comments(self, n):
        """Every comment of an issue. An issue with more than 3,000 is not read at all: a cut-off record would let a
        limit be passed, so the caller fails instead and nothing is started or merged."""
        out, page = [], 1
        while True:
            got = self.get(f"issues/{n}/comments", per_page=100, page=page) or []
            out += got
            if len(got) < 100:
                return out
            page += 1
            if page > 30:
                raise RuntimeError(f"issue #{n} has more than 3,000 comments; its record is not read")

    def comment(self, n, body):
        return self.send("POST", f"issues/{n}/comments", {"body": body})

    def record(self, n, entry, text=""):
        entry = dict(entry)
        entry.setdefault("at", _iso(_now()))
        return self.comment(n, marker(entry, text))

    def alert_issues(self, state="open", since=None):
        q = {"labels": alerts.LABEL, "state": state, "per_page": 100}
        if since:
            q["since"] = since
        return [i for i in (self.get("issues", **q) or []) if "pull_request" not in i]

    def pr_state(self, n):
        try:
            p = self.get(f"pulls/{n}")
        except RuntimeError:
            return None
        return "merged" if p.get("merged") else p.get("state")

    def dispatch(self, workflow, ref="main", **inputs):
        return self.send("POST", f"actions/workflows/{workflow}/dispatches", {"ref": ref, "inputs": {k: str(v) for k, v in inputs.items()}})


def _git(*args, check=True, cwd=None):
    r = subprocess.run(["git", *args], capture_output=True, text=True, cwd=cwd or ROOT)
    if check and r.returncode:
        raise RuntimeError(f"git {' '.join(args[:3])}: {(r.stderr or r.stdout).strip()[:400]}")
    return r.stdout


def repair_merges(log_text):
    """Repair merges on main from `git log --format=%H%x1f%cI%x1f%B%x1e`, newest first, with whether each was reverted."""
    out, reverted = [], set()
    for rec in log_text.split("\x1e"):
        parts = rec.strip("\n").split("\x1f")
        if len(parts) < 3:
            continue
        sha, at, body = parts[0].strip(), parts[1].strip(), parts[2]
        m = re.search(rf"^{REVERT_TRAILER}: ([0-9a-f]{{7,40}})", body, re.M)
        if m:
            reverted.add(m.group(1))
            continue
        m = re.search(r"^This reverts commit ([0-9a-f]{7,40})", body, re.M)       # a person's own revert
        if m:
            reverted.add(m.group(1))
            continue
        m = re.search(rf"^{TRAILER}: #(\d+)", body, re.M)
        if m:
            out.append({"sha": sha, "at": at, "issue": int(m.group(1))})
    for m in out:
        m["reverted"] = any(m["sha"].startswith(r) or r.startswith(m["sha"]) for r in reverted)
    return out


def changed_files(base="origin/main", cwd=None):
    """[{"path", "added", "deleted", "status"}] of the index and working tree against `base`."""
    status = {}
    for line in _git("diff", "--name-status", "-M", base, cwd=cwd).splitlines():
        parts = line.split("\t")
        if len(parts) >= 2:
            status[parts[-1]] = parts[0][0]
            if parts[0][0] == "R" and len(parts) == 3:
                status[parts[1]] = "D"
    out = []
    for line in _git("diff", "--numstat", "-M", base, cwd=cwd).splitlines():
        a, d, p = line.split("\t", 2)
        p = p.split(" => ")[-1].rstrip("}") if " => " in p else p
        out.append({"path": p, "added": None if a == "-" else int(a), "deleted": None if d == "-" else int(d),
                    "status": status.get(p, "M")})
    seen = {f["path"] for f in out}
    out += [{"path": p, "added": 0, "deleted": 0, "status": s} for p, s in status.items() if p not in seen]
    return out


def month_runs(hub, now):
    """Attempts started this calendar month (UTC), over every alert issue touched since its first day."""
    first = now.replace(day=1, hour=0, minute=0, second=0, microsecond=0)
    n = 0
    for i in hub.alert_issues(state="all", since=_iso(first)):
        for e in ledger(hub.comments(i["number"])):
            t = _ts(e.get("at"))
            if t and t >= first:
                n += {"started": 1, "unstarted": -1, "lost": -1}.get(e["state"], 0)
    return max(n, 0)


def _mention(env):
    cfg = alerts.config()
    who = cfg["mention"] or [m for m in [env.get("GITHUB_REPOSITORY_OWNER") or env.get("GITHUB_REPOSITORY", "").split("/")[0]] if m]
    return " ".join("@" + m for m in who)


TOKEN_STEPS = ("the automatic repair cannot start Claude Code: the `CLAUDE_ROUTINE_TOKEN` secret is missing or no longer accepted. On your phone:\n"
               "1. Open claude.ai/code/routines, tap the task 'SFB repair', open the menu beside its name and choose Edit.\n"
               "2. In the Trigger row tap +, choose API, tap Generate token and copy the token (it is shown once).\n"
               "3. In this repository on GitHub: Settings, Secrets and variables, Actions, New repository secret. "
               "Name `CLAUDE_ROUTINE_TOKEN`, paste the token, Add secret.\n"
               "Nothing else is needed; the next check (every six hours) then starts the repair.")
MENTION_TEXT = {
    "owner-kind": "this one needs you; nothing else can clear it. The steps are in the alert above. The app keeps working on the last good price list meanwhile.",
    "attempts": "two automatic attempts did not fix this, so the repair has stopped. What was tried is in the comments above.",
    "usage": "the automatic repair has reached its monthly number of runs (`runs_per_month` in data/repair.json), so it has stopped on this alert.",
    "token": TOKEN_STEPS,
    "settings": "the automatic repair's settings file data/repair.json cannot be read as it is, so the repair has stopped: nothing is started and nothing merges by itself.",
}


def _out(**kv):
    path = os.environ.get("GITHUB_OUTPUT")
    lines = [f"{k}={v}" for k, v in kv.items()]
    if path:
        with open(path, "a") as f:
            f.write("\n".join(lines) + "\n")
    print("\n".join(lines))


def tried_attempts(hub, issue_n):
    """The attempt numbers of an alert that opened a pull request (any state), from the newest 100 pull requests."""
    out = set()
    for p in hub.get("pulls", state="all", sort="created", direction="desc", per_page=100) or []:
        m = BRANCH.match(((p.get("head") or {}).get("ref")) or "")
        if m and int(m.group(1)) == issue_n:
            out.add(int(m.group(2)))
    return out


def _inputs(hub, issue_n, cfg, now, git=None):
    git = git or _git
    issue = hub.issue(issue_n)
    comments = hub.comments(issue_n)
    entries = ledger(comments)
    prs = {e["pr"]: hub.pr_state(e["pr"]) for e in entries if e.get("state") == "pr" and isinstance(e.get("pr"), int)}
    try:
        git("fetch", "-q", "origin", "main", check=False)
        merges = repair_merges(git("log", "origin/main", f"--since={int(cfg['revert_window_hours'] + 24)} hours ago",
                                    "--format=%H%x1f%cI%x1f%B%x1e", check=False))
    except (RuntimeError, OSError):
        merges = []
    return issue, comments, prs, merges, tried_attempts(hub, issue_n)


def fire_text(issue, attempt, repo, history):
    """What the session is told. The standing instructions are .github/repair/prompt.md on main; this names the job."""
    return (f"Automatic repair for {repo}. Read .github/repair/prompt.md on the main branch and follow it exactly.\n"
            f"alert issue: #{issue['number']} {issue.get('title')}\nattempt: {attempt}\n"
            f"branch to use: claude/repair-{issue['number']}-{attempt}\n" + (f"earlier attempts on this alert: {history}\n" if history else ""))


def fire(routine_id, token, text, post=None):
    """Start the Claude Code session (one HTTPS request). Returns (ok, session url or the reason it failed, status):
    status is the HTTP status, 0 when nothing was sent (no routine id or token), -1 when no answer came back (the
    session may or may not have started)."""
    if not routine_id or not token:
        return False, "no routine id or no token", 0
    req = urllib.request.Request(FIRE_URL.format(id=routine_id), data=json.dumps({"text": text}).encode(), method="POST",
                                 headers={"Authorization": f"Bearer {token}", "anthropic-version": "2023-06-01",
                                          "Content-Type": "application/json", "User-Agent": "repair-plan"})
    try:
        if post:
            status, body = post(req)
        else:
            with urllib.request.urlopen(req, timeout=60) as r:
                status, body = r.status, r.read().decode()
    except urllib.error.HTTPError as err:
        return False, f"HTTP {err.code}", err.code
    except OSError as err:
        return False, f"no answer: {str(err)[:160]}", -1
    try:
        return 200 <= status < 300, (json.loads(body).get("claude_code_session_url") or ""), status
    except (ValueError, AttributeError):
        return 200 <= status < 300, "", status


def close_stale_prs(hub, issue_n, upto_attempt):
    """A new attempt begins: close what earlier attempts left open and unmerged (their tests never passed)."""
    try:
        prs = hub.get("pulls", state="open", per_page=100) or []
    except RuntimeError:
        return
    for p in prs:
        m = BRANCH.match(((p.get("head") or {}).get("ref")) or "")
        if m and int(m.group(1)) == issue_n and int(m.group(2)) < upto_attempt:
            try:
                hub.send("PATCH", f"pulls/{p['number']}", {"state": "closed"})
            except RuntimeError:
                pass


def _token_told(hub, issue_n, entries):
    """The owner is given the token steps once, not on every alert that is open while the token is missing."""
    if any(e["state"] == "mention" and e.get("why") == "token" for e in entries):
        return True
    try:
        others = [i for i in hub.alert_issues() if i.get("number") != issue_n]
        return any(e["state"] == "mention" and e.get("why") == "token" for i in others for e in ledger(hub.comments(i["number"])))
    except RuntimeError:
        return False


def plan(issue_n, hub=None, cfg=None, now=None, env=None, post=None, git=None):
    """Decide for one alert issue and do it: the mention, the revert, or the start of a Claude Code session."""
    hub, cfg, now, env = hub or Hub(), cfg or config(), now or _now(), os.environ if env is None else env
    issue, comments, prs, merges, tried = _inputs(hub, issue_n, cfg, now, git)
    entries = ledger(comments)
    spent = month_runs(hub, now) if cfg["enabled"] else 0
    d = decide(issue, comments, cfg, now, spent, prs, merges, tried)
    if d["action"] == "lost":
        # Owner, 2026-12-22: a session the plan's usage limit cut off is not an attempt. Record it, then decide again:
        # the first time the next session starts at once (the five-hour limit has reset by now), later once a day.
        print(f"#{issue_n} attempt {d['attempt']}: {d['why']}; not counted")
        entry = {"state": "lost", "attempt": d["attempt"], "at": _iso(now)}
        text = (f"Automatic repair, attempt {d['attempt']}: the session ended without a pull request or an answer, most likely "
                "because the Claude plan's usage limit was reached. This is not counted as an attempt; it is started again "
                "when the limit has reset.")
        hub.record(issue_n, entry, text)
        comments = list(comments) + [{"user": {"login": BOT}, "body": marker(entry, text), "created_at": entry["at"]}]
        entries = ledger(comments)
        d = decide(issue, comments, cfg, now, max(spent - 1, 0), prs, merges, tried)
    if cfg.get("invalid") and d["action"] == "none" and issue.get("state") == "open" and "settings" not in state(entries, now, cfg)["mentions"]:
        d = {"action": "mention", "why": "settings"}
    print(f"#{issue_n} {issue.get('title')!r}: {d['action']} ({d['why']})")
    if d["action"] == "run":
        token, attempt = env.get("CLAUDE_ROUTINE_TOKEN"), d["attempt"]
        history = "; ".join(f"attempt {e.get('attempt')}: {e['state']}" + (f" ({e.get('why')})" if e.get("why") else "")
                            for e in entries if e["state"] in ("failed", "reverted", "no_change", "merged", "pr"))[:600]
        if not cfg["routine_id"] or not token:
            ok, detail, status = False, "no routine id or no token", 0
        else:
            # the record first: a session that starts is never without one, whatever happens to this run afterwards
            hub.record(issue_n, {"state": "started", "attempt": attempt}, f"Automatic repair, attempt {attempt}: started.")
            ok, detail, status = fire(cfg["routine_id"], token, fire_text(issue, attempt, hub.repo, history), post)
        if ok or status == -1:                       # no answer: it may have started, so it counts as started
            close_stale_prs(hub, issue_n, attempt)
        else:
            if status != 0:
                hub.record(issue_n, {"state": "unstarted", "attempt": attempt, "why": detail[:100]},
                           f"Automatic repair, attempt {attempt}: the session could not be started ({detail}); this is not counted as an attempt.")
            if status in (0, 401, 403, 404) and not _token_told(hub, issue_n, entries):
                d = {"action": "mention", "why": "token"}
                print(f"the session could not be started: {detail}")
            else:
                d = {"action": "wait", "why": f"the session could not be started ({detail}); the follow-up (every six hours) tries again"}
                print(f"::warning::{d['why']}")
    if d["action"] == "mention":
        hub.record(issue_n, {"state": "mention", "why": d["why"]}, f"{_mention(env)} {MENTION_TEXT[d['why']]}".strip())
    elif d["action"] == "revert":
        revert(issue_n, d, hub, cfg, env, git)
    _out(action=d["action"], attempt=d.get("attempt", 0))
    return d


def revert(issue_n, d, hub, cfg, env, git=None):
    """Take a merged repair back out of main, record it on both issues, and start the checks a push would have started.
    A revert that cannot be made is recorded once and left to the owner; it is not tried again."""
    git = git or _git
    sha = d["sha"]
    try:
        git("config", "user.name", BOT)
        git("config", "user.email", "41898282+github-actions[bot]@users.noreply.github.com")
        git("checkout", "-q", "-B", "main", "origin/main")
        parents = git("rev-list", "--parents", "-n", "1", sha).split()
        try:
            git("revert", "--no-edit", *(["-m", "1"] if len(parents) > 2 else []), sha)
        except RuntimeError:
            git("revert", "--abort", check=False)
            raise
        git("commit", "-q", "--amend", "-m", f"Revert repair {sha[:9]}: {d['why']}\n\n{REVERT_TRAILER}: {sha}\n{TRAILER}-Reverted-For: #{issue_n}")
        git("push", "-q", "origin", "main")
    except RuntimeError as err:
        hub.record(issue_n, {"state": "revert_failed", "sha": sha, "attempt": 0, "why": str(err)[:160]},
                   f"{_mention(env)} repair {sha[:9]} may have made things worse (this alert was {d['why']}) and could not be taken back "
                   f"automatically. If you agree, open that commit on GitHub and choose Revert. The repair goes on with this alert meanwhile.")
        return False
    text = f"Repair {sha[:9]} was reverted: this alert was {d['why']}."
    hub.record(issue_n, {"state": "reverted", "sha": sha, "attempt": 0}, text)
    of = d.get("of_issue")
    if isinstance(of, int) and of != issue_n:
        try:
            prev = [e for e in ledger(hub.comments(of)) if e.get("sha") == sha and e["state"] == "merged"]
            hub.record(of, {"state": "reverted", "sha": sha, "attempt": (prev[-1].get("attempt") if prev else 0) or 0}, text)
            hub.dispatch(WORKFLOW, "main", issue=of)             # the problem it was meant to fix is open again
        except RuntimeError as err:
            print(f"::warning::the revert was not recorded on #{of}: {err}")
    try:
        paths = [ln for ln in git("diff", "--name-only", "HEAD~1", "HEAD").splitlines() if ln]
    except RuntimeError:
        paths = []
    after_main_changed(hub, paths)
    return True


DEPLOY_PATHS = ["app/**", "crawler/normalize.py", "crawler/identify.py", "data/categories.json", "data/sentinels.json",
                "data/brands.json", "data/store.json", "requirements.txt"]


def after_main_changed(hub, paths):
    """A push or merge made with the workflow's own token starts no workflow, so start what a person's push would have."""
    for wf, inputs in (("tests.yml", {}),) + ((("deploy-app.yml", {"data": "auto", "deploy": "true"}),) if any(_match(p, DEPLOY_PATHS) for p in paths) else ()):
        try:
            hub.dispatch(wf, "main", **inputs)
        except RuntimeError as err:
            print(f"::warning::could not start {wf} on main: {err}")


# ------------------------------------------------------------------ landing a repair pull request
def _section(body, title):
    m = re.search(rf"^##\s*{re.escape(title)}\s*$(.*?)(?=^##\s|\Z)", body or "", re.M | re.S | re.I)
    return m.group(1).strip() if m else ""


def pr_report(body):
    """The root cause and the evidence a repair pull request states (its "## Root cause" and "## Evidence" sections)."""
    ev = [ln.lstrip("-* ").strip() for ln in _section(body, "Evidence").splitlines() if ln.strip().startswith(("-", "*"))]
    hours = re.search(r"check[_ ]after[_ ]hours\D{0,3}(\d+)", body or "", re.I)
    return {"root_cause": _section(body, "Root cause"), "evidence": ev, "check_after_hours": int(hours.group(1)) if hours else None}


def pr_files(hub, n):
    out = []
    for f in hub.get(f"pulls/{n}/files", per_page=100) or []:
        st = {"added": "A", "removed": "D", "renamed": "R"}.get(f.get("status"), "M")
        binary = "patch" not in f and not (f.get("additions") or f.get("deletions")) and st in ("A", "M")
        out.append({"path": f["filename"], "added": None if binary else f.get("additions", 0), "deleted": None if binary else f.get("deletions", 0),
                    "status": st, "patch": f.get("patch")})
        if st == "R" and f.get("previous_filename"):
            out.append({"path": f["previous_filename"], "added": 0, "deleted": 0, "status": "D"})
    return out


def land(pr_n, hub=None, cfg=None, now=None, env=None, sleep=time.sleep):
    """The test suites have finished on a repair pull request: merge it when gate() allows and they passed, hand it to
    the owner when they passed but it may not merge by itself, and say nothing when they failed (the session that
    opened it is told by GitHub and may push again; an attempt that never passes goes stale and counts as failed)."""
    hub, cfg, now, env = hub or Hub(), cfg or config(), now or _now(), os.environ if env is None else env
    if not cfg["enabled"]:
        print("the automatic repair is switched off (or its settings are unreadable); nothing is merged")
        return "skip"
    pr = hub.get(f"pulls/{pr_n}")
    head, base = pr.get("head") or {}, pr.get("base") or {}
    m = BRANCH.match(head.get("ref") or "")
    owner = env.get("GITHUB_REPOSITORY_OWNER") or hub.repo.split("/")[0]
    if (not m or pr.get("state") != "open" or base.get("ref") != "main" or ((head.get("repo") or {}).get("full_name")) != hub.repo
            or ((pr.get("user") or {}).get("login")) != owner):
        print(f"#{pr_n} is not an open repair pull request of this repository's owner; nothing to do")
        return "skip"
    issue_n, attempt = int(m.group(1)), int(m.group(2))
    comments = hub.comments(issue_n)
    s = state(ledger(comments), now, cfg)
    if attempt < 1 or attempt != max(s["last"], default=0) or s["last"][attempt]["state"] != "started":
        print(f"#{pr_n}: attempt {attempt} is not the attempt in progress for #{issue_n}; nothing to do")
        return "skip"
    sha = head.get("sha")
    runs = hub.get("actions/workflows/tests.yml/runs", head_sha=sha, event="pull_request", per_page=20).get("workflow_runs", [])
    # only a run of exactly this commit, for this branch's pull request
    runs = [r for r in runs if r.get("head_sha") == sha and r.get("event") == "pull_request" and r.get("head_branch") == head.get("ref")
            and r.get("status") == "completed" and r.get("conclusion") != "cancelled"]
    if not runs:
        print(f"#{pr_n}: no finished test run for {sha[:9]} yet")
        return "wait"
    if runs[0].get("conclusion") != "success":
        print(f"#{pr_n}: the test suites did not pass on {sha[:9]} ({runs[0].get('conclusion')}); left to the session")
        return "red"
    report = pr_report(pr.get("body"))

    def json_changed(path, keys):
        def at(ref):
            return hub.get(f"contents/{path}", raw=True, ref=ref)
        try:
            return json_keys_changed(at(base.get("sha")), at(sha), keys)
        except RuntimeError:
            return list(keys)                    # a version that cannot be read counts as changed

    ok, why = gate(pr_files(hub, pr_n), report, cfg, json_changed)
    if ok and pr.get("draft"):
        ok, why = False, ["the pull request is still a draft"]
    if ok and hub.issue(issue_n).get("state") != "open":
        ok, why = False, ["the alert cleared by itself before this was merged, so it may not be needed"]
    title = str(pr.get("title") or f"Repair for #{issue_n}")[:72]
    if ok:
        merged = None
        for go in (1, 2, 3):                     # GitHub sometimes answers "not mergeable yet" for a moment
            try:
                merged = hub.send("PUT", f"pulls/{pr_n}/merge", {"merge_method": "squash", "sha": sha, "commit_title": f"{title} (#{pr_n})",
                                                                 "commit_message": f"{report['root_cause'][:1500]}\n\n{TRAILER}: #{issue_n} attempt {attempt}"})
                break
            except RuntimeError as err:
                if go == 3:
                    ok, why = False, [f"GitHub refused the merge: {str(err)[:200]}"]
                else:
                    sleep(20)
        if ok and (merged or {}).get("sha"):
            try:
                hub._run(["api", "-X", "DELETE", f"repos/{hub.repo}/git/refs/heads/{head['ref']}"])
            except RuntimeError:
                pass
            after_main_changed(hub, [f["path"] for f in pr_files(hub, pr_n)])
            hours = report["check_after_hours"] or cfg["check_after_hours"]
            hub.record(issue_n, {"state": "merged", "attempt": attempt, "sha": merged["sha"], "pr": pr_n,
                                 "check_after_hours": min(max(float(hours), 1.0), cfg["check_after_hours_max"])},
                       f"Automatic repair, attempt {attempt}: merged #{pr_n}. This alert closes by itself when the condition clears.")
            return "merged"
    hub.record(issue_n, {"state": "pr", "attempt": attempt, "pr": pr_n, "why": "; ".join(why)[:300]},
               f"{_mention(env)} a fix for this is ready in #{pr_n} and its tests pass, but it may not be merged without you:\n"
               + "\n".join(f"- {w}" for w in why) + "\n\nMerge it if you agree, or close it.")
    return "pr"


def result(issue_n, comment, hub=None, cfg=None, now=None, env=None):
    """The session's own word when it opens no pull request: a comment by the repository's owner (the session acts as the
    owner) that starts with RESULT_MARK and carries {"attempt", "outcome": "needs_owner" | "no_change", "why", "steps"}."""
    hub, cfg, now, env = hub or Hub(), cfg or config(), now or _now(), os.environ if env is None else env
    owner = env.get("GITHUB_REPOSITORY_OWNER") or hub.repo.split("/")[0]
    body = str(comment.get("body") or "")
    if not cfg["enabled"] or ((comment.get("user") or {}).get("login")) != owner or not body.startswith(RESULT_MARK):
        return "skip"
    try:
        r = json.loads(body[len(RESULT_MARK):body.index(" -->")])
    except ValueError:
        return "skip"
    if not isinstance(r, dict):
        return "skip"
    s = state(ledger(hub.comments(issue_n)), now, cfg)
    attempt = r.get("attempt")
    if not isinstance(attempt, int) or attempt not in s["last"] or attempt != max(s["last"]) or s["last"][attempt]["state"] != "started":
        return "skip"
    why = str(r.get("why") or "")[:600]
    if r.get("outcome") == "needs_owner":
        steps = "\n".join(f"{n}. {str(x)[:300]}" for n, x in enumerate((r.get("steps") or [])[:6], 1))
        hub.record(issue_n, {"state": "owner", "attempt": attempt, "why": why[:300]}, f"{_mention(env)} this needs you: {why}\n\n{steps}".strip())
        return "owner"
    hours = r.get("check_after_hours")
    hours = float(hours) if isinstance(hours, (int, float)) and not isinstance(hours, bool) and hours > 0 else cfg["check_after_hours"]
    hub.record(issue_n, {"state": "no_change", "attempt": attempt, "why": why[:300], "check_after_hours": min(hours, cfg["check_after_hours_max"])},
               f"Automatic repair, attempt {attempt}: no change made ({why}).")
    return "no_change"


# ------------------------------------------------------------------ the no-AI follow-up and the weekly look
def watch(weekly=False, hub=None, cfg=None, now=None, env=None, out=None, fetch=None, sleep=time.sleep):
    """Start a repair run for every open alert whose decision is not "wait"; weekly, look at what no alert covers.

    Returns {"started": [issue numbers], "calls": "alert" | "clear" | "", "stopped": "alert" | "clear" | ""}; the
    bodies of the two alerts are written to `out`/calls-over-limit.md and `out`/pipeline-stopped.md.
    """
    hub, cfg, now, env = hub or Hub(), cfg or config(), now or _now(), os.environ if env is None else env
    res = {"started": [], "calls": "", "stopped": ""}
    spent = None
    for i in hub.alert_issues():
        n = i["number"]
        try:
            comments = hub.comments(n)
            entries = ledger(comments)
            prs = {e["pr"]: hub.pr_state(e["pr"]) for e in entries if e.get("state") == "pr" and isinstance(e.get("pr"), int)}
            if spent is None and cfg["enabled"]:
                spent = month_runs(hub, now)
        except RuntimeError as err:
            print(f"::warning::#{n} was not looked at: {err}")
            continue
        try:
            tried = tried_attempts(hub, n)
        except RuntimeError as err:
            print(f"::warning::#{n} was not looked at: {err}")
            continue
        d = decide(i, comments, cfg, now, spent or 0, prs, None, tried)
        if cfg.get("invalid") and d["action"] == "none" and "settings" not in state(entries, now, cfg)["mentions"]:
            d = {"action": "mention", "why": "settings"}
        print(f"#{n} {i.get('title')!r}: {d['action']} ({d['why']})")
        if d["action"] in ("run", "mention", "lost"):
            try:
                hub.dispatch(WORKFLOW, "main", issue=n)
                res["started"].append(n)
            except RuntimeError as err:
                print(f"::warning::could not start the repair for #{n}: {err}")
    if weekly:
        out = Path(out or env.get("RUNNER_TEMP") or ".") / "watch"
        out.mkdir(parents=True, exist_ok=True)
        w = cfg["watch"]
        res["calls"] = _watch_calls(hub, w, now, env, out, fetch)
        res["stopped"] = _watch_stopped(hub, w, now, out, sleep)
    _out(started=",".join(str(n) for n in res["started"]), calls=res["calls"], stopped=res["stopped"])
    return res


def _fetch_json(url):
    import urllib.request
    req = urllib.request.Request(url, headers={"User-Agent": "repair-watch", "Accept": "application/json"})
    with urllib.request.urlopen(req, timeout=30) as r:
        return json.loads(r.read().decode())


def _watch_calls(hub, w, now, env, out, fetch):
    try:
        pipeline = json.loads(hub.get("contents/state/calls.json", raw=True, ref="data-store")).get("days") or {}
    except (RuntimeError, ValueError, AttributeError):
        pipeline = None
    url = w["worker_calls_url"] or ((env.get("LIVE_CHECK_URL") or "").rstrip("/") + "/v1/calls" if env.get("LIVE_CHECK_URL") else "")
    worker = None
    if url:
        try:
            worker = (fetch or _fetch_json)(url).get("days")
            worker = worker if isinstance(worker, dict) else None
        except Exception as err:                               # noqa: BLE001 - any failure means "not known"
            print(f"::warning::the Worker's call count could not be read: {str(err)[:200]}")
    if pipeline is None:
        print("::warning::the pipeline's call ledger could not be read; calls not checked")
        return ""
    over = calls_over(pipeline, worker, w["calls_per_day"], w["days"], now)
    if not over:
        return "clear"
    L = [f"Walmart calls passed {w['calls_per_day']:,} on {len(over)} day(s) of the last {w['days']} (UTC days; the limit in Walmart's terms).", "",
         "| Day | Pipeline | App live check (Worker) | Total |", "|---|---:|---:|---:|"]
    L += [f"| {d} | {p:,} | {'not known' if wk is None else format(wk, ',')} | {t:,} |" for d, p, wk, t in over]
    L += ["", "The pipeline's own stop is `walmart_calls` in data/schedule.json (crawler/quota.py); the Worker stops its live check at its own reserve.",
          "Find which kind of work passed its share (state/calls.json on the data-store branch has every hour by kind) and why the stop did not hold."]
    (out / "calls-over-limit.md").write_text("\n".join(L))
    return "alert"


def _watch_stopped(hub, w, now, out, sleep):
    def look():
        wf = hub.get("actions/workflows/pipeline.yml")
        runs = hub.get("actions/workflows/pipeline.yml/runs", per_page=1).get("workflow_runs", [])
        return wf.get("state"), (runs[0].get("created_at") if runs else None)
    try:
        st, newest = look()
    except (RuntimeError, AttributeError) as err:
        print(f"::warning::the pipeline's runs could not be read: {err}")
        return ""
    why = stopped(st, newest, now, w["stopped_hours"])
    if not why:
        return "clear"
    # first the plain fix: switch it back on and start a run; only when that does not take is it a problem to repair
    tried = []
    try:
        if st == "disabled_manually":
            # a person switched it off: never switched back on by a script (the same rule as keepalive.yml)
            raise RuntimeError("the workflow was switched off by a person, so it was left off")
        if st != "active":
            hub._run(["api", "-X", "PUT", f"repos/{hub.repo}/actions/workflows/pipeline.yml/enable"])
            tried.append("switched the workflow back on")
        hub.dispatch("pipeline.yml", "main", plan="continue")
        tried.append("started a run")
        sleep(240)
        st2, newest2 = look()
        if st2 == "active" and newest2 and newest2 != newest:
            print(f"pipeline was stopped ({why}); {' and '.join(tried)}: running again")
            return "clear"
    except (RuntimeError, AttributeError) as err:
        tried.append(f"not restarted: {str(err)[:200]}")
    (out / "pipeline-stopped.md").write_text(
        f"The pipeline has stopped entirely: {why}.\n\nTried without success: {'; '.join(tried) or 'nothing'}.\n\n"
        "The app keeps working on the last published price list. Find why no run starts (the schedule, the Worker's cron watchdog and its "
        "`GH_DISPATCH_TOKEN`, a run stuck in the `pipeline` concurrency group) and fix it. A workflow a person switched off is the "
        "owner's to switch on: Actions tab, pipeline, Enable workflow.")
    return "alert"


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    sub = ap.add_subparsers(dest="cmd", required=True)
    sub.add_parser("plan").add_argument("--issue", type=int, required=True)
    sub.add_parser("land").add_argument("--pr", type=int, required=True)
    p = sub.add_parser("result")
    p.add_argument("--issue", type=int, required=True)
    p.add_argument("--comment", type=int, required=True)
    sub.add_parser("watch").add_argument("--weekly", action="store_true")
    sub.add_parser("gate").add_argument("--base", default="origin/main")
    a = ap.parse_args(argv)
    if a.cmd == "plan":
        plan(a.issue)
    elif a.cmd == "land":
        print(f"land: {land(a.pr)}")
    elif a.cmd == "result":
        hub = Hub()
        print(f"result: {result(a.issue, hub.get(f'issues/comments/{a.comment}'), hub)}")
    elif a.cmd == "watch":
        watch(weekly=a.weekly)
    elif a.cmd == "gate":
        cfg = config()
        ok, why = gate(changed_files(a.base), {"root_cause": "x" * 40, "evidence": ["x" * 20]}, cfg,
                       lambda path, keys: json_keys_changed(_git("show", f"{a.base}:{path}", check=False), (ROOT / path).read_text() if (ROOT / path).exists() else "", keys))
        print("these files may merge without the owner" if ok else "needs the owner:\n" + "\n".join(f"- {w}" for w in why))
    return 0


if __name__ == "__main__":
    sys.exit(main())
