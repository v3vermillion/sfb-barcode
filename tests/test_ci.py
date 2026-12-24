"""crawler/ci.py: the decide() priority queue, peek, the plans' outputs and alerts, and the alert action's bash."""
import contextlib, hashlib, importlib, io, json, os, re, shutil, stat, subprocess, sys, tempfile, types, unittest
from datetime import datetime, timedelta, timezone
from pathlib import Path
from unittest import mock

import crawler.ci as ci
from crawler import alerts

NOW = datetime(2026, 10, 7, 12, 0, tzinfo=timezone.utc)
CFG = {"full_every_days": 30, "core_every_days": 7, "audit_every_days": 7, "identify_every_days": 30,
       "sizing_every_days": 30, "stale_days": 14, "budget_min": 300}
HASH = "hash-of-current-config"
DEPTS = ["1", "2"]
REPO = Path(__file__).resolve().parent.parent


def iso(days_ago):
    return (NOW - timedelta(days=days_ago)).isoformat(timespec="seconds")


def sizing(days_ago=1, depts=DEPTS, error_on=(), checked=None):
    return {d: {"name": f"D{d}", "total_pages": 10, "first_page_items": 200, "est_items": 2000,
                "checked": checked if checked is not None else iso(days_ago),
                **({"error": "RuntimeError: HTTP 400"} if d in error_on else {})} for d in depts}


def manifest(days_ago=1, version="run-1", published=None):
    return {"version": version, "published": published if published is not None else iso(days_ago), "items": 10}


RULES = ci.process.build_hash()      # today's build rules: a hold recorded under them keeps its window


def gates(status="hold", h=HASH):
    g = {"status": status, "gates": {}, "checked": iso(0), "rules": RULES, "rules_checked": RULES}
    if h is not None:
        g["config_hash"] = h
    return g


def state(status, run_id="run-1", **extra):
    return {"run_id": run_id, "plan": "full", "status": status, "departments": [], "started": iso(1), "updated": iso(0),
            "calls": 0, "throttle_wait_s": 0, **extra}


def live_state():
    """A copy of the real data-store state taken mid-crawl (refreshed 2026-10-12: Sports & Outdoors at page 5795 with a
    saved lastDoc cursor and every other department done, Home and Home Improvement as five child nodes each, Books and
    Auto & Tires dropped): what a merge must resume from. The scope decision of 2026-10-12 drops Sports & Outdoors and
    narrows Home Improvement to two nodes, so the resumed crawl must finish without another Sports request."""
    return json.loads((REPO / "tests" / "fixtures" / "run-live.json").read_text())


STORE_FRESH = {"store_id": "2266", "due": 0, "next_due": "2026-12-31"}     # store prices all current
LOOKUP_FRESH = {"checked": iso(0.1), "status": "ok"}                      # the daily barcode lookup ran today


def dec(st=None, man=None, siz=None, audit=None, g=None, cfg=CFG, identify=None, depts=DEPTS, h=HASH, now=NOW, store=STORE_FRESH):
    return ci.decide(st, man, siz, audit, g, cfg, now, current_hash=h, identify_latest=identify, departments=depts,
                     store_latest=store)


class Decide(unittest.TestCase):
    # 1. crawling
    def test_crawling_sizes_first_when_sizing_is_missing(self):
        self.assertEqual(dec(state("crawling")), "size")

    def test_crawling_with_fresh_sizing_crawls(self):
        self.assertEqual(dec(state("crawling"), siz=sizing(1)), "crawl")

    def test_crawling_with_stale_sizing_sizes_again(self):
        self.assertEqual(dec(state("crawling"), siz=sizing(31)), "size")
        self.assertEqual(dec(state("crawling"), siz=sizing(29)), "crawl")

    def test_sizing_missing_a_department_is_redone(self):
        self.assertEqual(dec(state("crawling"), siz=sizing(1, depts=["1"])), "size")
        self.assertEqual(dec(state("crawling"), siz=sizing(1, depts=["1"]), depts=None), "crawl")   # no list: no check

    def test_sizing_with_an_error_is_retried_after_a_day(self):
        self.assertEqual(dec(state("crawling"), siz=sizing(0.5, error_on=["2"])), "crawl")
        self.assertEqual(dec(state("crawling"), siz=sizing(1.5, error_on=["2"])), "size")

    def test_sizing_with_unparseable_or_missing_stamp_is_redone(self):
        self.assertEqual(dec(state("crawling"), siz=sizing(checked="yesterday")), "size")
        s = sizing(1); del s["1"]["checked"]
        self.assertEqual(dec(state("crawling"), siz=s), "size")
        self.assertEqual(dec(state("crawling"), siz={}), "size")
        self.assertEqual(dec(state("crawling"), siz=["not", "a", "dict"]), "size")

    def test_sizing_nested_under_departments_is_accepted(self):
        self.assertEqual(dec(state("crawling"), siz={"departments": sizing(1)}), "crawl")

    # 2. crawled
    def test_crawled_builds(self):
        self.assertEqual(dec(state("crawled"), man=manifest(100)), "build")

    # 3. candidate held / unfinished
    def test_candidate_without_gates_file_is_rechecked(self):
        for st in ("built", "needs_review", "awaiting_approval"):
            self.assertEqual(dec(state(st)), "recheck", st)

    def test_candidate_rechecked_when_config_hash_changed_or_missing(self):
        self.assertEqual(dec(state("needs_review"), g=gates("hold", "old-hash")), "recheck")
        self.assertEqual(dec(state("needs_review"), g=gates("hold", None)), "recheck")
        self.assertEqual(dec(state("needs_review"), g=gates("hold", "")), "recheck")

    def test_hold_with_unchanged_config_stands(self):
        for st in ("built", "needs_review"):
            for gs in ("hold", "needs_review", "awaiting_approval"):
                self.assertEqual(dec(state(st), g=gates(gs)), "none", (st, gs))

    def test_a_hold_stops_nothing_else(self):
        # 2026-12-22: a held candidate used to answer "none" here, and one held department froze every other
        # department, the weekly audit and the store prices for two months (issues #51, #60)
        fresh = dict(audit={"checked": iso(1)}, identify={"refreshed": iso(1)})
        held = state("needs_review", run_id="run-2")
        man = manifest(100, version="run-0")
        self.assertEqual(dec(held, man=man, g=gates("hold")), "audit")
        self.assertEqual(dec(held, man=man, g=gates("hold"), audit=fresh["audit"]), "identify")
        self.assertEqual(dec(held, man=man, g=gates("hold"), **fresh, store={"store_id": "2266", "due": 5}), "store")
        self.assertEqual(dec(held, man=man, g=gates("hold"), **fresh), "none")

    def test_a_held_candidate_is_replaced_by_a_fresh_crawl_once_the_hold_is_a_week_old(self):
        fresh = dict(audit={"checked": iso(1)}, identify={"refreshed": iso(1)})
        man = manifest(100, version="run-0")
        g = gates("hold")
        for days, want in ((0, "none"), (6.9, "none"), (7.1, "start-full"), (60, "start-full")):
            g["checked"] = iso(days)
            self.assertEqual(dec(state("needs_review", run_id="run-2"), man=man, g=g, **fresh), want, days)
        # the newer of the two stamps counts, the window is schedule.hold_recrawl_days, and a hold nobody can date
        # (no stamp in gates.json, none in the state) never keeps a crawl from starting
        g["finalized"] = iso(1)
        self.assertEqual(dec(state("needs_review", run_id="run-2"), man=man, g=g, **fresh), "none")
        self.assertEqual(dec(state("needs_review", run_id="run-2"), man=man, g=g, cfg={**CFG, "hold_recrawl_days": 0.5}, **fresh), "start-full")
        del g["finalized"]; del g["checked"]
        self.assertEqual(dec(state("needs_review", run_id="run-2"), man=man, g=g, **fresh), "none", "dated by the state's last write")
        self.assertEqual(dec(state("needs_review", run_id="run-2", updated="junk"), man=man, g=g, **fresh), "start-full")
        # nothing published yet: the first candidate keeps its window too, then a fresh crawl replaces it
        g = gates("hold")
        self.assertEqual(dec(state("needs_review"), g=g), "none")
        g["checked"] = iso(8)
        self.assertEqual(dec(state("needs_review"), g=g), "start-full")

    def test_a_held_department_does_not_stop_the_others_refreshing(self):
        scope = [{"name": "Food", "consumable": True}, {"name": "Home", "consumable": False}, {"name": "Office", "consumable": False}]
        fresh = dict(identify_latest={"refreshed": iso(1)}, store_latest=STORE_FRESH)
        d = lambda st, man, g, now=NOW, audit_latest={"checked": iso(1)}: ci.decide(
            st, man, None, audit_latest, g, CFG, now, current_hash=HASH, scope=scope, **fresh)
        dates = lambda **days: {n: {"crawled": iso(a)} for n, a in days.items()}
        held = state("needs_review", run_id="run-2", departments=[{"id": "1", "name": "Office", "status": "done"}])
        g = gates("hold"); g["checked"] = iso(2)
        # Office is held (2 days); Food came due meanwhile: it is refreshed, Office is not crawled again yet
        man = {**manifest(40, version="run-0"), "departments": dates(Food=40, Home=10, Office=45)}
        self.assertEqual(ci.held_departments(held, man, g, CFG, NOW), {"Office": 2.0})
        self.assertEqual(ci.due_departments(man, None, CFG, scope, NOW, held={"Office": 2.0}), (["Food"], False))
        self.assertEqual(d(held, man, g), "start-refresh")
        # every other department due: still a refresh of those, never a "full" that would re-crawl the held one
        man_all = {**man, "departments": dates(Food=40, Home=40, Office=45)}
        self.assertEqual(d(held, man_all, g), "start-refresh")
        # nothing else due: the audit and the rest go on, and the run idles only when nothing is due
        man_none = {**man, "departments": dates(Food=0, Home=10, Office=45)}
        self.assertEqual(d(held, man_none, g), "none")
        self.assertEqual(d(held, man_none, g, audit_latest=None), "audit")
        # a week into the hold the department is crawled afresh, like any other that is due
        self.assertEqual(d(held, man_none, g, now=NOW + timedelta(days=6)), "start-refresh")
        self.assertEqual(ci.held_departments(held, man_none, g, CFG, NOW + timedelta(days=6)), {})
        self.assertEqual(ci.due_now({"state": held, "manifest": man_none, "gates": g, "cfg": CFG, "scope": scope, "cadence": None},
                                    NOW + timedelta(days=6)), (["Office"], False))

    def test_departments_a_publish_set_aside_or_a_crawl_left_behind_keep_their_window(self):
        scope = [{"name": "Food", "consumable": True}, {"name": "Office", "consumable": False}]
        fresh = dict(identify_latest={"refreshed": iso(1)}, store_latest=STORE_FRESH)
        d = lambda st, man, now=NOW: ci.decide(st, man, None, {"checked": iso(1)}, None, CFG, now, current_hash=HASH, scope=scope, **fresh)
        # manifest.held: Office was set aside by the publish of run-1 three days ago and keeps its older rows
        man = {**manifest(1), "departments": {"Food": {"crawled": iso(1)}, "Office": {"crawled": iso(45)}},
               "held": {"Office": {"since": iso(3), "run_id": "run-1", "gate": "live_match"}}}
        self.assertEqual(d(state("published"), man), "none")
        self.assertEqual(d(state("published"), man, NOW + timedelta(days=5)), "start-refresh")
        self.assertEqual(d(state("published"), {**man, "held": {"Office": {"since": "junk"}}}), "start-refresh", "unreadable date: crawl")
        self.assertEqual(d(state("published"), {**man, "held": ["junk"]}), "start-refresh")
        # state.held_over: the crawl of Food replaced a held candidate of Office; after it publishes Office still waits
        man = {**manifest(0), "departments": {"Food": {"crawled": iso(0)}, "Office": {"crawled": iso(45)}}}
        st = state("published", held_over={"Office": {"since": iso(4), "run_id": "run-0", "gate": "live_match"}})
        self.assertEqual(d(st, man), "none")
        self.assertEqual(d(st, man, NOW + timedelta(days=4)), "start-refresh")

    def test_held_over_names_what_a_new_crawl_must_remember(self):
        g = gates("hold"); g["checked"] = iso(2); g["gates"] = {"live_match": {"pass": False}, "sentinels": {"pass": True}}
        held = state("needs_review", run_id="run-2", departments=[{"id": "1", "name": "Office", "status": "done"}],
                     held_over={"Toys": {"since": iso(5), "run_id": "run-1"}, "Old": {"since": iso(9)}})
        self.assertEqual(ci.held_over(held, manifest(40, version="run-0"), g, CFG, NOW),
                         {"Office": {"since": iso(2), "run_id": "run-2", "gate": "live_match", "rules": RULES}, "Toys": {"since": iso(5), "run_id": "run-1"}})
        g["checked"] = iso(8)                                     # the hold has outlived its window: nothing to carry
        self.assertEqual(ci.held_over({**held, "held_over": {}}, manifest(40, version="run-0"), g, CFG, NOW), {})
        self.assertEqual(ci.held_over(state("published"), manifest(1), None, CFG, NOW), {})
        self.assertEqual(ci.held_over(None, None, None, None, NOW), {})

    def test_a_hold_judged_by_rules_that_changed_since_is_built_or_crawled_again_at_once(self):
        scope = [{"name": "Food", "consumable": True}, {"name": "Office", "consumable": False}]
        fresh = dict(identify_latest={"refreshed": iso(1)}, store_latest=STORE_FRESH)
        d = lambda st, man, g, rules: ci.decide(st, man, None, {"checked": iso(1)}, g, CFG, NOW, current_hash=HASH, scope=scope,
                                                rules=rules, **fresh)
        man = {**manifest(40, version="run-0"), "departments": {"Food": {"crawled": iso(1)}, "Office": {"crawled": iso(45)}}}
        held = state("needs_review", run_id="run-2", departments=[{"id": "1", "name": "Office", "status": "done"}])
        g = {**gates("hold"), "checked": iso(2), "rules": "aaaa", "rules_checked": "aaaa", "gates": {"category_counts": {"pass": False}}}
        # the rules are the ones that held it: the window stands (and a caller that names no rules compares nothing)
        self.assertEqual(d(held, man, g, "aaaa"), "none"); self.assertEqual(d(held, man, g, None), "none")
        self.assertEqual(ci.held_departments(held, man, g, CFG, NOW, "aaaa"), {"Office": 2.0})
        # the rules were fixed: the same crawl is built again from its raw pages, without crawling again
        self.assertEqual(d(held, man, g, "bbbb"), "recheck")
        # ... once: a candidate that could not be rebuilt (its pages are gone) keeps its old rules, and then its
        # departments are crawled afresh instead of waiting out the week
        stuck = {**g, "rules_checked": "bbbb"}
        self.assertEqual(d(held, man, stuck, "bbbb"), "start-refresh")
        self.assertEqual(ci.held_departments(held, man, stuck, CFG, NOW, "bbbb"), {})
        # rebuilt and held again by today's rules: a new window
        self.assertEqual(d(held, man, {**g, "rules": "bbbb", "rules_checked": "bbbb"}, "bbbb"), "none")
        # a candidate that waits for its review is not built again for a rule change
        self.assertEqual(d(held, man, {**g, "status": "needs_review"}, "bbbb"), "start-refresh")
        # the departments a crawl left behind (state.held_over) and the ones a publish set aside (manifest.held)
        pub = state("published", held_over={"Office": {"since": iso(4), "run_id": "run-0", "gate": "category_counts", "rules": "aaaa"}})
        man0 = {**manifest(0), "departments": {"Food": {"crawled": iso(0)}, "Office": {"crawled": iso(45)}}}
        self.assertEqual(d(pub, man0, None, "aaaa"), "none"); self.assertEqual(d(pub, man0, None, "bbbb"), "start-refresh")
        aside = {**man0, "held": {"Office": {"since": iso(3), "run_id": "run-1", "gate": "size_parse", "rules": "aaaa"}}}
        self.assertEqual(d(state("published"), aside, None, "aaaa"), "none"); self.assertEqual(d(state("published"), aside, None, "bbbb"), "start-refresh")
        # a crawl costs Walmart calls: only a hold the build decides is released by a change of rules. One Walmart caused
        # (the crawl cut short, prices that moved since the crawl), a review, or a gate nobody names keeps its week
        for gate in ("departments_complete", "live_match", "sample_review", "category_counts, departments_complete", "", None, "a_new_gate"):
            for src in ("held_over", "held"):
                entry = {"Office": {"since": iso(3), "run_id": "run-1", "gate": gate, "rules": "aaaa"}}
                st, mn = (state("published", held_over=entry), man0) if src == "held_over" else (state("published"), {**man0, "held": entry})
                self.assertEqual(d(st, mn, None, "bbbb"), "none", (gate, src))
                legacy = {"Office": {k: v for k, v in entry["Office"].items() if k != "rules"}}
                st, mn = (state("published", held_over=legacy), man0) if src == "held_over" else (state("published"), {**man0, "held": legacy})
                self.assertEqual(d(st, mn, None, "bbbb"), "none", (gate, src, "no rules recorded"))
        cut = {**g, "gates": {"departments_complete": {"pass": False}}}
        self.assertEqual(d(held, man, cut, "bbbb"), "none", "a crawl Walmart cut short is not built again for a rule change")
        self.assertEqual(ci.held_departments(held, man, cut, CFG, NOW, "bbbb"), {"Office": 2.0})
        both = {**g, "gates": {"departments_complete": {"pass": False}, "item_count": {"pass": False}}}
        self.assertEqual(d(held, man, both, "bbbb"), "recheck", "built again once (no crawl) ...")
        self.assertEqual(d(held, man, {**both, "rules_checked": "bbbb"}, "bbbb"), "none", "... but its departments keep their week")
        # a hold recorded before holds kept their rules (the Food hold of 2026-12-23) is not waited out either
        old = state("published", held_over={"Office": {"since": iso(1), "run_id": "run-0", "gate": "category_counts"}})
        self.assertEqual(d(old, man0, None, "bbbb"), "start-refresh"); self.assertEqual(d(old, man0, None, None), "none")
        self.assertEqual(ci.due_now({"state": old, "manifest": man0, "gates": None, "cfg": CFG, "scope": scope, "cadence": None, "rules": "bbbb"}, NOW),
                         (["Office"], False))

    def test_held_over_remembers_the_rules_and_forgets_a_hold_they_no_longer_fit(self):
        g = {**gates("hold"), "checked": iso(2), "gates": {"category_counts": {"pass": False}}, "rules": "aaaa"}
        held = state("needs_review", run_id="run-2", departments=[{"id": "1", "name": "Office", "status": "done"}],
                     held_over={"Toys": {"since": iso(5), "run_id": "run-1", "gate": "item_count, size_parse", "rules": "aaaa"},
                                "Pets": {"since": iso(3), "run_id": "run-1", "gate": "category_counts"},
                                "Baby": {"since": iso(3), "run_id": "run-1", "gate": "live_match", "rules": "aaaa"}})
        man = manifest(40, version="run-0")
        self.assertEqual(ci.held_over(held, man, g, CFG, NOW, "aaaa"),
                         {"Office": {"since": iso(2), "run_id": "run-2", "gate": "category_counts", "rules": "aaaa"},
                          "Toys": {"since": iso(5), "run_id": "run-1", "gate": "item_count, size_parse", "rules": "aaaa"},
                          "Baby": {"since": iso(3), "run_id": "run-1", "gate": "live_match", "rules": "aaaa"}})
        self.assertEqual(set(ci.held_over(held, man, g, CFG, NOW, "bbbb")), {"Baby"}, "the live check's hold is not a rule's to end")
        self.assertEqual(set(ci.held_over(held, man, g, CFG, NOW)), {"Office", "Toys", "Pets", "Baby"}, "no rules named: every window stands")
        self.assertEqual(ci.failed_gates({"gates": {"b": {"pass": False}, "a": {"pass": False}, "c": {"pass": True}, "d": {"pass": None}}}), ["a", "b"])
        self.assertEqual(ci.failed_gates({"gate": "item_count, size_parse"}), ["item_count", "size_parse"]); self.assertEqual(ci.failed_gates(None), [])
        self.assertTrue(ci.rules_changed(None, "aaaa")); self.assertTrue(ci.rules_changed("aaaa", "bbbb"))
        self.assertFalse(ci.rules_changed("aaaa", "aaaa")); self.assertFalse(ci.rules_changed("aaaa", None)); self.assertFalse(ci.rules_changed(None, None))
        self.assertEqual(ci.build_rules(), ci.process.build_hash())
        self.assertEqual(ci.inputs()["rules"], ci.process.build_hash())

    def test_transient_hold_is_rechecked_after_six_hours(self):
        g = gates("hold"); g["transient"] = True
        g["checked"] = (NOW - timedelta(hours=1)).isoformat(timespec="seconds")
        self.assertEqual(dec(state("needs_review"), g=g), "none")                 # too soon
        g["checked"] = (NOW - timedelta(hours=7)).isoformat(timespec="seconds")
        self.assertEqual(dec(state("needs_review"), g=g), "recheck")
        g["finalized"] = (NOW - timedelta(hours=2)).isoformat(timespec="seconds")   # finalize stamp is the newer one
        self.assertEqual(dec(state("needs_review"), g=g), "none")
        del g["finalized"]; del g["checked"]
        self.assertEqual(dec(state("needs_review"), g=g), "recheck")              # no stamp: retry
        g["transient"] = "yes"                                                    # only a real true counts
        self.assertEqual(dec(state("needs_review"), g=g), "none")
        g2 = gates("hold"); g2["transient"] = False; g2["checked"] = iso(5)
        self.assertEqual(dec(state("needs_review"), g=g2), "none")

    def test_no_crawl_starts_over_a_candidate_that_waits_for_its_live_check(self):
        # a run that ended early leaves departments due at once. Starting their crawl would replace the run and its raw
        # pages while the candidate only waits for Walmart to answer the live check again (found in review, 2026-12-24)
        scope = [{"name": "Food", "consumable": True}, {"name": "Baby", "consumable": True}]
        man = {**manifest(40), "full_published": iso(70), "departments": {"Food": {"crawled": iso(70)}, "Baby": {"crawled": iso(64)}}}
        st = state("needs_review", run_id="run-2", departments=[{"name": "Food", "status": "done"}], deferred=["Baby"])
        d = lambda g: ci.decide(st, man, None, {"checked": iso(1)}, g, CFG, NOW, current_hash=HASH, scope=scope,
                                identify_latest={"refreshed": iso(1)}, store_latest=STORE_FRESH, rules=RULES)
        g = gates("hold"); g["transient"] = True; g["checked"] = (NOW - timedelta(hours=1)).isoformat(timespec="seconds")
        g["gates"] = {"live_match": {"pass": False, "detail": "live check unavailable after 12/50 rows: HTTP 503"}}
        self.assertEqual(d(g), "none", "it waits for the check")
        g["checked"] = (NOW - timedelta(hours=7)).isoformat(timespec="seconds")
        self.assertEqual(d(g), "recheck")
        g["checked"] = iso(8)                                                    # past the hold's window nothing waits any more
        self.assertIn(d(g), ("recheck", "start-refresh"))
        g2 = gates("hold"); g2["transient"] = False; g2["checked"] = (NOW - timedelta(hours=1)).isoformat(timespec="seconds")
        g2["gates"] = {"live_match": {"pass": False, "detail": "92.0% of 500 sampled prices within 5%"}}
        self.assertEqual(d(g2), "start-refresh", "a hold the gates decided stops nothing else (2026-12-22)")
        g2["transient"] = True                                                   # a review that could not run: nothing waits for it
        self.assertEqual(d(g2), "start-refresh")

    def test_a_run_that_ended_early_is_not_a_full_publish(self):
        from crawler import qa
        every = {"Food", "Baby", "Toys"}
        self.assertTrue(qa.covers_every_department("20261222-014336-full", {}, {"plan": "full"}, every, ["Food", "Baby", "Toys"]))
        self.assertTrue(qa.covers_every_department("20261222-014336-full", {}, {}, set(), ["Food"]), "a full run, scope unreadable")
        self.assertFalse(qa.covers_every_department("20261222-014336-full", {}, {"plan": "refresh", "deferred": ["Toys"]}, every, ["Food", "Baby"]),
                         "it never crawled Toys: Toys keeps its old date and stays due")
        self.assertFalse(qa.covers_every_department("20261222-014336-full", {"Baby": {}}, {}, every, ["Food", "Toys"]))
        self.assertTrue(qa.covers_every_department("20261223-085243-refresh", {}, {}, every, ["Toys", "Baby", "Food"]))
        self.assertFalse(qa.covers_every_department("20261223-085243-refresh", {}, None, every, ["Food"]))

    def test_unfinished_review_or_publish_is_rechecked(self):
        self.assertEqual(dec(state("built"), g=gates("review")), "recheck")
        self.assertEqual(dec(state("built"), g=gates("ready")), "recheck")
        self.assertEqual(dec(state("built"), g=["garbage"]), "recheck")

    def test_candidate_already_published_for_this_run_falls_through(self):
        # manifest.version == run_id: the hold is history; the fresh manifest means audit is next
        self.assertEqual(dec(state("built", run_id="run-1"), man=manifest(1, version="run-1"), g=gates("hold")), "audit")
        # an unpublished held candidate (run-2) beside a published list: the hold stands and the audit goes on
        self.assertEqual(dec(state("built", run_id="run-2"), man=manifest(1, version="run-1"), g=gates("hold")), "audit")

    def test_current_hash_computed_from_repo_files_when_not_given(self):
        g = gates("hold", ci.config_hash())
        self.assertEqual(ci.decide(state("needs_review"), None, None, None, g, CFG, NOW), "none")
        g["config_hash"] = "x"
        self.assertEqual(ci.decide(state("needs_review"), None, None, None, g, CFG, NOW), "recheck")

    # 4. no crawl in progress
    def test_no_state_and_no_manifest_starts_full(self):
        self.assertEqual(dec(), "start-full")
        self.assertEqual(dec(st=["weird"]), "start-full")
        self.assertEqual(dec(man="not a dict"), "start-full")

    def test_old_manifest_starts_full_and_medium_age_starts_core(self):
        self.assertEqual(dec(state("published"), man=manifest(31)), "start-full")
        self.assertEqual(dec(state("published"), man=manifest(8)), "start-core")
        self.assertEqual(dec(state("published"), man=manifest(7)), "audit")        # not strictly older than 7 days
        self.assertEqual(dec(state("published"), man=manifest(30)), "start-core")

    def test_monthly_full_follows_the_last_full_publish_not_the_last_core(self):
        # weekly core publishes keep `published` young; the full crawl keys off full_published
        core = {**manifest(3), "full_published": iso(31)}
        self.assertEqual(dec(state("published"), man=core), "start-full")
        core["full_published"] = iso(20)
        self.assertEqual(dec(state("published"), man=core, audit={"checked": iso(1)}, identify={"refreshed": iso(1)}), "none")
        core["full_published"] = "garbage"
        self.assertEqual(dec(state("published"), man=core), "start-full")
        # a manifest from before full_published existed falls back to `published`
        self.assertEqual(dec(state("published"), man=manifest(3), audit={"checked": iso(1)}, identify={"refreshed": iso(1)}), "none")

    def test_monthly_full_is_reached_over_a_simulated_season(self):
        # 120 days, each started crawl publishes the same day: full crawls must recur about monthly
        man, fulls, day = None, [], 0
        for day in range(120):
            now = NOW + timedelta(days=day)
            work = ci.decide(state("published"), man, None, {"checked": now.isoformat()}, None, CFG, now,
                             current_hash=HASH, identify_latest={"refreshed": now.isoformat()})
            if work in ("start-full", "start-core"):
                prev = man or {}
                full = work == "start-full"
                man = {"version": f"d{day}", "published": now.isoformat(), "items": 1,
                       "full_published": now.isoformat() if full else (prev.get("full_published") or prev.get("published"))}
                if full:
                    fulls.append(day)
        self.assertGreaterEqual(len(fulls), 4, fulls)
        self.assertTrue(all(b - a <= 32 for a, b in zip(fulls, fulls[1:])), fulls)

    def test_per_department_cadence_decides_what_to_refresh(self):
        scope = [{"name": "Food", "consumable": True}, {"name": "Home", "consumable": False}]
        man = {**manifest(2), "full_published": iso(10),
               "departments": {"Food": {"crawled": iso(8)}, "Home": {"crawled": iso(10)}}}
        fresh = dict(audit={"checked": iso(1)}, identify={"refreshed": iso(1)})
        # no plan yet: the legacy floors (consumable 7 days, the rest 30)
        self.assertEqual(ci.decide(state("published"), man, None, fresh["audit"], None, CFG, NOW, current_hash=HASH,
                                   identify_latest=fresh["identify"], scope=scope), "start-refresh")
        self.assertEqual(ci.due_departments(man, None, CFG, scope, NOW), (["Food"], False))
        # a plan: Home every 9 days, Food every 12
        plan = {"departments": {"Food": {"interval_days": 12}, "Home": {"interval_days": 9}}}
        self.assertEqual(ci.due_departments(man, plan, CFG, scope, NOW), (["Home"], False))
        self.assertEqual(ci.decide(state("published"), man, None, fresh["audit"], None, CFG, NOW, current_hash=HASH,
                                   identify_latest=fresh["identify"], scope=scope, cadence=plan), "start-refresh")
        plan = {"departments": {"Food": {"interval_days": 12}, "Home": {"interval_days": 30}}}
        self.assertEqual(ci.decide(state("published"), man, None, fresh["audit"], None, CFG, NOW, current_hash=HASH,
                                   identify_latest=fresh["identify"], scope=scope, cadence=plan, store_latest=STORE_FRESH), "none")
        # everything due = a full crawl; a manifest without per-department dates falls back to the publish dates
        plan = {"departments": {"Food": {"interval_days": 5}, "Home": {"interval_days": 5}}}
        self.assertEqual(ci.due_departments(man, plan, CFG, scope, NOW), (["Food", "Home"], True))
        self.assertEqual(ci.decide(state("published"), man, None, None, None, CFG, NOW, current_hash=HASH, scope=scope, cadence=plan), "start-full")
        legacy = {**manifest(8), "full_published": iso(31)}
        self.assertEqual(ci.due_departments(legacy, None, CFG, scope, NOW), (["Food", "Home"], True))
        self.assertEqual(ci.due_departments(manifest(8), None, CFG, scope, NOW), (["Food"], False))
        self.assertEqual(ci.decide(None, None, None, None, None, CFG, NOW, current_hash=HASH, scope=scope), "start-full")
        # a rollback pauses new crawls for one core period
        rolled = {**man, "rolled_back_at": iso(1)}
        self.assertEqual(ci.decide(state("published"), rolled, None, fresh["audit"], None, CFG, NOW, current_hash=HASH,
                                   identify_latest=fresh["identify"], scope=scope, store_latest=STORE_FRESH), "none")

    def test_the_owners_fixed_interval_reaches_the_decision(self):
        # audit W2-001, 2026-10-21: schedule() dropped `refresh`, so refresh.fixed_days (30) never applied and the measured
        # plan (5 to 11 days) re-crawled departments every few days
        from crawler import cadence as cad
        raw = json.loads((REPO / "data" / "schedule.json").read_text())
        cfg = ci.schedule()
        self.assertEqual(cad.config(cfg)["fixed_days"], raw["refresh"]["fixed_days"])
        self.assertEqual(cad.interval_for("Food", {"departments": {"Food": {"interval_days": 6}}}, True, cfg), float(raw["refresh"]["fixed_days"]))
        scope = [{"name": "Food", "consumable": True}, {"name": "Home", "consumable": False}]
        plan = {"departments": {"Food": {"interval_days": 6}, "Home": {"interval_days": 6}}}
        man = {**manifest(7), "full_published": iso(7), "departments": {"Food": {"crawled": iso(7)}, "Home": {"crawled": iso(7)}}}
        work = ci.decide(state("published"), man, None, {"checked": iso(1)}, None, cfg, NOW, current_hash=HASH,
                         identify_latest={"refreshed": iso(1)}, scope=scope, cadence=plan, store_latest=STORE_FRESH,
                         lookup_latest=LOOKUP_FRESH)
        self.assertEqual(work, "none", "a week after a crawl nothing is due under the monthly interval")
        self.assertEqual(ci.due_departments(man, plan, cfg, scope, NOW + timedelta(days=24)), (["Food", "Home"], True))
        with tempfile.TemporaryDirectory() as d:                     # a schedule file that is not an object: the defaults
            p = Path(d) / "schedule.json"; p.write_text("[1, 2]")
            with mock.patch.object(ci, "SCHEDULE", p):
                self.assertEqual(ci.schedule(), ci.SCHEDULE_DEFAULTS)

    def test_the_decision_documents_every_kind_it_returns(self):
        # audit F-WU05-003, 2026-10-21: the docstring left out start-refresh and store
        listed = ci.decide.__doc__.split("Returns one of:")[1].split(" 1. ")[0]
        for kind in ci.KINDS:
            self.assertIn(kind, listed, kind)

    def test_a_department_without_a_date_is_as_old_as_the_last_full_publish(self):
        # audit W2-001, 2026-10-21: an undated consumable department was dated by the last publish of any kind, which every
        # refresh moves on, so Food (last crawled before per-department dates existed) never came due
        scope = [{"name": "Food", "consumable": True}, {"name": "Baby", "consumable": True}]
        fixed = {**CFG, "refresh": {"fixed_days": 30}}
        man = {**manifest(0), "full_published": iso(31), "departments": {"Baby": {"crawled": iso(1)}}}
        self.assertEqual(ci.due_departments(man, None, fixed, scope, NOW), (["Food"], False))
        man["full_published"] = iso(20)
        self.assertEqual(ci.due_departments(man, None, fixed, scope, NOW), ([], False))

    def test_volunteer_hours_cap_the_pipeline_pace(self):
        cfg = {"volunteer_hours": {"tz": "America/New_York", "days": [1, 2, 3, 4, 5], "from": "08:00", "to": "17:00", "per_min": 3}}
        wed_noon_ny = datetime(2026, 10, 14, 16, 0, tzinfo=timezone.utc)      # 12:00 in New York (EDT)
        self.assertEqual(ci.volunteer_cap(cfg, wed_noon_ny), 3)
        self.assertIsNone(ci.volunteer_cap(cfg, datetime(2026, 10, 14, 23, 30, tzinfo=timezone.utc)), "19:30 New York")
        self.assertIsNone(ci.volunteer_cap(cfg, datetime(2026, 10, 17, 16, 0, tzinfo=timezone.utc)), "Saturday")
        self.assertIsNone(ci.volunteer_cap({}, wed_noon_ny)); self.assertIsNone(ci.volunteer_cap({"volunteer_hours": {"from": "x"}}, wed_noon_ny))
        self.assertEqual(ci.volunteer_cap({"volunteer_hours": {"tz": "UTC", "days": [3], "from": "15:30", "to": "16:30", "per_min": 2}}, wed_noon_ny), 2)

    def test_failed_audit_is_retried_after_hours_not_every_run(self):
        fresh = dict(st=state("published"), man=manifest(1), identify={"refreshed": iso(1)})
        self.assertEqual(dec(**fresh, audit={"status": "error", "checked": iso(0.1)}), "none")
        self.assertEqual(dec(**fresh, audit={"status": "error", "checked": iso(0.3)}), "audit")   # > 6 h
        self.assertEqual(dec(**fresh, audit={"status": "skipped", "checked": iso(0.3)}), "none")  # a full period

    def test_unreadable_manifest_date_biases_towards_a_full_crawl(self):
        self.assertEqual(dec(state("published"), man=manifest(published="soon")), "start-full")
        self.assertEqual(dec(state("published"), man={"version": "x"}), "start-full")

    def test_unknown_state_status_is_treated_as_no_crawl(self):
        self.assertEqual(dec(state("whatever"), man=manifest(31)), "start-full")
        self.assertEqual(dec({"status": None}, man=manifest(1), audit={"checked": iso(1)}, identify={"refreshed": iso(1)}), "none")

    # 5./6./7. audit, identify, none
    def test_audit_when_missing_or_stale(self):
        fresh = dict(st=state("published"), man=manifest(1))
        self.assertEqual(dec(**fresh), "audit")
        self.assertEqual(dec(**fresh, audit={"checked": iso(8)}), "audit")
        self.assertEqual(dec(**fresh, audit={"date": "not a date"}), "audit")
        self.assertEqual(dec(**fresh, audit={"match_rate": 0.99}), "audit")
        self.assertEqual(dec(**fresh, audit={"checked": iso(6)}), "identify")
        self.assertEqual(dec(**fresh, audit={"date": iso(6)}), "identify")        # alternate stamp key
        self.assertEqual(dec(**fresh, audit={"checked": iso(6) .replace("+00:00", "Z")}), "identify")

    def test_identify_when_missing_or_stale_then_none(self):
        fresh = dict(st=state("published"), man=manifest(1), audit={"checked": iso(1)})
        self.assertEqual(dec(**fresh), "identify")
        self.assertEqual(dec(**fresh, identify={"refreshed": iso(31)}), "identify")
        self.assertEqual(dec(**fresh, identify={"refreshed": iso(29)}), "none")
        self.assertEqual(dec(**fresh, identify={"refreshed": "nope"}), "identify")

    def test_schedule_defaults_apply_when_cfg_missing_or_partial(self):
        self.assertEqual(dec(state("published"), man=manifest(8), cfg=None), "audit", "the default cadence is 30 days (2026-10-19)")
        self.assertEqual(dec(state("published"), man=manifest(31), cfg=None), "start-full", "a month after a full publish everything is due")
        self.assertEqual(dec(state("published"), man=manifest(8), cfg={"core_every_days": 10}), "audit")
        self.assertEqual(dec(state("published"), man=manifest(11), cfg={"core_every_days": 10}), "start-core")

    def test_naive_now_is_treated_as_utc(self):
        self.assertEqual(dec(state("published"), man=manifest(8), now=NOW.replace(tzinfo=None)), "start-core")

    def test_the_live_mid_crawl_state_sizes_first_then_crawls(self):
        live = live_state()
        depts = [d["id"] for d in live["departments"]]
        self.assertEqual(live["status"], "crawling"); self.assertEqual(live.get("throttled_runs", 0), 0)
        self.assertEqual(ci.decide(live, None, None, None, None, CFG, NOW), "size")                 # no sizing.json
        self.assertEqual(ci.decide(live, None, None, None, None, None, NOW), "size")                # not even a schedule
        self.assertEqual(dec(live, siz=sizing(1, depts=depts), depts=depts), "crawl")              # with it
        self.assertEqual(dec(live, siz=sizing(1, depts=depts), depts=None), "crawl")
        self.assertEqual(dec(live, siz=sizing(1, depts=depts[1:]), depts=depts), "size")           # Food not sized

    def test_results_are_always_known_kinds(self):
        cases = [dict(), dict(st=state("crawling")), dict(st=state("crawling"), siz=sizing()), dict(st=state("crawled")),
                 dict(st=state("built")), dict(st=state("needs_review"), g=gates()), dict(st=state("published"), man=manifest(8)),
                 dict(st=state("published"), man=manifest(1)), dict(st=state("published"), man=manifest(1), audit={"checked": iso(1)}),
                 dict(st=state("published"), man=manifest(1), audit={"checked": iso(1)}, identify={"refreshed": iso(1)})]
        for c in cases:
            self.assertIn(dec(**c), ci.KINDS)


