"""Build a candidate snapshot from the latest crawled run.

  python -m crawler.process

- Normalizes every raw item (crawler/normalize.py) and counts rejects by reason.
- Merges with the published snapshot for departments not in this run (weekly core refresh
  keeps last month's non-core items) so the snapshot is always complete.
- Promo prices (clearance/flash/limited deals) keep the last normal price when one is known.
- A published row Walmart returns again without a price of its own keeps its last Walmart price, dated (`unlisted`).
- Picks one primary row per UPC for barcode lookups.
Output: store/build/candidate/{items.jsonl.gz, stats.json}
"""
import hashlib, json, math, re, statistics, sys
from collections import Counter, defaultdict
from datetime import datetime, timezone

from . import classify, store, valuation
from . import normalize as normalize_rules
from .normalize import junk_reason, normalize, pack_listing, parse_quantity, to_base

BUILD = store.ROOT / "build"


def latest_run():
    state = store.read_json(store.ROOT / "state" / "run.json")
    if not state or state["status"] not in ("crawled", "built", "published", "awaiting_approval", "needs_review"):
        raise SystemExit("no completed crawl to process")
    return state


_SHARED = ("path", "dept", "unit", "base_unit", "stock", "offer", "size_src", "basis", "cat", "store_stock", "priced")

# A listing the crawl returned without a price of Walmart's own: no price at all, or only another seller's. A published
# row that comes back like this is not a row Walmart dropped from its catalog, and donors hand in exactly this stock,
# so it keeps its last Walmart price with the day of that price (flag `unlisted`, field `priced`) for
# `unlisted_rule.keep_days` of data/categories.json (2026-12-23). A row the crawl did not return at all, and a row
# today's rules reject for any other reason, leave the list as before. So do the rows of a department where more than
# `max_share` of the published rows Walmart had priced come back like this in one crawl (departments of `min_rows` such
# rows or more): that is Walmart answering without prices, not stock running out, and the gates must see it as they did
# before the rule. Rows kept by earlier builds are not counted in that share and stay.
UNLISTED_WHY = ("no_price", "marketplace", "third_party_seller")
UNLISTED_KEEP_DAYS = 365
UNLISTED_MAX_SHARE = 0.35
UNLISTED_MIN_ROWS = 200
# A department past `max_share` is kept after all when an earlier, separate crawl was refused for the same thing
# (docs/DECISIONS.md 2027-01-01): a crawl made after the department's published prices, `confirm_days` or more before
# this one, found about the same share (today's is at most `confirm_margin` above it). Walmart answering without prices
# for a while does not come back the same a week later; stock that ran out does. Seasonal, published in October and
# crawled on 2026-12-25 and 2027-01-01, lost 1,835 and then 1,840 of about 4,600 rows (Easter, Valentine's Day and
# graduation stock, "Not available") and was refused both times; refused every time, its prices never moved again.
UNLISTED_CONFIRM_DAYS = 3
UNLISTED_CONFIRM_MARGIN = 0.05
_REFUSED_DETAIL = re.compile(r"(\d+) of (\d+) published rows came back without Walmart's own price")


def _day(s):
    """The date of an ISO day or timestamp, else None."""
    try:
        return datetime.fromisoformat(str(s)[:10]).date()
    except ValueError:
        return None


def last_priced(r, manifest):
    """The day Walmart last priced a published row: its own `priced` (a row kept unlisted before), else the last crawl
    of its department as the published manifest records it (departments[name].crawled, else the last full publish, else
    the publish itself). None when the manifest says none of these."""
    man = manifest if isinstance(manifest, dict) else {}
    dept = (man.get("departments") or {}).get(r.get("dept"))
    for v in (r.get("priced"), dept.get("crawled") if isinstance(dept, dict) else None, man.get("full_published"), man.get("published")):
        d = _day(v) if v else None
        if d:
            return d
    return None


def earlier_refusals(dept, run_id, manifest, candidate_stats):
    """What the pipeline's own records say of earlier crawls of `dept` that were refused for coming back past
    `max_share` without Walmart's own price: [{"run_id", "share", "day"}]. Two records: the stats.json of the candidate
    still on disk (`unlisted.refused`, dated `built`) and the published manifest's `held` entry (gate
    departments_complete, the count in its detail, dated `since`). Never this run's own (`run_id`), never an entry
    without a run, a share or a day."""
    out = []
    st = candidate_stats if isinstance(candidate_stats, dict) else {}
    un = st.get("unlisted") if isinstance(st.get("unlisted"), dict) else {}
    ref = (un.get("refused") or {}).get(dept) if isinstance(un.get("refused"), dict) else None
    if isinstance(ref, dict):
        out.append({"run_id": st.get("run_id"), "share": ref.get("share"), "day": _day(st.get("built"))})
    held = (manifest.get("held") or {}).get(dept) if isinstance(manifest, dict) and isinstance(manifest.get("held"), dict) else None
    if isinstance(held, dict) and "departments_complete" in str(held.get("gate") or ""):
        m = _REFUSED_DETAIL.search(str(held.get("detail") or ""))
        if m and int(m.group(2)) > 0:
            out.append({"run_id": held.get("run_id"), "share": round(int(m.group(1)) / int(m.group(2)), 4), "day": _day(held.get("since"))})
    return [e for e in out if e["run_id"] and e["run_id"] != run_id and e["day"]
            and isinstance(e["share"], (int, float)) and not isinstance(e["share"], bool)]


def refusal_confirmed(dept, share, crawled, earlier, manifest, rule):
    """The earlier refusal (earlier_refusals) that confirms today's share of `dept` as stock that ran out, else None:
    it was found by a crawl made after the department's published prices and `confirm_days` or more before this one
    (`crawled`: a date), it was itself past `max_share`, and today's share is at most `confirm_margin` above it. A share
    that has grown further since is not the same finding; neither is one of the same day. `confirm_days` that is no
    positive number switches this off."""
    days, margin = rule.get("confirm_days", UNLISTED_CONFIRM_DAYS), rule.get("confirm_margin", UNLISTED_CONFIRM_MARGIN)
    max_share = rule.get("max_share", UNLISTED_MAX_SHARE)
    if not all(isinstance(v, (int, float)) and not isinstance(v, bool) for v in (days, margin, max_share)) or days <= 0 or margin < 0 \
            or crawled is None:
        return None
    dept_man = ((manifest.get("departments") or {}).get(dept) if isinstance(manifest, dict) else None) or {}
    published = _day(dept_man.get("crawled")) if isinstance(dept_man, dict) and dept_man.get("crawled") else None
    for e in sorted(earlier, key=lambda e: e["day"], reverse=True):
        if (crawled - e["day"]).days >= days and (published is None or e["day"] > published) \
                and e["share"] > max_share and share <= e["share"] + margin:
            return e
    return None


