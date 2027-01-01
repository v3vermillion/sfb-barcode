"""Single entry point for GitHub Actions (and for Claude Code): one Walmart budget, one queue.

  python -m crawler.ci --plan continue|full|core|approve|identify|audit|size|status|peek|finish [--budget-min N]

continue  (default) do the one thing the data-store asks for, chosen by decide(): size, crawl, build,
          recheck, start-full, start-core, audit, identify or none. Safe to run at any time.
full/core start a crawl of every / the core departments (resumes instead when one is in progress)
approve   publish the current candidate although the gates hold (manual override)
identify  refresh the Open Food Facts identification data and the equivalent prices
audit     live re-check of a sample of published prices (crawler/audit.py)
size      one call per department to record Walmart's page counts (crawler/sizing.py)
status    print progress and what the next `continue` would do
peek      no side effects: print `work=<kind>` from whatever small files exist under $SFB_STORE
          (the workflow fetches them through the API before checking the branch out); also raises the
          stale-prices alert. A kind of `inspect` means state/run.json is unreadable: run the full job so
          it fails loudly instead of guessing.
finish    after `python -m crawler.review run`: qa.finalize() then publish or hold

Decision order, thresholds from data/schedule.json: see decide().

Outputs written to $GITHUB_OUTPUT (every run writes all of them):
  work            the kind of work chosen (decide() result, or the plan name)
  next            `continue` when another run should be chained right away (crawl paused on budget or
                  by Walmart rate limiting, crawl finished, snapshot published); `full`/`core` when that manual plan found a finished
                  crawl waiting to be built and built it first; else empty
  review          `pending` when a sample review + `--plan finish` must follow, else `none`
  alert           alert key to open/update, or `none`
  alert_title     issue title (after the "[key]" prefix)
  alert_body_file absolute path of a markdown file holding the body (outside the store)
  resolve         comma-separated alert keys whose condition cleared this run (may be empty)

Alert keys (one GitHub issue per key, label pipeline-alert, see .github/actions/alert). crawler/alerts.py KINDS is the
whole list with who each one is for and the one thing to do; since 2026-12-22 an issue opens only when the pipeline
could not get around the problem by itself:
  gates-hold          the gates held the same department's crawl twice in a row (a first hold is only reported: the
                      department keeps its published prices and is crawled afresh a week later)
  review-key-invalid / review-credits / review-key-missing / review-model
                      the sample review cannot run (key, credits, model); the candidate publishes on the deterministic
                      gates alone after sample_review.unavailable_grace_days
  walmart-key         Walmart answers 401/403, the WM_* secrets are missing, or it rate limited every run for
                      health.THROTTLE_PERSON_DAYS: Walmart jobs wait, one call tries again every health.RETRY_HOURS
  crawl-truncated     the same department ended early or was refused in two crawls in a row (the first time it is
                      set aside, the rest publishes, and it is crawled afresh a week later)
  audit-failed        the live audit could not run AUDIT_ERRORS_ALERT times in a row for another reason than the key
  stale-prices        the published snapshot is older than schedule.stale_days and the pipeline is not getting a new one
  data-store-size     the data-store branch is past 1 GB after everything that can be rebuilt was removed
  snapshot-archive    a published snapshot could not be kept as a GitHub Release in health.ARCHIVE_ALERT_AFTER tries
  pipeline-failed     a run failed and so did its automatic retry (raised by the workflow; a job that crashes twice is
                      stepped over, see crawler/health.py)
  deploy-failed / deploy-mismatch / search-gold   raised by deploy-app.yml
  tests-failed        raised by tests.yml on main
Retired (alerts.RETIRED: fixed by the pipeline itself, closed if still open): schedule-gap, throttled, audit-regression,
accuracy-budget.
Resolution: published -> gates-hold, review-*, stale-prices (a publish under the review grace keeps the review-* issues
open); a crawl without leftovers -> crawl-truncated; audit ok -> audit-failed; Walmart answering -> walmart-key; a run
that ends well with no job stepped over -> pipeline-failed.

Local use: WM_CONSUMER_ID / WM_PRIVATE_KEY set and SFB_STORE pointing at a data-store checkout.
"""
import argparse, shutil, hashlib, inspect, json, os, subprocess, tempfile, time
from datetime import datetime, timezone
from pathlib import Path

from . import alerts as alert_kinds, crawl, health, process, qa, identify, quota, store, storeprice
from .wm import DailyLimit

DATA = Path(__file__).resolve().parent.parent / "data"
SCHEDULE = DATA / "schedule.json"
CONFIG_FILES = (DATA / "gates.json", DATA / "sentinels.json", DATA / "categories.json")
SCHEDULE_DEFAULTS = {"full_every_days": 30, "core_every_days": 30, "audit_every_days": 7, "identify_every_days": 30,
                     "sizing_every_days": 30, "stale_days": 45, "finished_first_hours": 12, "budget_min": 300,
                     "rollback_pause_days": 7, "hold_recrawl_days": 7}
KINDS = ("size", "crawl", "build", "recheck", "start-full", "start-core", "start-refresh", "audit", "identify", "store", "lookup", "none")
PLANS = ("continue", "full", "core", "approve", "identify", "audit", "size", "status", "peek", "finish", "rollback", "store", "lookup")
# gates.json statuses that mean "held, waiting for a decision" (new qa: hold; old qa: needs_review / awaiting_approval)
HOLD_STATUSES = ("hold", "needs_review", "awaiting_approval")
CANDIDATE_STATES = ("built", "needs_review", "awaiting_approval")
SIZING_ERROR_RETRY_DAYS = 1
# a hold that qa marked transient (live check or review could not run) is re-checked this often, not every 30 min
TRANSIENT_RETRY_HOURS = 6
AUDIT_ERRORS_ALERT = 12         # consecutive failed audit attempts (one per TRANSIENT_RETRY_HOURS: three days) before audit-failed
# work that gets a new price list published; while the next run does one of these, old prices are being dealt with
WHOLE_RUN = "(the whole run)"   # a held run whose state names no department is counted under this name
FRESHENING = ("size", "crawl", "build", "recheck", "start-full", "start-core", "start-refresh")
PUBLISH_RESOLVES = ("gates-hold", "review-key-missing", "review-key-invalid", "review-credits", "review-model", "stale-prices")
REVIEW_ALERTS = ("review-key-missing", "review-key-invalid", "review-credits", "review-model")

# store paths (functions, so a reloaded store.ROOT is honoured)
_state_path = lambda: store.ROOT / "state" / "run.json"
_manifest_path = lambda: store.ROOT / "build" / "published" / "manifest.json"
_gates_path = lambda: store.ROOT / "build" / "candidate" / "gates.json"
_report_path = lambda: store.ROOT / "build" / "candidate" / "report.md"
_verdict_path = lambda: store.ROOT / "build" / "candidate" / "review-verdict.json"
_sizing_path = lambda: store.ROOT / "sizing.json"
_audit_path = lambda: store.ROOT / "audit" / "latest.json"
_identify_path = lambda: store.ROOT / "identify" / "latest.json"
_store_prices_path = lambda: store.ROOT / "store_prices" / "latest.json"
_cadence_path = lambda: store.ROOT / "state" / "cadence.json"


# ----------------------------------------------------------------------------- outputs

OUTPUT_KEYS = ("work", "next", "review", "alert", "alert_title", "alert_body_file", "resolve")
_outputs = {}


def _reset_outputs(work):
    _outputs.clear()
    _outputs.update({"work": work, "next": "", "review": "none", "alert": "none", "alert_title": "", "alert_body_file": "",
                     "resolve": []})


def out(key, val):
    """Append one key to $GITHUB_OUTPUT (kept for callers; the plan paths use set_out/flush_outputs)."""
    p = os.environ.get("GITHUB_OUTPUT")
    if p:
        with open(p, "a") as f:
            f.write(f"{key}={val}\n")


def set_out(key, val):
    _outputs[key] = val


def resolve(*keys):
    for k in keys:
        if k not in _outputs["resolve"]:
            _outputs["resolve"].append(k)


def alert(key, title, body):
    """Raise one alert for this run (the first one wins; a later call is logged, not lost silently)."""
    if _outputs.get("alert") not in (None, "none"):
        print(f"alert {key} not raised: {_outputs['alert']} already raised this run")
        return
    tmp = Path(os.environ.get("RUNNER_TEMP") or tempfile.gettempdir())
    tmp.mkdir(parents=True, exist_ok=True)
    p = tmp / f"sfb-alert-{key}.md"
    p.write_text(body if body.endswith("\n") else body + "\n")
    _outputs.update({"alert": key, "alert_title": title, "alert_body_file": str(p)})
    print(f"alert: [{key}] {title}")


def flush_outputs():
    for k in OUTPUT_KEYS:
        v = _outputs.get(k, "")
        if k == "resolve":
            v = ",".join(v or [])
        out(k, v)


def summary(text):
    p = os.environ.get("GITHUB_STEP_SUMMARY")
    if p:
        with open(p, "a") as f:
            f.write(text + "\n")
    print(text)


# ----------------------------------------------------------------------------- inputs

def schedule():
    """data/schedule.json over the defaults; an unreadable file falls back to the defaults. The `refresh` object is
    passed through as it is (crawler/cadence.py config() validates it): without it the owner's fixed monthly interval
    (refresh.fixed_days, 2026-10-19) never reached decide() or the audit, and the measured planner re-crawled
    departments every 5 to 11 days (audit W2-001, 2026-10-21). `volunteer_hours` is not passed yet: the pace cap it
    sets needs the crawl's pace analysis to tell a capped run from a clean one first (see docs/DECISIONS.md 2026-10-21)."""
    cfg = dict(SCHEDULE_DEFAULTS)
    try:
        raw = json.loads(SCHEDULE.read_text()) if SCHEDULE.exists() else {}
    except (OSError, ValueError) as e:
        print(f"warning: {SCHEDULE} unreadable ({e}); using defaults")
        raw = {}
    if not isinstance(raw, dict):
        print(f"warning: {SCHEDULE} is not an object; using defaults")
        raw = {}
    for k in SCHEDULE_DEFAULTS:
        v = raw.get(k)
        if isinstance(v, (int, float)) and not isinstance(v, bool) and v >= 0:
            cfg[k] = v
    if isinstance(raw.get("refresh"), dict):
        cfg["refresh"] = raw["refresh"]
    if isinstance(raw.get("lookup"), dict):
        cfg["lookup"] = raw["lookup"]       # the daily barcode lookup (crawler/lookup.py config() validates it)
    return cfg


def _local_hash(files=None):
    """sha256 over the bytes of the gate config files in order (gates, sentinels, categories; a missing file
    hashes as empty), each followed by NUL. This is qa.config_hash()'s formula, kept identical on purpose."""
    h = hashlib.sha256()
    for p in (CONFIG_FILES if files is None else files):
        p = Path(p)
        h.update(p.read_bytes() if p.exists() else b"")
        h.update(b"\0")
    return h.hexdigest()


def config_hash():
    """Hash of data/gates.json + data/sentinels.json + data/categories.json. qa.check() stores it in
    gates.json; decide() re-evaluates a held candidate when it no longer matches the current files.
    qa's own function is used when it exists (one formula, one truth); otherwise the identical local one."""
    fn = getattr(qa, "config_hash", None)
    if callable(fn):
        try:
            return fn()
        except Exception as e:  # a hashing problem must never stop the pipeline; a mismatch only causes a recheck
            print(f"warning: qa.config_hash failed ({e}); using the local formula")
    return _local_hash()


def _load(path):
    """-> (obj or None, 'ok' | 'missing' | 'unreadable: ...')."""
    if not path.exists():
        return None, "missing"
    try:
        return json.loads(path.read_text()), "ok"
    except (OSError, ValueError) as e:
        return None, f"unreadable: {e}"


def _scope():
    """[{"name", "consumable"}] for every department in data/categories.json (the per-department cadence's scope)."""
    try:
        return [{"name": d["name"], "consumable": bool(d.get("consumable", True))} for d in store.config()["departments"]]
    except (OSError, ValueError, KeyError, TypeError):
        return []