class Helpers(unittest.TestCase):
    def test_age_days(self):
        self.assertAlmostEqual(ci.age_days(iso(2), NOW), 2.0)
        self.assertAlmostEqual(ci.age_days("2026-10-05T12:00:00Z", NOW), 2.0)
        self.assertAlmostEqual(ci.age_days("2026-10-05T12:00:00", NOW), 2.0)    # naive stamp = UTC
        for bad in (None, "", "   ", "tomorrow", 5, {}):
            self.assertIsNone(ci.age_days(bad, NOW), bad)

    def test_schedule_file_handling(self):
        with tempfile.TemporaryDirectory() as d:
            p = Path(d) / "schedule.json"
            with mock.patch.object(ci, "SCHEDULE", p):
                self.assertEqual(ci.schedule(), ci.SCHEDULE_DEFAULTS)                     # missing
                p.write_text("{not json")
                self.assertEqual(ci.schedule(), ci.SCHEDULE_DEFAULTS)                     # unreadable
                p.write_text(json.dumps({"core_every_days": 3, "stale_days": -1, "budget_min": "x", "extra": 1}))
                cfg = ci.schedule()
                self.assertEqual(cfg["core_every_days"], 3)
                self.assertEqual(cfg["stale_days"], 45); self.assertEqual(cfg["budget_min"], 300)
                self.assertNotIn("extra", cfg)
        real = ci.schedule()   # the repo file carries the documented defaults
        self.assertEqual({k: real[k] for k in ci.SCHEDULE_DEFAULTS}, ci.SCHEDULE_DEFAULTS)

    def test_config_hash_tracks_the_three_config_files(self):
        with tempfile.TemporaryDirectory() as d:
            files = tuple(Path(d) / n for n in ("gates.json", "sentinels.json", "categories.json"))
            h0 = ci._local_hash(files)                      # all missing is still a hash
            files[1].write_text("{}"); h1 = ci._local_hash(files)
            files[0].write_text("{}"); h2 = ci._local_hash(files)
            files[0].write_text('{"a": 1}'); h3 = ci._local_hash(files)
            self.assertEqual(len({h0, h1, h2, h3}), 4)
            self.assertEqual(h3, ci._local_hash(files))     # deterministic
            # the formula qa.config_hash() uses: bytes of each file (missing = empty) followed by NUL, in order
            ref = hashlib.sha256(b'{"a": 1}\0{}\0\0').hexdigest()
            self.assertEqual(h3, ref)
        self.assertEqual(ci.config_hash(), ci.config_hash())
        self.assertEqual(ci._local_hash(), ci._local_hash(ci.CONFIG_FILES))

    def test_config_hash_prefers_qa_when_it_has_one(self):
        with mock.patch.object(ci.qa, "config_hash", lambda: "qa-hash", create=True):
            self.assertEqual(ci.config_hash(), "qa-hash")
        def boom():
            raise OSError("disk")
        with mock.patch.object(ci.qa, "config_hash", boom, create=True):
            self.assertEqual(ci.config_hash(), ci._local_hash())      # falls back, never raises
        if hasattr(ci.qa, "config_hash"):                              # with the gates stream merged: one truth
            self.assertEqual(ci.config_hash(), ci.qa.config_hash())
            self.assertEqual(ci._local_hash(), ci.qa.config_hash())


class FakeWM:
    def __init__(self):
        self.calls = 0; self.throttle_waited = 0; self.paths = []

    def get(self, path):
        self.calls += 1; self.paths.append(path)
        return {"items": [{"itemId": 1}], "totalPages": 4, "nextPage": None, "nextPageExist": False}


