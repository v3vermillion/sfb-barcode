"""Every alert the system can raise, whether it needs the owner, and reminders for the ones that do.

The pipeline's only voice is a GitHub issue labelled `pipeline-alert` (.github/actions/alert): opened once, updated in
place, closed by the pipeline when the condition clears. Owner's rule (docs/DECISIONS.md 2026-12-22): the app runs
itself, and the owner hears about a problem only when it needs them personally: money, a credential only they can
create, or a Walmart decision. So:

  - an issue is opened only for what the pipeline could not get around by itself (crawler/health.py, retry.yml);
  - KINDS below is the whole list, and each kind is `owner` (it needs the owner personally: the issue starts with short
    steps to follow on a phone) or `auto` (everything else: the owner is never mentioned or reminded for it);
    needs_owner(key) and OWNER_KINDS say which;
  - kinds that used to ask for a person and are now handled by the pipeline itself are in RETIRED; an issue of such a
    kind that is still open is closed by the next pipeline run.

tests/test_alerts.py checks that every key raised anywhere in crawler/ or .github/ is listed here and in the runbook.

An `owner` alert that stays open is said again: once it is `remind_after_days` old, and then every
`remind_every_days`, the pipeline adds a comment that mentions the owner (GitHub sends a mention by e-mail and as a
phone notification, whatever the watch settings of the repository are) with the same steps. Cadence in
data/schedule.json `alerts`; who is mentioned: `alerts.mention` (GitHub logins), else the repository's owner.

    python -m crawler.alerts remind [--dry-run]      # run by pipeline.yml on scheduled runs; never fails the job

Pure selection in due(); the GitHub calls go through the gh CLI (GH_TOKEN, GITHUB_REPOSITORY), like crawler/releases.py.
"""
import argparse
import json
import os
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path

