"""lookup.py — the daily lookup of barcodes the app found nowhere (docs/DECISIONS.md 2026-12-22).

The app sends every barcode it cannot find to the pipeline Worker, the number only (POST /v1/unknown), and a volunteer's
match of a barcode to a Walmart item as that phone's vote (POST /v1/learned). Once a day this job reads what waits there
(GET /v1/unknown: numbers and counts, no credential), looks every barcode up and publishes what it found, for every phone:

  1. the published price list (a barcode that is in it now, or the Walmart item a match points at): no call;
  2. Walmart by barcode, one call a barcode, through the pipeline's own client (pacing and the daily call meter, kind
     `lookup`, at most `walmart_calls.lookup_per_day` in any 24 hours). With no room the barcodes wait for the next run;
     the job never fails for it. A barcode Walmart answered is not asked there again until its own retry day, however
     many runs the other sources need. Walmart's answer is an exact item only when that item is in the published list (the
     list holds Walmart's own offers only); otherwise Walmart's name for the barcode is a product name like any other;
  3. the product files of the monthly identify job (identify/products_us.jsonl.gz: Open Food, Beauty and Products Facts
     rows sold in the US, and USDA Branded Foods for the chains of data/brands.json), then the Open Facts product API
     for a barcode the files lack (no key; paced under its limit of 15 product reads a minute), then the USDA FoodData
     Central API when the optional FDC_API_KEY secret is set (USDA gives no answer without a key).

What it found, by barcode (the record's `kind`):
  item   Walmart lists the barcode and the item is in the price list: phones show that exact item;
  equiv  another source names the product and identify.Matcher values it (the same rules and code as the monthly
         equivalents): phones show the equivalent value;
  name   a source names the product but no value can be made (no size, or nothing comparable): the name is shown as a
         hint, and volunteers' matches are judged against it;
  none   no source knows the barcode: it is tried again after retry_days (1, 3, 7, 14, 30 days), then dropped, and
         forgotten forget_days later, so that a later scan starts over.
At most `max_waiting` barcodes wait for an answer at a time (to be asked, or `none` with tries left): an answered one, a
price-list hit and a dropped one hold no place among them. When they are full, a new barcode takes the place of the one
tried most often without an answer; `max_answers` are kept in all.

A volunteer's match is judged by agrees() below against the product's name from those sources: it spreads to the other
phones only when it agrees; when a source knows the barcode and the match disagrees, the source's answer spreads; when
no source knows the barcode, the Worker spreads it once a second phone made the same match at least ten minutes later.

How the answers reach the phones: this job writes them as a small public log on the data-store branch
(lookup/answers.json and lookup/log/g<gen>-<page>.json); the Worker's cron reads the log from
raw.githubusercontent.com every 20 minutes (60 records at most a tick) and phones fetch the Worker's list (GET
/v1/learned) every 15 minutes while open. The pipeline holds no Worker credential and the Worker has no write route.
The log only grows; it is written afresh under a generation number never used before when most of it is superseded,
when `page_size` changes, or when the published index does not continue this job's state (write_log()).

Settings: data/schedule.json `lookup` (DEFAULTS below) and `walmart_calls.lookup_per_day`. The Worker's address is the
repository variable LIVE_CHECK_URL (the one the app is built with) or `lookup.worker_url`; without either the job only
says so. Files: lookup/state.json (every barcode being followed), lookup/latest.json (the last run), the log.
"""
import os
import re
import time
from datetime import datetime, timedelta, timezone

import requests

from . import identify, store
from .normalize import gtin14, parse_quantity, to_base
from .storeprice import walmart_sold

OUT = store.ROOT / "lookup"
DEFAULTS = {
    "every_hours": 24,          # how often the job runs
    "waiting_retry_hours": 3,   # sooner, when barcodes still wait for a Walmart call or the Worker did not answer
    "max_per_run": 300,         # barcodes looked up in one run (the rest follow in the next)
    "retry_days": [1, 3, 7, 14, 30],   # a barcode no source knows is tried again after these days, then dropped
    "forget_days": 90,          # a dropped barcode is forgotten after this long: a later scan starts over
    "max_waiting": 1000,        # barcodes still waiting for an answer (to be asked, or to be tried again) at most
    "max_answers": 4000,        # barcodes kept in all, answered ones included (the Worker keeps 5,000 answers)
    "page_size": 200,           # records in one page of the public log
    "open_facts_calls": 60,     # Open Facts product API calls in one run
    "open_facts_per_min": 8,    # its limit is 15 product reads a minute for one address
    "usda_calls": 100,          # USDA FoodData Central API calls in one run (only with FDC_API_KEY)
    "worker_url": "",           # used when the LIVE_CHECK_URL variable is not set
}
USER_AGENT = "barcode-lookup/1.0"       # says nothing about who asks
OPEN_FACTS_HOSTS = (("openfoodfacts", "https://world.openfoodfacts.org"),
                    ("openbeautyfacts", "https://world.openbeautyfacts.org"),
                    ("openproductsfacts", "https://world.openproductsfacts.org"))
FDC_SEARCH = "https://api.nal.usda.gov/fdc/v1/foods/search"
SOURCE_NAMES = {"walmart": "Walmart", "list": "the price list", "usda": "USDA FoodData Central",
                "openfacts": "Open Food Facts"}
JUDGED_MAX = 12                 # matches remembered as judged for one barcode
VERSION = 1