class PlanBase(unittest.TestCase):
    """A temp store, outputs captured from $GITHUB_OUTPUT, modules reloaded so store.ROOT points at it."""

    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp())
        self.env = mock.patch.dict(os.environ, {"SFB_STORE": str(self.tmp / "store"), "SFB_NO_COMMIT": "1", "SFB_NO_GH": "1",
                                                "GITHUB_OUTPUT": str(self.tmp / "out.txt"), "RUNNER_TEMP": str(self.tmp / "rt"),
                                                "GITHUB_STEP_SUMMARY": str(self.tmp / "summary.md"),
                                                "WM_CONSUMER_ID": "cid", "WM_PRIVATE_KEY": "key"})
        self.env.start()
        import crawler.store, crawler.crawl, crawler.process, crawler.qa, crawler.sizing
        for m in (crawler.store, crawler.crawl, crawler.process, crawler.qa, crawler.sizing, ci):
            importlib.reload(m)
        self.store, self.crawl, self.process, self.qa, self.sizing = crawler.store, crawler.crawl, crawler.process, crawler.qa, crawler.sizing
        self.root = self.store.ROOT
        self.wm = FakeWM()
        p = mock.patch.object(ci, "_wm", lambda: self.wm); p.start(); self.addCleanup(p.stop)
        # the fixtures are dated relative to NOW (sizing(1) is "sized yesterday"), so every plan runs at NOW: read from the
        # wall clock, a sizing file written by a test turned 30 days old on 2026-11-06 and five tests began to fail on a
        # date, not on a change (issue #61). A test that needs another time patches ci.utcnow itself.
        p = mock.patch.object(ci, "utcnow", lambda: NOW); p.start(); self.addCleanup(p.stop)
        self.fetched = []                     # the Open Facts download is never made by a test
        p = mock.patch.object(ci.identify, "fetch", lambda: self.fetched.append(True)); p.start(); self.addCleanup(p.stop)
        self.depts = [str(d["id"]) for d in self.store.config()["departments"]]
        self.sized = ci._departments()          # what sizing.json covers: departments and the child nodes of split ones
        self.size_calls = len(self.sized) - sum(1 for d in self.store.config()["departments"] if d.get("split"))
        # the daily barcode lookup ran today, so a test about another job is not handed the lookup once that job is done;
        # the lookup's own tests (class Lookup) take the file away
        self.write("lookup/latest.json", LOOKUP_FRESH)

    def tearDown(self):
        self.env.stop()
        shutil.rmtree(self.tmp)
        sys.modules.pop("crawler.audit", None)
        if hasattr(sys.modules["crawler"], "audit"):
            delattr(sys.modules["crawler"], "audit")

    def write(self, rel, obj):
        self.store.write_json(self.root / rel, obj)

    def read(self, rel):
        return self.store.read_json(self.root / rel)

    def outputs(self):
        res = {}
        p = Path(os.environ["GITHUB_OUTPUT"])
        if p.exists():
            for line in p.read_text().splitlines():
                k, _, v = line.partition("=")
                res[k] = v
            p.unlink()
        return res

    def run_plan(self, *argv):
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            ci.main(list(argv))
        return self.outputs(), buf.getvalue()

    def body(self, outputs):
        return Path(outputs["alert_body_file"]).read_text()

    def held_before(self, *names, kind="holds", run_id="an-earlier-run"):
        """The pipeline's own record (state/health.json) that an earlier crawl ended with these departments held by the
        gates (or cut short): the next time is the second in a row, which is when an issue opens."""
        h = self.store.read_json(self.root / "state" / "health.json") or {}
        h[kind] = {n: {"runs": 1, "run_id": run_id, "first": iso(8), "last": iso(8)} for n in (names or (ci.WHOLE_RUN,))}
        self.write("state/health.json", h)

    def health(self):
        return self.store.read_json(self.root / "state" / "health.json") or {}

    def candidate(self, report="# report\n\nStatus: hold\n"):
        cand = self.root / "build" / "candidate"
        self.store.write_jsonl_gz(cand / "items.jsonl.gz", [{"id": 1}])
        self.write("build/candidate/stats.json", {"run_id": "run-1", "items": 1})
        (cand / "report.md").write_text(report)


class Peek(PlanBase):
    def test_empty_store_means_start_full_and_all_outputs_present(self):
        o, text = self.run_plan("--plan", "peek")
        self.assertEqual(o["work"], "start-full"); self.assertEqual(o["alert"], "none")
        self.assertIn("work=start-full", text)
        self.assertEqual(set(o), set(ci.OUTPUT_KEYS))
        self.assertEqual(o["review"], "none"); self.assertEqual(o["next"], "")
        self.assertEqual(o["resolve"], "walmart-key", "the key is there and Walmart is not refusing it")

    def test_crawling_with_fresh_sizing_peeks_crawl(self):
        self.write("state/run.json", state("crawling"))
        self.write("sizing.json", sizing(1, depts=self.sized))
        self.assertEqual(self.run_plan("--plan", "peek")[0]["work"], "crawl")
        self.write("sizing.json", sizing(1, depts=self.sized[1:]))      # a department missing
        self.assertEqual(self.run_plan("--plan", "peek")[0]["work"], "size")

    def test_stale_prices_alert(self):
        self.write("state/run.json", state("published"))
        self.write("build/published/manifest.json", manifest(50))
        with mock.patch.object(ci, "utcnow", lambda: NOW):
            o, _ = self.run_plan("--plan", "peek")
        self.assertEqual(o["work"], "start-full", "every department shares the fixed 30-day interval, so all are due at once")
        # 2026-12-22: old prices whose refresh is starting by itself are being dealt with, so nobody is told ...
        self.assertEqual(o["alert"], "none")
        # ... until that has taken twice the limit, which means the refresh is not getting there
        self.write("build/published/manifest.json", manifest(95))
        with mock.patch.object(ci, "utcnow", lambda: NOW):
            o, _ = self.run_plan("--plan", "peek")
        self.assertEqual(o["alert"], "stale-prices")
        self.assertIn("95 days", o["alert_title"])
        self.assertIn("run-1", self.body(o)); self.assertIn("45 days", self.body(o)); self.assertIn("twice the limit", self.body(o))
        self.assertTrue(o["alert_body_file"].startswith(os.environ["RUNNER_TEMP"]))

    def test_stale_prices_alert_when_no_new_list_is_on_its_way(self):
        # the crawl that would bring new prices crashed twice in a row and is stepped over: 50-day-old prices are then
        # nobody's work in progress, and the issue says which job is in the way
        self.write("state/run.json", state("published"))
        self.write("build/published/manifest.json", manifest(50))
        self.write("audit/latest.json", {"checked": iso(1)}); self.write("identify/latest.json", {"refreshed": iso(1)})
        self.write("state/health.json", {"crashes": {"start-full": {"count": 2, "first": iso(1), "last": iso(0.1), "error": "boom"}}})
        with mock.patch.object(ci, "utcnow", lambda: NOW):
            o, text = self.run_plan("--plan", "peek")
        self.assertNotEqual(o["work"], "start-full"); self.assertIn("stepped over: start-full", text)
        self.assertEqual(o["alert"], "stale-prices")
        self.assertIn("start-full) keeps failing", self.body(o))
        first = self.body(o)
        with mock.patch.object(ci, "utcnow", lambda: NOW + timedelta(minutes=30)):
            o, _ = self.run_plan("--plan", "peek")
        self.assertEqual(self.body(o), first, "the same words at the next peek: the issue is opened once, not commented every 30 minutes")

    def test_a_refresh_starts_by_itself_long_before_prices_are_stale(self):
        # the design that makes [stale-prices] a last resort: at the 45-day limit every way to "nothing to do" has been
        # open for at least 8 days (30-day interval, 7-day hold window, 7-day rollback pause)
        from crawler import cadence
        scope, cfg = ci._scope(), ci.schedule()
        every = cadence.config(cfg)["fixed_days"]
        self.assertLess(every + cfg["hold_recrawl_days"], cfg["stale_days"])
        self.assertLess(every + cfg["rollback_pause_days"], cfg["stale_days"])
        for man in (manifest(46), {**manifest(46), "rolled_back_at": iso(8)}):
            self.assertIn(ci.decide(state("published"), man, sizing(1), {"checked": iso(1)}, None, ci.schedule(), NOW, scope=scope),
                          ("start-full", "start-refresh"))
        held = ci.decide(state("needs_review"), manifest(46), sizing(1), {"checked": iso(1)}, {**gates("hold"), "checked": iso(8)},
                         ci.schedule(), NOW, scope=scope)
        self.assertIn(held, ("start-full", "start-refresh"), "a hold older than hold_recrawl_days no longer keeps a crawl from starting")

    def test_no_stale_alert_while_a_crawl_runs_or_when_fresh(self):
        self.write("build/published/manifest.json", manifest(20))
        self.write("state/run.json", state("crawling"))
        self.write("sizing.json", sizing(1, depts=self.sized))
        with mock.patch.object(ci, "utcnow", lambda: NOW):
            self.assertEqual(self.run_plan("--plan", "peek")[0]["alert"], "none")
            self.write("state/run.json", state("published"))
            self.write("build/published/manifest.json", manifest(13))
            self.assertEqual(self.run_plan("--plan", "peek")[0]["alert"], "none")

    def test_unreadable_state_asks_for_a_full_run(self):
        (self.root / "state").mkdir(parents=True)
        (self.root / "state" / "run.json").write_text("{broken")
        self.write("build/published/manifest.json", manifest(1))
        o, _ = self.run_plan("--plan", "peek")
        self.assertEqual(o["work"], "inspect")

    def test_unreadable_other_files_bias_towards_work(self):
        self.write("state/run.json", state("needs_review"))
        (self.root / "build" / "candidate").mkdir(parents=True)
        (self.root / "build" / "candidate" / "gates.json").write_text("<html>")
        self.assertEqual(self.run_plan("--plan", "peek")[0]["work"], "recheck")
        self.write("state/run.json", state("crawling"))
        (self.root / "sizing.json").write_text("")
        self.assertEqual(self.run_plan("--plan", "peek")[0]["work"], "size")

    def test_peek_has_no_side_effects(self):
        self.write("state/run.json", state("crawled"))
        before = sorted(str(p.relative_to(self.root)) for p in self.root.rglob("*") if p.is_file())
        self.assertEqual(self.run_plan("--plan", "peek")[0]["work"], "build")
        after = sorted(str(p.relative_to(self.root)) for p in self.root.rglob("*") if p.is_file())
        self.assertEqual(before, after)
        self.assertEqual(self.wm.calls, 0)

    def test_nothing_to_do(self):
        self.write("state/run.json", state("published"))
        self.write("build/published/manifest.json", manifest(1))
        self.write("audit/latest.json", {"checked": iso(1)})
        self.write("identify/latest.json", {"refreshed": iso(1)})
        self.write("store_prices/latest.json", STORE_FRESH)
        self.write("lookup/latest.json", LOOKUP_FRESH)
        with mock.patch.object(ci, "utcnow", lambda: NOW):
            o, _ = self.run_plan("--plan", "peek")
        self.assertEqual(o["work"], "none")
        self.assertIn("Nothing to do", Path(os.environ["GITHUB_STEP_SUMMARY"]).read_text())