def volunteer_cap(cfg, now):
    """The per-minute cap the pipeline keeps to during volunteer hours (schedule.json volunteer_hours: tz, days
    1=Monday..7, from, to, per_min), so the app's live checks (the same Walmart key, through the Worker) are not
    starved while volunteers work. None outside those hours or without the setting."""
    vh = (cfg or {}).get("volunteer_hours")
    if not isinstance(vh, dict):
        return None
    try:
        from zoneinfo import ZoneInfo
        local = now.astimezone(ZoneInfo(str(vh.get("tz") or "America/New_York")))
        days = {int(d) for d in (vh.get("days") or [1, 2, 3, 4, 5])}
        h1, m1 = (int(x) for x in str(vh.get("from") or "08:00").split(":")[:2])
        h2, m2 = (int(x) for x in str(vh.get("to") or "17:00").split(":")[:2])
        per_min = int(vh.get("per_min") or 3)
    except (ValueError, TypeError, KeyError):
        return None
    if local.isoweekday() not in days:
        return None
    minute = local.hour * 60 + local.minute
    return per_min if h1 * 60 + m1 <= minute < h2 * 60 + m2 else None


def _departments():
    """Ids sizing.json must cover: every department, and every child node of a split one."""
    try:
        out = []
        for d in store.config()["departments"]:
            out.append(str(d["id"]))
            out.extend(str(u["id"]) for u in d.get("split") or [])
        return out
    except (OSError, ValueError, KeyError, TypeError):
        return None


def inputs():
    """Everything decide() needs, read from the store (missing or unreadable files become None)."""
    files = {"state": _state_path(), "manifest": _manifest_path(), "sizing": _sizing_path(), "audit": _audit_path(),
             "gates": _gates_path(), "identify": _identify_path(), "store_prices": _store_prices_path(),
             "cadence": _cadence_path(), "lookup": store.ROOT / "lookup" / "latest.json"}
    objs, status = {}, {}
    for k, p in files.items():
        objs[k], status[k] = _load(p)
    objs["status"] = status
    objs["cfg"] = schedule()
    objs["config_hash"] = config_hash()
    objs["rules"] = build_rules()
    objs["departments"] = _departments()
    objs["scope"] = _scope()
    return objs


# ----------------------------------------------------------------------------- time helpers

def utcnow():
    return datetime.now(timezone.utc)


def _parse_ts(s):
    if not isinstance(s, str) or not s.strip():
        return None
    try:
        dt = datetime.fromisoformat(s.strip().replace("Z", "+00:00"))
    except ValueError:
        return None
    return dt if dt.tzinfo else dt.replace(tzinfo=timezone.utc)


def age_days(stamp, now):
    """Days between an ISO timestamp and now; None when the stamp is missing or unparseable."""
    dt = _parse_ts(stamp)
    if dt is None:
        return None
    if now.tzinfo is None:
        now = now.replace(tzinfo=timezone.utc)
    return (now - dt).total_seconds() / 86400


def _first_stamp(obj, keys):
    if not isinstance(obj, dict):
        return None
    for k in keys:
        if isinstance(obj.get(k), str):
            return obj[k]
    return None


def _stale(obj, keys, every_days, now):
    """True when obj is missing, carries no parseable timestamp under keys, or is older than every_days."""
    age = age_days(_first_stamp(obj, keys), now)
    return age is None or age > every_days


def sizing_entries(sizing):
    if not isinstance(sizing, dict):
        return {}
    inner = sizing.get("departments")
    if isinstance(inner, dict):
        sizing = inner
    return {str(k): v for k, v in sizing.items() if isinstance(v, dict)}


def sizing_stale(sizing, cfg, now, departments=None):
    """Sizing is due when the file is missing, a department has no entry, an entry is older than
    sizing_every_days (or unparseable), or an errored entry is older than a day."""
    entries = sizing_entries(sizing)
    if not entries:
        return True
    if departments and any(str(d) not in entries for d in departments):
        return True
    for e in entries.values():
        age = age_days(e.get("checked"), now)
        if age is None or age > cfg["sizing_every_days"]:
            return True
        if e.get("error") and age > SIZING_ERROR_RETRY_DAYS:
            return True
    return False


# ----------------------------------------------------------------------------- the decision

def standing_hold(state, manifest, gates):
    """The gates.json of a candidate that is held and not published (state in CANDIDATE_STATES and the gates record a
    hold for it), else None. Whether it should be re-checked is decide()'s business; this only says a hold stands."""
    if not isinstance(state, dict) or state.get("status") not in CANDIDATE_STATES or not isinstance(gates, dict):
        return None
    if isinstance(manifest, dict) and state.get("run_id") and manifest.get("version") == state.get("run_id"):
        return None
    return gates if gates.get("status") in HOLD_STATUSES else None


def hold_since(state, gates):
    """When the standing hold began: the gates' own stamp (finalized, else checked), else the last time the run's state
    was written. None when neither is readable: such a hold counts as old, so it never keeps a crawl from starting."""
    return _first_stamp(gates, ("finalized", "checked")) or _first_stamp(state, ("updated",))


def build_rules():
    """Today's build rules (process.build_hash: the listing rules and the code that builds a candidate), or None when
    they cannot be read: decide() then compares nothing and every hold keeps its window."""
    try:
        return process.build_hash()
    except (OSError, ValueError, TypeError, AttributeError) as e:
        print(f"warning: build rules not hashed ({type(e).__name__}: {e}); holds keep their window")
        return None


def rules_changed(recorded, rules):
    """True when a hold was judged by other build rules than today's (`rules`, build_rules()). A hold recorded before
    holds kept their rules (2026-12-23) counts as changed. rules None (not known, or a caller that does not compare):
    never."""
    return bool(rules) and recorded != rules


# The gates only the build decides: a rule that was fixed can change their result for the same Walmart answers. Not
# among them: departments_complete (Walmart cut the crawl short), live_match (prices moved since the crawl) and
# sample_review; a hold for one of those is not ended by a change of rules.
BUILD_GATES = frozenset(("price_drift", "item_count", "category_counts", "sentinels", "size_parse",
                         "line_outliers", "aisle_units", "carried_rejudged"))


def failed_gates(hold):
    """The names of the gates a hold failed: from a gates.json ({"gates": {name: {"pass": False}}}) or from an entry of
    state.held_over / manifest.held ({"gate": "a, b"})."""
    if not isinstance(hold, dict):
        return []
    if isinstance(hold.get("gates"), dict):
        return sorted(n for n, x in hold["gates"].items() if isinstance(x, dict) and x.get("pass") is False)
    return [g.strip() for g in str(hold.get("gate") or "").split(",") if g.strip()]


def walmart_cut_short(gates):
    """True when a candidate's only failed gate is departments_complete and nothing in it is the build's to decide:
    Walmart cut the crawl short, and building the same pages again changes nothing. Not so when the gate names a
    department refused for coming back without Walmart's own price (qa.department_problems): process.build decides
    that from the pipeline's records of earlier crawls (refusal_confirmed, docs/DECISIONS.md 2027-01-01)."""
    if failed_gates(gates) != ["departments_complete"]:
        return False
    g = gates["gates"].get("departments_complete") if isinstance(gates.get("gates"), dict) else None
    return "came back without Walmart's own price" not in str((g or {}).get("detail") or "")


def released(hold, rules):
    """True when a hold's departments need not wait out hold_recrawl_days: every gate it failed is one the build decides
    (BUILD_GATES) and the build rules have changed since (rules_changed), so the next crawl is judged differently. A
    crawl costs Walmart calls, so nothing else ends the wait: not a hold Walmart caused, not an unknown gate."""
    failed = failed_gates(hold)
    return bool(failed) and all(g in BUILD_GATES for g in failed) and rules_changed(hold.get("rules"), rules)


def held_departments(state, manifest, gates, cfg, now, rules=None):
    """{department name: days held} for the departments whose fresh crawl the gates are holding back and that are not due
    for another crawl yet: the departments of a held candidate (state.departments, since the gates' stamp), the ones a
    held candidate left behind when another crawl replaced it (state.held_over, written by _crawl) and the ones a
    publish set aside (manifest.held). An entry older than schedule.hold_recrawl_days, or without a readable date, is
    left out: that department is crawled again like any other that is due, and the fresh crawl replaces the held one.
    So is an entry the build rules have released (rules: today's, see released)."""
    cfg = {**SCHEDULE_DEFAULTS, **(cfg or {})}
    limit = cfg.get("hold_recrawl_days", 7)
    out = {}
    hold = standing_hold(state, manifest, gates)
    if hold and not released(hold, rules):
        age = age_days(hold_since(state, hold), now)
        if age is not None and age <= limit:
            for d in state.get("departments") or []:
                if isinstance(d, dict) and d.get("name"):
                    out[d["name"]] = age
    for src in (state.get("held_over") if isinstance(state, dict) else None,
                manifest.get("held") if isinstance(manifest, dict) else None):
        for name, v in (src.items() if isinstance(src, dict) else ()):
            age = age_days(v.get("since") if isinstance(v, dict) else None, now)
            if age is not None and age <= limit and not released(v, rules):
                out[name] = min(age, out.get(name, age))
    return out


def held_over(state, manifest, gates, cfg, now, rules=None):
    """What a crawl that starts now must remember (state.held_over): the departments still inside their hold window,
    with the day the hold began and the build rules that judged them, so that replacing a held candidate does not make
    its departments due again at once. Not the ones the build rules have released (rules: today's, see released)."""
    limit = {**SCHEDULE_DEFAULTS, **(cfg or {})}.get("hold_recrawl_days", 7)
    out = {}
    hold = standing_hold(state, manifest, gates)
    if hold and not released(hold, rules):
        since = hold_since(state, hold)
        age = age_days(since, now)
        if age is not None and age <= limit:
            failed = failed_gates(hold)
            for d in state.get("departments") or []:
                if isinstance(d, dict) and d.get("name"):
                    out[d["name"]] = {"since": since, "run_id": state.get("run_id"), "gate": ", ".join(failed) or None,
                                      **({"rules": hold["rules"]} if hold.get("rules") else {})}
    prev = state.get("held_over") if isinstance(state, dict) and isinstance(state.get("held_over"), dict) else {}
    for name, v in prev.items():
        age = age_days(v.get("since") if isinstance(v, dict) else None, now)
        if age is not None and age <= limit and not released(v, rules):
            out.setdefault(name, v)
    return out


def due_departments(manifest, cadence, cfg, scope, now, held=None):
    """The departments whose last crawl (manifest.departments, else the publish dates) is older than their refresh
    interval (state/cadence.json, else the legacy core/full cadence). scope: [{"name", "consumable"}]. Returns
    (due names in scope order, every department due). held (held_departments): departments left out because the gates
    hold their fresh crawl and it is not time to crawl them again."""
    from . import cadence as cad
    cfg = {**SCHEDULE_DEFAULTS, **(cfg or {})}
    manifest = manifest if isinstance(manifest, dict) else {}
    dates = manifest.get("departments") if isinstance(manifest.get("departments"), dict) else {}
    fallback_full = manifest.get("full_published") or manifest.get("published")
    due = []
    for d in scope or []:
        name = d.get("name")
        if held and name in held:
            continue
        entry = dates.get(name)
        when = entry.get("crawled") if isinstance(entry, dict) else None
        if when is None:
            # a department with no date of its own was last crawled before per-department dates existed, so no later
            # than the last full publish. (It used to be dated by the last publish of any kind when consumable, for the
            # old core publishes; every publish now stamps the departments it crawled, so each refresh moved that date
            # on and Food, Pharmacy, Personal Care and Pets never came due: audit W2-001, 2026-10-21.)
            when = fallback_full
        age = age_days(when, now)
        if age is None or age > cad.interval_for(name, cadence, bool(d.get("consumable")), cfg) \
                or cad.recrawl_due(name, cadence, when, age, cfg):     # the last audit found its prices drifted
            due.append(name)
    return due, bool(scope) and len(due) == len(scope)