def config(raw=None):
    """`lookup` of data/schedule.json over DEFAULTS; anything unreadable or out of range keeps the default."""
    c = dict(DEFAULTS)
    for k, d in DEFAULTS.items():
        v = raw.get(k) if isinstance(raw, dict) else None
        if isinstance(d, list):
            if isinstance(v, list) and v and all(isinstance(x, (int, float)) and not isinstance(x, bool) and x > 0 for x in v):
                c[k] = [float(x) for x in v][:12]
        elif isinstance(d, str):
            if isinstance(v, str):
                c[k] = v.strip()
        elif isinstance(v, (int, float)) and not isinstance(v, bool) and v >= 0:
            c[k] = v
    c["page_size"] = int(min(500, max(1, c["page_size"])))
    c["max_answers"] = int(min(4500, max(1, c["max_answers"])))
    c["max_waiting"] = int(min(c["max_answers"], max(1, c["max_waiting"])))
    c["every_hours"] = max(1, c["every_hours"])
    return c


def worker_url(cfg):
    """The pipeline Worker's address: the LIVE_CHECK_URL repository variable, else `lookup.worker_url`; "" when neither
    is an https address."""
    url = (os.environ.get("LIVE_CHECK_URL") or cfg.get("worker_url") or "").strip().rstrip("/")
    return url if re.fullmatch(r"https://[A-Za-z0-9.-]+(?::\d+)?(?:/[\w./-]*)?", url) else ""


def due(latest, cfg, now):
    """True when the job should run: never run, the last run is every_hours old, or it left barcodes waiting (or could
    not reach the Worker) waiting_retry_hours ago."""
    try:
        t = datetime.fromisoformat(str((latest or {}).get("checked")).replace("Z", "+00:00"))
        t = t if t.tzinfo else t.replace(tzinfo=timezone.utc)
    except (TypeError, ValueError):
        return True
    age_h = (now - t).total_seconds() / 3600
    if age_h < 0:
        return True
    c = config(cfg)
    if (latest or {}).get("status") in ("waiting", "unreachable"):
        return age_h >= min(c["every_hours"], c["waiting_retry_hours"])
    return age_h >= c["every_hours"]


# ----------------------------------------------------------------------------- does a match agree with a product name?
#
# The rule (recorded in docs/DECISIONS.md 2026-12-22), with the repository's own name tools (identify.tokens, STOP words
# and the store-brand tables of data/brands.json; normalize.parse_quantity and to_base for sizes). `p` is the product as
# a source names it {name, brand, quantity}; `r` is the Walmart row the volunteer chose.
#   1. Brand, when both state one: one brand must appear, as whole words or run together, in the other side's brand and
#      name; or the product's brand is another chain's store brand and the row's is one of Walmart's own (the equivalent
#      the app itself offers for a store brand). Otherwise the match disagrees.
#   2. Size, when both state one in the same measure (weight, volume or count): the totals (size x pack) must be within
#      20% of each other. Otherwise the match disagrees. A size that passes this "confirms" the match.
#   3. A multi-pack never agrees with a single. Without a confirming size, the match disagrees when the product states
#      the size of one piece and the row is a pack of several (its `pack`, or a number of pieces against one weight or
#      volume: "12 Count" of cans against "13.2 oz"), or the product is a pack of several and the row is not. A product
#      that states no size says nothing about it, so this rule does not apply to it.
#   4. Another chain's store brand against Walmart's own brand: when both state a size, it must confirm the match.
#   5. Product words (the name's words without the brand's, sizes and filler; plurals folded): at least 60% of the
#      product's words must be in the row's name. With no brand to confirm (either side states none), at least 75% and
#      two words.
#   6. A name of one or two product words ("Chicken", "AA Batteries") says too little by itself: it agrees only when a
#      size confirms it, or when the row's own name (before its size) says nothing more than those words ("Peach Tea"
#      against "Snapple Peach Tea, 16 fl oz ..."), and never across brands (rule 1's store-brand case).
# A source name with no product word beyond its brand names no product: it is not used (has_name()).
# Measured on the published list of 2026-12-22 against the source rows whose barcode Walmart lists (so the right answer
# is known); the numbers are in docs/DECISIONS.md. A wrong "disagree" costs little (the source's own answer spreads
# instead, and the volunteer's phone keeps its match); a wrong "agree" would put a wrong item on every phone, so the
# rule leans to "disagree".
MIN_WORDS_SHARE = 0.6
MIN_WORDS_SHARE_NO_BRAND = 0.75
SIZE_TOLERANCE = 0.8
SHORT_NAME_WORDS = 2


def _norm(s):
    return re.sub(r"[^a-z0-9]+", " ", re.sub(r"['’`]", "", str(s or "").lower())).strip()


def _fold(w):
    w = w.replace("'", "").replace("’", "")
    return w[:-1] if len(w) > 3 and w.endswith("s") and not w.endswith("ss") else w


def _words(text):
    return {_fold(w) for w in identify.tokens(text)} - {""}


def product_words(p):
    """The name's words without the brand's."""
    return _words(p.get("name")) - _words(p.get("brand"))


def has_name(p):
    return bool(p and product_words(p))


def _store_brand_pair(p, r):
    """The product's brand is another chain's store brand and the row's is one of Walmart's own."""
    own = {b.lower() for b in identify.WALMART_STORE_BRANDS}
    return (str(p.get("brand") or "").strip().lower() in identify.other_store_brands()
            and str(r.get("brand") or "").strip().lower() in own)


