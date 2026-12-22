"""What the pipeline remembers about its own trouble, so that it can work around it instead of asking a person.

  state/health.json on the data-store branch (read by the 30-minute peek through the API, like the call ledger):
    {"crashes":  {"audit": {"count": 2, "first": ..., "last": ..., "error": "..."}},
     "walmart":  {"refused":   {"since": ..., "last": ..., "error": "HTTP 401 ..."},
                  "throttled": {"since": ..., "last": ..., "runs": 3}},
     "archive":  {"version": "...", "attempts": 1, "last": ..., "error": "..."},
     "running":  {"work": "build", "since": ...},
     "holds":    {"Office Supplies": {"runs": 2, "run_id": "...", "first": ..., "last": ...}},
     "truncated": {"Home": {"runs": 1, "run_id": "...", "first": ..., "last": ...}},
     "updated": ...}

Owner's rule (docs/DECISIONS.md 2026-12-22): nobody should have to answer an alert, and an alert that does need a
person must never stop the rest. So:

  crashes   a job that crashed twice in a row is stepped over for RETRY_HOURS: the run does the next thing that is due
            (ci._next_work) and the job is tried again every RETRY_HOURS until it works. One broken job (a build, an
            audit) no longer keeps every later job from running, and no longer fails a run every 30 minutes.
  refused   Walmart answered 401 or 403 (the key was rotated or revoked), or the WM_* secrets are missing: only the
            owner can fix that. Walmart jobs wait and one call tries again every RETRY_HOURS; the published list stays.
  throttled Walmart rate limited THROTTLE_RUNS runs in a row although each waited out the back-off: the pipeline
            stops chaining and waits THROTTLE_PAUSE_HOURS before the next try, by itself. Only when that lasts
            THROTTLE_PERSON_DAYS is it Walmart's decision about the key, and a person is told.
  archive   a published snapshot that could not be kept as a GitHub Release is uploaded again by a later run.
  running   written before a job starts and removed when it ends: a run that was killed (out of memory, the 6-hour
            limit) leaves it behind, and the next run counts it as a crash of that job (settle).
  holds, truncated
            how many crawls in a row ended with the gates holding a department, or with Walmart cutting it short.
            The first time is the pipeline's to deal with (the department keeps its published prices and is crawled
            afresh a week later); only the second in a row is a person's ([gates-hold], [crawl-truncated]).

Everything here is pure over the dict; load()/save() are the only file access.
"""
from datetime import datetime, timedelta, timezone

from . import store

RETRY_HOURS = 6             # a stepped-over job, a refused key and a failed release upload are tried again this often
CRASHES_BEFORE_STEP_OVER = 2
THROTTLE_RUNS = 3           # consecutive rate-limited runs before the pipeline pauses instead of chaining
THROTTLE_PAUSE_HOURS = 6
THROTTLE_PERSON_DAYS = 3    # rate limited without one successful run for this long: Walmart's decision, a person is told
REPEAT_BEFORE_ALERT = 2     # crawls in a row that end with the same department held or cut short before an issue opens
                            # (1 = at the first; then a passing blip on Walmart's side opens an issue as well)
ARCHIVE_ALERT_AFTER = 4     # failed uploads of one snapshot (RETRY_HOURS apart) before [snapshot-archive] opens
# the jobs that call Walmart (crawler/quota.py WALMART_JOBS, kept equal by a test)
WALMART_JOBS = ("size", "crawl", "build", "recheck", "start-full", "start-core", "start-refresh", "audit", "store", "lookup")
# jobs tied to the run in state/run.json: stepping over one parks the run, it never starts another crawl in its place
RUN_JOBS = ("size", "crawl", "build", "recheck", "start-full", "start-core", "start-refresh")


def path():
    return store.ROOT / "state" / "health.json"


def load(p=None):
    """The record, {} when there is none or it is unreadable (trouble with this file must never add to the trouble)."""
    try:
        d = store.read_json(p or path())
    except (OSError, ValueError):
        d = None
    return d if isinstance(d, dict) else {}


def save(h, now, p=None):
    h = {k: v for k, v in h.items() if v not in (None, {}, [])}
    target = p or path()
    if not h or set(h) == {"updated"}:
        if target.exists():
            target.unlink()
        return
    h["updated"] = _iso(now)
    store.write_json(target, h)


def _iso(now):
    return now.astimezone(timezone.utc).isoformat(timespec="seconds")


def _ts(s):
    try:
        dt = datetime.fromisoformat(str(s).replace("Z", "+00:00"))
    except (TypeError, ValueError):
        return None
    return dt if dt.tzinfo else dt.replace(tzinfo=timezone.utc)