def decide(state, manifest, sizing, audit_latest, gates, cfg, now, *, current_hash=None, identify_latest=None,
           departments=None, store_latest=None, cadence=None, scope=None, lookup_latest=None, rules=None):
    """Pure: pick the one kind of work the next run should do.

    Inputs are the parsed JSON files (or None when missing/unreadable): state/run.json, build/published/manifest.json,
    sizing.json, audit/latest.json, build/candidate/gates.json; cfg is data/schedule.json; now is tz-aware.
    Keyword extras: current_hash (hash of the gate config, see config_hash(); computed from the repo files when None),
    identify_latest (identify/latest.json, written by the identify plan), departments (ids that sizing must cover).
    Missing or unreadable inputs bias towards doing work, never towards "none".

    Returns one of: size, crawl, build, recheck, start-full, start-refresh, start-core, audit, identify, store, lookup, none
    (ci.KINDS).
     1. crawling: "size" when sizing is missing/stale, else "crawl"
     2. crawled: "build"
     3. a candidate exists (built / needs_review / legacy awaiting_approval) and was not published for this run_id:
        "recheck" when gates.json is missing, has no config_hash, its config_hash differs from the current one,
        or it does not record a hold (an unfinished review/publish); a hold that qa marked `transient` (the live
        check or the sample review could not run) is rechecked once its stamp is TRANSIENT_RETRY_HOURS old;
        otherwise the hold stands (until the config changes, the candidate is approved, or a newer crawl replaces it)
        and the decision goes on with 4 to 8: a hold stops nothing else (2026-12-22; it used to answer "none" here,
        which froze every department, the audit and the store prices behind one held department for two months)
     4. no crawl in progress, and no rollback within rollback_pause_days:
        with the department scope (data/categories.json, always in production): "start-full" when there is no manifest,
        a date is unreadable or every department is due, "start-refresh" when some are (due_departments: a department's
        last crawl older than refresh.fixed_days, else its planned interval, else the legacy floors below). A department
        whose fresh crawl the gates hold (the departments of a held candidate; the ones a publish set aside,
        manifest.held) is not crawled again until the hold is hold_recrawl_days old (held_departments), so the owner has
        that long to approve or to fix a rule, and after it the stale candidate is replaced by a fresh crawl;
        without the scope (legacy): "start-full" when the last full publish (manifest full_published, else published) is
        older than full_every_days (or a date is unreadable); "start-core" when the last publish of any kind is older
        than core_every_days; neither while a hold younger than hold_recrawl_days stands
     5. "audit" when a manifest exists and audit/latest.json is missing or older than audit_every_days
        (TRANSIENT_RETRY_HOURS after a failed attempt)
     6. "identify" when a manifest exists and identify/latest.json is missing or older than identify_every_days
     7. "store" when a manifest exists and store prices are due (crawler/storeprice.due: rows left from the last pass,
        or the day the first row of the list comes due again, next_due); data/store.json absent: never
     8. "lookup" when a manifest exists, data/schedule.json has a `lookup` block and the daily lookup of the barcodes
        the app found nowhere is due (crawler/lookup.due: lookup/latest.json older than lookup.every_hours, or
        waiting_retry_hours after a run that left barcodes waiting). It also takes the turn of a job that waits for
        Walmart's call limit (_peek, _continue): behind a crawl it would otherwise not run for weeks
     9. "none"
    """
    cfg = {**SCHEDULE_DEFAULTS, **(cfg or {})}
    state = state if isinstance(state, dict) else None
    manifest = manifest if isinstance(manifest, dict) else None
    status = state.get("status") if state else None

    if status == "crawling":
        return "size" if sizing_stale(sizing, cfg, now, departments) else "crawl"
    if status == "crawled":
        return "build"
    if status in CANDIDATE_STATES:
        published_this_run = bool(manifest and state.get("run_id") and manifest.get("version") == state.get("run_id"))
        if not published_this_run:
            if not isinstance(gates, dict):
                return "recheck"
            current = current_hash if current_hash is not None else config_hash()
            if not gates.get("config_hash") or gates.get("config_hash") != current:
                return "recheck"
            # held by build rules that have changed since: build the same crawl again from its raw pages, once (a
            # candidate whose pages are gone keeps its old rules; its departments are then due for a fresh crawl).
            # Not a hold only Walmart's cutting the crawl short caused: no build changes that (walmart_cut_short)
            if gates.get("status") == "hold" and rules_changed(gates.get("rules"), rules) and gates.get("rules_checked") != rules \
                    and not walmart_cut_short(gates):
                return "recheck"
            if gates.get("status") not in HOLD_STATUSES:
                return "recheck"
            if gates.get("transient") is True and _stale(gates, ("finalized", "checked"), TRANSIENT_RETRY_HOURS / 24, now):
                return "recheck"
            # the hold stands; everything below still runs (other departments, the audit, identification, store prices)

    # no crawl in progress
    held = held_departments(state, manifest, gates, cfg, now, rules)
    hold = standing_hold(state, manifest, gates)
    hold_age = age_days(hold_since(state, hold), now) if hold else None
    fresh_hold = hold_age is not None and hold_age <= cfg.get("hold_recrawl_days", 7)   # a held candidate inside its window
    # a candidate held only because its live check could not run is tried again every few hours (above). A crawl started
    # meanwhile would replace the run and its raw pages, and what was crawled would be crawled again a week later: it
    # waits for that check, for as long as the hold's window. (A run that ends early leaves departments due at once.)
    live = (hold.get("gates") or {}).get("live_match") if hold and isinstance(hold.get("gates"), dict) else None
    awaiting = bool(hold) and hold.get("transient") is True and fresh_hold and isinstance(live, dict) \
        and str(live.get("detail") or "").startswith("live check unavailable")
    age = age_days(manifest.get("published"), now) if manifest else None
    # weekly core publishes keep `published` young, so the monthly full crawl keys off the last full publish
    full_age = age_days(manifest.get("full_published") or manifest.get("published"), now) if manifest else None
    # a rollback holds new crawl starts for rollback_pause_days (a week), so the restored prices stay live while the
    # cause is fixed (it used to be one core period, which the monthly cadence of 2026-10-19 would have made a month)
    since_rollback = age_days(manifest.get("rolled_back_at"), now) if manifest else None
    paused = since_rollback is not None and since_rollback <= cfg.get("rollback_pause_days", 7)
    if scope:
        # per-department cadence (crawler/cadence.py): refresh what is older than its interval, all of it = a full crawl
        due, all_due = due_departments(manifest, cadence, cfg, scope, now, held=held)
        if not paused and (manifest is None or age is None):
            if not fresh_hold:                  # nothing published yet: a held first candidate keeps its window too
                return "start-full"
        elif not paused and all_due and not awaiting:
            return "start-full"
        elif not paused and due and not awaiting:
            return "start-refresh"
    elif not fresh_hold:
        if not paused and (manifest is None or age is None or full_age is None or full_age > cfg["full_every_days"]):
            return "start-full"
        if not paused and age > cfg["core_every_days"]:
            return "start-core"
    if manifest is None:
        return "none"                           # nothing published: no audit, identification or store prices to refresh
    audit_every = cfg["audit_every_days"]
    if isinstance(audit_latest, dict) and audit_latest.get("status") == "error":
        audit_every = TRANSIENT_RETRY_HOURS / 24      # a failed audit is retried every few hours, not every 30 minutes
    if _stale(audit_latest, ("checked", "date", "finished", "run_at", "timestamp", "time", "created", "updated"),
              audit_every, now):
        return "audit"
    if _stale(identify_latest, ("refreshed", "checked", "date", "updated"), cfg["identify_every_days"], now):
        return "identify"
    if manifest is not None and storeprice.due(store_latest, now):
        return "store"
    if lookup_due(cfg, lookup_latest, now):
        return "lookup"                         # the daily barcode lookup (crawler/lookup.py): after everything else
    return "none"


def lookup_due(cfg, lookup_latest, now):
    """True when data/schedule.json has a `lookup` block and the daily barcode lookup is due (lookup/latest.json)."""
    from . import lookup
    return isinstance((cfg or {}).get("lookup"), dict) and lookup.due(lookup_latest, cfg["lookup"], now)


def decide_from(inp, now=None):
    return decide(inp["state"], inp["manifest"], inp["sizing"], inp["audit"], inp["gates"], inp["cfg"], now or utcnow(),
                  current_hash=inp["config_hash"], identify_latest=inp["identify"], departments=inp["departments"],
                  store_latest=inp.get("store_prices"), cadence=inp.get("cadence"), scope=inp.get("scope"),
                  lookup_latest=inp.get("lookup"), rules=inp.get("rules"))


def due_now(inp, now):
    """(due department names, every department due) as decide() sees them: the held departments left out."""
    held = held_departments(inp.get("state"), inp.get("manifest"), inp.get("gates"), inp.get("cfg"), now, inp.get("rules"))
    return due_departments(inp.get("manifest"), inp.get("cadence"), inp.get("cfg"), inp.get("scope"), now, held=held)


def _describe(inp, now):
    st = inp["state"] or {}
    man = inp["manifest"] or {}
    man_age = age_days(man.get("published"), now)
    gates = inp["gates"] or {}
    L = [f"- state: {st.get('status') or inp['status']['state']} run_id={st.get('run_id') or '-'}",
         f"- manifest: {man.get('version') or inp['status']['manifest']}"
         + (f", published {man_age:.1f} d ago" if man_age is not None else ""),
         f"- sizing: {inp['status']['sizing']}" + ("" if sizing_stale(inp['sizing'], inp['cfg'], now, inp['departments']) else " (fresh)"),
         f"- audit: {inp['status']['audit']}",
         f"- gates: {gates.get('status') or inp['status']['gates']}"
         + (" (config unchanged)" if gates.get("config_hash") == inp["config_hash"] else " (config changed or no hash)" if gates else "")
         + (" (transient hold: retried every %d h)" % TRANSIENT_RETRY_HOURS if gates.get("transient") is True else ""),
         f"- identify: {inp['status']['identify']}"]
    hold = standing_hold(inp["state"], inp["manifest"], inp["gates"])
    held = held_departments(inp["state"], inp["manifest"], inp["gates"], inp["cfg"], now, inp.get("rules"))
    if hold or held:
        days = age_days(hold_since(inp["state"], hold), now) if hold else None
        limit = {**SCHEDULE_DEFAULTS, **(inp["cfg"] or {})}["hold_recrawl_days"]
        L.append("- hold: " + (f"candidate {st.get('run_id')} held " + (f"{days:.1f} d" if days is not None else "since an unknown date")
                               + f" (its departments are not crawled again for {limit:g} d); " if hold else "")
                 + ("not crawled again yet: " + ", ".join(f"{n} ({d:.1f} d)" for n, d in sorted(held.items())) if held
                    else "no department is waiting on it")
                 + ". A hold stops nothing else: other departments, the audit and the store prices go on.")
    cad = inp.get("cadence")
    if isinstance(cad, dict) and cad.get("departments"):
        due, _ = due_now(inp, now)
        L.append(f"- cadence: plan of {str(cad.get('computed'))[:10]}, expected {cad.get('expected_close_rate')} vs target "
                 f"{cad.get('target_close_rate')} ({'fits' if cad.get('fits') else 'does not fit'}); due: {', '.join(due) or 'none'}")
    L.append(_quota_line(now))
    trouble = health.describe(health.load(), now)
    if trouble:
        L.append(trouble)
    return "\n".join(L)


# ----------------------------------------------------------------------------- store helpers

def compact_store():
    """Replace data-store history with a single commit so the branch never grows."""
    if os.environ.get("SFB_NO_COMMIT") or not (store.ROOT / ".git").exists():
        return
    g = lambda *a: subprocess.run(["git", "-C", str(store.ROOT), *a], check=True, capture_output=True, text=True)
    g("checkout", "-q", "--orphan", "compact")
    g("add", "-A")
    g("commit", "-q", "-m", "compacted snapshot")
    g("push", "-q", "-f", "origin", "HEAD:data-store")


_METER = None


def _meter(kind=None):
    """The run's call meter (crawler/quota.py): one per process, so every job of a run counts into the same ledger and
    stops at the same limit. kind: what the calls from here on are for (size, crawl, gate, audit, store)."""
    global _METER
    if _METER is None:
        _METER = quota.Meter(clock=lambda: utcnow())
    if kind:
        _METER.kind = kind if kind in quota.KINDS else "other"
    return _METER


def _kind(wm, kind):
    """Label the calls a client makes from here on (a client without a meter, as in tests, is left alone)."""
    meter = getattr(wm, "meter", None)
    if meter is not None:
        meter.kind = kind if kind in quota.KINDS else "other"


def _quota_line(now):
    hours, known = quota.load()
    c = quota.config()
    if not known:
        return f"- walmart calls: no ledger yet (limit {c['limit']} in any {c['window_hours']} h)"
    return (f"- walmart calls: {quota.used(hours, now, c['window_hours'])} of {c['limit']} in the last {c['window_hours']} h "
            f"({c['per_day']} a day allowed, {c['reserve']} kept for the app's live check)")


def _quota_blocked(work, now):
    """A sentence when Walmart's daily call limit leaves no room for `work` now; None when it may start."""
    return quota.blocked(work, quota.load()[0], quota.config(), now)


# ----------------------------------------------------------------------------- getting around trouble (crawler/health.py)

_HEALTH = None                                           # this run's copy of state/health.json (main() resets it)
_RUN = {"work": None, "refused": False, "throttled": False, "saved": None}


def _h():
    global _HEALTH
    if _HEALTH is None:
        _HEALTH = health.load()
        _RUN["saved"] = json.dumps(_HEALTH, sort_keys=True)
    return _HEALTH