def keep_unlisted(r, why, manifest, today, keep_days):
    """A published row the crawl returned without a price of Walmart's own (`why` in UNLISTED_WHY), as the row the
    candidate keeps: its last Walmart price, `priced` the day of that price, not in stock, flagged `unlisted`. None when
    that price is older than keep_days, or its day is unknown: the row leaves the list."""
    day = last_priced(r, manifest)
    if why not in UNLISTED_WHY or day is None or (today - day).days > keep_days:
        return None
    r = derive_pack_listing(r)
    r["priced"], r["stock"], r["online"] = day.isoformat(), "Not available", False
    r["flags"] = list(r.get("flags") or [])
    if "unlisted" not in r["flags"]:
        r["flags"].append("unlisted")
    return _compact(r)


def _compact(row):
    """One copy of each repeated string (a Walmart path, a department, a unit name) across millions of rows, and one
    shared empty tuple for the many rows without variant words: about 15% of a row's memory."""
    for k in _SHARED:
        v = row.get(k)
        if isinstance(v, str):
            row[k] = sys.intern(v)
    if not row.get("variants"):
        row["variants"] = ()
    return row


def build():
    cfg = store.config()
    state = latest_run()
    depts = {d["id"]: d for d in cfg["departments"]}
    run_dir = store.ROOT / "raw" / state["run_id"]
    # state order, not a set: an item listed in two departments always lands in the same one
    # a department the gates set aside (state.set_aside, qa.set_aside_suggestion) is treated as not crawled: its
    # published rows are carried over whole, so the rest of the run can publish without it
    aside = set(state.get("set_aside") or {})
    crawled_depts = [d["id"] for d in state["departments"]
                     if d["status"] == "done" and (depts.get(d["id"]) or {}).get("name") not in aside]

    # the last published snapshot: a department crawled this run needs only each row's last prices (promo guard, price
    # change); every other row is carried over whole. Holding every published row in full beside this run's rows
    # doubled the build's memory.
    crawled_names = {depts[d]["name"] for d in crawled_depts if d in depts}
    prev_rows, carry = {}, {}
    published_by_dept = Counter()     # published rows Walmart priced itself, by department crawled in this run
    prev_path = BUILD / "published" / "items.jsonl.gz"
    if store.jsonl_exists(prev_path):
        for r in store.iter_jsonl_gz(prev_path):
            if r.get("dept") in crawled_names:
                fl = r.get("flags") or ()
                published_by_dept[r.get("dept")] += "unlisted" not in fl
                prev_rows[r["id"]] = (r.get("price"), r.get("online_price", r.get("price")), r.get("unit_price"),
                                      "promo_price" in fl, "kept_normal_price" in fl, "pack_listing" in fl)
            else:
                carry[r["id"]] = _compact(derive_pack_listing(r))

    rows, rejected = {}, {}           # item ids kept (rows) or rejected (and why): a second listing of either is a duplicate
    rejects = defaultdict(Counter)
    rejudged = Counter()              # carried-over rows today's rules no longer keep, by reason
    raw_counts = Counter()
    for dept_id in crawled_depts:
        dept = depts.get(dept_id)
        if not dept:
            continue
        # a split department reads only the child nodes data/categories.json lists now: a node removed after the crawl
        # finished still has its pages on disk (crawl.sync prunes them only while a crawl runs) and must not be built
        nodes = [str(u["id"]) for u in dept.get("split") or []]
        parts = ([p for u in nodes for p in sorted((run_dir / dept_id / u).rglob("part-*.jsonl.gz"))] if nodes
                 else sorted((run_dir / dept_id).rglob("part-*.jsonl.gz")))
        for part in parts:
            for item in store.iter_jsonl_gz(part):
                raw_counts[dept["name"]] += 1
                iid = item.get("itemId")
                if iid in rows or iid in rejected:
                    rejects[dept["name"]]["duplicate"] += 1
                    continue
                row, why = normalize(item, dept, cfg)
                if why:
                    rejected[iid] = why
                    rejects[dept["name"]][why] += 1
                    continue
                prev = prev_rows.get(iid) or carry.pop(iid, None)
                if isinstance(prev, dict):        # listed in another department last time
                    fl = prev.get("flags") or ()
                    prev = (prev.get("price"), prev.get("online_price", prev.get("price")), prev.get("unit_price"),
                            "promo_price" in fl, "kept_normal_price" in fl, "pack_listing" in fl)
                # a promo keeps the last normal price, also when the promo already ran at the last publish (that row
                # carries the normal price it kept, flagged kept_normal_price); without a normal price on record the
                # promo price stands, flagged. The normal price is Walmart.com's, never the store's (online_price), and
                # it must be on the same basis: a bundle listing priced per unit now and as the whole bundle before
                # (the publish before the pack_listing rule) has no normal price on record.
                if prev:
                    p_price, p_online, p_unit, p_promo, p_kept, p_pack_listing = prev
                    same_basis = p_pack_listing == ("pack_listing" in row["flags"])
                    if "promo_price" in row["flags"] and same_basis and isinstance(p_online, (int, float)) and (not p_promo or p_kept):
                        row["promo"] = row["price"]
                        row["price"] = p_online
                        row["unit_price"] = (round(p_unit * p_online / p_price, 4)
                                             if p_unit and p_price and p_online != p_price else p_unit)
                        row["flags"].append("kept_normal_price")
                    if p_price:
                        lp = row.get("listing_pack")
                        row["prev_price"] = round(p_price / lp, 2) if not same_basis and lp and "pack_listing" in row["flags"] else p_price
                rows[iid] = _compact(row)

    # the published rows of this run's departments that Walmart returned without a price of its own: a second pass over
    # the published list for those ids only (the first held one tuple a row, not the rows)
    lost = {iid: why for iid, why in rejected.items() if why in UNLISTED_WHY and iid in prev_rows}
    del prev_rows, rejected
    rule = cfg.get("unlisted_rule") or {}
    keep_days = rule.get("keep_days", UNLISTED_KEEP_DAYS)
    max_share, min_rows = rule.get("max_share", UNLISTED_MAX_SHARE), rule.get("min_rows", UNLISTED_MIN_ROWS)
    unlisted = {"kept": 0, "expired": 0, "reasons": Counter(), "departments": Counter(), "shares": {}, "refused": {}, "confirmed": {}}
    if lost and isinstance(keep_days, (int, float)) and keep_days > 0:
        manifest, today = store.read_json(BUILD / "published" / "manifest.json"), datetime.now(timezone.utc).date()
        # read before this build replaces it: what the candidate on disk, an earlier crawl's, was refused for
        earlier_stats = store.read_json(BUILD / "candidate" / "stats.json")
        crawled = _day(state.get("crawled") or state.get("started") or "") or today
        found, fresh = defaultdict(list), Counter()        # by department: the rows to keep, and how many came back so for the first time
        for r in store.iter_jsonl_gz(prev_path):
            why = lost.get(r["id"])
            if why is None or r["id"] in rows or r["id"] in carry:
                continue
            first = "unlisted" not in (r.get("flags") or ())       # Walmart priced it for the published list
            fresh[r.get("dept")] += first
            kept = keep_unlisted(r, why, manifest, today, keep_days)
            if kept is None:
                unlisted["expired"] += 1
            else:
                found[r.get("dept")].append((kept, why, first))
        for dept_name in sorted(found.keys() | fresh.keys(), key=str):
            n, pub = fresh.get(dept_name, 0), published_by_dept.get(dept_name) or 0
            share = round(n / pub, 4) if pub else 0.0
            unlisted["shares"][dept_name] = share
            # too large a part of the department at once to be stock running out: none of these is kept, they leave the
            # candidate as they did before the rule, and item_count / category_counts judge the crawl. The rows kept
            # by earlier builds are not part of the share and stay
            refuse = isinstance(max_share, (int, float)) and pub >= (min_rows or 0) and share > max_share
            if refuse:
                # the same finding as an earlier, separate crawl's: stock that ran out, kept like any other
                same = refusal_confirmed(dept_name, share, crawled,
                                         earlier_refusals(dept_name, state.get("run_id"), manifest, earlier_stats), manifest, rule)
                if same:
                    refuse = False
                    unlisted["confirmed"][dept_name] = {"published": pub, "unlisted": n, "share": share, "earlier_run": same["run_id"],
                                                        "earlier_share": same["share"], "earlier_day": same["day"].isoformat()}
            if refuse:
                unlisted["refused"][dept_name] = {"published": pub, "unlisted": n, "share": share}
            for kept, why, first in found.get(dept_name, ()):
                if refuse and first:
                    continue
                carry[kept["id"]] = kept
                unlisted["kept"] += 1; unlisted["reasons"][why] += 1; unlisted["departments"][dept_name] += 1
        del found
    del lost
    unlisted_before = {iid: r.get("price") for iid, r in carry.items() if "unlisted" in (r.get("flags") or ())}
    carried = 0
    dept_by_name = {d["name"]: d for d in cfg["departments"]}
    # a row carried over is judged by today's listing rules like a row crawled today (2026-12-22): a rule adopted after
    # its department's last crawl otherwise never reached it until the next one. Skipped while the rules are the ones
    # the published snapshot was built under (its stats.json `rules_hash`): every row in it was judged by them already
    rules = rules_hash()
    rejudge = (store.read_json(BUILD / "published" / "stats.json") or {}).get("rules_hash") != rules
    for iid, r in carry.items():
        if iid not in rows:
            was_placeholder = "placeholder" in (r.get("flags") or ())
            why = rejudge_carried(r, dept_by_name.get(r.get("dept")), cfg) if rejudge else None
            if why:
                rejects[r.get("dept")][why] += 1
                rejudged[why] += 1
                continue
            rejudged["placeholder"] += not was_placeholder and "placeholder" in (r.get("flags") or ())
            rejudged["pack_reread"] += bool(rejudge and (reread_stated_pack(r) or reread_restated_count(r)))
            if "carried_over" not in r.setdefault("flags", []):
                r["flags"].append("carried_over")          # once, however many builds carry the row
            rows[iid] = r; carried += 1
    del carry

    # the store's own shelf price where Walmart gave one recently (data/store.json, crawler/storeprice.py); before price
    # sanity, so a store price is judged like any other
    from . import storeprice
    store_priced = storeprice.apply(rows)

    # a bundle listing that only repeats a plain listing of the same item (same barcode, or same brand and name) adds
    # nothing: the plain listing is Walmart's own price for the unit a volunteer holds, the bundle only an estimate of it
    superseded = []
    for iid, dept_name in drop_redundant_pack_listings(rows, superseded):
        rejects[dept_name]["multipack_listing"] += 1
    for iid, dept_name in superseded:      # an unlisted plain row whose bundle Walmart sells today: the bundle's unit is the row
        rejects[dept_name]["unlisted_bundle_sold"] += 1

    # a marketplace seller's listing the feed returns as Walmart's own: the copies of one title under several shop names
    for iid, dept_name in seller_listings(rows):
        rejects[dept_name]["seller_listing"] += 1

    names_filled = fill_placeholder_names(rows)

    # Walmart's size field says "fl oz" on goods their aisle sells by weight (a can of green beans): ounces (2026-12-22)
    consumable_depts = {d["name"] for d in cfg["departments"] if d.get("consumable")}
    aisle_units = relabel_aisle_units(rows.values(), consumable_depts)

    # categories: the name's noun decided against how coherent each Walmart path is across the whole snapshot
    # (classify.PathStats); rows carried over from an earlier snapshot are classified again with today's rules
    cfg_depts = {d["name"]: d for d in cfg["departments"]}
    stats_paths = classify.PathStats()
    for r in rows.values():
        if "noun" not in r:
            d = cfg_depts.get(r.get("dept"))
            nn = classify.noun(r["name"], r.get("path"), d, cfg) if d else None
            r["noun"] = list(nn) if nn else None
        if "placeholder" not in r.get("flags", []):
            stats_paths.add(r.get("path"), r["noun"])
    for r in rows.values():
        nn, d = r.pop("noun", None), cfg_depts.get(r.get("dept"))
        r["_kind"] = nn[2] if nn else None             # the product noun, used by price sanity; never written
        r["_durable"] = classify.durable(r["name"], nn)   # a model, not a size: the kind rule leaves it alone; never written
        if d:
            r["cat"] = str(classify.decide(tuple(nn) if nn else None, r.get("path"), d, cfg, stats_paths, r["name"]))

    # price sanity before anything that depends on a listing being kept (crawler/valuation.py): an implausible price is
    # withheld, and a placeholder with one is dropped, before primaries are chosen and per-unit prices are judged (a
    # $3e21 listing is not a parsing problem); the equivalent value is attached once per-unit prices are final
    from .qa import unit_outlier_stats, gates_config
    group_min = int(gates_config().get("unit_outlier_group_min") or 50)
    # a stale out-of-stock variant takes the price its in-stock siblings agree on, before any price is judged
    family_rows, family_lines = valuation.apply_family_prices(rows.values(), consumable_depts)
    # an unlisted row the line's in-stock members have just priced shows today's price: `priced` is the day of the price
    # shown, so it is today (and the row's keep_days count from the last day Walmart or its line priced it)
    family_unlisted = 0
    for iid, before in unlisted_before.items():
        r = rows.get(iid)
        if r is not None and "family_price" in (r.get("flags") or ()) and r.get("price") != before:
            r["priced"] = datetime.now(timezone.utc).date().isoformat()
            family_unlisted += 1
    del unlisted_before
    bounds, dropped_placeholders = valuation.withhold(rows, gates_config(), group_min)
    for _, dept_name, why in dropped_placeholders:
        rejects[dept_name][why] += 1

    # per-unit prices that are more than 10x off their category+unit median are almost always a parsing
    # artefact (a packet size taken for the carton, a count read as a weight): keep the item price, drop the
    # per-unit price and flag the row so the app shows nothing misleading and identify.py never uses it as a basis
    before_share, _, before = unit_outlier_stats(rows.values(), group_min)
    resolved = resolve_packs(rows.values(), group_min)
    # a bundle's unit whose name states the bundle's own count ("(12 pack) ... (Pack of 12)") is one piece when its price
    # says so (2026-12-23); after pack resolution, so its medians are the corrected ones
    restated = settle_pack_listings(rows.values(), group_min)
    # a listing priced far above the item's own in-stock siblings (the other flavours of one product line) is a stale
    # listing, withheld and valued from a sibling below; after pack resolution, so a case the name supports stays a case
    valuation.withhold_sibling_outliers(rows.values())
    valuation.withhold_kind_outliers(rows.values())        # then far above the same kind of item (the broader family)
    raw_share, unit_priced, outliers = unit_outlier_stats(rows.values(), group_min)
    for o in outliers:
        r = rows[o["id"]]
        r["unit_price"] = None
        r["flags"].append("unit_price_suspect")
    # last, once every size and per-unit price is final: a listing Walmart no longer sells, far above the other listings
    # of the same product per unit, whose name reads as one unit, is withheld; the rest it finds is counted (2026-12-22)
    line_stats = valuation.apply_line_outliers(rows.values(), consumable_depts)
    unit_outliers_raw = {"share": raw_share, "unit_priced_rows": unit_priced, "count": len(outliers),
                         "examples": outliers[:25], "before_pack_resolution": {"share": before_share, "count": len(before)},
                         "pack_resolved": resolved, "pack_restated": restated, "scope": "consumable departments (no per-unit price elsewhere)"}

    # one primary row per UPC (barcode lookups): prefer current, a believable price, in stock, normal price, then the
    # lowest price (a single unit, not a case listed under the same barcode: Similac Advance 12.4 oz at $21.97, not
    # its $120.72 listing), then the newest listing
    by_upc = defaultdict(list)
    for r in rows.values():
        r.pop("primary", None)
        if r.get("upc"):
            by_upc[r["upc"]].append(r)
    conflicts = []
    for upc, group in by_upc.items():
        group.sort(key=lambda r: ("retired_upc" in r["flags"], bool(r.get("price_withheld")),
                                  (r.get("store_stock") or r.get("stock")) != "Available",
                                  "promo_price" in r["flags"], r["price"], -int(r["id"])))
        group[0]["primary"] = True
        prices = [g["price"] for g in group]
        if len(group) > 1 and max(prices) > 1.5 * min(prices):
            conflicts.append({"upc": upc, "items": [(g["id"], g["name"], g["price"]) for g in group][:5]})

    withheld = valuation.attach_values(rows, bounds, group_min)
    for r in rows.values():
        r.pop("_kind", None); r.pop("_durable", None)
    price_bounds = {d: {"low": lo, "high": hi, "p99": p99} for d, (lo, hi, p99) in bounds.items()}

    stamp = datetime.now(timezone.utc).isoformat(timespec="seconds")
    out = BUILD / "candidate"
    n = store.write_jsonl_gz(out / "items.jsonl.gz", sorted(rows.values(), key=lambda r: r["id"]))
    stats = {
        "built": stamp, "run_id": state["run_id"], "plan": state["plan"], "items": n,
        "upcs": len(by_upc), "carried_over": carried,
        "raw_by_department": dict(raw_counts),
        "kept_by_category": dict(Counter(r["cat"] for r in rows.values())),
        "kept_by_department": dict(Counter(r["dept"] for r in rows.values())),
        "rejects_by_department": {k: dict(v) for k, v in rejects.items()},
        "flags": dict(Counter(f for r in rows.values() for f in r["flags"])),
        "upc_price_conflicts": len(conflicts), "upc_price_conflict_examples": conflicts[:25],
        "unit_outliers_raw": unit_outliers_raw,
        "price_bounds": price_bounds, "price_withheld": withheld,
        "store_prices": {"rows": store_priced, "store": (storeprice.config() or {}).get("name")},
        "family_prices": {"rows": family_rows, "lines": family_lines,
                          "rule": "an out-of-stock variant takes the price at least 3 in-stock variants of its line agree on"},
        "line_outliers": line_stats, "aisle_units": aisle_units,
        "rules_hash": rules, "build_hash": build_hash(),
        # published rows Walmart returned without a price of its own, kept at their last Walmart price (UNLISTED_WHY)
        "unlisted": {"kept": unlisted["kept"], "expired": unlisted["expired"], "keep_days": keep_days,
                     "max_share": max_share, "min_rows": min_rows,
                     "reasons": dict(unlisted["reasons"]), "departments": dict(unlisted["departments"]),
                     # per department crawled: the share of the published rows Walmart had priced that came back
                     # without its own price, and the departments where that was more than max_share (none of those kept)
                     "shares": unlisted["shares"], "refused": unlisted["refused"], "line_priced": family_unlisted,
                     # past max_share and kept all the same: an earlier, separate crawl found the same (refusal_confirmed)
                     **({"confirmed": unlisted["confirmed"]} if unlisted["confirmed"] else {}),
                     "in_list": sum(1 for r in rows.values() if "unlisted" in r["flags"]),
                     "in_list_by_department": dict(Counter(r.get("dept") for r in rows.values() if "unlisted" in r["flags"]))},
        "carried_rejudged": {"carried": carried + sum(v for k, v in rejudged.items() if k not in IN_PLACE), "judged": rejudge,
                             "changed": sum(rejudged.values()), "reasons": {k: v for k, v in sorted(rejudged.items()) if v}},
        "placeholders": {"count": sum(1 for r in rows.values() if "placeholder" in r["flags"]), "names_filled": names_filled,
                         "examples": [{"id": r["id"], "upc": r.get("upc"), "name": r["name"], "listed_name": r.get("listed_name"),
                                       "name_src": r.get("name_src"), "dept": r["dept"],
                                       "price": r["price"]} for r in rows.values() if "placeholder" in r["flags"]][:50]},
    }
    store.write_json(out / "stats.json", stats)
    state["status"] = "built"
    store.write_json(store.ROOT / "state" / "run.json", state)
    print(f"candidate: {n} items, {len(by_upc)} UPCs, {carried} carried over")
    return stats