class Continue(PlanBase):
    def test_unreadable_state_fails_loudly(self):
        (self.root / "state").mkdir(parents=True)
        (self.root / "state" / "run.json").write_text("{broken")
        with self.assertRaises(SystemExit) as cm:
            self.run_plan("--plan", "continue")
        self.assertIn("unreadable", str(cm.exception))

    def test_rate_limiting_makes_the_pipeline_wait_by_itself_and_never_opens_throttled(self):
        # 2026-12-22: it was a [throttled] issue on the third run in a row. Now the first two chain the next run, the third
        # chains nothing, and the crawl waits health.THROTTLE_PAUSE_HOURS before it calls Walmart again.
        from crawler import health
        self.write("state/run.json", state("crawling", calls=12, throttle_wait_s=2700))
        self.write("sizing.json", sizing(1, depts=self.sized))
        with mock.patch.object(self.crawl, "run", lambda budget, wm=None: "throttled"):
            for n in (1, 2):
                o, _ = self.run_plan("--plan", "continue")
                self.assertEqual(o["work"], "crawl"); self.assertEqual(o["alert"], "none")
                self.assertEqual(o["next"], "continue", "a throttled run chains the next one like a budget pause")
                self.assertEqual(self.read("state/run.json")["throttled_runs"], n)
            o, _ = self.run_plan("--plan", "continue")
            self.assertEqual(o["alert"], "none"); self.assertEqual(o["next"], "", "the third in a row chains nothing")
            self.assertEqual(self.health()["walmart"]["throttled"]["runs"], 3)
            self.assertIn("waits 6 hours", Path(os.environ["GITHUB_STEP_SUMMARY"]).read_text())
            # inside the pause neither the peek nor a run calls Walmart
            with mock.patch.object(self.crawl, "run", side_effect=AssertionError("the crawl waits")):
                o, _ = self.run_plan("--plan", "peek")
                self.assertEqual(o["work"], "none"); self.assertEqual(o["alert"], "none")
                o, _ = self.run_plan("--plan", "continue")
                self.assertEqual(o["alert"], "none"); self.assertEqual(o["next"], "")
        self.assertIn("throttled", o["resolve"].split(","), "an issue of the retired kind that is still open is closed")
        # after the pause it goes on by itself, and a run that gets through forgets the whole thing
        later = NOW + timedelta(hours=health.THROTTLE_PAUSE_HOURS, minutes=1)
        with mock.patch.object(ci, "utcnow", lambda: later), mock.patch.object(self.crawl, "run", lambda budget, wm=None: self.wm.get("/x") and "budget"), \
             mock.patch.object(ci, "_METER", types.SimpleNamespace(spent=5, kind="crawl", save=lambda: None)):
            o, _ = self.run_plan("--plan", "continue")
        self.assertEqual(o["work"], "crawl"); self.assertEqual(o["next"], "continue"); self.assertEqual(o["alert"], "none")
        self.assertEqual(self.read("state/run.json")["throttled_runs"], 0)
        self.assertNotIn("throttled", self.health().get("walmart", {}))

    def test_rate_limiting_for_days_is_walmarts_decision_and_the_owners(self):
        from crawler import health
        self.write("state/run.json", state("crawling"))
        self.write("sizing.json", sizing(1, depts=self.sized))
        self.write("build/published/manifest.json", manifest(5))
        self.write("state/health.json", {"walmart": {"throttled": {"since": iso(health.THROTTLE_PERSON_DAYS + 0.1), "last": iso(0.3), "runs": 9}}})
        with mock.patch.object(self.crawl, "run", lambda budget, wm=None: "throttled"):
            o, _ = self.run_plan("--plan", "continue")
        self.assertEqual(o["alert"], "walmart-key"); self.assertIn("rate limited every run for 3 days", o["alert_title"])
        self.assertIn("On your phone", self.body(o)); self.assertIn("walmart.io", self.body(o))
        self.assertIn("published price list stays live", self.body(o))

    def test_a_department_cut_short_is_retried_first_and_only_the_second_time_opens_an_issue(self):
        st = state("crawling", departments=[{"id": "4044", "name": "Home", "status": "truncated", "pages": 1830,
                                             "total_pages": 31781, "items": 1, "parts": 1, "next": None}])
        self.write("state/run.json", st)
        self.write("sizing.json", sizing(1, depts=self.sized))
        with mock.patch.object(self.crawl, "run", lambda budget, wm=None: "done"):
            o, _ = self.run_plan("--plan", "continue")
            self.assertEqual(o["alert"], "none", "the first time the gates set it aside and it is crawled afresh a week later")
            self.assertIn("Home: 1830 of 31781 pages", Path(os.environ["GITHUB_STEP_SUMMARY"]).read_text())
            self.assertEqual(self.health()["truncated"]["Home"]["runs"], 1)
            o, _ = self.run_plan("--plan", "continue")
            self.assertEqual(o["alert"], "none", "the same crawl seen again is still the first time")
            # the fresh crawl a week later is cut short as well
            st["run_id"] = "run-2"; self.write("state/run.json", st)
            o, _ = self.run_plan("--plan", "continue")
        self.assertEqual(o["alert"], "crawl-truncated"); self.assertIn("Home: 1830 of 31781 pages", self.body(o))
        self.assertIn("two crawls in a row: Home", o["alert_title"]); self.assertIn("departments publish as usual", self.body(o))
        self.assertNotIn("On your phone", self.body(o)); self.assertNotIn("crawl-truncated", o["resolve"].split(","))
        st["departments"][0]["status"] = "done"; self.write("state/run.json", st)
        with mock.patch.object(self.crawl, "run", lambda budget, wm=None: "done"):
            o, _ = self.run_plan("--plan", "continue")
        self.assertEqual(o["alert"], "none"); self.assertIn("crawl-truncated", o["resolve"].split(","))
        self.assertNotIn("Home", self.health().get("truncated", {}))

    def test_finished_crawl_chains_a_build_run(self):
        self.write("state/run.json", state("crawling"))
        self.write("sizing.json", sizing(1, depts=self.sized))
        with mock.patch.object(self.crawl, "run", lambda budget, wm=None: "done"):
            o, _ = self.run_plan("--plan", "continue")
        self.assertEqual(o["next"], "continue")

    def test_size_runs_before_the_crawl_with_the_same_client_and_budget(self):
        self.write("state/run.json", state("crawling"))
        seen = {}
        def fake_run(budget, wm=None):
            seen["budget"], seen["wm"] = budget, wm; return "budget"
        with mock.patch.object(self.crawl, "run", fake_run):
            o, _ = self.run_plan("--plan", "continue", "--budget-min", "42")
        self.assertEqual(o["work"], "size")
        self.assertEqual(seen["budget"], 42.0); self.assertIs(seen["wm"], self.wm)
        self.assertEqual(self.wm.calls, self.size_calls)
        siz = self.read("sizing.json")
        self.assertEqual(set(siz), set(self.sized)); self.assertEqual(siz[self.depts[0]]["est_items"], 800)
        self.assertEqual(o["next"], "continue")
        # the next run has fresh sizing and goes straight to the crawl
        with mock.patch.object(self.crawl, "run", fake_run):
            o, _ = self.run_plan("--plan", "continue")
        self.assertEqual(o["work"], "crawl"); self.assertEqual(self.wm.calls, self.size_calls)

    def test_budget_defaults_to_the_schedule(self):
        self.write("state/run.json", state("crawling"))
        self.write("sizing.json", sizing(1, depts=self.sized))
        seen = {}
        def fake_run(budget, wm=None):
            seen["budget"] = budget; return "budget"
        with mock.patch.object(self.crawl, "run", fake_run):
            self.run_plan("--plan", "continue")
        self.assertEqual(seen["budget"], ci.schedule()["budget_min"])

    def test_start_full_then_start_core(self):
        seen = []
        def fake_run(budget, wm=None):
            seen.append(self.read("state/run.json")["plan"]); return "budget"
        with mock.patch.object(self.crawl, "run", fake_run):
            o, _ = self.run_plan("--plan", "continue")
            self.assertEqual(o["work"], "start-full"); self.assertEqual(o["next"], "continue")
            st = self.read("state/run.json")
            self.assertEqual(st["plan"], "full"); self.assertEqual(st["status"], "crawling")
            self.assertEqual(len(st["departments"]), len(self.depts))
            self.assertTrue((self.root / "sizing.json").exists())            # sized before the first page
            # a published snapshot 8 days old -> nothing is due on the fixed 30-day cadence (2026-10-19); at 31 days every
            # department is due at once, which is a full crawl
            self.write("state/run.json", state("published"))
            self.write("build/published/manifest.json", manifest(8))
            with mock.patch.object(ci, "utcnow", lambda: NOW):
                o, _ = self.run_plan("--plan", "continue")
            self.assertNotIn(o["work"], ("start-refresh", "start-full", "start-core"), "8 days: no department is due")
            self.write("build/published/manifest.json", manifest(31))
            with mock.patch.object(ci, "utcnow", lambda: NOW):
                o, _ = self.run_plan("--plan", "continue")
            self.assertEqual(o["work"], "start-full", "31 days: every department is past the 30-day interval")
            st = self.read("state/run.json")
            self.assertEqual(st["plan"], "full")
            names = {d["name"] for d in st["departments"]}
            self.assertIn("Food", names); self.assertIn("Home", names)
        self.assertEqual(seen, ["full", "full"])

    def test_sizing_throttled_counts_as_a_throttled_run(self):
        from crawler.wm import Throttled
        self.write("state/run.json", state("crawling", throttled_runs=2))
        def boom(path):
            raise Throttled("429")
        self.wm.get = boom
        with mock.patch.object(self.crawl, "run", side_effect=AssertionError("crawl must not run")):
            o, _ = self.run_plan("--plan", "continue")
        self.assertEqual(o["work"], "size"); self.assertEqual(o["alert"], "none"); self.assertEqual(o["next"], "continue")
        self.assertEqual(self.read("state/run.json")["throttled_runs"], 3)
        self.assertEqual(self.health()["walmart"]["throttled"]["runs"], 1, "counted with the crawl's own rate-limited runs")

    def test_build_with_review_pending(self):
        self.write("state/run.json", state("crawled"))
        self.candidate()
        got = {}
        def check(wm=None):
            got["wm"] = wm; return "review"
        with mock.patch.object(self.process, "build", lambda: got.setdefault("built", True)), \
             mock.patch.object(self.qa, "check", check):
            o, _ = self.run_plan("--plan", "continue")
        self.assertEqual(o["work"], "build"); self.assertEqual(o["review"], "pending")
        self.assertEqual(o["alert"], "none"); self.assertEqual(o["next"], "")
        self.assertTrue(got["built"]); self.assertIs(got["wm"], self.wm)

    def test_build_without_credentials_passes_no_client(self):
        self.write("state/run.json", state("crawled"))
        self.candidate()
        got = {}
        def check(wm=None):
            got["wm"] = wm; return "review"
        with mock.patch.dict(os.environ, {"WM_CONSUMER_ID": "", "WM_PRIVATE_KEY": ""}), \
             mock.patch.object(self.process, "build", lambda: None), mock.patch.object(self.qa, "check", check):
            ci._reset_outputs("build"); ci._build()
            self.assertIsNone(got["wm"])
            # a scheduled run does not build without the key (the live gate would hold a good candidate): it waits and
            # says so in the one issue that is the owner's, [walmart-key] (2026-12-22; the workflow used to fail instead)
            got.clear(); self.write("state/run.json", state("crawled"))
            o, _ = self.run_plan("--plan", "continue")
        self.assertEqual(got, {}); self.assertEqual(o["work"], "none"); self.assertEqual(o["alert"], "walmart-key")
        self.assertIn("**build** waits", Path(os.environ["GITHUB_STEP_SUMMARY"]).read_text())
        self.assertIn("key is missing", o["alert_title"]); self.assertIn("On your phone", self.body(o))
        self.assertEqual(self.read("state/run.json")["status"], "crawled", "nothing is lost: the build runs when the key is back")

    def test_build_hold_raises_gates_hold_with_the_report(self):
        self.write("state/run.json", state("crawled", run_id="20261007-full"))
        self.candidate("# Snapshot report\n\n- FAIL sentinels\n")
        self.held_before()
        with mock.patch.object(self.process, "build", lambda: None), mock.patch.object(self.qa, "check", lambda wm=None: "hold"):
            o, _ = self.run_plan("--plan", "continue")
        self.assertEqual(o["alert"], "gates-hold")
        self.assertIn("20261007-full", o["alert_title"]); self.assertIn("two crawls in a row", o["alert_title"])
        self.assertIn("- FAIL sentinels", self.body(o)); self.assertIn("plan=approve", self.body(o))
        self.assertNotIn("On your phone", self.body(o), "a gate hold is not one of the things that need the owner personally")
        self.assertEqual(o["review"], "none")
        self.assertEqual(set(o["resolve"].split(",")), {"data-store-size", "walmart-key", "pipeline-failed"} | set(alerts.RETIRED))

    def test_the_first_hold_of_a_crawl_asks_nobody(self):
        # 2026-12-22: the pipeline's own answer to a hold is to keep the published prices and crawl the departments afresh
        # a week later; only when that crawl is held too does an issue open
        self.write("state/run.json", state("crawled", run_id="run-1", departments=[{"id": "1", "name": "Toys", "status": "done"}]))
        self.candidate("# Snapshot report\n\n- FAIL sentinels\n")
        with mock.patch.object(self.process, "build", lambda: None), mock.patch.object(self.qa, "check", lambda wm=None: "hold"):
            o, _ = self.run_plan("--plan", "continue")
            self.assertEqual(o["alert"], "none"); self.assertEqual(self.health()["holds"]["Toys"]["runs"], 1)
            self.assertIn("first hold of its departments, so nobody is asked", Path(os.environ["GITHUB_STEP_SUMMARY"]).read_text())
            # the same candidate checked again (a rule changed) is still the first hold
            self.write("state/run.json", state("needs_review", run_id="run-1", departments=[{"id": "1", "name": "Toys", "status": "done"}]))
            self.write("build/candidate/gates.json", gates("hold", "stale-hash"))
            o, _ = self.run_plan("--plan", "continue")
            self.assertEqual(o["work"], "recheck"); self.assertEqual(o["alert"], "none")
            # a week later the fresh crawl of Toys is held as well
            self.write("state/run.json", state("crawled", run_id="run-2", departments=[{"id": "1", "name": "Toys", "status": "done"}]))
            o, _ = self.run_plan("--plan", "continue")
        self.assertEqual(o["alert"], "gates-hold"); self.assertIn("held again for: Toys", self.body(o))

    def test_hold_after_a_skipped_review_names_the_missing_secret(self):
        self.write("state/run.json", state("crawled"))
        self.candidate()
        self.write("build/candidate/review-verdict.json", {"status": "skipped", "reason": "ANTHROPIC_API_KEY missing"})
        with mock.patch.object(self.process, "build", lambda: None), mock.patch.object(self.qa, "check", lambda wm=None: "hold"):
            o, _ = self.run_plan("--plan", "continue")
        self.assertEqual(o["alert"], "review-key-missing")
        self.assertIn("ANTHROPIC_API_KEY", self.body(o))

    def test_build_ready_publishes_and_resolves(self):
        self.write("state/run.json", state("crawled"))
        self.candidate()
        def publish(approve=False):
            self.write("build/published/manifest.json", {"version": "run-1", "items": 1, "published": iso(0)})
            self.write("state/run.json", state("published")); return True
        with mock.patch.object(self.process, "build", lambda: None), mock.patch.object(self.qa, "check", lambda wm=None: "ready"), \
             mock.patch.object(self.qa, "publish", publish):
            o, _ = self.run_plan("--plan", "continue")
        self.assertEqual(o["alert"], "none"); self.assertEqual(o["next"], "continue")
        self.assertEqual(set(o["resolve"].split(",")),
                         set(ci.PUBLISH_RESOLVES) | {"data-store-size", "walmart-key", "pipeline-failed"} | set(alerts.RETIRED))

    def test_publish_declined_is_a_hold(self):
        self.write("state/run.json", state("crawled"))
        self.candidate(); self.held_before()
        with mock.patch.object(self.process, "build", lambda: None), mock.patch.object(self.qa, "check", lambda wm=None: "ready"), \
             mock.patch.object(self.qa, "publish", lambda approve=False: False):
            o, _ = self.run_plan("--plan", "continue")
        self.assertEqual(o["alert"], "gates-hold"); self.assertEqual(o["next"], "")

    def test_old_qa_check_signature_and_statuses_are_tolerated(self):
        self.write("state/run.json", state("crawled"))
        self.candidate(); self.held_before()
        def old_check():
            return "awaiting_approval"
        with mock.patch.object(self.process, "build", lambda: None), mock.patch.object(self.qa, "check", old_check):
            o, _ = self.run_plan("--plan", "continue")
        self.assertEqual(o["alert"], "gates-hold")
        with mock.patch.object(self.process, "build", lambda: None), mock.patch.object(self.qa, "check", lambda wm=None: "banana"):
            self.write("state/run.json", state("crawled"))
            o, _ = self.run_plan("--plan", "continue")
        self.assertEqual(o["alert"], "gates-hold")

    def test_recheck_reuses_the_candidate_and_rebuilds_only_when_it_is_missing(self):
        self.write("state/run.json", state("needs_review"))
        self.write("build/candidate/gates.json", gates("hold", "stale-hash"))
        self.candidate()
        with mock.patch.object(self.process, "build", side_effect=AssertionError("no rebuild")), \
             mock.patch.object(self.qa, "check", lambda wm=None: "review"):
            o, _ = self.run_plan("--plan", "continue")
        self.assertEqual(o["work"], "recheck"); self.assertEqual(o["review"], "pending")
        # candidate gone (only gates.json left): rebuild first
        (self.root / "build" / "candidate" / "items.jsonl.gz").unlink()
        self.write("state/run.json", state("needs_review")); self.held_before()
        built = []
        with mock.patch.object(self.process, "build", lambda: built.append(1)), mock.patch.object(self.qa, "check", lambda wm=None: "hold"):
            o, _ = self.run_plan("--plan", "continue")
        self.assertEqual(o["work"], "recheck"); self.assertEqual(built, [1]); self.assertEqual(o["alert"], "gates-hold")

    def test_recheck_rebuilds_when_raw_pages_exist(self):
        # a scope or rule edit only takes effect through process.build(): with raw pages on disk, recheck rebuilds
        self.write("state/run.json", state("needs_review"))
        self.write("build/candidate/gates.json", gates("hold", "stale-hash"))
        self.candidate()
        (self.root / "raw" / state("needs_review")["run_id"] / "976759").mkdir(parents=True, exist_ok=True)
        built = []
        with mock.patch.object(self.process, "build", lambda: built.append(1)), mock.patch.object(self.qa, "check", lambda wm=None: "hold"):
            o, _ = self.run_plan("--plan", "continue")
        self.assertEqual(o["work"], "recheck"); self.assertEqual(built, [1])

    # ---- a hold cannot freeze the pipeline (2026-12-22)
    def held_office(self, hold_days=2, **dates):
        """A held refresh of Office Supplies beside a published list whose departments were last crawled `dates` days ago."""
        names = [d["name"] for d in self.store.config()["departments"]]
        self.assertIn("Office Supplies", names); self.assertIn("Food", names)
        self.write("state/run.json", state("needs_review", run_id="run-2", plan="refresh",
                                           departments=[{"id": "x", "name": "Office Supplies", "status": "done", "pages": 9, "items": 90}]))
        g = gates("hold", ci.config_hash()); g["checked"] = iso(hold_days); g["gates"] = {"live_match": {"pass": False}}
        self.write("build/candidate/gates.json", g)
        self.candidate()
        self.write("build/published/manifest.json", {**manifest(40, version="run-0"), "departments": {
            n: {"crawled": iso(dates.get(n.split()[0], 3))} for n in names}})
        self.write("audit/latest.json", {"checked": iso(1)}); self.write("identify/latest.json", {"refreshed": iso(1)})
        self.write("store_prices/latest.json", STORE_FRESH)
        self.write("lookup/latest.json", LOOKUP_FRESH)
        return names

    def test_a_held_candidate_is_built_again_when_the_rules_that_held_it_were_fixed(self):
        # the automatic repair merges a rule fix: the crawl on disk is built again without a Walmart call
        self.held_office(Food=3, Office=45)
        g = self.read("build/candidate/gates.json")
        before = {**g, "gates": {"category_counts": {"pass": False}}, "rules": "the-rules-before-the-fix", "rules_checked": "the-rules-before-the-fix"}
        self.write("build/candidate/gates.json", before)
        self.assertEqual(self.run_plan("--plan", "peek")[0]["work"], "recheck")
        (self.root / "raw" / "run-2" / "x").mkdir(parents=True, exist_ok=True)
        built, checked = [], []
        with mock.patch.object(self.process, "build", lambda: built.append(1)), mock.patch.object(self.qa, "check", lambda wm=None: checked.append(1) or "hold"):
            o, _ = self.run_plan("--plan", "continue")
        self.assertEqual((o["work"], built, checked), ("recheck", [1], [1]))

    def test_a_held_candidate_whose_pages_are_gone_is_not_checked_again_for_a_rule_change(self):
        # nothing to build from: the live check and the sample review would judge the same rows again for nothing. The
        # gates note that today's rules have seen it, and its department is crawled with the next refresh instead
        self.held_office(Food=3, Office=45)
        g = self.read("build/candidate/gates.json")
        before = {**g, "gates": {"category_counts": {"pass": False}}, "rules": "the-rules-before-the-fix", "rules_checked": "the-rules-before-the-fix"}
        self.write("build/candidate/gates.json", before)
        shutil.rmtree(self.root / "raw", ignore_errors=True)
        built, checked = [], []
        with mock.patch.object(self.process, "build", lambda: built.append(1)), mock.patch.object(self.qa, "check", lambda wm=None: checked.append(1) or "hold"):
            o, _ = self.run_plan("--plan", "continue")
        self.assertEqual((o["work"], built, checked), ("recheck", [], []))
        after = self.read("build/candidate/gates.json")
        self.assertEqual(after, {**before, "rules_checked": RULES})
        self.assertIn("not built again", Path(os.environ["GITHUB_STEP_SUMMARY"]).read_text())
        with mock.patch.object(self.crawl, "run", lambda budget, wm=None: "budget"):
            o, _ = self.run_plan("--plan", "continue")
        self.assertEqual(o["work"], "start-refresh")
        self.assertEqual([d["name"] for d in self.read("state/run.json")["departments"]], ["Office Supplies"])

    def test_departments_left_behind_by_a_hold_under_other_rules_are_crawled_with_the_next_refresh(self):
        # the state of 2026-12-23: the crawl of the other departments replaced the held Food candidate (state.held_over, no
        # rules recorded yet), and the rule that held it was fixed since: Food does not wait out its week
        names = self.held_office(Food=3, Office=3)
        st = state("published", run_id="run-3", plan="refresh", departments=[{"id": "y", "name": "Pets", "status": "done"}],
                   held_over={"Food": {"since": iso(1), "run_id": "run-2", "gate": "category_counts"}})
        self.write("state/run.json", st)
        man = {**self.read("build/published/manifest.json"), "version": "run-3"}
        man["departments"]["Food"] = {"crawled": iso(70)}
        self.write("build/published/manifest.json", man)
        with mock.patch.object(self.crawl, "run", lambda budget, wm=None: "budget"):
            o, _ = self.run_plan("--plan", "continue")
        self.assertEqual(o["work"], "start-refresh")
        new = self.read("state/run.json")
        self.assertEqual([d["name"] for d in new["departments"]], ["Food"]); self.assertNotIn("held_over", new)
        # recorded under today's rules, the same entry keeps its window
        self.write("state/run.json", {**st, "held_over": {"Food": {**st["held_over"]["Food"], "rules": RULES}}})
        self.assertEqual(self.run_plan("--plan", "peek")[0]["work"], "none")
        self.assertIn("Food", names)

    def test_a_refresh_of_the_other_departments_starts_beside_a_held_candidate(self):
        self.held_office(Food=31, Office=45)
        with mock.patch.object(self.crawl, "run", lambda budget, wm=None: "budget"):
            o, _ = self.run_plan("--plan", "continue")
        self.assertEqual(o["work"], "start-refresh")
        st = self.read("state/run.json")
        self.assertEqual((st["plan"], st["status"]), ("refresh", "crawling"))
        self.assertEqual([d["name"] for d in st["departments"]], ["Food"], "the held department is not crawled again yet")
        self.assertEqual(st["held_over"], {"Office Supplies": {"since": iso(2), "run_id": "run-2", "gate": "live_match", "rules": RULES}})
        text = Path(os.environ["GITHUB_STEP_SUMMARY"]).read_text()
        self.assertIn("refresh crawl of: Food", text); self.assertIn("held departments not crawled in this run", text)
        # the held candidate is still on disk: plan=approve can publish it while the new crawl runs
        self.assertTrue((self.root / "build" / "candidate" / "items.jsonl.gz").exists())
        # and while Food is crawled, built and published, Office Supplies keeps waiting out its week
        self.write("state/run.json", {**st, "status": "published"})
        self.write("build/published/manifest.json", {**self.read("build/published/manifest.json"), "version": st["run_id"]})
        man = self.read("build/published/manifest.json"); man["departments"]["Food"] = {"crawled": iso(0)}
        self.write("build/published/manifest.json", man)
        self.assertEqual(self.run_plan("--plan", "peek")[0]["work"], "none")
        with mock.patch.object(ci, "utcnow", lambda: NOW + timedelta(days=5.5)):
            o, _ = self.run_plan("--plan", "peek")
        self.assertEqual(o["work"], "start-refresh", "a week after the hold began the department is crawled afresh")

    def test_a_hold_a_week_old_is_replaced_by_a_fresh_crawl_of_its_department(self):
        self.held_office(hold_days=8, Office=45)
        with mock.patch.object(self.crawl, "run", lambda budget, wm=None: "budget"):
            o, _ = self.run_plan("--plan", "continue")
        self.assertEqual(o["work"], "start-refresh")
        st = self.read("state/run.json")
        self.assertEqual([d["name"] for d in st["departments"]], ["Office Supplies"]); self.assertNotIn("held_over", st)

    def test_a_standing_hold_lets_the_audit_run_and_status_says_so(self):
        self.held_office(Office=45)
        (self.root / "audit" / "latest.json").unlink()
        self.assertEqual(self.run_plan("--plan", "peek")[0]["work"], "audit")
        self.write("audit/latest.json", {"checked": iso(1)})
        _, text = self.run_plan("--plan", "status")
        self.assertIn("- hold: candidate run-2 held 2.0 d", text); self.assertIn("Office Supplies (2.0 d)", text)
        self.assertIn("A hold stops nothing else", text)

    def test_a_hold_that_belongs_to_one_department_sets_it_aside_and_checks_the_rest(self):
        self.write("state/run.json", state("crawled", run_id="run-3"))
        self.candidate()
        (self.root / "raw" / "run-3" / "976759").mkdir(parents=True)
        seen, built = [], []
        def check(wm=None):
            st = self.read("state/run.json")
            seen.append(sorted(st.get("set_aside") or {}))
            if not st.get("set_aside"):
                self.write("build/candidate/gates.json", {**gates("hold"), "set_aside_suggested": {
                    "Office Supplies": {"gate": "live_match", "detail": "20/40 sampled prices within tolerance (50.0%)"}}})
                return "hold"
            self.write("build/candidate/gates.json", {**gates("review"), "set_aside": st["set_aside"]})
            return "review"
        with mock.patch.object(self.process, "build", lambda: built.append(1)), mock.patch.object(self.qa, "check", check):
            o, _ = self.run_plan("--plan", "continue")
        self.assertEqual(seen, [[], ["Office Supplies"]]); self.assertEqual(len(built), 2, "built, then rebuilt without the department")
        self.assertEqual(o["review"], "pending"); self.assertEqual(o["alert"], "none")
        aside = self.read("state/run.json")["set_aside"]["Office Supplies"]
        self.assertEqual((aside["gate"], aside["at"]), ("live_match", NOW.isoformat(timespec="seconds")))
        self.assertIn("Some departments set aside:** Office Supplies", Path(os.environ["GITHUB_STEP_SUMMARY"]).read_text())

    def test_a_hold_that_stays_after_the_set_aside_is_a_hold_and_nothing_is_set_aside_twice(self):
        self.write("state/run.json", state("crawled", run_id="run-3"))
        self.candidate()
        (self.root / "raw" / "run-3" / "976759").mkdir(parents=True)
        n = []
        def check(wm=None):
            n.append(1)
            self.write("build/candidate/gates.json", {**gates("hold"), "set_aside_suggested": {"Toys": {"gate": "live_match", "detail": "x"}}})
            return "hold"
        with mock.patch.object(self.process, "build", lambda: None), mock.patch.object(self.qa, "check", check):
            o, _ = self.run_plan("--plan", "continue")
        self.assertEqual(len(n), 2); self.assertEqual(o["alert"], "none", "a first hold asks nobody")
        self.assertEqual(self.health()["holds"][ci.WHOLE_RUN]["run_id"], "run-3")
        self.assertEqual(set(self.read("state/run.json")["set_aside"]), {"Toys"})
        # without the raw pages there is nothing to rebuild from: the hold stands as it is
        self.write("state/run.json", state("needs_review", run_id="run-4"))
        self.write("build/candidate/gates.json", gates("hold", "stale-hash")); del n[:]
        with mock.patch.object(self.process, "build", side_effect=AssertionError("no rebuild")), mock.patch.object(self.qa, "check", check):
            o, _ = self.run_plan("--plan", "continue")
        self.assertEqual(len(n), 1); self.assertNotIn("set_aside", self.read("state/run.json"))
        self.assertEqual(o["alert"], "gates-hold", "held in two crawls in a row (run-3, run-4)")

    def test_a_recheck_judges_the_whole_run_again(self):
        # the owner fixed a rule: the department that was set aside gets its chance back
        self.write("state/run.json", state("needs_review", run_id="run-3", set_aside={"Toys": {"gate": "live_match", "detail": "x", "at": "x"}}))
        self.write("build/candidate/gates.json", gates("hold", "stale-hash"))
        self.candidate()
        (self.root / "raw" / "run-3" / "976759").mkdir(parents=True)
        seen = []
        def build():
            seen.append(self.read("state/run.json").get("set_aside"))
        with mock.patch.object(self.process, "build", build), mock.patch.object(self.qa, "check", lambda wm=None: "review"):
            o, _ = self.run_plan("--plan", "continue")
        self.assertEqual(o["work"], "recheck"); self.assertEqual(seen, [None])

    def test_a_publish_that_set_departments_aside_keeps_the_hold_issue_open(self):
        self.write("state/run.json", state("crawled", run_id="run-3"))
        self.candidate()
        def publish(approve=False):
            self.write("build/published/manifest.json", {"version": "run-3", "items": 1, "published": iso(0), "held": {
                "Office Supplies": {"since": iso(0), "run_id": "run-3", "gate": "live_match", "detail": "20/40 within tolerance"},
                "Toys": {"since": iso(3), "run_id": "run-1", "gate": "live_match", "detail": "older"}}})
            (self.root / "build" / "published" / "report.md").write_text("# report of run-3\n")
            self.write("state/run.json", state("published", run_id="run-3")); return True
        with mock.patch.object(self.process, "build", lambda: None), mock.patch.object(self.qa, "check", lambda wm=None: "ready"), \
             mock.patch.object(self.qa, "publish", publish):
            o, _ = self.run_plan("--plan", "continue")
        # the first time a department is set aside nobody is asked: it keeps its prices and is crawled afresh in 7 days
        self.assertEqual(o["alert"], "none"); self.assertEqual(o["next"], "continue")
        self.assertIn("Office Supplies (live_match: 20/40 within tolerance)", Path(os.environ["GITHUB_STEP_SUMMARY"]).read_text())
        self.assertEqual(set(self.health()["holds"]), {"Office Supplies"})
        self.assertIn("gates-hold", o["resolve"].split(","))
        # the fresh crawl a week later sets it aside again: now it is an issue, and a publish does not close it
        self.write("state/run.json", state("crawled", run_id="run-5")); self.candidate()
        def again(approve=False):
            self.write("build/published/manifest.json", {"version": "run-5", "items": 1, "published": iso(0), "held": {
                "Office Supplies": {"since": iso(0), "run_id": "run-5", "gate": "live_match", "detail": "20/40 within tolerance"},
                "Toys": {"since": iso(3), "run_id": "run-1", "gate": "live_match", "detail": "older"}}})
            (self.root / "build" / "published" / "report.md").write_text("# report of run-5\n")
            self.write("state/run.json", state("published", run_id="run-5")); return True
        with mock.patch.object(self.process, "build", lambda: None), mock.patch.object(self.qa, "check", lambda wm=None: "ready"), \
             mock.patch.object(self.qa, "publish", again):
            o, _ = self.run_plan("--plan", "continue")
        self.assertEqual(o["alert"], "gates-hold"); self.assertEqual(o["next"], "continue")
        self.assertIn("held Office Supplies in two crawls in a row", o["alert_title"])
        body = self.body(o)
        self.assertIn("**Office Supplies**: live_match: 20/40 within tolerance", body); self.assertNotIn("Toys", body)
        self.assertIn("crawled again every 7 days", body); self.assertIn("# report of run-5", body)
        self.assertNotIn("gates-hold", o["resolve"].split(",")); self.assertIn("stale-prices", o["resolve"].split(","))
        # a later crawl publishes Office Supplies: the record is forgotten and the issue closes
        self.write("state/run.json", state("crawled", run_id="run-6", departments=[{"id": "9", "name": "Office Supplies", "status": "done"}]))
        self.candidate()
        def good(approve=False):
            self.write("build/published/manifest.json", {"version": "run-6", "items": 1, "published": iso(0)})
            return True
        with mock.patch.object(self.process, "build", lambda: None), mock.patch.object(self.qa, "check", lambda wm=None: "ready"), \
             mock.patch.object(self.qa, "publish", good):
            o, _ = self.run_plan("--plan", "continue")
        self.assertEqual(o["alert"], "none"); self.assertIn("gates-hold", o["resolve"].split(","))
        self.assertEqual(self.health().get("holds", {}), {})

    def test_approve_during_a_crawl_leaves_it_running(self):
        self.write("state/run.json", state("crawling")); self.candidate()
        calls = []
        with mock.patch.object(self.qa, "publish", lambda approve=False: calls.append(approve) or True):
            o, _ = self.run_plan("--plan", "approve")
        self.assertEqual(calls, [True])
        self.assertEqual(self.store.read_json(self.root / "state" / "run.json")["status"], "crawling")

    def test_hold_with_unchanged_config_does_nothing(self):
        self.write("state/run.json", state("needs_review"))
        self.write("build/candidate/gates.json", gates("hold", ci.config_hash()))
        with mock.patch.object(self.process, "build", side_effect=AssertionError("no build")):
            o, _ = self.run_plan("--plan", "continue")
        self.assertEqual(o["work"], "none"); self.assertEqual(o["alert"], "none")

    def test_an_audit_below_the_bar_makes_the_pipeline_crawl_again_and_asks_nobody(self):
        self.write("state/run.json", state("published"))
        self.write("build/published/manifest.json", manifest(1))
        import crawler
        fake = types.ModuleType("crawler.audit")
        from crawler import cadence
        plan = cadence.plan(["Food"], {}, {"Food": 10}, {"Food": 100}, 6, cadence.config({}), NOW, calls_per_day=4500)
        plan.update(fits=False, expected_close_rate=0.93)
        fake.run = lambda wm: {"match_rate": 0.91, "within_5pct": 0.95, "close_rate": 0.912, "tolerance": 0.05, "outlier_share": 0.001,
                               "alert": True, "examples": [1], "recrawl": ["Food", "Pets"], "cadence": plan}
        with mock.patch.dict(sys.modules, {"crawler.audit": fake}), mock.patch.object(crawler, "audit", fake, create=True), \
             mock.patch.object(ci, "utcnow", lambda: NOW):
            o, _ = self.run_plan("--plan", "continue")
            # 2026-12-22: neither [audit-regression] nor [accuracy-budget] exists any more. Drifted prices are crawled again
            # by the pipeline (cadence.recrawl_due), and a plan that cannot reach the target is the best the calls allow.
            self.assertEqual(o["work"], "audit"); self.assertEqual(o["alert"], "none"); self.assertEqual(o["next"], "continue")
            text = Path(os.environ["GITHUB_STEP_SUMMARY"]).read_text()
            self.assertIn("only 91.2% of the sampled prices are within 5%", text); self.assertIn("Food, Pets", text)
            self.assertIn("the best there is", text)
            self.assertLessEqual({"audit-regression", "accuracy-budget", "schedule-gap", "throttled"}, set(o["resolve"].split(",")),
                                 "an issue of a retired kind that is still open is closed by the next run")
            fake.run = lambda wm: {"match_rate": 0.99, "alert": False}
            o, _ = self.run_plan("--plan", "audit")
            self.assertEqual(o["alert"], "none")
            self.assertEqual(set(o["resolve"].split(",")), {"audit-failed", "data-store-size", "walmart-key", "pipeline-failed"})
            # a skipped audit writes nothing itself; ci remembers the attempt so decide() waits a full period
            fake.run = lambda wm: {"status": "skipped", "alert": False, "reason": "no eligible rows"}
            o, _ = self.run_plan("--plan", "audit")
            self.assertEqual(o["alert"], "none"); self.assertNotIn("audit-failed", o["resolve"].split(","))
            self.assertEqual(self.store.read_json(self.root / "audit" / "latest.json")["status"], "skipped")
            # an audit error is remembered (retried in TRANSIENT_RETRY_HOURS) and alerts after AUDIT_ERRORS_ALERT tries:
            # three days of them, since throttling and network trouble clear by themselves
            (self.root / "audit" / "latest.json").unlink()
            fake.run = lambda wm: {"status": "error", "alert": False, "reason": "live check unavailable: Throttled: 429"}
            latest = lambda: self.store.read_json(self.root / "audit" / "latest.json")
            self.assertEqual(ci.AUDIT_ERRORS_ALERT * ci.TRANSIENT_RETRY_HOURS, 72)
            for n in range(1, ci.AUDIT_ERRORS_ALERT):
                o, _ = self.run_plan("--plan", "audit")
                self.assertEqual(o["alert"], "none"); self.assertNotIn("audit-failed", o["resolve"].split(","))
                self.assertEqual((latest()["status"], latest()["errors"]), ("error", n))
            o, _ = self.run_plan("--plan", "audit")
            self.assertEqual(o["alert"], "audit-failed"); self.assertEqual(latest()["errors"], ci.AUDIT_ERRORS_ALERT)
            self.assertNotIn("On your phone", self.body(o))
            # an HTTP 401 (key revoked) is not the audit's problem but the key's: one issue for every Walmart job, the
            # owner's, on the first attempt; Walmart jobs then wait and one call tries again every 6 hours
            (self.root / "audit" / "latest.json").unlink()
            fake.run = lambda wm: {"status": "error", "alert": False,
                                   "reason": "live check unavailable after 0/500 rows: RuntimeError: HTTP 401 for /items"}
            o, _ = self.run_plan("--plan", "audit")
            self.assertEqual(o["alert"], "walmart-key"); self.assertEqual(latest()["errors"], 1)
            self.assertIn("Walmart refuses the key", o["alert_title"]); self.assertIn("On your phone", self.body(o))
            self.assertIn("HTTP 401 for /items", self.health()["walmart"]["refused"]["error"])
            o, _ = self.run_plan("--plan", "peek")
            self.assertEqual(o["alert"], "walmart-key", "said by every peek while it stands, in the same words")
            # a successful audit (Walmart answered) clears both
            fake.run = lambda wm: {"match_rate": 0.99, "alert": False}
            with mock.patch.object(ci, "_METER", types.SimpleNamespace(spent=40, kind="audit", save=lambda: None)):
                o, _ = self.run_plan("--plan", "audit")
            self.assertEqual(o["alert"], "none"); self.assertLessEqual({"audit-failed", "walmart-key"}, set(o["resolve"].split(",")))
            self.assertNotIn("walmart", self.health())

    def test_audit_module_missing_is_a_clear_error(self):
        import crawler
        saved = crawler.__dict__.pop("audit", None)
        try:
            with mock.patch.dict(sys.modules, {"crawler.audit": None}):
                with self.assertRaises(SystemExit) as cm:
                    self.run_plan("--plan", "audit")
        finally:
            if saved is not None:
                crawler.audit = saved
        self.assertIn("audit.py", str(cm.exception))

    def test_identify_due_writes_the_marker(self):
        self.write("state/run.json", state("published"))
        self.write("build/published/manifest.json", manifest(1))
        self.write("audit/latest.json", {"checked": iso(1)})
        self.store.write_jsonl_gz(self.root / "build" / "published" / "items.jsonl.gz", [{"id": 1}])
        calls = []
        with mock.patch.object(ci.identify, "fetch", lambda: calls.append("fetch")), \
             mock.patch.object(ci.identify, "match", lambda: calls.append("match")), mock.patch.object(ci, "utcnow", lambda: NOW):
            o, _ = self.run_plan("--plan", "continue")
        self.assertEqual(o["work"], "identify"); self.assertEqual(calls, ["fetch", "match"])
        self.assertEqual(self.read("identify/latest.json")["refreshed"], NOW.isoformat(timespec="seconds"))
        with mock.patch.object(ci, "utcnow", lambda: NOW):
            self.assertEqual(self.run_plan("--plan", "peek")[0]["work"], "store")      # store prices next
        self.write("store_prices/latest.json", STORE_FRESH)
        self.write("lookup/latest.json", LOOKUP_FRESH)
        with mock.patch.object(ci, "utcnow", lambda: NOW):
            self.assertEqual(self.run_plan("--plan", "peek")[0]["work"], "none")

    def test_identify_without_a_snapshot_skips_matching(self):
        calls = []
        with mock.patch.object(ci.identify, "fetch", lambda: calls.append("fetch")), \
             mock.patch.object(ci.identify, "match", lambda: calls.append("match")):
            o, _ = self.run_plan("--plan", "identify")
        self.assertEqual(calls, ["fetch"]); self.assertTrue((self.root / "identify" / "latest.json").exists())