def _save_health(now, why):
    """Write state/health.json and commit it when it differs from what is on the branch. Never a second failure."""
    h = _h()
    cur = json.dumps(h, sort_keys=True)
    if cur == _RUN.get("saved"):
        return False
    try:
        health.save(h, now)
        _RUN["saved"] = cur
        store.checkpoint(why)
    except Exception as e:                               # noqa: BLE001 - the record is a help, never a second failure
        print(f"health record not saved ({type(e).__name__}: {e})")
        return False
    return True


def _around(inp, work, now):
    """The inputs as decide() must see them to pick what comes after `work`, for a job that is stepped over: its own
    input reads as done for now. For a job of the run in state/run.json the run is parked: nothing of it is done and
    no other crawl starts in its place (decide()'s rollback pause does exactly that), while the audit, the
    identification data and the store prices go on. None: nothing is known to come after `work` (a job kind this
    function has no line for, or a run job with nothing published yet)."""
    stamp = now.isoformat(timespec="seconds")
    inp = dict(inp)
    if work == "audit":
        inp["audit"] = {"status": "stepped-over", "checked": stamp}
    elif work == "identify":
        inp["identify"] = {"refreshed": stamp}
    elif work == "store":
        inp["store_prices"] = {"due": 0, "next_due": "9999-12-31"}
    elif work == "lookup":
        inp["lookup"] = {"status": "stepped-over", "checked": stamp}
    elif work in health.RUN_JOBS and isinstance(inp.get("manifest"), dict):
        inp["state"] = None
        inp["manifest"] = {**inp["manifest"], "rolled_back_at": stamp}
    else:
        return None
    return inp


def _walmart_wait(work, now, h):
    """A sentence when `work` calls Walmart and Walmart is not to be called now: the secrets are missing, the key is
    refused, or run after run was rate limited (health.blocked). None when it may start."""
    if work in health.WALMART_JOBS and not _has_wm_credentials():
        return (f"The repository secrets WM_CONSUMER_ID / WM_PRIVATE_KEY are not set, so {work} waits. The published "
                "price list stays live.")
    return health.blocked(work, h, now)


def _next_work(inp, now, h):
    """decide(), going past the jobs that cannot usefully run now, so that one of them never keeps the others waiting:
    a job that crashed health.CRASHES_BEFORE_STEP_OVER times in a row, until its next try is due (health.RETRY_HOURS:
    it no longer fails a run every 30 minutes), and a job that calls Walmart while Walmart is not to be called
    (_walmart_wait). Returns (work, the crashed jobs stepped over, [(job, why it waits)])."""
    work = decide_from(inp, now)
    crashed, waiting, seen = [], [], inp
    while work != "none":
        if health.stepped_over(h, work, now):
            crashed.append(work)
        else:
            wait = _walmart_wait(work, now, h)
            if not wait:
                break
            waiting.append((work, wait))
        seen = _around(seen, work, now)
        work = decide_from(seen, now) if seen else "none"
        if work in crashed or work in [w for w, _ in waiting]:
            work = "none"
    return work, crashed, waiting


def _walmart_watch(h, now):
    """[walmart-key]: the Walmart conditions only the owner can clear. Raised while one stands, with a body that does
    not change from run to run (the issue is opened once); resolved when none does."""
    w = h.get("walmart") if isinstance(h.get("walmart"), dict) else {}
    days = health.throttle_days(h, now)
    if not _has_wm_credentials():
        title, why = "the Walmart key is missing", "The repository secrets `WM_CONSUMER_ID` and `WM_PRIVATE_KEY` are not set."
    elif isinstance(w.get("refused"), dict):
        title = "Walmart refuses the key"
        why = (f"Since {str(w['refused'].get('since'))[:16]} UTC Walmart answers the pipeline's calls with "
               f"`{w['refused'].get('error')}`. That is what a rotated, expired or revoked key looks like.")
    elif days is not None and days >= health.THROTTLE_PERSON_DAYS and int((w.get("throttled") or {}).get("runs") or 0) >= health.THROTTLE_RUNS:
        title = f"Walmart has rate limited every run for {health.THROTTLE_PERSON_DAYS} days"
        why = (f"Since {str(w['throttled'].get('since'))[:16]} UTC every run ended rate limited (HTTP 429) although each "
               f"waited out Walmart's back-off and the pipeline pauses {health.THROTTLE_PAUSE_HOURS} hours between tries. "
               "The key may be limited or suspended on Walmart's side: the walmart.io dashboard says.")
    else:
        resolve("walmart-key")
        return False
    alert("walmart-key", title,
          alert_kinds.do("walmart-key") + "\n\n" + why + "\n\n"
          f"Meanwhile the published price list stays live and the app works from it. Jobs that call Walmart wait; one "
          f"call tries again every {health.RETRY_HOURS} hours, and this issue closes by itself when Walmart answers.")
    return True


def _crash_watch(h, now):
    """[pipeline-failed] for a job that keeps crashing and is being stepped over (the workflow raises the same key for
    a run that failed twice for any other reason). The body names the job and its error and does not change between
    tries, so the issue is opened once."""
    crashes = h.get("crashes") if isinstance(h.get("crashes"), dict) else {}
    bad = {w: r for w, r in sorted(crashes.items()) if isinstance(r, dict) and int(r.get("count") or 0) >= health.CRASHES_BEFORE_STEP_OVER}
    if not bad:
        return False
    alert("pipeline-failed", "a pipeline job keeps failing: " + ", ".join(bad),
          alert_kinds.do("pipeline-failed") + "\n\n"
          + "\n".join(f"- **{w}** fails since {str(r.get('first'))[:16]} UTC: `{r.get('error')}`" for w, r in bad.items()) + "\n\n"
          f"The pipeline steps over a job that fails twice in a row: it is tried again every {health.RETRY_HOURS} hours and "
          "the other jobs go on meanwhile. The published price list stays live. This issue closes by itself when the "
          "job works again.")
    return True


def _trouble(e, now):
    """A `continue` run ended in an exception. True: it was Walmart refusing the key, which is recorded, said in
    [walmart-key] and not a failure of the run (Walmart jobs wait, one call tries again every health.RETRY_HOURS).
    False: a crash, recorded against the job so that the second in a row makes the pipeline step over it; the caller
    raises it again and the run fails."""
    h = _h()
    work = _RUN.get("work") or "inspect"
    h.pop("running", None)
    refusal = isinstance(e, RuntimeError) and health.is_refusal(e)
    if refusal:
        health.refused(h, e, now)
        _RUN["refused"] = True
        summary(f"**Walmart refused the key** during {work}: `{str(e)[:200]}`. Nothing is lost; Walmart jobs wait and one "
                f"call tries again every {health.RETRY_HOURS} hours. The published price list stays live.")
        _walmart_watch(h, now)
    else:
        rec = health.crashed(h, work, f"{type(e).__name__}: {e}", now)
        print(f"{work} crashed ({rec['count']} in a row): {type(e).__name__}: {e}")
    _save_health(now, f"health: {work} " + ("refused by Walmart" if refusal else "crashed"))
    return refusal


def _begin(work, h, now):
    """Mark `work` as running before it starts, so a run that is killed (out of memory, the 6-hour limit) is counted as
    a crash by the next one (health.settle) instead of being repeated for ever."""
    if work == "none":
        return
    h["running"] = {"work": work, "since": now.isoformat(timespec="seconds")}
    _save_health(now, f"health: {work} started")


def _ended_well(now, plan=None):
    """The plan ran to its end: forget the job's crashes, note that Walmart answered, say what still stands
    ([walmart-key], [pipeline-failed]) and close what does not."""
    h = _h()
    work = _RUN.get("work")
    if _outputs.get("review") == "pending":
        # the sample review and `--plan finish` follow in the same workflow run: the job is not over. Its mark stays, so
        # a review step or a finish that crashes or is killed counts against the job (health.settle in the next run)
        # and is stepped over like any other crash; `finish` takes the mark away when it ends well.
        work = None
    else:
        mark = h.pop("running", None)
        if plan == "finish" and isinstance(mark, dict):
            work = mark.get("work")
    if work and work != "none":
        health.worked(h, work)
    if _METER is not None and _METER.spent and not _RUN["refused"] and not _RUN["throttled"]:
        health.answered(h)
    _walmart_watch(h, now)
    if not _crash_watch(h, now):
        resolve("pipeline-failed")
    _save_health(now, "health")


def _wm():
    """One Walmart client per run, paced by the per-minute cap the last crawl inferred (state.pace.per_min),
    so sizing, crawling, the live gate and the audit all share the same budget and the same cap; every call is counted
    against Walmart's daily limit (crawler/quota.py) and the client stops before the call that would pass it."""
    from .wm import Walmart
    cap = ((store.read_json(_state_path()) or {}).get("pace") or {}).get("per_min")
    quiet = volunteer_cap(schedule(), utcnow())
    if quiet:
        cap = min(int(cap), quiet) if cap else quiet
        print(f"volunteer hours: the pipeline keeps to {cap} calls/min")
    return Walmart(max_per_min=cap, meter=_meter())


def _read_state(strict=True):
    state, status = _load(_state_path())
    if status.startswith("unreadable") and strict:
        raise SystemExit(f"state/run.json is {status}; fix or remove it on the data-store branch")
    return state


def _write_state(state):
    store.write_json(_state_path(), state)


def _read_text(path, default=""):
    try:
        return path.read_text()
    except OSError:
        return default


# ----------------------------------------------------------------------------- work: crawl

def _ensure_sizing(wm, inp, now):
    if sizing_stale(inp["sizing"], inp["cfg"], now, inp["departments"]):
        from . import sizing
        summary("Sizing departments (one call each) before crawling.")
        _kind(wm, "size")
        try:
            sizing.run(wm, now=now)
        finally:
            _kind(wm, "crawl")
        store.checkpoint("sizing refreshed")
        return True
    return False