REJUDGE_VERSION = 1        # raise when rejudge_carried itself changes what it decides


def rules_hash():
    """What a listing is judged by: the rule code (classify.py, normalize.py) and the scope file (data/categories.json:
    exclusions, excluded paths, price ceilings). A snapshot records it in stats.json; while it is unchanged the rows
    carried over from that snapshot need no second judgement (about ten minutes of a build over 2.2 million rows)."""
    h = hashlib.sha256(str(REJUDGE_VERSION).encode())
    for path in (classify.__file__, normalize.__code__.co_filename, store.CONFIG):
        with open(path, "rb") as f:
            h.update(f.read())
    return h.hexdigest()[:16]


def build_hash():
    """What a candidate is built by: the listing rules (rules_hash) and the code that turns a crawl into a candidate
    (this file, valuation.py). A hold records it (gates.json `rules`, state.held_over, manifest.held); when it differs
    from today's, the held crawl was judged by rules that have changed since, so ci.decide() builds a standing candidate
    again and no longer keeps the held departments from their next crawl."""
    h = hashlib.sha256(rules_hash().encode())
    for path in (__file__, valuation.__file__):
        with open(path, "rb") as f:
            h.update(f.read())
    return h.hexdigest()[:16]


def rejudge_carried(r, dept, cfg):
    """Judge a row carried over from the published snapshot by today's listing rules, as normalize() would judge the
    listing it came from: the reason it is no longer carried (an exclusion, a price ceiling, a test listing or store
    display, a placeholder without a usable barcode), else None. A name that today's rules read as identifying no
    product ("RAGU'" by RAGÚ, carried since the first crawl as a product at $19.49 with no size) is flagged
    `placeholder` in place, so fill_placeholder_names() names it and it leaves typed search. Until 2026-12-22 a rule
    reached a department only at its next crawl, and a row Walmart no longer returned kept the old verdict for good.
    Rows already flagged, and rows of a department no longer in data/categories.json, are left as they are."""
    fl = r.get("flags") or []
    if not dept or not isinstance(r.get("price"), (int, float)) or r["price"] <= 0:
        return None
    # the price normalize() judged: one unit at Walmart.com's price (the shelf price replaces it later, storeprice.apply)
    unit = r["online_price"] if "store_price" in fl and isinstance(r.get("online_price"), (int, float)) and r["online_price"] > 0 else r["price"]
    # the listing's size field is not carried, so "food_without_upc_or_size" is never re-judged ("size": True)
    name = r.get("listed_name") or r.get("name")       # what Walmart called it, not the name a placeholder was given
    # normalize() judged the listing under the name Walmart gave it, the "(N pack)" wrapper of a bundle listing included,
    # and only the placeholder rules on the name inside: "(2 pack) The Dodo: ... Dog Harness" is no title of a film
    n = r.get("listing_pack") if "pack_listing" in fl else None
    listed = f"({n} pack) {name}" if isinstance(n, int) and n > 1 else name
    item = {"name": listed, "brandName": r.get("brand"), "categoryPath": r.get("path"), "upc": r.get("upc"),
            "salePrice": unit, "size": True}
    why = junk_reason(item, dept["name"], cfg, dept.get("consumable", True), price=unit)
    if why:
        return why
    if "placeholder" in fl:
        return None
    kind = classify.placeholder_kind(name, r.get("brand"), unit)
    if kind and r.get("upc") and r["upc"][1:3] == "04":
        kind = "test"
    if kind in classify.DROPPED_PLACEHOLDERS:
        return classify.DROPPED_PLACEHOLDERS[kind]
    if kind == "generic":
        if not r.get("upc") or "upc_check_digit" in fl or "retired_upc" in fl:
            return "placeholder_no_barcode"
        r["flags"] = list(fl) + ["placeholder"]
        r["unit_price"] = None                 # a placeholder has no per-unit price (normalize)
    return None


