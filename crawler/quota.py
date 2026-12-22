"""Walmart's daily call limit: a ledger of every call the pipeline makes, and a hard stop under the limit.

Walmart's terms allow 5,000 calls a day on the key (owner, 2026-12-22). The same key also serves the app's live
check (the Worker) and a manual probe now and then, so the pipeline keeps to per_day - reserve (4,500) and leaves
the reserve (500) to them. "A day" is read as any 24 hours in a row: Walmart does not say when its day begins, and a
rolling window holds under every reading.

  state/calls.json on the data-store branch:
    {"hours": {"2026-12-22T14": {"crawl": 370, "gate": 25}, ...}, "updated": ...}
  one bucket per UTC hour, calls by kind of work (size, crawl, gate, audit, store, lookup, other). Every HTTP attempt
  counts, a 429 or a retry included. Buckets are kept for keep_days (45) so the owner can read calls per day.

The daily barcode lookup (crawler/lookup.py, kind `lookup`) has its own small allowance inside the same limit:
`lookup_per_day` calls in the window at most. It is the lowest job, so a crawl would otherwise leave it no room for
weeks: when barcodes wait for a Walmart lookup the job writes their number into the ledger file (`lookup_wants`), and
every other kind of work then stops that many calls (never more than what is left of the allowance) short of the limit.
With nothing waiting, nothing is held back.

A Meter is handed to the Walmart client (crawler/wm.py `meter`): the client calls spend() before every attempt, and
spend() raises wm.DailyLimit when the last window_hours already hold the limit. The window counts whole hour buckets
(the current hour and the 24 before it), so it never counts less than the true last 24 hours. The file is rewritten
every SAVE_EVERY calls and at the end of the run, and travels with the store's next checkpoint.

Without the file (the first run after this was added), the ledger is seeded from the crawl request logs
(throttle/<run>.events.jsonl), which hold a timestamp for every attempt of a crawl.

Settings: data/schedule.json `walmart_calls` {per_day, reserve, window_hours, min_run_calls, keep_days, lookup_per_day}.
"""
import json
from datetime import datetime, timedelta, timezone
from pathlib import Path

from . import store
from .wm import DailyLimit

SCHEDULE = Path(__file__).resolve().parent.parent / "data" / "schedule.json"
DEFAULTS = {
    "per_day": 5000,        # Walmart's limit for the key, all uses together
    "reserve": 500,         # left to the app's live check and manual probes, which this ledger cannot see
    "window_hours": 24,     # "a day": any 24 hours in a row
    "min_run_calls": 200,   # a crawl or store-price run does not start with less room than this
    "keep_days": 45,        # how long hour buckets are kept
    "lookup_per_day": 0,    # the daily barcode lookup's allowance inside the limit (data/schedule.json sets 200)
}
SAVE_EVERY = 25             # calls between rewrites of the ledger file
KINDS = ("size", "crawl", "gate", "audit", "store", "lookup", "other")
# room a job needs before it starts: jobs that cannot stop half way (the gate's and the audit's live check, sizing)
# need their whole cost, a crawl or a store-price pass stops by itself at the limit
# the daily barcode lookup needs no room to start: it has its own allowance (lookup_per_day), does its other steps
# without Walmart and lets the barcodes wait when there is none (crawler/lookup.py)
NEED = {"build": 80, "recheck": 80, "audit": 150, "size": 60, "lookup": 0}
WALMART_JOBS = ("size", "crawl", "build", "recheck", "start-full", "start-core", "start-refresh", "audit", "store", "lookup")


def path():
    return store.ROOT / "state" / "calls.json"


def lookup_wants(p=None):
    """Walmart calls the daily barcode lookup is waiting to make, as it wrote them into the ledger file; 0 without one."""
    try:
        v = (store.read_json(p or path()) or {}).get("lookup_wants")
    except (OSError, ValueError, AttributeError):
        v = None
    return int(v) if isinstance(v, (int, float)) and not isinstance(v, bool) and v > 0 else 0


def config(raw=None, wants=None):
    """`walmart_calls` of data/schedule.json over the defaults; anything unreadable or out of range keeps the default,
    and the reserve can never reach the limit. `lookup_wants`: the calls the barcode lookup waits to make (read from the
    ledger file with the settings; 0 for settings passed in, unless given)."""
    if raw is None:
        try:
            raw = json.loads(SCHEDULE.read_text()).get("walmart_calls")
        except (OSError, ValueError, AttributeError):
            raw = None
        if wants is None:
            wants = lookup_wants()
    c = dict(DEFAULTS)
    for k in DEFAULTS:
        v = (raw or {}).get(k) if isinstance(raw, dict) else None
        if isinstance(v, (int, float)) and not isinstance(v, bool) and v >= 0:
            c[k] = int(v)
    c["per_day"] = max(1, c["per_day"])
    c["reserve"] = min(c["reserve"], c["per_day"] - 1)
    c["window_hours"] = max(1, c["window_hours"])
    c["limit"] = c["per_day"] - c["reserve"]
    c["lookup_per_day"] = min(c["lookup_per_day"], c["limit"])
    c["lookup_wants"] = max(0, int(wants or 0))
    return c