def _crawl(budget_min, inp, start_plan=None, wm=None):
    """Optionally start a run, size departments when due, then crawl within the budget; chain and alert."""
    from .wm import Throttled, DailyLimit
    state = _read_state()
    if start_plan and state and state.get("status") == "crawled":
        # A finished crawl is waiting to be built; crawl.start() would delete its raw pages. Build it instead and
        # chain the requested crawl (the workflow keeps a named plan over a plain `continue`).
        summary(f"**{start_plan} crawl not started yet:** the finished crawl `{state.get('run_id')}` is waiting to be built. "
                f"Building it now; the {start_plan} crawl starts in the next run.")
        _build()
        set_out("next", start_plan)
        return "built"
    if start_plan and not (state and state.get("status") == "crawling"):
        now = utcnow()
        # a held candidate this crawl replaces: its departments keep their hold window (decide() reads state.held_over)
        over = held_over(state, inp.get("manifest"), inp.get("gates"), inp.get("cfg"), now, inp.get("rules"))
        if start_plan == "refresh":
            due, _ = due_now(inp, now)
            summary(f"- refresh crawl of: {', '.join(due) or 'every department'}")
            crawl.start("refresh", departments=due)
        else:
            crawl.start(start_plan)
        state = _read_state()
        if state and state.get("status") == "crawling":
            crawling = {d.get("name") for d in state.get("departments") or []}
            over = {k: v for k, v in over.items() if k not in crawling}      # a department crawled now is held no longer
            if over:
                state["held_over"] = over
                _write_state(state)
                summary("- held departments not crawled in this run (the gates held their last crawl; they are crawled "
                        f"again {inp['cfg'].get('hold_recrawl_days', 7):g} days after the hold began): " + ", ".join(sorted(over)))
    if not (state and state.get("status") == "crawling"):
        summary("No crawl in progress.")
        return "idle"
    wm = wm or _wm()
    _kind(wm, "crawl")
    now = utcnow()
    try:
        _ensure_sizing(wm, inp, now)
        # between two departments the crawl asks whether to end there with what it has finished (finished_first)
        crawl.ASK_BETWEEN = lambda st: bool(finished_first(st, inp.get("manifest"), inp["cfg"], utcnow(), paused=False))
        try:
            outcome = crawl.run(budget_min, wm=wm)
        finally:
            crawl.ASK_BETWEEN = None
        pace = (store.read_json(_state_path()) or {}).get("pace") or {}
        if pace.get("per_min") or pace.get("inferred"):
            inf = pace.get("inferred") or {}
            summary(f"- pace: {pace.get('per_min') or 'no'}/min cap for the next run; this run: "
                    f"{inf.get('status_429', '?')} x 429, {inf.get('pattern', '?')} pattern, {inf.get('reason', '')}")
    except Throttled as e:
        print(f"paused during sizing: {e}")
        outcome = "throttled"
    except DailyLimit as e:
        print(f"paused during sizing: {e}")
        outcome = "quota"
    state = _read_state() or state
    cut = crawl.truncated(state)
    h, days = _h(), inp["cfg"].get("hold_recrawl_days", 7) if isinstance(inp.get("cfg"), dict) else 7
    if cut:
        # the first time is the pipeline's to deal with: the gates set the department aside, the rest publishes, and it is
        # crawled afresh `hold_recrawl_days` later (Walmart's short answers often are passing). Only a department cut
        # short in two crawls in a row needs a decision about its child categories, which is crawl scope: the owner's.
        repeat = health.again(h, "truncated", _cut_departments(state), state.get("run_id"), utcnow())
        if repeat:
            alert("crawl-truncated", f"{len(repeat)} department(s) cut short or refused in two crawls in a row: " + ", ".join(repeat),
                  alert_kinds.do("crawl-truncated") + "\n\n"
                  f"The crawl `{state.get('run_id')}` could not complete these: Walmart ended them well short of the page count "
                  "it reports itself (even after retrying from the next cursor), or refused the category id:\n\n"
                  + "\n".join(f"- {c}" for c in cut) + "\n\n"
                  f"It is the second crawl in a row for {', '.join(repeat)}, so waiting did not help. Meanwhile the other "
                  "departments publish as usual, and these keep the prices already published and are tried again every "
                  f"{days:g} days. The lasting fix is in data/categories.json: a `split` (child nodes, each crawled on its "
                  "own) for a department that is cut short, or a corrected child node id for one that is refused; the "
                  "running crawl picks the edit up and re-crawls just that department.")
        else:
            summary("- cut short or refused by Walmart in this crawl: " + "; ".join(cut) + ". First time: nobody is asked. "
                    f"The gates set these aside (they keep their published prices), the rest publishes, and they are crawled "
                    f"afresh {days:g} days later.")
    else:
        whole = [d.get("name") for d in state.get("departments") or [] if isinstance(d, dict) and d.get("status") == "done"]
        health.cleared(h, "truncated", whole)
        if not health.repeated(h, "truncated"):
            resolve("crawl-truncated")
    before = int(state.get("throttled_runs") or 0)
    if outcome == "throttled":
        state["throttled_runs"] = before + 1
        _write_state(state)
        _throttled(f"Crawl paused by Walmart rate limiting after the back-off cap ({state.get('calls')} calls so far, "
                   f"{state.get('throttle_wait_s')} s spent waiting on 429s).")
    else:
        if before:
            state["throttled_runs"] = 0
            _write_state(state)
        if outcome == "boundary":
            # stale prices and a department boundary: the run ends with what it has finished, the next run builds it
            if _finished_first(inp, utcnow(), paused=False):
                outcome = "done"
                set_out("next", "continue")
            else:                       # the ask and the close disagreed: nothing is chained, the schedule goes on
                summary("The crawl stopped between two departments and was not ended there; the next scheduled run goes on.")
        elif outcome in ("budget", "done"):
            set_out("next", "continue")
            summary("Crawl paused on budget; chaining the next run." if outcome == "budget"
                    else "Crawl complete; chaining the next run to build and check the snapshot.")
        elif outcome == "quota":
            # nothing is chained: the 30-minute schedule peeks at the ledger and starts the next run when there is room
            c = quota.config()
            when = quota.room_at(quota.load()[0], c, quota.need("crawl", c), utcnow())
            summary(f"Crawl paused at Walmart's daily call limit ({c['limit']} calls in any {c['window_hours']} hours; "
                    f"{c['per_day']} a day allowed, {c['reserve']} kept for the app's live check). Every page fetched is saved; "
                    f"it goes on at about {when.strftime('%Y-%m-%d %H:%M') if when else '?'} UTC.")
            _finished_first(inp, utcnow())
    store.checkpoint(f"{state.get('run_id')} {outcome}")
    return outcome


def _cut_departments(state):
    """The names of the departments crawl.truncated() speaks of."""
    return sorted({d.get("name") for d in (state or {}).get("departments") or []
                   if isinstance(d, dict) and d.get("name")
                   and any(t.get("status") in ("truncated", "failed") for t in (d.get("units") or [d]))})


def _throttled(what):
    """A run ended rate limited (HTTP 429 beyond the per-run wait cap). The first runs chain the next one, which starts
    well spaced because this one sat out Walmart's back-off. After health.THROTTLE_RUNS in a row nothing is chained and
    Walmart jobs wait health.THROTTLE_PAUSE_HOURS (health.blocked): the pipeline slows down by itself instead of asking
    someone to look (it was a [throttled] issue until 2026-12-22). Only rate limiting that lasts
    health.THROTTLE_PERSON_DAYS is Walmart's decision about the key, and is said in [walmart-key]."""
    rec = health.throttled(_h(), utcnow())
    _RUN["throttled"] = True
    if rec["runs"] < health.THROTTLE_RUNS:
        set_out("next", "continue")
        summary(f"{what} {rec['runs']} run(s) in a row; chaining the next run.")
    else:
        summary(f"{what} {rec['runs']} runs in a row: nothing is chained, and the pipeline waits "
                f"{health.THROTTLE_PAUSE_HOURS} hours before it calls Walmart again. Nothing is lost.")


# ----------------------------------------------------------------------------- work: build / check / publish

def _qa_check(wm):
    """qa.check(wm) with the new qa, qa.check() with the old one; statuses normalised to ready|review|hold."""
    fn = qa.check
    try:
        takes_wm = bool(inspect.signature(fn).parameters)
    except (TypeError, ValueError):
        takes_wm = True
    status = fn(wm) if takes_wm else fn()
    if status in ("ready", "review"):
        return status
    if status not in HOLD_STATUSES:
        print(f"warning: qa.check returned {status!r}; treating it as hold")
    return "hold"


def _candidate_complete():
    cand = store.ROOT / "build" / "candidate"
    return store.jsonl_exists(cand / "items.jsonl.gz") and (cand / "stats.json").exists()


def _ensure_identify_data():
    """The build names barcode-only listings from the Open Facts product list (process.fill_placeholder_names): fetch it
    once if it is missing (no Walmart calls). A failed download only means fewer names; the build goes on."""
    if store.jsonl_exists(store.ROOT / "identify" / "products_us.jsonl.gz"):
        return
    try:
        identify.fetch()
    except Exception as e:                          # network or source format: names come from Walmart listings only
        print(f"identification data not fetched ({type(e).__name__}: {e}); placeholder names from Walmart listings only")


def _rules_only_recheck():
    """True when the standing candidate is held and nothing but the build rules changed since its check: the files its
    gates depend on (config_hash) are the ones it was checked with."""
    g = store.read_json(_gates_path())
    return (isinstance(g, dict) and g.get("status") == "hold" and bool(g.get("config_hash")) and g.get("config_hash") == config_hash()
            and not (g.get("transient") is True) and g.get("rules_checked") != build_rules())


def _build(recheck=False):
    state = _read_state()
    if not state:
        raise SystemExit("no run to build")
    raw_dir = store.ROOT / "raw" / str(state.get("run_id") or "")
    if recheck and _candidate_complete() and not raw_dir.is_dir() and _rules_only_recheck():
        # the build rules changed but this crawl's pages are gone: the candidate cannot be built again, and checking it
        # as it stands would spend the live check and a sample review on the same rows. Note that today's rules have
        # seen it (decide() then asks no more) and leave its departments to their next crawl
        g = store.read_json(_gates_path())
        g["rules_checked"] = build_rules()
        store.write_json(_gates_path(), g)
        store.checkpoint(f"{state['run_id']} not rebuilt: its raw pages are gone")
        summary(f"**Held candidate `{state.get('run_id')}` not built again:** the build rules changed, but its raw pages are "
                "gone. Its departments are crawled with the next refresh, where the gates it failed allow that.")
        return g.get("status")
    if not recheck or not _candidate_complete() or raw_dir.is_dir():
        # a recheck follows an edit of data/gates.json, sentinels.json or categories.json; scope and
        # rule edits only take effect through process.build(), so rebuild from the raw pages whenever
        # they still exist (deterministic, no Walmart calls); only a candidate whose raw pages are gone
        # is re-evaluated as it stands
        _ensure_identify_data()
        if recheck and state.get("set_aside"):
            # a re-check judges the whole run again: a rule that was fixed must be able to bring a set-aside department back
            state.pop("set_aside")
            _write_state(state)
        t0 = time.time()
        process.build()
        summary(f"- build: {(time.time() - t0) / 60:.1f} min, peak memory {_peak_rss_gb():.2f} GB "
                f"(runner {_total_ram_gb():.0f} GB)")
    wm = _wm() if _has_wm_credentials() else None
    _kind(wm, "gate")
    status = _qa_check(wm)
    if status == "hold" and _set_aside(state, raw_dir):
        # the hold belonged to some departments only: they keep their published rows, and the rest is built and judged
        # again on the same gates (once per run; a hold that remains is the whole candidate's)
        summary(_read_text(_report_path(), "(no report written)"))
        process.build()
        status = _qa_check(wm)
        state = _read_state() or state
    store.checkpoint(f"{state['run_id']} {'rechecked' if recheck else 'built'}: {status}")
    summary(_read_text(_report_path(), "(no report written)"))
    _after_check(status, state)
    return status


def _set_aside(state, raw_dir):
    """Record in the run's state the departments qa.check() says this hold belongs to (gates.json set_aside_suggested),
    so the rebuild carries their published rows over instead of their fresh crawl. True when there is something to
    rebuild: a suggestion, the raw pages still on disk, and no earlier set-aside in this run."""
    gates = store.read_json(_gates_path())
    suggested = gates.get("set_aside_suggested") if isinstance(gates, dict) else None
    fresh = _read_state() or state
    if not isinstance(suggested, dict) or not suggested or fresh.get("set_aside") or not raw_dir.is_dir():
        return False
    at = utcnow().isoformat(timespec="seconds")
    fresh["set_aside"] = {name: {"gate": (why or {}).get("gate"), "detail": (why or {}).get("detail"), "at": at}
                          for name, why in suggested.items()}
    _write_state(fresh)
    summary("**Some departments set aside:** " + ", ".join(sorted(suggested)) + ". The gates held this run because of them "
            "alone, so they keep the prices already published and the other departments are built and checked again "
            "without them. The first report follows, then the one that decides.")
    return True


def _peak_rss_gb():
    import resource
    return resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1024 ** 2      # ru_maxrss is KiB on Linux


def _total_ram_gb():
    try:
        return os.sysconf("SC_PAGE_SIZE") * os.sysconf("SC_PHYS_PAGES") / 1024 ** 3
    except (ValueError, OSError, AttributeError):
        return 0.0


def _has_wm_credentials():
    return bool(os.environ.get("WM_CONSUMER_ID") and os.environ.get("WM_PRIVATE_KEY"))


def _after_check(status, state):
    if status == "ready":
        _publish(state)
    elif status == "review":
        set_out("review", "pending")
        summary("**Deterministic gates passed; sample review pending** (the workflow runs it next, then `finish`).")
    else:
        _hold(state)