def brand_agrees(p, r):
    """True / False, or None when either side states no brand."""
    pb, rb = _norm(p.get("brand")), _norm(r.get("brand"))
    if not pb or not rb:
        return None
    ptext, rtext = f" {pb} {_norm(p.get('name'))} ", f" {rb} {_norm(r.get('name'))} "
    if f" {pb} " in rtext or f" {rb} " in ptext:
        return True
    pj, rj = pb.replace(" ", ""), rb.replace(" ", "")          # "Body Armor" / "BODYARMOR", "Land O Lakes" / "Land O'Lakes"
    if len(pj) >= 5 and len(rj) >= 5 and (pj in rtext.replace(" ", "") or rj in ptext.replace(" ", "")):
        return True
    return _store_brand_pair(p, r)


def _stated(p):
    """(amount, measure, pack) as the product states its size; (None, None, pack) when it states none."""
    size, unit, pack = parse_quantity(p.get("quantity") or p.get("name") or "")
    base, dim = to_base(size, unit)
    return (base or None), (dim if base else None), int(pack or 1)


def size_agrees(p, r):
    """True / False, or None when the two sizes cannot be compared."""
    base, dim, pack = _stated(p)
    if not base or not r.get("base_qty") or not r.get("base_unit") or not identify.same_measure(r["base_unit"], dim):
        return None
    a, b = base * pack, r["base_qty"] * (r.get("pack") or 1)
    return min(a, b) / max(a, b) >= SIZE_TOLERANCE


def pack_differs(p, r):
    """True when one side is a pack of several and the other is one piece (rule 3), as far as the two say. A product
    that states no size says nothing about it."""
    base, dim, pack = _stated(p)
    r_pack = int(r.get("pack") or 1)
    if pack > 1:
        return r_pack <= 1                        # the product is a pack of several, the row is not
    if not base:
        return False
    if r_pack > 1:
        return True                               # one piece against a pack of several
    pieces = bool(r.get("base_unit")) and identify.same_measure(r["base_unit"], "ct")
    return pieces and not identify.same_measure(dim, "ct") and (r.get("base_qty") or 0) > 1     # "13.2 oz" against "12 Count"


def name_words(p):
    """How many words the product's name has beyond its brand and a size ("Original Sausage Patties": 3; "AA Batteries,
    8 ct": 2)."""
    brand = set(re.findall(r"[a-z][a-z'+]*", str(p.get("brand") or "").lower()))
    name = re.sub(r"\d+(\.\d+)?\s*[a-z]*", " ", str(p.get("name") or "").lower())
    return len({w for w in re.findall(r"[a-z][a-z'+]*", name) if w not in brand and len(w) > 1})


def agrees(p, r):
    """(True | False, why) for a product {name, brand, quantity} and a Walmart row."""
    b = brand_agrees(p, r)
    if b is False:
        return False, "brand"
    size = size_agrees(p, r)
    if size is False:
        return False, "size"
    if size is not True and pack_differs(p, r):
        return False, "pack"
    across = b is True and _store_brand_pair(p, r) and not (_norm(p.get("brand")) and f" {_norm(p.get('brand'))} " in f" {_norm(r.get('brand'))} {_norm(r.get('name'))} ")
    if across and size is not True and _stated(p)[0] and r.get("base_qty") and r.get("base_unit"):
        return False, "size"                      # both state a size and it does not confirm the match
    brands = _words(p.get("brand")) | _words(r.get("brand"))
    pt = _words(p.get("name")) - brands
    rt = _words(f"{r.get('brand') or ''} {r.get('name') or ''}") - brands
    if not pt or not rt:
        return False, "words"
    shared = len(pt & rt)
    if b is None:
        ok = shared >= 2 and shared / len(pt) >= MIN_WORDS_SHARE_NO_BRAND
    else:
        ok = shared / len(pt) >= MIN_WORDS_SHARE
    if not ok:
        return False, "words"
    if (len(pt) < SHORT_NAME_WORDS or name_words(p) <= SHORT_NAME_WORDS) and size is not True:
        head = _words(str(r.get("name") or "").split(",")[0]) - brands
        if across or head != pt:
            return False, "short"
    return True, "ok"


# ----------------------------------------------------------------------------- the sources

def _key(code):
    """The 14-digit key of a barcode, or None."""
    k = gtin14(str(code or ""))[0]
    return k if k and re.fullmatch(r"\d{14}", k) and k.strip("0") else None


def read_worker(url, session=requests):
    """(waiting barcodes [{gtin, n}], matches to judge [{gtin, upc, n}]) from GET <url>/v1/unknown, or None when the
    Worker cannot be read."""
    try:
        r = session.get(f"{url}/v1/unknown", headers={"accept": "application/json", "user-agent": USER_AGENT}, timeout=30)
        d = r.json() if r.status_code == 200 else None
    except (requests.RequestException, ValueError):
        return None
    if not isinstance(d, dict) or d.get("ok") is not True:
        return None
    unknown = [{"gtin": u["gtin"], "n": int(u.get("n") or 1)} for u in d.get("unknown") or []
               if isinstance(u, dict) and _key(u.get("gtin")) == u.get("gtin")]
    matches = [{"gtin": m["gtin"], "upc": str(m["upc"]).zfill(14), "n": int(m.get("n") or 1)} for m in d.get("matches") or []
               if isinstance(m, dict) and _key(m.get("gtin")) == m.get("gtin") and re.fullmatch(r"\d{8,14}", str(m.get("upc") or ""))]
    return unknown, matches