class LiveWM:
    """Walmart as the resumed live crawl sees it: the saved cursor of the department in progress gets one final page of
    200 items (Walmart's page count then matches the pages crawled), every other request (sizing or an unstarted
    department's or child node's first page) one page and no next page."""

    def __init__(self, cursor, last_page):
        self.cursor, self.last_page = cursor, last_page
        self.calls = 0; self.throttle_waited = 0; self.paths = []; self.continuations = []

    def get(self, path):
        self.calls += 1; self.paths.append(path)
        cat = path.split("category=")[1].split("&")[0]
        if path == self.cursor:
            items = [{"itemId": 9_000_000 + i, "upc": f"0{i:011d}", "name": f"Food item {i}, 10 oz", "salePrice": 1.0,
                      "marketplace": False, "stock": "Available", "categoryPath": "Home Page/Food/Pantry"} for i in range(200)]
            return {"items": items, "totalPages": self.last_page, "nextPage": None, "nextPageExist": False}
        if "lastDoc=9000199&" in path:
            # the saved cursor still promised hits, so the crawler asks once more from the last item: nothing follows
            self.continuations.append(path)
            return {"items": [], "totalPages": self.last_page, "nextPage": None, "nextPageExist": False}
        if "lastDoc" in path or "maxId" in path:
            raise AssertionError(f"unexpected cursor request {path}")
        return {"items": [{"itemId": int(cat.replace("_", "")) * 10, "name": f"Item in {cat}, 10 oz", "salePrice": 3.0}],
                "totalPages": 1, "nextPage": None, "nextPageExist": False}


class SelfRepair(PlanBase):
    """Owner, 2026-12-22: the app runs itself. What the pipeline does about its own trouble before anything is said."""

    def setUp(self):
        super().setUp()
        p = mock.patch.object(ci.identify, "match", lambda: None); p.start(); self.addCleanup(p.stop)   # no product list in a test

    def broken_build(self):
        self.write("state/run.json", state("crawled"))
        self.write("build/published/manifest.json", manifest(1))
        self.write("audit/latest.json", {"checked": iso(0)})
        self.candidate()

    def test_a_job_that_crashes_twice_is_stepped_over_and_the_jobs_behind_it_run(self):
        from crawler import health
        self.broken_build()
        boom = mock.patch.object(self.process, "build", side_effect=RuntimeError("boom in build"))
        with boom:
            for n in (1, 2):
                with self.assertRaisesRegex(RuntimeError, "boom in build"):       # the run fails: retry.yml runs it again once
                    self.run_plan("--plan", "continue")
                o = self.outputs()
                self.assertEqual(o["work"], "build"); self.assertEqual(o["alert"], "none")
                rec = self.health()["crashes"]["build"]
                self.assertEqual(rec["count"], n); self.assertIn("RuntimeError: boom in build", rec["error"])
                self.assertNotIn("running", self.health())
            # third run: the build is stepped over, the identification refresh behind it runs, and the run ends well
            del self.fetched[:]                          # (each build attempt fetched the product list it names items from)
            o, text = self.run_plan("--plan", "peek")
            self.assertEqual(o["work"], "identify"); self.assertIn("stepped over: build", text)
            o, _ = self.run_plan("--plan", "continue")
        self.assertEqual(o["work"], "identify"); self.assertEqual(self.fetched, [True])
        self.assertEqual(o["alert"], "pipeline-failed"); self.assertIn("keeps failing: build", o["alert_title"])
        body = self.body(o)
        self.assertIn("**build** fails since", body); self.assertIn("boom in build", body); self.assertIn("published price list stays live", body)
        self.assertNotIn("On your phone", body)
        self.assertNotIn("pipeline-failed", o["resolve"].split(","), "a run that stepped over the broken job does not close its issue")
        self.assertEqual(self.read("state/run.json")["status"], "crawled", "the crawl is kept for the build that works")
        # six hours after the last crash the build is tried again; fixed by then, it runs and the issue closes
        later = NOW + timedelta(hours=health.RETRY_HOURS, minutes=1)
        with mock.patch.object(ci, "utcnow", lambda: later), mock.patch.object(self.process, "build", lambda: None), \
             mock.patch.object(self.qa, "check", lambda wm=None: "review"):
            o, _ = self.run_plan("--plan", "continue")
            self.assertEqual(o["work"], "build"); self.assertEqual(o["review"], "pending")
            self.assertEqual(o["alert"], "pipeline-failed", "not over yet: the sample review and `finish` follow in this run")
            with mock.patch.object(self.qa, "finalize", lambda: "hold", create=True):
                o, _ = self.run_plan("--plan", "finish")
        self.assertEqual(o["alert"], "none")
        self.assertIn("pipeline-failed", o["resolve"].split(",")); self.assertNotIn("crashes", self.health())

    def test_a_run_that_was_killed_counts_as_a_crash_of_its_job(self):
        # out of memory or GitHub's six-hour limit: no exception is ever seen, only the mark the run left before it began
        self.broken_build()
        self.write("state/health.json", {"crashes": {"build": {"count": 1, "first": iso(0.1), "last": iso(0.05), "error": "killed"}},
                                         "running": {"work": "build", "since": iso(0.02)}})
        with mock.patch.object(self.process, "build", side_effect=AssertionError("stepped over")):
            o, _ = self.run_plan("--plan", "continue")
        self.assertEqual(o["work"], "identify"); self.assertEqual(self.health()["crashes"]["build"]["count"], 2)
        self.assertIn("ended without finishing", self.health()["crashes"]["build"]["error"])
        # the peek writes nothing, so with nothing else due it asks for a run that writes the crash down ("settle");
        # otherwise every peek would count the killed run afresh and the build would never be tried again
        self.write("state/health.json", {"running": {"work": "build", "since": iso(0.02)}})
        self.write("identify/latest.json", {"refreshed": iso(0)}); self.write("store_prices/latest.json", STORE_FRESH)
        self.write("state/run.json", state("published"))
        o, _ = self.run_plan("--plan", "peek")
        self.assertEqual(o["work"], "settle"); self.assertIn("running", self.health(), "a peek writes nothing")
        o, _ = self.run_plan("--plan", "continue")
        self.assertEqual(o["work"], "none"); self.assertEqual(self.health()["crashes"]["build"]["count"], 1)
        self.assertEqual(self.run_plan("--plan", "peek")[0]["work"], "none")
        self.write("state/health.json", {})
        # and a job that starts leaves the mark, which a run that ends well takes away again
        seen = {}
        with mock.patch.object(ci, "_identify", lambda: seen.update(self.health().get("running") or {})), \
             mock.patch.object(ci, "utcnow", lambda: NOW + timedelta(minutes=30)):
            self.write("identify/latest.json", {"refreshed": iso(40)})
            self.run_plan("--plan", "continue")
        self.assertEqual(seen.get("work"), "identify"); self.assertNotIn("running", self.health())

    def test_a_review_or_finish_that_fails_counts_against_the_build_it_belongs_to(self):
        # the build ends "review pending": the sample review and `finish` follow in the same workflow run. If one of
        # them crashes, the next run would build, pass and crash there again, every 30 minutes and for ever.
        self.broken_build(); self.write("identify/latest.json", {"refreshed": iso(40)})
        build = lambda: (mock.patch.object(self.process, "build", lambda: None), mock.patch.object(self.qa, "check", lambda wm=None: "review"))
        for n in (1, 2):
            a, b = build()
            with a, b:
                o, _ = self.run_plan("--plan", "continue")
            self.assertEqual((o["work"], o["review"]), ("build", "pending"))
            self.assertEqual(self.health()["running"]["work"], "build", "the job is not over until finish ends")
            with mock.patch.object(self.qa, "finalize", side_effect=RuntimeError("boom in finish"), create=True), \
                 self.assertRaisesRegex(RuntimeError, "boom in finish"):
                self.run_plan("--plan", "finish")
            self.assertIn("running", self.health())
            self.write("state/run.json", state("crawled"))               # (what a real build leaves is built again all the same)
        o, text = self.run_plan("--plan", "peek")
        self.assertEqual(o["work"], "identify"); self.assertIn("stepped over: build", text)
        with mock.patch.object(self.process, "build", side_effect=AssertionError("stepped over")):
            o, _ = self.run_plan("--plan", "continue")
        self.assertEqual(o["work"], "identify"); self.assertEqual(self.health()["crashes"]["build"]["count"], 2)
        self.assertEqual(o["alert"], "pipeline-failed"); self.assertIn("a later step of the run failed", self.body(o))
        # a finish that ends well takes the mark and the count away
        a, b = build()
        with a, b, mock.patch.object(ci, "utcnow", lambda: NOW + timedelta(hours=7)):
            o, _ = self.run_plan("--plan", "continue")
            self.assertEqual(o["work"], "build")
            with mock.patch.object(self.qa, "finalize", lambda: "hold", create=True):
                o, _ = self.run_plan("--plan", "finish")
        self.assertNotIn("running", self.health()); self.assertNotIn("crashes", self.health())
        self.assertIn("pipeline-failed", o["resolve"].split(","))

    def test_stepping_over_a_job_of_the_run_parks_the_run_and_starts_no_other_crawl(self):
        from crawler import health
        crash = lambda job: {"crashes": {job: {"count": 2, "first": iso(1), "last": iso(0.01), "error": "x"}}}
        inp = dict(ci.inputs(), state=state("crawling"), manifest=manifest(40), sizing=sizing(1, depts=self.sized),
                   audit={"checked": iso(0)}, identify={"refreshed": iso(0)}, store_prices={"due": 0, "next_due": "2099-01-01"})
        self.assertEqual(ci.decide_from(inp, NOW), "crawl")
        self.assertEqual(ci._next_work(inp, NOW, {}), ("crawl", [], []))
        self.assertEqual(ci._next_work(inp, NOW, crash("crawl")), ("none", ["crawl"], []),
                         "every department is 40 days old, and still no other crawl starts in place of the parked one")
        inp["audit"] = {"checked": iso(30)}
        self.assertEqual(ci._next_work(inp, NOW, crash("crawl")), ("audit", ["crawl"], []))
        both = crash("crawl"); both["crashes"]["audit"] = both["crashes"]["crawl"]
        inp["identify"] = {"refreshed": iso(60)}
        self.assertEqual(ci._next_work(inp, NOW, both), ("identify", ["crawl", "audit"], []))
        # nothing published: a parked first crawl leaves nothing else to do
        self.assertEqual(ci._next_work(dict(inp, manifest=None), NOW, crash("crawl"))[0], "none")
        # a job kind _around() has no line for ends the search instead of looping
        with mock.patch.object(ci, "decide_from", lambda inp, now=None: "lookup"):
            self.assertEqual(ci._next_work(inp, NOW, crash("lookup")), ("none", ["lookup"], []))
        self.assertIsNone(health.stepped_over(crash("crawl"), "crawl", NOW + timedelta(hours=health.RETRY_HOURS)))

    def test_walmart_refusing_the_key_is_recorded_said_once_and_retried_every_six_hours(self):
        from crawler import health
        self.write("state/run.json", state("crawling"))
        self.write("sizing.json", sizing(1, depts=self.sized))
        self.write("build/published/manifest.json", manifest(5)); self.write("audit/latest.json", {"checked": iso(0)})
        self.write("identify/latest.json", {"refreshed": iso(40)})
        pub = self.root / "build" / "published"
        self.store.write_jsonl_gz(pub / "items.jsonl.gz", [{"id": 1, "price": 2.5}])
        live = (pub / "items.jsonl.gz").read_bytes(), (pub / "manifest.json").read_bytes()
        def refused(budget, wm=None):
            raise RuntimeError("HTTP 401 for /paginated/items?category=976759: {\"details\": \"consumer id\"}")
        with mock.patch.object(self.crawl, "run", refused):
            o, _ = self.run_plan("--plan", "continue")           # not a failed run: it ends well and says what only the owner can fix
        self.assertEqual(o["alert"], "walmart-key"); self.assertEqual(o["alert_title"], "Walmart refuses the key")
        body = self.body(o)
        self.assertTrue(body.startswith("**This one needs you (")); self.assertIn("walmart.io", body); self.assertIn("HTTP 401", body)
        self.assertNotIn("crashes", self.health(), "a refused key is not a crash of the crawl")
        self.assertEqual(self.read("state/run.json")["status"], "crawling", "the crawl goes on from where it was")
        # meanwhile: no Walmart call, the job that needs none runs, and the published list is exactly as it was
        with mock.patch.object(self.crawl, "run", side_effect=AssertionError("Walmart is not called while the key is refused")):
            o, text = self.run_plan("--plan", "peek")
            self.assertEqual(o["work"], "identify"); self.assertEqual(o["alert"], "walmart-key"); self.assertIn("crawl waits", text)
            self.assertEqual(self.body(o), body, "the same words: one issue, no comment every 30 minutes")
            o, _ = self.run_plan("--plan", "continue")
            self.assertEqual(o["work"], "identify"); self.assertEqual(self.fetched, [True]); self.assertEqual(o["alert"], "walmart-key")
        self.assertEqual(((pub / "items.jsonl.gz").read_bytes(), (pub / "manifest.json").read_bytes()), live)
        self.assertEqual(self.wm.calls, 0)
        # six hours on one call tries again; the key is back, the crawl goes on and the issue closes
        later = NOW + timedelta(hours=health.RETRY_HOURS, minutes=1)
        with mock.patch.object(ci, "utcnow", lambda: later), mock.patch.object(self.crawl, "run", lambda budget, wm=None: "budget"), \
             mock.patch.object(ci, "_METER", types.SimpleNamespace(spent=30, kind="crawl", save=lambda: None)):
            o, _ = self.run_plan("--plan", "continue")
        self.assertEqual(o["work"], "crawl"); self.assertEqual(o["alert"], "none"); self.assertIn("walmart-key", o["resolve"].split(","))
        self.assertNotIn("walmart", self.health())

    def test_a_live_check_walmart_refused_is_the_key_s_matter_and_a_refused_review_key_is_not(self):
        held = lambda live, review: {**gates("hold", ci.config_hash()), "transient": True,
                                     "gates": {"live_match": {"pass": False, "detail": live}, "sample_review": {"pass": False, "detail": review}}}
        def finish(g):
            self.write("state/run.json", state("built", run_id="run-2"))
            self.candidate(); self.write("build/candidate/gates.json", g)
            with mock.patch.object(self.qa, "finalize", lambda: "hold", create=True):
                return self.run_plan("--plan", "finish")[0]
        # Anthropic's 401 is in the review gate's words: it must never make the Walmart jobs wait
        o = finish(held("92.0% of 500 sampled prices within 5%", "review error: HTTP 401 for /v1/messages: invalid x-api-key (transient)"))
        self.assertNotIn("walmart", self.health()); self.assertNotEqual(o["alert"], "walmart-key")
        o = finish(held("live check unavailable after 0/500 rows: RuntimeError: HTTP 403 for /items?ids=1: forbidden", "passed"))
        self.assertIn("HTTP 403 for /items", self.health()["walmart"]["refused"]["error"])
        self.assertEqual(o["alert"], "walmart-key", "the first hold of a run opens no [gates-hold], so the key's issue is the one said")
        self.assertTrue(self.store.jsonl_exists(self.root / "build" / "candidate" / "items.jsonl.gz"), "the candidate is kept for the re-check")

    def test_a_publish_removes_the_candidate_copy_and_the_raw_pages_it_was_built_from(self):
        self.write("state/run.json", state("crawled", run_id="run-9"))
        self.candidate(); self.write("build/candidate/stats.json", {"run_id": "run-9", "items": 1})
        raw = self.root / "raw" / "run-9" / "976759"; raw.mkdir(parents=True); (raw / "part-0001.jsonl.gz").write_bytes(b"0" * 4000)
        def publish(approve=False):
            shutil.copytree(self.root / "build" / "candidate", self.root / "build" / "published", dirs_exist_ok=True)
            self.write("build/published/manifest.json", {"version": "run-9", "items": 1, "published": iso(0)})
            self.write("state/run.json", state("published", run_id="run-9")); return True
        with mock.patch.object(self.process, "build", lambda: None), mock.patch.object(self.qa, "check", lambda wm=None: "ready"), \
             mock.patch.object(self.qa, "publish", publish):
            o, _ = self.run_plan("--plan", "continue")
        self.assertEqual(o["alert"], "none")
        self.assertFalse((self.root / "raw" / "run-9").exists()); self.assertFalse(self.store.jsonl_exists(self.root / "build" / "candidate" / "items.jsonl.gz"))
        self.assertTrue((self.root / "build" / "candidate" / "report.md").exists())
        self.assertEqual(list(self.store.iter_jsonl_gz(self.root / "build" / "published" / "items.jsonl.gz")), [{"id": 1}])
        self.assertIn("MB removed", Path(os.environ["GITHUB_STEP_SUMMARY"]).read_text())
        self.assertNotEqual(ci.decide_from(ci.inputs(), NOW), "recheck", "a published run is never re-checked, so nothing misses the files")

    def test_a_department_the_audit_found_drifted_is_crawled_again_inside_the_limits(self):
        scope = [{"name": "Food", "consumable": True}, {"name": "Toys", "consumable": False}]
        man = {**manifest(10), "departments": {"Food": {"crawled": iso(10)}, "Toys": {"crawled": iso(10)}}}
        cfg = ci.schedule()
        self.assertEqual(ci.due_departments(man, {}, cfg, scope, NOW), ([], False), "ten days old, 30-day interval")
        asked = {"recrawl": {"Food": {"since": iso(1), "close_rate": 0.7, "found": 40}}}
        self.assertEqual(ci.due_departments(man, asked, cfg, scope, NOW), (["Food"], False))
        self.assertEqual(ci.decide(state("published"), man, sizing(1), {"checked": iso(1)}, None, cfg, NOW, cadence=asked, scope=scope),
                         "start-refresh")
        # never more often than refresh.min_days, and a request older than the department's last crawl is spent
        young = {**man, "departments": {"Food": {"crawled": iso(3)}, "Toys": {"crawled": iso(10)}}}
        self.assertEqual(ci.due_departments(young, asked, cfg, scope, NOW)[0], [])
        old = {"recrawl": {"Food": {"since": iso(12)}}}
        self.assertEqual(ci.due_departments(man, old, cfg, scope, NOW)[0], [])
        # a department the gates hold is left alone all the same
        self.assertEqual(ci.due_departments(man, asked, cfg, scope, NOW, held={"Food": 2.0})[0], [])