def _publish(state, approve=False):
    ok = qa.publish(approve=approve)
    if not ok:
        print("publish declined by qa.publish; treating the snapshot as held")
        _hold(state)
        return False
    freed = _prune_published(state.get("run_id"))
    store.checkpoint(f"{state.get('run_id')} published" + (" (approved manually)" if approve else ""))
    compact_store()
    man = store.read_json(_manifest_path()) or {}
    grace = (man.get("gates") or {}).get("review_grace") if isinstance(man.get("gates"), dict) else None
    aside = {k: v for k, v in (man.get("held") or {}).items() if isinstance(v, dict) and v.get("run_id") == man.get("version")} \
        if isinstance(man.get("held"), dict) else {}
    # the departments this publish carries fresh are held no longer; the ones it set aside are noted, and only a
    # department the gates hold in two crawls in a row is a person's to decide (the first time it keeps its published
    # prices and is crawled afresh `hold_recrawl_days` later, which is the pipeline's own fix)
    h = _h()
    health.cleared(h, "holds", [WHOLE_RUN] + [d.get("name") for d in state.get("departments") or []
                                              if isinstance(d, dict) and d.get("name") not in aside])
    repeat = health.again(h, "holds", list(aside), man.get("version"), utcnow()) if aside else []
    standing = health.repeated(h, "holds")
    resolve(*(k for k in PUBLISH_RESOLVES if not (grace and k in REVIEW_ALERTS) and not (standing and k == "gates-hold")))
    days = schedule().get("hold_recrawl_days", 7)
    if repeat:
        alert("gates-hold", f"the gates held {', '.join(repeat)} in two crawls in a row",
              alert_kinds.do("gates-hold") + "\n\n"
              f"Snapshot `{man.get('version')}` is published: the other departments of this run passed every gate. These "
              "were set aside and keep the prices already published for them:\n\n"
              + "\n".join(f"- **{n}**: {v.get('gate')}: {v.get('detail')}" for n, v in sorted(aside.items())) + "\n\n"
              f"It is the second crawl in a row for {', '.join(repeat)}, so a fresh crawl did not help: a rule, a threshold "
              "or the department's categories need a decision (data/gates.json, data/categories.json). Meanwhile each is "
              f"crawled again every {days:g} days (`hold_recrawl_days` in data/schedule.json) and this issue closes when a "
              "snapshot publishes them.\n\n"
              "## Report\n\n" + _read_text(store.ROOT / "build" / "published" / "report.md", "(no report)"))
    elif aside:
        summary("- set aside by the gates (they keep their published prices; first time, so nobody is asked: each is "
                f"crawled afresh {days:g} days from now): "
                + "; ".join(f"{n} ({v.get('gate')}: {v.get('detail')})" for n, v in sorted(aside.items())))
    if freed:
        summary(f"- data-store: {freed / 1048576:.0f} MB removed (the candidate's copy of the item list and this run's raw "
                "pages; both are in the published snapshot now)")
    _archive_published()
    set_out("next", "continue")
    note = ""
    if grace:
        note = (f" Published under the review grace: the sample review has been unavailable since {str(grace.get('since'))[:10]} "
                f"({grace.get('days')} days; {grace.get('kind')}), so the deterministic gates alone decided; the review issue stays open.")
    summary(f"**Published {man.get('version', state.get('run_id'))}**: {man.get('items', '?')} items. "
            "deploy-app follows; the next run refreshes identification data if due." + note)
    return True


def _prune_published(run_id):
    """After a publish, remove what the published snapshot now holds: the candidate's copy of the item list (the publish
    copied it) and the raw pages of the run it was built from (a later crawl starts from none: crawl.start deletes
    them all anyway). Together they are two thirds of the data-store branch, so it stays far below the size at which
    [data-store-size] would ask someone to move files. Reports, gates and stats of the candidate stay (small, and the
    peek reads them). Returns the bytes removed; the caller's checkpoint commits it."""
    pub = store.ROOT / "build" / "published"
    man = store.read_json(pub / "manifest.json")
    if not isinstance(man, dict) or not run_id or man.get("version") != run_id or not store.jsonl_exists(pub / "items.jsonl.gz"):
        return 0                                     # only ever for the run that is published, and never without its list
    freed = 0
    cand = store.ROOT / "build" / "candidate" / "items.jsonl.gz"
    stats = store.read_json(cand.with_name("stats.json"))
    if isinstance(stats, dict) and stats.get("run_id") == run_id:      # a newer, held candidate is never touched
        for f in [cand, *store.shards(cand)]:
            if f.is_file():
                freed += f.stat().st_size
                f.unlink()
    raw = store.ROOT / "raw" / str(run_id)
    if raw.is_dir():
        freed += sum(f.stat().st_size for f in raw.rglob("*") if f.is_file())
        shutil.rmtree(raw)
    return freed


def _archive_published(retry=False):
    """Keep the published snapshot as a GitHub Release for rollback (newest three kept). A failure never undoes the
    publish: the upload is tried again by later runs, health.RETRY_HOURS apart (_continue), and [snapshot-archive]
    opens only when health.ARCHIVE_ALERT_AFTER tries failed."""
    from . import releases
    pub = store.ROOT / "build" / "published"
    man = store.read_json(pub / "manifest.json") or {}
    if not releases.available():
        print("snapshot archive skipped: gh / GH_TOKEN / GITHUB_REPOSITORY not available (local run)")
        return
    h = _h()
    try:
        tag = releases.archive(pub, man)
        deleted = releases.prune()
    except releases.ReleaseError as e:
        rec = health.archive_failed(h, man.get("version"), e, utcnow())
        summary(f"- the release copy of `{man.get('version')}` (for plan=rollback) could not be uploaded "
                f"(try {rec['attempts']}): `{e}`. The publish stands; the upload is tried again in {health.RETRY_HOURS} hours.")
        if rec["attempts"] >= health.ARCHIVE_ALERT_AFTER:
            alert("snapshot-archive", f"published snapshot {man.get('version')} not kept for rollback",
                  alert_kinds.do("snapshot-archive") + "\n\n"
                  f"The snapshot is published and live, but uploading it as a GitHub Release (for plan=rollback) failed "
                  f"{rec['attempts']} times since {str(rec.get('first'))[:16]} UTC; the last answer was:\n\n`{e}`\n\n"
                  f"Rollback to the earlier kept snapshots still works, and the upload is tried again every "
                  f"{health.RETRY_HOURS} hours; this issue closes when it succeeds.")
        return
    health.archived(h)
    resolve("snapshot-archive")
    summary(f"- kept for rollback as release `{tag}`" + (f"; removed {', '.join(deleted)}" if deleted else "")
            + (" (after a failed upload earlier)" if retry else ""))


def _rollback(target):
    """Put a kept snapshot back as build/published; the pipeline's completion triggers deploy-app, which ships it.
    The crawl state and any candidate are left alone. New crawls pause for schedule.rollback_pause_days after a rollback
    (decide(); this text said core_every_days, a month, until audit W2-014, 2026-10-21)."""
    from . import releases
    if not releases.available():
        raise SystemExit("rollback needs the gh CLI with GH_TOKEN and GITHUB_REPOSITORY (run it from the pipeline workflow)")
    pub = store.ROOT / "build" / "published"
    cur = (store.read_json(pub / "manifest.json") or {}).get("version")
    try:
        snap = releases.pick(releases.list_snapshots(), target, cur)
        tmp = releases.download(snap)
    except releases.ReleaseError as e:
        raise SystemExit(f"rollback refused: {e}")
    staged = pub.with_name("published.rollback")   # copy beside it first, so a failed copy leaves the live snapshot whole
    shutil.rmtree(staged, ignore_errors=True)
    shutil.copytree(tmp, staged)
    shutil.rmtree(tmp, ignore_errors=True)
    if pub.exists():
        shutil.rmtree(pub)
    staged.rename(pub)
    man = store.read_json(pub / "manifest.json")
    now = utcnow().isoformat(timespec="seconds")
    man["rolled_back_at"] = now
    man["rolled_back"] = {"from": cur, "to": snap["version"], "at": now}
    store.write_json(pub / "manifest.json", man)
    store.checkpoint(f"rolled back to {snap['version']} (from {cur})")
    health.archived(_h())                      # the snapshot that is live now is a kept one: nothing is left to upload
    resolve("snapshot-archive")
    summary(f"**Rolled back** to snapshot `{snap['version']}` ({man.get('items')} items, prices of "
            f"{str(man.get('published'))[:10]}); was `{cur}`. deploy-app ships it to the app next. New crawls pause for "
            f"{schedule()['rollback_pause_days']} days; run plan=core or full to start one sooner.")


def _hold(state):
    run_id = state.get("run_id", "?")
    report = _read_text(_report_path(), "(no report written)")
    verdict, _ = _load(_verdict_path())
    kind = verdict.get("error_kind") if isinstance(verdict, dict) and verdict.get("status") == "error" else None
    grace = _grace_note()
    gates = store.read_json(_gates_path())
    live = (gates.get("gates") or {}).get("live_match") if isinstance(gates, dict) and isinstance(gates.get("gates"), dict) else None
    detail = str(live.get("detail") or "") if isinstance(live, dict) else ""
    if isinstance(gates, dict) and gates.get("transient") is True and detail.startswith("live check unavailable") and health.is_refusal(detail):
        # Walmart refused the live check, not the candidate: remember it, so Walmart jobs wait instead of trying every
        # run. Only the live_match gate is read: the review's own "HTTP 401" is Anthropic's key, not Walmart's.
        health.refused(_h(), detail, utcnow())
        _RUN["refused"] = True
    if kind in ("auth", "permission", "credits", "model"):
        key = {"credits": "review-credits", "model": "review-model"}.get(kind, "review-key-invalid")
        if kind == "model":
            title = f"sample review: model unavailable, snapshot {run_id} held"
            fix = ("**Set the review model**: the Anthropic API answered HTTP 404 for the review model and no replacement "
                   "could be listed on this key. Set the repository variable `SFB_REVIEW_MODEL` to a current model id "
                   "(Settings > Secrets and variables > Actions > Variables), or check the key's model access.")
        elif kind == "credits":
            title = f"sample review: Anthropic credits exhausted, snapshot {run_id} held"
            fix = ("**Add credits** to the Anthropic account that owns `ANTHROPIC_API_KEY` (Anthropic Console > Billing; "
                   "auto-reload is off, so it does not top up by itself). The key itself is fine.")
        elif kind == "auth":
            title = f"sample review: Anthropic API key invalid, snapshot {run_id} held"
            fix = ("**Replace the key**: the Anthropic API rejected `ANTHROPIC_API_KEY` as invalid or revoked (HTTP 401). "
                   "Create a new key in the Anthropic Console and update the repository secret. Credits are not the problem.")
        else:
            title = f"sample review: Anthropic API key not permitted, snapshot {run_id} held"
            fix = ("**Check the key's access**: the Anthropic API refused `ANTHROPIC_API_KEY` permission (HTTP 403), e.g. a "
                   "workspace without access to the review model. Use a key from a workspace that has it.")
        body = (alert_kinds.do(key) + "\n\n" + fix + f"\n\nAPI response: `{str(verdict.get('reason') or '')[:300]}`\n\n"
                "The held candidate is re-checked every few hours; once fixed, the next re-check runs the review and "
                "publishes if it passes (this issue then closes). To publish without the review, run the workflow with "
                f"plan=approve.{grace}\n\n## Report\n\n" + report)
    elif isinstance(verdict, dict) and verdict.get("status") == "skipped":
        key = "review-key-missing"
        title = f"sample review skipped, snapshot {run_id} held"
        body = (alert_kinds.do(key) + f"\n\nThe sample review did not run: {verdict.get('reason', 'ANTHROPIC_API_KEY missing')}.\n\n"
                "Add the repository secret `ANTHROPIC_API_KEY` (Settings > Secrets and variables > Actions); the next "
                "`continue` re-checks the candidate and publishes when the review passes. To publish without the review, "
                f"run the workflow with plan=approve.{grace}\n\n## Report\n\n" + report)
    else:
        key = "gates-hold"
        days = schedule().get("hold_recrawl_days", 7)
        names = [d.get("name") for d in state.get("departments") or [] if isinstance(d, dict) and d.get("name")] \
            or [WHOLE_RUN]
        repeat = health.again(_h(), "holds", names, run_id, utcnow())
        if not repeat:
            # the first hold of these departments is the pipeline's to deal with, not a person's: the previous prices
            # stay live, everything else goes on, and the departments are crawled afresh `hold_recrawl_days` later
            summary(f"**Held.** Snapshot {run_id} was not published; the previous snapshot stays live. It is the first "
                    f"hold of its departments, so nobody is asked: they are crawled afresh {days:g} days from now, and "
                    "other departments, the audit and the store prices go on meanwhile. An issue opens only if the "
                    "fresh crawl is held as well. (plan=approve publishes this candidate as it is until then.)")
            return
        title = f"the gates held {len(repeat)} department(s) in two crawls in a row, snapshot {run_id} not published"
        body = (alert_kinds.do(key) + "\n\n"
                f"The candidate snapshot `{run_id}` was not published; the previous snapshot stays live. A fresh crawl was "
                f"held again for: {', '.join(repeat)}. So waiting and crawling again did not help: a rule, a threshold or "
                "the data needs a decision (data/gates.json thresholds, data/sentinels.json, data/categories.json; the "
                "next `continue` re-evaluates the candidate when one of them changes), or plan=approve publishes it as "
                "it is.\n\n"
                f"Nothing else waits for this: departments that come due are crawled and published as usual, and the weekly "
                f"audit and the store prices go on. These departments are crawled afresh every {days:g} days "
                "(`hold_recrawl_days` in data/schedule.json), which replaces this candidate, and without waiting once a "
                "fix changes the rules that built it (crawler/process.py build_hash).\n\n"
                "## Report\n\n" + report)
    alert(key, title, body)
    summary(f"**Held.** {title}. The previous snapshot stays live.")


