# Runbook

## Walmart I/O auth
Each request carries four headers:
- WM_CONSUMER.ID
- WM_CONSUMER.INTIMESTAMP — epoch milliseconds
- WM_SEC.KEY_VERSION
- WM_SEC.AUTH_SIGNATURE — base64 RSA-SHA256 (PKCS#1 v1.5) signature of `consumerId\ntimestamp\nkeyVersion\n`

Public key format accepted by the portal: base64 body only (no BEGIN/END lines).

## Deploying the pipeline Worker (phone-only)
1. Cloudflare → Workers & Pages → Create → Continue with GitHub → select v3vermillion/sfb-barcode (the repository's name since the rename; the Worker itself is still called `sfb-valuation`).
2. Root directory: `pipeline`. Deploy command: `npx wrangler deploy` (default).
3. Worker → Settings → Variables and Secrets → add (type Secret):
   - WM_PRIVATE_KEY — full PEM from password manager (BEGIN/END lines included)
   - WM_CONSUMER_ID — Prod Consumer ID from walmart.io
   - ADMIN_TOKEN — any long random string; required on every request
   - GH_DISPATCH_TOKEN — the schedule watchdog's GitHub token (see "Schedule" below): a fine-grained personal access
     token (GitHub → Settings → Developer settings → Personal access tokens → Fine-grained) for this repository only,
     permission *Actions: Read and write*, Expiration "No expiration" so it is created once ("Phone steps" below).
     Without it the watchdog does nothing; the schedule, the pipeline's own chaining and the weekly keepalive still start runs.
   WM_KEY_VERSION=1, GH_REPO (this repository: the watchdog starts its runs and the cron reads the lookup's answers
   from its data-store branch), GH_BRANCH, WATCHDOG_GAP_MIN, STORE_ID and WM_DAILY_RESERVE are set in wrangler.toml.
4. Redeploy (or push any commit) so secrets apply. `/watchdog?token=<ADMIN_TOKEN>&dry=1` shows what the watchdog sees.
5. Nothing else to create: the Durable Object behind /v1/learned comes from the migration in wrangler.toml on the first
   deploy that carries it (2026-10-20). `/health` should show `LEARNED: true` and `STORE_ID: "2266"` (until 2026-10-20 the
   store id sat under `[triggers]`, where wrangler ignores it, so the live check answered with Walmart.com's price).

## Endpoints
- GET /v1/price/<gtin> — PUBLIC (no token): live Walmart price for the app, the Strongsville store's own price
  (`STORE_ID` in wrangler.toml; `priceSource` "store"). Rate limited 30/min per IP and
  20 Walmart calls/min in total (`[[ratelimits]]` bindings PRICE_LIMITER and PRICE_GLOBAL_LIMITER in
  wrangler.toml; charged only on a cache miss), 6 h edge cache per GTIN, CORS GET only.
  Returns `{ok:true, price, name, brand, upc, stock, listings[], checkedAt}` or `{ok:false, reason}`;
  429 when limited, 503 (`retry-after`) when Walmart throttles/fails or the bindings are missing.
  Local dev without bindings: set `ALLOW_UNLIMITED_DEV=1` in `.dev.vars` (never in production).
  It also answers 429 (`retry-after: 3600`, `daily: true`) once the Worker's own Walmart calls of the last 24 hours reach
  `WM_DAILY_RESERVE` (500): no new call is made, cached answers still go out, and the app shows "Live price check
  unavailable. Showing the saved price." Without the Durable Object binding no call is made (503).
- GET /v1/calls — PUBLIC (no token): the Walmart calls this Worker made, `{"days": {"YYYY-MM-DD": n, ...}, "last24h": n}`
  (UTC days, 45 kept; the last 24 hours are the current hour and the 24 before it, as the pipeline counts). Every Walmart
  request of the Worker is counted before it is made (the live check and the token-gated routes below); an answer from
  the edge cache is not a call.
- POST /v1/unknown — PUBLIC (no token): `{gtins: [...]}` (20 at most; or `{gtin}`), barcodes a phone found nowhere. Each
  must pass the barcode check (8, 12, 13 or 14 digits with a valid check digit; a store's 2-prefixed number is refused);
  nothing else in the body is read; no Walmart call. 30 a minute per caller, 20 reports a minute in all, and 2,000 new
  barcodes a UTC day in all: beyond that it answers 429 `{ok: false, reason: "rate limited", daily: true, stored, known,
  refused}` and writes nothing for the refused ones (the app keeps the numbers and sends them again). A stored
  barcode's count `n` rises at most once a UTC day. Answers `{ok, stored, known}`. GET /v1/unknown returns what the
  daily lookup reads: `{ok, count, unknown: [{gtin, n, state}], matches: [{gtin, upc, n}]}` (the 300 barcodes waiting
  longest for their first lookup; `matches` are the 100 oldest matches no source has judged yet). It is built at most
  once a minute, whatever is written meanwhile.
- GET|POST /v1/learned — PUBLIC (no token). POST `{gtin, upc, title, tag}` is one phone's match of a barcode to a Walmart
  item (`tag`: 8 to 64 hex digits the phone works out from a random number of its own and the barcode; `forget: true`
  takes the phone's match back: the app's Undo), 30 a minute per caller, 20 a minute in all and 2,000 votes a UTC day
  in all (429 with `daily: true` beyond). Six phones are remembered for a barcode: a seventh is refused with 409
  `{ok: false, reason: "full"}` and none is pushed out. A match does not spread by itself; with no source, a second
  phone's vote counts only ten minutes after the first, and a match spread that way is replaced only by the pipeline's
  answer (known limit: anyone can send two tags; docs/DECISIONS.md 2026-12-22). GET is built at most every 15 minutes and
  returns only what may spread, `{ok, version, count, learned, found, names}`: `learned` holds `{gtin, kind: "match",
  upc, title, why, at}` (`why`: the source whose product name the match agrees with, or "two volunteers") and
  `{gtin, kind: "item", upc, id, title, why}` (Walmart lists the barcode under that item); `found` holds equivalents
  (`{gtin, src, brand, name, quantity, est (cents), conf, tier, basis (the basis item's barcode), basis_id}`); `names`
  holds a product name without a value. `?v=<version>` answers `{ok, version, same: true}` when nothing changed.
  Everything lives in the SQLite-backed Durable Object `Learned` (`[[durable_objects.bindings]]` + `[[migrations]]` in
  wrangler.toml; its tables are made by the class itself, so a new table needs no migration); every table is capped
  (5,000 rows, oldest out; `calls` 45 days). Without the binding the routes answer 503 and every phone keeps only its
  own matches.
- GET /lookup?token=ADMIN_TOKEN[&sync=1] — the unknown-barcode store: rows per table and their caps, the Worker's Walmart
  calls of the last 24 hours, where the pipeline's answers are read from and how far (`gen`, `seq`, `synced`); `sync=1`
  reads the next answers now instead of at the next cron tick.
- GET /health?token=ADMIN_TOKEN — config check, never prints secret values (shows STORE_ID, whether LEARNED is bound,
  GH_REPO, ANSWERS: the address the lookup's answers are read from, and WM_DAILY_RESERVE)
- GET /taxonomy?token=ADMIN_TOKEN — signed Walmart Taxonomy call; top-level departments
- GET /taxonomy/<id>?token=ADMIN_TOKEN — children of one category node
- GET /items/<id>?token=ADMIN_TOKEN&pages=N&raw=1 — test pull of product catalog for a node (read-only)
- GET /search?token=ADMIN_TOKEN&q=TEXT[&category=ID] — coverage spot-check

## Rotating keys
Generate new pair → upload public key on walmart.io (key version increments) → update WM_PRIVATE_KEY and WM_KEY_VERSION.

## Data pipeline (GitHub Actions)
Required repository secrets (Settings → Secrets and variables → Actions):
- WM_PRIVATE_KEY — full PEM from the password manager
- WM_CONSUMER_ID — Prod Consumer ID
- ANTHROPIC_API_KEY — not used since 2026-12-23: `sample_review.required` is false in `data/gates.json` (no money is spent on API credits; docs/DECISIONS.md that date), so the lines below describe the review only as it runs when that is set to true again. It was used only by the sample review before a publish (console.anthropic.com → API keys): up to 600 rows in
  calls of 300, drawn (`sample_review.new_rows_only`) from the rows the last reviewed snapshot did not have, since a refresh
  changes prices, not rows a reviewer already judged; fewer than `min_new_rows` (50) new rows means no review and no spend
  (the gate says so). A snapshot approved by hand or published under the grace was not reviewed, so the next candidate is
  judged in full. About $0.25 a review at 2026 Sonnet prices; a few dollars a year.
  Without it a finished snapshot holds and the `[review-key-invalid]` (the review API call was rejected: 401 invalid or revoked key, or 403 no permission -> replace the secret), `[review-credits]` (out of Anthropic credits -> add credits; auto-reload is off), `[review-key-missing]`, `[review-model]` (the review model is retired and no replacement could be listed -> set the `SFB_REVIEW_MODEL` variable) issue says so; `sample_review.required=false` in
  `data/gates.json` waives the review. Nothing holds forever: after `sample_review.unavailable_grace_days` (21) of the review
  being unable to run at all, a candidate that passes every deterministic gate publishes without it and the review issue stays
  open (`state/review-outage.json` on the data-store branch records since when). A retired review model (HTTP 404) is replaced by the newest
  `claude-sonnet-*` the key lists (`GET /v1/models`), recorded as `model_fallback` in the verdict.
Optional variables: WM_KEY_VERSION (default 1), SFB_REVIEW_MODEL (default claude-sonnet-5-5).

### How it runs
`pipeline.yml` runs `plan=continue` at 17 and 47 past every hour. A peek step reads only `state/run.json`, the published
manifest, `sizing.json`, `audit/latest.json` and the candidate `gates.json` through the GitHub API and ends the run when nothing
is due (no data-branch checkout). Otherwise `crawler/ci.py` runs ONE Walmart job per run, in this order: sizing pass (one call per
department, every 30 days) > crawl resume (300-minute budget, then chains `continue`) > build + gates + publish > weekly live
audit > identify refresh > store prices. Only one run executes at a time (concurrency group `pipeline`); a crawl paused by Walmart
429s (after the 45-minute back-off cap) chains the next run too, so the crawl never waits on the schedule, which stays as the
backstop. Cadence: `data/schedule.json` (per-department intervals from `state/cadence.json`, see "Refresh cadence"; floors
refresh.fixed_days 30 since 2026-10-19, with full_every_days and core_every_days 30 as the fallback; audit_every_days 7, identify_every_days 30, sizing_every_days 30, stale_days 45,
budget_min 300).

### Acceptance gates (`data/gates.json`; a null threshold = measure only)
departments_complete (every department done, kept > 0, pages within 30% of `sizing.json`), sentinels (every one of data/sentinels.json found and priced; 114 since Electronics and the Rain-X auto-care sentinel left on 2026-10-12),
live_match (500 random in-stock items — primary listing, UPC, no promo price — re-checked live in 25 calls: ≥ 90% of the rows Walmart still lists within 5% of the snapshot price, consumable and durable rates reported; rows no longer listed, and rows whose lookup answers with another seller's offer, are counted separately and never a wrong price, `live_missing_max` null), size_parse (≥ 92% of Food rows sized: a parsed size, sold by the pound, or sold each; 92.7% measured 2026-10-08),
unit_outliers (rows outside 10× of their category median: measured and reported, `unit_outliers_max` null, never holds),
line_outliers, aisle_units and carried_rejudged (2026-12-22, read from the build's `stats.json`: rows priced far above the other listings of their own line, over the rows the rule judged, with how many were withheld (not sold today, one unit, far above three single units of the same product) and how many were left as they are (sold today, several units, not confirmed); the rows left are found again at every build, so this share does not fall to zero; size-field sizes in fl oz relabelled oz in aisles sold by weight; carried-over rows today's listing rules dropped or flagged. Measure-only: `line_outliers_max`, `aisle_units_max`, `carried_rejudged_max` are null), the existing drift and count gates, and
sample_review (up to 600 rows the last reviewed snapshot did not have, in two calls of 300, judged against `data/review-criteria.md`; fewer than 50 new rows: no review; holds on systematic junk, when the 95% lower bound of the junk rate is above 5%, or at 10% raw). All pass → publish;
otherwise hold; the `[gates-hold]` issue with the report opens when the same department is held in two crawls in a row (2026-12-22). `plan=approve` publishes a held candidate.
Editing `data/gates.json`, `data/sentinels.json` or `data/categories.json` makes the next run re-evaluate a held candidate.

### Alerts (GitHub issues, label `pipeline-alert`)
One open issue per kind, updated in place, closed automatically when the condition clears. Since 2026-12-22 the owner
hears about a problem only when it needs them personally (money, a credential only they can create, a Walmart
decision): those kinds are `owner` in `crawler/alerts.py` (`KINDS`, `needs_owner(key)`), their issue starts with steps
for a phone, and only they get the weekly reminder that mentions the owner. Every other kind is `auto`: nobody is
mentioned or reminded, and the pipeline has already done what it can by itself before the issue opens. For every kind the
app keeps the last published price list and no other job stops (tests/test_ci.py, classes `NobodyIsNeeded` and
`SelfRepair`).

| Issue | Meaning | What the pipeline does by itself | Is a person ever needed |
|---|---|---|---|
| `[review-credits]` | the Anthropic account is out of credits, so the sample review cannot run | tries the review again every 6 hours; after 21 days publishes a list that passes every other gate without it | The owner: money. Buy credits ("Phone steps") |
| `[review-key-missing]` | `ANTHROPIC_API_KEY` is not set | as above | The owner: a credential. Create the key and add the secret ("Phone steps") |
| `[review-key-invalid]` | the key was rejected (401) or lacks permission (403) | as above | The owner: a credential. Replace the secret ("Phone steps") |
| `[walmart-key]` | Walmart refuses the key (401/403), the `WM_*` secrets are missing, or every run has been rate limited for 3 days | the run does not fail; jobs that call Walmart wait, the others go on; one call tries again every 6 hours and the issue closes when Walmart answers | The owner: a credential or a Walmart decision ("Phone steps") |
| `[cloudflare-token]` | the app deploy has no Cloudflare token or Cloudflare rejects it | nothing is uploaded, the live app keeps its build; every later pipeline run tries the deploy again | The owner: a credential. A token without expiry ("Phone steps") |
| `[gates-hold]` | the gates held the same department in two crawls in a row (the report is in the issue) | the first hold opens nothing: the rest publishes, the held departments keep their published prices and are crawled afresh after 7 days | No. The automatic repair reads the report; `plan=approve` still overrides |
| `[crawl-truncated]` | a department ended far short of Walmart's page count, or its id was refused, in two crawls in a row | the first time opens nothing: the department is set aside, the rest publishes, and it is crawled again after 7 days | No. If it repeats it needs a `split` or a corrected node id ("Crawl scope edits"): crawl scope, so a pull request |
| `[review-model]` | the review model is gone and no replacement could be listed | lists the current models and takes the newest; after 21 days publishes without the review | No. Set the `SFB_REVIEW_MODEL` variable |
| `[pipeline-failed]` | a run failed twice, or one job keeps crashing | a failed run is run again once (retry.yml); a job that crashes twice in a row is stepped over and tried again every 6 hours while the other jobs go on | No. The issue names the job and its error |
| `[audit-failed]` | the weekly audit could not run in 12 tries (3 days) | retries every 6 hours; a 401/403 goes to `[walmart-key]` instead | No |
| `[stale-prices]` | the published prices are older than `stale_days` and no new list is on its way (or older than twice that; the issue then says when a build or crawl that waits only for Walmart's call limit starts) | starts every refresh itself; says nothing while a crawl or build is under way, also one that waits for the call limit while the barcode lookup has its turn | No. The other open issues say what stops it |
| `[data-store-size]` | the data-store branch is past 1 GB after the pipeline removed what it can rebuild | every publish removes the candidate copy and the raw pages of the published snapshot; past 1 GB it removes them again and compacts | No, until raw pages must move: a new store (Cloudflare R2) needs the owner's yes |
| `[snapshot-archive]` | a publish could not be kept as a GitHub Release in 4 tries | the publish stands; the upload is tried again every 6 hours | No |
| `[search-gold]` | the search gold set fell below 95% on a deploy | between 90% and 95% the build is deployed; below 90% the live app keeps its build | No. Ranking or a wrong expectation is fixed in code |
| `[calls-over-limit]` | the weekly look found more than 5,000 Walmart calls on a UTC day (pipeline ledger plus the Worker's count) | the pipeline's own stop at 4,500 and the Worker's share stay in force | No. The automatic repair finds what counted past the limit |
| `[pipeline-stopped]` | the weekly look found the pipeline switched off or without a run for six hours, and switching it on and starting it did not take | the app works from the last published list | No. The automatic repair looks at why it does not start |
| `[review-junk]` | the sample review of a published list found systematic junk or a junk rate above the target (the rows are in the issue) | the list stays published; nothing is held | No. The automatic repair fixes the rule that let the rows in, or answers that they are real products; the issue closes when it has answered |
| `[deploy-failed]` | the app deploy failed twice | the failed run is run again once (retry.yml); every later pipeline run deploys again | No |
| `[deploy-mismatch]` | the live build does not match what was deployed, after two tries | as above; the live app keeps the build it had | No |
| `[tests-failed]` | the test suite failed on main twice (a cancelled run is not a failure) | the failed run is run again once (retry.yml) | No. The test or the code is fixed |

Retired on 2026-12-22 (never opened again; an issue of such a kind that is still open is closed by the next run):
`[schedule-gap]` (the pipeline is started three ways now, see "Schedule"; a gap opens nothing), `[throttled]` (the
pipeline waits 6 hours after three rate-limited runs and goes on by itself; three days of it is `[walmart-key]`),
`[audit-regression]` (the audit asks for the drifted departments to be crawled again, inside the call limit) and
`[accuracy-budget]` (the plan is made for the daily call limit; when the target does not fit, the plan is the best the
calls allow and the summary says so).

What the pipeline remembers about its own trouble is `state/health.json` on the data-store branch (crawler/health.py):
crashes per job, a refused key, rate-limited runs, departments held or cut short, a failed release upload. `plan=status`
prints it as a `- health:` line. Deleting the file makes the pipeline forget (every job is tried at once again).

### Phone steps
The same steps are at the top of each `owner` issue. Each is needed once, not on a schedule.

- **Anthropic credits** (`[review-credits]`): console.anthropic.com > Billing > Buy credits. Auto-reload is off, so it
  does not top up by itself; turning it on there makes this alert impossible, and is the owner's choice (money).
- **Anthropic key** (`[review-key-missing]`, `[review-key-invalid]`): console.anthropic.com > API keys > Create key;
  then this repository on github.com > Settings > Secrets and variables > Actions > `ANTHROPIC_API_KEY`. Anthropic's
  keys have no expiry date.
- **Walmart key** (`[walmart-key]`): sign in to walmart.io with the food bank's account and open the application. A
  notice there (key expired, access paused, a limit) is Walmart's decision to answer. A replaced key goes into the
  repository secrets `WM_CONSUMER_ID` and `WM_PRIVATE_KEY` (variable `WM_KEY_VERSION` if the version changed) and into
  the pipeline Worker's secrets of the same names (Cloudflare dashboard > Workers > the pipeline Worker > Settings >
  Variables and Secrets).
- **Cloudflare token** (`[cloudflare-token]`): dash.cloudflare.com > profile icon > Settings > API credentials > API
  tokens > Create token > template "Edit Cloudflare Workers", Token expiration "No expiration" (Cloudflare's "Create API
  token" page lists it among the choices); then the repository secret `CLOUDFLARE_API_TOKEN`.
- **Watchdog token** (no alert; optional, once): the pipeline Worker's cron starts a pipeline run after 40 idle minutes
  when it has the secret `GH_DISPATCH_TOKEN`. On github.com > profile picture > Settings > Developer settings > Personal
  access tokens > Fine-grained tokens > Generate new token: Expiration "No expiration", Repository access "Only select
  repositories" > this repository, Permissions > Actions: Read and write. Copy it into the Worker's secrets as
  `GH_DISPATCH_TOKEN`. GitHub's "Managing your personal access tokens" says of the expiration: "Infinite lifetimes are
  allowed but may be blocked by a maximum lifetime policy set by your organization or enterprise owner" (a personal
  account has no such policy), and that a token unused for a year is removed (the watchdog uses it every 20 minutes).
  Without it nothing breaks: the 30-minute schedule, the pipeline's own chaining and the weekly
  keepalive (starts a run when the pipeline has been idle 6 hours) still start runs, only later.

### Pacing (`state.pace`, data-store `throttle/`)
Every request and every 429 sleep is logged to `throttle/<run>.events.jsonl`; at the end of each crawl invocation
`crawler/throttle.py` infers whether Walmart limits per second or per minute and at what rate, writes
`throttle/<run>.analysis.json`, and sets `state.pace = {per_min, inferred, updated, run_id}`: the next run paces under that cap
(0.85× the inferred limit after 3+ 429s; +10% after a clean run; −15% after a costly one; unchanged when 429s cost under 2%;
clamped 6–48/min on top of the 1.25 s floor). A cap is never lowered on a single 429, on a run under 2 minutes, or on 429s that
came after fewer requests than a clean minute (an outage, not the cap) costing under 10%. Within a run, each 429 also lowers the
cap 15% (not below 6) and every 50 successes raise it 10% back towards the starting cap. The job summary prints one pace line per crawl.
Read a log by hand: `python -m crawler.throttle store/throttle/<run>.events.jsonl --cap <per_min>`.

### The automatic repair

No alert waits for a person unless it is theirs (docs/DECISIONS.md 2026-12-22). A new or changed alert starts
`repair.yml`; `python -m crawler.repair plan --issue N` decides (run an attempt, wait, revert, mention the owner) and an
attempt is one Claude Code session on the owner's Claude plan, started through the scheduled task `SFB repair`
(claude.ai/code/routines). It costs no money. The session opens a pull request from `claude/repair-<issue>-<attempt>`;
when the test suites finish on it, the `land` job merges it or mentions the owner. `watch.yml` follows up every six hours and
looks weekly at Walmart calls per day and at a stopped pipeline.

- Switch: `enabled` in data/repair.json. Off: no session starts and nobody is told; alerts stay open issues.
- One-time setup by the owner: the secret `CLAUDE_ROUTINE_TOKEN` (claude.ai/code/routines, task `SFB repair`, menu, Edit,
  Trigger +, API, Generate token; then GitHub, Settings, Secrets and variables, Actions, New repository secret). The
  token does not expire; Regenerate replaces it. In the same Edit dialog the task's Repository row must name
  `v3vermillion/sfb-barcode` (if the row is missing: Advanced settings, General, Repository): without it a session starts
  but GitHub refuses its push and its comments, so it ends with nothing to show (found by the first real run, 2026-12-23).
  The task's own instructions (kept on the Claude account, not in this repository) tell a session to wait for the alert
  details when they arrive a moment after it starts, to check its access to the repository first and to end at once
  without it; everything else it does is `.github/repair/prompt.md`.
- The record: comments by github-actions[bot] on the alert issue that start with `<!-- sfb-repair`. States: started,
  merged, pr (waiting for the owner), failed, no_change, owner, reverted, revert_failed, unstarted, mention.
- What may merge without the owner: only files in `auto_paths`, never `owner_paths` or `owner_json_keys`, no existing
  test file (`test_paths`), code (`code_paths`) only with a new test file, within `max_files` and `max_lines` in data/repair.json. `python -m crawler.repair gate` prints the decision for the working tree.
- Limits: two attempts per alert, `runs_per_month` sessions a month, an attempt that opened a pull request and then says
  nothing for `stale_hours` counts as failed. A session that ends with nothing to show (no pull request, no answer) was
  cut off, most likely by the Claude plan's usage limit: it is recorded as `lost`, counts as no attempt and is started
  again, at once the first time and then once every `lost_wait_hours`; after `lost_max` of them it counts.
- By hand: Actions, repair, Run workflow, issue number. Actions, watch, Run workflow for the weekly look.
- New alert kinds from the weekly look: `[calls-over-limit]`, `[pipeline-stopped]`.

### The sample review (after a publish, on the owner's Claude plan)

Since 2026-12-23 no money is spent on API credits, and no review can hold a price list (docs/DECISIONS.md that date).
`sample_review.required` is false in `data/gates.json`: a list publishes when the deterministic gates pass. The second
pair of eyes runs afterwards, free of charge:

- `review.yml` looks every three hours (`python -m crawler.planreview look`, no AI). For the list that is published
  now it reads `build/published/review-sample.jsonl` on the data-store branch (up to 600 rows the build drew from the
  rows new since the previous list; fewer than 50: nothing to judge) and starts one Claude Code session through the
  scheduled task `SFB repair` (the `fire` job; the same `CLAUDE_ROUTINE_TOKEN`). The session follows
  `.github/review/prompt.md`: it judges every row against `data/review-criteria.md` in batches of 300 and pushes one
  file, `review/verdict.json`, to the branch `claude/review-<version>`.
- The next look checks that file against the sample (every row covered, junk rows only from the sample) and decides
  with the same plain code as before (`crawler/review.py` `decide`: systematic junk, the 95% lower bound above
  `max_junk_rate`, or the raw rate at `hard_max_junk_rate`). A pass is only logged. A fail opens `[review-junk]` with
  the rows, which starts the automatic repair; the issue closes once the repair has answered (a merged fix, or "nothing
  to change"). No later review looks at those rows again (each list's sample is the rows new to it): the test in the
  fix is the check that they are gone.
- Nothing waits for it. A session the plan's usage limit cut off leaves no verdict: another is started after
  `retry_hours` (12), at most `tries` (3) for one list and `per_month` (8) in 30 days, and then that list goes without
  a review. A verdict that does not fit the sample is thrown away the same way. The branch is removed when another
  list is published.
- The record is GitHub's own: the `fire` runs of the workflow (their title is `review <version> try <n>`), the verdict
  branch, and the alert issue. Switch: `review.enabled` in data/repair.json. By hand: Actions, review, Run workflow
  (empty version: look now; a published list's version: start its session, which counts as a try).
- The scheduled task's own instructions (kept on the Claude account) send a session to `.github/repair/prompt.md` when
  its start message names an alert issue and to `.github/review/prompt.md` when it names a price list.

### Walmart's daily call limit (`walmart_calls` in data/schedule.json, crawler/quota.py)

Walmart's terms allow 5,000 calls a day on the key. The pipeline counts every call it makes (every HTTP attempt, a 429
or a retry included) in `state/calls.json` on the data-store branch, per UTC hour and kind of work, and stops before
`per_day - reserve` (4,500) in any `window_hours` (24) in a row; the reserve (500) is left to the app's live check and
manual probes, which the Worker counts itself (below). At the limit a crawl or a store-price pass saves what it has and waits; the
gate's live check, the audit and sizing do not start without room for all of their calls. Nothing is chained and nothing
alerts: the 30-minute peek reads the ledger and the run summary says "Walmart call limit: N of 4500 ... waits until about
<time> UTC". `plan=status` prints calls per day for the last 14 days; the file's `days` object holds 45. To change the
limit, edit `walmart_calls.per_day` or `reserve` (the owner's decision). The Worker counts its own calls and stops at
the same reserve (since 2026-12-22: `WM_DAILY_RESERVE` in pipeline/wrangler.toml, kept equal to `reserve`; `GET /v1/calls`
shows them per day; the weekly look of watch.yml, crawler/repair.py `_watch_calls`, adds them to the pipeline's days),
so the two together stay under 5,000. The daily barcode lookup may use `lookup_per_day` (200) of
the 4,500; when barcodes wait for a Walmart lookup the ledger says how many (`lookup_wants`) and every other job stops
that many calls short of the limit, otherwise nothing is held back.

### Unknown barcodes (crawler/lookup.py, `lookup` in data/schedule.json; docs/DECISIONS.md 2026-12-22)

The app sends every barcode it finds nowhere to the Worker (the number only). The pipeline's last job, `lookup`, runs
once a day (`plan=lookup` runs it by hand; it also takes the turn of a job that waits for Walmart's call limit):
it reads `GET /v1/unknown` from the Worker (address: the `LIVE_CHECK_URL` repository variable, the one the app is built
with; without it the job only says "no worker address"), looks each barcode up (the published list; Walmart by barcode
inside its allowance; identify's monthly product files; the Open Facts API, no key; USDA's API only with the optional
`FDC_API_KEY` secret) and judges volunteers' matches against the product name it found. On the data-store branch:
`lookup/state.json` (every barcode followed: 1,000 at most still waiting for an answer, `max_waiting`, and 4,000 in
all, `max_answers`), `lookup/latest.json` (the last run: counts, calls, notes, `waiting`, `not_taken`, `gave_way`,
status `ok` | `waiting` | `unreachable` | `no worker address`) and the public log the Worker's cron reads
(`lookup/answers.json` = `{gen, seq, page_size, updated}`, `lookup/log/g<gen>-<page>.json`; a lost state file, a state
that does not match the published index, or another `page_size` starts a new generation, never a used one). The run
summary has one line, "barcode lookup: N waiting at the Worker, N looked up (...)"; when new barcodes found no room it
says "N new barcodes NOT taken for lack of room" (they wait at the Worker; a full waiting list first gives the places
of the barcodes tried most often without an answer to new ones). Nothing alerts (the job raises no alert kind of its own): a
source that is down, a full allowance or an unreachable Worker leaves the barcodes waiting and the job comes back in 3
hours instead of 24. It is one of the jobs that call Walmart (`WALMART_JOBS` in crawler/health.py and crawler/quota.py):
while Walmart refuses the key it waits like the others, a refusal met during its own calls is remembered
(`walmart_error` in `lookup/latest.json`, `[walmart-key]`), and a lookup that crashes twice in a row is stepped over for
6 hours. Walmart's daily limit never keeps it from starting: it has its own allowance and lets the barcodes wait. To see what phones are
given: `GET /v1/learned`. To see whether the Worker follows the log: `/lookup?token=...` (`seq` equals
`lookup/answers.json`'s `seq` within 20 minutes of a run, 60 answers a tick).
Optional USDA key (the job works without it): on a phone, open api.data.gov/signup, enter a name and e-mail, copy the key
from the e-mail; GitHub → the repository → Settings → Secrets and variables → Actions → New repository secret, name
`FDC_API_KEY`, paste, Add secret.


Publishing what is finished first: while the published prices of a department the crawl has finished are older than
`stale_days` (the department's own date in the published manifest, not the date of the last publish), a crawl ends
between two departments (no unfinished department has a page or a cursor): when it is paused at the limit there, or,
while it is running, when the last publish and the start of the crawl are both `finished_first_hours` (12, data/schedule.json) or more
ago. `state/run.json` then lists only the
finished departments (`deferred` names the others, `plan_was` the plan it began as), the next run builds, checks and publishes
them, and the deferred departments are crawled as the next refresh. A department is not begun on less than `min_run_calls`
of the day's calls, so the pause usually falls between departments.

### Holds and retries
A held candidate stands until `data/gates.json`, `data/sentinels.json` or `data/categories.json` changes (the candidate's
`gates.json` carries their hash), it is approved, or a newer crawl of its departments replaces it. A hold stops nothing else
(2026-12-22): other departments are crawled and published when due, the weekly audit, identification and store prices go on.
The held run's own departments are left alone for `hold_recrawl_days` (7) so `plan=approve` or a rule fix has a week; after
that they are crawled afresh as soon as they are due. A rule fix does not wait out the week (2026-12-23): every hold records
the build rules its candidate was built by (`rules` in `gates.json`, `state.held_over` and `manifest.held`; crawler/process.py
`build_hash`: the listing rules plus process.py and valuation.py), and once they differ from today's a candidate whose raw
pages are still on disk is built again (no crawl; the gates run again), and departments whose pages are gone are crawled with the next
refresh when every gate they failed is one the build decides (`BUILD_GATES` in crawler/ci.py: the count, drift, sentinel and size gates).
A hold Walmart caused (a crawl cut short, the live check) or a failed review keeps its week whatever changes. A hold that only some departments of a run cause (cut short, or the
live check fails because of them) sets those aside: they keep their published rows (`manifest.held`), the rest publishes,
and `[gates-hold]` opens naming them once the same department is held in two crawls in a row. `plan=status` prints a `- hold:` line with what is held and for how long.
An alert issue that needs the owner personally (an `owner` kind, see "Alerts") and is open for a week gets a reminder comment mentioning the owner, then one a week; no other kind is ever reminded (`alerts` in data/schedule.json;
`python -m crawler.alerts remind --dry-run` shows what would be posted). A hold marked `transient` (live check or review unavailable: key missing or rejected, credits, model, API) is rechecked after 6 hours.
`peek` prints `work=inspect` when `state/run.json` is unreadable so the full job runs and fails loudly (after two such runs, every 6 hours). The pipeline-failed issue
is resolved only by a run whose Run step succeeded with no job left that keeps crashing (a peek-only run clears nothing). Alerts from Finish win over Run over peek.
`identify/latest.json` is a marker written by the identify plan (git keeps no file times). A skipped audit (no eligible rows) is
remembered in `audit/latest.json` and waits a full period; an audit that errored writes nothing and retries next run.
Rows whose per-unit price is more than 10× off their category+unit median keep their item price but lose the per-unit price
and carry the flag `unit_price_suspect`; the `unit_outliers` gate reports the raw share (measure-only until parsing improves).

### Schedule
The schedule fires, though GitHub delays and drops scheduled runs, so they come hours apart rather than every 30 minutes
(2026-10-14: five hours between scheduled runs, and nothing for 3.5 h after a failed run, which does not chain). A
scheduled run that arrives while a crawl is running waits in the `pipeline` concurrency group and is cancelled when the crawl's
chained run takes its place (cancelled runs with 0 jobs in the Actions tab): by design.

**Watchdog.** The pipeline Worker (`pipeline/src/index.js`, cron `*/20 * * * *` in `pipeline/wrangler.toml`) is the second
trigger: every 20 minutes it lists the newest pipeline runs through the GitHub API and, when none is queued or running and
the newest started more than `WATCHDOG_GAP_MIN` (40) minutes ago, dispatches `plan=continue`. A run with nothing due stops
after its peek, so an unneeded kick costs seconds. It needs the Worker secret `GH_DISPATCH_TOKEN` (above, created once
with no expiry). Third way in: the weekly keepalive workflow starts `plan=continue` when the pipeline has not run for six
hours (it never switches on a workflow a person switched off). `[schedule-gap]` is retired (2026-12-22): it asked for the
token after the fact, and fired falsely after a deliberate switch-off.

### Store prices (Strongsville, store #2266)
`data/store.json` names the store. A row the store does not carry (about 60% of consumable rows) is asked again after
`not_carried_every_days` (90), not the tier's 28 or 56 days, so each pass is less than half the size and carried rows get
their shelf price refreshed sooner. After a publish, when no crawl, build, audit or identify is due, `decide()` runs the
`store` job: `crawler/storeprice.py refresh` asks Walmart for the store's own price and stock of every barcode row of the
snapshot, 20 per call, consumable departments first and the oldest check first, within the crawl budget, and chains the
next run while rows remain (`store_prices/2266.jsonl.gz`, `store_prices/latest.json`). The next build shows the store
price of every row checked within its tier's `max_age_days` (42 for Food, Household Essentials, Personal Care and Health
and Medicine; 70 for Baby, Pets, Beauty, Premium Beauty and Pharmacy; `data/store.json` tiers), keeps Walmart.com's in `online_price`, and flags it `store_price`;
the app labels it "Strongsville Walmart shelf price". The live_match gate and the weekly audit compare store-priced rows
with the store's live price. Manual: Actions → pipeline → plan `store`. At about 8 calls a minute a pass over a million
rows takes several days of pipeline time; consumable departments come first so food and household items are covered
soonest. `store-price-probe.yml` (manual, read-only) re-checks which store id the API returns near a ZIP code.
Chunks Walmart cannot serve: an HTTP 400 "Results not found" or a 502 on every attempt (certain ids make the store lookup
fail server-side; runs 58-61 died on the same 20 ids) splits the chunk in halves down to single ids, with one retry per
call during the split. A single id refused with 400 is recorded as gone; one that still fails with a server error is
recorded with `e` (the status) and asked again after 7 days (`ERROR_RETRY_DAYS`) so it is neither shown as a store price
nor first in line every run. Two whole chunks in a row failing on server errors is an outage: the pass stops with
`Unavailable`, what it priced is saved, the run ends normally and the schedule retries later; it does not open an issue.

### Search gold set
`data/gold-search.json` holds 385 queries as volunteers type them, each with the words the right item must contain (and a
size when the query states one). An everyday word ("green beans", "tuna", "dish soap") also says what must lead: `top`
(how high the right item must rank), `first` and `top3` (what the first result, or any of the first three, must not be:
over `max_price`, a case or multipack with `single`, larger than `max_size`, carrying a word listed in `not`) and
`distinct` (no product twice). The ceilings describe the kind of item with room for prices to move; when one fails,
read the miss in the summary ("the first result $5.58 is over $1.5") before changing it. deploy-app runs `app/tools/gold.mjs` on every real pack (not the fixture): the summary
lists every miss with the top 3 found; below 95% opens `[search-gold]`, below 90% the step fails and the live site keeps
the previous build. Locally: `node --max-old-space-size=6144 app/tools/gold.mjs --db app/dist/db`. When a volunteer
reports a wrong result, add it as a query first, then fix the ranking (app/public/js/db-worker.js) until it passes.

### Crawl scope edits, split departments, early ends
An edit of `data/categories.json` applies to the crawl in progress (`crawl.sync`, printed as `scope:` lines in the run log):
a department removed from `departments` is `dropped`; one given a `split` (a list of Walmart child node ids) is re-crawled
as those nodes, each with its own cursor, under `raw/<run>/<dept>/<node>/`; other finished departments are untouched.
Sizing covers each node and records the department as their sum. Walmart has ended department listings early (Home stopped
at page 1,830 of 31,781): an end with many hits left is retried from the next cursor, and a crawl that still ends short of
(1 − `dept_size_tolerance`) of Walmart's page count is `truncated`; a category id Walmart refuses is `failed`. Both set
the department aside (the rest publishes) and it is crawled again after `hold_recrawl_days`; the second time in a row opens
`[crawl-truncated]`, and the fix is then the scope in `data/categories.json`.

### Other automation
- `keepalive.yml` (weekly): re-enables the scheduled workflows through the API and touches `.github/keepalive` when main has
  had no commit for 45 days, so GitHub never disables the schedules after 60 quiet days.
- `tests.yml`: Python and app unit tests on every pull request and push to main; a failed run on main is run again once (retry.yml) and a second failure opens `[tests-failed]`.
- `retry.yml`: runs a failed run of the pipeline, the tests on main or the app deploy again once (only its failed jobs); the failure alerts of those workflows wait for that second attempt (`github.run_attempt > 1`).
- Price history: `data-store:history/` (`baseline-<run>.jsonl.gz`, `changes-<run>.jsonl.gz`, `index.json`); see docs/HISTORY.md.
- Weekly audit results: `data-store:audit/<date>.json` and `audit/latest.json`.
- Department sizes: `data-store:sizing.json`.
- Merge rule while a crawl runs: `tests/fixtures/run-live.json` (the live state) must resume through `decide()` and `continue`
  in the suite, and the scratch dry run must replay a copy of the real data-store through the new code without an exception.

Run manually: Actions tab → pipeline → Run workflow → plan (continue | core | full | approve | identify | audit | size | status | rollback | store).
Working data: branch `data-store` (state/, raw/, build/, identify/, history/, audit/, sizing.json). Report for the latest build:
`data-store:build/candidate/report.md`. Published snapshot: `data-store:build/published/`.

## Google Play (optional: the same app as an Android listing)
The PWA installs from Chrome on Android today (the Install hint on the home screen). A Google Play listing wraps the same
site in a Trusted Web Activity (TWA): an Android app that opens the site full screen, no browser bar, updating with every
deploy. Owner actions, all from a phone or a browser:
1. A Google Play developer account (one-time fee, identity check) and a package name, e.g. `org.strongsvillefoodbank.sfbvalue`.
2. Package the app with PWABuilder (pwabuilder.com → the app's URL → Android → "Generate"): it reads the manifest (name, icons,
   `orientation: any`, colours) and produces the signed .aab plus the signing key's SHA-256 fingerprint and an
   `assetlinks.json`. Keep the signing key in the password manager.
3. Set the repository variable `ANDROID_ASSET_LINKS` to that `assetlinks.json` content (a JSON array naming the package and
   fingerprint). The next deploy writes it to `APP_URL/.well-known/assetlinks.json`; without it the TWA shows a browser bar.
   When Play's own signing replaces the upload key, add Play Console's fingerprint to the same array.
4. Upload the .aab in Play Console. Listing needs: the privacy policy URL `APP_URL/privacy.html` (the app stores everything
   on the phone; only a barcode number leaves it: for the live check, for a barcode found nowhere, and with a match a
   volunteer makes, which also carries the matched item's name and a tag that names nobody), the camera permission declared as
   "barcode scanning", icons (`app/public/icons/`) and screenshots (`docs/screens/`). Data safety: no personal data collected.
5. Volunteers who installed from Chrome keep working; the Play app and the browser install share nothing (separate storage),
   so a phone should use one or the other.
The app's own address must be final first (moving the site to the food bank's domain invalidates the asset links and the
offline data alike; READINESS step 24).

## App (Cloudflare Workers static assets, deployed by GitHub Actions)
Code: `app/`. Workflow: `.github/workflows/deploy-app.yml` (runs on app changes, after every pipeline run, or manually).
Every build carries a build key in `$APP_URL/build.json` (a hash of the app code, the repo's build inputs, the published
snapshot and the equivalents table). After a pipeline run it deploys only when that key differs from the live one, and every
deploy is verified by polling `build.json` and `db/current.json` for the new build; a failed deploy is run again once (retry.yml); after that mismatches open `[deploy-mismatch]`,
failures `[deploy-failed]`, and a missing or rejected Cloudflare token opens `[cloudflare-token]` at once. Deploys queue rather than cancel each other. The pack version is `<snapshot>-<hash>`, so an
equivalents refresh or a builder change reaches phones as a new version.
Optional repository variable: APP_URL — the app's address (default `https://sfb-barcode.forgetraining.workers.dev`); change it
when the Worker moves to the food bank's account and custom domain.
Required repository secrets (Settings → Secrets and variables → Actions):
- CLOUDFLARE_API_TOKEN — API token with "Workers Scripts: Edit" (Cloudflare dashboard → My Profile → API Tokens → Edit Cloudflare Workers template)
- CLOUDFLARE_ACCOUNT_ID — Workers & Pages → Overview → Account ID
Optional repository variable: LIVE_CHECK_URL — the pipeline Worker URL (e.g. `https://sfb-valuation.<account>.workers.dev`).
Without it the app hides the live check and says "Not configured" in Settings.

Data source: the published snapshot on `data-store` (`build/published/items.jsonl.gz` + `identify/equivalents.jsonl.gz`).
If none is published yet the workflow builds the synthetic 760k fixture (nothing in the interface says so; tally lines
and Recent items priced from it are dropped when a real price list opens).
Manual run: Actions → deploy-app → Run workflow → data = auto | fixture | snapshot, deploy = true/false.

After the first deploy the app is at `https://sfb-barcode.<account>.workers.dev` (rename or add a custom domain in the
Cloudflare dashboard). Volunteers open it once online and "Add to Home Screen"; everything then works offline.
The app checks `db/current.json` on each launch and downloads a new snapshot in the background: food and essentials always, the other departments as the volunteer's download choice allows (Settings › Prices; by default only on a reported Wi-Fi or after "Download now", docs/DECISIONS.md 2026-12-22). It shows the price date,
turns the banner amber after 40 days without new prices and red after 60 (the list is rebuilt monthly), with an "Update now" button; it asks the browser for
persistent storage on every platform. There is no Web Push (iOS cannot refresh data in the background from a push).

Local: `cd app && npm run fixture && npm run build && npm run serve` → http://127.0.0.1:8787/.
Tests: `npm test`. Performance numbers: `npm run measure` (Playwright, 4× CPU throttle; add `--video build/barcode.y4m`
for a fake camera, made by `node tools/make-barcode-clip.mjs`). Screenshots: `npm run shots`. Both take `--browser webkit`
(iPhone's engine). From the phone: Actions → app-browsers → Run workflow compares Chromium and WebKit on the 760k fixture
(summary table plus screenshot artifacts; nothing is deployed).

### Rate limit bindings for the live check
`pipeline/wrangler.toml` declares two `[[ratelimits]]` bindings (PRICE_LIMITER per IP, PRICE_GLOBAL_LIMITER for
the whole key). On the first deploy after this change Cloudflare creates them automatically; nothing to configure
in the dashboard. `namespace_id` only has to be unique within the account. `/health` reports whether both are bound;
without them the public route answers 503 instead of spending the Walmart key without a cap.

### Refresh cadence (since 2026-10-14; fixed at 30 days since 2026-10-19)

**Since 2026-10-19 `refresh.fixed_days` (30) in data/schedule.json puts every department on one 30-day interval**: the
planner below writes that interval for every department, always "fits"; the weekly
audit still measures drift (`audit_match_min` is null, so it only measures). Set `fixed_days` to 0 to return to the measured
intervals. With everything due together, each refresh is a full crawl (about four days at 8 calls a minute), followed by the
gates, the publish and deploy-app; phones pick the new price list up on their next launch online, when they come online,
or when the app is brought back to the foreground (every four hours at most).

Each department is re-crawled on its own interval, `state/cadence.json`, written by the weekly audit from the drift it
measured (`audit/drift.json`: per department, the share of prices still within tolerance and the age of the rows). The
planner (crawler/cadence.py) keeps every department's cycle-average accuracy at `refresh.target_close_rate` with the
fewest calls that fit `refresh.crawl_share` of the daily Walmart quota; until a department has `prior_weight` row-days of
evidence it is never crawled more often than the legacy cadence (consumable 7 days, durable 30); intervals run from
`refresh.min_days` (5) to `refresh.max_days` (120, raised from 60 on 2026-10-14 so a department measured as static is
crawled four times a year, not six). The run summary of
every audit prints the plan. The budget is `refresh.crawl_share` of the daily call limit (`walmart_calls.limit`, 4,500),
not of what the pace would allow; when the target does not fit, the plan is the best the calls allow and no issue opens
(2026-12-22). When an audit finds prices below `audit_match_min`, the departments that drifted are crawled again as soon as
they are `refresh.min_days` old (`recrawl` in `state/cadence.json`). `plan=core` and
`plan=full` from the Actions tab still crawl by hand. `volunteer_hours` in data/schedule.json (time zone, days, from, to,
per_min) is meant to cap the pipeline's pace while volunteers may be using the app's live check, which shares the
Walmart key: set the food bank's real hours there. Not applied yet: the pipeline never read the setting, and turning it
on needs the pace analysis to tell a capped run from a clean one first (docs/DECISIONS.md 2026-10-21).

Store prices (data/store.json `tiers`): only the listed departments are priced, on their tier's cycle, and only Walmart's
own in-stock offer counts; `store_prices/latest.json` `by_dept` shows how often the store price differed from
Walmart.com's in the last pass.

### Rollback (last three published snapshots)
Every publish uploads `build/published/*` (shards as they are) to a GitHub Release tagged `snapshot-<version>` (not marked
latest) and deletes all but the newest three (`crawler/releases.py`). To put an earlier one back from a phone: Actions →
pipeline → Run workflow → plan `rollback`, `rollback_to` = `previous` (the newest kept snapshot that is not live; run it
again to go forward) or a version from the repo's Releases page. The run downloads it, checks the manifest and that every
item reads back, replaces `data-store:build/published/` (manifest gains `rolled_back` {from, to, at}) and pushes; deploy-app
then ships it, and phones treat any live version other than their own as an update (older or newer), so it arrives through
the normal "Update now" banner. The crawl state and any candidate are untouched. After a rollback, new crawls (start-refresh /
start-core / start-full) wait `rollback_pause_days` (7) so the restored prices stay live while the cause is fixed; a crawl already running
continues, and its publish would replace the rollback, so fix the cause (rules, thresholds) first or run plan=core/full when
ready. A refused rollback (unknown version, incomplete download) changes nothing.

### Data-store size (GitHub limits)
GitHub rejects any pushed file over 100 MB and warns over 50 MB. `store.write_jsonl_gz` writes any `.jsonl.gz` whose
compressed size passes 45 MB as shards `<name>.s000`, `<name>.s001`, ... (each a complete gzip stream; concatenated they
are one valid stream), and every reader (`store.iter_jsonl_gz`, `app/tools/build-db.mjs`) accepts either form. The first
candidate (773k items, 2026-10-08) was already 57 MB, and published lists hold 2.4-2.6 million items (four shards on
2026-10-21), so the items file is always sharded. `store.checkpoint` refuses to commit
or push when any file passes 95 MB and names it. Every pipeline run prints the branch size by top-level folder in its
summary. Every publish removes the candidate's copy of the item list and the raw pages of the published snapshot (both can
be rebuilt; a held candidate is never touched); past 1 GB the run removes them again and compacts, and `[data-store-size]`
opens only when the branch is still past 1 GB after that.