SCHEDULE = Path(__file__).resolve().parent.parent / "data" / "schedule.json"
LABEL = "pipeline-alert"
MARK = "<!-- sfb-alert-reminder -->"          # how a reminder comment is recognised
DEFAULTS = {"remind_after_days": 7, "remind_every_days": 7, "mention": [], "quiet_hours_utc": [1, 12]}
SECRETS = "this repository on github.com in the phone's browser > Settings > Secrets and variables > Actions"
GRACE = "A price list that passes every other check is published without the sample review after three weeks (`sample_review.unavailable_grace_days`)."
# who: "owner" = it needs the owner personally (money, a credential only they can create, a Walmart decision);
#      "auto"  = everything else: never a mention, never a reminder.
# steps (owner kinds): what to do, short enough for a phone. meanwhile: what happens while the issue is open. For every
#      kind the app keeps the last published price list and no other job stops (tests/test_ci.py, class NobodyIsNeeded).
KINDS = {
    "review-credits": {
        "who": "owner", "why": "money",
        "steps": ["Open console.anthropic.com and sign in.",
                  "Billing > Buy credits. Auto-reload is off, so it does not top up by itself.",
                  "Nothing else: the next check, within 6 hours, runs the review and closes this issue."],
        "meanwhile": GRACE},
    "review-key-missing": {
        "who": "owner", "why": "a credential only the owner can create",
        "steps": ["Open console.anthropic.com > API keys > Create key, and copy the key.",
                  f"Open {SECRETS} > New repository secret. Name: ANTHROPIC_API_KEY. Paste the key, save.",
                  "Nothing else: the next check, within 6 hours, runs the review and closes this issue."],
        "meanwhile": GRACE},
    "review-key-invalid": {
        "who": "owner", "why": "a credential only the owner can create",
        "steps": ["Open console.anthropic.com > API keys > Create key, and copy the key.",
                  f"Open {SECRETS} > ANTHROPIC_API_KEY > Update. Paste the key, save.",
                  "Nothing else: the next check, within 6 hours, runs the review and closes this issue."],
        "meanwhile": GRACE},
    "walmart-key": {
        "who": "owner", "why": "a credential only the owner can create, or a Walmart decision",
        "steps": ["Sign in to walmart.io with the food bank's account and open the application the key belongs to.",
                  "If Walmart shows a notice there (key expired, access paused, a limit): that is Walmart's decision. "
                  "Answer it there, or comment on this issue with what it says.",
                  f"If the key was replaced or is missing: put the new values in {SECRETS} (secrets WM_CONSUMER_ID and "
                  "WM_PRIVATE_KEY; variable WM_KEY_VERSION if the version number changed).",
                  "Nothing else: one call tries again every 6 hours and this issue closes when Walmart answers."],
        "meanwhile": "The published price list stays live and the app works from it. Jobs that call Walmart wait."},
    "cloudflare-token": {
        "who": "owner", "why": "a credential only the owner can create",
        "steps": ["Open dash.cloudflare.com > profile icon > Settings > API credentials > API tokens > Create token > template "
                  "\"Edit Cloudflare Workers\". Under Token expiration choose \"No expiration\". Create it and copy the token.",
                  f"Open {SECRETS} > CLOUDFLARE_API_TOKEN > Update (or New repository secret). Paste the token, save.",
                  "Nothing else: the next pipeline run deploys and closes this issue."],
        "meanwhile": "The live app keeps the build it had, with the last price list that was deployed."},
    "gates-hold": {
        "who": "auto",
        "meanwhile": "The published prices of the held departments stay live; every other department is crawled and "
                     "published when due, and the held ones are crawled afresh every time their hold is a week old."},
    "crawl-truncated": {
        "who": "auto",
        "meanwhile": "The other departments publish; this one keeps its published prices and is tried again weekly."},
    "review-model": {
        "who": "auto", "meanwhile": GRACE},
    "deploy-failed": {
        "who": "auto",
        "meanwhile": "The live app keeps the build it had; every later pipeline run tries the deploy again."},
    "deploy-mismatch": {
        "who": "auto",
        "meanwhile": "The live app keeps serving the build it had; every later pipeline run tries the deploy again."},
    "search-gold": {
        "who": "auto",
        "meanwhile": "Between 90% and 95% the build is deployed. Below 90% the live app keeps the build it had, with "
                     "the last price list that was deployed."},
    "pipeline-failed": {
        "who": "auto",
        "meanwhile": "The job that fails is tried again every 6 hours and the other jobs go on around it."},
    "audit-failed": {
        "who": "auto",
        "meanwhile": "The audit is tried again every 6 hours; crawls, publishes and store prices go on."},
    "tests-failed": {
        "who": "auto",
        "meanwhile": "The pipeline keeps running the code on main as it is; the app deploy runs its own tests first."},
    "stale-prices": {
        "who": "auto",
        "meanwhile": "Volunteers see the prices of the last publish; the app says how old they are."},
    "data-store-size": {
        "who": "auto",
        "meanwhile": "Nothing stops: the pipeline already removed every file it can rebuild."},
    "snapshot-archive": {
        "who": "auto",
        "meanwhile": "The publish stands; only the one-tap rollback to this snapshot is missing. The upload is tried "
                     "again every 6 hours."},
    # raised by the weekly no-AI look (.github/workflows/watch.yml, crawler/repair.py), not by the pipeline
    "calls-over-limit": {
        "who": "auto",
        "meanwhile": "The pipeline stops itself before 4,500 calls in any 24 hours and the live check has its own share; "
                     "the automatic repair finds what counted past the limit."},
    "pipeline-stopped": {
        "who": "auto",
        "meanwhile": "The app works from the last published list. The weekly look already tried to switch the pipeline "
                     "back on and start it."},
    # raised by the sample review after a publish (.github/workflows/review.yml, crawler/planreview.py)
    "review-junk": {
        "who": "auto",
        "meanwhile": "The list is published and stays live. The automatic repair looks for the rule that let the rows in; "
                     "the issue closes when it has answered. Later reviews judge only the rows new to each list, so the test in the fix is the "
                     "check that these are gone."},
}
OWNER_KINDS = tuple(k for k, v in KINDS.items() if v["who"] == "owner")
# kinds that asked for a person until 2026-12-22 and are handled by the pipeline itself now: never opened, and closed
# if still open
RETIRED = ("schedule-gap", "throttled", "audit-regression", "accuracy-budget")
AUTO_NOTE = ("_Nobody is asked to act on this by hand: it is not one of the things that need the owner personally "
             "(money, a credential, a Walmart decision)._")


def needs_owner(key):
    """True when an alert of this kind needs the owner personally. An unknown key is not the owner's: a new kind must
    be listed in KINDS as `owner` before anyone is mentioned for it."""
    return (KINDS.get(key) or {}).get("who") == "owner"


def do(key):
    """The first lines of an alert issue: for an owner kind the steps to follow on a phone, for any other kind the note
    that nobody is asked."""
    k = KINDS.get(key) or {}
    if k.get("who") != "owner":
        return AUTO_NOTE
    return (f"**This one needs you ({k['why']}). On your phone:**\n\n"
            + "\n".join(f"{i}. {step}" for i, step in enumerate(k["steps"], 1)))


def config(path=None):
    """data/schedule.json `alerts` over the defaults; anything unreadable or of the wrong type falls back."""
    cfg = dict(DEFAULTS)
    try:
        raw = json.loads((path or SCHEDULE).read_text()).get("alerts")
    except (OSError, ValueError, AttributeError):
        raw = None
    if isinstance(raw, dict):
        for k in ("remind_after_days", "remind_every_days"):
            v = raw.get(k)
            if isinstance(v, (int, float)) and not isinstance(v, bool) and v > 0:
                cfg[k] = v
        if isinstance(raw.get("mention"), list):
            cfg["mention"] = [m.lstrip("@") for m in raw["mention"] if isinstance(m, str) and m.strip("@ ")]
        q = raw.get("quiet_hours_utc")
        if isinstance(q, list) and len(q) == 2 and all(isinstance(h, int) and not isinstance(h, bool) and 0 <= h <= 24 for h in q):
            cfg["quiet_hours_utc"] = q
    return cfg