def _utc(now=None):
    now = now or datetime.now(timezone.utc)
    return now.astimezone(timezone.utc) if now.tzinfo else now.replace(tzinfo=timezone.utc)


def hour_key(now=None):
    return _utc(now).strftime("%Y-%m-%dT%H")


def _hour(key):
    return datetime.strptime(key, "%Y-%m-%dT%H").replace(tzinfo=timezone.utc)


def _clean(hours):
    """Only well-formed buckets: {"YYYY-MM-DDTHH": {kind: non-negative int}}."""
    out = {}
    for k, v in (hours or {}).items() if isinstance(hours, dict) else []:
        try:
            _hour(k)
        except (TypeError, ValueError):
            continue
        if isinstance(v, dict):
            b = {str(kind): int(n) for kind, n in v.items()
                 if isinstance(n, (int, float)) and not isinstance(n, bool) and n > 0}
            if b:
                out[k] = b
    return out


def seed_from_logs(root=None):
    """Hour buckets from the crawl request logs in the store (kind `crawl`): [epoch, status] per attempt; back-off
    sleeps ([epoch, "sleep", seconds]) are not calls."""
    hours = {}
    folder = (root or store.ROOT) / "throttle"
    for f in sorted(folder.glob("*.events.jsonl")) if folder.is_dir() else []:
        try:
            lines = f.read_text().splitlines()
        except OSError:
            continue
        for line in lines:
            try:
                e = json.loads(line)
                if len(e) != 2 or isinstance(e[1], str):
                    continue
                k = hour_key(datetime.fromtimestamp(float(e[0]), timezone.utc))
            except (ValueError, TypeError, IndexError, OverflowError, OSError):
                continue
            b = hours.setdefault(k, {})
            b["crawl"] = b.get("crawl", 0) + 1
    return hours


def load(p=None):
    """(hours, known): the ledger's buckets, and whether there was a ledger or a request log to read them from. With
    neither (a peek that downloads only the small state files, before the first ledger is written) nothing is known."""
    p = p or path()
    try:
        raw = store.read_json(p)
    except (OSError, ValueError):
        raw = None                      # an unreadable ledger is rebuilt from the request logs, like a missing one
    if isinstance(raw, dict) and isinstance(raw.get("hours"), dict):
        return _clean(raw["hours"]), True
    hours = seed_from_logs(p.parent.parent)
    return hours, bool(hours) or (p.parent.parent / "throttle").is_dir()


def used(hours, now=None, window_hours=24):
    """Calls in the current hour bucket and the window_hours buckets before it (never less than the true window)."""
    first = hour_key(_utc(now) - timedelta(hours=window_hours))
    last = hour_key(now)
    return sum(sum(b.values()) for k, b in hours.items() if first <= k <= last)


def used_by(hours, kind, now=None, window_hours=24):
    """Calls of one kind in the same window."""
    first = hour_key(_utc(now) - timedelta(hours=window_hours))
    last = hour_key(now)
    return sum(b.get(kind, 0) for k, b in hours.items() if first <= k <= last)


def held(hours, cfg, now=None):
    """Calls kept back from every other kind of work for the barcode lookup: what it waits to make, inside what is left
    of its allowance in the window."""
    left = cfg.get("lookup_per_day", 0) - used_by(hours, "lookup", now, cfg["window_hours"])
    return max(0, min(cfg.get("lookup_wants", 0), left))


def room(hours, cfg, now=None, kind=None):
    """Calls `kind` may still make now. The barcode lookup: what is left of its allowance, inside the limit. Every other
    kind: the limit less what is kept back for the lookup."""
    free = cfg["limit"] - used(hours, now, cfg["window_hours"])
    if kind == "lookup":
        return max(0, min(free, cfg.get("lookup_per_day", 0) - used_by(hours, "lookup", now, cfg["window_hours"])))
    return max(0, free - held(hours, cfg, now))


def room_at(hours, cfg, need=1, now=None):
    """The first hour (UTC datetime) at which there is room for `need` calls, assuming no call is made meanwhile; `now`
    when there already is; None when `need` is more than the limit."""
    now = _utc(now)
    need = max(1, int(need))
    if need > cfg["limit"]:
        return None
    if room(hours, cfg, now) >= need:
        return now
    t = now.replace(minute=0, second=0, microsecond=0)
    for _ in range(cfg["window_hours"] + 2):
        t += timedelta(hours=1)
        if room(hours, cfg, t) >= need:
            return t
    return t


def by_day(hours):
    """{"YYYY-MM-DD": {kind: calls, "total": calls}} over the kept buckets (UTC days)."""
    out = {}
    for k, b in sorted(hours.items()):
        d = out.setdefault(k[:10], {"total": 0})
        for kind, n in b.items():
            d[kind] = d.get(kind, 0) + n
            d["total"] += n
    return out