IN_PLACE = ("placeholder", "pack_reread")      # what re-judging changes on a carried row that stays in the list


def reread_stated_pack(r):
    """A carried-over row whose name states a count before the size of its containers ("(12) 3.5 oz. Trays",
    normalize.COUNT_BEFORE_SIZE), read as one container before that rule: the pack today's rule reads, in place. Only
    a row sized by its name that the build never re-read (no `pack_resolved`) and whose price is shown; its per-unit
    price follows and is judged again by the outlier pass. True when the row changed."""
    fl = r.get("flags") or []
    name = r.get("name") or ""
    if ((r.get("pack") or 1) != 1 or r.get("size") is None or r.get("size_src") != "name" or "pack_resolved" in fl
            or "price_withheld" in fl or r.get("price_withheld") or not normalize_rules.COUNT_BEFORE_SIZE.search(name)):
        return False
    size, unit, pack = parse_quantity(name, extended=False)
    if not pack or pack <= 1 or size != r["size"] or unit != r.get("unit"):
        return False
    r["pack"] = pack
    _reprice_unit(r)
    return True


def reread_restated_count(r):
    """A carried-over row that states one count twice, read before the rules of 2026-12-25 (issue #82), in place: the
    unit of a bundle listing whose name still starts with the bundle's own "(Pack of N)" (normalize.pack_listing strips
    it today: the name without it and pack 1, unless the rest of the name states a pack of its own, which the next
    crawl reads), and a count that is both the size and the pack
    (normalize.count_read_twice: pack 1). Never a row the build resolved or withheld; the price is not changed, the
    per-unit price follows and is judged again by the outlier pass. True when the row changed."""
    fl = r.get("flags") or []
    name, pack = r.get("name") or "", r.get("pack")
    if isinstance(pack, bool) or not isinstance(pack, int) or pack <= 1 or "pack_resolved" in fl or "price_withheld" in fl or r.get("price_withheld"):
        return False
    m = normalize_rules.RESTATED_WRAPPER_RX.match(name)
    if "pack_listing" in fl and m and int(m.group(1)) == pack == r.get("listing_pack") and name[m.end():].strip():
        rest = name[m.end():].strip()
        if parse_quantity(rest, extended=False)[2] or (r.get("size") is None and parse_quantity(rest)[2]):
            return False              # "3.7 Ounce, 8 Bar Pack": the unit's own pack is read at its next crawl
        r["name"], r["pack"] = rest, 1
    elif normalize_rules.count_read_twice(name, r.get("size"), r.get("unit"), pack):
        r["pack"] = 1
    else:
        return False
    _reprice_unit(r)
    return True