def scan_list(path, keys=(), ids=()):
    """One pass over the price list: ({barcode key: row}, {item id: row}) for the keys and ids asked for. For a barcode
    with several listings the primary one wins."""
    keys, ids = set(keys), {str(i) for i in ids}
    by_key, by_id = {}, {}
    if not (keys or ids) or not store.jsonl_exists(path):
        return by_key, by_id
    for r in store.iter_jsonl_gz(path):
        k = r.get("upc")
        if k in keys and (k not in by_key or (r.get("primary") and not by_key[k].get("primary"))):
            by_key[k] = r
        if ids and str(r.get("id")) in ids:
            by_id[str(r.get("id"))] = r
    return by_key, by_id


def walmart_path(gtin):
    """The lookup the app's live check makes for a barcode: a UPC-A by `upc`, anything else by `gtin`."""
    return f"/items?upc={gtin[2:]}" if gtin.startswith("00") else f"/items?gtin={gtin}"


def walmart_lookup(wm, gtin):
    """Walmart's items for a barcode ([] when Walmart does not know it). One call. Raises wm.DailyLimit / wm.Throttled
    (the caller lets the barcode wait) and any other error of the client."""
    try:
        page = wm.get(walmart_path(gtin))
    except RuntimeError as e:
        if re.match(r"HTTP 4(00|04)\b", str(e)):          # Walmart answers "UPC not found" with HTTP 400
            return []
        raise
    items = (page or {}).get("items") if isinstance(page, dict) else None
    return [it for it in items or [] if isinstance(it, dict) and it.get("itemId")]


def walmart_product(it):
    """Walmart's name for a barcode as a product {name, brand, quantity}."""
    name = str(it.get("name") or "").strip()
    return {"name": name, "brand": str(it.get("brandName") or "").strip(), "quantity": str(it.get("size") or "").strip(),
            "src": "walmart"} if name else None


def bulk_products(path, keys):
    """{barcode key: product} from the monthly product files."""
    keys, out = set(keys), {}
    if not keys or not store.jsonl_exists(path):
        return out
    for p in store.iter_jsonl_gz(path):
        if p.get("upc") in keys and p.get("name") and p["upc"] not in out:
            out[p["upc"]] = {"name": str(p["name"]).strip(), "brand": str(p.get("brand") or "").strip(),
                             "quantity": str(p.get("quantity") or "").strip(),
                             "src": "usda" if p.get("source") == "usda" else "openfacts"}
    return out


class OpenFacts:
    """The Open Food / Beauty / Products Facts product API: no key, 15 product reads a minute for one address
    (openfoodfacts.github.io/openfoodfacts-server/api, read 2026-12-22), so calls are paced and capped; a 429 or a
    server error ends the calls of this run."""

    def __init__(self, cfg, session=None, sleep=time.sleep, clock=time.time):
        self.left = int(cfg["open_facts_calls"])
        self.gap = 60.0 / max(1, cfg["open_facts_per_min"])
        self.session, self.sleep, self.clock = session or requests, sleep, clock
        self.calls, self.stopped, self._last = 0, None, {}

    def _get(self, host, code):
        wait = self.gap - (self.clock() - self._last.get(host, 0))
        if wait > 0:
            self.sleep(wait)
        self._last[host] = self.clock()
        self.left -= 1
        self.calls += 1
        r = self.session.get(f"{host}/api/v2/product/{code}.json", params={"fields": "code,product_name,brands,quantity"},
                             headers={"accept": "application/json", "user-agent": USER_AGENT}, timeout=30)
        if r.status_code == 404:
            return None
        if r.status_code != 200:
            raise requests.RequestException(f"HTTP {r.status_code}")
        d = r.json()
        return d.get("product") if isinstance(d, dict) and d.get("status") in (1, "1", "success") else None

    def product(self, gtin):
        """(product or None, asked): asked is False when the limit of calls was reached or the API stopped answering, so
        the barcode is not counted as looked up."""
        code = gtin.lstrip("0").zfill(13 if len(gtin.lstrip("0")) > 12 else 12) if len(gtin.lstrip("0")) > 8 else gtin.lstrip("0").zfill(8)
        for _, host in OPEN_FACTS_HOSTS:
            if self.stopped or self.left <= 0:
                return None, False
            try:
                p = self._get(host, code)
            except (requests.RequestException, ValueError) as e:
                self.stopped = str(e)[:120]
                return None, False
            name = str((p or {}).get("product_name") or "").strip()
            if name:
                return {"name": name, "brand": str(p.get("brands") or "").split(",")[0].strip(),
                        "quantity": str(p.get("quantity") or "").strip(), "src": "openfacts"}, True
        return None, True