class NobodyIsNeeded(PlanBase):
    """For every alert kind that needs the owner personally (crawler/alerts.py OWNER_KINDS): while the issue is open the
    app keeps the last published price list untouched and the rest of the pipeline goes on."""

    def setUp(self):
        super().setUp()
        p = mock.patch.object(ci.identify, "match", lambda: None); p.start(); self.addCleanup(p.stop)   # no product list in a test
        self.pub = self.root / "build" / "published"
        self.store.write_jsonl_gz(self.pub / "items.jsonl.gz", [{"id": 1, "price": 2.5}])
        self.write("build/published/manifest.json", {**manifest(3), "items": 1})
        self.live = self.snapshot()

    def snapshot(self):
        return {p.name: p.read_bytes() for p in sorted(self.pub.iterdir())}

    def test_the_review_cannot_run_for_want_of_a_key_or_credits(self):
        # [review-credits], [review-key-missing], [review-key-invalid]
        for verdict, key in (({"status": "error", "error_kind": "credits", "reason": "HTTP 402"}, "review-credits"),
                             ({"status": "skipped", "reason": "ANTHROPIC_API_KEY missing"}, "review-key-missing"),
                             ({"status": "error", "error_kind": "auth", "reason": "HTTP 401"}, "review-key-invalid")):
            self.assertTrue(alerts.needs_owner(key))
            self.write("state/run.json", state("built", run_id="run-2", departments=[{"id": "1", "name": "Toys", "status": "done"}]))
            self.candidate("# report\n"); self.write("build/candidate/review-verdict.json", verdict)
            with mock.patch.object(self.qa, "finalize", lambda: "hold", create=True):
                o, _ = self.run_plan("--plan", "finish")
            self.assertEqual(o["alert"], key); self.assertEqual(self.snapshot(), self.live, key)
        # the hold stops nothing: with the review still unavailable the audit, the identification data and the store
        # prices come up as before, and departments that are due are crawled
        held = dict(ci.inputs(), gates={**gates("hold", ci.config_hash()), "transient": True, "checked": iso(0)},
                    state=state("needs_review", run_id="run-2", departments=[{"id": "1", "name": "Toys", "status": "done"}]))
        self.assertEqual(ci.decide_from(dict(held, audit=None), NOW), "audit")
        self.assertEqual(ci.decide_from(dict(held, audit={"checked": iso(0)}, identify=None), NOW), "identify")
        old = {**manifest(3), "departments": {d["name"]: {"crawled": iso(31)} for d in ci._scope()}}
        self.assertEqual(ci.decide_from(dict(held, manifest=old, audit={"checked": iso(0)}), NOW), "start-refresh",
                         "every department but the held one is crawled when due")
        # and the held candidate itself publishes without the review after the grace (the owner's value: 21 days)
        self.assertEqual(self.qa.gates_config()["sample_review"]["unavailable_grace_days"], 21)

    def test_walmart_refuses_the_key_or_the_key_is_missing(self):
        # [walmart-key]
        self.assertTrue(alerts.needs_owner("walmart-key"))
        self.write("state/run.json", state("published")); self.write("identify/latest.json", {"refreshed": iso(40)})
        self.write("state/health.json", {"walmart": {"refused": {"since": iso(0.1), "last": iso(0.01), "error": "HTTP 403 for /items"}}})
        for env in ({}, {"WM_CONSUMER_ID": "", "WM_PRIVATE_KEY": ""}):
            self.fetched.clear(); self.write("identify/latest.json", {"refreshed": iso(40)})
            with mock.patch.dict(os.environ, env), mock.patch.object(ci, "_wm", side_effect=AssertionError("Walmart is not called")):
                o, _ = self.run_plan("--plan", "continue")
            self.assertEqual(o["alert"], "walmart-key"); self.assertEqual(o["work"], "identify"); self.assertEqual(self.fetched, [True])
            self.assertEqual(self.snapshot(), self.live)

    def test_cloudflares_token_is_missing_or_rejected(self):
        # [cloudflare-token] is raised by deploy-app.yml: the deploy step fails before anything is uploaded, so the live
        # site keeps its build; the pipeline workflow does not use Cloudflare's token at all and goes on as before
        self.assertTrue(alerts.needs_owner("cloudflare-token"))
        text = lambda n: (REPO / ".github" / "workflows" / n).read_text()
        self.assertNotIn("CLOUDFLARE", text("pipeline.yml"))
        deploy = text("deploy-app.yml")
        self.assertLess(deploy.index("token=bad"), deploy.index("npx --yes wrangler@4 deploy"), "a missing token ends the step before wrangler runs")
        self.assertIn("key: cloudflare-token", deploy)

    def test_every_owner_kind_has_a_test_here(self):
        covered = {"review-credits", "review-key-missing", "review-key-invalid", "walmart-key", "cloudflare-token"}
        self.assertEqual(set(alerts.OWNER_KINDS), covered, "a new owner kind needs its own proof that the app keeps working")


class LiveState(PlanBase):
    """Resuming from the real state/run.json of the crawl in progress (tests/fixtures/run-live.json, refreshed from the
    data-store branch before each merge). The scope in data/categories.json applies to it: a department no longer listed is
    dropped, the one in progress included (its cursor is never requested again); a split one restarts as its child nodes;
    a split one whose child list narrowed keeps the remaining units and loses the others' pages; every other finished
    department is untouched. While the department in progress is still in scope, the crawl resumes at its saved cursor."""

    def setUp(self):
        super().setUp()
        self.live = live_state()
        self.dept = next(d for d in self.live["departments"] if d["status"] == "crawling")
        cfg = {d["id"]: d for d in self.store.config()["departments"]}
        self.cfg = cfg
        self.in_scope = self.dept["id"] in cfg
        self.dropped = [d for d in self.live["departments"] if d["id"] not in cfg and d["status"] != "done"]
        self.split = [d for d in self.live["departments"] if cfg.get(d["id"], {}).get("split") and not d.get("units")]
        self.units = [u["id"] for d in self.split for u in cfg[d["id"]]["split"]]
        self.narrowed = [d for d in self.live["departments"] if d.get("units") and d["id"] in cfg
                         and [u["id"] for u in d["units"]] != [str(u["id"]) for u in cfg[d["id"]].get("split") or []]]
        self.pending = [d for d in self.live["departments"] if d["status"] == "pending" and d["id"] in cfg
                        and not cfg[d["id"]].get("split")]
        self.cursor = self.dept["next"]
        self.write("state/run.json", self.live)
        for d in self.split:   # raw pages of the cut-short crawl, discarded when the department restarts split
            self.store.write_jsonl_gz(self.root / "raw" / self.live["run_id"] / d["id"] / "part-0001.jsonl.gz", [{"itemId": 1}])
        for d in self.narrowed:   # raw pages of every child node: the removed nodes' pages go, the kept nodes' stay
            for u in d["units"]:
                self.store.write_jsonl_gz(self.root / "raw" / self.live["run_id"] / d["id"] / u["id"] / "part-0001.jsonl.gz",
                                          [{"itemId": 1}])
        self.wm = LiveWM(self.cursor, self.dept["pages"] + 1)
        self.first_pages = {f"/paginated/items?category={d}&soldByWmt=true" for d in self.sized
                            if not cfg.get(d, {}).get("split")}
        # Walmart calls a resumed run makes after sizing: the saved cursor's page and one continuation check (only while
        # the department in progress is still in scope), then one first page per pending department and per new child node
        self.crawl_calls = (2 if self.in_scope else 0) + len(self.pending) + len(self.units)

    def assert_resumed(self, o):
        st = self.read("state/run.json")
        self.assertEqual(st["status"], "crawled"); self.assertEqual(st["run_id"], self.live["run_id"])
        before = {d["id"]: d for d in self.live["departments"]}
        split = {d["id"] for d in self.split}; narrowed = {d["id"] for d in self.narrowed}
        for d in st["departments"]:
            if before[d["id"]]["status"] == "done" and d["id"] not in split and d["id"] not in narrowed:
                self.assertEqual(d, before[d["id"]], f"{d['name']} was finished and must be untouched")
        cur = next(d for d in st["departments"] if d["id"] == self.dept["id"])
        if self.in_scope:
            self.assertEqual(cur["status"], "done"); self.assertIsNone(cur["next"])
            self.assertEqual(cur["pages"], self.dept["pages"] + 1); self.assertEqual(cur["items"], self.dept["items"] + 200)
            self.assertEqual(cur["parts"], self.dept["parts"] + 1)
            part = self.root / "raw" / self.live["run_id"] / self.dept["id"] / f"part-{self.dept['parts'] + 1:04d}.jsonl.gz"
            rows = list(self.store.iter_jsonl_gz(part))
            self.assertEqual(len(rows), 200); self.assertEqual(rows[0]["itemId"], 9_000_000)
            self.assertEqual(len(self.wm.continuations), 1)                # one check that the early end is real
        else:
            self.assertEqual((cur["status"], cur["next"]), ("dropped", None), "the department in progress left the scope")
            self.assertFalse(any(f"category={self.dept['id']}&" in p for p in self.wm.paths),
                             "a dropped department is never requested again, not even from its saved cursor")
            self.assertEqual(self.wm.continuations, [])
        for d in st["departments"]:
            if d["id"] in {x["id"] for x in self.dropped}:
                self.assertEqual((d["status"], d["next"]), ("dropped", None), d["name"])
            elif d["id"] in split:
                self.assertEqual([u["id"] for u in d["units"]], [u for u in self.units if u.startswith(d["id"] + "_")])
                self.assertTrue(all(u["status"] == "done" and u["pages"] == 1 for u in d["units"]), d["name"])
                self.assertEqual((d["status"], d["pages"], d["total_pages"]), ("done", len(d["units"]), len(d["units"])))
                raw = self.root / "raw" / self.live["run_id"] / d["id"]
                self.assertFalse((raw / "part-0001.jsonl.gz").exists(), "the cut-short pages are gone")
                self.assertEqual(sorted(p.parent.name for p in raw.rglob("part-*.jsonl.gz")), sorted(u["id"] for u in d["units"]))
            elif d["id"] in narrowed:
                want = [str(u["id"]) for u in self.cfg[d["id"]]["split"]]
                self.assertEqual([u["id"] for u in d["units"]], want, d["name"])
                for u in before[d["id"]]["units"]:
                    raw = self.root / "raw" / self.live["run_id"] / d["id"] / u["id"] / "part-0001.jsonl.gz"
                    self.assertEqual(raw.exists(), u["id"] in want, f"{d['name']} / {u['name']}: pages kept only for kept nodes")
                    if u["id"] in want:
                        self.assertEqual(next(x for x in d["units"] if x["id"] == u["id"]), u, "a kept node is untouched")
                self.assertEqual((d["status"], d["pages"], d["items"]),
                                 ("done", sum(u["pages"] for u in d["units"]), sum(u["items"] for u in d["units"])))
            else:
                self.assertEqual(d["status"], "done", d["name"])
        self.assertEqual(st["calls"], self.live["calls"] + self.wm.calls); self.assertEqual(st.get("throttled_runs", 0), 0)
        self.assertEqual(o["next"], "continue"); self.assertEqual(o["alert"], "none")
        self.assertIn("crawl-truncated", o["resolve"].split(","))
        for gone in ("3920", "91083"):                                      # Books and Auto & Tires are never requested
            self.assertNotIn(f"category={gone}&", " ".join(self.wm.paths))

    def test_live_state_matches_the_case_this_change_was_made_for(self):
        self.assertEqual(self.dept["name"], "Sports & Outdoors"); self.assertFalse(self.in_scope)
        self.assertEqual({d["name"] for d in self.dropped}, {"Books", "Auto & Tires", "Sports & Outdoors"})
        self.assertEqual(self.split, []); self.assertEqual([d["name"] for d in self.narrowed], ["Home Improvement"])
        self.assertEqual(self.pending, [])

    def test_continue_without_sizing_sizes_then_resumes_at_the_saved_cursor(self):
        o, _ = self.run_plan("--plan", "continue", "--budget-min", "5")
        self.assertEqual(o["work"], "size")
        n = self.size_calls
        self.assertEqual(set(self.wm.paths[:n]), self.first_pages)             # one sizing call per department or node first
        if self.in_scope:
            self.assertEqual(self.wm.paths[n], self.cursor)                    # then the crawl resumes exactly where it stopped
        siz = self.read("sizing.json")
        self.assertEqual(set(siz), set(self.sized))
        if self.in_scope:
            self.assertEqual(siz[self.dept["id"]]["total_pages"], 1)
        else:
            self.assertNotIn(self.dept["id"], siz, "a dropped department is not sized either")
        self.assertEqual(siz["4044"]["total_pages"], 5); self.assertEqual(len(siz["4044"]["units"]), 5)
        self.assertEqual(siz["1072864"]["total_pages"], 2); self.assertEqual(len(siz["1072864"]["units"]), 2)
        self.assert_resumed(o)
        self.assertEqual(self.wm.calls, n + self.crawl_calls)

    def test_continue_with_sizing_resumes_at_the_saved_cursor_first(self):
        self.write("sizing.json", sizing(1, depts=self.sized))
        o, _ = self.run_plan("--plan", "continue", "--budget-min", "5")
        self.assertEqual(o["work"], "crawl")
        if self.in_scope:
            self.assertEqual(self.wm.paths[0], self.cursor)
        self.assertEqual(self.read("sizing.json"), sizing(1, depts=self.sized))  # untouched
        self.assert_resumed(o)
        self.assertEqual(self.wm.calls, self.crawl_calls)

    def test_peek_on_the_live_state(self):
        self.assertEqual(self.run_plan("--plan", "peek")[0]["work"], "size")
        self.write("sizing.json", sizing(1, depts=self.sized))
        o, text = self.run_plan("--plan", "peek")
        self.assertEqual(o["work"], "crawl"); self.assertIn("work=crawl", text); self.assertEqual(o["alert"], "none")
        self.assertEqual(self.wm.calls, 0)

    def test_manual_full_plan_resumes_the_live_crawl_instead_of_restarting(self):
        self.write("sizing.json", sizing(1, depts=self.sized))
        o, _ = self.run_plan("--plan", "full", "--budget-min", "5")
        if self.in_scope:
            self.assertEqual(self.wm.paths[0], self.cursor)
        self.assert_resumed(o)
        self.assertEqual(self.wm.calls, self.crawl_calls)

    def test_the_next_continue_builds_the_finished_crawl(self):
        """After the scope edit finishes the crawl, decide() moves straight on to the build."""
        self.write("sizing.json", sizing(1, depts=self.sized))
        self.run_plan("--plan", "continue", "--budget-min", "5")
        self.assertEqual(self.run_plan("--plan", "peek")[0]["work"], "build")