def _sub(h, key):
    """h[key] as a dict to write into; anything else found there (a hand-edited or damaged record) is replaced."""
    if not isinstance(h.get(key), dict):
        h[key] = {}
    return h[key]


def _hours_since(stamp, now):
    dt = _ts(stamp)
    return None if dt is None else (now - dt).total_seconds() / 3600


# ----------------------------------------------------------------------------- crashes

def settle(h, now):
    """A `running` mark left by the last run means that run never reached its end: count it as a crash of that job.
    Returns h (changed in place)."""
    r = h.pop("running", None)
    if isinstance(r, dict) and r.get("work"):
        crashed(h, str(r["work"]), f"the run that started it at {str(r.get('since'))[:16]} UTC ended without finishing "
                                   "(killed, out of memory, timed out, cancelled, or a later step of the run failed)", now)
    return h


def crashed(h, work, error, now):
    """Remember that `work` crashed (consecutive count; the next success clears it)."""
    rec = _sub(h, "crashes").get(work)
    rec = rec if isinstance(rec, dict) else {}
    rec = {"count": int(rec.get("count") or 0) + 1, "first": rec.get("first") or _iso(now), "last": _iso(now),
           "error": str(error)[:300]}
    h["crashes"][work] = rec
    return rec


def worked(h, work):
    """`work` ran to its end: forget its crashes. True when there was something to forget."""
    c = h.get("crashes")
    if isinstance(c, dict) and work in c:
        del c[work]
        return True
    return False


def stepped_over(h, work, now):
    """The crash record when `work` crashed CRASHES_BEFORE_STEP_OVER times in a row and its next try is not due yet."""
    rec = (h.get("crashes") or {}).get(work) if isinstance(h.get("crashes"), dict) else None
    if not isinstance(rec, dict) or int(rec.get("count") or 0) < CRASHES_BEFORE_STEP_OVER:
        return None
    age = _hours_since(rec.get("last"), now)
    return rec if age is not None and age < RETRY_HOURS else None


def any_stepped_over(h, now):
    return sorted(w for w in (h.get("crashes") or {}) if stepped_over(h, w, now)) if isinstance(h.get("crashes"), dict) else []


# ----------------------------------------------------------------------------- Walmart refusing or throttling

def is_refusal(error):
    """True for the error of a Walmart call answered 401 or 403 (crawler/wm.py raises RuntimeError("HTTP 401 for ..."));
    also when it is quoted inside another message, as the audit's and the live check's reasons do."""
    s = str(error)
    return any(m in s for m in ("HTTP 401 ", "HTTP 403 ", "HTTP 401:", "HTTP 403:", "401 Client Error", "403 Client Error"))


def refused(h, error, now):
    w = _sub(h, "walmart")
    rec = w.get("refused") if isinstance(w.get("refused"), dict) else {}
    w["refused"] = {"since": rec.get("since") or _iso(now), "last": _iso(now), "error": str(error)[:300]}
    return w["refused"]


def throttled(h, now):
    """One more rate-limited run in a row. Returns the record ({"since", "last", "runs"})."""
    w = _sub(h, "walmart")
    rec = w.get("throttled") if isinstance(w.get("throttled"), dict) else {}
    w["throttled"] = {"since": rec.get("since") or _iso(now), "last": _iso(now), "runs": int(rec.get("runs") or 0) + 1}
    return w["throttled"]


def answered(h):
    """Walmart served calls in this run: neither refused nor throttled any more. Returns the keys that were set."""
    w = h.get("walmart") if isinstance(h.get("walmart"), dict) else {}
    cleared = [k for k in ("refused", "throttled") if k in w]
    for k in cleared:
        del w[k]
    return cleared


def throttle_days(h, now):
    rec = ((h.get("walmart") or {}).get("throttled") or {}) if isinstance(h.get("walmart"), dict) else {}
    age = _hours_since(rec.get("since"), now)
    return None if age is None else age / 24