def _ts(s):
    try:
        dt = datetime.fromisoformat(str(s).replace("Z", "+00:00"))
    except ValueError:
        return None
    return dt if dt.tzinfo else dt.replace(tzinfo=timezone.utc)


def quiet(now, hours):
    """True inside the quiet hours [from, to) UTC (the default, 01 to 12 UTC, is the evening and night in Ohio and the
    morning the volunteers work): a reminder is for an afternoon, not for 3 a.m."""
    a, b = hours
    return a != b and (a <= now.hour < b if a < b else now.hour >= a or now.hour < b)


def key_of(title):
    t = str(title or "")
    return t[1:t.index("]")] if t.startswith("[") and "]" in t else ""


def due(issues, last_reminder, now, cfg):
    """The open alert issues that are due a reminder: [(issue, days open, reminders so far)].
    issues: GitHub issue objects (number, title, created_at; pull requests are skipped); last_reminder:
    {number: (created_at of the newest reminder comment or None, how many there are)}."""
    out = []
    for i in issues or []:
        if not isinstance(i, dict) or "pull_request" in i or i.get("state", "open") != "open":
            continue
        if not needs_owner(key_of(i.get("title"))):
            continue                    # only what needs the owner personally is said again; nobody is mentioned for the rest
        opened = _ts(i.get("created_at"))
        if opened is None:
            continue
        days = (now - opened).total_seconds() / 86400
        if days < cfg["remind_after_days"]:
            continue
        last, n = last_reminder.get(i.get("number"), (None, 0))
        last = _ts(last) if last else None
        if last is not None and (now - last).total_seconds() / 86400 < cfg["remind_every_days"]:
            continue
        out.append((i, days, n))
    return out


def body(issue, days, n, mention, cfg):
    key = key_of(issue.get("title"))
    kind = KINDS.get(key) or {}
    who = " ".join("@" + m for m in mention)
    L = [MARK, (f"{who} reminder" if who else "Reminder") + f" {n + 1}: this alert has been open for **{int(days)} days** "
               "and it needs you personally.", "", do(key)]
    if kind.get("meanwhile"):
        L += ["", "Meanwhile: " + kind["meanwhile"]]
    L += ["", "It closes by itself when the condition clears; the next reminder comes in "
              f"{cfg['remind_every_days']:g} days (`alerts` in data/schedule.json)."]
    return "\n".join(L)


def _gh(*args, stdin=None):
    r = subprocess.run(["gh", *args], input=stdin, capture_output=True, text=True, timeout=60)
    if r.returncode:
        raise RuntimeError(f"gh {' '.join(args[:3])}: {(r.stderr or r.stdout).strip()[:300]}")
    return r.stdout


def remind(now=None, dry_run=False, gh=_gh, env=None, cfg=None):
    """Post the reminders that are due. Returns the issue numbers reminded (or that would be, with dry_run)."""
    env = os.environ if env is None else env
    now = now or datetime.now(timezone.utc)
    cfg = cfg or config()
    repo = env.get("GITHUB_REPOSITORY")
    if not repo:
        print("alert reminders skipped: GITHUB_REPOSITORY not set (local run)")
        return []
    if quiet(now, cfg["quiet_hours_utc"]):
        print(f"alert reminders: quiet hours ({cfg['quiet_hours_utc'][0]:02d}-{cfg['quiet_hours_utc'][1]:02d} UTC)")
        return []
    issues = json.loads(gh("api", "-X", "GET", f"repos/{repo}/issues", "-f", f"labels={LABEL}", "-f", "state=open",
                           "-f", "per_page=100") or "[]")
    old = [i for i in issues if due([i], {}, now, cfg)]         # old enough; the comments decide the rest
    last = {}
    for i in old:
        comments = json.loads(gh("api", "-X", "GET", f"repos/{repo}/issues/{i['number']}/comments", "-f", "per_page=100") or "[]")
        mine = [c for c in comments if isinstance(c, dict) and MARK in str(c.get("body"))]
        last[i["number"]] = (max((c.get("created_at") or "" for c in mine), default=None) or None, len(mine))
    mention = cfg["mention"] or [m for m in [env.get("GITHUB_REPOSITORY_OWNER") or repo.split("/")[0]] if m]
    done = []
    for issue, days, n in due(old, last, now, cfg):
        text = body(issue, days, n, mention, cfg)
        print(f"alert reminder {n + 1} for #{issue['number']} {issue.get('title')!r} ({int(days)} days open)")
        if not dry_run:
            gh("api", "-X", "POST", f"repos/{repo}/issues/{issue['number']}/comments", "--input", "-",
               stdin=json.dumps({"body": text}))
        done.append(issue["number"])
    if not done:
        print(f"alert reminders: none due ({len(issues)} open alert(s))")
    return done


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("cmd", choices=["remind"])
    ap.add_argument("--dry-run", action="store_true")
    a = ap.parse_args(argv)
    try:
        remind(dry_run=a.dry_run)
    except Exception as e:                      # a reminder must never fail the pipeline run
        print(f"alert reminders failed: {type(e).__name__}: {e}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