def need(work, cfg):
    """Room a job needs before it starts; 0 for a job that makes no Walmart call."""
    if work not in WALMART_JOBS:
        return 0
    return NEED.get(work, cfg["min_run_calls"])


def blocked(work, hours, cfg, now=None):
    """None when `work` may start; otherwise a sentence saying why not and when there is room again."""
    n = need(work, cfg)
    if not n or room(hours, cfg, now) >= n:
        return None
    when = room_at(hours, cfg, n, now)
    at = f"about {when.strftime('%Y-%m-%d %H:%M')} UTC" if when else "never at this limit"
    kept = held(hours, cfg, now)
    return (f"Walmart call limit: {used(hours, now, cfg['window_hours'])} of {cfg['limit']} calls used in the last "
            f"{cfg['window_hours']} hours ({cfg['per_day']} a day allowed, {cfg['reserve']} kept for the app's live check"
            + (f", {kept} for the daily barcode lookup" if kept else "") + "); "
            f"{work} needs room for {n} and waits until {at}.")


class Meter:
    """Counts the calls of one run into the ledger and refuses the call that would pass the limit."""

    def __init__(self, cfg=None, kind="other", p=None, clock=None, hours=None):
        self.cfg = cfg or config()
        self.kind = kind if kind in KINDS else "other"
        self.path = p or path()
        self.clock = clock or (lambda: datetime.now(timezone.utc))
        self.hours = _clean(hours) if hours is not None else load(self.path)[0]
        self.wants = lookup_wants(self.path)      # set by crawler/lookup.py: barcodes still waiting for a Walmart lookup
        self.cfg["lookup_wants"] = self.wants
        self._wants_saved = self.wants
        self.spent = 0
        self._unsaved = 0

    def room(self):
        return room(self.hours, self.cfg, self.clock(), self.kind)

    def want(self, n):
        """The barcode lookup says how many Walmart calls it still waits to make (0: none)."""
        self.wants = self.cfg["lookup_wants"] = max(0, int(n))

    def spend(self):
        """Called by the Walmart client before every HTTP attempt."""
        now = self.clock()
        if room(self.hours, self.cfg, now, self.kind) < 1:
            self.save()
            if self.kind == "lookup" and used(self.hours, now, self.cfg["window_hours"]) < self.cfg["limit"]:
                raise DailyLimit(f"the barcode lookup's {self.cfg['lookup_per_day']} Walmart calls in the last "
                                 f"{self.cfg['window_hours']} hours are used")
            kept = held(self.hours, self.cfg, now)
            raise DailyLimit(f"{self.cfg['limit']} Walmart calls in the last {self.cfg['window_hours']} hours "
                             f"({self.cfg['per_day']} a day allowed, {self.cfg['reserve']} kept for the app's live check"
                             + (f", {kept} of them kept for the daily barcode lookup" if kept else "") + ")")
        b = self.hours.setdefault(hour_key(now), {})
        b[self.kind] = b.get(self.kind, 0) + 1
        self.spent += 1
        self._unsaved += 1
        if self._unsaved >= SAVE_EVERY:
            self.save()

    def save(self):
        """Write the ledger file (buckets older than keep_days dropped). The store's next checkpoint commits it."""
        if not self._unsaved and self.wants == self._wants_saved and self.path.exists():
            return
        oldest = hour_key(_utc(self.clock()) - timedelta(days=self.cfg["keep_days"]))
        self.hours = {k: b for k, b in self.hours.items() if k >= oldest}
        store.write_json(self.path, {
            "note": "Walmart calls made by the pipeline, per UTC hour and kind of work (crawler/quota.py). Every HTTP "
                    "attempt counts. The app's live check and manual probes are not in here.",
            "limit": self.cfg["limit"], "per_day": self.cfg["per_day"], "reserve": self.cfg["reserve"],
            "window_hours": self.cfg["window_hours"],
            **({"lookup_wants": self.wants} if self.wants else {}),
            "updated": _utc(self.clock()).isoformat(timespec="seconds"),
            "days": by_day(self.hours),
            "hours": dict(sorted(self.hours.items())),
        })
        self._unsaved = 0
        self._wants_saved = self.wants


def table(hours, days=30, now=None):
    """Markdown: calls per UTC day by kind, newest first."""
    d = by_day(hours)
    kinds = [k for k in KINDS if any(k in v for v in d.values())]
    today = _utc(now).date()
    L = ["| day (UTC) | " + " | ".join(kinds) + " | total |", "|---|" + "---|" * (len(kinds) + 1)]
    for i in range(days):
        day = (today - timedelta(days=i)).isoformat()
        v = d.get(day) or {}
        L.append(f"| {day} | " + " | ".join(str(v.get(k, 0)) for k in kinds) + f" | {v.get('total', 0)} |")
    return "\n".join(L)


if __name__ == "__main__":
    h, known = load()
    c = config()
    print(f"limit {c['limit']} in any {c['window_hours']} h ({c['per_day']} a day, {c['reserve']} reserved); "
          f"used {used(h, None, c['window_hours'])}; room {room(h, c)}" + ("" if known else " (no ledger yet)"))
    print(table(h))