def _grace_note():
    """One sentence for the review alerts: what happens when nobody fixes the review."""
    sr = (qa.gates_config() or {}).get("sample_review") or {}
    days = sr.get("unavailable_grace_days", qa.DEFAULTS["sample_review"]["unavailable_grace_days"])
    if not isinstance(days, (int, float)) or isinstance(days, bool):
        return ""
    return (f" If the review stays unavailable for {days:g} days, the candidate publishes on the deterministic gates "
            "alone (sample_review.unavailable_grace_days in data/gates.json) and this issue stays open until the "
            "review runs again.")


def _finish():
    finalize = getattr(qa, "finalize", None)
    if finalize is None:
        raise SystemExit("qa.finalize is missing: the sample review step needs crawler/qa.py from the gates stream")
    state = _read_state()
    if not state:
        raise SystemExit("no run to finish")
    status = finalize()
    store.checkpoint(f"{state.get('run_id')} finalized: {status}")
    summary(_read_text(_report_path(), "(no report written)"))
    if status == "ready":
        _publish(state)
    else:
        _hold(state)
    return status


def _approve():
    state = _read_state() or {}
    if not state:
        print("no run state; publishing whatever candidate exists")
    elif state.get("status") in ("crawling", "crawled"):
        summary(f"Note: run {state.get('run_id')} is {state.get('status')}; it continues untouched, "
                "the candidate on disk is what gets published.")
    stats = store.read_json(store.ROOT / "build" / "candidate" / "stats.json")
    if not isinstance(stats, dict) or not store.jsonl_exists(store.ROOT / "build" / "candidate" / "items.jsonl.gz"):
        # no candidate, or the one there is published already (its item list is removed after a publish)
        summary("Nothing to approve: there is no held candidate (the last one is published, or none was built).")
        return False
    if qa.publish(approve=True):
        _prune_published(stats.get("run_id"))
        store.checkpoint("approved snapshot published")
        compact_store()
        health.cleared(_h(), "holds")             # the owner's answer to every hold
        resolve(*PUBLISH_RESOLVES)
        set_out("next", "continue")
        summary("**Published by manual approval.**")
        return True
    summary("Nothing published (no candidate or `check` not run).")
    return False


# ----------------------------------------------------------------------------- work: audit / identify / size

def _audit():
    try:
        from . import audit
    except ImportError as e:
        raise SystemExit(f"crawler/audit.py is missing: {e}")
    wm = _wm()
    _kind(wm, "audit")
    res = audit.run(wm) or {}
    status = res.get("status", "ok")
    now = utcnow().isoformat(timespec="seconds")
    if status == "skipped":
        # audit.run wrote nothing; remember the attempt so the next audit waits a full period instead of 30 minutes
        store.write_json(_audit_path(), {"status": "skipped", "checked": now, "reason": res.get("reason")})
    elif status == "error":
        # the live check could not run: remember the attempt so decide() retries in TRANSIENT_RETRY_HOURS, not 30 min
        prev = store.read_json(_audit_path())
        errors = (prev.get("errors") or 0) + 1 if isinstance(prev, dict) and prev.get("status") == "error" else 1
        store.write_json(_audit_path(), {"status": "error", "checked": now, "reason": res.get("reason"),
                                         "errors": errors})
        res["errors"] = errors
    store.checkpoint("audit")
    lines = [f"- {k}: {v}" for k, v in sorted(res.items()) if not isinstance(v, (list, dict))]
    body = "## Audit\n\n" + "\n".join(lines)
    summary(body)
    if status == "error":
        reason = str(res.get("reason") or "")
        if health.is_refusal(reason):
            # the key was refused (rotated, revoked): only the owner can clear that, and it is one issue for every
            # Walmart job, [walmart-key] (_ended_well raises it), not one per job that notices
            health.refused(_h(), reason, utcnow())
            _RUN["refused"] = True
        elif res["errors"] >= AUDIT_ERRORS_ALERT:
            # throttling and network trouble clear by themselves and are retried every TRANSIENT_RETRY_HOURS; an audit
            # that cannot run for three days is a defect or a change on Walmart's side
            alert("audit-failed", f"live audit could not run in {res['errors']} tries",
                  alert_kinds.do("audit-failed") + "\n\n"
                  f"The weekly live re-check of published prices failed {res['errors']} times in a row, "
                  f"{TRANSIENT_RETRY_HOURS} hours apart, and not because Walmart refuses the key. It is tried again every "
                  f"{TRANSIENT_RETRY_HOURS} h meanwhile; crawls, publishes and store prices go on, and this issue closes "
                  "after the next audit that runs.\n\n" + body)
        return res
    if status != "ok":
        return res          # skipped: waits a full period, no alert
    resolve("audit-failed")
    plan = res.get("cadence")
    if isinstance(plan, dict):
        from . import cadence as cad
        summary("\n" + cad.markdown(plan))
        if plan.get("fits") is False:
            # not a person's to answer (it was [accuracy-budget] until 2026-12-22): the plan is already the best the calls
            # allow, and more accuracy needs more Walmart calls or a lower target, both the owner's to change at any time
            summary(f"- the refresh plan reaches {plan.get('expected_close_rate', 0):.1%} of prices within tolerance; the "
                    f"target is {plan.get('target_close_rate', 0):.0%}. Inside Walmart's daily call limit "
                    f"({plan.get('calls_per_day', '?')} calls a day, `refresh.crawl_share` of them for refresh crawls) that "
                    "is the best there is; the intervals above are what the pipeline keeps to.")
    if res.get("recrawl"):
        # prices drifted below the audit bar (data/gates.json audit_match_min): the pipeline crawls those departments
        # again by itself (cadence.recrawl_due, inside the call limit); it was an [audit-regression] issue until 2026-12-22
        rate = res.get("close_rate")
        shown = f"{rate:.1%}" if isinstance(rate, (int, float)) and not isinstance(rate, bool) else "?"
        summary(f"- only {shown} of the sampled prices are within {res.get('tolerance', 0.05):.0%}: below the audit bar. "
                "Crawled again by the next runs (each once its last crawl is `refresh.min_days` old): "
                + ", ".join(res["recrawl"]))
        set_out("next", "continue")
    return res


def _identify():
    identify.fetch()
    pub = store.ROOT / "build" / "published" / "items.jsonl.gz"
    cand = store.ROOT / "build" / "candidate" / "items.jsonl.gz"
    if store.jsonl_exists(pub) or store.jsonl_exists(cand):
        identify.match()
    else:
        print("no snapshot yet: identification data fetched, equivalents skipped")
    stats = store.read_json(store.ROOT / "identify" / "equivalents_stats.json") or {}
    store.write_json(_identify_path(), {"refreshed": utcnow().isoformat(timespec="seconds"), "equivalents_stats": stats})
    store.checkpoint("identification data refreshed")
    summary("Identification data refreshed.")


def _size():
    from . import sizing
    wm = _wm()
    _kind(wm, "size")
    res = sizing.run(wm)
    store.checkpoint("sizing refreshed")
    summary("```\n" + sizing.table(res) + "\n```")
    return res


# ----------------------------------------------------------------------------- plans

def _peek(inp, now):
    st = inp["status"]
    h = health.load()                            # the peek's own copy: nothing is written from here
    left = isinstance(h.get("running"), dict)    # the last run never reached its end (no run is under way during a peek)
    h = health.settle(h, now)
    crashed, waiting, first = [], [], "inspect"
    if st["state"].startswith("unreadable"):
        # an unreadable state file fails the run that inspects it; after two such runs it is looked at every
        # health.RETRY_HOURS instead of every 30 minutes
        work = "none" if health.stepped_over(h, "inspect", now) else "inspect"
    else:
        first = decide_from(inp, now)
        work, crashed, waiting = _next_work(inp, now, h)
    print(_describe(inp, now))
    for job in crashed:
        print(f"stepped over: {job} (crashed twice in a row; tried again {health.RETRY_HOURS} h after the last crash)")
    for job, why in waiting:
        print(f"{job} waits: {why}")
        summary(why)
    due = work                                   # the job that is next, whoever takes its turn below
    wait = _quota_blocked(work, now)
    limited = bool(wait)
    if wait and _lookup_turn(inp, now, h):
        # the daily barcode lookup takes the turn of a job that waits for Walmart's limit (it has its own small
        # allowance, crawler/quota.py): behind a crawl it would otherwise wait for weeks
        print(f"work={work} waits: {wait}")
        summary(wait)
        work, wait = "lookup", None
    if wait:
        print(f"work={work} waits: {wait}")
        summary(wait)
    # a new price list is on its way when the job that is next gets one published and nothing but the daily call limit
    # makes it wait. Then old prices are being dealt with and nobody is told, up to twice the limit.
    # (`due`, not `work`: the lookup that takes a waiting build's turn does not make the build any less on its way)
    under_way = first in FRESHENING and due == first
    if wait:
        # one case needs the run although no call can be made: a paused crawl whose finished departments can be
        # published first (the full run ends the crawl there; it makes no Walmart call)
        if work == "crawl" and finished_first(inp["state"], inp["manifest"], inp["cfg"], now):
            print("work=crawl: the finished departments can be published first")
        else:
            work = "none"
    if work == "none" and left:
        # nothing else is due, but the crash of the run that was killed must be written down by a run (the peek writes
        # nothing): otherwise every peek would count it afresh, as of now, and the job would never be tried again
        work = "settle"
    print(f"work={work}")
    set_out("work", work)
    _walmart_watch(h, now)
    man = inp["manifest"]
    if isinstance(man, dict):
        age = age_days(man.get("published"), now)
        limit = inp["cfg"]["stale_days"]
        if age is not None and age > limit and (not under_way or age > 2 * limit):
            alert("stale-prices", f"published prices are {age:.0f} days old",
                  alert_kinds.do("stale-prices") + "\n\n"
                  f"The live snapshot `{man.get('version')}` was published on {str(man.get('published'))[:10]}; the limit is "
                  f"{limit:g} days. " + (_stale_under_way(due, now if limited else None)
                                         if under_way else "No new one is on its way: " + _stale_why(first, crashed, waiting)) + "\n\n"
                  "The pipeline starts a refresh by itself when one is due, so this means something else stops it: the "
                  "other open pipeline-alert issues and `plan=status` (Actions tab) say what. Volunteers keep the prices "
                  "of the last publish meanwhile; the app says how old they are.")
    _crash_watch(h, now)
    if work == "none":
        summary("Nothing to do.")
    return work


def _stale_under_way(job, limited_at=None):
    """What to say about old prices whose new list is on its way but has taken more than twice the limit. `limited_at`:
    the time of the peek when the job that brings it waits only for Walmart's daily call limit; the alert then says so
    and when the job starts (to the hour, so the words stay the same from one peek to the next)."""
    if limited_at is None:
        return "A new one is being crawled or built, but it has taken more than twice the limit."
    what = {"build": "build", "recheck": "build", "size": "sizing pass"}.get(job, "crawl")
    cfg = quota.config()
    when = quota.room_at(quota.load()[0], cfg, quota.need(job, cfg), limited_at)
    at = f"starts about {when.strftime('%Y-%m-%d %H:%M')} UTC" if when else "cannot start at this limit"
    return (f"A new one is on its way, but it has taken more than twice the limit. Nothing is broken: the {what} waits "
            f"only for Walmart's daily call limit ({cfg['limit']} calls in {cfg['window_hours']} hours) and {at}.")


def _stale_why(first, crashed, waiting):
    """Why no new price list is coming, in words that do not change from one peek to the next (the issue is opened
    once, and commented only when the reason changes)."""
    if crashed:
        return f"the job that would bring one ({', '.join(crashed)}) keeps failing and is tried again every {health.RETRY_HOURS} hours."
    if waiting:
        return (f"the job that would bring one ({', '.join(w for w, _ in waiting)}) waits on Walmart (the key is refused or "
                "missing, or every run is rate limited).")
    return "no crawl or build is due or running (`plan=status` says what the pipeline is doing instead)."