def _reprice_unit(r):
    """The per-unit price of a row whose pack was just re-read, for a row that has one or lost it as an outlier under
    the old reading (`unit_price_suspect`: the build's outlier pass judges the new one)."""
    fl = r.get("flags") or []
    base, price = r.get("base_qty"), r.get("price")
    if not base or not isinstance(price, (int, float)) or not (isinstance(r.get("unit_price"), (int, float)) or "unit_price_suspect" in fl):
        return
    r["unit_price"] = round(price / (base * (r.get("pack") or 1)), 4)
    r["flags"] = [f for f in fl if f != "unit_price_suspect"]


RESTATED_BAND = 3          # the pack reading this far below comparable rows, the one-piece reading within it


def settle_pack_listings(rows, group_min=50):
    """Walmart's "(N pack)" wrapper sometimes only repeats the count the name states itself: "(12 pack) Halo ... 5.5-Ounce
    Can (Pack of 12)" at $31.68 is twelve cans, not twelve packs of twelve. normalize() prices the row at 1/N and reads
    the name's own pack, so such a row said "pack of 12" at the price of one can ($2.64, 4 cents an ounce); no name
    tells the two apart ("(4 pack) GoGo squeeZ ... 3.2 oz, 4 Pack" at $8.71 is four 4-packs), the price does. A unit
    of a bundle (flag pack_listing) whose own pack P divides N is one piece (pack 1, flag `pack_resolved`) when its
    per-unit price as a pack of P is more than RESTATED_BAND times below the median of comparable rows
    (qa.unit_price_medians, the groups resolve_packs uses) and as one piece within RESTATED_BAND times of it. The price
    is not changed: it is the bundle's divided by N either way. Rows without a size, without a per-unit price or with
    a withheld price are left. Returns how many rows changed."""
    from .qa import unit_price_medians
    rows = list(rows)
    lookup = unit_price_medians(rows, group_min)
    changed = 0
    for r in rows:
        fl = r.get("flags") or []
        n, p, base, price = r.get("listing_pack"), r.get("pack"), r.get("base_qty"), r.get("price")
        if ("pack_listing" not in fl or isinstance(n, bool) or not isinstance(n, int) or not isinstance(p, int) or p <= 1
                or n % p or not base or not isinstance(price, (int, float)) or price <= 0
                or "price_withheld" in fl or r.get("price_withheld")
                or not (isinstance(r.get("unit_price"), (int, float)) or "unit_price_suspect" in fl)):
            continue
        m = lookup(r)[0]
        if not m:
            continue
        as_pack, as_one = price / (base * p), price / base
        if as_pack < m / RESTATED_BAND and m / RESTATED_BAND <= as_one <= m * RESTATED_BAND:
            r["pack"] = 1
            _reprice_unit(r)
            if "pack_resolved" not in r["flags"]:
                r["flags"].append("pack_resolved")
            changed += 1
    return changed