def blocked(work, h, now):
    """A sentence when a Walmart job must wait because Walmart refuses the key or keeps rate limiting; else None."""
    if work not in WALMART_JOBS:
        return None
    w = h.get("walmart") if isinstance(h.get("walmart"), dict) else {}
    rec = w.get("refused")
    if isinstance(rec, dict):
        age = _hours_since(rec.get("last"), now)
        if age is not None and age < RETRY_HOURS:
            at = _ts(rec["last"]) + timedelta(hours=RETRY_HOURS)
            return (f"Walmart refuses the key since {str(rec.get('since'))[:16]} ({rec.get('error')}); {work} waits and one "
                    f"call tries again at about {at.strftime('%Y-%m-%d %H:%M')} UTC. The published price list stays live.")
    rec = w.get("throttled")
    if isinstance(rec, dict) and int(rec.get("runs") or 0) >= THROTTLE_RUNS:
        age = _hours_since(rec.get("last"), now)
        if age is not None and age < THROTTLE_PAUSE_HOURS:
            at = _ts(rec["last"]) + timedelta(hours=THROTTLE_PAUSE_HOURS)
            return (f"Walmart rate limited {rec['runs']} runs in a row (since {str(rec.get('since'))[:16]}); {work} waits "
                    f"until about {at.strftime('%Y-%m-%d %H:%M')} UTC and then goes on by itself.")
    return None


# ----------------------------------------------------------------------------- the same department, twice in a row

def again(h, kind, names, run_id, now):
    """Note that the crawl `run_id` ended with `names` (departments) in trouble of `kind` ("holds", "truncated").
    Returns the sorted names for which it is not the first crawl in a row (a re-check of the same crawl counts once)."""
    recs = _sub(h, kind)
    out = []
    for n in sorted(set(names or [])):
        r = recs.get(n) if isinstance(recs.get(n), dict) else None
        if r is None:
            recs[n] = {"runs": 1, "run_id": run_id, "first": _iso(now), "last": _iso(now)}
        elif r.get("run_id") != run_id:
            recs[n] = {"runs": int(r.get("runs") or 1) + 1, "run_id": run_id, "first": r.get("first") or _iso(now), "last": _iso(now)}
        if int(recs[n].get("runs") or 1) >= REPEAT_BEFORE_ALERT:
            out.append(n)
    return out


def cleared(h, kind, names=None):
    """`names` are out of trouble of `kind` (None: every department). True when something was forgotten."""
    recs = h.get(kind) if isinstance(h.get(kind), dict) else {}
    gone = [n for n in list(recs) if names is None or n in names]
    for n in gone:
        del recs[n]
    return bool(gone)


def repeated(h, kind):
    """The departments in trouble of `kind` for the second crawl in a row or more."""
    recs = h.get(kind) if isinstance(h.get(kind), dict) else {}
    return sorted(n for n, r in recs.items() if isinstance(r, dict) and int(r.get("runs") or 1) >= REPEAT_BEFORE_ALERT)


# ----------------------------------------------------------------------------- the release copy of a publish

def archive_failed(h, version, error, now):
    rec = h.get("archive") if isinstance(h.get("archive"), dict) and h["archive"].get("version") == version else {}
    h["archive"] = {"version": version, "attempts": int(rec.get("attempts") or 0) + 1, "first": rec.get("first") or _iso(now),
                    "last": _iso(now), "error": str(error)[:300]}
    return h["archive"]


def archived(h):
    return h.pop("archive", None) is not None


def archive_due(h, version, now):
    """True when the published snapshot `version` still has to be uploaded and the last try is RETRY_HOURS old."""
    rec = h.get("archive")
    if not isinstance(rec, dict) or not version or rec.get("version") != version:
        return False
    age = _hours_since(rec.get("last"), now)
    return age is None or age >= RETRY_HOURS


def describe(h, now):
    """One status line (ci._describe), or "" when nothing is wrong."""
    parts = []
    for work in sorted((h.get("crashes") or {}) if isinstance(h.get("crashes"), dict) else {}):
        rec = h["crashes"][work]
        parts.append(f"{work} crashed {rec.get('count')}x (last {str(rec.get('last'))[:16]}"
                     + (f", stepped over, next try {RETRY_HOURS} h after that" if stepped_over(h, work, now) else "") + ")")
    w = h.get("walmart") if isinstance(h.get("walmart"), dict) else {}
    if isinstance(w.get("refused"), dict):
        parts.append(f"Walmart refuses the key since {str(w['refused'].get('since'))[:16]}")
    if isinstance(w.get("throttled"), dict):
        parts.append(f"Walmart rate limited {w['throttled'].get('runs')} run(s) in a row")
    for kind, what in (("holds", "held by the gates"), ("truncated", "cut short by Walmart")):
        recs = h.get(kind) if isinstance(h.get(kind), dict) else {}
        if recs:
            parts.append(f"{what}: " + ", ".join(f"{n} ({r.get('runs')} crawl(s) in a row)" for n, r in sorted(recs.items()) if isinstance(r, dict)))
    if isinstance(h.get("archive"), dict):
        parts.append(f"release copy of {h['archive'].get('version')} pending ({h['archive'].get('attempts')} tries)")
    return "- health: " + "; ".join(parts) if parts else ""
