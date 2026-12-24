# CLAUDE.md — read this first

## What this is
Offline PWA for Strongsville Emergency Food Bank volunteers: scan or type the donated item, get the
exact item and its current price. Prices come from the Walmart I/O Affiliate API. Design: docs/WORKFLOW.md.

## Rules
- Since 2026-10-07 Claude Code owns the pre-rollout automation (docs/DECISIONS.md, that date): it ships tested, reviewed
  changes without waiting, and the owner's decisions arrive as `pipeline-alert` issues. Still proposed first, never done unilaterally:
  anything touching secrets or the Cloudflare account, crawl scope, and work outside that list.
- docs/DECISIONS.md is the source of truth; append a dated entry for every new decision.
- Never commit secrets. They live in GitHub Actions secrets, Cloudflare Worker secrets, and the owner's password manager.
- The owner works from a phone. Anything that must run goes through GitHub Actions or Cloudflare.
- Text the app shows to volunteers is formal: what is the case, then what to do ("**Barcode incomplete.** Continue entering digits, or type the product name."); no question put to
  the reader, nothing chatty. A change that is only wording goes to the owner as options before it is pushed (docs/DECISIONS.md 2026-12-24).

## How the pipeline runs itself (since 2026-10-07)
Nothing waits for a human. `.github/workflows/pipeline.yml` is scheduled every 30 minutes (17 and 47 past the hour; GitHub fires it irregularly, see RUNBOOK) and chains its own next run:
a cheap peek reads `state/run.json`, the published manifest, `sizing.json`, `audit/latest.json` and the candidate `gates.json`
through the GitHub API and stops when nothing is due. Otherwise `crawler/ci.py` picks ONE Walmart job per run, in priority order:
sizing pass (once per 30 days) > crawl resume > build + gates + publish > weekly live audit > identify refresh >
Strongsville store prices (tiers in data/store.json: consumable departments on 28/56-day cycles; only Walmart's own in-stock offer counts) > the daily lookup of barcodes the app found nowhere (`lookup` in data/schedule.json; it also takes the turn of a job that waits for Walmart's call limit; docs/DECISIONS.md 2026-12-22). Every department is re-crawled 30 days after its last crawl (`refresh.fixed_days` in data/schedule.json, docs/DECISIONS.md 2026-10-19; the measured per-department planner of crawler/cadence.py is bypassed while it is set). Cadence lives in
`data/schedule.json` (also `volunteer_hours`: the pipeline's pace while volunteers may be using the live check; not applied yet, docs/DECISIONS.md 2026-10-21); gate thresholds in `data/gates.json`; the sample review (up to 600 rows in batches of 300, drawn from the rows the last reviewed snapshot did not have, judged on evidence: docs/DECISIONS.md 2026-10-13 and 2026-10-14) used the `ANTHROPIC_API_KEY` secret; it is switched off since 2026-12-23 (`sample_review.required` false in data/gates.json: the owner spends no money on API credits, docs/DECISIONS.md that date), so a list publishes on the other gates and no `review-*` alert can open. The review now runs free of charge after a publish (next section but one).
A snapshot publishes only when every gate passes; otherwise it holds, and an issue is opened when the same department is held in two crawls in a row. A hold stops nothing else (docs/DECISIONS.md 2026-12-22): other departments, the audit and store prices go on, the held run's departments are left alone for `hold_recrawl_days` (7) and then crawled afresh when due, or at once when a fix has changed the rules that built the held candidate and every gate it failed is one the build decides (crawler/process.py `build_hash`, crawler/ci.py `released`, docs/DECISIONS.md 2026-12-23: a candidate still on disk is built again without crawling again); a hold only some departments cause sets those aside (`manifest.held`) and publishes the rest. Only an alert that needs the owner personally (money, a credential only they can create, a Walmart decision: the `owner` kinds in crawler/alerts.py, `needs_owner(key)`) mentions the owner: its issue starts with steps for a phone and gets a weekly reminder once it is a week old (`alerts` in data/schedule.json); no other kind mentions or reminds anyone. A review that cannot run at all (key, credits, model) for `sample_review.unavailable_grace_days` (21) stops holding a candidate the deterministic gates pass; the issue stays open. Walmart's terms allow 5,000 calls a day: the pipeline counts every call in `state/calls.json` on the data-store branch and stops before 4,500 in any 24 hours (`walmart_calls` in data/schedule.json, crawler/quota.py, docs/DECISIONS.md 2026-12-22; raising it is the owner's decision), then goes on by itself when there is room; while the published prices of a department a crawl has finished are older than `stale_days`, the crawl ends between two departments (when it is paused at the limit there, or the last publish and the crawl's start are `finished_first_hours` (12) or more ago), so the finished ones are published first and the rest follow as the next refresh (docs/DECISIONS.md 2026-12-24). GitHub's cron is unreliable, so the pipeline Worker's cron watchdog dispatches `continue` whenever the pipeline sits idle 40 minutes (needs its `GH_DISPATCH_TOKEN` secret: created once, no expiry), and the weekly keepalive starts a run when the pipeline has been idle six hours (it never re-enables a workflow a person switched off).
The pipeline gets around its own trouble before it says anything (docs/DECISIONS.md 2026-12-22, crawler/health.py, `state/health.json` on the data-store branch): a failed run is run again once (retry.yml); a job that crashes twice in a row is stepped over and tried again every 6 hours while the others go on; a refused or missing Walmart key or days of rate limiting make the Walmart jobs wait without failing a run; a department cut short or held is set aside and crawled again after a week; a failed release upload is retried; every publish removes the files it can rebuild; an audit below the bar makes the drifted departments due again.

## The automatic repair (since 2026-12-22, docs/DECISIONS.md that date)
An alert starts `.github/workflows/repair.yml`: `crawler/repair.py` (plain code) decides, and for anything a person need not answer it starts one
Claude Code session on the owner's Claude plan (scheduled task `SFB repair`, secret `CLAUDE_ROUTINE_TOKEN`; no money is spent), which follows
`.github/repair/prompt.md` and opens a `claude/repair-<issue>-<attempt>` pull request. The `land` job merges it only when the tests pass and the
change stays inside what data/repair.json allows; otherwise the owner is mentioned. Two attempts per alert, a merged fix that makes things worse
is reverted, a session the Claude plan's usage limit cut off (it ends with no pull request and no answer) is not an attempt and is started again after the reset,
`watch.yml` follows up every six hours and looks weekly at Walmart calls per day and a stopped pipeline. The owner is mentioned only for
money, a credential only they can create, a Walmart decision, or a fix that may not merge by itself. `enabled` in data/repair.json switches it.

## The sample review after a publish (since 2026-12-23, docs/DECISIONS.md that date)
No review holds a price list and none costs money. `.github/workflows/review.yml` looks every three hours (`crawler/planreview.py`, plain code): for the
published list it starts one Claude Code session on the owner's Claude plan (the scheduled task and `CLAUDE_ROUTINE_TOKEN` of the repair), which follows
`.github/review/prompt.md`, judges the list's own sample (`build/published/review-sample.jsonl`, the rows new since the previous list) against
`data/review-criteria.md` and pushes one file, `review/verdict.json`, to `claude/review-<version>`. The look checks that file against the sample and decides
with `crawler/review.py` `decide`. A fail opens `[review-junk]` (auto), which starts the repair on the rule that let the rows in; the issue closes when the
repair has answered (later reviews judge only rows new to each list: the fix's test is the check). No verdict: another session after `retry_hours`, at most `tries` per list
and `per_month` in 30 days (`review` in data/repair.json; `enabled` switches it), then the list goes without. The record is the workflow's own `fire` runs
("review <version> try <n>"), the branch and the issue.

## What the owner decides (everything else is automatic)
- An open issue labelled `pipeline-alert` whose kind is `owner` in crawler/alerts.py is the owner's to-do list; its first lines are
  the steps, for a phone (also docs/RUNBOOK.md "Phone steps"): `[review-credits]` (money: buy Anthropic credits; auto-reload is off),
  `[review-key-missing]` / `[review-key-invalid]` (create an Anthropic key and set the `ANTHROPIC_API_KEY` secret), `[walmart-key]`
  (Walmart refuses the key, the `WM_*` secrets are missing, or every run was rate limited for 3 days: a new key or Walmart's decision),
  `[cloudflare-token]` (the app deploy's Cloudflare token is missing or rejected: create one without expiry). While one is open the
  app keeps the last published list and every job that does not need that credential goes on.
- Every other kind is `auto` and asks nobody (no mention, no reminder); it opens only after the pipeline's own retry did not clear it:
  `[gates-hold]` (the same department held in two crawls in a row; the report is in the issue; `plan=approve` still overrides),
  `[crawl-truncated]` (a department cut short or refused twice in a row: it needs a `split` or a corrected node id),
  `[review-model]` (set the `SFB_REVIEW_MODEL` variable; the review first tries the newest current model itself), `[pipeline-failed]`
  (a run failed twice, or a job keeps crashing: the issue names it), `[audit-failed]` (12 tries), `[deploy-failed]`, `[deploy-mismatch]`,
  `[tests-failed]` (each after the automatic second attempt), `[stale-prices]` (old prices and no new list on its way; a build or crawl that waits only for the call limit is on its way, and past twice `stale_days` the alert says when it starts),
  `[data-store-size]` (branch still past 1 GB after the pipeline removed what it can rebuild), `[snapshot-archive]` (4 failed uploads),
  `[search-gold]` (the 385-query search gold set fell below 95%: fix ranking or a wrong expectation), `[review-junk]` (the sample review of a published list found junk rows: fix the rule that let them in, or answer that they are real products). Retired, never opened:
  `[schedule-gap]`, `[throttled]`, `[audit-regression]`, `[accuracy-budget]`. Issues close themselves when the condition clears.
- Changing scope or rules: edit `data/categories.json`, `data/sentinels.json`, `data/gates.json` (the next run re-evaluates
  a held candidate automatically when one of these changes) or `data/schedule.json` (cadence only: applies from the next run,
  never re-evaluates a candidate).
- When Claude Code is asked to look: read the open alert issues and `data-store:build/candidate/report.md`, diagnose, propose fixes
  (never edit published data by hand; change rules, rebuild, re-check). Manual plans still work from the Actions tab:
  continue | full | core | approve | identify | audit | size | status | store | lookup | rollback (rollback_to: previous or a kept
  `snapshot-*` release; the newest three publishes are kept as GitHub Releases). The anthropic-key-check workflow
  tests the ANTHROPIC_API_KEY secret (HTTP status and pass/fail only).

## Commands (also runnable locally with WM_CONSUMER_ID / WM_PRIVATE_KEY set and SFB_STORE pointing at a data-store checkout)
- `python -m crawler.ci --plan continue|core|full|approve|identify|audit|size|status|peek|finish|rollback|store|lookup`
- `python -m unittest discover tests` (`tests/fixtures/run-live.json` is the live crawl state the pipeline must resume from; `python tests/later_clock.py 400` runs the same suite with the clock moved ahead, so no test depends on today's date)
- `cd app && node --test tests/*.test.mjs`

## Layout
- crawler/ — wm.py (signed client, pacing), crawl.py (resumable), normalize.py (rules), process.py (snapshot),
  qa.py (gates/publish), releases.py (kept snapshots, rollback), classify.py (store categories, exclusions, placeholders),
  valuation.py (price sanity, equivalent values), audit.py (weekly live audit), history.py (price history), review.py (sample review),
  sizing.py (department sizes), throttle.py (429 analysis, pace cap), identify.py (non-Walmart barcodes → equivalents; USDA FoodData Central Branded Foods for the chains in data/brands.json, Open Facts for the rest),
  storeprice.py (Strongsville store prices: refresh, apply, probe), alerts.py (every alert kind, owner or auto; weekly reminders on the owner's), health.py (what the pipeline remembers about its own trouble: crashes, a refused key, repeats), quota.py (Walmart's daily call limit: ledger and stop), lookup.py (the daily lookup of barcodes the app found nowhere: price list, Walmart by barcode, USDA and Open Facts; verdicts on volunteers' matches; the public answer log the Worker reads), cadence.py (per-department refresh intervals from measured drift), repair.py (the automatic repair: decisions, merge gate, record, weekly watch), planreview.py (the sample review after a publish, on the owner's Claude plan: look, fire, verdict check, `[review-junk]`), ci.py (orchestrator + decide())
- data/categories.json — scope (departments, consumable or not, `split` child nodes for Home and Home Improvement; edits apply to the crawl in progress), category ids and path hints, `unlisted_rule` (an item Walmart returns again without a price of its own stays at its last Walmart price, dated, for `keep_days`: flag `unlisted`, field `priced`; none is kept in a department where more than `max_share` come back that way at once; docs/DECISIONS.md 2026-12-23); docs/CATEGORIES.md — how every item is labelled
- data/sentinels.json — items that must always be found and priced; data/store.json — the store whose shelf prices are shown
- data/brands.json — other chains' store brands and their barcode company prefixes (identify.py matches them to Walmart's own brands; the app ranks Walmart's own brand first for a typed one and names the store of a scanned one); data/categories.json `consumable_rules`/`durable_rules` `max_price` — the price ceilings ($150 / $100), nothing above them is in the list
- data/gold-search.json — search gold set (385 queries, checked on every real deploy by app/tools/gold.mjs; an entry can also say how high the right item must rank and what the first results must not be: `top`, `first`, `top3`, `distinct`)
- data/gates.json — acceptance thresholds (null = measure only; `line_outliers`, `aisle_units`, `carried_rejudged` are measured since 2026-12-22 for the data-oddity rules: a listing no longer sold, named and read as one unit, priced more than 6x three single units of the same product is withheld, everything else the rule finds is only counted and no pack is re-read, a size-field "fl oz" in a weight aisle is ounces (flag `unit_by_aisle`), carried-over rows are judged again by today's rules whenever the rules changed: crawler/valuation.py `line_outliers`, crawler/process.py `relabel_aisle_units`, `rejudge_carried`); data/schedule.json — cadence; data/review-criteria.md — sample review rules
- .github/workflows/ — pipeline.yml (30-min continue, manual plans), deploy-app.yml, tests.yml, retry.yml (a failed run is run again once), keepalive.yml,
  app-browsers.yml (manual: app perf + screenshots in Chromium and WebKit, comparison in the run summary), repair.yml, watch.yml, review.yml (the sample review after a publish); actions/alert (issue alerts); .github/repair/prompt.md and .github/review/prompt.md (what a started session follows)
- pipeline/ — Cloudflare Worker (public /v1/price/<gtin> live check, /v1/unknown and /v1/learned: barcodes found nowhere and confirmed matches (at most 2,000 new barcodes and 2,000 votes a UTC day; a second volunteer's agreeing vote counts only ten minutes or more after the first, a full set of votes takes no more, and only a source's answer replaces a match that has spread: docs/DECISIONS.md 2026-12-22 and 2026-12-23), /v1/calls: its own Walmart calls, held to 500 in 24 hours; cron: schedule watchdog and the lookup's answers; token-gated test routes)
- app/ — PWA (public/ shell + workers, tools/ fixture + pack builder + measure, tests/); deploy-app.yml deploys it
- docs/ — PLAN, DECISIONS, SCHEMA, RUNBOOK, WORKFLOW, OTHER-FOOD-BANKS