AISLE_MIN = 50             # name-sized rows before an aisle says how its goods are measured
AISLE_VOLUME_MAX = 0.05    # ... by weight, when no more than this share of them state a volume
# a name that says the item is a liquid keeps the size field's fl oz wherever Walmart files it (pizza sauce among the
# crusts, lemon juice among Indian foods); "Drink Mix" and "Tea Bags" are powders and leaves
LIQUID_RX = re.compile(r"\b(?:fl|fluid|liquid|juices?|shampoos?|conditioners?|lotions?|body\s+wash|dressings?|vinaigrettes?|"
                       r"vinegars?|syrups?|sauces?|salsas?|marinades?|broths?|sprays?|mists?|serums?|waters?|sodas?|"
                       r"cold[\s-]*brew(?:ed)?|drinks?(?!\s+mix)|shakes?|creamers?|concentrates?|soup\s+base|enhancers?|mio|"
                       r"mouthwash|rinses?|cleaners?|(?:vegetable|cooking|essential|lip)\s+oils?|polish|drops)\b", re.I)
SOAP_RX, BAR_RX = re.compile(r"\bsoaps?\b", re.I), re.compile(r"\bbars?\b", re.I)      # a soap that is not a bar is a liquid


def _liquid(name):
    return bool(LIQUID_RX.search(name) or (SOAP_RX.search(name) and not BAR_RX.search(name)))


def _aisle_levels(r):
    parts = [p for p in str(r.get("path") or "").split("/") if p][2:]           # drop "Home Page/<Department>"
    return ["/".join(parts[:i]) for i in range(len(parts), 0, -1)]


def relabel_aisle_units(rows, consumable_depts=None):
    """Walmart's size field labels weight goods in fluid ounces ("Libby's Whole Green Beans" with size "14.5 fl oz",
    Pop-Tarts at "28.2 fl oz", oatmeal, crackers): about 900 rows in aisles sold by weight on the 2026-10-21 list, most of them Food. A size
    in fl oz that came from the size field, never from the name, on a row whose aisle sells by weight is that many
    ounces: the aisle is the most specific Walmart path level with at least AISLE_MIN rows sized by their NAME in oz or
    fl oz, and it sells by weight when at most AISLE_VOLUME_MAX of those state a volume. The number stays (a can
    labelled 14.5 is 14.5 oz net weight), the unit becomes oz, the row is flagged `unit_by_aisle`. A name that says
    "fl oz" is never changed, nor a name that calls the item a liquid (_liquid: juice, sauce, a cold brew, a cleaner, a
    rinse, a soap that is no bar), nor millilitres, litres or gallons: nobody writes those for a weight. Rows of `consumable_depts` only (elsewhere no per-unit price depends on it).
    Returns {"rows" (relabelled now), "flagged" (rows carrying the flag, carried-over ones included), "size_field_rows",
    "examples"}."""
    rows = [r for r in rows if consumable_depts is None or r.get("dept") in consumable_depts]
    named = defaultdict(lambda: [0, 0])                # aisle -> [rows sized by name, of them by volume]
    for r in rows:
        if r.get("size_src") == "name" and r.get("base_unit") in ("oz", "fl oz") and "placeholder" not in (r.get("flags") or ()):
            for lvl in _aisle_levels(r):
                named[(r.get("dept"), lvl)][0] += 1
                named[(r.get("dept"), lvl)][1] += r["base_unit"] == "fl oz"
    changed, examples, from_field, flagged = 0, [], 0, 0
    for r in rows:
        from_field += r.get("size_src") == "size_field" and r.get("size") is not None
        flagged += "unit_by_aisle" in (r.get("flags") or ())               # relabelled by an earlier build, carried over
        if r.get("unit") != "fl oz" or r.get("size_src") != "size_field" or _liquid(r.get("name") or ""):
            continue
        for lvl in _aisle_levels(r):
            n, vol = named.get((r.get("dept"), lvl), (0, 0))
            if n >= AISLE_MIN:
                if vol <= AISLE_VOLUME_MAX * n:
                    r["unit"], r["base_unit"] = "oz", "oz"
                    r["flags"] = list(r.get("flags") or []) + ["unit_by_aisle"]
                    changed += 1
                    if len(examples) < 25:
                        examples.append({"id": r["id"], "name": r.get("name"), "size": r.get("size"), "aisle": lvl})
                break
    return {"rows": changed, "flagged": flagged + changed, "size_field_rows": from_field, "examples": examples}