class Lookup(PlanBase):
    """The daily lookup of barcodes the app found nowhere (crawler/lookup.py): the last job, once a day."""

    def setUp(self):
        super().setUp()
        (self.root / "lookup" / "latest.json").unlink()            # never run, unless a test writes it

    def fresh(self, **over):
        files = {"state/run.json": state("published"), "build/published/manifest.json": manifest(1), "audit/latest.json": {"checked": iso(1)},
                 "identify/latest.json": {"refreshed": iso(1)}, "store_prices/latest.json": STORE_FRESH, **over}
        for rel, obj in files.items():
            self.write(rel, obj)

    def test_it_is_the_last_kind_before_none_and_needs_the_setting(self):
        cfg = {**CFG, "lookup": {"every_hours": 24}}
        fresh = dict(audit={"checked": iso(1)}, identify={"refreshed": iso(1)})
        d = lambda **k: ci.decide(state("published"), manifest(1), sizing(1), k.get("audit", fresh["audit"]), None, k.get("cfg", cfg), NOW, current_hash=HASH,
                                  identify_latest=fresh["identify"], departments=DEPTS, store_latest=k.get("store", STORE_FRESH), lookup_latest=k.get("lookup"))
        self.assertEqual(d(), "lookup", "never run: due")
        self.assertEqual(d(lookup={"checked": iso(0.5), "status": "ok"}), "none")
        self.assertEqual(d(lookup={"checked": iso(1.01), "status": "ok"}), "lookup")
        self.assertEqual(d(lookup={"checked": iso(0.2), "status": "waiting"}), "lookup", "barcodes left waiting: again after a few hours")
        self.assertEqual(d(lookup={"checked": iso(0.1), "status": "waiting"}), "none")
        self.assertEqual(d(audit=None), "audit"); self.assertEqual(d(store={"due": 5}), "store", "every other job comes first")
        self.assertEqual(d(cfg=CFG), "none", "without a lookup block in data/schedule.json the job does not exist")
        self.assertEqual(ci.decide(state("published"), None, sizing(1), None, None, cfg, NOW, current_hash=HASH, departments=DEPTS), "start-full")
        self.assertIsInstance(ci.schedule().get("lookup"), dict, "data/schedule.json carries the block")
        self.assertIn("lookup", ci.PLANS)

    def test_the_peek_and_the_run_do_it_once_a_day(self):
        from crawler import lookup
        self.fresh()
        self.assertEqual(self.run_plan("--plan", "peek")[0]["work"], "lookup")
        with mock.patch.object(lookup, "OUT", self.root / "lookup"), mock.patch.dict(os.environ, {"LIVE_CHECK_URL": ""}):
            o, _ = self.run_plan("--plan", "continue")
        self.assertEqual(o["work"], "lookup"); self.assertEqual(o["alert"], "none"); self.assertEqual(o["next"], "")
        latest = self.read("lookup/latest.json")
        self.assertEqual((latest["status"], latest["checked"]), ("no worker address", NOW.isoformat(timespec="seconds")))
        self.assertIn("barcode lookup", (self.tmp / "summary.md").read_text())
        self.assertEqual(self.wm.calls, 0)
        self.assertEqual(self.run_plan("--plan", "peek")[0]["work"], "none", "done for today")

    def test_its_walmart_calls_are_counted_as_lookup_inside_its_allowance(self):
        from crawler import lookup, quota
        self.fresh()
        seen = {}

        def fake_run(wm_factory, cfg, now, walmart_room=None, want=None):
            seen["room"] = walmart_room(); seen["cfg"] = cfg
            wm = wm_factory()
            seen["kind"] = ci._meter().kind
            want(3)
            res = {"checked": now.isoformat(timespec="seconds"), "status": "waiting"}
            self.write("lookup/latest.json", res)
            return res
        meter = quota.Meter(clock=lambda: NOW)
        self.wm.meter = meter
        with mock.patch.object(lookup, "run", fake_run), mock.patch.object(ci, "_METER", meter):
            self.run_plan("--plan", "lookup")
        self.assertEqual((seen["room"], seen["kind"]), (200, "lookup")); self.assertEqual(seen["cfg"]["every_hours"], 24)
        self.assertEqual(self.read("state/calls.json")["lookup_wants"], 3, "the ledger says how many calls wait, for the next crawl to leave room")

    def test_it_takes_the_turn_of_a_job_that_waits_for_walmarts_limit(self):
        from crawler import lookup
        self.fresh(**{"store_prices/latest.json": {"store_id": "2266", "due": 900}})          # store prices are due
        self.write("state/calls.json", {"hours": {NOW.strftime("%Y-%m-%dT%H"): {"store": 4500}}})
        o, text = self.run_plan("--plan", "peek")
        self.assertEqual(o["work"], "lookup"); self.assertIn("work=store waits: Walmart call limit", text)
        with mock.patch.object(lookup, "OUT", self.root / "lookup"), mock.patch.dict(os.environ, {"LIVE_CHECK_URL": ""}):
            o, _ = self.run_plan("--plan", "continue")
        self.assertEqual(o["work"], "lookup"); self.assertIn("store needs room", (self.tmp / "summary.md").read_text())
        o, text = self.run_plan("--plan", "peek")
        self.assertEqual(o["work"], "none", "the lookup ran: the waiting job waits on"); self.assertIn("work=store waits", text)

    def test_a_lookup_that_crashed_twice_is_stepped_over_and_takes_nobodys_turn(self):
        from crawler import health, quota
        self.assertIn("lookup", health.WALMART_JOBS); self.assertIn("lookup", quota.WALMART_JOBS)
        self.fresh()
        crashes = {"crashes": {"lookup": {"count": 2, "first": iso(1), "last": iso(0.01), "error": "x"}}}
        inp = ci.inputs()
        self.assertEqual(ci._next_work(inp, NOW, {}), ("lookup", [], []))
        self.assertEqual(ci._next_work(inp, NOW, crashes), ("none", ["lookup"], []), "its input reads as done: what comes after it is next")
        self.assertTrue(ci._lookup_turn(inp, NOW, {})); self.assertFalse(ci._lookup_turn(inp, NOW, crashes))
        # the same from the outside: store prices wait for the limit, and the crashed lookup does not take their turn
        self.write("store_prices/latest.json", {"store_id": "2266", "due": 900})
        self.write("state/calls.json", {"hours": {NOW.strftime("%Y-%m-%dT%H"): {"store": 4500}}})
        self.write("state/health.json", crashes)
        o, text = self.run_plan("--plan", "peek")
        self.assertEqual(o["work"], "none"); self.assertIn("work=store waits", text)

    def test_a_full_ledger_does_not_keep_the_lookup_from_starting(self):
        from crawler import quota
        cfg = quota.config()
        self.assertEqual(quota.need("lookup", cfg), 0, "it has its own allowance and lets the barcodes wait by itself")
        self.assertIsNone(quota.blocked("lookup", {NOW.strftime("%Y-%m-%dT%H"): {"crawl": 4500}}, cfg, NOW))
        self.assertIsNotNone(quota.blocked("store", {NOW.strftime("%Y-%m-%dT%H"): {"crawl": 4500}}, cfg, NOW))

    def test_a_key_walmart_refuses_during_the_lookup_is_remembered_and_the_lookup_waits(self):
        from crawler import health, lookup, quota
        self.fresh()

        def refused_run(wm_factory, cfg, now, walmart_room=None, want=None):
            wm_factory(); ci._meter().spend()                                     # one call was made, and refused
            res = {"checked": now.isoformat(timespec="seconds"), "status": "waiting", "walmart_error": "RuntimeError: HTTP 401 for /items?upc=1: unauthorized"}
            self.write("lookup/latest.json", res)
            return res
        meter = quota.Meter(clock=lambda: NOW)
        with mock.patch.object(lookup, "run", refused_run), mock.patch.object(ci, "_METER", meter):
            o, _ = self.run_plan("--plan", "continue")
        self.assertEqual(o["work"], "lookup")
        self.assertIn("HTTP 401", self.health()["walmart"]["refused"]["error"], "not taken for a run in which Walmart answered")
        self.assertEqual(o["alert"], "walmart-key")
        later = NOW + timedelta(hours=4)                                          # due again after 3 hours, but the key is refused
        with mock.patch.object(ci, "utcnow", lambda: later):
            o, text = self.run_plan("--plan", "peek")
        self.assertEqual(o["work"], "none"); self.assertIn("lookup waits: Walmart refuses the key", text)


class CallLimit(PlanBase):
    """Walmart's daily call limit (crawler/quota.py): a job waits for room, nothing is chained, nothing fails."""

    def full_ledger(self, n=4500):
        self.write("state/calls.json", {"hours": {NOW.strftime("%Y-%m-%dT%H"): {"crawl": n}}})

    def test_a_crawl_does_not_go_on_while_the_last_24_hours_are_full(self):
        self.write("state/run.json", state("crawling", calls=4500))
        self.write("sizing.json", sizing(1, depts=self.sized))
        self.full_ledger()
        ran = []
        with mock.patch.object(self.crawl, "run", lambda budget, wm=None: ran.append(1) or "budget"):
            o, _ = self.run_plan("--plan", "continue")
            self.assertEqual(ran, [], "no Walmart call is made"); self.assertEqual(o["work"], "crawl")
            self.assertEqual(o["next"], "", "nothing is chained: the schedule looks again")
            self.assertEqual(o["alert"], "none")
            text = (self.tmp / "summary.md").read_text()
            self.assertIn("Walmart call limit: 4500 of 4500 calls used in the last 24 hours", text)
            self.assertIn("5000 a day allowed, 500 kept for the app's live check", text)
            self.full_ledger(4200)                                       # room for 300: the crawl goes on
            o, _ = self.run_plan("--plan", "continue")
            self.assertEqual(ran, [1]); self.assertEqual(o["next"], "continue")

    def paused(self, *depts):
        return state("crawling", calls=4500, plan="full", departments=[
            {"id": str(i), "name": n, "status": st, "pages": pg, "items": pg * 10, "next": nx, "parts": 0, "total_pages": None}
            for i, (n, st, pg, nx) in enumerate(depts, 1)])

    def test_stale_prices_and_a_crawl_paused_between_departments_the_finished_ones_are_published_first(self):
        # 2026-12-22: prices 62 days old, seven departments crawled, eight not begun, and four more days of crawling
        # under the limit before anything would have been published
        self.write("build/published/manifest.json", manifest(days_ago=62))
        self.write("state/run.json", self.paused(("Food", "done", 1593, None), ("Baby", "done", 899, None),
                                                 ("Pets", "pending", 0, None), ("Toys", "pending", 0, None)))
        self.write("sizing.json", sizing(1, depts=self.sized))
        self.full_ledger()
        o, text = self.run_plan("--plan", "peek")
        self.assertEqual(o["work"], "crawl", "the peek asks for the run although no call can be made")
        ran = []
        with mock.patch.object(self.crawl, "run", lambda budget, wm=None: ran.append(1) or "budget"):
            o, _ = self.run_plan("--plan", "continue")
        self.assertEqual(ran, [], "no Walmart call is made")
        st = json.loads((self.store.ROOT / "state/run.json").read_text())
        self.assertEqual((st["status"], st["plan"], st["plan_was"]), ("crawled", "refresh", "full"))
        self.assertEqual([d["name"] for d in st["departments"]], ["Food", "Baby"])
        self.assertEqual(st["deferred"], ["Pets", "Toys"])
        self.assertIn("Publishing what is finished first", (self.tmp / "summary.md").read_text())
        o, text = self.run_plan("--plan", "peek")                       # next: the build, which waits for its own room
        self.assertEqual(o["work"], "none"); self.assertIn("work=build waits", text)

    def test_one_departments_publish_does_not_hide_how_old_the_others_are(self):
        # 2026-12-24: Pets alone was published on the 23rd, so the list was "one day old" and the rule was off for the
        # whole crawl, while Food (72 days) and four more finished departments waited for nine others, days away
        man = manifest(days_ago=1)
        man.update(full_published=iso(72), departments={"Pets": {"crawled": iso(1)}, "Beauty": {"crawled": iso(64)}})
        self.write("build/published/manifest.json", man)
        self.write("state/run.json", self.paused(("Food", "done", 1593, None), ("Beauty", "done", 1040, None), ("Baby", "pending", 0, None)))
        self.write("sizing.json", sizing(1, depts=self.sized))
        self.full_ledger()
        o, _ = self.run_plan("--plan", "peek")
        self.assertEqual(o["work"], "crawl")
        self.run_plan("--plan", "continue")
        st = json.loads((self.store.ROOT / "state/run.json").read_text())
        self.assertEqual((st["status"], [d["name"] for d in st["departments"]], st["deferred"]), ("crawled", ["Food", "Beauty"], ["Baby"]))
        # the age is that of the departments the crawl has finished: fresh ones are not published again for an old one
        st0 = self.paused(("Pets", "done", 700, None), ("Baby", "pending", 0, None))
        self.assertEqual(ci.finished_first(st0, man, {"stale_days": 45}, NOW), [], "Pets is a day old; Baby is not crawled yet")
        self.assertEqual(ci.published_price_age(man, "Food", NOW), 72); self.assertEqual(ci.published_price_age(man, "Pets", NOW), 1)
        self.assertIsNone(ci.published_price_age(None, "Food", NOW))
        self.assertEqual(ci.finished_first(self.paused(("New", "done", 5, None), ("Baby", "pending", 0, None)), None, {}, NOW), ["Baby"],
                         "no published list: nothing is fresh")

    def test_a_crawl_that_is_catching_up_ends_at_a_department_boundary_without_waiting_for_a_pause_to_fall_there(self):
        # under a 24-hour window the crawl stops inside a department nearly every time, so "paused between two
        # departments" was luck. Between two departments the crawl now asks; about twice a day is the most it publishes
        man = manifest(published=(NOW - timedelta(hours=13)).isoformat())
        man.update(full_published=iso(72), departments={"Pets": {"crawled": iso(1)}})
        st = self.paused(("Food", "done", 1593, None), ("Baby", "pending", 0, None))
        cfg = {"stale_days": 45, "finished_first_hours": 12}
        self.assertEqual(ci.finished_first(st, man, cfg, NOW, paused=False), ["Baby"])
        man["published"] = (NOW - timedelta(hours=11)).isoformat()
        self.assertEqual(ci.finished_first(st, man, cfg, NOW, paused=False), [], "a list went out eleven hours ago: the crawl goes on")
        self.assertEqual(ci.finished_first(st, man, cfg, NOW), ["Baby"], "paused at the limit there, nothing is gained by waiting")
        man["published"] = (NOW - timedelta(hours=13)).isoformat()
        young = dict(st, started=(NOW - timedelta(hours=3)).isoformat())
        self.assertEqual(ci.finished_first(young, man, cfg, NOW, paused=False), [], "nor three hours into a crawl (a held build published nothing)")
        mixed = self.paused(("Pets", "done", 700, None), ("Food", "done", 1593, None), ("Baby", "pending", 0, None))
        self.assertEqual(ci.finished_first(mixed, man, cfg, NOW, paused=False), ["Baby"], "one finished department with old prices is enough")
        self.write("build/published/manifest.json", man)
        self.write("state/run.json", st)
        self.write("sizing.json", sizing(1, depts=self.sized))
        asked = []

        def crawl_run(budget, wm=None):
            asked.append(self.crawl.ASK_BETWEEN(json.loads((self.store.ROOT / "state/run.json").read_text())))
            return "boundary" if asked[-1] else "budget"
        with mock.patch.object(self.crawl, "run", crawl_run):
            o, _ = self.run_plan("--plan", "continue")
        self.assertEqual(asked, [True]); self.assertEqual(o["next"], "continue", "the build follows at once")
        self.assertIsNone(self.crawl.ASK_BETWEEN, "the question is asked for the length of that run only")
        got = json.loads((self.store.ROOT / "state/run.json").read_text())
        self.assertEqual((got["status"], [d["name"] for d in got["departments"]], got["deferred"]), ("crawled", ["Food"], ["Baby"]))
        self.assertIn("between two departments, so this run ends with the departments it has finished", (self.tmp / "summary.md").read_text())
        self.assertEqual(json.loads((REPO / "data" / "schedule.json").read_text())["finished_first_hours"], 12)
        # a list that went out two hours ago: the running crawl is told to go on, and a stop there closes nothing
        man["published"] = (NOW - timedelta(hours=2)).isoformat()
        self.write("build/published/manifest.json", man)
        self.write("state/run.json", st)
        for answer in ("budget", "boundary"):
            asked.clear()
            with mock.patch.object(self.crawl, "run", lambda budget, wm=None, answer=answer: crawl_run(budget) and answer or answer):
                o, _ = self.run_plan("--plan", "continue")
            self.assertEqual(asked, [False], answer)
            self.assertEqual(json.loads((self.store.ROOT / "state/run.json").read_text())["status"], "crawling", answer)
            self.assertEqual(o["next"], "continue" if answer == "budget" else "", "a stop that closed nothing chains nothing")

    def test_a_department_in_progress_or_fresh_prices_keep_the_crawl_whole(self):
        self.write("sizing.json", sizing(1, depts=self.sized))
        self.full_ledger()
        for days, depts in ((62, (("Food", "done", 1593, None), ("Pets", "crawling", 40, "cursor"))),   # pages would be lost
                            (62, (("Food", "pending", 0, None), ("Pets", "pending", 0, None))),          # nothing finished
                            (20, (("Food", "done", 1593, None), ("Pets", "pending", 0, None)))):          # prices not stale
            self.write("build/published/manifest.json", manifest(days_ago=days))
            self.write("state/run.json", self.paused(*depts))
            o, _ = self.run_plan("--plan", "peek")
            self.assertEqual(o["work"], "none", (days, depts))
            self.run_plan("--plan", "continue")
            st = json.loads((self.store.ROOT / "state/run.json").read_text())
            self.assertEqual((st["status"], len(st["departments"])), ("crawling", 2), (days, depts))

    def test_the_peek_stops_at_the_limit_without_a_checkout_and_says_when_there_is_room(self):
        self.write("state/run.json", state("crawling", calls=4500))
        self.write("sizing.json", sizing(1, depts=self.sized))
        self.full_ledger()
        o, text = self.run_plan("--plan", "peek")
        self.assertEqual(o["work"], "none")
        self.assertIn("work=crawl waits: Walmart call limit", text)
        self.assertIn("walmart calls: 4500 of 4500 in the last 24 h", text)
        self.assertIn(f"waits until about {(NOW + timedelta(hours=25)).strftime('%Y-%m-%d %H')}:00 UTC", text)

    def test_old_prices_whose_build_waits_only_for_the_call_limit_are_on_their_way_and_the_alert_says_so(self):
        # The crawl is done and its build needs room for 80 calls the last 24 hours do not have. That is a new list on
        # its way, also at the peek where the daily barcode lookup takes the waiting build's turn: until 2026-12-23 that
        # peek opened [stale-prices] with "no crawl or build is due", and the automatic repair started for nothing.
        self.write("state/run.json", state("crawled"))
        self.write("sizing.json", sizing(1, depts=self.sized))
        self.full_ledger()
        starts = f"build waits only for Walmart's daily call limit (4500 calls in 24 hours) and starts about {(NOW + timedelta(hours=25)).strftime('%Y-%m-%d %H')}:00 UTC"
        bodies = []
        for lookup_due, work in ((True, "lookup"), (False, "none")):
            self.write("lookup/latest.json", {"checked": iso(3), "status": "ok"} if lookup_due else LOOKUP_FRESH)
            self.write("build/published/manifest.json", manifest(50))
            with mock.patch.object(ci, "utcnow", lambda: NOW):
                o, text = self.run_plan("--plan", "peek")
            self.assertEqual(o["work"], work); self.assertIn("work=build waits: Walmart call limit", text)
            self.assertEqual(o["alert"], "none", "50 days old, the limit is 45: the build that is waiting deals with it")
            # past twice the limit it is said, once, under the same key, with the reason and the time
            self.write("build/published/manifest.json", manifest(95))
            with mock.patch.object(ci, "utcnow", lambda: NOW):
                o, _ = self.run_plan("--plan", "peek")
            self.assertEqual((o["work"], o["alert"]), (work, "stale-prices"))
            self.assertIn(starts, self.body(o)); self.assertIn("A new one is on its way", self.body(o))
            self.assertNotIn("No new one is on its way", self.body(o)); self.assertNotIn("no crawl or build is due", self.body(o))
            bodies.append(self.body(o))
            with mock.patch.object(ci, "utcnow", lambda: NOW + timedelta(minutes=20)):
                o, _ = self.run_plan("--plan", "peek")
            bodies.append(self.body(o))
        self.assertEqual(len(set(bodies)), 1, "the same words whoever has the turn and at the next peek: one issue, no comment every 30 minutes")
        # a crawl that waits says crawl; with room again nothing waits and the old sentence stands
        self.assertIn("the crawl waits only for", ci._stale_under_way("start-refresh", NOW))
        self.assertIn("the sizing pass waits only for", ci._stale_under_way("size", NOW))
        self.assertEqual(ci._stale_under_way("build"), "A new one is being crawled or built, but it has taken more than twice the limit.")
        self.full_ledger(100)
        with mock.patch.object(ci, "utcnow", lambda: NOW):
            o, _ = self.run_plan("--plan", "peek")
        self.assertEqual((o["work"], o["alert"]), ("build", "stale-prices")); self.assertIn("is being crawled or built", self.body(o))

    def test_a_job_without_walmart_calls_is_not_held_by_the_limit(self):
        self.full_ledger()
        self.assertIsNone(ci._quota_blocked("identify", NOW)); self.assertIsNone(ci._quota_blocked("none", NOW))
        self.assertTrue(ci._quota_blocked("audit", NOW)); self.assertTrue(ci._quota_blocked("start-full", NOW))

    def test_a_crawl_that_meets_the_limit_is_not_chained_and_does_not_count_as_throttled(self):
        self.write("state/run.json", state("crawling", calls=12))
        self.write("sizing.json", sizing(1, depts=self.sized))
        with mock.patch.object(self.crawl, "run", lambda budget, wm=None: "quota"):
            o, _ = self.run_plan("--plan", "continue")
        self.assertEqual(o["next"], ""); self.assertEqual(o["alert"], "none")
        self.assertFalse(self.read("state/run.json").get("throttled_runs"))
        self.assertIn("Crawl paused at Walmart's daily call limit", (self.tmp / "summary.md").read_text())

    def test_store_prices_that_meet_the_limit_are_not_chained(self):
        res = {"status": "quota", "store_id": "2266", "due": 100, "checked": 60, "priced": 50, "gone": 7, "errors": 0,
               "calls": 20, "remaining": 40, "by_dept": {}}
        ci._outputs.pop("next", None)
        with mock.patch.object(ci.storeprice, "refresh", lambda wm, b, now=None, cfg=None: res):
            self.assertEqual(ci._store(60, wm=self.wm), "quota")
        self.assertNotIn("next", ci._outputs)
        self.assertIn("Store prices paused at Walmart's daily call limit", (self.tmp / "summary.md").read_text())

    def test_a_job_stopped_by_the_limit_half_way_ends_the_run_without_failing_it(self):
        from crawler.wm import DailyLimit
        def audit():
            raise DailyLimit("4500 Walmart calls in the last 24 hours")
        with mock.patch.object(ci, "_audit", audit):
            o, _ = self.run_plan("--plan", "audit")
        self.assertEqual(o.get("alert", "none"), "none")
        self.assertIn("Stopped at Walmart's daily call limit", (self.tmp / "summary.md").read_text())

    def test_the_run_writes_the_ledger_with_the_kind_of_work(self):
        from crawler import quota
        meter = ci._meter("size")
        self.wm.meter = meter
        orig = self.wm.get
        self.wm.get = lambda path: (meter.spend(), orig(path))[1]
        self.run_plan("--plan", "size")
        led = self.read("state/calls.json")
        self.assertEqual(led["hours"], {NOW.strftime("%Y-%m-%dT%H"): {"size": self.size_calls}})
        self.assertEqual(led["days"][NOW.strftime("%Y-%m-%d")]["total"], self.size_calls)
        self.assertEqual(quota.load()[0], led["hours"])


