"""Reminders for alert issues nobody has acted on.

The pipeline's only voice is a GitHub issue labelled `pipeline-alert` (.github/actions/alert): opened once, updated in
place. One notification is easy to miss, and the hold of 2026-10-22 (issue #51) then sat for two months while the
prices aged. So an alert that stays open is said again: once it is `remind_after_days` old, and then every
`remind_every_days`, the pipeline adds a comment that mentions the owner (GitHub sends a mention by e-mail and as a
phone notification, whatever the watch settings of the repository are) and says how long it has been open and what the
pipeline is doing meanwhile. Cadence in data/schedule.json `alerts`; who is mentioned: `alerts.mention` (GitHub
logins), else the repository's owner.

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
# what the pipeline does while each kind of alert is open (the first word of the title, in brackets, is the key)
MEANWHILE = {
    "gates-hold": "The published prices stay live. Other departments are still crawled and published when they come due, "
                  "and the held ones are crawled afresh once the hold is a week old, but a snapshot that fails the same "
                  "gate again will be held again until the rule or threshold is looked at.",
    "stale-prices": "Volunteers are seeing the prices of the last publish; the app says how old they are.",
    "tests-failed": "The pipeline keeps running the code on main as it is.",
    "schedule-gap": "The pipeline only runs when GitHub's own schedule fires, hours apart.",
}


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
    who = " ".join("@" + m for m in mention)
    L = [MARK, f"{who} reminder {n + 1}: this alert has been open for **{int(days)} days** and still needs a decision."
         if who else f"Reminder {n + 1}: this alert has been open for **{int(days)} days** and still needs a decision."]
    if MEANWHILE.get(key):
        L += ["", MEANWHILE[key]]
    L += ["", "What to do is in the issue text above (the newest report is at its end). It closes by itself when the "
              f"condition clears; the next reminder comes in {cfg['remind_every_days']:g} days "
              "(`alerts` in data/schedule.json)."]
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
