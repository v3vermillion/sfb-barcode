# Other food banks and other stores: a proposal

Written 2026-12-22 for the owner. **Nothing here is built or decided.** Four questions: what is specific to this food
bank today, whether one pipeline can serve several food banks, how Kroger could be added, and what Walmart's terms say
about sharing the data. Repository facts carry `file:line` (at this document's commit); outside facts carry a link and
the date read. The main text reads in about ten minutes; the appendices hold the full lists. It replaces the sketch
under "Another food bank" in docs/READINESS.md.

**Owner's answers, 2026-12-22** (questions 1, 2, 5, 6, 7, 8 and 9 below; 3 and 4 are still open). They change the plan
in five ways, each marked where it applies: plan as if Walmart says yes, with **one generic app** and a database broad
enough that almost no scanned barcode lacks a price; **nothing is given to another food bank until Walmart's yes is in
writing**; the verse stays for every food bank, with no setting; remembered matches are shared, and the
unknown-barcode loop is built (docs/DECISIONS.md 2026-12-22); Kroger waits.

## The short version

1. **Walmart's terms come first.** The terms I could read say the API is "solely for the purpose of advertising
   Walmart.com products online", limit calls to 5,000 a day, and forbid passing "any product information" to "any third
   party partner, network or agency". Several clauses already touch today's own use, before any second food bank
   (section 4). I am not giving a legal opinion: the owner reads the terms and asks Walmart. Until Walmart answers, I
   would not offer the app to anyone.
2. **If Walmart allows sharing:** one central pipeline, one national price list, and a small store-price file per
   food bank. The measured quota carries about four Walmart stores (section 2).
3. **If Walmart allows only each organisation for itself:** each food bank needs its own Walmart key and its own copy.
   That needs someone technical at every food bank, so few will do it.
4. **Either way, one cheap step helps:** move everything that says "Strongsville" into one settings file. Appendix A
   lists 42 entries.
5. **Kroger:** free, open to anyone, 10,000 product calls a day: confirmed. But its rules forbid building a price
   database and "Comparing products/prices among other retailers", so it can only be a live lookup, and even that needs
   an answer from Kroger first (section 3). The nearest Kroger to Strongsville is 46 miles away; this is for food banks
   elsewhere.

## 1. What is specific to this food bank

The full list with file and line is appendix A. By kind:

- **Branding (16):** the names "Strongsville Emergency Food Bank" and "SFB Value"; "1 John 4:19" on the home screen,
  under the tally and in full under About; the food bank's name in the tally's shared text; the icons and the 62
  launch images, which are pictures of the launch screen with the name in them; the privacy page.
- **Configuration (9):** the home store (#2266, 8585 Pearl Rd) in `data/store.json` and again as `STORE_ID` in the
  Worker; ZIP 44136 in the store probe; volunteer hours (weekday mornings, Eastern); the staleness thresholds (40 and
  60 days); the quantity limit (99).
- **Data (5 files):** the list of other chains' store brands is regional (Giant Eagle, Heinen's and Marc's are
  Northeast Ohio chains). The sentinels, scope, price ceilings ($150 and $100), gates and gold set describe Walmart's
  catalog, not a food bank, and stay shared.
- **Infrastructure (12):** the address `sfb-barcode.forgetraining.workers.dev`, the two Worker names, the Cloudflare
  account, the Walmart and Anthropic keys, the remembered-matches store, the alert recipient.

Three findings from making the list:

- **Nobody is mailed.** Alerts are GitHub issues labelled `pipeline-alert` in this repository
  (.github/actions/alert/action.yml:30). Another food bank would never hear that its prices are late, except from the
  app's own banner.
- **"The food bank's phones" has no definition.** Remembered matches go to one store that any caller of the Worker can
  read and write (pipeline/src/index.js:80 answers every origin; pipeline/wrangler.toml:25-27).
- **One stale name, corrected 2026-12-22.** The Worker's watchdog named `v3vermillion/sfb-valuation`
  (pipeline/wrangler.toml `GH_REPO`; the repository is `sfb-barcode`). It now names this repository; the Worker's cron
  also reads the daily lookup's answers from that repository's `data-store` branch, so the name matters twice. The
  alert text in crawler/ci.py that says where to add the token names the **Worker** `sfb-valuation`, which is still
  the Worker's name (pipeline/wrangler.toml:1), so it was right and is unchanged. The screenshot tool's default
  address was the app's earlier one and is corrected too (app/tools/readme-shots.mjs).

**Where the settings would live:** one file per food bank, for example `data/foodbanks/strongsville.json`, holding
the name, app name, contact, address, Walmart store (id, label, ZIP), volunteer hours,
regional brands and who is told when prices are late.

**Build time, not run time.** The phone reads the Home Screen name, icon and launch image when the app is installed;
they cannot change afterwards. And the phone ties offline data to the address (DECISIONS 2026-10-07: "offline data
does not follow an origin change"). So each food bank gets its own address, built from the same code and its own
settings file. A picker inside one shared app would be less work, but every phone would show the same name and icon.

## 2. One pipeline, or one per food bank

### What the numbers say

| Walmart calls | Per day | Source |
|---|---|---|
| What the key has allowed in practice | about 11,000 (7 to 8 a minute) | DECISIONS 2026-10-14 |
| What Walmart's written terms allow | 5,000 | appendix B, clause B |
| Monthly full crawl, averaged over 30 days | about 1,500 (four days at the full rate) | docs/RUNBOOK.md:258 |
| One store's shelf prices | about 1,500 | DECISIONS 2026-10-14 |
| Weekly audit, gates, sizing | under 20 | crawler/qa.py:59, data/gates.json |
| The app's live check | capped at 20 a minute, no daily cap | pipeline/wrangler.toml:42-45 |

The national list costs the same however many food banks use it. Each extra **store** costs about 1,500 calls a day,
plus a first pass of about four days of the whole key (my estimate: 1,500 × 28 days ≈ 42,000 calls).

| Stores | Calls a day (1,520 + 1,500 per store) | Of 11,000 measured | Of 5,000 written |
|---|---|---|---|
| 1 (today) | 3,020 | 27% | 60% |
| 2 | 4,520 | 41% | 90% |
| 3 | 6,020 | 55% | over |
| 4 | 7,520 | 68% | over |
| 5 | 9,020 | 82% | over |
| 6 | 10,520 | 96% | over |

So: **about four stores** if the measured rate holds and about 30% is kept back for live checks, retries and Walmart's
slow days; six is the ceiling with nothing left over; **two at most** if Walmart holds the key to the written 5,000.
Food banks that share a store cost nothing extra. A food bank beyond the limit can still get the national list offline
and its own store's price through the live check when online.

What I am unsure of: the 1,500 figure predates the rule that asks about not-carried items only every 90 days, so the
real cost may be lower. Nobody has measured live-check traffic with real volunteers; the 20-a-minute cap would allow
28,800 calls a day, more than the whole key, so several food banks would each need a cap.

Hosting is not the constraint. Cloudflare's free plan gives 100,000 Worker requests a day, and static files such as
the price list (about 139 MB per phone in the December review) are "free and unlimited"
([Workers pricing](https://developers.cloudflare.com/workers/platform/pricing/), read 2026-12-22). GitHub's standard
runners are free "in public repositories"
([Actions billing](https://docs.github.com/en/billing/concepts/product-billing/github-actions), read 2026-12-22). The
sample review costs about $0.25 a candidate (docs/RUNBOOK.md:60) and does not grow with food banks.

### The three shapes

**A. Each food bank runs its own copy:** own Walmart key, own fork, own accounts (READINESS.md: half a day of work,
about a week of waiting). No data passes between organisations, each answers to Walmart for itself, and one food
bank's trouble does not reach another. But every food bank needs a technical person for setup and for every alert
afterwards, and every copy crawls all of Walmart again.

**B. One central pipeline: a national list plus a file per store.** Store prices are already saved per store
(`store_prices/<store_id>.jsonl.gz`, crawler/storeprice.py:8), but the build writes one store's prices into the list
itself (app/tools/build-db.mjs:123-128), so today's list is Strongsville's. The change: ship the national list once
and a small file of one store's prices beside it. A food bank then needs nobody technical. But one Walmart key, one
Cloudflare account and one person stand behind every food bank; if Walmart ends the key, everyone stops; and this is
the sharing the terms speak about.

**C. A hosted service with sign-up:** B plus accounts, self-service settings and support. Someone must operate it, pay
once it outgrows free plans, and answer alerts for strangers. Too early: there is no second food bank yet.

**Privacy under B or C.** The live check sends the barcode to the Worker, which also sees the phone's IP address for
rate limiting (pipeline/src/index.js:119). One operator would see every food bank's lookups, and the privacy page's
"the food bank's price service" (app/public/privacy.html:53) would no longer be true. Remembered matches would be
shared across food banks unless each gets its own store; wider sharing may even be wanted, since a match only says
"this barcode is that Walmart item".

**Addresses.** Volunteers must install from the final address. Moving later means every volunteer reinstalls and
loses the tally on the phone. Strongsville's own permanent address is still open (READINESS.md item 1).

### Recommendation

B, in small steps, **only after Walmart's written answer**. If Walmart says each organisation must hold its own key,
fall back to A and make the copy as easy as the settings file allows. Not C.

### The plan after the owner's answers (2026-12-22): one generic app, one broad database

The owner: "No specific food banks yet. Plan as if Walmart says yes: one generic app with a database broad enough
that almost no scanned barcode lacks a price. Don't give it to another food bank until Walmart's yes is in writing."
This is shape B with one app for everyone instead of one address per food bank. **A plan; only the loop in point 2 is
built.**

1. **One generic app.** The same build for every food bank: the same name, icon and verse, no per-food-bank address
   or branding. What still differs per food bank is small: which Walmart store's shelf prices it sees (a choice on
   first launch, default Walmart.com prices) and nothing else. The settings file of section 1 shrinks to the store
   list; Appendix A's branding rows (kind B) stay as they are.
2. **"Almost no scanned barcode lacks a price" is a number to measure, not a scope to guess.** Built 2026-12-22: every
   barcode the app finds nowhere is sent to the Worker (the number only), and once a day the pipeline looks it up
   (the price list, Walmart by barcode, USDA, Open Food Facts) and gives every phone what it found
   (crawler/lookup.py). How many barcodes are reported a day, and how often each, is the measure of what the list
   lacks (the Worker keeps a count per barcode, `/lookup` shows the totals), and the kinds of answers say where the
   gaps are:
   - *Walmart lists it, the price list does not hold it* → a crawl-scope gap. Today's scope is 15 departments
     (data/categories.json: nine consumable ones, and Party & Occasions, Seasonal, Home, Toys, Office Supplies, Home
     Improvement), 2.36 million items, with a price ceiling of $150 for consumables and $100 for durables. Not crawled:
     Clothing, Electronics, Sports & Outdoors, Books, Auto & Tires and the rest of `not_crawled`. A department is added
     only when the reports show donors give its items, because every department costs calls from the same 4,500 a
     day, and the whole list must still be re-crawled every 30 days. **data/categories.json is not changed now.**
   - *Another source names it, Walmart does not sell it* → an equivalent value, by the rules of the monthly
     equivalents. The monthly files hold USDA Branded Foods only for the chains of data/brands.json and Open Facts
     rows tagged as sold in the US; the daily lookup also asks the Open Facts API for single barcodes (and USDA's with
     a key). For many food banks the next step is the whole USDA Branded Foods file as a slim barcode-to-name index
     written by the monthly identify job (no key needed; not built, because it could not be tested at full size here),
     and the lookup's answers joining the monthly pack so they leave the Worker's list of 5,000.
   - *Nothing knows it* → it spreads only as a match two volunteers agree on. That remainder is the honest floor.
     **Known limit (docs/DECISIONS.md 2026-12-22, second entry):** nobody signs in, so "two volunteers" means two phone
     tags, and anyone who sends two tags (ten minutes apart) can make a wrong match spread for a barcode that is not in
     the price list. The phone's own list and its own match always win, and a source's answer replaces it. With more
     food banks more strangers hold the app, so before the app goes to a second food bank this needs a decision:
     accept it, or spread such matches only inside the food bank whose phones made them (the per-food-bank settings of
     section 1 would carry the group's name; not built).
3. **Calls.** The lookup is held to 200 Walmart calls in any 24 hours, inside the pipeline's 4,500
   (`walmart_calls.lookup_per_day`). More food banks mean more unknown barcodes a day, not more crawl; the allowance
   is the one number to raise, and it comes out of the crawl's share.
4. **Nothing goes to another food bank until Walmart's yes is in writing.** The generic app is built and tested on
   Strongsville alone. The Worker's routes are public by design (the app holds no secret), so "not giving it to
   another food bank" means not telling anyone the address and not listing the app anywhere; it does not rely on a
   lock.
5. **The verse stays for every food bank, with no setting** (owner: "Keep the verse for every food bank. No
   setting."). Appendix A's three verse rows stay hard-coded.
6. **Kroger waits** (owner: "No Kroger near Cleveland that I know of, so Kroger waits."). Section 3 stays as research.
7. **Alerts.** Owner: "Nobody should have to answer alerts. For every alert type, make the pipeline fix it itself, or
   change the design so it can't happen (for example, credentials that never expire). Name any that truly need a
   person (money, a Walmart decision), and make sure those never stop the app from working on the last good list."
   That answers question 5 for a central pipeline too: there is no operator to find. The work is tracked in
   docs/DECISIONS.md, not here.

## 3. Kroger

Confirmed on developer.kroger.com on 2026-12-22; quotes and links are in appendix C.

- **Access:** anyone may register an application; sign-in is OAuth2 client credentials.
- **Limits:** Products 10,000 calls a day (the owner's figure is right). Locations 1,600 a day for each of its three
  endpoints. Limits are per endpoint and reset 24 hours after the first call.
- **Prices need a store:** a product answer carries `price` (regular and promo) only when the request names a
  location id. Lookup is by barcode (13 digits, check digit left off) or by words.
- **The rules forbid the crawl, not only the arithmetic:** "Systematically scraping or gathering response
  data to create a database" is prohibited, and so are keeping answers longer than their cache header allows,
  "Comparing products/prices among other retailers", and changing a name, description or price.
- **Near Strongsville:** Kroger's own store finder returns one store for ZIP 44136, in Sandusky, 46.48 miles away.
  The 2026-10-06 note ("no stores nearby") still holds.

**The design this allows** is a live lookup only, narrower than the Walmart one:

- A Worker route `GET /v1/kroger/<gtin>` for a food bank whose settings name a Kroger store (one location id, found
  once by ZIP). The Worker holds the client secret as a Cloudflare secret.
- Answers are kept only as long as Kroger's cache header allows. Nothing from Kroger enters the price list or the
  `data-store` branch.
- Offline, nothing changes: a Kroger-brand barcode is already recognised by its prefix 0011110 and named by its store
  (data/brands.json:182-195), then valued at Walmart's own-brand equivalent.
- The Kroger price is shown only where Walmart has no price of its own for the scanned item, alone, with Kroger's
  description unchanged and "Kroger price, checked just now". Never beside a Walmart price.
- 10,000 a day is ample: five hundred scans in a morning is 5%.

**Ask Kroger before building:** does valuing a donation count as an allowed use; does keeping the price a volunteer
added to the tally count as "storing"; does a Kroger price in an app whose other prices are Walmart's count as
"comparing"; is a Worker route that several food banks call an "API Client" offered to third parties?

**Other chains.** Walmart and Kroger are the two official price APIs I could confirm. A third-party guide lists
Target, Costco, Albertsons/Safeway, Aldi, Publix and H-E-B as having none
([foodspark.io](https://www.foodspark.io/grocery-api-guide), search excerpt read 2026-12-22); I did not check each
chain myself.

## 4. Walmart's terms

**I am listing, not concluding.** Two documents, both read 2026-12-22. The clauses in full, with how the app works
today, are in appendix B.

- **T1: Walmart I/O Terms of Use**, <https://www.walmart.io/termsandcondition>, "Last Updated: September 30, 2020".
  This is the page a Walmart I/O account accepts. I read it through a retrieval tool, because this session's network
  may not open walmart.io; the owner should open the page and compare.
- **T2: Walmart Operating Agreement for Affiliate Network**, <https://affiliates.walmart.com/terms>, "Last updated
  June 2026". It governs the affiliate programme (links and commissions, through Impact Radius). Whether the owner's
  account is in that programme, and so whether T2 applies, I cannot tell.

**Not retrieved:** the Affiliate API's documentation pages on walmart.io (they came back empty); anything shown only
after signing in to walmart.io, including the limit attached to this key; Impact's own terms; Walmart.com's general
Terms of Use.

What the clauses say, shortest form. **"Today"** marks a clause that today's own use may already be in tension with.

- **A. Purpose (T1 §1):** the API is for "advertising Walmart.com products online" and nothing else without written
  permission. The app values donations and shows no link or advertisement. **Today.**
- **B. Limit (T1 §1):** "5000 calls per day". The pipeline planned on about 11,000 until 2026-12-22; since then it
  keeps to 4,500 in any 24 hours and leaves 500 to the live check (docs/DECISIONS.md, that date), until the owner decides.
- **C. Passing data on (T1 §3, T2 §3):** no product information "to any third party partner, network or agency". The
  price list is on the public `data-store` branch, in public Releases, and downloadable from the app's address.
  **Today**, and the central question for other food banks.
- **D. Whose key (T1 §3, T2 §9, T2 Exhibit B):** the licence is "nontransferable"; no sublicensing; operating as a
  network needs "prior written approval". One key for several organisations is the case these address.
- **E. Keeping copies (T1 §3, T2 §8 and §13):** T1 names "one (1) copy" for backup; I found no cache time in T1. T2
  asks for price updates "within 24 hours" and a notice that Walmart's site governs. The app keeps the list a month.
  **Today, if T2 applies.**
- **F. Name and attribution (T1 Exhibit A):** trademarks only as authorised, with a set service-mark line. The app
  writes "Walmart" in its labels and carries no such line. No "walmart" in a domain name.
- **G. Price tracking (T2 §3):** not allowed on an affiliate site. The pipeline keeps a price history for its own
  checks; the app shows none.
- **H. Charities:** I found no allowance for charities or non-commercial use.
- **I. Competitors (T1 §1):** no use by Walmart's competitors to review its prices. Worth naming if Kroger is added.
- **J. Ending (T1 §4, §5):** Walmart may end access "for any reason or no reason"; copies must go within ten days; the
  account holder indemnifies Walmart. On a central pipeline every food bank stops together.

### Questions to put to Walmart, in writing

T1 §1 gives an address for such requests (affilops@wal-mart.com); walmart.io also has a support form.

1. May a food bank use the Affiliate API to value donated goods, in an app for its volunteers that shows Walmart's
   price with its date and no advertising? If a link to Walmart.com or a trademark line is required, which?
2. May the prices be kept on volunteers' phones for offline use, and for how long?
3. What is this key's daily limit? May it be raised, and to what?
4. May one account serve several food banks (same app, each with its nearest store's prices), or must each hold its
   own key?
5. May the price list sit in a public repository, or must it be private?
6. Is there a programme or contact for non-profits?

## What I would do first

Each step is small and can be undone.

1. **Owner reads T1 and T2** (ten minutes) **and sends Walmart the six questions.** Nothing changes while waiting.
2. **Settle Strongsville's own permanent address** before any volunteer installs. It is the first case of "one
   address per food bank".
3. **Move the Strongsville specifics into one settings file**, with a test that the built app is byte-for-byte what it
   is today. Useful under A and B alike. (The stale repository name was corrected on 2026-12-22. After the owner's
   answers the file holds the store choice only: the verse and the app's name stay as they are for everyone.)
4. **If Walmart allows sharing:** split the store prices out of the list into a file per store and prove it with a
   second Walmart store for two weeks, measuring the real calls a day. This touches quota and crawl scope, so it is
   proposed to the owner first.
5. **Then one pilot food bank** that knows it is a pilot, with the same generic app, **only after Walmart's yes is in
   writing** (owner, 2026-12-22). Nobody there is asked to answer alerts (owner's answer 5).
6. **Kroger waits** (owner, 2026-12-22: none near Cleveland). Nothing is registered or built until a food bank with a
   Kroger nearby asks.

## Open questions for the owner

1. Whose name is on the Walmart I/O account, and should it be the food bank's rather than a person's? **Answered
   (owner, 2026-12-22): the key is registered on walmart.io under Strongsville Emergency Food Bank.**
2. Is the account also enrolled in Walmart's affiliate programme through Impact? (Decides whether T2 applies.)
   **Answered (owner, 2026-12-22): "Not enrolled in Walmart's affiliate program through Impact."** So the Impact
   programme's terms (T2) do not bind the account; the walmart.io terms (T1) are the ones to read and ask about.
3. What daily limit does the walmart.io dashboard show for this key?
4. Should the `data-store` branch and the Releases stay public while Walmart is asked? A private repository would
   cost roughly $50 a month in GitHub minutes for one store (my arithmetic: about 10,700 pipeline minutes at GitHub's
   listed $0.006, less the $12 included); moving only the data elsewhere would avoid that.
5. Who would operate a central pipeline for other food banks, and who answers its alerts when the owner is away?
   **Answered (owner, 2026-12-22): "Nobody should have to answer alerts. For every alert type, make the pipeline fix it
   itself, or change the design so it can't happen (for example, credentials that never expire). Name any that truly
   need a person (money, a Walmart decision), and make sure those never stop the app from working on the last good
   list."** Being built as its own piece of work.
6. Does a food bank you have in mind share Strongsville's Walmart? That one costs no quota at all.
   **Answered (owner, 2026-12-22): "No specific food banks yet. Plan as if Walmart says yes: one generic app with a
   database broad enough that almost no scanned barcode lacks a price. Don't give it to another food bank until
   Walmart's yes is in writing."** The plan is under section 2.
7. Should the verse line be a setting that another food bank can leave empty or replace?
   **Answered (owner, 2026-12-22): "Keep the verse for every food bank. No setting."**
8. Should remembered matches be shared between food banks or kept apart?
   **Answered (owner, 2026-12-22): "Yes, share remembered matches. Also: (a) Every barcode the app can't find is sent to
   the Worker (the number only). Each day the pipeline looks it up automatically (Walmart by barcode, USDA, Open Food
   Facts) and adds what it finds for everyone. (b) A volunteer's match spreads only when it agrees with the barcode's
   product name from those sources. When no source knows the barcode, it spreads after a second volunteer agrees."**
   Built 2026-12-22 (docs/DECISIONS.md, that date; docs/RUNBOOK.md "Unknown barcodes"). Known limit: the Worker cannot
   tell two volunteers from one person who sends two tags, so a wrong match can be made to spread for a barcode that
   is not in the price list; the phone's own list and own match always win, and a source's answer replaces it
   (section "The plan after the owner's answers", and docs/DECISIONS.md 2026-12-22).
9. Is there a food bank near a Kroger store asking for this? If not, Kroger can wait.
   **Answered (owner, 2026-12-22): "No Kroger near Cleveland that I know of, so Kroger waits."**

## Appendix A: everything specific to this food bank

Kinds: **B** branding, **C** configuration, **D** data, **I** infrastructure. "Settings" is the per-food-bank file of
section 1; "shared" means one value for everyone.

| What | Where today | Kind | Where it would live |
|---|---|---|---|
| "Strongsville Emergency Food Bank" on the launch and home screens | app/public/index.html:7, 107, 169, 171 | B | Settings `name`, written in at build |
| "SFB Value" title, wordmark, Home Screen title | app/public/index.html:6, 19, 105, 135-137, 169 | B | Settings `app_name` |
| Install name, short name, description | app/public/manifest.webmanifest:3-5 | B | Settings, written at build |
| Icons (5 files) | app/public/icons/, app/public/manifest.webmanifest:16-20, app/public/index.html:14-15 | B | A folder per food bank, or one neutral icon |
| Launch images (62 pictures with the name in them) | app/public/splash/, app/public/index.html:22-83, app/tools/icon/ | B | Regenerated per food bank by the existing tool |
| App store icons | app/store-icons/ | B | Per food bank, only if listed in a store |
| "1 John 4:19" on the home screen | app/public/index.html:171 | B | Stays for every food bank, no setting (owner, 2026-12-22) |
| "1 John 4:19" under the tally | app/public/js/app.js:1263 | B | Stays, no setting |
| The verse in full under About | app/public/js/app.js:1478 | B | Stays, no setting |
| The tally's shared text header | app/public/js/app.js:1293 | B | Settings `name` |
| About text (name, store, the store's street) | app/public/js/app.js:1477 | B | Settings `name`, `walmart_store` |
| "SFB Value" in the camera help text | app/public/js/app.js:1861 | B | Settings `app_name` |
| Privacy page (name, "the food bank's price service", contact) | app/public/privacy.html:6, 45, 47, 53-54, 59 | B | Settings `name`, `contact`; wording to revisit if a central operator runs the service |
| Package description; the name sent to Open Food Facts and USDA | app/package.json:5, crawler/identify.py:40 | B | A neutral project name |
| Copyright line | LICENSE:3 | B | Unchanged |
| Screens in the README | README.md, docs/screens/ | B | Unchanged (this food bank's) |
| Home store: id, name, address | data/store.json:3-5 | C | Settings `walmart_store` |
| Home store again, for the live check | pipeline/wrangler.toml:18 (`STORE_ID`) | C | Sent by each food bank's app, checked against the list of known stores |
| Store label in the app | app/public/js/app.js:123, app/tools/build-db.mjs:413 (default "Strongsville Walmart") | C | Settings `walmart_store.label` |
| Store-price cadence (28 and 56 days, 90 for not carried) | data/store.json:6-31 | C | Shared |
| ZIP code for the store probe | .github/workflows/store-price-probe.yml:18, crawler/storeprice.py:149, 615 | C | Settings `walmart_store.zip` |
| Volunteer hours and time zone | data/schedule.json:21-33 | C | Settings; the pipeline slows during all food banks' hours together |
| Staleness banner (40 and 60 days), stale alert (45 days) | app/public/js/staleness.js:8-9, data/schedule.json:8 | C | Shared (follows the pipeline's cadence) |
| Quantity limit (99; 200 lb) | app/public/js/app.js:1093 | C | Shared; a planned "ask above N" could be a setting |
| Live check: 30 a minute per caller, 20 a minute in all, answers kept 6 hours | pipeline/wrangler.toml:37-45, pipeline/src/index.js:77 | C | Shared, plus a cap per food bank |
| Other chains' store brands (Giant Eagle, Heinen's, Marc's are regional) | data/brands.json:90-126, and the file's note at line 2 | D | A shared national list plus Settings `regional_brands` |
| Sentinels (114 items that must be priced) | data/sentinels.json | D | Shared (national Walmart items) |
| Scope, category rules, price ceilings $100 and $150 | data/categories.json:197, 201 | D | Shared |
| Gates and thresholds | data/gates.json | D | Shared |
| Search gold set | data/gold-search.json | D | Shared |
| The app's address | .github/workflows/deploy-app.yml:17, 56 (`APP_URL`) | I | Settings `address`; one deployment per food bank |
| App Worker name | app/wrangler.toml:3 (`sfb-barcode`) | I | One per food bank |
| Pipeline Worker name | pipeline/wrangler.toml:1 (`sfb-valuation`); also pipeline/src/index.js:137, 248, 280 | I | One, central (B), or one per copy (A) |
| Repository the watchdog starts | pipeline/wrangler.toml `GH_REPO` (corrected 2026-12-22 to `v3vermillion/sfb-barcode`; the cron also reads the lookup's answers from its data-store branch) | I | The pipeline's own repository |
| Live check address given to the app | .github/workflows/deploy-app.yml:76, 201 (`LIVE_CHECK_URL`) | I | Central (B) or per copy (A) |
| Android asset links | .github/workflows/deploy-app.yml:77, 202; docs/RUNBOOK.md:200 (example package name) | I | Per food bank, only if listed on Google Play |
| Cloudflare account and token | .github/workflows/deploy-app.yml:241-242 (secrets) | I | The operator's (B) or each food bank's (A) |
| Walmart key | .github/workflows/pipeline.yml:45-47 (secrets), and the Worker's secrets | I | The operator's (B) or each food bank's (A): appendix B, clause D |
| Anthropic key for the sample review | .github/workflows/pipeline.yml:130-131 | I | With the pipeline |
| Remembered matches (one store for all callers, 5,000 rows) | pipeline/wrangler.toml:25-31, pipeline/src/index.js:207 | I | One per food bank, or shared on purpose |
| Alert recipient: GitHub issues, nobody mailed | .github/actions/alert/action.yml:30 | I | The operator for pipeline alerts; Settings `alerts` for "your prices are late" |
| Stale default in the screenshot tool | app/tools/readme-shots.mjs:9 (`sfb-value…`, now the Donation Inventory) | I | Correct with the settings change |

Best left alone: the `sfb-` prefixes of the phone's storage names (app/public/js/db-client.js:29-30,
app/public/sw.js:7-8). Renaming them would orphan data already on phones.

## Appendix B: Walmart's clauses in full

T1 and T2 are the two documents named in section 4, both read 2026-12-22. Quotes are verbatim.

**A. What the API is for.** T1 §1: "The Walmart API is available to Walmart’s affiliate partners solely for the
purpose of advertising Walmart.com products online. It may not be used for any other purposes without express written
permission from Walmart."
Today: the app values donations. It shows no link to Walmart.com and no advertisement, and the code carries no
affiliate id. **Tension with today's use.**

**B. Calls a day.** T1 §1: "API calls are subject to a daily rate limit of 5000 calls per day. If you need a higher
rate limit for valid business purposes, please contact us with a valid justification".
Today: the pipeline plans on about 11,000 a day, because that is what the key allowed when measured (DECISIONS
2026-10-14). No decision in this repository mentions the 5,000. **Tension with today's use**, on the text.

**C. Passing data on.** T1 §3, under "You may NOT": "re-distribute, display or syndicate the API, including any
product information set forth therein, to any third party partner, network or agency"; and "forward, redistribute, or
otherwise repurpose the API to any third party". T2 §3(a) says the same of "Walmart's datafeed, including any product
information set forth therein".
Today: every published price list sits on the public `data-store` branch and in public GitHub Releases, and anyone can
download it from the app's address. READINESS.md already carried "Check Walmart affiliate terms on the public
`data-store` branch" as an open item. **Tension with today's use.**

**D. Whose licence, whose key.** T1 §3: a "nonexclusive, nontransferable, fully-paid, revocable, license" to use the
API "on an unlimited number of servers, workstations or machines owned, leased or controlled by you or operated on
behalf of you in the territory of the United States". T2 §9: "You may not sublicense, assign or transfer any such
licenses". T2 Exhibit B: "You must seek prior written approval from Walmart before choosing to operate as a Network".
Today: the key is on the owner's own Walmart I/O account and serves one food bank.

**E. Keeping copies, and for how long.** T1 §3: "You are entitled to one (1) copy of the API for archival, backup,
mirroring, quality assurance and redundancy purposes". I found no sentence in T1 that sets a cache time for prices.
T2 §13 makes the affiliate responsible for "updating product information, content and item descriptions (including,
but not limited to, product price and availability) within 24 hours of any update of such product information".
T2 §8: "You may include current price information in your product descriptions only if such information is provided
to you by Walmart, provided that you remain responsible for maintaining accurate and up-to-date pricing information
and disclosing to users, where applicable, that in the event of any price difference between your website and the
Site, the price listed on the Site will govern."
Today: the whole list is kept on the phone for a month and shown for up to 60 days before the red banner
(app/public/js/staleness.js:8-9); every price carries its date; nothing says Walmart's site governs.
**Tension with today's use if T2 applies.**

**F. Links, the name, attribution.** I found no sentence in T1 that requires a link on every price. T1 Exhibit A:
"You may use the Trademarks only for purposes expressly authorized by us" and "You must include the following
statement in your materials that include the Trademarks: "WALMART.COM SM is a service mark of Wal-Mart.com USA, LLC
and Wal-Mart Stores, Inc."" T1 §3 counts as unsuitable any site that includes "walmart" in its domain name.
Today: the app writes "Walmart" in its labels ("Strongsville Walmart shelf price"), uses no Walmart logo, and carries
no such statement.

**G. Price tracking.** T2 §3(a), under "You may NOT": "include in your Affiliate Website any price tracking and/or
price alerting functionality relating to products sold on the Sites".
Today: the pipeline keeps a price history for its own checks (crawler/history.py, docs/HISTORY.md); the app shows
none.

**H. Charities and non-commercial use.** I found no clause that gives a charity or a non-commercial user any
allowance. The only mention (T1 §3, T2 §2): Walmart "may, at its discretion, decline to accept, require adherence to
an additional set of terms and conditions, or require the posting of specific copy" for a site that passes its
referral fees to a charity. Today: no fees are earned.

**I. Competitors.** T1 §1: the API "may NOT be used by any competitors of Walmart for the purposes of analyzing,
receiving or reviewing information regarding Walmart pricing or product availability". A food bank is not a
competitor; a Kroger price in the same app is worth naming when asking.

**J. Ending.** T1 §4: "Walmart may terminate or modify access to the Walmart API at any time, for any reason or no
reason without liability hereunder", and within ten days of termination "you shall remove from your servers and return
to Walmart all copies of the Walmart API and any other materials provided by Walmart". T1 §5: the account holder
indemnifies Walmart for breach of the licence.
Today: one key. On a central pipeline every food bank would stop together, and the account holder would carry the
indemnity for all of them.

The "Walmart API License Agreement" on developer.walmart.com is for Marketplace sellers; I did not treat it as
applying to this key.

## Appendix C: Kroger's API and rules in full

All read 2026-12-22 on developer.kroger.com unless a line says otherwise.

- **Registering.** "Create your Account by filling out a quick form"; "Register Your Application. This generates two
  special codes, your client ID and client secret"
  ([Quick Start](https://developer.kroger.com/documentation/public/getting-started/quick-start)).
- **Sign-in.** OAuth2 client credentials: `POST https://api.kroger.com/v1/connect/oauth2/token` with
  `grant_type=client_credentials` (same page). Kroger's page on scopes did not load for me; third-party clients name
  the scope `product.compact`. Unconfirmed.
- **Products limit.** "The Public Products API has a 10,000 call per day rate limit. For all Public APIs, we enforce
  the rate limit by the number of calls the client makes to the endpoint, not individual API operations."
  ([Products API overview](https://developer.kroger.com/documentation/api-products/public/products/overview)).
- **Locations limit.** "there are three endpoints that each have a 1,600 call per day rate limit"
  ([Locations API overview](https://developer.kroger.com/documentation/api-products/public/locations/overview)).
- **How limits are counted.** "All public APIs have a daily rate limit that is applied equally across all clients.
  Since the rate limits are applied to individual endpoints, we do not currently support individual rate limits by
  client. Rate limits reset 24 hours after the first call to an endpoint."
  ([API Basics](https://developer.kroger.com/documentation/public/getting-started/apis)). I read this as a limit for
  each application, as the owner does; the sentence could also be read otherwise, and Kroger can say.
- **Prices only with a store.** "To return the following data from the /products endpoint, you must include a location
  Id in the request": `price`, which "Includes both the regular price of the item and the promo price of the item";
  `nationalPrice`; fulfillment; aisle; stock level (Products API overview). The location id is 8 characters
  ([Products API reference, version 1.3.0](https://developer.kroger.com/reference/api/product-api-public)).
- **Lookup.** By barcode: `filter.productId`, "a 13 digit number", "If converting from a barcode omit the check
  digit"; the reference shows a limit of 50 per call. By words: `filter.term`, at least 3 characters, "a maximum of 8
  words", up to 50 results a call. The sample answer has `upc`, `brand`, `description` and `items`; the page folds
  `items` shut, so I did not read where the size sits (same reference).
- **Acceptable use, Products API.** Acceptable: "Displaying product data exactly as it is returned from the server."
  Prohibited: "Comparing products/prices among other retailers."; "Tracking, sharing, or storing data derived from
  customer searches or frequently viewed products."; "Manipulating product data in any way. Meaning you cannot change
  values such as the name, description, or price."; "Systematically scraping or gathering response data to create a
  database. This includes using bots or crawlers to retrieve data from our APIs."
  ([Acceptable Use](https://developer.kroger.com/documentation/public/getting-started/acceptable-use)).
- **Terms of Service**, "Last modified: April 9th, 2019" (<https://developer.kroger.com/terms>). 5.e.1: not to
  "Scrape, build databases, or otherwise create permanent copies of such content, or keep cached copies longer than
  permitted by the cache header". 4.a.1: not to "Sublicense an API for use by a third party. Consequently, you will
  not create an API Client that functions substantially the same as the APIs and offer it for use by third parties."
  4.a.10: not to "Use the APIs to perform competitive, comparative or any other type of analysis to develop marketing
  or business strategies directly or indirectly targeting Kroger customers". 4.b.1: "Developer credentials may not be
  embedded in open source projects." 6.c: no statement "which suggests partnership with, sponsorship by, or
  endorsement by Kroger without Kroger's prior written approval". 8.a: Kroger may end access "for any reason and at
  any time".
- **Naming.** An application's name "Cannot have Kroger anywhere in the name"
  ([Branding Guidelines](https://developer.kroger.com/documentation/public/getting-started/branding), "Last Updated
  April 28, 2021").
- **Near Strongsville.** Kroger's store finder for ZIP 44136 returns one store: Sandusky Marketplace, 226 E Perkins
  Ave, Sandusky, OH 44870, 46.48 miles (<https://www.kroger.com/stores/search?searchText=44136>). A newspaper wrote in
  July 2026 that Kroger may return to the Akron-Canton area
  ([Akron Beacon Journal, 2026-07-01](https://www.beaconjournal.com/story/news/2026/07/01/kroger-stores-northeast-ohio-history/90765746007));
  I found no confirmation and would not plan on it.
- **Kroger's family of stores.** The Locations API covers "all locations, chains, and departments that are owned by
  The Kroger Co." The Branding Guidelines' logo list names, among others, Kroger, Ralphs, Fred Meyer, King Soopers,
  Fry's, Smith's, Dillons, QFC, Harris Teeter, Mariano's, Pick 'n Save, Metro Market, Food 4 Less, Foods Co, City
  Market, Baker's, Gerbes, Jay C, Pay Less, Owen's, Ruler and Copps.