class StoreJob(PlanBase):
    def test_a_walmart_outage_pauses_store_prices_without_failing_the_run_or_chaining(self):
        sp = ci.storeprice
        def refresh(wm, budget_min, now=None, cfg=None):
            raise sp.Unavailable("Walmart answered every id of 2 chunks in a row with a server error (last: HTTP 502); 40 rows left")
        ci._outputs.pop("next", None)
        with mock.patch.object(sp, "refresh", refresh):
            self.assertEqual(ci._store(60, wm=self.wm), "unavailable")
        self.assertNotIn("next", ci._outputs, "the schedule retries later; no chained run")
        text = (self.tmp / "summary.md").read_text()
        self.assertIn("Store prices paused", text); self.assertIn("HTTP 502", text)

    def test_a_pass_with_server_errors_reports_them_and_chains_while_rows_remain(self):
        sp = ci.storeprice
        res = {"status": "budget", "store_id": "2266", "due": 100, "checked": 60, "priced": 50, "gone": 7, "errors": 3,
               "calls": 20, "remaining": 40, "by_dept": {}}
        ci._outputs.pop("next", None)
        with mock.patch.object(sp, "refresh", lambda wm, b, now=None, cfg=None: res):
            self.assertEqual(ci._store(60, wm=self.wm), "budget")
        self.assertEqual(ci._outputs.get("next"), "continue")
        text = (self.tmp / "summary.md").read_text()
        self.assertIn("3 server errors (retried in 7 days)", text); self.assertIn("40 still due", text)


class OtherPlans(PlanBase):
    def test_full_plan_on_a_finished_unbuilt_crawl_builds_it_and_chains_the_full_crawl(self):
        self.write("state/run.json", state("crawled", run_id="run-7")); self.held_before()
        (self.root / "raw" / "run-7" / "1").mkdir(parents=True)
        self.candidate()
        with mock.patch.object(self.crawl, "start", side_effect=AssertionError("must not restart")), \
             mock.patch.object(self.process, "build", lambda: None), mock.patch.object(self.qa, "check", lambda wm=None: "hold"):
            o, _ = self.run_plan("--plan", "full")
        self.assertEqual(o["next"], "full"); self.assertEqual(o["alert"], "gates-hold")
        self.assertTrue((self.root / "raw" / "run-7").exists())
        self.assertIn("waiting to be built", Path(os.environ["GITHUB_STEP_SUMMARY"]).read_text())

    def test_finish_ready_publishes(self):
        self.write("state/run.json", state("built"))
        self.candidate("# report\n\nStatus: ready\n")
        def publish(approve=False):
            self.write("build/published/manifest.json", {"version": "run-1", "items": 1, "published": iso(0)}); return True
        with mock.patch.object(self.qa, "finalize", lambda: "ready", create=True), mock.patch.object(self.qa, "publish", publish):
            o, text = self.run_plan("--plan", "finish")
        self.assertEqual(o["work"], "finish"); self.assertEqual(o["next"], "continue")
        self.assertIn("gates-hold", o["resolve"]); self.assertIn("Status: ready", text)

    def test_finish_hold(self):
        self.write("state/run.json", state("built")); self.held_before()
        self.candidate("# report\n\n- FAIL sample_review\n")
        self.write("build/candidate/review-verdict.json", {"status": "fail", "junk_rate": 0.2})
        with mock.patch.object(self.qa, "finalize", lambda: "hold", create=True):
            o, _ = self.run_plan("--plan", "finish")
        self.assertEqual(o["alert"], "gates-hold"); self.assertIn("FAIL sample_review", self.body(o))

    def test_finish_hold_names_the_review_fix(self):
        for kind, key, words in (("auth", "review-key-invalid", "Replace the key"),
                                 ("permission", "review-key-invalid", "Check the key's access"),
                                 ("credits", "review-credits", "Add credits")):
            self.write("state/run.json", state("built"))
            self.candidate("# report\n\n- FAIL sample_review\n")
            self.write("build/candidate/review-verdict.json", {"status": "error", "error_kind": kind, "reason": "HTTP 4xx: ..."})
            with mock.patch.object(self.qa, "finalize", lambda: "hold", create=True):
                o, _ = self.run_plan("--plan", "finish")
            self.assertEqual(o["alert"], key, kind); self.assertIn(words, self.body(o))
            # money or a credential: the owner's, so the issue starts with steps for a phone, on the first hold
            self.assertTrue(self.body(o).startswith("**This one needs you ("), kind); self.assertIn("console.anthropic.com", self.body(o))
        self.assertIn("review-credits", ci.PUBLISH_RESOLVES); self.assertIn("review-key-invalid", ci.PUBLISH_RESOLVES)
        self.assertIn("21 days, the candidate publishes on the deterministic gates alone", self.body(o))

    def test_finish_hold_on_a_retired_model_names_the_variable(self):
        self.write("state/run.json", state("built"))
        self.candidate("# report\n\n- FAIL sample_review\n")
        self.write("build/candidate/review-verdict.json", {"status": "error", "error_kind": "model", "reason": "HTTP 404: not_found_error"})
        with mock.patch.object(self.qa, "finalize", lambda: "hold", create=True):
            o, _ = self.run_plan("--plan", "finish")
        self.assertEqual(o["alert"], "review-model"); self.assertIn("SFB_REVIEW_MODEL", self.body(o))
        self.assertNotIn("On your phone", self.body(o), "a model id is a code or variable change, not the owner's to make")
        self.assertIn("review-model", ci.PUBLISH_RESOLVES)

    def test_a_publish_under_the_review_grace_keeps_the_review_issue_open(self):
        self.write("state/run.json", state("built"))
        self.candidate("# report\n\nStatus: ready\n")
        def publish(approve=False):
            self.write("build/published/manifest.json", {"version": "run-1", "items": 1, "published": iso(0),
                                                         "gates": {"status": "ready", "review_grace": {"since": "2026-09-20T00:00:00+00:00", "days": 22.0, "grace_days": 21, "kind": "credits"}}})
            self.write("state/run.json", state("published")); return True
        with mock.patch.object(self.qa, "finalize", lambda: "ready", create=True), mock.patch.object(self.qa, "publish", publish):
            o, _ = self.run_plan("--plan", "finish")
        self.assertEqual(o["alert"], "none")
        resolved = set(o["resolve"].split(","))
        self.assertTrue(resolved.isdisjoint(ci.REVIEW_ALERTS), resolved)
        self.assertIn("gates-hold", resolved); self.assertIn("stale-prices", resolved)
        self.assertIn("review grace", Path(os.environ["GITHUB_STEP_SUMMARY"]).read_text())

    def test_finish_without_finalize_is_a_clear_error(self):
        # qa.finalize always exists now, so the guard is exercised by taking it away (it used to skip itself; audit F-W11-13)
        self.write("state/run.json", state("built"))
        with mock.patch.object(ci.qa, "finalize", None), self.assertRaises(SystemExit) as cm:
            self.run_plan("--plan", "finish")
        self.assertIn("finalize", str(cm.exception))

    def test_approve_publishes_and_resolves(self):
        self.write("state/run.json", state("needs_review")); self.candidate(); self.held_before("Toys")
        seen = {}
        def publish(approve=False):
            seen["approve"] = approve; return True
        with mock.patch.object(self.qa, "publish", publish):
            o, _ = self.run_plan("--plan", "approve")
        self.assertTrue(seen["approve"]); self.assertEqual(o["next"], "continue")
        self.assertEqual(set(o["resolve"].split(",")), set(ci.PUBLISH_RESOLVES) | {"data-store-size", "walmart-key", "pipeline-failed"})
        self.assertEqual(self.health().get("holds", {}), {}, "an approval is the answer to every hold")
        with mock.patch.object(self.qa, "publish", lambda approve=False: False):
            o, _ = self.run_plan("--plan", "approve")
        self.assertEqual(o["next"], ""); self.assertNotIn("gates-hold", o["resolve"].split(","))
        # no candidate (the last one is published and its item list removed): nothing to approve, and no crash
        (self.root / "build" / "candidate" / "items.jsonl.gz").unlink()
        with mock.patch.object(self.qa, "publish", side_effect=AssertionError("nothing to publish")):
            o, text = self.run_plan("--plan", "approve")
        self.assertEqual(o["next"], ""); self.assertIn("Nothing to approve", text)

    def test_size_plan(self):
        o, text = self.run_plan("--plan", "size")
        self.assertEqual(o["work"], "size"); self.assertEqual(self.wm.calls, self.size_calls)
        self.assertEqual(set(self.read("sizing.json")), set(self.sized))
        self.assertIn("estimated total", text)

    def test_full_and_core_plans_start_or_resume(self):
        seen = []
        with mock.patch.object(self.crawl, "run", lambda budget, wm=None: seen.append(self.read("state/run.json")["plan"]) or "budget"):
            o, _ = self.run_plan("--plan", "core")
            self.assertEqual(self.read("state/run.json")["plan"], "core"); self.assertEqual(o["next"], "continue")
            o, _ = self.run_plan("--plan", "full")                 # a crawl is in progress: resumed, not restarted
            self.assertEqual(self.read("state/run.json")["plan"], "core")
        self.assertEqual(seen, ["core", "core"])

    def test_status_plan_prints_the_next_work(self):
        self.write("state/run.json", state("crawled"))
        o, text = self.run_plan("--plan", "status")
        self.assertIn("next continue would: build", text); self.assertEqual(o["work"], "status")

    def test_alert_keeps_the_first_key_of_a_run(self):
        ci._reset_outputs("x")
        ci.alert("gates-hold", "a", "body a")
        ci.alert("throttled", "b", "body b")
        self.assertEqual(ci._outputs["alert"], "gates-hold")
        ci.resolve("a", "b", "a")
        self.assertEqual(ci._outputs["resolve"], ["a", "b"])


def _action_script():
    try:
        import yaml
    except ImportError:
        return None
    d = yaml.safe_load((REPO / ".github" / "actions" / "alert" / "action.yml").read_text())
    step = d["runs"]["steps"][0]
    return step["run"], step["env"]


def _workflow_step(step_id):
    try:
        import yaml
    except ImportError:
        return None
    d = yaml.safe_load((REPO / ".github" / "workflows" / "pipeline.yml").read_text())
    return next((s for s in d["jobs"]["run"]["steps"] if s.get("id") == step_id), None)


@unittest.skipUnless(shutil.which("bash") and _workflow_step("result"), "needs bash and pyyaml")
class CollectOutputs(unittest.TestCase):
    """The workflow's 'Collect outputs' step merges peek / run / finish results; run with GitHub's bash flags."""

    BASE = {"PEEK_ALERT": "none", "PEEK_TITLE": "", "PEEK_BODY": "", "PEEK_RESOLVE": "", "CI_OUTCOME": "skipped", "CI_ALERT": "", "CI_TITLE": "",
            "CI_BODY": "", "CI_RESOLVE": "", "CI_NEXT": "", "FIN_OUTCOME": "skipped", "FIN_ALERT": "", "FIN_TITLE": "",
            "FIN_BODY": "", "FIN_RESOLVE": "", "FIN_NEXT": ""}

    def collect(self, **env):
        step = _workflow_step("result")
        self.assertEqual(set(step["env"]), set(self.BASE))     # the step reads exactly these
        with tempfile.TemporaryDirectory() as d:
            out = Path(d) / "out.txt"; out.write_text("")
            e = {"PATH": os.environ["PATH"], "GITHUB_OUTPUT": str(out), **self.BASE, **env}
            r = subprocess.run(["bash", "--noprofile", "--norc", "-eo", "pipefail", "-c", step["run"]], env=e,
                               capture_output=True, text=True)
            self.assertEqual(r.returncode, 0, r.stderr)
            return dict(l.partition("=")[::2] for l in out.read_text().splitlines() if l)

    def test_nothing_happened(self):
        o = self.collect()
        self.assertEqual(o, {"alert": "none", "alert_title": "", "alert_body_file": "", "resolve": "", "next": ""})

    def test_successful_run_merges_keys_and_leaves_pipeline_failed_to_the_run_itself(self):
        o = self.collect(CI_OUTCOME="success", CI_RESOLVE="throttled,gates-hold", FIN_OUTCOME="success", FIN_RESOLVE="gates-hold,")
        self.assertEqual(set(o["resolve"].split(",")), {"throttled", "gates-hold"})
        self.assertEqual(o["alert"], "none")
        # 2026-12-22: a run that only stepped over a broken job ends well too, and must not close the issue about that
        # job, so the step no longer adds pipeline-failed by itself; crawler/ci.py does when no job is left failing
        o = self.collect(CI_OUTCOME="success", CI_RESOLVE="pipeline-failed,walmart-key")
        self.assertEqual(o["resolve"], "pipeline-failed,walmart-key")
        o = self.collect(CI_OUTCOME="success", CI_ALERT="pipeline-failed", CI_TITLE="a pipeline job keeps failing: build", CI_BODY="/b")
        self.assertEqual((o["alert"], o["resolve"]), ("pipeline-failed", ""))

    def test_finish_alert_beats_run_alert_beats_peek_alert(self):
        o = self.collect(CI_OUTCOME="success", CI_ALERT="throttled", CI_TITLE="t", CI_BODY="/b", PEEK_ALERT="stale-prices", PEEK_TITLE="p")
        self.assertEqual((o["alert"], o["alert_title"], o["alert_body_file"]), ("throttled", "t", "/b"))
        o = self.collect(CI_OUTCOME="success", CI_ALERT="throttled", FIN_OUTCOME="success", FIN_ALERT="gates-hold", FIN_TITLE="held")
        self.assertEqual((o["alert"], o["alert_title"]), ("gates-hold", "held"))
        o = self.collect(PEEK_ALERT="stale-prices", PEEK_TITLE="20 days", PEEK_BODY="/p")
        self.assertEqual((o["alert"], o["alert_title"], o["alert_body_file"]), ("stale-prices", "20 days", "/p"))

    def test_alerts_from_failed_steps_are_ignored(self):
        o = self.collect(CI_OUTCOME="failure", CI_ALERT="throttled", FIN_OUTCOME="failure", FIN_ALERT="gates-hold")
        self.assertEqual(o["alert"], "none"); self.assertEqual(o["resolve"], "")

    def test_peek_resolves_are_merged_even_when_the_run_was_skipped(self):
        o = self.collect(PEEK_RESOLVE="schedule-gap")
        self.assertEqual(o["resolve"], "schedule-gap"); self.assertEqual(o["alert"], "none")
        o = self.collect(PEEK_ALERT="schedule-gap", PEEK_TITLE="gap", PEEK_BODY="/b", CI_OUTCOME="success", CI_RESOLVE="gates-hold")
        self.assertEqual(o["alert"], "schedule-gap"); self.assertEqual(o["resolve"], "gates-hold")

    def test_alert_raised_and_resolved_in_one_run_is_dropped(self):
        o = self.collect(CI_OUTCOME="success", PEEK_ALERT="stale-prices", CI_RESOLVE="gates-hold,stale-prices")
        self.assertEqual(o["alert"], "none"); self.assertIn("stale-prices", o["resolve"])

    def test_next_prefers_a_named_plan_over_continue(self):
        self.assertEqual(self.collect(CI_NEXT="continue")["next"], "continue")
        self.assertEqual(self.collect(CI_NEXT="continue", FIN_NEXT="continue")["next"], "continue")
        self.assertEqual(self.collect(CI_NEXT="", FIN_NEXT="continue")["next"], "continue")
        self.assertEqual(self.collect(CI_NEXT="full", FIN_NEXT="continue")["next"], "full")


GH_SHIM = r"""#!/usr/bin/env bash
# fake gh: logs every call, answers from canned files
echo "$*" >> "$SHIM_LOG"
case "$1 $2" in
  "issue list")    cat "$SHIM_DIR/issues.json" ;;
  "issue create")  echo "https://github.com/o/r/issues/99"
                   while [ $# -gt 0 ]; do [ "$1" = --body-file ] && cp "$2" "$SHIM_DIR/created-body.md"; shift; done ;;
  "issue view")    cat "$SHIM_DIR/last.txt" ;;
  "issue comment") while [ $# -gt 0 ]; do [ "$1" = --body-file ] && cp "$2" "$SHIM_DIR/comment-body.md"; shift; done ;;
  "issue close")   : ;;
  "label create")  [ -f "$SHIM_DIR/label-fails" ] && exit 1 ;;
  *) echo "unexpected gh call: $*" >&2; exit 1 ;;
esac
exit 0
"""


@unittest.skipUnless(shutil.which("bash") and shutil.which("jq") and _action_script(), "needs bash, jq and pyyaml")
class AlertAction(unittest.TestCase):
    """Runs the composite action's bash against a gh shim."""

    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp())
        self.bin = self.tmp / "bin"; self.bin.mkdir()
        gh = self.bin / "gh"; gh.write_text(GH_SHIM); gh.chmod(gh.stat().st_mode | stat.S_IEXEC)
        self.shim = self.tmp / "shim"; self.shim.mkdir()
        (self.shim / "issues.json").write_text("[]"); (self.shim / "last.txt").write_text("")
        self.script, _ = _action_script()
        self.out = self.tmp / "out.txt"; self.rt = self.tmp / "rt"; self.rt.mkdir()

    def tearDown(self):
        shutil.rmtree(self.tmp)

    def run_action(self, **inputs):
        env = {"PATH": f"{self.bin}:{os.environ['PATH']}", "SHIM_LOG": str(self.tmp / "log.txt"), "SHIM_DIR": str(self.shim),
               "GITHUB_OUTPUT": str(self.out), "RUNNER_TEMP": str(self.rt), "GH_TOKEN": "t", "REPO": "o/r",
               "RUN_URL": "https://github.com/o/r/actions/runs/1", "MAX_BODY_BYTES": "60000",
               "ALERT_KEY": "", "ALERT_TITLE": "", "ALERT_BODY": "", "ALERT_BODY_FILE": "", "ALERT_MODE": "open",
               "ALERT_LABEL": "pipeline-alert"}
        env.update({f"ALERT_{k.upper()}": v for k, v in inputs.items()})
        self.out.write_text("")
        r = subprocess.run(["bash", "-c", self.script], env=env, capture_output=True, text=True)
        log = (self.tmp / "log.txt").read_text() if (self.tmp / "log.txt").exists() else ""
        (self.tmp / "log.txt").write_text("")
        return r, log

    def outputs(self):
        return dict(l.partition("=")[::2] for l in self.out.read_text().splitlines() if l)

    def test_open_creates_a_labelled_issue_with_run_link_and_hash(self):
        r, log = self.run_action(key="gates-hold", title="snapshot held", body="line one\nline two")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn("label create pipeline-alert", log)
        self.assertRegex(log, r"issue create .*--title \[gates-hold\] snapshot held .*--label pipeline-alert")
        body = (self.shim / "created-body.md").read_text()
        self.assertTrue(body.startswith("line one\nline two\n"))
        self.assertIn("Run: https://github.com/o/r/actions/runs/1", body); self.assertIn("sfb-alert-hash:", body)
        self.assertEqual(self.outputs()["issue_url"], "https://github.com/o/r/issues/99")

    def test_open_updates_an_existing_issue_only_when_the_body_changed(self):
        (self.shim / "issues.json").write_text(json.dumps([
            {"number": 3, "title": "[throttled] old", "url": "https://github.com/o/r/issues/3"},
            {"number": 5, "title": "[gates-hold] snapshot held", "url": "https://github.com/o/r/issues/5"}]))
        bf = self.tmp / "body.md"; bf.write_text("report body\n")
        r, log = self.run_action(key="gates-hold", title="x", body_file=str(bf))
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertNotIn("issue create", log); self.assertIn("issue view 5", log); self.assertIn("issue comment 5", log)
        comment = (self.shim / "comment-body.md").read_text()
        self.assertTrue(comment.startswith("report body\n"))
        self.assertEqual(self.outputs()["issue_url"], "https://github.com/o/r/issues/5")
        # same body again: the last comment carries the hash -> no new comment
        (self.shim / "last.txt").write_text(comment)
        (self.shim / "comment-body.md").unlink()
        r, log = self.run_action(key="gates-hold", title="x", body_file=str(bf))
        self.assertEqual(r.returncode, 0); self.assertNotIn("issue comment", log); self.assertIn("already reports", r.stdout)
        self.assertFalse((self.shim / "comment-body.md").exists())

    def test_long_body_is_truncated(self):
        r, log = self.run_action(key="k", body="x" * 70000)
        self.assertEqual(r.returncode, 0)
        body = (self.shim / "created-body.md").read_text()
        self.assertLess(len(body), 61000); self.assertIn("truncated", body)

    def test_resolve_closes_every_matching_issue_for_each_key(self):
        (self.shim / "issues.json").write_text(json.dumps([
            {"number": 3, "title": "[throttled] a", "url": "u3"}, {"number": 4, "title": "[throttled] b", "url": "u4"},
            {"number": 5, "title": "[gates-hold] c", "url": "u5"}, {"number": 6, "title": "[stale-prices] d", "url": "u6"}]))
        r, log = self.run_action(key="throttled, gates-hold,,pipeline-failed", mode="resolve")
        self.assertEqual(r.returncode, 0, r.stderr)
        closed = re.findall(r"issue close (\d+)", log)
        self.assertEqual(sorted(closed), ["3", "4", "5"])
        self.assertIn("--comment Cleared by pipeline run https://github.com/o/r/actions/runs/1", log)
        self.assertIn("resolve pipeline-failed: no open issue", r.stdout)
        self.assertEqual(self.outputs()["issue_url"], "")

    def test_never_fails_the_job(self):
        r, log = self.run_action(key="", mode="open")
        self.assertEqual(r.returncode, 0); self.assertIn("::warning::", r.stdout); self.assertEqual(log, "")
        r, _ = self.run_action(key="k", mode="sideways")
        self.assertEqual(r.returncode, 0); self.assertIn("unknown mode", r.stdout)
        (self.shim / "label-fails").write_text("")
        r, log = self.run_action(key="k", title="t")
        self.assertEqual(r.returncode, 0); self.assertIn("issue create", log)   # label trouble is a warning only
        r, _ = self.run_action(key="k", title="t", body="b")
        self.assertEqual(r.returncode, 0)

    def test_title_defaults_to_the_key_and_body_to_the_title(self):
        r, log = self.run_action(key="stale-prices")
        self.assertEqual(r.returncode, 0)
        self.assertRegex(log, r"--title \[stale-prices\] stale-prices ")
        self.assertTrue((self.shim / "created-body.md").read_text().startswith("stale-prices\n"))


if __name__ == "__main__":
    unittest.main()
