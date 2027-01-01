# Snapshot row schema

`data-store:build/{candidate,published}/items.jsonl.gz` (shards `.s000`, `.s001`, ... past 45 MB): one JSON object per
Walmart listing, written by `crawler/process.py` from `crawler/normalize.py`. The app's pack is built from it by
`app/tools/build-db.mjs`.

| field | meaning |
|---|---|
| `id` | Walmart item id (the key) |
| `upc` | GTIN-14 string, or null |
| `name` | product name as Walmart lists it, feed markers ("***Discontinued***", "[Incomplete Data]") removed |
| `brand` | brand name, or null |
| `size`, `unit` | stated net quantity of one unit ("15.25", "oz"), or null when no quantity is stated |
| `pack` | units in the listing (default 1) |
| `base_qty`, `base_unit` | size in oz (weight), fl oz (volume) or ct (count) |
| `price` | Walmart's price in USD, exactly as listed (also when withheld, below) |
| `unit_price` | price per base unit for the whole pack; consumable departments only, null elsewhere, null when withheld or `unit_price_suspect` |
| `basis` | `each` or `lb` (sold by weight) |
| `cat` | store category id (data/categories.json, docs/CATEGORIES.md) |
| `dept` | Walmart department the listing was crawled from |
| `path` | Walmart category path (a hint for the category, not the answer) |
| `variants` | variant words found in the name (diet, organic, unscented, ...) |
| `store_brand` | true for Walmart's own brands |
| `stock`, `online`, `offer` | Walmart availability fields at crawl time |
| `size_src` | `name` or `size_field`: where the size came from (a `size_field` size in fl oz becomes oz in an aisle sold by weight, unless the name calls the item a liquid: flag `unit_by_aisle`) |
| `primary` | the listing a barcode lookup shows first among listings sharing a UPC |
| `prev_price`, `promo` | previous snapshot's price; the deal price when a promo price was replaced by the normal one |
| `price_withheld` | true when `price` is outside the department's plausible range (data/gates.json price_sanity), far below comparable items, more than 2.5x the item's own in-stock siblings, far above the other listings of the same product per ounce (a listing Walmart no longer sells, of a real brand and a size the build trusts, read and named as one unit, more than 6x the median and 3x the dearest of at least three single-unit listings of its brand, kind and size range whose names share most of their product words with its own: valuation.line_outliers, 2026-12-22; the rule never changes a pack or another flag, and a row it finds but does not withhold is only counted in `stats.json` `line_outliers`), or more than 10x the median of the same kind of item (crawler/valuation.py; the report's `why` names which) |
| `listed_name`, `name_src` | barcode-only rows: the feed's placeholder text, and where `name` came from (`walmart_listing`, `open_facts`, or `none` for "(name not provided)") |
| `equiv` | for a withheld price: `{price, method, confidence, basis_id, basis_name}`, the value the app shows |
| `family_price_from` | rows flagged `family_price`: the listing's own (stale, out-of-stock) price; `price` is the one its in-stock variants agree on (crawler/valuation.apply_family_prices) |
| `listing_price`, `listing_pack` | rows flagged `pack_listing`: Walmart's listing was a "(N pack)" bundle; these are its own price and N, and `price` is one unit (`listing_price` / `listing_pack`) |
| `reviews` | Walmart's review count when above 0: a popularity signal for search ranking in the app (absent on older crawls) |
| `online_price`, `store_checked`, `store_stock` | rows flagged `store_price`: Walmart.com's price (`price` is then the Strongsville store's shelf price), when the store's price was checked, and the store's stock status (crawler/storeprice.py) |
| `priced` | rows flagged `unlisted`: the day (YYYY-MM-DD) of the price the row shows: the last day Walmart had a price of its own for the item, or the build's day when the item's product line priced it in that build (`family_price`); `keep_days` count from it |
| `flags` | see below |