def _store(budget_min, wm=None):
    """Store prices for the snapshot's barcode rows (crawler/storeprice.py), within the crawl budget; chains the next run
    while rows remain. The next build shows them."""
    from .wm import Throttled
    wm = wm or _wm()
    _kind(wm, "store")
    try:
        res = storeprice.refresh(wm, budget_min)
    except Throttled as e:
        _throttled(f"Store prices paused by Walmart rate limiting ({e}).")
        return "throttled"
    except storeprice.Unavailable as e:
        # an outage on Walmart's side: what was priced is saved; the 30-minute schedule picks the rest up later
        summary(f"Store prices paused: {e}. The rows checked so far are saved; the schedule retries later.")
        return "unavailable"
    errs = f", {res['errors']} server errors (retried in {storeprice.ERROR_RETRY_DAYS} days)" if res.get("errors") else ""
    summary(f"- store prices ({res.get('store_id')}): {res.get('checked', 0)} of {res.get('due', 0)} due rows checked, "
            f"{res.get('priced', 0)} priced, {res.get('gone', 0)} no longer listed{errs}, {res.get('calls', 0)} calls; "
            f"{res.get('remaining', 0)} still due")
    if res.get("status") == "quota":
        c = quota.config()
        summary(f"Store prices paused at Walmart's daily call limit ({c['limit']} calls in any {c['window_hours']} hours); "
                "the rows checked so far are saved and the rest follows when there is room.")
    elif res.get("remaining"):
        set_out("next", "continue")
    return res.get("status")


def _lookup_turn(inp, now, h):
    """True when the daily barcode lookup may take the turn of a job that waits for Walmart's daily call limit: a price
    list is published, the lookup is due, it did not crash twice in a row and Walmart is not refusing the key."""
    return bool(inp.get("manifest") and lookup_due(inp["cfg"], inp.get("lookup"), now)
                and not health.stepped_over(h, "lookup", now) and not _walmart_wait("lookup", now, h))


def _lookup():
    """The daily lookup of the barcodes the app found nowhere (crawler/lookup.py). Its Walmart calls are counted as kind
    `lookup` inside their own allowance; with no room the barcodes wait and the ledger says how many, so the next crawl
    leaves that much room. Walmart refusing the key is remembered like any job's (health.refused): the barcodes wait."""
    from . import lookup
    meter = _meter()

    def client():
        wm = _wm()
        _kind(wm, "lookup")
        return wm

    res = lookup.run(client, schedule().get("lookup"), utcnow(), want=meter.want,
                     walmart_room=lambda: quota.room(meter.hours, meter.cfg, utcnow(), "lookup"))
    meter.save()
    store.checkpoint("barcode lookup")
    summary(lookup.summary_line(res))
    err = res.get("walmart_error")
    if err and health.is_refusal(err):
        health.refused(_h(), err, utcnow())
        _RUN["refused"] = True
    elif err:
        _RUN["throttled"] = True    # Walmart stopped the lookups: this run is no proof that Walmart answers again
    return res


def published_price_age(manifest, name, now):
    """Days since the published prices of one department were crawled, as due_departments() dates them: its own
    `crawled`, else the last full publish. None when the list does not say (never published: as old as can be)."""
    if not isinstance(manifest, dict):
        return None
    entry = (manifest.get("departments") or {}).get(name) if isinstance(manifest.get("departments"), dict) else None
    when = entry.get("crawled") if isinstance(entry, dict) else None
    return age_days(when or manifest.get("full_published") or manifest.get("published"), now)


def finished_first(state, manifest, cfg, now, paused=True):
    """Under Walmart's daily call limit a crawl of every department takes days. While the published prices of a
    department this crawl has finished are older than `stale_days`, the crawl ends between two departments, so what it
    has finished is built, checked and published now and the rest is crawled as the next refresh. Returns the
    departments left for later ([] = the run goes on as it is). Pure: crawl.can_close() decides whether anything would
    be lost.

    The age is the department's own (published_price_age), not the list's: until 2026-12-24 it was the date of the last
    publish, so one publish of any department (Pets alone, 2026-12-23) switched this off for a whole crawl while Food
    was 72 days old. `paused`: the crawl waits for the call limit, so nothing is lost by ending it here. While it is
    not paused it ends at a department boundary only when the last publish and the start of this crawl are both
    `finished_first_hours` or more ago: a crawl that is catching up publishes about that often, not after every small
    department."""
    done = [d.get("name") for d in (state or {}).get("departments") or [] if isinstance(d, dict) and d.get("status") == "done"] \
        if isinstance(state, dict) else []
    ages = [published_price_age(manifest, n, now) for n in done]
    limit = cfg.get("stale_days", 45)
    if not any(a is None or a > limit for a in ages):
        return []
    if not paused:
        # neither a publish nor the start of this crawl is less than that long ago (the second also when a build was
        # held and published nothing: the next one is not built after every small department either)
        for stamp in (manifest.get("published") if isinstance(manifest, dict) else None, state.get("started")):
            since = age_days(stamp, now)
            if since is not None and since * 24 < cfg.get("finished_first_hours", 12):
                return []
    return crawl.can_close(state)


def _finished_first(inp, now, paused=True):
    later = finished_first(_read_state(), inp.get("manifest"), inp["cfg"], now, paused)
    if not later or not crawl.close_done():
        return []
    summary(f"**Publishing what is finished first.** The published prices of departments this crawl has finished are older than "
            f"{inp['cfg'].get('stale_days', 45):g} days and the crawl is "
            + ("paused at Walmart's daily call limit between two departments" if paused else "between two departments")
            + ", so this run ends with the departments it has finished: they are built, checked and published next. "
            "Crawled after that, as the next refresh: " + ", ".join(later) + ".")
    return later


def _continue(budget_min):
    inp = inputs()
    now = utcnow()
    h = health.settle(_h(), now)                 # a run that was killed left its mark: that job crashed
    resolve(*alert_kinds.RETIRED)                # kinds the pipeline handles itself now: an issue still open is closed
    _RUN["work"] = "inspect"
    _read_state()  # fail loudly on an unreadable state file
    work, crashed, waiting = _next_work(inp, now, h)
    _RUN["work"] = work if work != "none" else None
    set_out("work", work)
    summary(f"### continue: {work}\n{_describe(inp, now)}")
    for job in crashed:
        summary(f"- stepped over: **{job}** crashed twice in a row (`{(h.get('crashes') or {}).get(job, {}).get('error')}`); "
                f"it is tried again {health.RETRY_HOURS} hours after its last crash and the other jobs go on meanwhile.")
    for job, why in waiting:
        summary(f"- **{job}** waits: {why}")
    if health.archive_due(h, (inp["manifest"] or {}).get("version"), now):
        _archive_published(retry=True)           # the release copy of the live snapshot failed earlier: upload it now
    wait = _quota_blocked(work, now)
    if wait and _lookup_turn(inp, now, h):
        summary(wait)                    # the job waits for Walmart's limit; the daily barcode lookup takes its turn
        work, wait = "lookup", None
        _RUN["work"] = work
        set_out("work", work)
    if wait:
        # Walmart's daily call limit (crawler/quota.py): the job waits, nothing is chained, and the ledger is written so
        # the next peek can read it without a checkout
        _RUN["work"] = None
        summary(wait)
        if work == "crawl":
            _finished_first(inp, now)
        _meter().save()
        store.checkpoint("walmart call ledger")
        return work
    _begin(work, h, now)
    if work in ("size", "crawl"):
        _crawl(budget_min, inp)
    elif work in ("start-full", "start-core", "start-refresh"):
        _crawl(budget_min, inp, start_plan=work.split("-")[1])
    elif work == "build":
        _build()
    elif work == "recheck":
        _build(recheck=True)
    elif work == "audit":
        _audit()
    elif work == "identify":
        _identify()
    elif work == "store":
        _store(budget_min)
    elif work == "lookup":
        _lookup()
    else:
        summary("Nothing to do.")
    return work


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--plan", default="continue", choices=PLANS)
    ap.add_argument("--budget-min", type=float, default=None, help="crawl time per run (default: data/schedule.json)")
    ap.add_argument("--rollback-to", default="previous", help='plan=rollback: "previous" or a kept snapshot version')
    a = ap.parse_args(argv)
    budget = a.budget_min if a.budget_min is not None else schedule()["budget_min"]
    _reset_outputs(a.plan)
    global _HEALTH
    _HEALTH = None
    _RUN.update({"work": None, "refused": False, "throttled": False, "saved": None})
    try:
        if a.plan == "peek":
            _peek(inputs(), utcnow())
        elif a.plan == "status":
            crawl.status()
            inp = inputs()
            print(_describe(inp, utcnow()))
            print(f"next continue would: {decide_from(inp)}")
            print(quota.table(quota.load()[0], days=14, now=utcnow()))
        elif a.plan == "continue":
            _continue(budget)
        elif a.plan in ("full", "core"):
            _crawl(budget, inputs(), start_plan=a.plan)
            crawl.status()
        elif a.plan == "approve":
            _approve()
        elif a.plan == "identify":
            _identify()
        elif a.plan == "audit":
            _audit()
        elif a.plan == "size":
            _size()
        elif a.plan == "finish":
            _finish()
        elif a.plan == "rollback":
            _rollback(a.rollback_to)
        elif a.plan == "store":
            _store(budget)
        elif a.plan == "lookup":
            _lookup()
        if a.plan not in ("peek", "status"):
            _size_watch()
            _ended_well(utcnow(), a.plan)
    except DailyLimit as e:
        # a job that cannot stop half way (the gate's or the audit's live check, sizing) met the limit after all: the run
        # ends here without failing, and the next run with room does the job again
        summary(f"Stopped at Walmart's daily call limit: {e}. Nothing is lost; the job runs again when there is room.")
        _h().pop("running", None)
        _save_health(utcnow(), "health")
    except (Exception, SystemExit) as e:
        # a scheduled run that ends in an exception: Walmart refusing the key is recorded and said, and is not a failure
        # of the run; anything else is a crash, counted against the job so that the pipeline steps over it (_trouble)
        if a.plan != "continue" or (isinstance(e, SystemExit) and not e.code) or not _trouble(e, utcnow()):
            raise
    finally:
        if _METER is not None and _METER.spent:
            _METER.save()
            store.checkpoint(f"walmart calls: {_METER.spent} this run")
        flush_outputs()


def _size_watch():
    """Keep the data-store branch small without asking anyone. Every publish already removes what the published snapshot
    holds (_prune_published), which keeps the branch near 0.3 GB at rest and 0.7 GB during a full crawl. Past
    store.STORE_ALERT_BYTES (1 GB) the same is done here for a branch that grew before that existed; [data-store-size]
    opens only when the branch is still past the limit afterwards, which nothing in the present design does. Every
    pipeline and deploy run checks the branch out, and GitHub recommends keeping a repository well under 5 GB. Files
    over GitHub's 100 MB limit cannot occur: store.write_jsonl_gz shards large files and store.checkpoint refuses one."""
    if not store.ROOT.exists():
        return
    total = store.tree_bytes()
    if total > store.STORE_ALERT_BYTES:
        freed = _prune_published((store.read_json(_manifest_path()) or {}).get("version"))
        if freed:
            store.checkpoint("data-store pruned")
            compact_store()
            summary(f"- data-store branch was {total / 1048576:.0f} MB: removed {freed / 1048576:.0f} MB the published "
                    "snapshot already holds (the candidate's copy of the item list, its run's raw pages)")
            total = store.tree_bytes()
    by_dir = {}
    for p in store.ROOT.iterdir():
        if p.name == ".git":
            continue
        by_dir[p.name] = (sum(f.stat().st_size for f in p.rglob("*") if f.is_file()) if p.is_dir() else p.stat().st_size)
    top = ", ".join(f"{k} {v / 1048576:.0f} MB" for k, v in sorted(by_dir.items(), key=lambda x: -x[1])[:6])
    summary(f"- data-store branch: {total / 1048576:.0f} MB of files ({top})")
    if total <= store.STORE_ALERT_BYTES:
        resolve("data-store-size")
        return
    alert("data-store-size", f"data-store branch holds more than {store.STORE_ALERT_BYTES / 1024 ** 3:.0f} GB of files",
          alert_kinds.do("data-store-size") + "\n\n"
          f"The data-store branch is past {store.STORE_ALERT_BYTES / 1024 ** 3:.0f} GB although the pipeline removed "
          f"everything the published snapshot already holds. Largest folders: {top}. Nothing stops: every pipeline and "
          "deploy run downloads the branch, which only gets slower, and GitHub recommends keeping repositories well "
          "under 5 GB.\n\n"
          "What is left grows with time (price history) or with scope (raw pages of a crawl in progress), so the answer "
          "is where the largest folder above should live. One option needs the owner's yes because it touches the "
          "Cloudflare account: raw crawl pages in a Cloudflare R2 bucket (10 GB free, no egress fees). Without new "
          "accounts: each finished run's raw pages as a GitHub Release asset (2 GB per file), or the price history "
          "thinned to one point a month for prices older than a year.")


if __name__ == "__main__":
    main()