class Usda:
    """USDA FoodData Central's API, only with a key (FDC_API_KEY: free, from api.data.gov; 1,000 requests an hour,
    fdc.nal.usda.gov/api-guide, read 2026-12-22). Without one this source is the monthly file alone."""

    def __init__(self, cfg, key=None, session=None):
        self.key = (key if key is not None else os.environ.get("FDC_API_KEY") or "").strip()
        self.left = int(cfg["usda_calls"]) if self.key else 0
        self.session = session or requests
        self.calls, self.stopped = 0, None

    def product(self, gtin):
        if not self.key or self.stopped or self.left <= 0:
            return None, not self.key          # no key: nothing to ask, the barcode is not held back for it
        self.left -= 1
        self.calls += 1
        try:
            r = self.session.get(FDC_SEARCH, params={"query": gtin.lstrip("0"), "dataType": "Branded", "pageSize": 10, "api_key": self.key},
                                 headers={"accept": "application/json", "user-agent": USER_AGENT}, timeout=30)
            if r.status_code != 200:
                raise requests.RequestException(f"HTTP {r.status_code}")
            foods = (r.json() or {}).get("foods") or []
        except (requests.RequestException, ValueError) as e:
            self.stopped = re.sub(r"api_key=[^&\s]+", "api_key=***", str(e))[:120]
            return None, False
        for f in foods:
            if isinstance(f, dict) and _key(f.get("gtinUpc")) == gtin and f.get("description"):
                brand = str(f.get("brandName") or f.get("brandOwner") or "").strip()
                return {"name": identify.title_case(str(f["description"]).strip()), "brand": identify.title_case(brand) if brand.isupper() else brand,
                        "quantity": str(f.get("packageWeight") or "").split("/")[0].strip(), "src": "usda"}, True
        return None, True


# ----------------------------------------------------------------------------- state and the public log

def _index():
    """The published index lookup/answers.json, or {}."""
    idx = store.read_json(OUT / "answers.json")
    return idx if isinstance(idx, dict) else {}


def _state():
    s = store.read_json(OUT / "state.json")
    if not isinstance(s, dict) or s.get("version") != VERSION or not isinstance(s.get("barcodes"), dict):
        s = {"version": VERSION, "gen": 1, "seq": 0, "barcodes": {}}
    s["gen"], s["seq"] = max(1, int(s.get("gen") or 1)), max(0, int(s.get("seq") or 0))
    return s


def _page_path(gen, page):
    return OUT / "log" / f"g{gen:04d}-{page:06d}.json"


def _int(v):
    return v if isinstance(v, int) and not isinstance(v, bool) and v >= 0 else None