def derive_pack_listing(r):
    """A row carried over from a snapshot built before the pack_listing rule (its name still starts with "(N pack)"):
    the same conversion normalize() makes, in place. Rows already converted, or not bundle listings, are returned as
    they are."""
    if "pack_listing" in (r.get("flags") or ()):
        return r
    inner, n = pack_listing(r.get("name") or "")
    if not n or not isinstance(r.get("price"), (int, float)):
        return r
    r["listing_price"], r["listing_pack"] = r["price"], n
    r["name"] = inner
    r["price"] = round(r["price"] / n, 2)
    if isinstance(r.get("online_price"), (int, float)):
        r["online_price"] = round(r["online_price"] / n, 2)
    if isinstance(r.get("promo"), (int, float)):
        r["promo"] = round(r["promo"] / n, 2)
    size, unit, pack = parse_quantity(inner)
    base, dim = to_base(size, unit)
    if size is not None:
        r.update(size=size, unit=unit, pack=pack or 1, base_qty=base, base_unit=dim)
    else:
        r["pack"] = pack or 1
    if isinstance(r.get("unit_price"), (int, float)) and r.get("base_qty"):
        r["unit_price"] = round(r["price"] / (r["base_qty"] * (r.get("pack") or 1)), 4)
    r["flags"] = list(r.get("flags") or []) + ["pack_listing"]
    return r


def _same_item_key(r):
    return " ".join(f"{r.get('brand') or ''} {r.get('name') or ''}".lower().split())


def drop_redundant_pack_listings(rows, superseded=None):
    """Remove the one-unit rows derived from bundle listings (flag pack_listing) whose item also has a plain listing:
    the same barcode, or the same brand and name. rows is a dict id -> row, changed in place. Returns the (id,
    department) pairs removed, for the reject counts. A plain listing Walmart no longer prices itself (`unlisted`) is
    not Walmart's price for the unit today (2026-12-23): where the unit of a bundle crawled for this list carries the
    same barcode, the unit stays and that plain row goes (its pair is appended to `superseded` when a list is given).
    A unit that matches such a row by name only goes as before: it has no barcode of the item (measured on the crawl of
    2026-12-22: the 12-pack of a canned fruit mix, no barcode, against the kept single with one), and a scan must still
    find the item."""
    plain_upcs, plain_names, stale = set(), set(), {}
    for iid, r in rows.items():
        fl = r.get("flags") or ()
        if "pack_listing" in fl or "placeholder" in fl:
            continue
        if "unlisted" in fl and r.get("upc"):
            stale[r["upc"]] = iid                 # decided below, by the bundle units that carry its barcode
        elif r.get("upc"):
            plain_upcs.add(r["upc"])
        plain_names.add(_same_item_key(r))
    dropped, replaced = [], set()
    for iid, r in list(rows.items()):
        fl = r.get("flags") or ()
        if "pack_listing" not in fl:
            continue
        upc = r.get("upc")
        if upc and upc in stale and upc not in plain_upcs and "carried_over" not in fl:
            replaced.add(upc)                     # today's unit price under the item's own barcode
        elif (upc and (upc in plain_upcs or upc in stale)) or _same_item_key(r) in plain_names:
            dropped.append((iid, r.get("dept")))
            del rows[iid]
    for upc in replaced:
        r = rows.pop(stale[upc])
        if superseded is not None:
            superseded.append((r["id"], r.get("dept")))
    return dropped


NAME_NOT_PROVIDED = "(name not provided)"
PSEUDO_BRANDS = valuation.PSEUDO_BRANDS

# A marketplace seller's listing that Walmart's feed returns as its own (2026-12-26, issue #84). Once such a listing has
# no offer left, the feed's `marketplace` flag is false and no seller is named, so junk_reason() sees a Walmart listing
# at its last price. What still tells it apart is its title: sellers copy one title word for word under their own shop
# names ("Bike Back Rear Bag Pannier Rack Bicycle Seat Post Frame Carrier Holder" by Holley, FEELFW, Sunrain, ...),
# while a product Walmart stocks carries its maker's name, in the brand field or in the title.
SELLER_DEPTS = ("Toys",)        # the departments the rule is applied in (measured there; elsewhere it is the owner's call)
SELLER_MIN_WORDS = 6            # a shorter title ("Doll Clothing") can be shared honestly
SELLER_MIN_BRANDS = 3           # unrelated brand names under one title
SELLER_SHOP_MIN = 20            # a brand name with this many copied titles ...
SELLER_SHOP_SHARE = 0.3         # ... making up this share of its listings is a shop's name, not a maker's
NOT_A_SHOP = PSEUDO_BRANDS | normalize_rules.STORE_BRANDS | {"walmart"}
_WORD_RX = re.compile(r"[a-z0-9]+")