Flags: `no_size`, `sold_each` (priced per piece; sized by its basis), `size_conflict`, `retired_upc`, `upc_check_digit`,
`promo_price`, `kept_normal_price`, `carried_over` (department not re-crawled this run; the row is still judged by today's
listing rules at every build: exclusions, price ceilings, placeholder names, process.rejudge_carried), `unlisted` (with
`carried_over`: the crawl of its department returned the item without a price of Walmart's own, no price at all or only
another seller's offer, so the row keeps its last Walmart price, `priced` says from which day, `stock` is "Not available";
kept for `unlisted_rule.keep_days` of data/categories.json after that day, process.keep_unlisted; a row the crawl does not
return at all is not kept, and none is kept in a department where more than `max_share` of the rows Walmart had priced come
back that way in one crawl; `stats.json` `unlisted`: `kept`, `expired`, `reasons`, `departments`, `shares` (per department
crawled: the share of the rows Walmart had priced that came back so), `refused` (departments past `max_share`), `confirmed`
(only when there is one: a department past `max_share` whose rows are kept because an earlier, separate crawl was refused for
about the same share, process.refusal_confirmed, docs/DECISIONS.md 2027-01-01), `line_priced`,
`in_list`, `in_list_by_department`), `pack_resolved` (the
pack is another count the name states, chosen because the default reading was far from the aisle's per-unit price, or one piece of a bundle listing whose wrapper only repeated the name's own count, `settle_pack_listings`, 2026-12-23:
process.resolve_packs), `unit_by_aisle` (Walmart's size field said fl oz in an aisle whose named sizes are weights: `unit` is oz),
`unit_price_suspect` (per-unit price more than 10x off comparable items; dropped), `placeholder` (name identifies no
product: barcode lookup only, never in typed search, not in the size-parse rate), `discontinued` (Walmart marks it so),
`price_withheld`, `family_price` (an out-of-stock variant priced as its in-stock siblings), `name_filled` (a barcode-only row named from another listing or Open Facts), `pack_listing` (one unit of a
"(N pack)" bundle listing: the wrapper is stripped from `name`, `price` is 1/N of the listing's; docs/DECISIONS.md 2026-10-19),
`store_price` (`price` is the Strongsville store's shelf price within its tier's age limit, data/store.json), `pack_truncated`
(the listing name ends cut off inside "(Pack of" or "(Case of", so 1 and the common case counts are offered as pack options).

A candidate's `stats.json` states `build_hash` (the rules and code that built it), and its `gates.json` the same as
`rules` beside `rules_checked` (the rules at its last check): crawler/ci.py releases a hold when they change (`released`).

Not carried at all (rejected with a reason in `stats.json` `rejects_by_department`; `unlisted_bundle_sold`: a row kept
`unlisted` while a bundle listing with the same barcode is priced today, so the bundle's unit is the item's row): `apparel`, `footwear`, `pet_bed`,
`alcohol`, `tobacco`, `media`, `large_equipment`, `test_listing`, `store_display`, `marketplace`, `seller_listing` (a marketplace seller's listing the feed returns as Walmart's own: one title under several shop names, process.`seller_listings`, Toys only; docs/DECISIONS.md 2026-12-26),
`third_party_seller`, `no_price`, `no_name`, `duplicate`, `excluded_category` (a Walmart path in `exclude_path_keywords`: tobacco, baby furniture and gear), `food_without_upc_or_size`, `durable_without_upc`, `durable_over_cap`
(durable departments: no barcode, or priced above `durable_rules.max_price` in data/categories.json), `consumable_over_cap`
(priced above `consumable_rules.max_price`, $150 since 2026-10-19; the live check covers such an item online), `placeholder_no_barcode`,
`placeholder_price` (a barcode-only listing whose price is outside its department's plausible range), `multipack_listing` (a "(N pack)"
bundle listing of an item that also has a plain listing, by barcode or by brand and name: the plain listing is the item's price).