def write_log(state, records, cfg, now):
    """Append records to the public log (each gets the next `seq`), or write the whole log afresh under a generation
    number that was never used. Returns the number of records written.

    The log is written afresh when most of it is superseded; when `lookup.page_size` differs from the size the published
    index names (the Worker finds a record's page with the index's size, so the pages of one generation must all be cut
    by it); and when the published index does not continue this state (lookup/state.json was lost or put back, or a run
    stopped between the pages and the index): a log that went on under the same generation with a lower `seq` would
    never be read. A log written afresh holds every answer that still stands, and then this run's "gone" records, so a
    barcode forgotten in the same run is forgotten at the Worker too."""
    size = cfg["page_size"]
    idx = _index()
    live = [e["rec"] for _, e in sorted(state["barcodes"].items()) if e.get("rec")]
    afresh = None
    if idx and idx.get("page_size") != size:
        afresh = "page size"
    elif idx and (_int(idx.get("gen")) != state["gen"] or _int(idx.get("seq")) != state["seq"]):
        afresh = "the published log does not continue this state"
    elif records and state["seq"] + len(records) > max(3 * len(live) + 2 * size, 4 * size):
        afresh = "mostly superseded"
    if afresh:
        state["gen"] = max(state["gen"], _int(idx.get("gen")) or 0) + 1
        state["seq"] = 0
        records = live + [r for r in records if r.get("kind") == "gone"]      # everything that still holds, once
    elif not records and idx:
        return 0
    gen, seq = state["gen"], state["seq"]
    pages = {}
    for rec in records:
        seq += 1
        pages.setdefault((seq - 1) // size, []).append({"seq": seq, **rec})
    for page, recs in sorted(pages.items()):
        old = store.read_json(_page_path(gen, page)) or {}
        kept = [r for r in old.get("records") or [] if isinstance(r, dict) and r.get("seq", 0) < recs[0]["seq"]] if old.get("gen") == gen else []
        store.write_json(_page_path(gen, page), {"gen": gen, "page": page, "records": kept + recs})
    state["seq"] = seq
    # the index last: the Worker never reads past what the pages hold
    store.write_json(OUT / "answers.json", {"gen": gen, "seq": seq, "page_size": size, "updated": now.isoformat(timespec="seconds")})
    for f in (OUT / "log").glob("g*.json") if (OUT / "log").is_dir() else []:
        if not f.name.startswith(f"g{gen:04d}-"):
            f.unlink()                                   # pages of an earlier generation
    return len(records)


def _record(gtin, e):
    """The public record for a barcode's entry (what the Worker stores and phones are given)."""
    judged = {"agree": sorted(u for u, v in (e.get("votes") or {}).items() if v == "agree"),
              "disagree": sorted(u for u, v in (e.get("votes") or {}).items() if v == "disagree")}
    a = e.get("answer") or {}
    kind = e.get("kind")
    if kind == "item":
        return {"gtin": gtin, "kind": "item", "src": a["src"], "upc": a["upc"], "id": a["id"], "title": a["title"], "at": a["at"], **judged}
    if kind == "equiv":
        return {"gtin": gtin, "kind": "equiv", "src": a["src"], "brand": a["brand"], "name": a["name"], "quantity": a["quantity"],
                "est": a["est"], "conf": a["conf"], "tier": a["tier"], "basis": a["basis"], "basis_id": a["basis_id"], "at": a["at"], **judged}
    if kind == "name":
        return {"gtin": gtin, "kind": "name", "src": a["src"], "brand": a["brand"], "name": a["name"], "quantity": a["quantity"], "at": a["at"], **judged}
    return {"gtin": gtin, "kind": "none", "retry": not e.get("dropped")}


def _title(row):
    return re.sub(r"\s+", " ", str(row.get("name") or "")).strip()[:120]


# ----------------------------------------------------------------------------- the job

def run(wm_factory=None, cfg=None, now=None, session=None, walmart_room=None, open_facts=None, usda=None, want=None):
    """One run of the daily lookup. wm_factory: () -> the pipeline's Walmart client (called only when a barcode needs a
    Walmart call); walmart_room: () -> Walmart calls this job may still make now; want(n): tells the call ledger how many
    barcodes wait for a Walmart call. Returns lookup/latest.json's content. Never raises for a source that is down."""
    from .wm import DailyLimit, Throttled
    cfg = config(cfg)
    now = now or datetime.now(timezone.utc)
    today, stamp = now.date().isoformat(), now.isoformat(timespec="seconds")
    state = _state()
    B = state["barcodes"]
    res = {"checked": stamp, "status": "ok", "worker": None, "reported": 0, "matches": 0, "looked_up": 0, "found": {}, "walmart_calls": 0,
           "open_facts_calls": 0, "usda_calls": 0, "waiting_for_walmart": 0, "published": 0, "followed": len(B), "waiting": 0,
           "not_taken": 0, "gave_way": 0, "notes": []}

    def waits(e):                     # still waiting for an answer: to be asked, or known nowhere yet and to be tried again
        return e.get("kind") == "pending" or (e.get("kind") == "none" and not e.get("dropped"))

    def finish(status=None):
        res["status"] = status or res["status"]
        res["followed"] = len(B)
        res["waiting"] = sum(1 for e in B.values() if waits(e))
        store.write_json(OUT / "state.json", state)
        store.write_json(OUT / "latest.json", res)
        return res

    url = worker_url(cfg)
    res["worker"] = url or None
    read = read_worker(url, session or requests) if url else None
    if not url:
        res["notes"].append("no Worker address: set the LIVE_CHECK_URL repository variable (or lookup.worker_url in data/schedule.json)")
    elif read is None:
        res["notes"].append("the Worker did not answer GET /v1/unknown; barcodes already followed are still checked")
    unknown, matches = read or ([], [])
    res["reported"], res["matches"] = len(unknown), len(matches)

    list_path = identify.snapshot_path()
    manifest = store.read_json(store.ROOT / "build" / "published" / "manifest.json") or {}
    list_version = str(manifest.get("version") or "")
    list_changed = list_version != state.get("list_version")

    # ---- which barcodes to look up now: new ones first (reported on the most days first), then the retries that are due.
    # Only barcodes still waiting for an answer count against `max_waiting`: an answered one (a price-list item, an
    # equivalent, a name) and a dropped one hold no place in it, and a new barcode the price list has needs none. When
    # it is full, a new barcode takes the place of the one that was tried most often without an answer (that one is
    # dropped early), so barcodes nothing knows cannot keep new ones out; what still finds no room is counted
    # (`not_taken`) and waits at the Worker for a later run.
    changed = set()
    new = [u["gtin"] for u in sorted(unknown, key=lambda u: -u["n"]) if u["gtin"] not in B]
    new += [m["gtin"] for m in matches if m["gtin"] not in B and m["gtin"] not in new]
    wanted = new[:int(cfg["max_per_run"])]
    retry = sorted((g for g, e in B.items() if (e.get("kind") == "none" and not e.get("dropped") and str(e.get("next") or "") <= today)
                    or e.get("kind") == "pending"), key=lambda g: B[g].get("checked") or "")

    # ---- 1. the price list, in one pass: the new barcodes and the retries, every followed barcode when the list
    # changed, and the items volunteers matched
    check = set(wanted) | set(retry) | ({g for g, e in B.items() if e.get("kind") != "item"} if list_changed else set())
    voted = {m["upc"] for m in matches} | {u for e in B.values() for u in (e.get("votes") or {})}
    by_key, _ = scan_list(list_path, check | voted) if (check or voted) else ({}, {})

    needs_room = [g for g in wanted if g not in by_key]
    room_new = max(0, cfg["max_waiting"] - sum(1 for e in B.values() if waits(e)))
    if len(needs_room) > room_new:
        tried = sorted((g for g, e in B.items() if e.get("kind") == "none" and not e.get("dropped")),
                       key=lambda g: (-int(B[g].get("tries") or 0), B[g].get("checked") or "", g))
        for g in tried[:len(needs_room) - room_new]:
            B[g].update(dropped=True, dropped_on=today, checked=stamp)
            B[g].pop("next", None)
            B[g].pop("wm", None)
            changed.add(g)
            res["gave_way"] += 1
        room_new += res["gave_way"]
        retry = [g for g in retry if not B[g].get("dropped")]
    res["not_taken"] = max(0, len(needs_room) - room_new)
    if res["not_taken"]:
        res["notes"].append(f"{res['not_taken']} new barcodes not taken: {cfg['max_waiting']} already wait for an answer")
    if res["gave_way"]:
        res["notes"].append(f"{res['gave_way']} barcodes no source knew gave their place to new ones (max_waiting {cfg['max_waiting']})")
    left_out = set(needs_room[room_new:])
    work = ([g for g in wanted if g not in left_out] + retry)[:int(cfg["max_per_run"])]
    for g in work:
        B.setdefault(g, {"first": today, "kind": "pending", "tries": 0})
    judge = [(m["gtin"], m["upc"]) for m in matches if m["gtin"] in B]

    def set_item(g, row, src):
        B[g].update(kind="item", answer={"src": src, "upc": row["upc"], "id": row["id"], "title": _title(row), "at": today},
                    checked=stamp, dropped=False)
        B[g].pop("next", None)
        B[g].pop("wm", None)
        changed.add(g)

    for g in check:
        if g in B and g in by_key and not (B[g].get("kind") == "item" and (B[g].get("answer") or {}).get("upc") == g):
            set_item(g, by_key[g], "list")
    todo = [g for g in work if B[g].get("kind") != "item"]

    # ---- 2. Walmart by barcode (one call each, inside this job's allowance). A barcode Walmart already answered in
    # this round of tries (`wm`: the day it said "not found", or named nothing usable) is not asked there again while
    # the other sources are still to be asked: its next Walmart call is on its own retry day.
    products = {}                     # barcode -> [product, ...] in the order of trust: Walmart, USDA, Open Facts
    asked = set()                     # barcodes every source was asked about in this run
    wm_items, waiting = {}, []
    allowance = walmart_room() if walmart_room else 0
    ask = [g for g in todo if not B[g].get("wm")]
    if ask and wm_factory and allowance > 0:
        wm = wm_factory()
        before = getattr(wm, "calls", 0)
        for i, g in enumerate(ask):
            if i >= allowance:
                waiting = ask[i:]
                break
            try:
                wm_items[g] = walmart_lookup(wm, g)
            except (DailyLimit, Throttled) as e:
                waiting = ask[i:]
                res["walmart_error"] = f"{type(e).__name__}: {str(e)[:160]}"
                res["notes"].append(f"Walmart lookups stopped: {str(e)[:160]}")
                break
            except Exception as e:      # an outage or a refused key on Walmart's side: these barcodes wait, the run goes on
                waiting = ask[i:]
                res["walmart_error"] = f"{type(e).__name__}: {str(e)[:160]}"
                res["notes"].append(f"Walmart lookups stopped: {type(e).__name__}: {str(e)[:160]}")
                break
        res["walmart_calls"] = getattr(wm, "calls", 0) - before
    elif ask and wm_factory:
        waiting = list(ask)
        res["notes"].append("no room for Walmart lookups now (crawler/quota.py); the barcodes wait for the next run")
    elif ask:
        res["notes"].append("Walmart lookups are off for this run")
    res["waiting_for_walmart"] = len(waiting)
    if want:
        want(len(waiting))
    ids = {str(it["itemId"]) for items in wm_items.values() for it in items}
    _, by_id = scan_list(list_path, (), ids) if ids else ({}, {})
    for g, items in wm_items.items():
        own = [it for it in items if walmart_sold(it) and str(it["itemId"]) in by_id]
        hit = own[0] if own else next((it for it in items if str(it["itemId"]) in by_id), None)
        if hit:
            set_item(g, by_id[str(hit["itemId"])], "walmart")
            continue
        B[g]["wm"] = today
        if items and walmart_product(items[0]):
            products.setdefault(g, []).append(walmart_product(items[0]))
    waiting_set = set(waiting)
    todo = [g for g in todo if B[g].get("kind") != "item" and g not in waiting_set]

    # ---- 3. the other sources: the monthly files, then the Open Facts API, then USDA's API when there is a key
    bulk = bulk_products(identify.OUT / "products_us.jsonl.gz", todo)
    of = open_facts or OpenFacts(cfg, session)
    fdc = usda or Usda(cfg, session=session)
    for g in todo:
        complete = True
        if g in bulk:
            products.setdefault(g, []).append(bulk[g])
        elif g not in products:               # Walmart's own name for it is enough: the APIs are for what nothing names yet
            for source in (fdc, of):
                p, was_asked = source.product(g)
                complete = complete and was_asked
                if p:
                    products.setdefault(g, []).append(p)
                    break
        if complete or g in products:
            asked.add(g)
    res["open_facts_calls"], res["usda_calls"] = of.calls, fdc.calls
    for source, label in ((of, "Open Facts"), (fdc, "USDA")):
        if source.stopped:
            res["notes"].append(f"{label} API stopped answering ({source.stopped}); the barcodes left are asked in the next run")
    for g in list(products):
        products[g] = sorted((p for p in products[g] if has_name(p)), key=lambda p: ("walmart", "usda", "openfacts").index(p["src"]))
        if not products[g]:
            del products[g]

    # ---- equivalents: identify's own matcher, built only when a product needs a value (or the list changed)
    revalue = {g for g, e in B.items() if e.get("kind") in ("equiv", "name") and e.get("product")} if list_changed else set()
    need = set(products) | revalue
    matcher = None
    if need and store.jsonl_exists(list_path):
        matcher = identify.Matcher(store.iter_jsonl_gz(list_path))
    basis_upc = {}
    if matcher:
        basis_upc = {str(r["id"]): r.get("upc") for r in matcher.wm}

    def set_product(g, plist):
        e = B[g]
        best = None
        for p in plist:                       # the first source whose product can be valued; else the first name
            status, rec = matcher.one({"upc": g, **p}) if matcher else ("no_equivalent", None)
            if rec and basis_upc.get(str(rec["basis_id"])):
                best = (p, rec)
                break
        p = best[0] if best else plist[0]
        common = {"src": p["src"], "brand": p["brand"][:60], "name": p["name"][:120], "quantity": p["quantity"][:40], "at": today}
        before = (e.get("kind"), e.get("answer"))
        if best:
            rec = best[1]
            e.update(kind="equiv", answer={**common, "est": int(round(rec["est_price"] * 100)), "conf": rec["confidence"],
                                           "tier": rec["store_brand_factor"] is not None, "basis": basis_upc[str(rec["basis_id"])],
                                           "basis_id": rec["basis_id"]})
        else:
            e.update(kind="name", answer=common)
        e.update(product={k: p[k] for k in ("name", "brand", "quantity", "src")}, checked=stamp, dropped=False)
        e.pop("next", None)
        e.pop("wm", None)
        if before[0] != e["kind"] or {**(before[1] or {}), "at": ""} != {**e["answer"], "at": ""}:
            changed.add(g)
        else:
            e["answer"]["at"] = (before[1] or {}).get("at") or today      # nothing new: the record keeps its date

    for g, plist in products.items():
        set_product(g, plist)
    for g in revalue - set(products):
        if B[g].get("kind") in ("equiv", "name"):
            set_product(g, [B[g]["product"]])

    # ---- nothing knows it: try again later, on a slowing schedule, then drop it
    for g in todo:
        e = B[g]
        if g in products or e.get("kind") == "item" or g not in asked:
            continue
        e["tries"] = int(e.get("tries") or 0) + 1
        e.pop("wm", None)                     # this round of tries is over: the next one asks Walmart again
        steps = cfg["retry_days"]
        if e["tries"] > len(steps):
            e.update(kind="none", dropped=True, checked=stamp, dropped_on=today)
            e.pop("next", None)
        else:
            e.update(kind="none", dropped=False, checked=stamp, next=(now + timedelta(days=steps[e["tries"] - 1])).date().isoformat())
        changed.add(g)
    for g in list(B):
        if B[g].get("kind") == "pending":
            B[g]["checked"] = stamp           # still to be asked somewhere: no answer is published for it yet

    # ---- volunteers' matches against the product's name. Every match of a barcode that has a name gets a verdict, so
    # the Worker stops offering it: an item that is not in the price list cannot be shown by any phone and disagrees
    # (judged again when the list changes, with every match judged before).
    pairs = list(dict.fromkeys(judge + ([(g, u) for g, e in B.items() for u in (e.get("votes") or {})] if list_changed else [])))
    for g, upc in pairs:
        e = B[g]
        votes = e.setdefault("votes", {})
        if e.get("kind") == "item":
            verdict = "agree" if upc == e["answer"]["upc"] else "disagree"
        elif e.get("kind") in ("equiv", "name"):
            verdict = "agree" if upc in by_key and agrees(e.get("product") or e["answer"], by_key[upc])[0] else "disagree"
        else:
            continue                          # no name to judge by: the Worker waits for a second phone
        if votes.get(upc) != verdict:
            votes[upc] = verdict
            for old in list(votes)[:-JUDGED_MAX]:
                del votes[old]
            changed.add(g)

    # ---- forget: dropped barcodes after forget_days, and beyond max_answers kept in all the dropped ones first, then the
    # answers checked longest ago (a barcode that still waits is never forgotten for room: max_waiting bounds those)
    gone = [g for g, e in B.items() if e.get("dropped") and str(e.get("dropped_on") or today) <= (now - timedelta(days=cfg["forget_days"])).date().isoformat()]
    over = len(B) - len(gone) - cfg["max_answers"]
    if over > 0:
        rest = sorted((g for g in B if g not in gone and not waits(B[g])), key=lambda g: (not B[g].get("dropped"), B[g].get("checked") or "", g))
        gone += rest[:over]
    records = []
    for g in gone:
        if B[g].get("rec"):
            records.append({"gtin": g, "kind": "gone"})
        del B[g]
        changed.discard(g)
    for g in sorted(changed):
        e = B[g]
        if e.get("kind") == "pending":
            continue
        rec = _record(g, e)
        if rec != e.get("rec"):
            e["rec"] = rec
            records.append(rec)
    state["list_version"] = list_version
    res["published"] = write_log(state, records, cfg, now)
    res["looked_up"] = len(work)
    res["found"] = {k: sum(1 for g in work if g in B and B[g].get("kind") == k) for k in ("item", "equiv", "name", "none", "pending")}
    res["log"] = {"gen": state["gen"], "seq": state["seq"]}
    if waiting or any(e.get("kind") == "pending" for e in B.values()):
        return finish("waiting")
    if url and read is None:
        return finish("unreachable")
    return finish("ok" if url else "no worker address")


def summary_line(res):
    f = res.get("found") or {}
    return (f"- barcode lookup: {res.get('reported', 0)} waiting at the Worker, {res.get('looked_up', 0)} looked up "
            f"({f.get('item', 0)} in Walmart's list, {f.get('equiv', 0)} valued by equivalent, {f.get('name', 0)} named only, "
            f"{f.get('none', 0)} known nowhere, {f.get('pending', 0)} still to ask); {res.get('matches', 0)} matches to judge; "
            f"{res.get('walmart_calls', 0)} Walmart calls, {res.get('open_facts_calls', 0)} Open Facts, {res.get('usda_calls', 0)} USDA; "
            f"{res.get('published', 0)} answers published; "
            + (f"{res['not_taken']} new barcodes NOT taken for lack of room; " if res.get("not_taken") else "")
            + f"status {res.get('status')}"
            + ("".join(f"\n  - {n}" for n in res.get("notes") or [])))