def seller_listings(rows, depts=SELLER_DEPTS):
    """Remove the marketplace sellers' listings of `depts`. rows is a dict id -> row, changed in place; returns the
    (id, department) pairs removed. Two steps, both read from the list itself:
      1. a title that stands, word for word, under SELLER_MIN_BRANDS or more brand names, none of them named in it, is one
         seller listing and its copies. A title that any listing's own brand is named in belongs to that brand and
         stays whole ("My Life As Doll Clothing" by My Life As, Funrise and Walmart);
      2. a brand name that step 1 finds on SELLER_SHOP_MIN titles or more, SELLER_SHOP_SHARE of its listings, is a shop's
         name ("Sunrain", "LESHP", "Dodomore"): its other listings go too, unless their title names it.
    "Generic" and the like, Walmart and its store brands are never a brand name here; placeholders and titles under
    SELLER_MIN_WORDS words are not read; a row Walmart or the store sells today always stays."""
    read, brands = {}, {}         # row id -> (title, brand, brand named in title); title -> brand names, None once one is named
    for iid, r in rows.items():
        if r.get("dept") not in depts or "placeholder" in (r.get("flags") or ()):
            continue
        words = _WORD_RX.findall((r.get("name") or "").lower())
        if len(words) < SELLER_MIN_WORDS:
            continue
        title, brand = " ".join(words), (r.get("brand") or "").strip().lower()
        b = "" if brand in NOT_A_SHOP else " ".join(_WORD_RX.findall(brand))
        named = bool(b) and (b in title or any(w in words for w in b.split() if len(w) > 3))
        read[iid] = (title, b, named)
        if named:
            brands[title] = None
        elif b and brands.get(title, ()) is not None:
            brands.setdefault(title, set()).add(b)
    copied = {t for t, bs in brands.items() if bs and len(bs) >= SELLER_MIN_BRANDS}
    listed, hits = Counter(), Counter()
    for title, b, _ in read.values():
        if b:
            listed[b] += 1
            hits[b] += title in copied
    shops = {b for b, n in hits.items() if n >= SELLER_SHOP_MIN and n >= SELLER_SHOP_SHARE * listed[b]}
    dropped = []
    for iid, (title, b, named) in read.items():
        r = rows[iid]
        if ((title in copied or (b in shops and not named)) and r.get("online") is not True
                and "store_price" not in (r.get("flags") or ())):
            dropped.append((iid, r.get("dept")))
    for iid, _ in dropped:
        del rows[iid]
    return dropped


def fill_placeholder_names(rows):
    """Give barcode-only (placeholder) rows a real name, so a scan shows what the item is: the name of another Walmart
    listing with the same UPC, else the Open Food/Beauty/Products Facts name for the UPC (identify/products_us), else
    NAME_NOT_PROVIDED (the app shows it after the brand); never the feed's placeholder text, which stays in
    `listed_name`. A size is taken from the new name, or the Open Facts quantity, when the row has none. Returns counts by
    source."""
    todo = [r for r in rows.values() if "placeholder" in r.get("flags", []) and "listed_name" not in r]
    counts = Counter()
    if not todo:
        return dict(counts)
    need = {r["upc"] for r in todo if r.get("upc")}
    walmart = {}
    for r in rows.values():
        if r.get("upc") in need and "placeholder" not in r.get("flags", []):
            prev = walmart.get(r["upc"])
            # the plain listing's name beats a "(6 pack) ..." wrapper of the same barcode
            if prev is None or (prev[0].startswith("(") and not r["name"].startswith("(")):
                walmart[r["upc"]] = (r["name"], r.get("brand"), None)
    facts = {}
    src = store.ROOT / "identify" / "products_us.jsonl.gz"
    if store.jsonl_exists(src):
        for p in store.iter_jsonl_gz(src):
            if p.get("upc") in need and p.get("name"):
                facts[p["upc"]] = (p["name"], p.get("brand"), p.get("quantity"))
    for r in todo:
        hit, how = walmart.get(r.get("upc")), "walmart_listing"
        if not hit:
            hit, how = facts.get(r.get("upc")), "open_facts"
        r["listed_name"] = r["name"]
        if not hit:
            r["name"], r["name_src"] = NAME_NOT_PROVIDED, "none"
            brand = (r.get("brand") or "").strip().lower()
            # a brand field that only repeats a placeholder name ("Merchandise") is no brand; "PROGRESSO" by Progresso is
            if brand in PSEUDO_BRANDS or (brand == r["listed_name"].strip().lower()
                                          and classify.placeholder_kind(r["listed_name"], None) == "generic"
                                          and not classify.BARE_WORD_RX.fullmatch(r["listed_name"].strip())):
                r["brand"] = None                      # "Merchandise", "ONLINE": showing it would bring the placeholder back
            counts["none"] += 1
            continue
        name, brand, qty = hit
        r["name"], r["name_src"] = name, how
        if brand and (not r.get("brand") or r["brand"].strip().lower() in ("unbranded", "online", "generic")):
            r["brand"] = brand
        r["flags"].append("name_filled")
        r.pop("noun", None)                            # classified again from the real name
        if r.get("size") is None:
            size, unit, _ = parse_quantity(name)
            if size is None and qty:
                size, unit, _ = parse_quantity(qty)
            if size is not None:
                base, dim = to_base(size, unit)
                r.update(size=size, unit=unit, base_qty=base, base_unit=dim)
                if "no_size" in r["flags"]:
                    r["flags"].remove("no_size")
        counts[how] += 1
    return dict(counts)


def resolve_packs(rows, group_min=50, passes=2):
    """Rows whose name supports several pack counts (normalize.pack_options) keep the default reading unless its
    per-unit price is more than 10x off the median of comparable rows: qa.unit_price_medians, the same groups and
    basis the unit-outlier check uses (the most specific category path with at least group_min unit-priced rows in
    the same base unit). Then the reading closest to that median wins, if it lands inside the 10x band, and the row is
    flagged pack_resolved. A second pass re-reads the medians once the first pass has corrected the worst readings.
    pack_options never reaches the snapshot. Returns how many rows changed."""
    from .qa import unit_price_medians
    rows = list(rows)
    changed = 0
    for _ in range(passes):
        lookup = unit_price_medians(rows, group_min)
        moved = 0
        for r in rows:
            opts, up, base = r.get("pack_options"), r.get("unit_price"), r.get("base_qty")
            if not opts or not base or not isinstance(up, (int, float)) or up <= 0:
                continue
            m = lookup(r)[0]
            if not m or m / 10 <= up <= m * 10:
                continue
            best = min(opts, key=lambda p: abs(math.log(r["price"] / (base * p) / m)))
            best_up = round(r["price"] / (base * best), 4)
            if best != r["pack"] and m / 10 <= best_up <= m * 10:
                r["pack"], r["unit_price"] = best, best_up
                if "pack_resolved" not in r["flags"]:
                    r["flags"].append("pack_resolved")
                    changed += 1
                moved += 1
        if not moved:
            break
    for r in rows:
        r.pop("pack_options", None)
    return changed


if __name__ == "__main__":
    build()
