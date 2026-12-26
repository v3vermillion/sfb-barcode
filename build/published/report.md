# Snapshot report — 20261225-202626-refresh

Status: **ready** (all gates passed)
Checked: 2026-12-26T16:09:33+00:00  |  config hash: 217b422d4590

## Gates
- PASS departments_complete — value 0, threshold 0.3: 1 departments checked; sizing used
- PASS sentinels — value 0, threshold 0: 114/114 found and priced
- PASS live_match — value 0.9866, threshold 0.9: 441/447 within 5% (98.7%; exact 434, 97.1%) of the rows Walmart still lists and sells itself; no longer listed: 9 of 500 (1.8%, not counted as wrong); answered with another seller's offer: 44 (8.8%, not counted); consumable - of 0, durable 98.7% of 447; 25 calls
- PASS size_parse — value 0.9364, threshold 0.92: 233759/249624 Food rows sized (93.6%): 229306 with a parsed size, 8 sold by the pound, 4445 sold each
- PASS unit_outliers — value 0.00069, threshold -: measure-only: 360 of 524389 unit-priced rows outside [median/10, median*10] of their category+unit group (0.07%); their per-unit prices are dropped and the rows flagged unit_price_suspect
- PASS line_outliers — value 0.00193, threshold -: measure-only: 389 of 201553 judged rows far above the other listings of their line: 0 withheld (not sold today, one unit, far above single units of the same product); left as they are: 12 sold today, 159 multipacks or named as several units, 218 not far above three single units of the same product
- PASS aisle_units — value 0.01537, threshold -: measure-only: 850 of 55315 size-field sizes in fl oz in aisles sold by weight, relabelled oz (0 by this build)
- PASS carried_rejudged — value 0.00641, threshold -: measure-only: 13890 of 2166046 carried-over rows changed by today's listing rules: apparel 8354, auto_part 1164, pack_reread 3959, placeholder 403, store_display 2, test_listing 8
- PASS price_drift — value 0.00058, threshold 0.02: 1377 of 2383812 prices moved more than 50% (0.06%)
- PASS item_count — value 0.9974, threshold 0.9: 2383812 items vs 2390575 published (99.7%, 48608 published rows left by rule: 48027 bundle listings, 0 above the price ceiling or under an excluded path, 581 no longer sold by Walmart itself and past their keep days or no longer returned, against 47974 bundle units kept)
- PASS category_counts — value 0.0802, threshold 0.2: largest category change 8.0% (categories with >= 200 published rows)
- PASS sample_review — value -, threshold 0.05: not required (sample_review.required is false)

## Totals
- items kept: 2383812  |  UPCs: 2247152  |  carried over: 2156518
- UPCs with conflicting prices (>1.5x): 437
- no longer sold by Walmart itself, kept at their last Walmart price for 365 days: 321126 in the list; this build kept 88123 (marketplace 44931, no_price 43192) and let 0 go as too old; by department: Toys 88123 (28.2% of its published rows)

## Kept by department
- Home: 752565 kept of carried raw
- Toys: 315454 kept of 519561 raw
- Food: 253376 kept of carried raw
- Beauty: 181789 kept of carried raw
- Office Supplies: 176656 kept of carried raw
- Party & Occasions: 143130 kept of carried raw
- Pets: 139358 kept of carried raw
- Health and Medicine: 136315 kept of carried raw
- Baby: 96874 kept of carried raw
- Household Essentials: 63558 kept of carried raw
- Personal Care: 63067 kept of carried raw
- Premium Beauty: 49198 kept of carried raw
- Home Improvement: 7868 kept of carried raw
- Seasonal: 4593 kept of carried raw
- Pharmacy: 11 kept of carried raw

## Rejects by reason
- durable_over_cap: 73465
- no_price: 66213
- marketplace: 61509
- durable_without_upc: 55930
- apparel: 17615
- media: 17545
- auto_part: 4671
- commercial_lot: 2126
- footwear: 1193
- multipack_listing: 746
- store_display: 314
- no_name: 267
- test_listing: 87
- pet_bed: 37
- large_equipment: 29
- tobacco: 29
- alcohol: 12
- placeholder_no_barcode: 4
- placeholder_price: 3

## Flags
- carried_over: 2156481
- no_size: 1375545
- unlisted: 321126
- pack_listing: 47974
- sold_each: 27681
- placeholder: 24927
- unit_price_suspect: 22293
- size_conflict: 16760
- pack_resolved: 12061
- retired_upc: 11950
- discontinued: 6230
- price_withheld: 4482
- pack_truncated: 3063
- family_price: 2499
- unit_by_aisle: 850
- promo_price: 468
- kept_normal_price: 387
- name_filled: 345
- upc_check_digit: 107

## Plausible price range by department (outside it the price is withheld)

| department | low | high | 99th percentile |
|---|---|---|---|
| Baby | $0.10 | $645.00 | $129.00 |
| Beauty | $0.10 | $565.50 | $113.10 |
| Food | $0.10 | $439.20 | $87.84 |
| Health and Medicine | $0.10 | $655.35 | $131.07 |
| Home | $0.10 | $478.50 | $95.70 |
| Home Improvement | $0.10 | $485.10 | $97.02 |
| Household Essentials | $0.10 | $500.00 | $113.82 |
| Office Supplies | $0.10 | $484.70 | $96.94 |
| Party & Occasions | $0.10 | $427.65 | $85.53 |
| Personal Care | $0.10 | $565.50 | $113.10 |
| Pets | $0.10 | $599.95 | $119.99 |
| Pharmacy | $0.10 | $20.00 | $4.00 |
| Premium Beauty | $0.10 | $675.00 | $135.00 |
| Seasonal | $0.10 | $395.00 | $79.00 |
| Toys | $0.10 | $489.95 | $97.99 |

## Withheld prices (4482): valued at an equivalent instead

| department | item | Walmart price | why | valued at | how |
|---|---|---|---|---|---|
| Baby | 797874708 1x SILICONE ORTHODONTIC DESIGN SOOTHER 0+ M / TIGER & STORAGE BOX | $149.99 | far below comparable items | $19.99 | comparable item: 1x SILICONE ORTHODONTIC DESIGN SOOTHER 6+ M / TIGE |
| Baby | 55141950 Baby Brezza One Step 2-in-1 Steamer & Blender Baby Food Maker with 3 P | $149.97 | far below comparable items | $6.92 | median price of the same kind of item |
| Baby | 110304378 Beaba Babycook Baby Food Maker | $149.95 | far below comparable items | $21.95 | comparable item: BEABA Multiportions Silicone Baby Food Freezer Tra |
| Baby | 717895771 BEABA Babycook® Solo Baby Food Maker, Baby Food Blender, Baby Steamer, | $149.95 | far below comparable items | $6.92 | median price of the same kind of item |
| Baby | 54304019 Doctor-approved, PURE SAFETY Crib Liners in Certified Organic Ivory Co | $149.06 | far below comparable items | $3.53 | median price of the same kind of item |
| Baby | 56201815 DaVinci Universal Wide Removable Changing Tray (M0619) Espresso | $149.00 | far below comparable items | $79.00 | comparable item: DaVinci Universal Removable Changing Tray (M0219) |
| Baby | 454002897 DaVinci Universal Wide Removable Changing Tray in Natural | $149.00 | far below comparable items | $79.00 | comparable item: DaVinci Universal Removable Changing Tray (M0219) |
| Baby | 5031462026 Carrot Teether Sidek | $148.80 | far below comparable items | $7.71 | comparable item: Nuby Silicone Carrot Teether |
| Baby | 53994479 Bambino Mio Miosoft Birth to Potty Pack, (Choose Your Pattern) | $146.99 | far below comparable items | $120.22 | comparable item: Bambino Mio Miosoft Birth to Potty Pack, (Choose Y |
| Baby | 8466655 Schwinn - Free Runner Jogging Stroller, Red | $145.98 | far below comparable items | $18.00 | median price of the same kind of item |
| Baby | 360408808 1x SILICONE ORTHODONTIC DESIGN SOOTHER 6+ M / ELEPHANT & STORAGE BOX | $144.99 | far below comparable items | $39.99 | comparable item: 1x SILICONE ORTHODONTIC DESIGN SOOTHER 12+ M / TIG |
| Baby | 898963299 1x SILICONE ORTHODONTIC DESIGN SOOTHER 6+ M / OWL & STORAGE BOX | $144.99 | far below comparable items | $27.99 | comparable item: 1x SILICONE ORTHODONTIC DESIGN SOOTHER 12+ M / OWL |
| Baby | 47682335 6V Battery Operated Motorbike, Pink | $139.99 | far below comparable items | $16.78 | comparable item: Conair Battery-Operated Fabric Shaver, Pink |
| Baby | 16068558437 Beech-Nut Snacks Shi | $139.00 | far below comparable items | $7.99 | median price of the same kind of item |
| Baby | 5170438289 DaVinci 6-Drawer Child Dresser, Pine Fog Gray | $136.95 | far below comparable items | $10.31 | median price of the same kind of item |
| Baby | 14323442 DaVinci Baby Jenny Lind Changing Table with 1" Waterproof Pad, Rich Ch | $135.00 | far below comparable items | $10.31 | median price of the same kind of item |
| Baby | 417129072 DaVinci Full-Size Bed Conversion Kit for Autumn Crib and Changer Combo | $132.89 | far below comparable items | $79.00 | comparable item: DaVinci Toddler Bed Conversion Kit for Dakota Crib |
| Baby | 2506426861 Munchkin® Miracle® 360° Spoutless Tie Dye Sippy Cup, Blue/Green, Unise | $132.84 | far below comparable items | $6.47 | comparable item: Munchkin® Miracle® 360° Spoutless Tie Dye Sippy Cu |
| Baby | 877487929 Ride On Tractor and Trailer Battery Powered Vehicle by Lil’ Rider (Red | $131.89 | far below comparable items | $74.72 | comparable item: Ride-On Toy ATV –Battery Operated Electric by Lil’ |
| Baby | 17772043 Baby Chef by Kids Line Ultimate Baby Food Center | $130.00 | far below comparable items | $26.98 | comparable item: Baby Chef by Kids Line Double-Duty Bottle Warmer |
| Baby | 54382954 Bacati Emma Aztec Coral/mint/navy 10-pie | $129.99 | far below comparable items | $5.94 | median price of the same kind of item |
| Baby | 310227191 Babymoov Duo Meal Lite 4-in-1 multi-purpose baby food processor | $129.99 | far below comparable items | $49.99 | comparable item: Babymoov Duo Meal Lite Food Maker - 4 in 1 Food Pr |
| Baby | 20764405110 Quark 5-in-1 Baby Food Maker with Bottle Warmer and Sterilizer | $129.99 | far below comparable items | $14.83 | comparable item: 3-in-1 BOTTLE / FOOD WARMER & STEAM STERILIZER |
| Baby | 54084683 DaVinci Universal Wide Removable Changing Tray (M0619) grey | $129.00 | far below comparable items | $79.00 | comparable item: DaVinci Universal Removable Changing Tray (M0219) |
| Baby | 237253212 DaVinci Twin Size Conversion Kit for Charlie Mini Combo in White | $129.00 | far below comparable items | $79.00 | comparable item: DaVinci Toddler Bed Conversion Kit for Dakota Crib |
| Baby | 491562571 DaVinci Full Size Bed Conversion Kit for Piedmont Combo in Slate | $129.00 | far below comparable items | $79.00 | comparable item: DaVinci Toddler Bed Conversion Kit (M12599) in Cot |
| Baby | 766759606 DaVinci Full Size Bed Conversion Kit for Piedmont Combo in White | $129.00 | far below comparable items | $79.00 | comparable item: DaVinci Toddler Bed Conversion Kit (M12599) in Cot |
| Baby | 907745302 DaVinci Hidden Hardware Twin/Full-Size Bed Conversion Kit (M5789) in P | $129.00 | far below comparable items | $99.00 | comparable item: DaVinci Hidden Hardware Twin/Full-Size Bed Convers |
| Baby | 948797105 DaVinci Universal Wide Removable Changing Tray in Ebony | $129.00 | far below comparable items | $79.00 | comparable item: DaVinci Universal Removable Changing Tray (M0219) |
| Baby | 15939773 Similac Sensitive Powder Baby Formula, 12.5-oz Can | $119.68 | far below comparable items | $23.78 | comparable item: Similac Sensitive Powder Baby Formula, 12.5-oz Can |
| Baby | 54306854 Doctor-approved, PURE SAFETY Crib Liners in Certified Organic Pink & W | $119.35 | far below comparable items | $3.53 | median price of the same kind of item |
| Baby | 50141359 DaVinci Hidden Hardware Twin/Full-Size Bed Conversion Kit (M5789) in R | $119.00 | far below comparable items | $99.00 | comparable item: DaVinci Hidden Hardware Twin/Full-Size Bed Convers |
| Baby | 465247253 DaVinci Hiddern Hardware Twin/Full-Size Bed Conversion Kit (M5789) in  | $119.00 | far below comparable items | $99.00 | comparable item: DaVinci Hidden Hardware Twin/Full-Size Bed Convers |
| Baby | 786926183 BEABA Babycook 4-in-1 Baby Food Maker, Neon | $119.00 | far below comparable items | $59.95 | comparable item: Beaba Baby Milk Bottle Warmer - Neon |
| Baby | 54430597 Pure Bliss Toddler Drink Non-gmo 31.8oz | $118.98 | far below comparable items | $13.71 | comparable item: Parent's Choice Non-Gmo Toddler Drink, Powder, 4 P |
| Baby | 2490896843 EVLA'S Baby Food Maker with 2 Steaming Cups, Steamer, Blender, Baby Fo | $116.95 | far below comparable items | $6.92 | median price of the same kind of item |
| Baby | 908916507 Gerber Natura Organic | $113.00 | far below comparable items | $23.24 | comparable item: Gerber Natura Organic Infant Formula, Stage 3, 23. |
| Baby | 17387095 DaVinci Futura Cradle | $112.00 | far below comparable items | $10.31 | median price of the same kind of item |
| Baby | 17387096 DaVinci Futura Cradle | $112.00 | far below comparable items | $10.31 | median price of the same kind of item |
| Baby | 17387143 DaVinci Futura Cradle, Espresso | $112.00 | far below comparable items | $10.31 | median price of the same kind of item |
| Baby | 298885595 Gerber Good Start, Toddler Probiotic, Grow, 30 single serve packets (P | $110.99 | far below comparable items | $8.88 | median price of the same kind of item |
| Baby | 140313590 The Great American Hanger Company Rounded Wooden Kids Hanger with Natu | $110.00 | far below comparable items | $46.00 | comparable item: The Great American Hanger Company Rounded Wooden K |
| Baby | 54716934 PURE SAFETY Vertical Liners in Orange & Aqua Reversible Cotton, Choose | $106.60 | far below comparable items | $3.53 | median price of the same kind of item |
| Baby | 21094289 Gerber Good Start Nourish22 Powder Canis | $103.65 | far below comparable items | $16.44 | comparable item: Gerber Good Start Nourish Powder 12.6 Oz |
| Baby | 432189582 EVLA'S Baby Food Maker, Steamer, Blender, Baby Food Processor, Touch S | $103.22 | far below comparable items | $6.92 | median price of the same kind of item |
| Baby | 9745216411 EVLA'S Baby Food Maker with 2 Steaming Cups, Steamer, Blender, Baby Fo | $103.22 | far below comparable items | $6.92 | median price of the same kind of item |
| Baby | 29445023 Baby Food Making And Storage Kit - The Let's Get Started Package With  | $99.99 | far below comparable items | $6.92 | median price of the same kind of item |
| Baby | 42511051 Babymoov Nutribaby - 5 in 1 Baby Food Maker with Steam Cooker, Blend & | $99.99 | far below comparable items | $49.99 | comparable item: Babymoov Duo Meal Lite Food Maker - 4 in 1 Food Pr |
| Baby | 44299503 Babymoov Nutribaby - 5 in 1 Baby Food Maker with Steam Cooker, Blend & | $99.99 | far below comparable items | $49.99 | comparable item: Babymoov Duo Meal Lite Food Maker - 4 in 1 Food Pr |
| Baby | 185998926 Babymoov Nutribaby - 5 in 1 Baby Food Maker with Steam Cooker, Blend & | $99.99 | far below comparable items | $49.99 | comparable item: Babymoov Duo Meal Lite Food Maker - 4 in 1 Food Pr |
| Baby | 20449611 Annabel Karmel FreshFoods Cook-n-Blend Baby Food Maker | $99.97 | far below comparable items | $51.18 | comparable item: NUK Freshfoods NUK Smoothie and Baby Food Maker |
| Baby | 149378215 BEABA Babycook® Original Baby Food Maker, Baby Food Steamer, Baby Blen | $99.95 | far below comparable items | $26.92 | comparable item: BEABA Clip Peacock Containers Snacks and Baby Food |
| Baby | 880596801 [$5 Savings] Baby brezza 2-in-1 baby food maker, glass, with Free $5 G | $99.04 | far below comparable items | $20.00 | comparable item: [$20 Savings] Baby brezza baby bottle and baby foo |
| Baby | 23900326 Sage Spoonfuls On-the-go Baby Food Makin | $98.86 | far below comparable items | $6.92 | median price of the same kind of item |
| Baby | 11959774 Nestle Boost Kid Essentials 1.5 Cal with Fiber 8 oz: Vanilla, 27 Count | $98.66 | far below comparable items | $203.36 | median per-unit price of comparable items |
| Baby | 10783306788 INF Carrot Teether S | $98.00 | far below comparable items | $7.71 | comparable item: Nuby Silicone Carrot Teether |
| Baby | 954805905 Plastic Baby Bath Tubs 2-Colors, Case of 12 | $97.63 | far below comparable items | $9.32 | median price of the same kind of item |
| Baby | 614747832 [$20 Savings] Baby brezza deluxe 2-in-1 baby food maker with Free $20  | $96.96 | far below comparable items | $20.00 | comparable item: [$20 Savings] Baby brezza baby bottle and baby foo |
| Baby | 805903190 Baby Food Maker Bundle with Reusable Baby Food Pouches | $95.20 | far below comparable items | $6.92 | median price of the same kind of item |
| Baby | 1827359079 BLACK+DECKER BDXFMB82 Baby Food Maker with All-in-One Functions | $89.99 | far below comparable items | $6.92 | median price of the same kind of item |
| Baby | 33289425 Annabel Karmel FreshFoods Baby Food Maker with Bonus Mash & Serve Bowl | $89.97 | far below comparable items | $10.97 | comparable item: Annabel Karmel FreshFoods Freezer Tray with Mash & |
| Baby | 984536637 EVLA’s Baby Food Maker with Touch Screen and 6 Reusable Pouches, White | $89.95 | far below comparable items | $3.85 | median per-unit price of comparable items |
| Baby | 1353700038 EVLA’s Baby Food Maker with Reusable Pouches, Dark Gray | $89.95 | far below comparable items | $6.92 | median price of the same kind of item |
| Baby | 391073859 Way To Celebrate Valentine's Day XXL Sitting 6-foot Cream Bear | $89.00 | far below comparable items | $8.56 | median price of the same kind of item |
| Baby | 37076945 Ti Amo Dressing Station, Onyx | $88.42 | far below comparable items | $5.20 | median price of the same kind of item |
| Baby | 164430547 Pick Strips r Teeth Cleaning Baby Oral 5 Minute Speed ning Gel Teeth P | $77.37 | far below comparable items | $58.04 | comparable item: Teeth ning 5000 Toothbrush Braces Removal Tooth Cl |
| Baby | 173241819 Cavity Filler for Teeth ning Gel Toothpaste Toothpaste Topper Fluoride | $77.37 | far below comparable items | $6.47 | median price of the same kind of item |
| Baby | 204003170 Toddler Toothpaste Age 2-4 No Fluoride Deep Cleaning Teeth s Teeth nin | $77.37 | far below comparable items | $6.47 | median price of the same kind of item |
| Baby | 24215979 Hamilton Beach B��b�� 5 Cup Baby Food Maker | $74.97 | far below comparable items | $59.99 | comparable item: Baby Bullet Baby Food Maker Set, 20 Piece |
| Baby | 956433254 EVLA'S Baby Food Maker, Steamer, Blender, Baby Food Processor, Touch S | $74.96 | far below comparable items | $6.92 | median price of the same kind of item |
| Baby | 562593948 Mliter Baby Food Maker Processor, 5 in 1, 3 Baskets | $74.46 | far below comparable items | $22.95 | comparable item: Dex Baby - Electric Baby Food Processor |
| Baby | 1781330922 EVLA's 7-in-1 Baby Food Maker, Steamer and Blender Processor with Touc | $74.30 | far below comparable items | $6.92 | median price of the same kind of item |
| Baby | 15939758 Similac Soy Isomil Concentrated Liquid Baby Formula, 13-fl-oz Can | $73.98 | far below comparable items | $5.97 | comparable item: Similac Soy Isomil Concentrated Liquid Baby Formul |
| Baby | 226867976 Tommee Tippee Quick-Cook Baby Food Maker, Blender and Steamer, Food Pr | $72.35 | far above the same kind of item | $64.09 | comparable item: KFFKFF Baby Food Maker Baby Food Processor Automat |
| Baby | 576964786 PediaSure Grow & Gain Shake Mix Powder, Chocolate, 14.1 oz Can, 48 Ser | $54.98 | far below comparable items | $13.97 | comparable item: PediaSure Grow & Gain Shake Mix Powder, Chocolate, |
| Baby | 50033705 Pedialyte Cherry Electrolyte Powder, 0.6 oz, 6 count, (Pack of 6) | $54.88 | far below comparable items | $9.31 | comparable item: Pedialyte Sparkling Rush Electrolyte Powder, Cherr |
| Baby | 55368254 Eco by Naty Clean Potty, Made of Sugarcane and Includes 10 Flushable L | $49.99 | far below comparable items | $27.50 | comparable item: Baby Patent Clean Flush Potty with 30 Flushable Li |
| Baby | 10773733 Playtex Baby Nurser Bottle Gift Set, with Disposable Drop-Ins Liners | $44.99 | far below comparable items | $3.53 | median price of the same kind of item |
| Baby | 851001773 Foundations Non-Waterproof Changing Station Liners, Disposable 2-Ply L | $39.80 | far below comparable items | $3.53 | median price of the same kind of item |
| Baby | 444392986 Dr. Brown's Anti-Colic Options+ Wide-Neck Baby Bottle Feeding Set, 5 o | $28.99 | far below comparable items | $28.97 | comparable item: Dr. Brown's Natural Flow Anti-Colic Options+ Wide- |
| Baby | 426393034 Munchkin® Nibbles & Giggles Toddler Gift Set, Includes 360° Sippy Cup  | $20.60 | far below comparable items | $12.17 | comparable item: Munchkin® Snack+™ Stainless Steel Toddler Snack Ca |
| Baby | 6795724803 Plum Organics Stage 2 Organic Baby Food, Zucchini, Pea, and Kale with  | $18.81 | far below comparable items | $1.36 | comparable item: Plum Organics Organic Stage 2 Baby Food, Banana Zu |
| Baby | 36372303 Plum Organics Organic Baby Food, Stage 2, Apple & Carrot, 4 Oz | $17.93 | far below comparable items | $1.34 | comparable item: Plum Organics Stage 2 Organic Baby Food Apple + Ca |
| Baby | 186220947 Munchkin® Nibbles & Giggles Toddler Gift Set, Includes 10 oz Miracle®  | $16.91 | far below comparable items | $6.56 | comparable item: Munchkin® Miracle® 360° Toddler Sippy Cup, 10 oz,  |
| Baby | 639488141 Munchkin® Miracle® 360° Stainless Steel Toddler Sippy Cup, 10 oz, Purp | $16.31 | far below comparable items | $6.05 | comparable item: Munchkin® Miracle® 360° Toddler Sippy Cup, 14 oz,  |
| Baby | 257618507 Johnson's First Touch Baby Gift Set with Baby Lotion, Diaper Cream and | $15.99 | far below comparable items | $12.97 | comparable item: Johnson's Baby First Touch Gift Set, 3 Items |
| Baby | 55273745 Munchkin® Miracle® 360° Stainless Steel Toddler Sippy Cup, 10 oz, Blue | $15.75 | far below comparable items | $6.05 | comparable item: Munchkin Miracle 360° Toddler Sippy Cup, Unisex, 1 |
| Baby | 55273746 Munchkin® Miracle® 360° Stainless Steel Toddler Sippy Cup, 10 oz, Gree | $15.75 | far below comparable items | $6.05 | comparable item: Munchkin® Miracle® 360° Toddler Sippy Cup, 14 oz,  |
| Baby | 55273747 Munchkin® Miracle® 360° Stainless Steel Toddler Sippy Cup, 10 oz, Pink | $15.75 | far below comparable items | $6.05 | comparable item: Munchkin Miracle 360 Toddler Sippy Cup 14 oz Pink  |
| Baby | 47760192 Gerber 3rd Foods Chicken Itty-bitty Nood | $13.83 | far below comparable items | $4.13 | comparable item: Gerber 3rd Foods Herb Chicken Dinner |
| Baby | 20449574 Gerber Nuk Trendline 5-oz Learner Cups, Bpa-fre | $13.62 | far below comparable items | $13.38 | comparable item: Gerber Nuk Trendline 5-oz Learner Cups, Bpa-fre |
| Baby | 20449580 Gerber Nuk Trendline 5-oz Learner Cups, Bpa-fre | $13.62 | far below comparable items | $13.38 | comparable item: Gerber Nuk Trendline 5-oz Learner Cups, Bpa-fre |
| Baby | 23091645 Beech Nut Stage 2 Carrots Baby Food, 4 O | $12.13 | far below comparable items | $2.38 | comparable item: Parent's Choice Carrots Baby Food, Stage 2, 4 oz J |
| Baby | 47760193 Gerber 3rd Foods Roasted Vegetable & Chi | $12.01 | far below comparable items | $2.37 | median per-unit price of comparable items |
| Baby | 47760195 Gerber 3rd Foods Herbed Vegetable, Pasta | $12.01 | far below comparable items | $2.37 | median per-unit price of comparable items |
| Baby | 666379195 Happy Baby Organic Baby Food: Stage 3 / Meals, 7+ Months, Amaranth Rat | $11.42 | far below comparable items | $1.70 | comparable item: Happy Baby: Organic Baby Food Stage 2 Spinach Mang |
| Baby | 139819227 Plum Organcics Organic Baby Food, Stage 3, Chickpea, Tomato with Beef  | $9.88 | far below comparable items | $1.69 | comparable item: Plum Organics Stage 2 Organic Baby Food Pouches: P |
| Baby | 47760196 Gerber 3rd Foods Autumn Vegetable & Turk | $9.68 | far below comparable items | $2.37 | median per-unit price of comparable items |
| Baby | 20449581 Gerber Nuk Trendline 5-oz Learner Cups, Bpa-fre | $9.32 | far below comparable items | $13.38 | comparable item: Gerber Nuk Trendline 5-oz Learner Cups, Bpa-fre |
| Baby | 180765072 Plum Organics Organic Baby Food, Stage 2, Cherry, Sweet Corn & Greek Y | $8.40 | far below comparable items | $2.21 | comparable item: Plum Organics Stage 2 Cherry, Sweet Corn & Greek Y |
| Baby | 1109207101 Parent's Choice 360 Sippy Cup, 9 fl oz, Pink, 6 Months+ | $6.62 | far below comparable items | $7.05 | comparable item: Parent's Choice 360 Insulated Sippy Cup, Pink, 12  |
| Baby | 1216087679 Parent's Choice 360 Sippy Cup, 9 fl oz, Blue, 6 Months+ | $6.62 | far below comparable items | $6.49 | comparable item: Parent's Choice 360 Insulated Sippy Cup, Blue, 12  |
| Baby | 168705970 Plum Organics Organic Baby Food, Stage 1, Just Peaches, 3.5 Oz | $6.60 | far below comparable items | $1.48 | comparable item: Plum Organics® Just® Peaches Stage 1 Organic Baby  |
| Baby | 1323650929 Parent`s Choice Non-spill Soft Spout Sippy Cup, Green, 9 Fl oz | $6.42 | far below comparable items | $8.74 | comparable item: Parent`s Choice Non-spill Soft Spout 2 Handle Cup, |
| Baby | 55174991 Parent's Choice Sippy Cup, 6+ Months, 9 fl oz, 1 Pack (Colors May Vary | $6.03 | far below comparable items | $2.43 | comparable item: Parent's Choice Baby Bottles, 9 fl oz, 3 count, Co |
| Baby | 362052529 Parent`s Choice 360 Non-Spill Sippy Cup, 9 fl oz, 1 Count, Green | $5.89 | far below comparable items | $8.74 | comparable item: Parent`s Choice Non-spill Soft Spout 2 Handle Cup, |
| Baby | 314282144 Parents Choice Zucchini Spinach & Pea Baby Food Stage 2, 4oz Glass Jar | $5.56 | far below comparable items | $2.28 | comparable item: Parents Choice Pear & Kale Baby Food Stage 2, 4oz  |
| Baby | 14800403146 Parent's Choice Hard Spout Sippy Cup, 9 fl oz, 6 Months+, Soft Pink Co | $5.41 | far below comparable items | $1.22 | comparable item: Parent's Choice Hard Spout Sippy Cup, 9 fl oz, 6 M |
| Baby | 14806018984 Parent's Choice Hard Spout Sippy Cup, 9 fl oz, 6 Months+, Soft Blue Co | $5.41 | far below comparable items | $1.22 | comparable item: Parent's Choice Hard Spout Sippy Cup, 9 fl oz, 6 M |
| Baby | 409609229 Beech-Nut Naturals Stage 2, Apple Yogurt Cinnamon & Oat Baby Food, 3.5 | $5.28 | far below comparable items | $2.62 | comparable item: Beech-Nut Naturals Superblends Stage 3 Baby Food,  |
| Baby | 50733145 Beech-Nut Naturals Just Bananas Stage 2 Baby Food, 4 oz | $5.06 | far below comparable items | $1.26 | comparable item: Beech-Nut Naturals Just Bananas Stage 2 Baby Food, |
| Baby | 14780519966 Parent's Choice Hard Spout Sippy Cup, 9 fl oz, 6 Months+, Beige Color | $5.06 | far below comparable items | $1.22 | comparable item: Parent's Choice Hard Spout Sippy Cup, 9 fl oz, 6 M |
| Baby | 14780469323 Parent's Choice Hard Spout Sippy Cup, 9 fl oz, 6 Months+, Purple Color | $5.05 | far below comparable items | $1.22 | comparable item: Parent's Choice Hard Spout Sippy Cup, 9 fl oz, 6 M |
| Baby | 14792167612 Parent's Choice Hard Spout Sippy Cup, 9 fl oz, 6 Months+, Camo Green C | $4.99 | far below comparable items | $1.22 | comparable item: Parent's Choice Hard Spout Sippy Cup, 9 fl oz, 6 M |
| Baby | 123481751 Parents Choice Berries & Beets Baby Food | $4.82 | far below comparable items | $0.82 | comparable item: Parents Choice Berries & Beets Baby Food |
| Baby | 1581787222 Parent`s Choice Non-spill Soft Spout Sippy Cup, Pink, 9 Fl oz | $4.41 | far below comparable items | $6.39 | comparable item: Parent`s Choice Non-spill Soft Spout 2 Handle Cup, |
| Baby | 34118469 Plum Organics Stage 2 Organic Baby Food Pouch: Pear, Green Bean, Greek | $4.32 | far below comparable items | $1.56 | comparable item: Plum Organics Stage 2, Green Bean Pear & Greek Yog |
| Baby | 211375888 Beech-Nut Naturals Immune Support Stage 4 Baby Food, Pear Kale & Orang | $4.29 | far below comparable items | $1.28 | comparable item: Beech-Nut Naturals Immune Support Stage 4 Baby Foo |
| Baby | 426015721 Beech-Nut Naturals Immune Support Stage 4 Baby Food, Apple Blueberry & | $4.27 | far below comparable items | $1.28 | comparable item: Beech-Nut Naturals Immune Support Stage 4 Baby Foo |
| Baby | 249244974 Parent's Choice Non-Spill Soft Spout Sippy Cup, 9 fl oz, 6 Months+, Bl | $3.98 | far below comparable items | $1.22 | comparable item: Parent's Choice Hard Spout Sippy Cup, 9 fl oz, 6 M |
| Baby | 216007926 Beech-Nut Naturals Immune Support Stage 4 Baby Food, Banana Pumpkin &  | $3.92 | far below comparable items | $1.28 | comparable item: Beech-Nut Naturals Immune Support Stage 4 Baby Foo |
| Baby | 123543804 Parent's Choice Sweet Corn & Green Beans Stage 2 Baby Food, 4 oz | $3.86 | far below comparable items | $0.98 | comparable item: Parent's Choice Organic Stage 2 Baby Food Sweet Co |
| Baby | 742639654 Beech-Nut Naturals Stage 2, Banana Blueberries & Avocado Baby Food, 3. | $3.86 | far below comparable items | $1.22 | comparable item: Beech-Nut Naturals Stage 2, Banana Blueberries & A |
| Baby | 174488578 Parents Choice Mango Pumpkin Baby Food | $3.75 | far below comparable items | $0.82 | comparable item: Parents Choice Mango Pumpkin Baby Food |
| Baby | 179135544 Parent's Choice Mixed Vegetables Baby Food Stage 2, 4 oz Glass Jar | $3.73 | far below comparable items | $1.67 | median per-unit price of comparable items |
| Baby | 862925200 Beech-Nut Harvest Dinners Stage 2, Chicken Apple & Carrot Baby Food, 4 | $3.71 | far below comparable items | $2.42 | comparable item: Beech-Nut Harvest Dinners Stage 2, Chicken Apple & |
| Baby | 595464244 Parent's Choice Baby Food, Green Beans, Stage 2, 4 oz | $3.55 | far below comparable items | $1.18 | comparable item: Beech-Nut Stage 2, Green Beans Baby Food, 4 oz Jar |
| Baby | 307069775 Parent's Choice Stage 2 Butternut Squash Baby Food - 4 oz | $3.43 | far below comparable items | $0.98 | comparable item: Parent's Choice Stage 1 Baby Food Butternut Squash |
| Baby | 272317160 Parent's Choice Baby Food, Carrots, Corn & Pumpkin, Stage 2, 4 oz | $3.42 | far below comparable items | $2.38 | comparable item: Parent's Choice Carrots Baby Food, Stage 2, 4 oz J |
| Baby | 443326006 Parent's Choice Baby Food, Pear & Kale, Stage 2, 4 oz | $3.42 | far below comparable items | $2.28 | comparable item: Parents Choice Pear & Kale Baby Food Stage 2, 4oz  |
| Baby | 595518087 Parent's Choice Baby Food, Apple Cinnamon Granola, Stage 2, 4 oz | $3.42 | far below comparable items | $1.67 | median per-unit price of comparable items |
| Baby | 824773482 Parent's Choice Baby Food, Pear & Blueberry, Stage 2, 4 oz | $3.42 | far below comparable items | $0.73 | comparable item: Parent's Choice Stage 1 Baby Food Pear , 4 oz Cups |
| Baby | 21179249 Beech-Nut Stage 2 1/2 Homestyle Textures Peas & Carrots Baby Food, 4 o | $3.41 | far below comparable items | $1.67 | median per-unit price of comparable items |
| Baby | 140134138 Parent's Choice Organic Stage 2, Pear Mango & Spinach Baby Food, 4 oz  | $3.29 | far below comparable items | $0.98 | comparable item: Parent's Choice Organic Stage 2 Baby Food Apple Pe |
| Baby | 707446662 Beech-Nut Harvest Dinners Stage 2, Chicken Pear & Zucchini Baby Food,  | $3.29 | far below comparable items | $1.08 | comparable item: Beech-Nut Harvest Dinners Stage 2, Chicken Pear &  |
| Baby | 23745959 Parent's Choice 2nd Stage Fruit & Oatmeal Baby Food Puree, 4 oz | $3.24 | far below comparable items | $0.88 | comparable item: Parent's Choice 2nd Stage Fruit & Oatmeal Baby Foo |
| Baby | 50893880 Beech-Nut Naturals Stage 2, Apple & Kale Baby Food, 4 oz Jar | $3.24 | far below comparable items | $1.39 | comparable item: Beech-Nut Naturals Stage 2, Apple & Kale Baby Food |
| Baby | 193587652 Beech-Nut Fruities Stage 2 Baby Food, Apple Mango & Carrot, 3.5 oz Pou | $3.13 | far below comparable items | $1.28 | comparable item: Beech-Nut Fruities Stage 2 Baby Food, Apple Mango  |
| Baby | 199067121 Beech-Nut Fruities Stage 2 Peach Apple & Banana Baby Food, 3.5 oz, She | $3.13 | far below comparable items | $1.28 | comparable item: Beech-Nut Fruities Stage 2 Baby Food, Peach Apple  |
| Baby | 305257949 Parent's Choice Apple Stage 1 Baby Food, 4 oz | $2.95 | far below comparable items | $1.54 | median per-unit price of comparable items |
| Baby | 395305127 Parent's Choice Banana Stage 1 Baby Food, 4 oz | $2.90 | far below comparable items | $1.54 | median per-unit price of comparable items |
| Baby | 148555633 Parent's Choice Stage 2 Baby Food, Pear & Blueberry, 4 oz Jar | $2.89 | far below comparable items | $0.73 | comparable item: Parent's Choice Stage 1 Baby Food Pear , 4 oz Cups |
| Baby | 395706269 Neocate SyneoTM Infant, 14.1 oz / 400 g (Case of 4 cans) | $0.98 | far below comparable items | $61.93 | median per-unit price of comparable items |
| Baby | 24692629 Earth's Best Organic Stage 3, Pumpkin, Cranberry & Apple, 4.2 Ounce Po | $0.08 | below range | $3.22 | comparable item: Earth's Best Organic Stage 3 Baby Food, Pumpkin Cr |
| Baby | 760360653 200 Count - Sassy Diaper Sacks (2, 100 Count, Packs) | $0.03 | below range | $19.40 | comparable item: Sassy Diaper Sacks, 200 Count |
| Baby | 335399630 Delta Display Silver Lining Bassinet | $0.01 | below range | $20.00 | median price of the same kind of item |
| Baby | 336098812 Fisher Price Displayer - Fp Stow'ngo Travel Bassinet | $0.01 | below range | $20.00 | median price of the same kind of item |
| Baby | 347795839 T-fal Rw Xcel 39 Stm Dsp | $0.01 | below range | $16.84 | median price of its category |
| Baby | 357069558 Delta Display Turtle Dove Bassinet | $0.01 | below range | $20.00 | median price of the same kind of item |
| Baby | 418610432 Services Taxable Cvmp | $0.01 | below range | $16.84 | median price of its category |
| Baby | 426072706 Services Taxable Cvmp | $0.01 | below range | $16.84 | median price of its category |
| Baby | 474417677 Delta Display Pooh Bassinet | $0.01 | below range | $89.97 | comparable item: Delta Winnie The Pooh Rocking Bassinet |
| Baby | 481721192 Delta Display Star Glaze Bassinet | $0.01 | below range | $20.00 | median price of the same kind of item |
| Baby | 490470317 Delta Display Royalton Bassinet | $0.01 | below range | $62.87 | comparable item: Delta Gliding Bassinet |
| Baby | 580029219 Graco DuoDiner DLX 6-in-1 Convertible Highchair, Kenton, 25 lbs | $0.01 | below range | $129.00 | comparable item: Graco - DuoDiner Highchair, Brunswick |
| Baby | 610905728 Services Non Taxable Cvmp | $0.01 | below range | $16.84 | median price of its category |
| Baby | 613124386 Delta Display Beauty Rest Bassinet | $0.01 | below range | $20.00 | median price of the same kind of item |
| Baby | 669451083 Delta Bassinet Royalton Display | $0.01 | below range | $62.87 | comparable item: Delta Gliding Bassinet |
| Baby | 794759139 Services Non Taxable Cvmp | $0.01 | below range | $16.84 | median price of its category |
| Baby | 821806590 Haakaa Silicone Breast Pump Display | $0.01 | below range | $11.65 | comparable item: Haakaa Silicone Breast Pump 4 oz, 1 pk |
| Baby | 831550216 Graco Pack ‘n Play Playard Anywhere Dreamer, Marlo | $0.01 | below range | $149.00 | comparable item: Graco Pack 'n Play Playard Anywhere Dreamer Portab |
| Baby | 840273301 Delta Display Garden Gate Bassinet | $0.01 | below range | $20.00 | median price of the same kind of item |
| Baby | 874842918 TIDAL Premium 4-Month FREE Trial, then $7.99/month - A Walmart Exclusi | $0.01 | below range | $16.84 | median price of its category |
| Baby | 911705862 Delta Display Falling Leave Bassinet | $0.01 | below range | $20.00 | median price of the same kind of item |
| Baby | 936284522 Comotomo 5oz 1pk Disp | $0.01 | below range | $6.01 | median per-unit price of comparable items |
| Baby | 976271340 Delta Display Peterrabbit Bassinet | $0.01 | below range | $62.87 | comparable item: Delta Gliding Bassinet |
| Baby | 1647202526 Cam 2 Dream Duo Dummy Unit - Mint (For Displays) | $0.01 | below range | $16.84 | median price of its category |
| Baby | 2262506362 Safety 1st 360 Degree Smart Baby Cam Monitor Display DNP | $0.01 | below range | $16.84 | median price of its category |
| Baby | 5022870899 Spectra S1 Plus Dummy | $0.01 | below range | $16.84 | median price of its category |
| Baby | 5023829165 Graco Made2Grow 5-in-1 High Chair for Infants and Toddlers, Terrazo, D | $0.01 | below range | $308.33 | median per-unit price of comparable items |
| Baby | 6267503564 Infantino Grow-with-Me 4-in-1 Convertible High Chair, 6-36 Months, Hus | $0.01 | below range | $64.99 | median price of the same kind of item |
| Baby | 7198609570 Baby Einstein Kick & Snooze 3-in-1 Foldable Playard with Bassinet and  | $0.01 | below range | $23.00 | median price of the same kind of item |
| Baby | 7204919338 Ingenuity Proper Positioner Create Up! Multi-Mode Folding High Chair - | $0.01 | below range | $142.49 | comparable item: Ingenuity Proper Positioner Create Up! Multi-Mode  |
| Baby | 7328867970 Baby Trend Simply Smart Playard with Fold Assist Technology - Shale Gr | $0.01 | below range | $23.00 | median price of the same kind of item |
| Baby | 7384266217 Little Partners® Grow ‘N Stow Folding Learning Tower® Display | $0.01 | below range | $16.84 | median price of its category |
| Baby | 7833409505 Ingenuity Trio Foldaway 6-in-1 Baby High Chair, 6 Ways to Use, 6M-5Y | $0.01 | below range | $99.99 | comparable item: Ingenuity Trio Foldaway 6-in-1 High Chair - Pink Q |
| Baby | 10141424565 DISPLAY Alpha Set 2025 v10 | $0.01 | below range | $16.84 | median price of its category |
| Baby | 16690701760 HUGGIES VERTICAL RACK V2 NC CUCUMBER | $0.01 | below range | $16.84 | median price of its category |
| Baby | 16745306619 HUGGIES VERTICAL RACK V2 NC SENSITIVE | $0.01 | below range | $16.84 | median price of its category |
| Baby | 16947762891 Maxi Cosi Swift Play Yard, Gray Display | $0.01 | below range | $16.84 | median price of its category |
| Beauty | 188672476 Mizuno Strong Oil Glove Conditioner Box | $150.00 | far below comparable items | $13.99 | median price of the same kind of item |
| Beauty | 534409706 La Mer The Renewal Oil Night Use Moisturizers 1 Oz, 30ml | $150.00 | far below comparable items | $16.38 | median per-unit price of comparable items |
| Beauty | 837964456 UMA Ultimate Brightening Face Oil, 1 Fl Oz | $150.00 | far below comparable items | $124.26 | comparable item: UMA Face Oil Trial Kit, 5x3 ml |
| Beauty | 11469162280 AG 8 MOD Blush - BM | $150.00 | far below comparable items | $11.11 | median price of the same kind of item |
| Beauty | 362971272 3.35" GLITTER LIP GLOSS, Case of 144 | $149.55 | far below comparable items | $73.50 | comparable item: MONKEY LIP GLOSS, Case of 24 |
| Beauty | 426131027 Prevasil Ultra Care Lip Balm with Lysine - Cold Sore & Fever Blister D | $149.13 | far below comparable items | $3.24 | median per-unit price of comparable items |
| Beauty | 141065208 Curly Human Hair Extension 24"24"24" 3 Bundles Remy Hair | $148.99 | far below comparable items | $126.41 | comparable item: Unique Bargains Curly Human Hair Extension 202224  |
| Beauty | 5150283426 Sharper Image® Revel Hair Multi-Styler 6-In-1, 6 Premium Airflow Attac | $148.60 | far below comparable items | $11.00 | median price of the same kind of item |
| Beauty | 800499234 R.BELG CHOCOLATE GALETS WHITE CREME | $148.27 | far below comparable items | $10.32 | median price of the same kind of item |
| Beauty | 127945631 Fine Thin Hair Products Uittey2 Hair Brush No More Frizz for Thin Hair | $148.11 | far below comparable items | $83.61 | comparable item: Fine Thin Hair Products Uittey2 Hair Brush No More |
| Beauty | 47869221 Burberry Touch Eau De Parfum For Women, 3.3 Oz | $148.00 | far below comparable items | $224.40 | comparable item: Burberry Touch Eau De Parfum for Women, 1 oz |
| Beauty | 111504383 Tio Nacho Natural Lightening Shampoo with Royal Jelly and Chamomile 41 | $146.84 | far below comparable items | $32.80 | comparable item: Tio Nacho Natural Lightening Shampoo with Royal Je |
| Beauty | 374963602 Gelish Mini Professional Soak Off Gel Nail Polish Starter Kit with 17  | $145.25 | far below comparable items | $39.68 | comparable item: Gelish Soak-Off Mini Complete Basix Gel Nail Polis |
| Beauty | 49295402 Foundation Plexi Shield | $144.99 | far below comparable items | $13.99 | median price of the same kind of item |
| Beauty | 835456114 6 Pack - Conair Ceramic Ionic Styler 1875 Watt Hair Dryer 1 ea | $144.93 | far below comparable items | $29.99 | comparable item: Conair 1875 Watt Titanium Ceramic Hair Dryer 1 ea |
| Beauty | 344815255 Indian - Clip In Body Wave Hair Extensions 24" | $144.55 | far below comparable items | $81.07 | comparable item: Hair 911 Clip In Body Wave Hair Extensions 18" |
| Beauty | 248162164 New Stainless Steel 10 in 1 Manicure Pedicure Set With Leather Travel  | $144.00 | far below comparable items | $27.98 | comparable item: Professional Stainless Steel Manicure Pedicure Set |
| Beauty | 434405004 10 in 1 Stainless Steel Manicure Pedicure Set With Leather Travel Case | $144.00 | far below comparable items | $27.98 | comparable item: Professional Stainless Steel Manicure Pedicure Set |
| Beauty | 571191969 10 in 1 Stainless Steel Manicure Pedicure set With Leather Travel Case | $144.00 | far below comparable items | $27.98 | comparable item: Professional Stainless Steel Manicure Pedicure Set |
| Beauty | 814473858 10 in 1 Stainless Steel Manicure Pedicure Set With Leather Travel Case | $144.00 | far below comparable items | $27.98 | comparable item: Professional Stainless Steel Manicure Pedicure Set |
| Beauty | 732555297 Bath and Body Works Forever Red Fine Fragrance Mist 3 Oz | $143.68 | far below comparable items | $5.17 | comparable item: Bath & Body Works Forever Red Vanilla Rum Fine Fra |
| Beauty | 108273340 Unique Bargains Curly Human Hair Extension 222426 3 Bundles Remy Hair | $143.49 | far below comparable items | $126.41 | comparable item: Unique Bargains Curly Human Hair Extension 202224  |
| Beauty | 514012501 Unique Bargains Loose Curly Human Hair Extension 24"24"24" 3 Bundles R | $143.41 | far below comparable items | $78.84 | comparable item: Loose Curly Human Hair Extension 16"16"16" 3 Bundl |
| Beauty | 709723072 Unique Bargains Loose Curly Human Hair Extension 22"24"26" 3 Bundles R | $143.41 | far below comparable items | $78.84 | comparable item: Loose Curly Human Hair Extension 16"16"16" 3 Bundl |
| Beauty | 571798707 Restonic 5" Low Profile Foundation, Full | $142.86 | far below comparable items | $13.99 | median price of the same kind of item |
| Beauty | 846747820 5.5" MAKE UP LIP GLOSS SET, Case of 48 | $141.36 | far below comparable items | $61.94 | comparable item: Make Up Beauty Set In Box 3 Assorted, Case of 24 |
| Beauty | 156226959 PF 12PC BUTTER CHEAT | $141.33 | far below comparable items | $11.58 | median price of the same kind of item |
| Beauty | 24305167 MD® Lash Factor Eyelash Conditioner, Ophthalmologist-Tested Lash Condi | $140.00 | far below comparable items | $6.33 | median per-unit price of comparable items |
| Beauty | 192132698 Pocket Bristle & Nylon Hair Brush, BN4, Dark Ruby | $140.00 | far below comparable items | $69.00 | comparable item: ($120 Value) Mason Pearson Pocket Bristle & Nylon  |
| Beauty | 168574151 Restorative Facial Cream with Shea Butter by Sisley for Unisex - 1.4 o | $139.99 | far below comparable items | $76.59 | comparable item: Self Tanning Hydrating Facial Skin Care by Sisley  |
| Beauty | 103336327 Concealer Dark Skin Vex Pro Foundation Wet Wild Concealer The Highligh | $139.97 | far below comparable items | $93.31 | comparable item: Concealer Dark Skin Vex Pro Foundation Wet Wild Co |
| Beauty | 105998881 Makeup Carrying for Teens Toiletries Bottles Organization And Storage  | $139.97 | far below comparable items | $69.98 | comparable item: Organizer for Makeup Brushes Big Travel Makeup Org |
| Beauty | 110154792 Make up Girls 10-12 Makeup Pencils Spray Makeup Chocolate Eyes Eyelid  | $139.97 | far below comparable items | $12.86 | median price of the same kind of item |
| Beauty | 110537396 Contouring Stick Organic Amazing Concealer Hide Concealer Be Bright Il | $139.97 | far below comparable items | $12.86 | median price of the same kind of item |
| Beauty | 110749503 Baby Elastic Hair Ties Smart Sleeper Toddler Scrunchies in Bulk Girl S | $139.97 | far below comparable items | $34.99 | comparable item: Clear Hair Rubber Bands Clear Small Hair Elastics  |
| Beauty | 119242276 Hair Conditioner for Damaged Hair Curl Leave in Conditioner for Curly  | $139.97 | far below comparable items | $116.64 | comparable item: Oil Hair Products Curl Conditioner Glamour Wash Cu |
| Beauty | 125262616 Baby Suntan Lotion Spray Men's Face Wash for Oily Skin Hydrating Sunbl | $139.97 | far below comparable items | $62.99 | comparable item: Sunblock Spray for Face Kids Face Sunblock Titaniu |
| Beauty | 126362263 but Puff Individual Use Sponges Beauty Sponges on Deal Face Wash Gel P | $139.97 | far below comparable items | $10.70 | median price of the same kind of item |
| Beauty | 129089036 Infallible 24hr Fresh Wear Foundation Banana Low Moisturizing Stick Fo | $139.97 | far below comparable items | $83.61 | comparable item: Infallible 24hr Fresh Wear Foundation Banana Low M |
| Beauty | 132158066 Glitter Liner Korean Makeup Highlighter Stick for Eyes Makeup Highligh | $139.97 | far below comparable items | $81.29 | comparable item: Glitter Liner Korean Makeup Highlighter Stick for  |
| Beauty | 138390441 Eye Highlighter Pencil under Eye Hydration Photo Focus Concealer Total | $139.97 | far below comparable items | $83.61 | comparable item: Eye Highlighter Pencil under Eye Hydration Photo F |
| Beauty | 141572159 Debra Mannequin Head Color Hair Extensions Clamp Mannequin Head Hair f | $139.97 | far below comparable items | $77.76 | comparable item: Debra Mannequin Head Color Hair Extensions Clamp M |
| Beauty | 141843721 Face Sunblock Kids Organic Sunblock Travel Size Easy Greasy Drunken El | $139.97 | far below comparable items | $32.40 | comparable item: Organic Face Sunblock Sweat Lotion Body Skin Laund |
| Beauty | 144242902 Hair Care Products Leave in Conditioner Heated Caps for Deep Condition | $139.97 | far below comparable items | $62.73 | comparable item: Low Porosity Hair Products for Natural Hair 2-1 Sh |
| Beauty | 145447863 Cover Stick Concealer Oil Cover Stick Concealer Fair Eye Concealer Moi | $139.97 | far below comparable items | $69.98 | comparable item: Cover Stick Concealer Oil Cover Stick Concealer Fa |
| Beauty | 146693397 Fine Thin Hair Products Uittey2 Hair Brush No More Frizz for Thin Hair | $139.97 | far below comparable items | $83.61 | comparable item: Fine Thin Hair Products Uittey2 Hair Brush No More |
| Beauty | 159294447 Instant Age Rewind Concealer Girl Pro Concealer Eye Concealer Face Mak | $139.97 | far below comparable items | $90.72 | comparable item: Instant Age Rewind Concealer Girl Pro Concealer Ey |
| Beauty | 161584657 Beauty Set Makeup Facial Care for Women Men's Pomade Set Face Stuff fo | $139.97 | far below comparable items | $84.98 | comparable item: Mens Facial Care Set Facial Products Skin Care for |
| Beauty | 167813738 Scar Face Makeup Moisturizers for Dry Skin on Face Sunblock Spray Trav | $139.97 | far below comparable items | $12.86 | median price of the same kind of item |
| Beauty | 170077990 Liner Sculpting Bar Setting Spray for Makeup Long Lasting Tartiest We  | $139.97 | far below comparable items | $62.71 | comparable item: We Decided on Forever Highlighter Makeup Pencil fo |
| Beauty | 173320836 Eye Cover up under Vehicle Roller Bruise Cover up Intensive Tint Highl | $139.97 | far below comparable items | $125.42 | comparable item: Eye Cover up under Vehicle Roller Bruise Cover up  |
| Beauty | 173902271 Eye Stick Roll on Cosmetics Makeup Eyes Monsieur Mediocre under Eye Hy | $139.97 | far below comparable items | $93.31 | comparable item: Eye Stick Roll on Cosmetics Makeup Eyes Monsieur M |
| Beauty | 178686073 Hair Clips for Girls Wedding Wooden Hair Sticks Hair Care Bundle for T | $139.97 | far below comparable items | $41.92 | comparable item: Hair Clips for Girls Wedding Wooden Hair Sticks Ha |
| Beauty | 181919681 Headband Short Hair Satin Hair Wrap for Sleeping Hair Wax Hair Cover f | $139.97 | far below comparable items | $62.71 | comparable item: Headband Short Hair Satin Hair Wrap for Sleeping H |
| Beauty | 184582587 Coil Hair Ties Clear Ponytail Elastics Thick Hair Bands for Buns Hair  | $139.97 | far below comparable items | $125.44 | comparable item: Coil Hair Ties Clear Ponytail Elastics Thick Hair  |
| Beauty | 187007457 Eye Cover up under Vehicle Roller Bruise Cover up Intensive Tint Highl | $139.97 | far below comparable items | $125.42 | comparable item: Eye Cover up under Vehicle Roller Bruise Cover up  |
| Beauty | 187492994 Kids Hair Clips Glitter Colorful Snap Hair Clips Rainbow Hair Bows for | $139.97 | far below comparable items | $89.42 | comparable item: Kids Hair Clips Glitter Colorful Snap Hair Clips R |
| Beauty | 199221737 Hair Clips for Girls Wedding Wooden Hair Sticks Hair Care Bundle for T | $139.97 | far below comparable items | $41.92 | comparable item: Hair Clips for Girls Wedding Wooden Hair Sticks Ha |
| Beauty | 199637151 B004y960 Crape Erase Fit Glow Beauty Cosmetics J Cat Beauty by Conceal | $139.97 | far below comparable items | $69.98 | comparable item: B004y960 Crape Erase Fit Glow Beauty Cosmetics J C |
| Beauty | 546290266 Unique Bargains Body Wave Human Hair Extension 18"20"22" 3 Bundles Rem | $139.97 | far below comparable items | $104.42 | comparable item: Unique Bargains Body Wave Human Hair Extension 14" |
| Beauty | 564187286 1.75" EMOTICON LIP GLOSS, Case of 72 | $139.68 | far below comparable items | $73.50 | comparable item: MONKEY LIP GLOSS, Case of 24 |
| Beauty | 47466214 Burberry Brit Sheer Eau De Toilette Spray 3.3 Oz / 100 Ml | $139.50 | far below comparable items | $209.65 | comparable item: Burberry Brit eau de toilette spray 1.7 oz |
| Beauty | 924093829 Virgin Human Hair Straight 12-24" 2-4 Bundles 6A Brazilian Weave Sliky | $138.08 | far below comparable items | $105.68 | comparable item: Virgin Human Hair Straight 12-24" 2-4 Bundles 6A B |
| Beauty | 336198428 10 in 1 Stainless Steel Manicure Pedicure Set With Leather Travel Case | $137.45 | far below comparable items | $27.98 | comparable item: Professional Stainless Steel Manicure Pedicure Set |
| Beauty | 414530911 10 in 1 Stainless Steel Manicure Pedicure Set With Leather Travel Case | $137.45 | far below comparable items | $27.98 | comparable item: Professional Stainless Steel Manicure Pedicure Set |
| Beauty | 233145232 Unique Bargains Body Wave Human Hair Extension 20"22"24" 3 Bundles Rem | $136.85 | far below comparable items | $104.42 | comparable item: Unique Bargains Body Wave Human Hair Extension 14" |
| Beauty | 27016683 Mason Pearson Junior Military Bristle/Nylon Mix Hair Brush | $135.95 | far below comparable items | $89.89 | comparable item: Mason Pearson Universal Military All Nylon Hair Br |
| Beauty | 567301832 Chapstick 38pc SK | $135.24 | far below comparable items | $4.41 | median price of the same kind of item |
| Beauty | 888077977 Dual Action Spray Air Brush And Compressor Set For Temporary Tattoo Na | $135.22 | far below comparable items | $7.84 | median price of the same kind of item |
| Beauty | 146484710 Hair 911 Blonde Clip In Body Wave Hair Extensions 26" | $134.94 | far below comparable items | $58.39 | comparable item: Hair 911 Blonde Clip In Body Wave Hair Extensions  |
| Beauty | 378289008 Hair 911 Clip In Body Wave Hair Extensions 26" | $134.94 | far below comparable items | $84.78 | comparable item: Clip In Body Wave Hair Extensions 14" |
| Beauty | 624268347 Hair 911 Clip In Straight Hair Extensions 26" | $134.94 | far below comparable items | $106.40 | comparable item: Hair 911 Clip In Straight Hair Extensions 22" |
| Beauty | 761801204 Hair 911 Blonde Clip In Straight Hair Extensions 26" | $134.94 | far below comparable items | $96.87 | comparable item: Hair 911 Blonde Clip In Straight Hair Extensions 2 |
| Beauty | 416415840 EMOTICON ICE POP LIP GLOSS, Case of 72 | $134.34 | far below comparable items | $73.50 | comparable item: MONKEY LIP GLOSS, Case of 24 |
| Beauty | 205949380 Unique Bargains Loose wave Human Hair Extension 20"22"24" 3 Bundles Re | $133.32 | far below comparable items | $119.86 | comparable item: Unique Bargains Loose wave Human Hair Extension 20 |
| Beauty | 52079566 Jerome Russell Spray On Hair Color Thickener, Black, 3.5 Oz | $133.29 | far below comparable items | $65.70 | comparable item: Jerome Russell Spray-On Hair Color Thickener, Dark |
| Beauty | 592053845 IGIA Natural beauty 10 piece ultra soft oval makeup brush set | $129.99 | far below comparable items | $26.99 | comparable item: Natural beauty 10 piece ultra soft oval makeup bru |
| Beauty | 403522274 Unique Bargains Loose Curly Human Hair Extension 22"22"22" 3 Bundles R | $129.95 | far below comparable items | $78.84 | comparable item: Loose Curly Human Hair Extension 16"16"16" 3 Bundl |
| Beauty | 649721288 Dual Action Spray Air Brush And Compressor Set For Temporary Tattoo Na | $129.86 | far below comparable items | $7.84 | median price of the same kind of item |
| Beauty | 19921112069 5 in 1 High-Speed Hot Air Styler, Professional Frizz-Free Hair Dryer B | $129.68 | far below comparable items | $99.99 | comparable item: 5 in 1 High-Speed Hot Air Styler, Professional Fri |
| Beauty | 128927523 Erem 249CER 249CER TWEEZERS 130MM | $127.83 | far below comparable items | $66.93 | comparable item: EREM 29W30 Tweezers For 0.30Mm Size Wire |
| Beauty | 143759420 Art of Shaving Manicure Set, Black Leather, 7 Ct | $127.74 | far below comparable items | $6.17 | comparable item: 10 Piece Manicure Set (Black) |
| Beauty | 897115806 IGIA Premium Electric Silicone Pad EyeLash Curler Tool | $125.99 | far below comparable items | $11.99 | comparable item: IGIA Electric Silicone Pad EyeLash Curler Tool |
| Beauty | 143586365 Full Sexy for Men Real Size Scandal Lashes Forbidden Y 11 11 Fresh And | $125.44 | far below comparable items | $31.35 | comparable item: Top Load Midnight Madness Men Sexy Full Scandal by |
| Beauty | 162721606 Tip Concealer Boxes Makeup Counselor Makeup Cover Girl Clean Fresh Oil | $125.44 | far below comparable items | $81.29 | comparable item: Tip Concealer Boxes Makeup Counselor Makeup Cover  |
| Beauty | 101299217 Eye Shadow Pen Afterglow Highlighter Brush Wet & Wild Makeup Stick Mak | $125.42 | far below comparable items | $38.89 | comparable item: Inner Eye Highlighter Makeup Korean Highlighter Ma |
| Beauty | 110647696 Vintage Suntan Lotion Sunblock Spray 70 The Inky List Face Sunblock Lo | $125.42 | far below comparable items | $99.79 | comparable item: Vintage Suntan Lotion Sunblock Spray 70 The Inky L |
| Beauty | 118514369 Beauty Youth Hair Easy Tech Hair Color Speedy 20 Volume Hair Developer | $125.42 | far below comparable items | $11.78 | median price of the same kind of item |
| Beauty | 129458413 Headbands for Women 5 Spiral Scrunchies Strong Hold Thin Hair Ties for | $125.42 | far below comparable items | $31.35 | comparable item: Fabric Scrunchies Scrunchies Ribbons for Girls Tod |
| Beauty | 132667836 Headbands for Women 5 Spiral Scrunchies Strong Hold Thin Hair Ties for | $125.42 | far below comparable items | $31.35 | comparable item: Fabric Scrunchies Scrunchies Ribbons for Girls Tod |
| Beauty | 145750900 Curly Ponytail Holder 70 Scrunchies Small Hair Elastics 2mm Large Pony | $125.42 | far below comparable items | $55.44 | comparable item: Curly Ponytail Holder 70 Scrunchies Small Hair Ela |
| Beauty | 168502940 Vintage Suntan Lotion Sunblock Spray 70 The Inky List Face Sunblock Lo | $125.42 | far below comparable items | $99.79 | comparable item: Vintage Suntan Lotion Sunblock Spray 70 The Inky L |
| Beauty | 173838169 Face Wash for Dry Skin for Face Glow Face Skin Removal Remover for Fac | $125.42 | far below comparable items | $81.29 | comparable item: Skin Remover Pen Number 7 Skin Care Products Mens  |
| Beauty | 175618737 Curly Ponytail Holder 70 Scrunchies Small Hair Elastics 2mm Large Pony | $125.42 | far below comparable items | $55.44 | comparable item: Curly Ponytail Holder 70 Scrunchies Small Hair Ela |
| Beauty | 185355337 Glow Wand Makeup Dark Eye Foundation Stick Full Coverage Pot Beard Eye | $125.42 | far below comparable items | $99.79 | comparable item: Glow Wand Makeup Dark Eye Foundation Stick Full Co |
| Beauty | 185948252 Exfoliating Pads for Face Sebum Remover Facial Stone Puffy Eyes Facial | $125.42 | far below comparable items | $10.31 | median price of the same kind of item |
| Beauty | 187476408 Age Rewind Concealer Cool Hydrating Eye Stick 1 Stuff Concealers under | $125.42 | far below comparable items | $93.31 | comparable item: Pro Conceal Cover Concealer L Midnight Contouring  |
| Beauty | 187910419 Beauty Youth Hair Easy Tech Hair Color Speedy 20 Volume Hair Developer | $125.42 | far below comparable items | $11.78 | median price of the same kind of item |
| Beauty | 192298859 under Eye Concealer under Eye Dark Foundation Makeup Full Coverage Har | $125.42 | far below comparable items | $62.71 | comparable item: under Eye Concealer under Eye Dark Foundation Make |
| Beauty | 195922076 Thin Hair Tie Kids Hair Bobbles Scrunchies with Zipper under 5 with Cl | $125.42 | far below comparable items | $34.99 | comparable item: Clear Hair Rubber Bands Clear Small Hair Elastics  |
| Beauty | 196863804 Glow Wand Makeup Dark Eye Foundation Stick Full Coverage Pot Beard Eye | $125.42 | far below comparable items | $99.79 | comparable item: Glow Wand Makeup Dark Eye Foundation Stick Full Co |
| Beauty | 314595501 PMD Clean Pro Blush with Rose Quartz | $125.30 | far below comparable items | $11.11 | median price of the same kind of item |
| Beauty | 284956737 Lancer Triple Peptide Drops with Vitamin E + Niacinamide 1oz/30ml *New | $125.00 | far below comparable items | $5.70 | median per-unit price of comparable items |
| Beauty | 502039480 Elizabeth Arden Ceramide Vitamin C Capsules - Radiance Renewal Serum 9 | $125.00 | far below comparable items | $11.39 | median price of the same kind of item |
| Beauty | 782834116 Mia Secret Professional Acrylic Nail Kit (KIT-03) | $125.00 | far below comparable items | $14.99 | comparable item: Mia Secret Professional Acrylic Nail System Liquid |
| Beauty | 12285065848 Sweethearts Headband | $125.00 | far below comparable items | $3.00 | comparable item: HEADBAND 2 PACK |
| Beauty | 341642871 Physicians Formula 8pcpf Allstar 11884 | $123.84 | far below comparable items | $11.88 | median price of the same kind of item |
| Beauty | 103499374 Lipstick Holder for Purse Womens Makeup Lip Gloss Moisturizing Filler  | $123.44 | far below comparable items | $61.73 | comparable item: Lipstick Holder for Purse Womens Makeup Lip Gloss  |
| Beauty | 109463624 Extra Long Nails Tips Full Tip Nails Coffin Short Nails Short Long on  | $123.44 | far below comparable items | $61.71 | comparable item: Extra Long Nails Tips Full Tip Nails Coffin Short  |
| Beauty | 111450526 Clear Full Cover Nail Tips Extra Long Nail Acrylic Tips Coffin Oval Sh | $123.44 | far below comparable items | $61.71 | comparable item: Extra Long Nails Tips Full Tip Nails Coffin Short  |
| Beauty | 115877117 Neutral Lipstick Frank Color Changing Lip Gloss Mini Lipstick Lip Glos | $123.44 | far below comparable items | $88.00 | comparable item: Neutral Lipstick Frank Color Changing Lip Gloss Mi |
| Beauty | 117443746 Pretty Little Thing Makeup Lip Gloss Glitter Base Korean Lip Peel Lip  | $123.44 | far below comparable items | $68.57 | comparable item: Pretty Little Thing Makeup Lip Gloss Glitter Base  |
| Beauty | 119736353 Lipstick Battery Five And below Items Sinless Beauty Long Lasting Lip  | $123.44 | far below comparable items | $88.00 | comparable item: Lipstick Battery Five And below Items Sinless Beau |
| Beauty | 122841072 Hypnotized Asian Crush 28 Lip Gloss 5 Items And under Lip Care for Dry | $123.44 | far below comparable items | $5.19 | median price of the same kind of item |
| Beauty | 124269330 Cordless Nail File 100 Grit Nail File Files for Nails Pack Buffer for  | $123.44 | far below comparable items | $7.84 | median price of the same kind of item |
| Beauty | 124996202 Lipstick Natural Color Earth Lipstick Color Design Lipstick 12 Days of | $123.44 | far below comparable items | $61.73 | comparable item: Lipstick Natural Color Earth Lipstick Color Design |
| Beauty | 125755075 Nipper Nails Nails Buffer Shiny Filer for Nails with Acrylic Nail File | $123.44 | far below comparable items | $58.91 | comparable item: Nail Buffer 180 Grit Emery Board Pusher Manicure A |
| Beauty | 127003914 Waterline Eye to New Brow Gel Eye Gel Liner Makeup Forever Setting Spr | $123.44 | far below comparable items | $82.29 | comparable item: Waterline Eye to New Brow Gel Eye Gel Liner Makeup |
| Beauty | 127504712 Nails Tips Nail Tips round Nail on Coffin Nail Tips Clear Nail Tips Fu | $123.44 | far below comparable items | $7.84 | median price of the same kind of item |
| Beauty | 129218013 Vegan Lip Gloss Base Clear Lip Gel for Girls Lip Gloss Clear Lip Kits  | $123.44 | far below comparable items | $88.00 | comparable item: Vegan Lip Gloss Base Clear Lip Gel for Girls Lip G |
| Beauty | 129745620 Full Cover Nail Tips Ballerina Shape Full Cover Nail Tips Short Baller | $123.44 | far below comparable items | $61.73 | comparable item: on Acrylic Nails Pack Clear Ballerina Nail Tips Fu |
| Beauty | 132985836 Nail Cuticle Drill Large Rose Nail 4 Nail File 14mm Quartz Nail Pedicu | $123.44 | far below comparable items | $7.84 | median price of the same kind of item |
| Beauty | 133907004 Nail Lot Gel Lens Polish Flashing Glitter Polish Holiday Gel Polish Fr | $123.44 | far below comparable items | $61.73 | comparable item: Nail Lot Gel Lens Polish Flashing Glitter Polish H |
| Beauty | 134789981 Lipstick Holder for Purse Womens Makeup Lip Gloss Moisturizing Filler  | $123.44 | far below comparable items | $61.73 | comparable item: Lipstick Holder for Purse Womens Makeup Lip Gloss  |
| Beauty | 135032775 Gothic Makeup Makeup Erasers The Longest Line on The Map Eye Pencil Co | $123.44 | far below comparable items | $44.19 | comparable item: Cat Eye Stencil Roll on Glitter Gel Liner High End |
| Beauty | 139045547 Girl Lip Plumper Tinted Lip Gloss Lip Gloss Girls Candy Max Lip Gloss  | $123.44 | far below comparable items | $82.29 | comparable item: Girl Lip Plumper Tinted Lip Gloss Lip Gloss Girls  |
| Beauty | 139176395 Pretty Little Thing Makeup Lip Gloss Glitter Base Korean Lip Peel Lip  | $123.44 | far below comparable items | $68.57 | comparable item: Pretty Little Thing Makeup Lip Gloss Glitter Base  |
| Beauty | 139839483 Heavy Duty Nail File Files for Acrylic Nails Board Jewelry 4 Way Nail  | $123.44 | far below comparable items | $58.91 | comparable item: Nail Buffer 180 Grit Emery Board Pusher Manicure A |
| Beauty | 140024562 Eye Brow Gel Tinted Eyebrow Pencils Medium Eyebrow Color for Hair Eyeb | $123.44 | far below comparable items | $11.62 | median price of the same kind of item |
| Beauty | 141282596 Sand Bands for Nail Drill Fine Nail for Acrylic Nails with Guard on Ma | $123.44 | far below comparable items | $88.00 | comparable item: Nail for Acrylic Nails with Guard Pusher plus Cuti |
| Beauty | 141594548 Nails for Girls Kids Nail Stickers And Decals Jelly Stamper for Nails  | $123.44 | far below comparable items | $7.84 | median price of the same kind of item |
| Beauty | 144061729 Glow in The Dark Lipstick Lip Gloss Scents under 3 Items Jelly Lipstic | $123.44 | far below comparable items | $88.00 | comparable item: Glow in The Dark Lipstick Lip Gloss Scents under 3 |
| Beauty | 144269807 Brow Wax Pen Eyebrow Template for Waxing Eye Brow Brush with Eyebrow C | $123.44 | far below comparable items | $88.00 | comparable item: Brow Wax Pen Eyebrow Template for Waxing Eye Brow  |
| Beauty | 145219831 Nail Polisher Buffer Nail File Metal Coarse 3 Nail Buffer Nail Buffer  | $123.44 | far below comparable items | $7.84 | median price of the same kind of item |
| Beauty | 152079590 Lip up Plumper Maximum Lip Plumper Glitter Lip Glaze Water Proof Makeu | $123.44 | far below comparable items | $88.00 | comparable item: Lip up Plumper Maximum Lip Plumper Glitter Lip Gla |
| Beauty | 152111924 Small Eyelash Curler Individual Eye Lashes Pack Colorful Eyelashes 12d | $123.44 | far below comparable items | $68.57 | comparable item: Small Eyelash Curler Individual Eye Lashes Pack Co |
| Beauty | 152729250 Jelly Stamper for Nails Colorful Rhinestones Glitter for Nails Petite  | $123.44 | far below comparable items | $82.29 | comparable item: Jelly Stamper for Nails Colorful Rhinestones Glitt |
| Beauty | 153509546 Hypnotized Asian Crush 28 Lip Gloss 5 Items And under Lip Care for Dry | $123.44 | far below comparable items | $5.19 | median price of the same kind of item |
| Beauty | 153633894 Brow Mates Fairest Gradient Lipstick Ink The Lip Tint Lip Gloss Suitca | $123.44 | far below comparable items | $80.00 | comparable item: Brow Mates Fairest Gradient Lipstick Ink The Lip T |
| Beauty | 153757448 Tinted Lip Gloss for Kids 28 Milk Lip Gloss Blur Lines Lipstick Lipsti | $123.44 | far below comparable items | $82.29 | comparable item: Tinted Lip Gloss for Kids 28 Milk Lip Gloss Blur L |
| Beauty | 154086790 Lipstick Natural Color Earth Lipstick Color Design Lipstick 12 Days of | $123.44 | far below comparable items | $61.73 | comparable item: Lipstick Natural Color Earth Lipstick Color Design |
| Beauty | 159003498 Lipstick Colors Cosmetics Lipstick Stain Lipstick Lip Gloss Makeup Pro | $123.44 | far below comparable items | $88.00 | comparable item: Lipstick Colors Cosmetics Lipstick Stain Lipstick  |
| Beauty | 161988309 Q Tip Lip Stain Makeup Pearls Glitter Lipstick Lip Plumping Lip Gloss  | $123.44 | far below comparable items | $82.29 | comparable item: Two Faced Lip Plumper Lip Gloss Plumper Long Lasti |
| Beauty | 172012754 Gel Lip Liner Berry Lip Gloss for Girls 10-12 Natural by Highlighter K | $123.44 | far below comparable items | $61.73 | comparable item: Gel Lip Liner Berry Lip Gloss for Girls 10-12 Natu |
| Beauty | 172774482 Coffin Shaped Nail Tips Full Cover Nails Coffin Clear Coffin Nails Sho | $123.44 | far below comparable items | $61.71 | comparable item: Long Clear Acrylic Nails Tips Nail Forms for Acryl |
| Beauty | 173606997 Lip up Plumper Maximum Lip Plumper Glitter Lip Glaze Water Proof Makeu | $123.44 | far below comparable items | $88.00 | comparable item: Lip up Plumper Maximum Lip Plumper Glitter Lip Gla |
| Beauty | 173866277 Jelly Stamper for Nails Colorful Rhinestones Glitter for Nails Petite  | $123.44 | far below comparable items | $82.29 | comparable item: Jelly Stamper for Nails Colorful Rhinestones Glitt |
| Beauty | 176310368 Watermelon Lip Gloss Lip Plumping Gloss Lip Gloss for Teens Little Gir | $123.44 | far above the same kind of item | $88.00 | comparable item: Watermelon Lip Gloss Lip Plumping Gloss Lip Gloss  |
| Beauty | 176691160 Violin Lipstick Peel off Lipstick Static Lipstick Day And Night Lip Pl | $123.44 | far below comparable items | $82.29 | comparable item: Violin Lipstick Peel off Lipstick Static Lipstick  |
| Beauty | 177224020 Glitter Liner Gel Liner Asian Makeup Concealer Graphic Liner Grease Ma | $123.44 | far below comparable items | $82.29 | comparable item: Glitter Liner Gel Liner Asian Makeup Concealer Gra |
| Beauty | 183178747 Lipstick Colors Cosmetics Lipstick Stain Lipstick Lip Gloss Makeup Pro | $123.44 | far below comparable items | $88.00 | comparable item: Lipstick Colors Cosmetics Lipstick Stain Lipstick  |
| Beauty | 185827993 Color for Eyes Makeup Brush Foundation Face Makeup Brushes Korean Foun | $123.44 | far below comparable items | $73.64 | comparable item: Never Wet Wet And Wild Brushes It Makeup Brushes F |
| Beauty | 186786155 berry Eyes Max Valentines Mad Shadow Snowflake Makeup Find My Shadow M | $123.44 | far below comparable items | $8.99 | median price of the same kind of item |
| Beauty | 187036467 Lipstick Sealer Gloss Make up for Teens Lip Gloss Packaging Boxes Dark | $123.44 | far below comparable items | $82.29 | comparable item: Lipstick Sealer Gloss Make up for Teens Lip Gloss  |
| Beauty | 187487527 Lip Liners Shades Lipsticks Bulk Stay on Lipstick with Gloss Lip Liner | $123.44 | far below comparable items | $88.00 | comparable item: Lip Liners Shades Lipsticks Bulk Stay on Lipstick  |
| Beauty | 192712380 Vegan Lip Gloss Base Clear Lip Gel for Girls Lip Gloss Clear Lip Kits  | $123.44 | far below comparable items | $88.00 | comparable item: Vegan Lip Gloss Base Clear Lip Gel for Girls Lip G |
| Beauty | 193825688 Hard Gel Nail Tips Coffin Nails Short Length Long Acrylic Nails Nail f | $123.44 | far below comparable items | $61.73 | comparable item: Hard Gel Nail Tips Coffin Nails Short Length Long  |
| Beauty | 194794621 Long Acrylic Tips Nail Tips Coffin Shape Full Cover Short Gel X Nail T | $123.44 | far below comparable items | $61.73 | comparable item: Nails for on Nails Clear Acrylic Nails Painted Sho |
| Beauty | 198487400 Nail Drill Sanding Bands 240 Pedicure Filer Hand Manicure Bowl Battery | $123.44 | far below comparable items | $7.84 | median price of the same kind of item |
| Beauty | 100257562 Small Rhinestones Kids Nail Stickers French Nail Stamper Nail Stand fo | $123.43 | far below comparable items | $7.84 | median price of the same kind of item |
| Beauty | 101256631 Nails Tips Clear False Designed on Nails Coffin Nails Tips Half Long G | $123.43 | far below comparable items | $68.57 | comparable item: Short Ballerina Nails Clear on Medium Coffin Nails |
| Beauty | 105060061 15mm Lashes 25 Mm Lashes Whole Velour Lashes 16mm Lashes Lashes 20mm L | $123.43 | far below comparable items | $61.71 | comparable item: 15mm Lashes 25 Mm Lashes Whole Velour Lashes 16mm  |
| Beauty | 106567933 Teeth Filler Cute Lip Gloss for Girls Lip Buzzing Lip Oil Light Lip Gl | $123.43 | far below comparable items | $88.00 | comparable item: Teeth Filler Cute Lip Gloss for Girls Lip Buzzing  |
| Beauty | 106625227 Lip Tint Korean Max Gloss Coffee Jelly Makeup Artist Must Haves Deep L | $123.43 | far below comparable items | $82.29 | comparable item: Lip Tint Korean Max Gloss Coffee Jelly Makeup Arti |
| Beauty | 107276536 Lip up Plumper Maximum Lip Plumper Glitter Lip Glaze Water Proof Makeu | $123.43 | far below comparable items | $88.00 | comparable item: Lip up Plumper Maximum Lip Plumper Glitter Lip Gla |
| Beauty | 107811514 Nail Polish Remover Clips Bits for Nail Cutters Tweezers Eyelash Exten | $123.43 | far below comparable items | $61.71 | comparable item: Nail Polish Remover Clips Bits for Nail Cutters Tw |
| Beauty | 110196043 Impress Mini Nails Impress Color on Nails Nails for Acrylic Tips Clear | $123.43 | far below comparable items | $7.84 | median price of the same kind of item |
| Beauty | 112044036 Nails of Long Nail Nails Curved Short Clear Coffin Nail Tips False Nai | $123.43 | far below comparable items | $7.84 | median price of the same kind of item |
| Beauty | 112663206 Denounce Makeup Eye Shadow Corner Eye Highlighter Pencil The Shadow Wi | $123.43 | far below comparable items | $82.29 | comparable item: Corner Eye Highlighter Pencil Korean Glitter Liner |
| Beauty | 113127399 Nail Dot Pen Manicure Sticks for Nails Acrylic Nail Decorating Small N | $123.43 | far below comparable items | $80.00 | comparable item: Nail Dot Pen Manicure Sticks for Nails Acrylic Nai |
| Beauty | 115269192 Clear Lip Gloss in A Tube Cute Lipsticks Long Wear Lip Gloss Beauty Co | $123.43 | far below comparable items | $82.29 | comparable item: Clear Lip Gloss in A Tube Cute Lipsticks Long Wear |
| Beauty | 115280230 Pretty Little Thing Makeup Lip Gloss Glitter Base Korean Lip Peel Lip  | $123.43 | far below comparable items | $68.57 | comparable item: Pretty Little Thing Makeup Lip Gloss Glitter Base  |
| Beauty | 116011228 Eyelashes False Big Lashes Eyelash Extension Lashes .07 Suitcase Packa | $123.43 | far below comparable items | $82.29 | comparable item: Eyelashes False Big Lashes Eyelash Extension Lashe |
| Beauty | 116442521 Glitter Liner Korean Makeup Highlighter Stick for Eyes Makeup Highligh | $123.43 | far below comparable items | $81.29 | comparable item: Glitter Liner Korean Makeup Highlighter Stick for  |
| Beauty | 117458750 Gel Polish Holiday Parrot Polish Peel off Base Coat for Nails Top And  | $123.43 | far below comparable items | $61.71 | comparable item: Gel Polish Holiday Parrot Polish Peel off Base Coa |
| Beauty | 117685591 Lip Gloss Packs for Teens Super Skin Tint Syrup Cosmetics Lip Plumper  | $123.43 | far below comparable items | $61.73 | comparable item: Lip Gloss Packs for Teens Super Skin Tint Syrup Co |
| Beauty | 117733655 28 Makeup Lip Gloss for Kids under 8 Lip Gloss Clear Tube It up Lip Pl | $123.43 | far below comparable items | $82.29 | comparable item: 28 Makeup Lip Gloss for Kids under 8 Lip Gloss Cle |
| Beauty | 118098646 Clear Full Cover Nail Tips Extra Long Nail Acrylic Tips Coffin Oval Sh | $123.43 | far below comparable items | $61.71 | comparable item: Extra Long Nails Tips Full Tip Nails Coffin Short  |
| Beauty | 118423135 City Clear Plumping Lip Gloss Lip Gloss for Little Girls Scents for Li | $123.43 | far below comparable items | $88.00 | comparable item: Lip Glosses for Teens Organic Korean Lipstick Glos |
| Beauty | 119289486 berry Eyes Max Valentines Mad Shadow Snowflake Makeup Find My Shadow M | $123.43 | far below comparable items | $8.99 | median price of the same kind of item |
| Beauty | 119389351 Natural Nail Tips Medium Short Nail Tips Coffin Shape Half Cover Short | $123.43 | far below comparable items | $61.71 | comparable item: Long Clear Acrylic Nails Tips Nail Forms for Acryl |
| Beauty | 120758065 City Clear Plumping Lip Gloss Lip Gloss for Little Girls Scents for Li | $123.43 | far below comparable items | $88.00 | comparable item: Lip Glosses for Teens Organic Korean Lipstick Glos |
| Beauty | 121111233 Lip Moisturizer And Plumper 28 Makeup Lip Gloss for Girls 10-12 Real L | $123.43 | far below comparable items | $82.29 | comparable item: Lip Moisturizer And Plumper 28 Makeup Lip Gloss fo |
| Beauty | 121202488 Lip Gloss Kits for Kids Mini Fruit Stickers for Lip Gloss Lip Gloss Co | $123.43 | far below comparable items | $82.29 | comparable item: Lip Gloss Kits for Kids Mini Fruit Stickers for Li |
| Beauty | 122617392 Eyelashes False Big Lashes Eyelash Extension Lashes .07 Suitcase Packa | $123.43 | far below comparable items | $82.29 | comparable item: Eyelashes False Big Lashes Eyelash Extension Lashe |
| Beauty | 123115201 Long Nails Tips Straight Coffin Clear Seal Acrylic Nail Tips with Glue | $123.43 | far below comparable items | $61.73 | comparable item: Nails for on Nails Clear Acrylic Nails Painted Sho |
| Beauty | 124041565 Grit Files for Nails 100/180 Nail with Catcher Japan One Minute Manicu | $123.43 | far below comparable items | $58.91 | comparable item: Nail Buffer 180 Grit Emery Board Pusher Manicure A |
| Beauty | 124695821 Pads for Tint 25mm Lashes Eyelash Extensions 3d Eyelashes 20mm Anime E | $123.43 | far below comparable items | $82.29 | comparable item: Pads for Tint 25mm Lashes Eyelash Extensions 3d Ey |
| Beauty | 125424954 Velour Lashes Make up Concealer for Face Small Smell Proof Container R | $123.43 | far below comparable items | $77.76 | comparable item: Velour Lashes Make up Concealer for Face Small Sme |
| Beauty | 125929843 after Pigments Lipstick Lip Gloss And Lipstick Mauve Beauty Mini Lipst | $123.43 | far below comparable items | $82.29 | comparable item: after Pigments Lipstick Lip Gloss And Lipstick Mau |
| Beauty | 127145202 Nail Dot Pen Manicure Sticks for Nails Acrylic Nail Decorating Small N | $123.43 | far below comparable items | $80.00 | comparable item: Nail Dot Pen Manicure Sticks for Nails Acrylic Nai |
| Beauty | 128976371 Gel on Nails Medium Coffin Coffin Extra Long Nail Tips on Coffin Nails | $123.43 | far below comparable items | $28.57 | comparable item: in Nails Clear Nail Gel Short Nail Tips for Acryli |
| Beauty | 132164047 Violin Lipstick Peel off Lipstick Static Lipstick Day And Night Lip Pl | $123.43 | far below comparable items | $82.29 | comparable item: Violin Lipstick Peel off Lipstick Static Lipstick  |
| Beauty | 132556335 Names Hydro Liner Vegan Eye Makeup Remover Chocolate Pencil Tear Eye L | $123.43 | far below comparable items | $61.73 | comparable item: Wear It like A Eye Liner Stencil Sweet Liner Line  |
| Beauty | 132840047 Clear Nail Full Cover Tips Acrylic Nail Stickers Medium Coffin Nails C | $123.43 | far below comparable items | $61.73 | comparable item: on Acrylic Nails Pack Clear Ballerina Nail Tips Fu |
| Beauty | 134919764 Gel Nail Covers for Cats Acrylic Nail Forms Reusable Nails Long Length | $123.43 | far below comparable items | $68.57 | comparable item: Short Ballerina Nails Clear on Medium Coffin Nails |
| Beauty | 135916045 Lip Gloss Bundles with Candy Lip Conditioner Gloss Candy Doll Makeup G | $123.43 | far below comparable items | $61.71 | comparable item: Lip Gloss Bundles with Candy Lip Conditioner Gloss |
| Beauty | 136581406 Lip Liner Retractable Doll 10 Cosmetics Eyebrow Lip Gloss with Lights  | $123.43 | far below comparable items | $82.29 | comparable item: Lip Liner Retractable Doll 10 Cosmetics Eyebrow Li |
| Beauty | 136881281 Lipstick Holder for Purse Womens Makeup Lip Gloss Moisturizing Filler  | $123.43 | far below comparable items | $61.73 | comparable item: Lipstick Holder for Purse Womens Makeup Lip Gloss  |
| Beauty | 136933138 Eyelashes False Big Lashes Eyelash Extension Lashes .07 Suitcase Packa | $123.43 | far below comparable items | $82.29 | comparable item: Eyelashes False Big Lashes Eyelash Extension Lashe |
| Beauty | 138686705 15mm Lashes 25 Mm Lashes Whole Velour Lashes 16mm Lashes Lashes 20mm L | $123.43 | far below comparable items | $61.71 | comparable item: 15mm Lashes 25 Mm Lashes Whole Velour Lashes 16mm  |
| Beauty | 138824450 Lip Color Pigment Lip Women's Lip Gloss Dry Rose Petals Doll Clothes L | $123.43 | far below comparable items | $8.82 | median price of the same kind of item |
| Beauty | 138920355 Nay Lashes Couture Eyelashes 30mm Lashes Pack Long Wispy Lashes Short  | $123.43 | far below comparable items | $8.32 | median price of the same kind of item |
| Beauty | 141406029 All Day Lipstick My Wink Glitter Lip Gloss Korean Lip Gloss That's It  | $123.43 | far below comparable items | $61.71 | comparable item: All Day Lipstick My Wink Glitter Lip Gloss Korean  |
| Beauty | 142780922 Salon Lashes 614 20 Mm Lashes 3 Second Lashes Empty 3d Eyelashes 20mm  | $123.43 | far below comparable items | $80.00 | comparable item: Salon Lashes 614 20 Mm Lashes 3 Second Lashes Empt |
| Beauty | 142820966 Book 20mm 20 Pairs False Eyelashes Short Lashes Bulk C Curl Lashes Str | $123.43 | far below comparable items | $27.43 | comparable item: Eyelash Brush with Cap Strip Lashes Natural Medium |
| Beauty | 144341944 Eyelashes False Big Lashes Eyelash Extension Lashes .07 Suitcase Packa | $123.43 | far below comparable items | $82.29 | comparable item: Eyelashes False Big Lashes Eyelash Extension Lashe |
| Beauty | 144605051 Cute Lip Gloss for Teen Girls Clear Mini Suitcase for Lip Gloss Packag | $123.43 | far below comparable items | $68.57 | comparable item: Kids Lip Gloss Lip Plumper Lip Gloss Clear Lip Bab |
| Beauty | 144747770 Small Eyelash Curler Individual Eye Lashes Pack Colorful Eyelashes 12d | $123.43 | far below comparable items | $68.57 | comparable item: Small Eyelash Curler Individual Eye Lashes Pack Co |
| Beauty | 144947110 All Day Lipstick My Wink Glitter Lip Gloss Korean Lip Gloss That's It  | $123.43 | far below comparable items | $61.71 | comparable item: All Day Lipstick My Wink Glitter Lip Gloss Korean  |
| Beauty | 147439349 Acrylic Nail Trainer Coffin Full Nail Tips False Nails Tips Clear Prac | $123.43 | far below comparable items | $45.71 | comparable item: Acrylic Nails on Medium Length Daughters of The Je |
| Beauty | 147439505 Natural Nail Tips Medium Short Nail Tips Coffin Shape Half Cover Short | $123.43 | far below comparable items | $61.71 | comparable item: Long Clear Acrylic Nails Tips Nail Forms for Acryl |
| Beauty | 149058624 Dime Beauty 5 Items And under Fiber Color Proof Mega Volume Lashes Str | $123.43 | far below comparable items | $8.32 | median price of the same kind of item |
| Beauty | 149147813 All Day Lipstick My Wink Glitter Lip Gloss Korean Lip Gloss That's It  | $123.43 | far below comparable items | $61.71 | comparable item: All Day Lipstick My Wink Glitter Lip Gloss Korean  |
| Beauty | 149252060 All Day Lipstick My Wink Glitter Lip Gloss Korean Lip Gloss That's It  | $123.43 | far below comparable items | $61.71 | comparable item: All Day Lipstick My Wink Glitter Lip Gloss Korean  |
| Beauty | 149592544 Nail Lot Gel Lens Polish Flashing Glitter Polish Holiday Gel Polish Fr | $123.43 | far below comparable items | $61.73 | comparable item: Nail Lot Gel Lens Polish Flashing Glitter Polish H |
| Beauty | 153143786 15mm Lashes 25 Mm Lashes Whole Velour Lashes 16mm Lashes Lashes 20mm L | $123.43 | far below comparable items | $61.71 | comparable item: 15mm Lashes 25 Mm Lashes Whole Velour Lashes 16mm  |
| Beauty | 154050525 Lipstick Jihad Lipstick Context Skin Lipstick Baby Lip Gloss Glossed L | $123.43 | far below comparable items | $88.00 | comparable item: Lipstick Jihad Lipstick Context Skin Lipstick Baby |
| Beauty | 154712220 Beauty Boxes Lipstick Long Lasting en Soft Gel Gloss Medium Makeup Lip | $123.43 | far below comparable items | $82.29 | comparable item: Beauty Boxes Lipstick Long Lasting en Soft Gel Glo |
| Beauty | 155810708 Organic Lipstick Water Lip Stain Lawless Lipstick Lipstick That Stays  | $123.43 | far below comparable items | $68.57 | comparable item: Organic Lipstick Water Lip Stain Lawless Lipstick  |
| Beauty | 156328274 after Pigments Lipstick Lip Gloss And Lipstick Mauve Beauty Mini Lipst | $123.43 | far below comparable items | $82.29 | comparable item: after Pigments Lipstick Lip Gloss And Lipstick Mau |
| Beauty | 156671286 Lip Moisturizer And Plumper 28 Makeup Lip Gloss for Girls 10-12 Real L | $123.43 | far below comparable items | $82.29 | comparable item: Lip Moisturizer And Plumper 28 Makeup Lip Gloss fo |
| Beauty | 157660106 Coffin Nail Clear Tips Long Acrylic Nails Coffin on Short Coffin Nail  | $123.43 | far below comparable items | $61.71 | comparable item: Coffin Nail Clear Tips Long Acrylic Nails Coffin o |
| Beauty | 157896035 Coffin on Nails Acrylic Nail Finger False Nail Tips Color Chart Long N | $123.43 | far below comparable items | $61.73 | comparable item: Coffin Shaped Nail Tips Half Cover Short Tips on N |
| Beauty | 158816485 Again Beauty Korean Color Happy New Brow Eye for Eyelash Growth 805 La | $123.43 | far below comparable items | $10.32 | median price of the same kind of item |
| Beauty | 161680497 Eyelashes with Color on The End Eyelashes Eye Empty Boxes Butterflies  | $123.43 | far below comparable items | $28.57 | comparable item: 8d Lashes Individual Glue 25mm Lashes Packages Eye |
| Beauty | 161683430 Lip Stain Lip Stain Peel off Lip Gloss Frosted Lipstick Water Tint Mau | $123.43 | far below comparable items | $82.29 | comparable item: Lip Stain Lip Stain Peel off Lip Gloss Frosted Lip |
| Beauty | 162067791 Clear Full Cover Nail Tips Extra Long Nail Acrylic Tips Coffin Oval Sh | $123.43 | far below comparable items | $61.71 | comparable item: Extra Long Nails Tips Full Tip Nails Coffin Short  |
| Beauty | 167806755 Retractable Lipstick Brush with Cover Japanese Makeup Beauty Products  | $123.43 | far below comparable items | $10.65 | median price of the same kind of item |
| Beauty | 168669533 on Nails Coffin Medium Clear Nail Tips Short Nail Tips Short for Girls | $123.43 | far below comparable items | $61.73 | comparable item: on Nails Coffin Medium Clear Nail Tips Short Nail  |
| Beauty | 170070865 Geller Brow Marker Dark Universal Eyebrow Pencil Eyebrow Concealer Wax | $123.43 | far below comparable items | $9.21 | median price of the same kind of item |
| Beauty | 170133227 Acrylic Nails Gel Nails Kits with Everything Nail Polishes Not Polish  | $123.43 | far below comparable items | $7.84 | median price of the same kind of item |
| Beauty | 170287558 All Day Lipstick My Wink Glitter Lip Gloss Korean Lip Gloss That's It  | $123.43 | far below comparable items | $61.71 | comparable item: All Day Lipstick My Wink Glitter Lip Gloss Korean  |
| Beauty | 170583400 Lip up Plumper Maximum Lip Plumper Glitter Lip Glaze Water Proof Makeu | $123.43 | far below comparable items | $88.00 | comparable item: Lip up Plumper Maximum Lip Plumper Glitter Lip Gla |
| Beauty | 171071389 Cargo Lip Liner Lip Monthly 1 Lip Gloss Lipstick with Color Cover Girl | $123.43 | far below comparable items | $80.00 | comparable item: Cargo Lip Liner Lip Monthly 1 Lip Gloss Lipstick w |
| Beauty | 171161878 Bottle Lipstick 726 Channel Lip Gloss Caramel Bars Lipstick Sealer Glo | $123.43 | far below comparable items | $10.65 | median price of the same kind of item |
| Beauty | 171275810 Long Clear Acrylic Nails Tips Nail Forms for Acrylic Nails Full Nails  | $123.43 | far below comparable items | $61.71 | comparable item: Long Clear Acrylic Nails Tips Nail Forms for Acryl |
| Beauty | 171284248 Lip Stain Peel off Lip Pumper Plumper Highlighter Pens Makeup Passion  | $123.43 | far below comparable items | $51.84 | comparable item: Lip Stain Peel off Lip Pumper Plumper Highlighter  |
| Beauty | 171340650 Cargo Lip Liner Lip Monthly 1 Lip Gloss Lipstick with Color Cover Girl | $123.43 | far below comparable items | $80.00 | comparable item: Cargo Lip Liner Lip Monthly 1 Lip Gloss Lipstick w |
| Beauty | 172355384 Makeup Forever Lip Liner Anywhere Summer Lipstick Cute Small Pouch und | $123.43 | far below comparable items | $82.29 | comparable item: Makeup Forever Lip Liner Anywhere Summer Lipstick  |
| Beauty | 173336408 Extra Long Nails Tips Full Tip Nails Coffin Short Nails Short Long on  | $123.43 | far below comparable items | $61.71 | comparable item: Extra Long Nails Tips Full Tip Nails Coffin Short  |
| Beauty | 173344373 Lipstick Colors Cosmetics Lipstick Stain Lipstick Lip Gloss Makeup Pro | $123.43 | far below comparable items | $88.00 | comparable item: Lipstick Colors Cosmetics Lipstick Stain Lipstick  |
| Beauty | 173478810 Lip Gloss Scents Korean Gloss Water Lip Stain Lip Liner Concealer for  | $123.43 | far below comparable items | $80.00 | comparable item: Lip Gloss Scents Korean Gloss Water Lip Stain Lip  |
| Beauty | 174583597 Clear Full Cover Nail Tips Extra Long Nail Acrylic Tips Coffin Oval Sh | $123.43 | far below comparable items | $61.71 | comparable item: Extra Long Nails Tips Full Tip Nails Coffin Short  |
| Beauty | 175216561 Lip Gloss Lip Plumping Lip Gloss Clear Lip Gloss Base Gel Clear Lip Gl | $123.43 | far below comparable items | $80.00 | comparable item: Lip Gloss Lip Plumping Lip Gloss Clear Lip Gloss B |
| Beauty | 175723730 Acrylic Nails Clear Coffin Coffin Full Nail Tips Roofing Tarp Nails Ti | $123.43 | far below comparable items | $61.73 | comparable item: on Nails Coffin Medium Clear Nail Tips Short Nail  |
| Beauty | 175951877 Lipstick Chateau Happily after Lip Liner Clear Lip Stick Coat Its Not  | $123.43 | far below comparable items | $82.29 | comparable item: Lipstick Chateau Happily after Lip Liner Clear Lip |
| Beauty | 176078423 on Tips Acrylic Nail Tips Natural Long Practice Nails for Acrylic Nail | $123.43 | far below comparable items | $7.84 | median price of the same kind of item |
| Beauty | 176545485 Makeup Contouring Makeup Pads Sponge Power Puff Girls Buffer Pads for  | $123.43 | far below comparable items | $62.71 | comparable item: Makeup Puff Washable Makeup Pads under Eye Make up |
| Beauty | 176657963 Full Cover Gel Nail Tips Coffin Nail Acrylic 240 on Coffin Nails 123 G | $123.43 | far below comparable items | $7.84 | median price of the same kind of item |
| Beauty | 177331068 Gel Polish Holiday Parrot Polish Peel off Base Coat for Nails Top And  | $123.43 | far below comparable items | $61.71 | comparable item: Gel Polish Holiday Parrot Polish Peel off Base Coa |
| Beauty | 177726197 Lip Hydration Lip Winter Clear Lipstick Lip Filler Lip Gloss Preppy Sh | $123.43 | far below comparable items | $82.29 | comparable item: Lip Hydration Lip Winter Clear Lipstick Lip Filler |
| Beauty | 179311987 20mm Lashes 3d Eye Curler for Women Book of Lashes Volume 1 Lashes Bul | $123.43 | far below comparable items | $80.00 | comparable item: 20mm Lashes 3d Eye Curler for Women Book of Lashes |
| Beauty | 183050423 Nail Cups for Vegan Dip Nail Lip Gloss Glitter for Lip Gloss Making Ge | $123.43 | far below comparable items | $88.00 | comparable item: Nail Cups for Vegan Dip Nail Lip Gloss Glitter for |
| Beauty | 183581413 Full Cover False Nails Gel Nail Tips Full Cover Extra Long Clear Curve | $123.43 | far below comparable items | $61.73 | comparable item: Acrylic Nails for Small Nails False Nails Coffin S |
| Beauty | 184697593 Fruit Flavo Lip Gloss Fruit Slices for Lip Gloss Lip Gloss Clear Base  | $123.43 | far below comparable items | $61.73 | comparable item: Fruit Flavo Lip Gloss Fruit Slices for Lip Gloss L |
| Beauty | 185484741 Hidden Cosmetics Eye Make up Coastal Scents Inner Eye Highlighter Make | $123.43 | far below comparable items | $6.81 | median price of the same kind of item |
| Beauty | 186446427 Nail Polish Remover Clips Bits for Nail Cutters Tweezers Eyelash Exten | $123.43 | far below comparable items | $61.71 | comparable item: Nail Polish Remover Clips Bits for Nail Cutters Tw |
| Beauty | 187253309 Lip Gloss Natural Aloe Gel Lip Gloss Base Lip Gloss Base Clear 1 Hard  | $123.43 | far below comparable items | $64.80 | comparable item: Dark Lip Tint Color Changing Lip Gloss Base Cake G |
| Beauty | 188383757 Clear Lip Gloss in A Tube Cute Lipsticks Long Wear Lip Gloss Beauty Co | $123.43 | far below comparable items | $82.29 | comparable item: Clear Lip Gloss in A Tube Cute Lipsticks Long Wear |
| Beauty | 188782524 Gel Lip Liner Berry Lip Gloss for Girls 10-12 Natural by Highlighter K | $123.43 | far below comparable items | $61.73 | comparable item: Gel Lip Liner Berry Lip Gloss for Girls 10-12 Natu |
| Beauty | 189958775 Roller Rocks And Facial Scrub Pads Nose Hair Remover High Frequency Fa | $123.43 | far below comparable items | $77.76 | comparable item: Fine Lines And Eye Scrub Cleansing Pads Exfoliatin |
| Beauty | 190244424 Nail Dip Base Coat Nail Nippers for Nails Metal Nail Form Power Nails  | $123.43 | far below comparable items | $9.98 | median price of the same kind of item |
| Beauty | 190457387 New Makeup Plumping Lip Liner Clear Glitter Lipstick Heart Shaped Lips | $123.43 | far below comparable items | $82.29 | comparable item: New Makeup Plumping Lip Liner Clear Glitter Lipsti |
| Beauty | 190879164 Trending Items Favorite Things Full List Eyelash Booster X Candy Last  | $123.43 | far below comparable items | $8.32 | median price of the same kind of item |
| Beauty | 190897160 Hard Gel Nail Tips Coffin Nails Short Length Long Acrylic Nails Nail f | $123.43 | far below comparable items | $61.73 | comparable item: Hard Gel Nail Tips Coffin Nails Short Length Long  |
| Beauty | 191558667 Eye Shadow for Eyes 80s Headband And Wristbands Eye Makeup Neutral Har | $123.43 | far below comparable items | $61.73 | comparable item: Eye Shadow for Eyes 80s Headband And Wristbands Ey |
| Beauty | 192244241 Impress Mini Nails Clear Full Cover Nail Tips Ballerina Acrylic Tips L | $123.43 | far below comparable items | $30.86 | comparable item: on Nail Tips Coffin Nail Tips Half Cover Extra Lon |
| Beauty | 192603115 Hot Long Lasting Butter Lipstick Color Frisky for Girls Glitter Lip Co | $123.43 | far below comparable items | $102.86 | comparable item: Hot Long Lasting Butter Lipstick Color Frisky for  |
| Beauty | 192773883 Highlighter Pens Makeup Makeup Forever Lip Lip Gloss Charms Lip Stuff  | $123.43 | far below comparable items | $88.00 | comparable item: Highlighter Pens Makeup Makeup Forever Lip Lip Glo |
| Beauty | 194387666 Pretty Little Thing Makeup Lip Gloss Glitter Base Korean Lip Peel Lip  | $123.43 | far below comparable items | $68.57 | comparable item: Pretty Little Thing Makeup Lip Gloss Glitter Base  |
| Beauty | 195313722 100percentpure Products Revolutionary Beauty Stuff Beauty from Eye Lin | $123.43 | far below comparable items | $82.29 | comparable item: 100percentpure Products Revolutionary Beauty Stuff |
| Beauty | 195857907 Clear Tips Coffin for Acrylic Nails Nail Tips for Acrylic Nails Short  | $123.43 | far below comparable items | $68.57 | comparable item: Short Ballerina Nails Clear on Medium Coffin Nails |
| Beauty | 198294386 Nail Tech Nail Rhinestones Glitter Pack Gel X on Nail Sticky Tabs on N | $123.43 | far below comparable items | $82.29 | comparable item: Nail Tech Nail Rhinestones Glitter Pack Gel X on N |
| Beauty | 199621373 Terracotta Lipstick Lip Voltage Plumper Better Lip Stain Every Day Mak | $123.43 | far below comparable items | $28.57 | comparable item: Miss Ocean Aloe Lipstick Lip Gloss with Glitter Fr |
| Beauty | 27008642 Jo Malone Nectarine Blossom & Honey, 3.4oz Cologne Spray Without Box | $122.00 | far below comparable items | $77.80 | median per-unit price of comparable items |
| Beauty | 261401627 Manicure Acetone Resistant Table Nail Table Beauty Salon Nail Station  | $120.45 | far below comparable items | $7.84 | median price of the same kind of item |
| Beauty | 325755274 Manicure Acetone Resistant Table Nail Table Beauty Salon Nail Station  | $120.45 | far below comparable items | $7.84 | median price of the same kind of item |
| Beauty | 447593692 Manicure Acetone Resistant Table Nail Table Beauty Salon Nail Station  | $120.45 | far below comparable items | $7.84 | median price of the same kind of item |
| Beauty | 508607736 Manicure Acetone Resistant Table Nail Table Beauty Salon Nail Station  | $120.45 | far below comparable items | $7.84 | median price of the same kind of item |
| Beauty | 576055356 Manicure Acetone Resistant Table Nail Table Beauty Salon Nail Station  | $120.45 | far below comparable items | $7.84 | median price of the same kind of item |
| Beauty | 641649295 Manicure Acetone Resistant Table Nail Table Beauty Salon Nail Station  | $120.45 | far below comparable items | $7.84 | median price of the same kind of item |
| Beauty | 671210465 Manicure Acetone Resistant Table Nail Table Beauty Salon Nail Station  | $120.45 | far below comparable items | $7.84 | median price of the same kind of item |
| Beauty | 715440774 Manicure Acetone Resistant Table Nail Table Beauty Salon Nail Station  | $120.45 | far below comparable items | $7.84 | median price of the same kind of item |
| Beauty | 785113891 Manicure Acetone Resistant Table Nail Table Beauty Salon Nail Station  | $120.45 | far below comparable items | $7.84 | median price of the same kind of item |
| Beauty | 965394733 Manicure Acetone Resistant Table Nail Table Beauty Salon Nail Station  | $120.45 | far below comparable items | $7.84 | median price of the same kind of item |
| Beauty | 48600097 Clinique CALYX Exhilarating Fragrance Spray for Women 3.4 oz | $118.18 | far below comparable items | $77.80 | median per-unit price of comparable items |
| Beauty | 105686822 Beautify Store Vanity Hair Stencils Foundation Makeup Brush Flat Top f | $117.82 | far below comparable items | $80.00 | comparable item: Doll 10 Beauty Brushes Eye Makeup Brushes Hairbrus |
| Beauty | 141258690 Eye Pads for Dry Eyes Eyelid Tape Fine Lines And Eyelash Extension Eye | $117.82 | far below comparable items | $10.31 | median price of the same kind of item |
| Beauty | 153870472 Fingernail Emery Rainbow Nail File Nmkl38 Nail Drill Bits Tweezers for | $117.82 | far below comparable items | $7.90 | median price of the same kind of item |
| Beauty | 812837613 Gelish Soak-Off Mini Harmony Complete Starter Gel Nail Polish Kit with | $116.99 | far below comparable items | $4.40 | comparable item: Gelish Mini Fearless and Fun Kung Fu Flair 6 Pack  |
| Beauty | 110004089 Stretch Hair Bands 100 Scrunchies Hair Ponytail Elastic Hair Bow Ties  | $116.64 | far below comparable items | $6.98 | median price of the same kind of item |
| Beauty | 139709802 Pro Conceal Cover Concealer L Midnight Contouring Stick for Makeup Use | $116.64 | far below comparable items | $93.31 | comparable item: Pro Conceal Cover Concealer L Midnight Contouring  |
| Beauty | 146636078 Glow Wand Makeup Dark Eye Foundation Stick Full Coverage Pot Beard Eye | $116.64 | far below comparable items | $99.79 | comparable item: Glow Wand Makeup Dark Eye Foundation Stick Full Co |
| Beauty | 163008791 Tint Gothic Makeup Gemstones Makeup Highlighter Sustainable Makeup Con | $116.64 | far below comparable items | $64.80 | comparable item: Neon Makeup Eye Brightener Stick Highlighter Makeu |
| Beauty | 171733958 Its My Birthday Stickers Really Good Stuff Milk Blur Stick Mini Makeup | $116.64 | far below comparable items | $10.62 | median price of the same kind of item |
| Beauty | 190663238 IGIA Flexible Sponge Beauty Blender Foundation Essence Sponges For Liq | $113.10 | far below comparable items | $49.99 | comparable item: IGIA Flexible Sponge Beauty Blender Foundation Ess |
| Beauty | 908347144 IGIA Flexible Sponge Beauty Blender Foundation Essence Sponges For Liq | $113.10 | far below comparable items | $49.99 | comparable item: IGIA Flexible Sponge Beauty Blender Foundation Ess |
| Beauty | 803195656 Gelish Soak-Off Mini Harmony Complete Starter Gel Nail Polish Kit with | $112.99 | far below comparable items | $39.68 | comparable item: Gelish Soak-Off Mini Complete Basix Gel Nail Polis |
| Beauty | 454876881 6 Pack - Neutrogena Hydro Boost Hydrating Concealer, Fair 0.12 oz | $111.91 | far below comparable items | $79.62 | comparable item: Neutrogena Hydro Boost Hydrating Concealer Stick,  |
| Beauty | 120501365 Lip Moisturizer And Plumper 28 Makeup Lip Gloss for Girls 10-12 Real L | $111.10 | far below comparable items | $82.29 | comparable item: Lip Moisturizer And Plumper 28 Makeup Lip Gloss fo |
| Beauty | 1898130761 Q-tips® Cotton Swabs, 750/pack, 12/carton | $109.85 | far below comparable items | $34.79 | comparable item: Q-Tips Cotton Swabs, 625 Ct (6 Pack) |
| Beauty | 997416783 1.75" CROWN RING LIP GLOSS, Case of 288 | $108.60 | far below comparable items | $85.20 | comparable item: 1.75" CROWN RING LIP GLOSS, Case of 144 |
| Beauty | 882596674 Flexible Sponge Beauty Blender Foundation Essence Sponges For Liquid & | $107.95 | far below comparable items | $43.11 | comparable item: Flexible Sponge Beauty Blender Foundation Essence  |
| Beauty | 746197368 Anti-scald Ceramic Heating Ceramic Heating Hair Straightening Brush -  | $106.97 | far below comparable items | $10.65 | median price of the same kind of item |
| Beauty | 811682651 IGIA Anti-scald Ceramic Heating Ceramic Heating Hair Straightening Bru | $106.97 | far below comparable items | $10.65 | median price of the same kind of item |
| Beauty | 982175645 Tellsell Anti-scald Ceramic Heating Ceramic Heating Hair Straightening | $106.97 | far below comparable items | $70.99 | comparable item: Tellsell Anti-scald Ceramic Heating Ceramic Heatin |
| Beauty | 171069452 Facial Brush Manual Aging Eye Face Strips for Sculpting Bar Nose for h | $104.52 | far below comparable items | $10.31 | median price of the same kind of item |
| Beauty | 189250248 Scrunchies for Curly Hair Clear Ponytail Elastics Hair Ties Thick Hair | $104.52 | far below comparable items | $6.98 | median price of the same kind of item |
| Beauty | 195685153 Facial Cleansing Pads for Face Salon Neck Strips Please Her Roll on Sk | $104.52 | far below comparable items | $10.31 | median price of the same kind of item |
| Beauty | 108624633 Clear Lip Gloss Pack Flavo Clear Lip Gloss Package Lip Gloss Kits with | $103.68 | far below comparable items | $88.00 | comparable item: Lip Glosses for Kids at Age 7-8 Lipstick en Tinted |
| Beauty | 159236026 Skin So Soft Oil Makeup Packaging Lip Gloss Mini Lip Gloss Mixer Mini  | $103.68 | far below comparable items | $82.29 | comparable item: Lipstick Sealer Gloss Make up for Teens Lip Gloss  |
| Beauty | 166804233 Shea Lip Pencils Clear Gloss Coral Lip Gloss The Man Chocolate Lip Sta | $103.68 | far below comparable items | $55.44 | comparable item: Shea Lip Pencils Clear Gloss Coral Lip Gloss The M |
| Beauty | 180925710 Cuticle for Nail Painting Nail Medic Sizing Chart for Nails Nail Hand  | $103.68 | far below comparable items | $82.29 | comparable item: Nail Pencil for Tips Nail Things You Need Nail Fan |
| Beauty | 949171013 CHICIRIS Nail Art Cleaner,10pcs/set Nail UV Gel Polish Remover Clip So | $103.40 | far below comparable items | $17.16 | comparable item: DANCINGNAIL 5Pcs Toenail Soak Off Clip Caps Gel Na |
| Beauty | 151014163 Revlon Half-Jaw Cuticle Nippers 1 ea (Pack of 6) | $103.39 | far below comparable items | $12.74 | comparable item: Sally Hansen Half Jaw Cuticle Nippers |
| Beauty | 201560708 Gelish Kung Fu Flair & Sassy Intergalactic Glam Gel Nail Polish Set (2 | $102.99 | far below comparable items | $58.89 | comparable item: Gelish Mini Fearless and Fun Kung Fu Flair 9mL Soa |
| Beauty | 101412873 Trays 20-25mm for Packaging Lashes Pack 25 Mm False Eyebrows Light Man | $102.86 | far below comparable items | $61.73 | comparable item: Mannequin Head Silicone Eyelash Fan Silicone Pads  |
| Beauty | 105356423 Rhinestones Small for Nails Paper Bead Roller Nail Sticker Rose Nail S | $102.86 | far below comparable items | $61.71 | comparable item: Rhinestones Small for Nails Paper Bead Roller Nail |
| Beauty | 110745041 Long Clear on Nails Gel Nail Tip Cute on Nails Clear Coffin Nail Tips  | $102.86 | far below comparable items | $61.71 | comparable item: Extra Long Nails Tips Full Tip Nails Coffin Short  |
| Beauty | 113305832 Clear on Nails Short Coffin Medium Ballerina Nails Full Cover with Rhi | $102.86 | far below comparable items | $30.86 | comparable item: on Nail Tips Coffin Nail Tips Half Cover Extra Lon |
| Beauty | 114533376 Gee Chin Applicator head Pore Rag Rollers Zit Stick Makeup Brush Sunbo | $102.86 | far below comparable items | $7.86 | median price of the same kind of item |
| Beauty | 114679932 berry Eyes Max Valentines Mad Shadow Snowflake Makeup Find My Shadow M | $102.86 | far below comparable items | $8.99 | median price of the same kind of item |
| Beauty | 114791210 Short Full Cover Coffin Nails Clear on Coffin Nails Coffin Clear Tips  | $102.86 | far below comparable items | $61.71 | comparable item: Long Clear Acrylic Nails Tips Nail Forms for Acryl |
| Beauty | 116011670 Highlighter Pens Makeup Makeup Forever Lip Lip Gloss Charms Lip Stuff  | $102.86 | far below comparable items | $88.00 | comparable item: Highlighter Pens Makeup Makeup Forever Lip Lip Glo |
| Beauty | 116700987 I Am Busy Lip Stain Miss Ocean Aloe Lipstick Makeup Purse Water Contex | $102.86 | far below comparable items | $9.12 | median price of the same kind of item |
| Beauty | 118545787 Lip Gloss Filler compatible with Machine Clear Mint Lip Gloss Lip Glos | $102.86 | far below comparable items | $80.00 | comparable item: Lip Gloss Filler compatible with Machine Clear Min |
| Beauty | 120337597 Lip Stain Rare Beauty Lipstick Valentines Day Lip Gloss Lip Tint Long  | $102.86 | far below comparable items | $82.29 | comparable item: Neutral Lipstick Frank Color Changing Lip Gloss Mi |
| Beauty | 120817515 Lipstick Natural Color Earth Lipstick Color Design Lipstick 12 Days of | $102.86 | far below comparable items | $61.73 | comparable item: Lipstick Natural Color Earth Lipstick Color Design |
| Beauty | 123241109 Lip Gloss Kids for Girls 4 Style up Lip Gloss Lip Gloss Roll on Fruit  | $102.86 | far below comparable items | $61.73 | comparable item: Roll on Lip Gloss for Kids Things to Make Lip Glos |
| Beauty | 124759235 Lip Gloss Kids for Girls 4 Style up Lip Gloss Lip Gloss Roll on Fruit  | $102.86 | far below comparable items | $61.73 | comparable item: Roll on Lip Gloss for Kids Things to Make Lip Glos |
| Beauty | 125233639 Clear Nail Tips Long Coffin Roofing Tarp Nails Extra Long Nail Tips Cl | $102.86 | far below comparable items | $63.00 | comparable item: Long Nail Tips Acrylic Practice Hand for Nails wit |
| Beauty | 126404540 Lip Plumping Lipstick Lip Gloss for Kids Tinted Lip Gloss Lip Moisturi | $102.86 | far below comparable items | $77.76 | comparable item: Clear Lip Gloss Plumper Peel off Lip Stain Lip Glo |
| Beauty | 127702204 Small Eyelash Curler Individual Eye Lashes Pack Colorful Eyelashes 12d | $102.86 | far below comparable items | $68.57 | comparable item: Small Eyelash Curler Individual Eye Lashes Pack Co |
| Beauty | 127877990 Nail Dot Pen Manicure Sticks for Nails Acrylic Nail Decorating Small N | $102.86 | far below comparable items | $80.00 | comparable item: Nail Dot Pen Manicure Sticks for Nails Acrylic Nai |
| Beauty | 135903443 Fashion Lady Makeup Forever Lip Pencil Mega Concealer Pencil Makeup De | $102.86 | far below comparable items | $10.32 | median price of the same kind of item |
| Beauty | 138721835 Lip Tint Korean Gloss Super Shiny Lip Gloss Gloss Topper Lip Gloss Lip | $102.86 | far below comparable items | $82.29 | comparable item: Lip Tint Korean Gloss Super Shiny Lip Gloss Gloss  |
| Beauty | 140092778 Salon Lashes 614 20 Mm Lashes 3 Second Lashes Empty 3d Eyelashes 20mm  | $102.86 | far below comparable items | $80.00 | comparable item: Salon Lashes 614 20 Mm Lashes 3 Second Lashes Empt |
| Beauty | 146972237 Highlighter Pens Makeup Makeup Forever Lip Lip Gloss Charms Lip Stuff  | $102.86 | far below comparable items | $88.00 | comparable item: Highlighter Pens Makeup Makeup Forever Lip Lip Glo |
| Beauty | 150847027 Nail Dot Pen Manicure Sticks for Nails Acrylic Nail Decorating Small N | $102.86 | far below comparable items | $80.00 | comparable item: Nail Dot Pen Manicure Sticks for Nails Acrylic Nai |
| Beauty | 154037144 Rhinestones Nails Decals Stickers Nail Tech Napkins Nail Presser All H | $102.86 | far below comparable items | $61.73 | comparable item: Get Rhinestones Acrylic Bead Practice Sheet for Na |
| Beauty | 156280582 It Cute Lip Gloss for Girls Womens Beauty Products under 5 Clear Lipst | $102.86 | far below comparable items | $82.29 | comparable item: 28 Makeup Lip Gloss for Kids under 8 Lip Gloss Cle |
| Beauty | 160035816 Gel Brush Nail Stuff for Acrylic Nails Nail Brush Holder for Nail Tech | $102.86 | far below comparable items | $82.29 | comparable item: Gel Brush Nail Stuff for Acrylic Nails Nail Brush  |
| Beauty | 162094967 Nail Dot Pen Manicure Sticks for Nails Acrylic Nail Decorating Small N | $102.86 | far below comparable items | $80.00 | comparable item: Nail Dot Pen Manicure Sticks for Nails Acrylic Nai |
| Beauty | 165958671 Lip Gloss Peel And Reveal Lip Color Lip Gloss with Brush Hot Lip Gloss | $102.86 | far below comparable items | $82.29 | comparable item: Lip Gloss Peel And Reveal Lip Color Lip Gloss with |
| Beauty | 175470096 Lipstick Natural Color Earth Lipstick Color Design Lipstick 12 Days of | $102.86 | far below comparable items | $61.73 | comparable item: Lipstick Natural Color Earth Lipstick Color Design |
| Beauty | 177816568 Nail Dot Pen Manicure Sticks for Nails Acrylic Nail Decorating Small N | $102.86 | far below comparable items | $80.00 | comparable item: Nail Dot Pen Manicure Sticks for Nails Acrylic Nai |
| Beauty | 177845731 Western Nail Stickers Nail Decal Nail Factory Products Eye Rhinestones | $102.86 | far below comparable items | $7.84 | median price of the same kind of item |
| Beauty | 180723885 Violin Lipstick Peel off Lipstick Static Lipstick Day And Night Lip Pl | $102.86 | far below comparable items | $82.29 | comparable item: Violin Lipstick Peel off Lipstick Static Lipstick  |
| Beauty | 181195364 Lip Gloss Filler compatible with Machine Clear Mint Lip Gloss Lip Glos | $102.86 | far below comparable items | $80.00 | comparable item: Lip Gloss Filler compatible with Machine Clear Min |
| Beauty | 185086418 Acrylic Nails for Kids Age 9 French Tip Wire Nails Clear Nail Charms f | $102.86 | far below comparable items | $61.73 | comparable item: Hard Gel Nail Tips Coffin Nails Short Length Long  |
| Beauty | 187727837 Lip up Plumper Maximum Lip Plumper Glitter Lip Glaze Water Proof Makeu | $102.86 | far below comparable items | $88.00 | comparable item: Lip up Plumper Maximum Lip Plumper Glitter Lip Gla |
| Beauty | 193799653 Rhinestone on Nails Nail Sponge for French Tip Nail Kits That Come wit | $102.86 | far below comparable items | $7.86 | median price of the same kind of item |
| Beauty | 196695273 Nail Tech Nail Rhinestones Glitter Pack Gel X on Nail Sticky Tabs on N | $102.86 | far below comparable items | $82.29 | comparable item: Nail Tech Nail Rhinestones Glitter Pack Gel X on N |
| Beauty | 197645133 Lashes False Eyelashes Natural 30 Lashes for 20 False Eyelashes Natura | $102.86 | far below comparable items | $61.71 | comparable item: Long Lashes Individual 3d Eyelash 20 Eyelash Trays |
| Beauty | 199860313 Organic Lipstick Water Lip Stain Lawless Lipstick Lipstick That Stays  | $102.86 | far below comparable items | $68.57 | comparable item: Organic Lipstick Water Lip Stain Lawless Lipstick  |
| Beauty | 282159958 LIMITED TIME ONLY 10 Pieces Total Nail Care Manicure/Pedicure Set with | $99.99 | far below comparable items | $11.99 | comparable item: NEW 10 Pieces Total Nail Care Manicure/Pedicure Se |
| Beauty | 566680531 Gelish Complete Starter LED Gel Nail Polish Kit & Fearless and Fun Kun | $99.99 | far below comparable items | $26.43 | comparable item: Gelish Mini Fearless and Fun Kung Fu Flair 6 Pack  |
| Beauty | 448775000 Professional Portable Manicure Pedicure E-file Kit with Acrylic Fake N | $99.00 | far below comparable items | $9.48 | median price of the same kind of item |
| Beauty | 760313105 5.5" MAKE UP LIP GLOSS SET, Case of 24 | $96.90 | far below comparable items | $61.94 | comparable item: Make Up Beauty Set In Box 3 Assorted, Case of 24 |
| Beauty | 197551885 SPA Headband | $96.00 | far below comparable items | $4.21 | comparable item: SPA HEADBAND |
| Beauty | 879416086 So Volume Mascara - 1 Deep Black by Sisley for Women - 0.27 oz Mascara | $95.92 | far below comparable items | $34.78 | comparable item: So Curl Curling Fortifying Mascara - # 01 Deep Bla |
| Beauty | 291548170 Flexible Sponge Beauty Blender Foundation Essence Sponges For Liquid & | $95.00 | far below comparable items | $49.99 | comparable item: Flexible Sponge Beauty Blender Foundation Essence  |
| Beauty | 118378185 Toddler Lip Gloss Stick Natural Lip Liner Lip Tints Lip Bar Lipstick R | $93.31 | far below comparable items | $9.12 | median price of the same kind of item |
| Beauty | 152024145 Baby Elastic Hair Ties Smart Sleeper Toddler Scrunchies in Bulk Girl S | $93.31 | far below comparable items | $34.99 | comparable item: Clear Hair Rubber Bands Clear Small Hair Elastics  |
| Beauty | 159768324 Korean Face Care Antioxidant Facial for Glowing Face Lip Lip Plumper S | $93.31 | far below comparable items | $9.05 | median price of the same kind of item |
| Beauty | 161741101 Swirly Hair Ties Headbands for Short Hair Rubber Bands Hair Ties No Da | $93.31 | far below comparable items | $7.46 | median price of the same kind of item |
| Beauty | 175410123 Baby Elastic Hair Ties Smart Sleeper Toddler Scrunchies in Bulk Girl S | $93.31 | far below comparable items | $34.99 | comparable item: Clear Hair Rubber Bands Clear Small Hair Elastics  |
| Beauty | 622008122 Chapstick Mixed 24pc | $93.12 | far below comparable items | $4.41 | median price of the same kind of item |
| Beauty | 322522301 Dual Action Spray Air Brush And Compressor Set For Temporary Tattoo Na | $91.32 | far below comparable items | $17.36 | comparable item: Dual Action Gravity Feed Airbrush Spray Art Paint  |
| Beauty | 9605635 Axis Manicure Set/Foil Travel Kit | $90.00 | far below comparable items | $54.77 | comparable item: Axis Rotary Manicure Travel Kit |
| Beauty | 206523238 Chanel Les 4 Ombres Multi-Effect Quadra Eyeshadow - # 274 Codes Elegan | $89.95 | far below comparable items | $71.40 | comparable item: Chanel Les 4 Ombres Multi-Effect Quadra Eyeshadow  |
| Beauty | 130644139 Elastic Ponytail Holders for Women's Hair Rip 60 Bands Rainbow Spiral  | $89.42 | far below comparable items | $31.35 | comparable item: Hair Tie for Women's Hair Non Fabric Ponytail Hold |
| Beauty | 185333135 Stretch Hair Bands 100 Scrunchies Hair Ponytail Elastic Hair Bow Ties  | $89.42 | far below comparable items | $6.98 | median price of the same kind of item |
| Beauty | 187513601 Small Clips for Hair Sectioning Hair for Buns Decorative Tortoise Hair | $89.42 | far below comparable items | $89.42 | comparable item: Small Pearl Hair Clips Kids Hair Clips Boys Clips  |
| Beauty | 535871867 Jade Roller & Gua Sha, Face Roller, Facial Beauty Roller Skin Care Too | $89.00 | far below comparable items | $7.26 | median price of the same kind of item |
| Beauty | 693587529 Big Hair Claw Clips 4 Inch Nonslip Large Claw Clip for Women Thin Hair | $89.00 | far below comparable items | $10.44 | comparable item: Big Hair Claw Clips 4 Inch Nonslip Large Claw Clip |
| Beauty | 164127444 20 Eyelashes Pack Small Eyelash Curler Wink Lashes 99 Eye 8d Mapping S | $88.36 | far below comparable items | $8.32 | median price of the same kind of item |
| Beauty | 101744424 Salon Lashes 614 20 Mm Lashes 3 Second Lashes Empty 3d Eyelashes 20mm  | $88.00 | far below comparable items | $80.00 | comparable item: Salon Lashes 614 20 Mm Lashes 3 Second Lashes Empt |
| Beauty | 104465621 Natural Nail Tips Medium Short Nail Tips Coffin Shape Half Cover Short | $88.00 | far below comparable items | $61.71 | comparable item: Long Clear Acrylic Nails Tips Nail Forms for Acryl |
| Beauty | 110106417 3d Eyelashes Short False False Eyelashes with Applicator Lashes 20mm E | $88.00 | far below comparable items | $61.73 | comparable item: Eyelashes Extension Lashes Pack Lashes Lashes with |
| Beauty | 111279476 Clear Lip Gloss in A Tube Cute Lipsticks Long Wear Lip Gloss Beauty Co | $88.00 | far below comparable items | $82.29 | comparable item: Clear Lip Gloss in A Tube Cute Lipsticks Long Wear |
| Beauty | 113760242 Diva Nails on Gel Stickers Nail Stickers for on Nails Nail Stickers fo | $88.00 | far below comparable items | $7.84 | median price of the same kind of item |
| Beauty | 120602174 Clear Acrylic Nail Tips Coffin Ballerina Clear on Nails Coffin Extra L | $88.00 | far below comparable items | $30.86 | comparable item: on Nail Tips Coffin Nail Tips Half Cover Extra Lon |
| Beauty | 121456585 Stuff to Do Nails Nail Buffer And File Ceramic Nail File Toenail Fille | $88.00 | far below comparable items | $61.73 | comparable item: Nail Filers for Acrylic Nails Emery for Toenails N |
| Beauty | 122832379 Color Lashes Reusable Self Lashes Individual Lashes C Curl Lashes Stri | $88.00 | far below comparable items | $61.71 | comparable item: Individual Clusters Full Lashes Car Headlight Stic |
| Beauty | 126328979 Nail Design Gel Color Cool Nails for Teenagers Nail Brush for Acrylic  | $88.00 | far below comparable items | $61.71 | comparable item: Nail Design Gel Color Cool Nails for Teenagers Nai |
| Beauty | 126510618 Natural Nail Tips Medium Short Nail Tips Coffin Shape Half Cover Short | $88.00 | far below comparable items | $61.71 | comparable item: Long Clear Acrylic Nails Tips Nail Forms for Acryl |
| Beauty | 127760133 Peel And Stick Nails Nail Sponge for French Tip Nail Containers for Na | $88.00 | far below comparable items | $7.86 | median price of the same kind of item |
| Beauty | 128652976 Nail Holder for Acrylic Nails Nail Hand Practice under 5 Static Nails  | $88.00 | far below comparable items | $7.84 | median price of the same kind of item |
| Beauty | 129992470 Peel And Stick Nails Nail Sponge for French Tip Nail Containers for Na | $88.00 | far below comparable items | $7.86 | median price of the same kind of item |
| Beauty | 135076069 Hard Gel Nail Tips Coffin Nails Short Length Long Acrylic Nails Nail f | $88.00 | far below comparable items | $61.73 | comparable item: Hard Gel Nail Tips Coffin Nails Short Length Long  |
| Beauty | 136173771 Nail Decals Designer Nail Sticker Polish Glitter Kids Fingernail Polis | $88.00 | far below comparable items | $7.84 | median price of the same kind of item |
| Beauty | 137240968 Extra Long Clear Acrylic Nail Tips Nail Tech Stuff Full Cover Nail Tip | $88.00 | far below comparable items | $61.73 | comparable item: Nails on Long Nail Tips Full Nail Tips Clear Coffi |
| Beauty | 139409518 Max Clear Lip Gloss Om Beauty Lipstick Lip Plumper Lipstick Pigment Lo | $88.00 | far below comparable items | $61.71 | comparable item: Max Clear Lip Gloss Om Beauty Lipstick Lip Plumper |
| Beauty | 141439878 Coffin Clear Nail Tips Long Heart on Nails Cre8tion Nail Tips 600 Shor | $88.00 | far below comparable items | $61.71 | comparable item: on Nails Clear Short Oval Acrylic Nails Tips Coffi |
| Beauty | 142319811 Hard Gel Nail Tips Coffin Nails Short Length Long Acrylic Nails Nail f | $88.00 | far below comparable items | $61.73 | comparable item: Hard Gel Nail Tips Coffin Nails Short Length Long  |
| Beauty | 144664267 Nail Polish Remover Clips Bits for Nail Cutters Tweezers Eyelash Exten | $88.00 | far below comparable items | $61.71 | comparable item: Nail Polish Remover Clips Bits for Nail Cutters Tw |
| Beauty | 145392408 Nail Tips for Gel Polish Hard Gel Nail Forms French Nail Tips Size 3 I | $88.00 | far below comparable items | $61.73 | comparable item: Hard Gel Nail Tips Coffin Nails Short Length Long  |
| Beauty | 146828473 Gel X Short Clear Full Cover Nails Clear Coffin Nail Tips Half Well Fa | $88.00 | far below comparable items | $61.71 | comparable item: Extra Long Nails Tips Full Tip Nails Coffin Short  |
| Beauty | 149868525 And Oil Fingernail Files Coarse Grit Glass Toenail File on Manicure Ba | $88.00 | far below comparable items | $7.84 | median price of the same kind of item |
| Beauty | 151153672 Nails Tips Nail Tips round Nail on Coffin Nail Tips Clear Nail Tips Fu | $88.00 | far below comparable items | $7.84 | median price of the same kind of item |
| Beauty | 153084497 Extra Long Full Coverage Nails Practice Hand Tips Different Sizes Toen | $88.00 | far below comparable items | $30.86 | comparable item: on Nail Tips Coffin Nail Tips Half Cover Extra Lon |
| Beauty | 158718311 Nail Buffer Sanding Acrylic Nail Filer under 10 Nail for Nail Tech Org | $88.00 | far below comparable items | $7.86 | median price of the same kind of item |
| Beauty | 159277496 Acrylic Nail Tips Coffin Half Long Tips Nail Hands to Practice Coffin  | $88.00 | far below comparable items | $57.27 | comparable item: Extra Long Nails Coffin Flake Nails for Teens Long |
| Beauty | 168543035 Diva Nails on Gel Stickers Nail Stickers for on Nails Nail Stickers fo | $88.00 | far below comparable items | $7.84 | median price of the same kind of item |
| Beauty | 170131048 Nail Stuff for Acrylic Nails Comes with Everything Nail Paper Forms Co | $88.00 | far below comparable items | $68.57 | comparable item: Short Ballerina Nails Clear on Medium Coffin Nails |
| Beauty | 172091161 Natural Looking Eyelashes Pack 4d Lashes 27mm Stick on Eyelashes Eyela | $88.00 | far below comparable items | $61.71 | comparable item: Long Lashes Individual 3d Eyelash 20 Eyelash Trays |
| Beauty | 173282768 Coffin False Nails Clear Full Nail Tips Short Coffin Clear Forms Tips  | $88.00 | far below comparable items | $61.71 | comparable item: Long Clear Acrylic Nails Tips Nail Forms for Acryl |
| Beauty | 175569523 Nail Design Gel Color Cool Nails for Teenagers Nail Brush for Acrylic  | $88.00 | far below comparable items | $61.71 | comparable item: Nail Design Gel Color Cool Nails for Teenagers Nai |
| Beauty | 176074771 Clear Coffin Nails on Nail Tips Acrylic Coffin Shape Cute Nails Medium | $88.00 | far below comparable items | $61.71 | comparable item: Coffin Nail Clear Tips Long Acrylic Nails Coffin o |
| Beauty | 176755048 Extra Long Nails Tips Full Tip Nails Coffin Short Nails Short Long on  | $88.00 | far below comparable items | $61.71 | comparable item: Extra Long Nails Tips Full Tip Nails Coffin Short  |
| Beauty | 185263609 Cat Eye Lashes Natural Look Small Lashes Thin Lashes Color Extensions  | $88.00 | far below comparable items | $68.57 | comparable item: Small Eyelash Curler Individual Eye Lashes Pack Co |
| Beauty | 188568130 Nail Quotes O2 Nails Acrylic Nail Products French Manicure Nail Sticke | $88.00 | far below comparable items | $61.73 | comparable item: Nail Sticker Letters Stickers for Nails Rhinestone |
| Beauty | 192183591 90s Makeup Products Lip Pumper Plumper Lip Pencils Long Lasting Geller | $88.00 | far below comparable items | $51.84 | comparable item: 90s Makeup Products Lip Pumper Plumper Lip Pencils |
| Beauty | 199910134 Hard Gel Nail Tips Coffin Nails Short Length Long Acrylic Nails Nail f | $88.00 | far below comparable items | $61.73 | comparable item: Hard Gel Nail Tips Coffin Nails Short Length Long  |
| Beauty | 46458401 8pc Nail Polish | $87.51 | far below comparable items | $3.86 | comparable item: Hello Kitty Nail Polish Set, 8 pc |
| Beauty | 496572171 3D Reusable Ultra Thin Magnetic False Eyelashes - 5 Pair | $86.25 | far below comparable items | $52.16 | comparable item: 3D Reusable Ultra Thin Magnetic False Eyelashes -  |
| Beauty | 910464660 3D Reusable Ultra Thin Magnetic False Eyelashes - 5 Pair | $86.25 | far below comparable items | $22.61 | comparable item: 3D Reusable Ultra Thin Magnetic False Eyelashes -  |
| Beauty | 847656092 Dual Action Spray Air Brush And Compressor Set For Temporary Tattoo Na | $85.25 | far below comparable items | $7.84 | median price of the same kind of item |
| Beauty | 138268557 Curly Ponytail Holder 70 Scrunchies Small Hair Elastics 2mm Large Pony | $83.97 | far below comparable items | $55.44 | comparable item: Curly Ponytail Holder 70 Scrunchies Small Hair Ela |
| Beauty | 446059184 Strong Hair Ties Rubber Scrunchies for Girls Makeup Hair Band Hair Ela | $83.97 | far below comparable items | $6.98 | median price of the same kind of item |
| Beauty | 527454561 Coffin Nails Tips Coffin on Nails Medium Length Clear Gel X Nail Gel X | $83.97 | far below comparable items | $61.71 | comparable item: Long Clear Acrylic Nails Tips Nail Forms for Acryl |
| Beauty | 137397598 Headband Metal Little Girls Hair Barrettes And Clips Hair Barrette Cli | $83.61 | far below comparable items | $89.42 | comparable item: Small Pearl Hair Clips Kids Hair Clips Boys Clips  |
| Beauty | 148555340 Rubber Bands Thick Heavy Duty Hair Band Remover Elastic Small Hair Ban | $83.61 | far below comparable items | $27.72 | comparable item: 90s Anime Hair Band Rubber Bands Thick Heavy Duty  |
| Beauty | 151084412 Curly Ponytail Holder 70 Scrunchies Small Hair Elastics 2mm Large Pony | $83.61 | far below comparable items | $55.44 | comparable item: Curly Ponytail Holder 70 Scrunchies Small Hair Ela |
| Beauty | 159030861 Headbands for Women 5 Spiral Scrunchies Strong Hold Thin Hair Ties for | $83.61 | far below comparable items | $31.35 | comparable item: Fabric Scrunchies Scrunchies Ribbons for Girls Tod |
| Beauty | 169813537 Sponges for Makeup Makeup Pads Exfoliating Make up Sponge Wand but Puf | $83.61 | far below comparable items | $7.86 | median price of the same kind of item |
| Beauty | 190694857 Headbands for Women 5 Spiral Scrunchies Strong Hold Thin Hair Ties for | $83.61 | far below comparable items | $31.35 | comparable item: Fabric Scrunchies Scrunchies Ribbons for Girls Tod |
| Beauty | 101860214 Baby Yogurt Melts Baby First Foods Stage 1 Baby Stage One Baby Food Ba | $82.29 | far below comparable items | $4.96 | median price of the same kind of item |
| Beauty | 104074980 Letter Nail Stickers Cowboys Sticker with Name Color Street Nails Stri | $82.29 | far below comparable items | $69.99 | comparable item: Nail Water Transfer Decals Animal Print Tough Nail |
| Beauty | 104750195 Toddler Hair Brush One Items A Lot of Makeup Small Makeup Brush Double | $82.29 | far below comparable items | $7.86 | median price of the same kind of item |
| Beauty | 113014988 Sponges Pack Makeup Makeup Pads Disposable Sponges for Face Disposable | $82.29 | far below comparable items | $7.86 | median price of the same kind of item |
| Beauty | 114458461 Clear Full Cover Nail Tips Extra Long Nail Acrylic Tips Coffin Oval Sh | $82.29 | far below comparable items | $61.71 | comparable item: Extra Long Nails Tips Full Tip Nails Coffin Short  |
| Beauty | 118048614 Extra Long Nails Tips Full Tip Nails Coffin Short Nails Short Long on  | $82.29 | far below comparable items | $61.71 | comparable item: Extra Long Nails Tips Full Tip Nails Coffin Short  |
| Beauty | 119355034 on Nail Display Book Nail on Coffin Shape Long Nail Tips Super Long Ac | $82.29 | far below comparable items | $61.73 | comparable item: Coffin Shaped Nail Tips Half Cover Short Tips on N |
| Beauty | 119619375 French Tip Nail Stickers Nail for on Nails on Toe Nails Clear on Nails | $82.29 | far below comparable items | $61.73 | comparable item: Charms for Nails Clear Short False Nails Gemstones |
| Beauty | 121598824 Designer Sticker for Nails Design Nail Holiday Stickers Gel Strips Nai | $82.29 | far below comparable items | $61.73 | comparable item: French Nail Stickers Toes Wrap Nails Girls Stick o |
| Beauty | 121872608 Clear Practice Hand Nail Tips Brass Nail Covers Practice Nail Tips on  | $82.29 | far below comparable items | $28.57 | comparable item: False Nail Tips Short Coffin Acrylic Practice Hand |
| Beauty | 122985638 Acrylic Nails Gel Nails Kits with Everything Nail Polishes Not Polish  | $82.29 | far below comparable items | $7.84 | median price of the same kind of item |
| Beauty | 124289923 X Long Coffin Nail Tips Coffin Tips on Clear French Nail Tips Acrylic  | $82.29 | far below comparable items | $30.87 | comparable item: Clear False Nails Extra Long Nail Hand Rest on Nai |
| Beauty | 124612474 Nail Form Hard Gel Nail Forms Clear Nail Tips for Practice Hand Long C | $82.29 | far below comparable items | $28.57 | comparable item: False Nail Tips Short Coffin Acrylic Practice Hand |
| Beauty | 128856276 Wedding Ring under Eye Concealer Brush Advent Calendar Beauty Makeup C | $82.29 | far below comparable items | $61.73 | comparable item: Make up Brushes Face Full Size Makeup Lots Denim B |
| Beauty | 129952210 Extended Nail Tips Coffin Nail Coffin Tips Short Straight Nail Tips Lo | $82.29 | far below comparable items | $7.84 | median price of the same kind of item |
| Beauty | 134450348 Graver Tips Nail for Acrylic Nails Long Clear Nail Tips for Acrylic Na | $82.29 | far below comparable items | $30.86 | comparable item: on Nail Tips Coffin Nail Tips Half Cover Extra Lon |
| Beauty | 139128827 Fall Nail Glitter Bling Charms Nail Your Numbers Short Nails on Rhines | $82.29 | far below comparable items | $61.73 | comparable item: Fall Nail Glitter Bling Charms Nail Your Numbers S |
| Beauty | 145351654 Peel And Stick Nails Nail Sponge for French Tip Nail Containers for Na | $82.29 | far below comparable items | $7.86 | median price of the same kind of item |
| Beauty | 146480399 Realistic Silicone Hand for Acrylic Nails on Nails Clear Coffin Long U | $82.29 | far below comparable items | $61.73 | comparable item: Nails for on Nails Clear Acrylic Nails Painted Sho |
| Beauty | 147523023 Acrylic Nail Tips Long False Nails with Designs Coffin Short Acrylic C | $82.29 | far below comparable items | $68.57 | comparable item: Short Ballerina Nails Clear on Medium Coffin Nails |
| Beauty | 148157616 Curved Nail Tips Ballerina Acrylic Nails on Kids Acrylic on Nails Long | $82.29 | far below comparable items | $61.73 | comparable item: Hard Gel Nail Tips Coffin Nails Short Length Long  |
| Beauty | 156310801 Nails Tips Long Full Cover Nails Long French Form Long Tips Gel Nail E | $82.29 | far below comparable items | $68.57 | comparable item: Short Ballerina Nails Clear on Medium Coffin Nails |
| Beauty | 161813227 Coffin Clear Nail Tips Long Heart on Nails Cre8tion Nail Tips 600 Shor | $82.29 | far below comparable items | $61.71 | comparable item: on Nails Clear Short Oval Acrylic Nails Tips Coffi |
| Beauty | 162468036 on Long Acrylic Nails Very Nail Stuff Clear Acrylic Nails Oval on Nail | $82.29 | far below comparable items | $7.84 | median price of the same kind of item |
| Beauty | 162807330 Fame Nails Short in Nails Acrylic Nails File80/80 Full Cover Nails Cof | $82.29 | far below comparable items | $61.71 | comparable item: Extra Long Nails Tips Full Tip Nails Coffin Short  |
| Beauty | 165604738 Nails Medium Length Tips Acrylic Polished Nails on Nails Long Coffin w | $82.29 | far below comparable items | $61.73 | comparable item: Nails on Long Nail Tips Full Nail Tips Clear Coffi |
| Beauty | 165655926 Gel Nail Brush Set Nail Things Brush for Nails Nail Base Coat Dip Top  | $82.29 | far below comparable items | $7.84 | median price of the same kind of item |
| Beauty | 165964583 on Long Acrylic Nails Very Nail Stuff Clear Acrylic Nails Oval on Nail | $82.29 | far below comparable items | $7.84 | median price of the same kind of item |
| Beauty | 172487504 Designer Sticker for Nails Design Nail Holiday Stickers Gel Strips Nai | $82.29 | far below comparable items | $61.73 | comparable item: French Nail Stickers Toes Wrap Nails Girls Stick o |
| Beauty | 174568658 Nail Buffer Bits E Filer for Nails Rechargeable Nail File 100 Grit Nai | $82.29 | far below comparable items | $7.84 | median price of the same kind of item |
| Beauty | 176328158 Long Clear Acrylic Nails Tips Nail Forms for Acrylic Nails Full Nails  | $82.29 | far below comparable items | $61.71 | comparable item: Long Clear Acrylic Nails Tips Nail Forms for Acryl |
| Beauty | 179096979 on Nail Tips Coffin Nail Tips Half Cover Extra Long Nail Forms Long fo | $82.29 | far below comparable items | $30.86 | comparable item: on Nail Tips Coffin Nail Tips Half Cover Extra Lon |
| Beauty | 182969804 on Toe Nails Coffin Long Ballerina Coffin Nails Stick on Acrylic Nails | $82.29 | far below comparable items | $61.73 | comparable item: Coffin Shaped Nail Tips Half Cover Short Tips on N |
| Beauty | 186756532 Hypnotized Asian Crush 28 Lip Gloss 5 Items And under Lip Care for Dry | $82.29 | far below comparable items | $5.19 | median price of the same kind of item |
| Beauty | 188640946 Kids Fingernail Polish Kid Nail Gel Polish Peel off Nail Lacquer Nail  | $82.29 | far below comparable items | $58.91 | comparable item: Kids Fingernail Polish Kid Nail Gel Polish Peel of |
| Beauty | 199239543 False Nail Half Nail Tips Clear Clear Tips for Acrylic Nails Ballerina | $82.29 | far below comparable items | $61.71 | comparable item: Extra Long Nails Tips Full Tip Nails Coffin Short  |
| Beauty | 648588402 Nail Pencil Wipes Tweezers with Light Acrylic Nail Stickers Glitter Ma | $82.29 | far below comparable items | $61.73 | comparable item: Nail Pencil Wipes Tweezers with Light Acrylic Nail |
| Beauty | 843643739 Portable E Nail File Home Nail Salon Kits 80/80 Grit Nail Files Curved | $82.29 | far below comparable items | $7.84 | median price of the same kind of item |
| Beauty | 100616845 Nail Tips Coffin Shape Half Cover on Nails Handmade Clear Nail Sticks  | $80.00 | far below comparable items | $61.71 | comparable item: Long Clear Acrylic Nails Tips Nail Forms for Acryl |
| Beauty | 106588616 Practice Finger Nails Tips Full Nail Covers Nails Tips Coffin Ballerin | $80.00 | far below comparable items | $63.00 | comparable item: Long Nail Tips Acrylic Practice Hand for Nails wit |
| Beauty | 112904271 French Tip Nail Stickers Nail for on Nails on Toe Nails Clear on Nails | $80.00 | far below comparable items | $61.73 | comparable item: Charms for Nails Clear Short False Nails Gemstones |
| Beauty | 119163856 Full Well Nail Tips Natural 500 Nail Tips for Acrylic Nails Nail Pract | $80.00 | far below comparable items | $61.73 | comparable item: Stick on Nails Coffin Shape Nail Clear Tips Coffin |
| Beauty | 119431469 Nail Brush Set for Application #8 Nail Tip Set Powe Nail Sanding Bands | $80.00 | far below comparable items | $7.84 | median price of the same kind of item |
| Beauty | 122511519 Natural Nail Tips Medium Short Nail Tips Coffin Shape Half Cover Short | $80.00 | far below comparable items | $61.71 | comparable item: Long Clear Acrylic Nails Tips Nail Forms for Acryl |
| Beauty | 128089184 on Nail Tips Coffin Nail Tips Half Cover Extra Long Nail Forms Long fo | $80.00 | far below comparable items | $30.86 | comparable item: on Nail Tips Coffin Nail Tips Half Cover Extra Lon |
| Beauty | 128814193 Impress Mini Nails Impress Color on Nails Nails for Acrylic Tips Clear | $80.00 | far below comparable items | $7.84 | median price of the same kind of item |
| Beauty | 147740573 Diva Nails on Gel Stickers Nail Stickers for on Nails Nail Stickers fo | $80.00 | far below comparable items | $7.84 | median price of the same kind of item |
| Beauty | 149389801 on Nails Acrylic Look Acrylic Nail Tips Long Coffin Nail Tips Coffin S | $80.00 | far below comparable items | $61.71 | comparable item: Long Clear Acrylic Nails Tips Nail Forms for Acryl |
| Beauty | 151327455 Clear Full Cover Nail Tips Extra Long Nail Acrylic Tips Coffin Oval Sh | $80.00 | far below comparable items | $61.71 | comparable item: Extra Long Nails Tips Full Tip Nails Coffin Short  |
| Beauty | 158684656 Extra Long Nails Coffin Flake Nails for Teens Long Coffin Nail Tips Cl | $80.00 | far below comparable items | $57.27 | comparable item: Extra Long Nails Coffin Flake Nails for Teens Long |
| Beauty | 161837247 Medium on Nails Nail Wraps for Kids Solid Color Christmas Glitter for  | $80.00 | far below comparable items | $7.84 | median price of the same kind of item |
| Beauty | 162068862 Heart Rhinestones for Nails Nail Stuff French Tip Sponge Nails Rhinest | $80.00 | far below comparable items | $7.84 | median price of the same kind of item |
| Beauty | 165789070 French Tip Nail Stickers Nail for on Nails on Toe Nails Clear on Nails | $80.00 | far below comparable items | $61.73 | comparable item: Charms for Nails Clear Short False Nails Gemstones |
| Beauty | 165957488 Nail Sequins Nail Glitters Nail Stickers Bling Gel for Nails Nail Gens | $80.00 | far below comparable items | $7.84 | median price of the same kind of item |
| Beauty | 170722825 Foot Rasp Nail Acrylics Coffin Gel X System False Nails Short Length S | $80.00 | far below comparable items | $61.73 | comparable item: Hard Gel Nail Tips Coffin Nails Short Length Long  |
| Beauty | 171125946 French Tip Nail Stickers Nail for on Nails on Toe Nails Clear on Nails | $80.00 | far below comparable items | $61.73 | comparable item: Charms for Nails Clear Short False Nails Gemstones |
| Beauty | 176002074 Face Nail Clear Gel Nail Tips Ballerina False Fingernails Practice Han | $80.00 | far below comparable items | $61.71 | comparable item: Fingernails Coffin Long Nails Clear Short Acrylic  |
| Beauty | 178091938 Coffin Acrylic Nail Tips Clear Full Coverage Nail Tips Long Ballerina  | $80.00 | far below comparable items | $61.73 | comparable item: Nails for on Nails Clear Acrylic Nails Painted Sho |
| Beauty | 225512384 Medium Coffin on Nails on Nails Coffin Long Design Nail Tips for Acryl | $80.00 | far below comparable items | $7.84 | median price of the same kind of item |
| Beauty | 715948602 Nail Medic Groomers Choice Smocks Cute Dampen Dish Emergency Eyebrows  | $80.00 | far below comparable items | $7.84 | median price of the same kind of item |
| Beauty | 155068075 Soft Stretch Elastic Braid Scrunchies for Thick Hair Good Design Works | $77.76 | far below comparable items | $6.98 | median price of the same kind of item |
| Beauty | 123574058 Cerave Oil Control Value Size Foaming Facial Cleanser, 16 fl oz | $63.79 | far below comparable items | $15.97 | comparable item: CeraVe Foaming Facial Cleanser Gel, Oil Control Fa |
| Beauty | 409143598 Dual Heads Cotton Swabs Applicator 500x24pcs For Home Hospital | $61.34 | far below comparable items | $4.81 | median price of the same kind of item |
| Beauty | 1071192948 Q-tips® Cotton Swabs, Antibactrial, 300/pack, 12/carton | $58.04 | far below comparable items | $34.79 | comparable item: Q-Tips Cotton Swabs, 625 Ct (6 Pack) |
| Beauty | 14691838 Cotton Rounds, 80ct, 24pk per box | $57.99 | far below comparable items | $62.02 | comparable item: Swisspers Supreme Cotton Rounds, 80ct (Pack of 2) |
| Beauty | 293359645 COTTON BALLS 100 CT JUMBO , Case Pack of 24 | $55.49 | far below comparable items | $22.80 | comparable item: Equate Jumbo Cotton Balls, 400 Count |
| Beauty | 6016592844 Alvantor Shampoo Bar Soap for Gray Coverage in All Hair Types, 1.67 oz | $49.99 | far below comparable items | $7.67 | comparable item: Alvantor Shampoo Bar Soap, Gray Coverage for All H |
| Beauty | 6023338604 Alvantor Black Hair Dye Shampoo 3 in 1, Permanent Intense Black, Fade- | $49.99 | far below comparable items | $23.99 | comparable item: Alvantor Black Hair Dye Shampoo 3 in 1, Permanent  |
| Beauty | 6027029111 Alvantor Collagen Face Mask, Peel Off Mask with Brush, Hydrating, Firm | $49.99 | far below comparable items | $5.99 | comparable item: Alvantor Collagen Face Mask, Hydrating Peel off Ma |
| Beauty | 6027029129 Alvantor Silicone Scar Gel for C-Section, Stretch Marks, Acne, and Sur | $49.99 | far below comparable items | $23.99 | comparable item: Alvantor Silicone Scar Gel for C-Section, Stretch  |
| Beauty | 20700666339 Alvantor Collagen Face Serum Essence for Instant Face Lift & Anti-Agin | $49.99 | far below comparable items | $5.99 | comparable item: Alvantor Collagen Moisturizing Face Serum, Anti Ag |
| Beauty | 20728672676 Alvantor Facial Cleanser, Turmeric Face Wash with Brush for All Skin,  | $49.99 | far below comparable items | $6.49 | comparable item: Alvantor Facial Cleanser, Daily Face Wash for All  |
| Beauty | 20788372756 Alvantor Intensive Tanning Gel, Browning Tan Accelerator for Wheat Col | $49.99 | far below comparable items | $8.77 | comparable item: Alvantor Intensive Tanning Gel, Browning Tan Accel |
| Beauty | 20798260677 Alvantor Hair Oil, Ginger Hair Care Spray for Growth and Strengthen, S | $49.99 | far below comparable items | $7.13 | comparable item: Alvantor Ginger Hair Oil Spray for Growth and Stre |
| Beauty | 20840704433 Alvantor Brightening Foaming Facial Cleanser with Turmeric and Hyaluro | $49.99 | far below comparable items | $10.99 | comparable item: Alvantor Brightening Foaming Facial Cleanser with  |
| Beauty | 21075458067 Alvantor Instant Tighten Lift Face Serum with Hyaluronic Acid & Vitami | $49.99 | far below comparable items | $7.99 | comparable item: Alvantor Instant Tighten Lift Face Serum with Hyal |
| Beauty | 21185761701 Alvantor Rosemary Thickening Shampoo with Vitamins C & Hydrolyzed Kera | $49.99 | far below comparable items | $11.99 | comparable item: Alvantor Rosemary Thickening Shampoo with Vitamins |
| Beauty | 21454553393 Alvantor Tightener Eye Cream for Moisturizing Eye Care, Hydrating Form | $49.99 | far below comparable items | $23.99 | comparable item: Alvantor Temporary Tightener Eye Cream for Moistur |
| Beauty | 14116471654 Nexxus Clean and Pure Daily Shampoo, Conditioner, & Heat Protectant Sp | $45.61 | far below comparable items | $8.52 | median per-unit price of comparable items |
| Beauty | 197361845 Revlon Uniq One Coconut Hair & Scalp Conditioning Shampoo 33.8 Fl Oz. | $39.76 | far below comparable items | $83.63 | comparable item: Revlon Uniq One Coconut Hair & Scalp Conditioning  |
| Beauty | 16351461747 Mielle Pomegranate and Honey LeaveIn Conditioner, Curl Mousse, and Coi | $35.91 | far below comparable items | $13.58 | comparable item: Mielle Pomegranate & Honey Coil Sculpting Custard  |
| Beauty | 14110973491 SheaMoisture Strengthening Bond Repair Amla Oil Shampoo, Conditioner,  | $35.84 | far below comparable items | $10.97 | comparable item: SheaMoisture Bond Repair Conditioner with HydroPle |
| Beauty | 14033269623 SheaMoisture Moisturizing Intensive Hydration Manuka Honey & Mafura Oi | $34.91 | far below comparable items | $14.66 | comparable item: SheaMoisture Leave-In Conditioner for Curly Hair I |
| Beauty | 23703320 Revlon ColorStay Ultimate Suede Lipstick, Longwear Soft, Ultra-Hydrati | $32.99 | far below comparable items | $9.12 | comparable item: Revlon ColorStay Ultimate Suede Lipstick, Longwear |
| Beauty | 730881974 Maui Moisture Shine + Awapuhi Moisturizing Vegan Shampoo with Coconut  | $32.60 | far below comparable items | $16.30 | comparable item: Maui Moisture Shine + Awapuhi Moisturizing Vegan C |
| Beauty | 16105405601 Native Limited Edition Moisturizing Shampoo, Vanilla Cream and Pumpkin | $31.97 | far below comparable items | $10.99 | comparable item: Native Limited Edition Moisturizing Conditioner, V |
| Beauty | 209369281 Aussie Hair Insurance Leave-In Conditioner w/ Jojoba & Sea Kelp, 8.0 f | $30.69 | far below comparable items | $9.50 | comparable item: Aussie Hair Insurance Leave-In Conditioner w/ Jojo |
| Beauty | 596665574 Maybelline Dream Radiant Liquid Foundation Makeup, 40 Nude, 1 fl oz | $29.99 | far below comparable items | $14.98 | comparable item: Maybelline Dream Radiant Liquid Foundation Makeup, |
| Beauty | 137801752 OGX Fade-Defying + Orchid Oil Moisturizing Daily Shampoo, 13 fl oz | $28.93 | far below comparable items | $14.47 | comparable item: OGX Fade-Defying + Orchid Oil Conditioner, 13.0 FL |
| Beauty | 509682788 Maybelline SuperStay Matte Ink Liquid Lipstick, Coffee Edition, Hazeln | $28.66 | far below comparable items | $8.38 | comparable item: Maybelline SuperStay Matte Ink Liquid Lipstick, Co |
| Beauty | 749273036 Herbal Essences Naked Volume White Grapefruit & Mosa Mint Shampoo and  | $27.63 | far below comparable items | $9.99 | comparable item: Herbal Essences Bio:renew White Grapefruit & Mosa  |
| Beauty | 352743896 Maybelline Dream Urban Cover Full Coverage Foundation, SPF 50, Sun Bei | $26.99 | far below comparable items | $19.99 | comparable item: Maybelline Dream Urban Cover Full Coverage Foundat |
| Beauty | 491360720 Maybelline SuperStay Matte Ink Liquid Lipstick, Coffee Edition, Carame | $26.99 | far below comparable items | $8.38 | comparable item: Maybelline SuperStay Matte Ink Liquid Lipstick, Co |
| Beauty | 5823824607 NYX Professional Makeup Marshmellow Primer & Matte Setting Spray Bundl | $26.94 | far below comparable items | $54.15 | comparable item: NYX Professional Makeup Marshmellow Smoothing Face |
| Beauty | 792542037 OGX Anti-Hair Fall + Coconut Caffeine Strengthening Shampoo with Coffe | $26.21 | far below comparable items | $8.13 | median per-unit price of comparable items |
| Beauty | 172644507 Maybelline Dream Radiant Liquid Foundation Makeup, 20 Classic Ivory, 1 | $25.63 | far below comparable items | $20.00 | comparable item: Maybelline Dream Radiant Liquid Foundation Makeup, |
| Beauty | 879776445 Maybelline Dream Radiant Liquid Foundation Makeup, 120 Caramel, 1 fl o | $25.63 | far below comparable items | $14.98 | comparable item: Maybelline Dream Radiant Liquid Foundation Makeup, |
| Beauty | 998697181 Maybelline Dream Radiant Liquid Foundation Makeup, 90 Honey Beige, 1 f | $25.63 | far below comparable items | $12.62 | comparable item: Maybelline Dream Radiant Liquid Foundation Makeup, |
| Beauty | 554490761 Maybelline Dream Radiant Liquid Foundation Makeup, 05 Vanilla, 1 fl oz | $25.49 | far below comparable items | $14.98 | comparable item: Maybelline Dream Radiant Liquid Foundation Makeup, |
| Beauty | 22156315 Revlon Liquid Lipstick with Clear Lip Gloss by Revlon, ColorStay Face  | $25.26 | far below comparable items | $8.98 | comparable item: Revlon ColorStay Overtime Lipcolor, Dual Ended Lon |
| Beauty | 14869255 L'Oreal Paris Visible Lift Serum Absolute Foundation Makeup, 144 Light | $24.99 | far below comparable items | $24.99 | comparable item: L'Oreal Paris Visible Lift Serum Foundation Makeup |
| Beauty | 23703311 Revlon ColorStay Ultimate Suede Lipstick, Longwear Soft, Ultra-Hydrati | $24.99 | far below comparable items | $9.12 | comparable item: Revlon ColorStay Ultimate Suede Lipstick, Longwear |
| Beauty | 145868691 Revlon Liquid Lipstick with Clear Lip Gloss by Revlon, ColorStay Face  | $24.99 | far below comparable items | $8.98 | comparable item: Revlon ColorStay Overtime Lipcolor, Dual Ended Lon |
| Beauty | 992069740 OGX Smoothing + Liquid Pearl Shine Enhancing Daily Shampoo, 13 fl oz | $24.99 | far below comparable items | $9.29 | comparable item: OGX Anti-Breakage + Keratin Oil Fortifying Anti-Fr |
| Beauty | 791417397 Maybelline Dream Urban Cover Full Coverage Foundation Makeup, SPF 50,  | $24.98 | far below comparable items | $8.78 | comparable item: Maybelline Dream Urban Cover Flawless Coverage Fou |
| Beauty | 124897804 Maui Moisture Strength & Anti-Breakage + Agave Moisturizing Daily Cond | $24.97 | far below comparable items | $16.30 | comparable item: Maui Moisture Strength & Anti-Breakage + Agave Moi |
| Beauty | 20732824522 Alvantor Turmeric Facial Cleanser with Brush 3.38 fl. oz for All Skin  | $23.99 | far below comparable items | $7.99 | comparable item: Alvantor Turmeric Foaming Facial Cleanser With Bru |
| Beauty | 20832907263 Alvantor Brightening Foaming Facial Cleanser with Turmeric, Hyaluronic | $23.99 | far below comparable items | $10.99 | comparable item: Alvantor Brightening Foaming Facial Cleanser with  |
| Beauty | 21089613417 Alvantor Instant Tighten Lift Face Serum with Hyaluronic Acid & Vitami | $23.99 | far below comparable items | $7.99 | comparable item: Alvantor Instant Tighten Lift Face Serum with Hyal |
| Beauty | 21134751933 Alvantor Rosemary Thickening Shampoo with Vitamins C and Keratin, 3.38 | $23.99 | far below comparable items | $7.99 | comparable item: Alvantor Rosemary Thickening Shampoo With Vitamins |
| Beauty | 43981251 OGX Moisture + Vitamin B5 Conditioner, 13.0 FL OZ | $23.72 | far below comparable items | $14.47 | comparable item: OGX Healing + Vitamin E Conditioner, 13.0 FL OZ |
| Beauty | 823036661 Maybelline Dream Urban Cover Liquid Foundation Makeup, SPF 50, Warm Nu | $23.50 | far below comparable items | $8.78 | comparable item: Maybelline Dream Urban Cover Flawless Coverage Fou |
| Beauty | 10314327 L'Oreal Paris True Match Super Blendable Oil Free Makeup Powder, Shell | $23.20 | far below comparable items | $9.05 | comparable item: L'Oreal Paris True Match Super-Blendable Oil Free  |
| Beauty | 16929084 New York Color Sensational Lipstick, Warm Latte | $23.00 | far below comparable items | $7.24 | comparable item: Maybelline NEW YORK Color Sensational Lipstick, |
| Beauty | 10314323 L'Oreal Paris True Match Super Blendable Oil Free Makeup Powder, Cappu | $22.99 | far below comparable items | $9.05 | comparable item: L'Oreal Paris True Match Super-Blendable Oil Free  |
| Beauty | 440400926 Head & Shoulders Clinical Strength Dry Scalp Rescue Shampoo 13.5 fl oz | $22.97 | far below comparable items | $18.25 | comparable item: Head and Shoulders Clinical Dry Scalp Rescue Dandr |
| Beauty | 377140134 Maybelline Dream Urban Cover Liquid Foundation Makeup, SPF 50, Buff Be | $22.88 | far below comparable items | $8.78 | comparable item: Maybelline Dream Urban Cover Flawless Coverage Fou |
| Beauty | 842465434 Sensationail Gel Nail Polish, Nudes Collection, 3 Colors, 0.25 fl oz | $22.86 | far below comparable items | $6.84 | comparable item: SensatioNail Gel Nail Polish (Pink), Pink Party, 0 |
| Beauty | 20976918507 Alvantor Honey Eye Drops for Moisturizing and Dry Eye Relief - 1 fl oz | $22.61 | far below comparable items | $9.22 | comparable item: Alvantor Honey Eye Drops for Dry Eye Relief and Mo |
| Beauty | 6138171660 Maui Moisture Scalp Care Clarifying Shampoo, Rejuvenating Conditioner, | $21.95 | far below comparable items | $7.00 | comparable item: Maui Moisture Scalp Care Rejuvenating Conditioner  |
| Beauty | 445620381 Sensationail Gel Nail Polish, Brights Collection, 3 Colors, 0.25 fl oz | $21.57 | far below comparable items | $6.84 | comparable item: SensatioNail Gel Nail Polish (Pink), Pink Party, 0 |
| Beauty | 1354191430 TRESemmé Botanique Nourish + Coconut Milk Infusion Shampoo, 28 fl oz | $21.13 | far below comparable items | $16.23 | comparable item: Tresemme Conditioner or Replenishing & Hydrating H |
| Beauty | 13265867316 L'Oreal Paris Elvive Total Repair Extreme Renewing Shampoo, Conditione | $20.91 | far below comparable items | $15.36 | comparable item: L'Oreal Paris Elvive Total Repair Extreme Renewing |
| Beauty | 13303005591 L'Oreal Paris Elvive Hyaluron Plump 72H Hydrating Shampoo, Conditioner | $20.91 | far below comparable items | $5.35 | comparable item: L'Oreal Paris Elvive Hyaluron Plump Hydrating Sham |
| Beauty | 690805949 Pantene Nutrient Blends Hair Volume Multiplier with Bamboo Shampoo For | $20.37 | far below comparable items | $42.35 | comparable item: Pantene Nutrient Blends Hair Volume Multiplier Sil |
| Beauty | 354026143 OGX Purifying + Charcoal Detox Clarifying Daily Conditioner, 13 fl oz | $20.00 | far below comparable items | $16.30 | comparable item: OGX Purifying + Charcoal Detox Shampoo for Buildup |
| Beauty | 556780171 Suave Tea Tree & Hemp Seed Revitalizing Shampoo 28 fl oz | $19.99 | far below comparable items | $10.39 | comparable item: Suave Shampoo Tea Tree Hemp Seed 18 FO |
| Beauty | 127906397 Cosnova Essence Eye Pencil, 0.04 oz | $19.98 | far below comparable items | $5.33 | comparable item: Hard Candy Eye for an Eye Pencil |
| Beauty | 913856542 OGX Anti-Hair Fall + Coconut Caffeine Strengthening Conditioner with C | $19.90 | far below comparable items | $7.89 | median per-unit price of comparable items |
| Beauty | 34121579 Maybelline New York Color Sensational Lipstick (The Buffs), Maple Kiss | $19.75 | far below comparable items | $6.38 | comparable item: Maybelline New York Color Sensational The Buffs Li |
| Beauty | 543340151 Extra Strength Teatree Mint Refreshing Conditioner | $18.99 | far below comparable items | $15.99 | comparable item: Extra Strength Teatree Mint Refreshing Scalp Shamp |
| Beauty | 18099507617 Aussie Miracle Moist Shampoo and Conditioner with 3 Minute Miracle Dee | $18.94 | far below comparable items | $3.98 | comparable item: Aussie 3 Minute Miracle Moist Deep Conditioner, 8. |
| Beauty | 1287442375 Aussie Instant Freeze Hair Spray Twin Pack for Curly Hair, Straight Ha | $18.53 | far below comparable items | $4.97 | comparable item: Aussie Instant Freeze Hair Spray for Curly Hair, S |
| Beauty | 12443541 Maybelline New York Color Sensational Lipstick, Pinkalicious | $17.99 | far below comparable items | $7.24 | comparable item: Maybelline NEW YORK Color Sensational Lipstick, |
| Beauty | 34121577 Maybelline New York Color Sensational Lipstick (The Buffs), Stormy Sah | $17.99 | far below comparable items | $6.38 | comparable item: Maybelline New York Color Sensational The Buffs Li |
| Beauty | 5956264120 Pretty Smart Pressed & Liquid Blush Duo | $17.94 | far below comparable items | $4.97 | comparable item: Pretty Smart I'm Dreaming Liquid Blush, Virgin, 0. |
| Beauty | 133541757 Garnier Whole Blends Shampoo with Moroccan Argan & Camellia Oils Extra | $17.81 | far below comparable items | $4.97 | comparable item: Garnier Whole Blends Shampoo & Conditioner with Mo |
| Beauty | 289910903 Maui Moisture Strength & Length + Castor & Neem Oil Conditioner for Da | $17.70 | far below comparable items | $14.93 | comparable item: Maui Moisture Strength & Length + Castor & Neem Oi |
| Beauty | 314629261 Maui Moisture Color Protection + Sea Minerals Daily Conditioner, 13 fl | $17.70 | far below comparable items | $10.87 | comparable item: Maui Moisture Color Protect + Sea Minerals Conditi |
| Beauty | 548283657 NYX Professional Makeup Can't Stop Won't Stop Longwear Brow Kit, Brune | $16.99 | far below comparable items | $9.78 | comparable item: NYX Professional Makeup Can't Stop Won't Stop - Lo |
| Beauty | 817855042 Maybelline Color Sensational Cream Finish Lipstick, Flush Punch | $16.99 | far below comparable items | $5.98 | comparable item: Maybelline Color Sensational Cream Finish Lipstick |
| Beauty | 225471410 Maybelline New York Color Sensational Matte Metallics Lipstick, Molten | $16.50 | far below comparable items | $9.99 | comparable item: Maybelline New York Color Sensational Matte Metall |
| Beauty | 227051855 OGX Strength & Length + Golden Turmeric Shampoo with Coconut Milk to S | $16.30 | far below comparable items | $7.67 | comparable item: OGX Strength & Length + Golden Turmeric Conditione |
| Beauty | 420011393 Maybelline New York Color Sensational Matte Metallics Lipstick, White  | $16.30 | far below comparable items | $9.99 | comparable item: Maybelline New York Color Sensational Matte Metall |
| Beauty | 236867000 Maybelline New York Color Sensational Matte Metallics Lipstick, 958 Co | $15.99 | far below comparable items | $6.38 | comparable item: Maybelline New York Color Sensational Matte Metall |
| Beauty | 301525101 NYX Professional Makeup Can't Stop Won't Stop Longwear Brow Kit, Choco | $15.99 | far below comparable items | $9.78 | comparable item: NYX Professional Makeup Can't Stop Won't Stop - Lo |
| Beauty | 711312804 Maybelline Color Sensational Cream Finish Lipstick, Wine Rush | $15.99 | far below comparable items | $5.98 | comparable item: Maybelline Color Sensational Cream Finish Lipstick |
| Beauty | 5098706407 Suave Ceramide Infusion Age Brilliance Shampoo with Pump, Strengthenin | $15.72 | far below comparable items | $4.97 | comparable item: Suave Professionals Keratin Infusion Shampoo with  |
| Beauty | 15567302 Rimmel London Lasting Finish Lipstick, Airy Fairy, 0.14 oz | $15.70 | far below comparable items | $4.97 | comparable item: Rimmel London Lasting Finish Lipstick, 004, 0.14 o |
| Beauty | 45626118 TRESemmé Clean & Replenish 3-in-1 Shampoo, Conditioner, & Detangler wi | $15.24 | far below comparable items | $14.13 | comparable item: Tresemme Used by Professionals Clean and Replenish |
| Beauty | 12443538 Maybelline New York Color Sensational Lipstick, 25 Pink Please, 0.15 O | $14.99 | far below comparable items | $4.49 | comparable item: Maybelline New York Color Sensational Lipstick, Pi |
| Beauty | 15567300 Rimmel London Lasting Finish Lipstick, Pink Blush, 0.14 oz | $14.99 | far below comparable items | $5.19 | comparable item: Rimmel London Lasting Finish Lipstick, Pink Roots, |
| Beauty | 215553684 Maybelline Color Sensational Cream Finish Lipstick, Pink Pose | $14.99 | far below comparable items | $5.64 | comparable item: Maybelline Color Sensational Cream Finish Lipstick |
| Beauty | 281073267 L'Oreal Paris Elvive Volume Filler Volumizing Conditioner with Filloxa | $14.99 | far below comparable items | $7.59 | comparable item: L'Oreal Paris Elvive Volume Filler Volumizing Sham |
| Beauty | 677049245 Garnier Whole Blends Conditioner with Coconut Oil & Cocoa Butter Extra | $14.99 | far below comparable items | $3.47 | comparable item: Garnier Whole Blends Conditioner with Coconut Oil  |
| Beauty | 786750240 COVERGIRL Exhibitionist Metallic Lipstick, 505 Flushed | $14.91 | far below comparable items | $7.97 | comparable item: COVERGIRL Exhibitionist Metallic Lipstick, 530 Get |
| Beauty | 457590754 Maybelline New York Color Sensational Matte Metallics Lipstick, Pure G | $14.47 | far below comparable items | $9.99 | comparable item: Maybelline New York Color Sensational Matte Metall |
| Beauty | 20871858821 Bodycology Pink Vanilla Wish Body Mist, 8 fl.oz. & Body by TPH Indulge | $14.36 | far below comparable items | $16.30 | comparable item: Equate Bubble Bath, Vanilla & Body by TPH Indulge  |
| Beauty | 733042790 Aussie Miracle Waves Anti-Frizz Hemp Paraben-Free Conditioner, 12.1 fl | $14.35 | far below comparable items | $4.65 | comparable item: Aussie Miracle Waves Anti-Frizz Hemp Paraben-Free  |
| Beauty | 160327890 ChapStick Lip Care Holiday Flavor Collection Lip Balm, 0.15 oz Each, P | $14.00 | far below comparable items | $6.29 | comparable item: ChapStick Holiday Collection 3 Count Candy Cane, P |
| Beauty | 19525146 Sally Hansen Diamond Strength No Chip Nail Color, Aisle Be There, 0.45 | $13.99 | far below comparable items | $5.43 | comparable item: Sally Hansen Diamond Strength No Chip Nail Color,  |
| Beauty | 455096333 Aussie Miracle Waves Anti-Frizz Hemp Paraben-Free Shampoo, 12.1 fl oz | $13.95 | far below comparable items | $4.65 | comparable item: Aussie Miracle Waves Anti-Frizz Hemp Paraben-Free  |
| Beauty | 5095600585 Suave Ceramide Infusion Age Brilliance Conditioner, Moisturizing & Str | $13.78 | far below comparable items | $4.97 | comparable item: Suave Professionals Biotin Infusion Conditioner wi |
| Beauty | 929981206 Garnier Whole Blends Gentle Cleansing Shampoo with Oat Milk & Rice Cre | $13.29 | far below comparable items | $3.88 | comparable item: Garnier Whole Blends Gentle Moisturizing Shampoo,  |
| Beauty | 902311105 Garnier Whole Blends Sulfate Free Remedy Hibiscus and Shea Conditioner | $12.99 | far below comparable items | $7.40 | comparable item: Garnier Whole Blends Sulfate Free Remedy Honey Tre |
| Beauty | 1994380942 Aussie Instant Freeze Hair Spray for Curly Hair, Straight Hair, and Wa | $12.77 | far below comparable items | $4.97 | comparable item: Aussie Instant Freeze Hair Spray for Curly Hair, S |
| Beauty | 20877865156 Bodycology Pink Vanilla Wish Body Mist, 8 fl.oz. & Bodycology Long-Las | $12.62 | far below comparable items | $35.77 | comparable item: ( & Bodycology Long-Lasting Fragrance Body Mist, L |
| Beauty | 5144195647 Bodycology Fragrance Body Mist, Twilight Mist, 8 fl oz | $12.60 | far below comparable items | $3.97 | comparable item: Bodycology Twilight Mist Body Mist, 8 fl.oz. |
| Beauty | 9838612966 Garnier Whole Blends Honey Water Moisture Restoring Shampoo, Dry Hair, | $11.99 | far below comparable items | $4.81 | comparable item: Garnier Whole Blends Honey Water Moisture Restorin |
| Beauty | 218112521 Garnier Whole Blends Repairing Shampoo with Ginger and Golden Honey, D | $11.93 | far below comparable items | $5.47 | comparable item: Garnier Whole Blends Honey Treasures Repairing Sha |
| Beauty | 2175101124 Garnier SkinActive Micellar Cleansing Water All in 1 Makeup Remover Cl | $11.87 | far below comparable items | $3.82 | comparable item: Garnier SkinActive Micellar Cleansing Water All in |
| Beauty | 19888796 Suave Professionals Shampoo, Rosemary & Mint, 12.6 Fl Oz | $10.37 | far below comparable items | $2.24 | comparable item: Suave Professionals Invigorating Shampoo, Rosemary |
| Beauty | 55331810 L.A. COLORS Gel-like Nail Polish, Red Carpet Ready, 0.44 fl oz | $9.99 | far below comparable items | $1.98 | comparable item: L.A. COLORS Gel-Like Nail Polish, Fizzy, 0.44 fl o |
| Beauty | 170224476 ChapStick Hydrating Limited Edition Holiday Collection Lip Balm, Candy | $9.99 | far below comparable items | $3.88 | comparable item: ChapStick Limited Edition Holiday Collection 3-Pac |
| Beauty | 2775792279 ChapStick Holiday Candy Cane Flavored Lip Balm, 0.15oz, 3 Pack | $9.99 | far below comparable items | $3.88 | comparable item: ChapStick Candy Cane Flavored Lip Balm with 24 Hou |
| Beauty | 16358969798 ChapStick Candy Cane Lip Balm, Peppermint Flavor Moisturizing Lip Care | $9.99 | far below comparable items | $9.99 | comparable item: ChapStick Candy Cane Flavor, 0.15 oz. Lip Balm Tub |
| Beauty | 165934646 Maybelline New York Expert Wear Eyeshadow, Raw Ruby, 0.08 Oz | $9.98 | far below comparable items | $3.22 | comparable item: Maybelline New York Expert Wear Eyeshadow, Raw Rub |
| Beauty | 55234010 L.A. COLORS Gel-like Nail Polish, Untamed, 0.44 fl oz | $9.79 | far below comparable items | $1.98 | comparable item: L.A. COLORS Gel-Like Nail Polish, Fizzy, 0.44 fl o |
| Beauty | 55331797 L.A. Colors Gel-like Nail Polish, Matchmaker, 0.44 fl oz | $9.40 | far below comparable items | $1.98 | comparable item: L.A. COLORS Gel-Like Nail Polish, Fizzy, 0.44 fl o |
| Beauty | 243986111 L.A. COLORS Gel-Like Nail Polish, Topless, 0.44 fl oz | $8.59 | far below comparable items | $1.98 | comparable item: L.A. COLORS Gel-Like Nail Polish, Fizzy, 0.44 fl o |
| Beauty | 148986942 L.A. COLORS Gel-like Nail Polish, Chatty, 0.44 fl oz | $8.50 | far below comparable items | $1.98 | comparable item: L.A. COLORS Gel-Like Nail Polish, Fizzy, 0.44 fl o |
| Beauty | 840999593 L.A. COLORS Gel-like Nail Polish, Teddy Bare, 0.44 fl oz | $8.07 | far below comparable items | $1.98 | comparable item: L.A. COLORS Gel-Like Nail Polish, Fizzy, 0.44 fl o |
| Beauty | 55331803 L.A. COLORS Gel-like Nail Polish, Sassy, 0.44 fl oz | $8.06 | far below comparable items | $1.98 | comparable item: L.A. COLORS Gel-Like Nail Polish, Fizzy, 0.44 fl o |
| Beauty | 55331809 L.A. COLORS Gel-like Nail Polish, Ravishing, 0.44 fl oz | $7.69 | far below comparable items | $1.98 | comparable item: L.A. COLORS Gel-Like Nail Polish, Fizzy, 0.44 fl o |
| Beauty | 46334513 L.A. Colors Color Craze Gel Nail Polish, #712 Damsel, 0.44 fl oz | $7.60 | far below comparable items | $0.98 | comparable item: L.A. Colors Color Craze Nail Polish, 0.44 fl oz |
| Beauty | 48471763 L.A. COLORS Gel-like Nail Polish, Risque, 0.44 fl oz | $7.52 | far below comparable items | $1.98 | comparable item: L.A. COLORS Gel-Like Nail Polish, Fizzy, 0.44 fl o |
| Beauty | 55331791 L.A. COLORS Gel-like Nail Polish, Jammin, 0.44 fl oz | $7.52 | far below comparable items | $1.98 | comparable item: L.A. COLORS Gel-Like Nail Polish, Fizzy, 0.44 fl o |
| Beauty | 994815914 L.A. COLORS Glitter Vibes Nail Polish, Finesse, 0.44 fl oz | $7.49 | far below comparable items | $2.24 | comparable item: L.A. COLORS Glitter Vibes Nail Polish, Highkey, 0. |
| Beauty | 903258930 L.A. Girl Perfect Precision, Lipliner Pencil, GP712 Nude, 0.05 oz (1.4 | $7.47 | far below comparable items | $7.41 | comparable item: L.A. Girl Perfect Precision, Lipliner Pencil, GP71 |
| Beauty | 55234009 L.A. COLORS Gel-like Nail Polish, Knockout, 0.44 fl oz | $7.36 | far below comparable items | $1.98 | comparable item: L.A. COLORS Gel-Like Nail Polish, Fizzy, 0.44 fl o |
| Beauty | 55331801 L.A. COLORS Gel-like Nail Polish, Intuition, 0.44 fl oz | $7.05 | far below comparable items | $1.98 | comparable item: L.A. COLORS Gel-Like Nail Polish, Fizzy, 0.44 fl o |
| Beauty | 938858400 L.A. COLORS Color Mania Nail Polish, Squeeze, 0.44 fl oz | $7.00 | far below comparable items | $2.24 | comparable item: L.A. COLORS Color Mania Nail Polish, Lyrical, 0.44 |
| Beauty | 55234012 L.A. COLORS Gel-like Nail Polish, Muse, 0.44 fl oz | $6.99 | far below comparable items | $1.98 | comparable item: L.A. COLORS Gel-Like Nail Polish, Fizzy, 0.44 fl o |
| Beauty | 48605747 Color Craze Nail polish, BCC567 Shock, 0.44 Fl Oz by LA Colors | $6.98 | far below comparable items | $0.98 | comparable item: L.A. COLORS Color Craze Nail Polish, Shock, 0.44 f |
| Beauty | 48470324 L.A. COLORS Gel-like Nail Polish, Posh, 0.44 fl oz | $6.96 | far below comparable items | $1.98 | comparable item: L.A. COLORS Gel-Like Nail Polish, Fizzy, 0.44 fl o |
| Beauty | 55331792 L.A. COLORS Gel-like Nail Polish, Breezy, 0.44 fl oz | $6.76 | far below comparable items | $1.98 | comparable item: L.A. COLORS Gel-Like Nail Polish, Fizzy, 0.44 fl o |
| Beauty | 1730274741 L.A. COLORS Metal Nail Polish, Majestic, 0.44 fl oz | $6.64 | far below comparable items | $2.24 | comparable item: L.A. COLORS Metal Nail Polish, Metallica, 0.44 fl  |
| Beauty | 46334373 L.A. COLORS Gel-like Nail Polish, Stunner, 0.44 fl oz | $6.52 | far below comparable items | $1.98 | comparable item: L.A. COLORS Gel-Like Nail Polish, Fizzy, 0.44 fl o |
| Beauty | 46335140 L.A. COLORS Gel-like Nail Polish, Socialite, 0.44 fl oz | $6.21 | far below comparable items | $1.98 | comparable item: L.A. COLORS Gel-Like Nail Polish, Fizzy, 0.44 fl o |
| Beauty | 55234017 L.A. COLORS Gel-like Nail Polish, Vanilla Latte, 0.44 fl oz | $6.21 | far below comparable items | $1.98 | comparable item: L.A. COLORS Gel-Like Nail Polish, Fizzy, 0.44 fl o |
| Beauty | 55331793 L.A. COLORS Gel-like Nail Polish, Refresh, 0.44 fl oz | $6.21 | far below comparable items | $1.98 | comparable item: L.A. COLORS Gel-Like Nail Polish, Fizzy, 0.44 fl o |
| Beauty | 55331811 L.A. COLORS Gel-like Nail Polish, Envy, 0.44 fl oz | $6.14 | far below comparable items | $1.98 | comparable item: L.A. COLORS Gel-Like Nail Polish, Fizzy, 0.44 fl o |
| Beauty | 55331804 L.A. COLORS Gel-like Nail Polish, Magical, 0.44 fl oz | $6.04 | far below comparable items | $1.98 | comparable item: L.A. COLORS Gel-Like Nail Polish, Fizzy, 0.44 fl o |
| Beauty | 10293539 Suave Naturals Shampoo, Tropical Coconut, 22.5 Fl Oz | $5.97 | far below comparable items | $4.50 | comparable item: Suave Naturals Shampoo, Tropical Coconut, 22.5 Fl  |
| Beauty | 10293561 Suave Naturals Strawberry w/Strawberry Extract & Vitamin E Shampoo, 22 | $5.97 | far below comparable items | $1.94 | comparable item: Suave Sun-Ripened Strawberry Shampoo with Strawber |
| Beauty | 9305421505 L.A. COLORS Glitter Vibes Nail Polish, HUGS, Pink Glitter, 0.44 fl oz | $5.97 | far below comparable items | $4.43 | comparable item: L.A. COLORS Glitter Vibes Nail Polish, Pink Bling, |
| Beauty | 55331796 L.A. COLORS Gel-like Nail Polish, Zen, 0.44 fl oz | $5.90 | far below comparable items | $1.98 | comparable item: L.A. COLORS Gel-Like Nail Polish, Fizzy, 0.44 fl o |
| Beauty | 55234013 L.A. COLORS Gel-like Nail Polish, Daring, 0.44 fl oz | $5.88 | far below comparable items | $1.98 | comparable item: L.A. COLORS Gel-Like Nail Polish, Fizzy, 0.44 fl o |
| Beauty | 55331808 L.A. COLORS Gel-like Nail Polish, Ice Princess, 0.44 fl oz | $5.85 | far below comparable items | $2.24 | comparable item: L.A. COLORS Gel-like Nail Polish, Princess Vibes,  |
| Beauty | 170454334 L.A. Colors Craze Nail Polish, Timber, 0.44 fl oz | $5.81 | far below comparable items | $0.98 | comparable item: L.A. Colors Color Craze Nail Polish, 0.44 fl oz |
| Beauty | 1016116446 L.A. COLORS Mermaid Magic Nail Polish, Turtley, 0.44 fl oz | $5.78 | far below comparable items | $2.24 | comparable item: L.A. COLORS Mermaid Magic Nail Polish, Mermaid, 0. |
| Beauty | 796922886 L.A. COLORS Color Mania Nail Polish, Fanatic, 0.44 fl oz | $5.76 | far below comparable items | $2.24 | comparable item: L.A. COLORS Color Mania Nail Polish, Lyrical, 0.44 |
| Beauty | 1033059438 L.A. COLORS Mermaid Magic Nail Polish, Sunset Sparkle, 0.44 fl oz | $5.76 | far below comparable items | $2.24 | comparable item: L.A. COLORS Mermaid Magic Nail Polish, Mermaid, 0. |
| Beauty | 55234167 L.A. COLORS Color Craze Nail Polish, Bliss CNP528 | $5.71 | far below comparable items | $0.98 | comparable item: L.A. Colors Color Craze CNP528 Bliss Nail Polish,  |
| Beauty | 9309166190 L.A. COLORS Gel-Like Shine Nail Polish, True Love, White, 0.44 fl oz | $5.70 | far below comparable items | $2.24 | comparable item: L.A. COLORS Gel-Like Shine Nail Polish, Cruble, 0. |
| Beauty | 10293541 Suave Naturals Naturals Shampoo Aloe & Waterlily, 22.5 Fl Oz | $5.01 | far below comparable items | $4.37 | comparable item: Suave Essentials Softening Shampoo, Aloe & Waterli |
| Beauty | 690133887 Garnier Whole Blends Legendary Olive Replenishing Conditioner, 22 Fl.  | $0.50 | far below comparable items | $9.30 | comparable item: Garnier Whole Blends Replenishing Conditioner Lege |
| Beauty | 187150854 Puffy Tray Liner, 1 Fl. Oz. | $0.03 | below range | $39.00 | median per-unit price of comparable items |
| Beauty | 17905401744 e.l.f. SKIN Vitamin C+E+Ferulic Serum, Mini | $0.03 | below range | $19.00 | comparable item: e.l.f. SKIN Glass Slick Serum Stick, 0.63 oz |
| Beauty | 17955356667 e.l.f. SKIN Holy Hydration Clean Freak Daily Cleanser Mini | $0.03 | below range | $11.11 | comparable item: e.l.f. SKIN Holy Hydration! Makeup Melting Cleansi |
| Beauty | 21035105 Reckitt Benckiser Clearasil Perfecta Wash Automatic Face Wash Dispense | $0.02 | below range | $10.40 | comparable item: Clearasil PerfectaWash Automatic Face Wash Dispens |
| Beauty | 107754166 Brightstar Distrib Bb 9700 Skins Pk Db | $0.02 | below range | $10.82 | median price of its category |
| Beauty | 22307114 Olay Prox Gift With Purchase Kit | $0.01 | below range | $10.82 | median price of its category |
| Beauty | 130150129 Floepx Women Nylon Cosmetic Bags Makeup Organizer Storage Bag Pouch Ho | $0.01 | below range | $9.99 | comparable item: Cosmetic Bag for Travel and Makeup, Cosmetic Bag f |
| Beauty | 333019137 Hairitage USA Mini Riser-2021 | $0.01 | below range | $10.82 | median price of its category |
| Beauty | 404125051 Paint 1st Md Mk | $0.01 | below range | $9.49 | median price of the same kind of item |
| Beauty | 596834842 YoaNJYGR Human Curly Hair Wigs for Short Wave Head Wig Brown Bangs Str | $0.01 | below range | $18.74 | median price of the same kind of item |
| Beauty | 840101034 Hairitage Medium Riser 2021 | $0.01 | below range | $10.82 | median price of its category |
| Beauty | 877548387 Tulip 8 Slot 4.25 Oz. Tray Liner, 1 Each | $0.01 | below range | $10.82 | median price of its category |
| Beauty | 14394752581 Manic Panic Empty Display | $0.01 | below range | $10.82 | median price of its category |
| Food | 364047625 Coca-Cola Cherry Soda Pop Bottle, 13.2 fl oz | $150.00 | far below comparable items | $1.38 | comparable item: Coca-Cola Cherry Soda Pop Cans, 12 fl oz, 24 Pack |
| Food | 425708776 Fanta Orange Soda Bottle, 13.2 fl oz | $150.00 | far below comparable items | $1.64 | comparable item: Fanta Soda, Orange, 12 Fl Oz, 12 Count |
| Food | 504388171 Coca-Cola Zero Sugar Bottle, 13.2 fl oz | $150.00 | far below comparable items | $12.37 | median price of the same kind of item |
| Food | 662569141 Coca-Cola Bottle, 13.2 fl oz | $150.00 | far below comparable items | $1.37 | median per-unit price of comparable items |
| Food | 869008174 Adams Gum 100 x 2 units - Chiclets (Pack of 12) | $150.00 | far below comparable items | $78.00 | comparable item: Adams Gum 100 x 2 units - Chiclets (Pack of 6) |
| Food | 5096285105 Topo Chico Mineral Water Twist of Grapefruit Bottle, 15.5 fl oz | $150.00 | far below comparable items | $2.43 | comparable item: Topo Chico Sparkling Mineral Water Twist Of Grapef |
| Food | 5512375135 Topo Chico Mineral Water Twist of Lime Sparkling Water Bottle, 15.5 fl | $150.00 | far below comparable items | $2.25 | comparable item: Topo Chico Sparkling Mineral Water, Twist of Lime, |
| Food | 14594017387 Peace Tea Cherry Vibes Canned Iced Tea, 16 fl oz | $150.00 | far below comparable items | $1.41 | median per-unit price of comparable items |
| Food | 14606414056 Peace Tea Str-Ah-Berry Lemon Canned Iced Tea, 16 fl oz | $150.00 | far below comparable items | $1.41 | median per-unit price of comparable items |
| Food | 124611309 Carterita Secretaria Con Chocolate | $149.97 | far below comparable items | $8.82 | median price of the same kind of item |
| Food | 19997969551 Icee J Watermelon Lem 5 Gal | $149.53 | far below comparable items | $147.52 | comparable item: STRW LEM FCB, 5 |
| Food | 101934891 Seeds,grain&candy Trail Mix Natural | $149.50 | far below comparable items | $12.92 | comparable item: Project G Natural Raw Trail Mix |
| Food | 124371976 Seeds,grain&candy California Mix | $149.50 | far below comparable items | $25.75 | comparable item: Plentiful Planet California Trail Mix, 10 oz, (Pac |
| Food | 22389403 Butternut Mountain Maple Syrup, Organic, | $149.23 | far below comparable items | $13.80 | comparable item: Field Day Organic Maple Syrup, 12 Oz, 1 Count |
| Food | 8200463648 Owen’s Craft Mixers Live Nation Exclusive Cherry Lemonade | $148.98 | far below comparable items | $49.98 | comparable item: Owen’s Craft Mixers Live Nation Exclusive Cherry L |
| Food | 8203706637 Owen’s Craft Mixers Live Nation Exclusive Strawberry Lemonade | $148.98 | far below comparable items | $49.98 | comparable item: Owen’s Craft Mixers Live Nation Exclusive Strawber |
| Food | 101687455 Fresh Cut Oregano | $148.97 | far below comparable items | $2.38 | comparable item: Fresh Cut Sage |
| Food | 383010609 6 INCH CHOCOLATE CAKE LAYER | $148.53 | far below comparable items | $110.27 | comparable item: 12 INCH CHOCOLATE CAKE LAYER |
| Food | 411201203 3 Pack - Kerastase Discipline Fondant Fluidealiste Smooth in Motion Ca | $147.98 | far below comparable items | $13.69 | median per-unit price of comparable items |
| Food | 29472791 Roland Greek Colossal Black Olives, 4.6 | $147.86 | far below comparable items | $28.74 | comparable item: Tassos Black Greek Olives, 12.91 Oz (pac |
| Food | 826663784 Icee J Fcb Mango 5 Gal | $147.52 | far below comparable items | $6.00 | median price of the same kind of item |
| Food | 1144707407 Tb Candy Ec-shadow2 | $146.67 | far below comparable items | $7.09 | median price of the same kind of item |
| Food | 109427557 Puratos Chocolate Carat 100 | $146.00 | far below comparable items | $8.82 | median price of the same kind of item |
| Food | 16929314096 Richs Cake Layer Funfetti 5" | $146.00 | far below comparable items | $96.00 | comparable item: Richs Cake Layer Strawberry 8" |
| Food | 21090280 Divina Roasted Yellow Peppers, 5.5 oz, (Pack of 6) | $145.89 | far below comparable items | $9.60 | comparable item: Mancini Yellow Roasted Peppers, 12 oz (Pack of 12) |
| Food | 35053949 Lindon Farms 168 Servings Freeze Dried Raspberries | $145.26 | far below comparable items | $7.08 | median price of the same kind of item |
| Food | 29472878 Roland Turkey Pitted Kalamata Olives, 4. | $145.20 | far below comparable items | $6.57 | median price of the same kind of item |
| Food | 658683007 Mrs. Fields Abundant Sterling Cookie & Brownie Holiday Gift Tower, Cou | $144.99 | far below comparable items | $7.70 | median price of the same kind of item |
| Food | 14278711454 Clean Co Non-Alcoholic Vodka Alternative 700ml Bottle | with Premium Q | $144.98 | far below comparable items | $6.00 | median price of the same kind of item |
| Food | 28831180 Jelly Belly, Jelly Beans, Assorted Flavors | $144.82 | far below comparable items | $6.58 | median price of the same kind of item |
| Food | 418159090 Matcha Love Culinary Matcha Finely Milled Green Tea Leaves, 3.5 oz, 6  | $144.60 | far below comparable items | $49.04 | comparable item: Carrington Farms Culinary Matcha Powder Finely Gro |
| Food | 37181898 Generic Roland Mussels In Water, 15 Oz, (pack Of | $143.66 | far below comparable items | $140.36 | comparable item: Generic Roland Marinated Mussels, 4.375 Oz, (pac |
| Food | 203164264 Dely-Gely Fruit Jelly - Gelatina De Frutas 25 Units (Pack of 12) | $143.22 | far below comparable items | $21.99 | comparable item: Dely-Gely Fruit Jelly - Gelatina De Frutas 25 Unit |
| Food | 36483242 Maeda-en Matcha Green Tea Powder, 1 Oz, | $143.11 | far below comparable items | $1.25 | comparable item: Nature's Truth Matcha Green Tea Powder, 4.0 Oz |
| Food | 162300618 Gefen Pink Salmon | $143.01 | far below comparable items | $52.17 | comparable item: Season Brand Pink Salmon, 14.75 oz, (Pack of 12) |
| Food | 145992658 Deli Component Bacon Chips Preckd Diced Farmland | $143.00 | far below comparable items | $6.73 | median price of the same kind of item |
| Food | 29472887 Roland White Sunflower Truffle Oil, 8.5 | $142.71 | far below comparable items | $16.45 | comparable item: Roland White Truffle with Sunflower Oil, 8.4 Oz |
| Food | 607374962 25 Servings Freeze-Dried Apple Slices Pouch - 6 pack | $142.05 | far below comparable items | $8.22 | median price of the same kind of item |
| Food | 820403768 34 Servings Freeze-Dried Banana Chips Pouch - 6 pack | $142.05 | far below comparable items | $8.67 | median price of the same kind of item |
| Food | 29472820 Roland Marinated Artichoke Hearts In Oil | $141.77 | far below comparable items | $4.01 | median price of the same kind of item |
| Food | 17198305 Old Wisconsin Hardwood Smoked Turkey Sausage Snack Sticks, .5 oz, 10ct | $141.59 | far below comparable items | $5.41 | comparable item: Old Wisconsin Turkey Sausage Snack Sticks, 0.5 Oz. |
| Food | 801249942 Chocolate Rooster Tail | $140.44 | far below comparable items | $37.34 | comparable item: 3D Chocolate Rooster - Small |
| Food | 29472796 Roland Jumbo Garlic Kalamata Olives, 42 | $140.13 | far below comparable items | $48.14 | comparable item: Roland Barche Kalamata Olives, 10.2 Oz, |
| Food | 27677308 Folgers 2550006546 Coffee Filter Packs- Regular- In-Room Lodging- .6 o | $140.08 | far below comparable items | $7.96 | median price of the same kind of item |
| Food | 268284458 Legacy Premium Food Storage - 24 Servings Dehydrated Elbow Macaroni -  | $140.00 | far below comparable items | $3.24 | median price of the same kind of item |
| Food | 977622618 40 Serving Chocolate Milk Pouch - 6 pack w/bucket | $140.00 | far below comparable items | $5.71 | median price of the same kind of item |
| Food | 9187315579 Marketside Fresh Sliced Deli Meat & Cheese Tray, Large | $140.00 | far below comparable items | $39.00 | comparable item: Marketside Large Cheese Taster Tray |
| Food | 364547034 Charbroil Big Easy Oil-less Turkey Fryer | $139.99 | far below comparable items | $14.12 | median price of the same kind of item |
| Food | 1889530061 PW Brown Gravy 144ct | $139.68 | far below comparable items | $2.94 | median price of the same kind of item |
| Food | 900961518 LFF Cajun Fish Fry S | $138.96 | far below comparable items | $23.32 | comparable item: Ssnng Fish Fry, 8 Oz (pack Of 12) |
| Food | 188835558 Malher Fruty Dulce Candy Snack 0.70 oz - Dulce de Frutas (Pack of 6) | $138.85 | far below comparable items | $2.48 | median per-unit price of comparable items |
| Food | 21091398 SweetLeaf Lemon Drop Liquid Stevia, 2 fl oz, (Pack of 12) | $138.41 | far below comparable items | $9.06 | median per-unit price of comparable items |
| Food | 43942024 Star Wars Assorted Fruit Flavor Candy Pieces, 0.8 oz | $138.24 | far below comparable items | $1.00 | comparable item: Galerie Candy Bags - Star Wars |
| Food | 1390510331 Splenda® No Calorie Sweetener Packets, 0.035 Oz Packets, 400/box, 6 Bo | $138.00 | far below comparable items | $9.44 | median price of the same kind of item |
| Food | 3449282482 Australian Manuka Honey 1000+ | $137.99 | far below comparable items | $64.94 | comparable item: Manuka Honey 60+ 2.2lb |
| Food | 575456301 22 Servings Freeze-Dried Strawberries Pouch - 6 pack w/bucket | $137.88 | far below comparable items | $7.45 | median price of the same kind of item |
| Food | 343829065 82ct Doritos PPW | $137.76 | far below comparable items | $49.84 | median per-unit price of comparable items |
| Food | 5431559347 Starburst Gummies Sh | $137.52 | far below comparable items | $8.01 | median per-unit price of comparable items |
| Food | 746354755 Clorets Gum 60 x 2 units - Chicles (Pack of 18) | $137.41 | far below comparable items | $7.47 | comparable item: Clorets Gum 60 x 2 units - Chicles (Pack of 1) |
| Food | 21090177 Cannone Borettane Onions In Balsamic Vin | $136.97 | far below comparable items | $5.83 | median price of the same kind of item |
| Food | 579101270 Momofuku Ssäm Sauce Spicy Korean Chili Sauce, 12 oz Bottle (Pack of 2) | $136.85 | far below comparable items | $10.58 | comparable item: Momofuku Ssäm Sauce Original Korean Chili Sauce 12 |
| Food | 622035153 Momofuku Ssäm Sauce Original Korean Chili Sauce, 12 oz Bottle (Pack of | $136.85 | far below comparable items | $10.58 | comparable item: Momofuku Ssäm Sauce Original Korean Chili Sauce 12 |
| Food | 184557450 Celestial Seasonings 40pccs Sleepy Hrb Te | $136.80 | far below comparable items | $6.67 | median price of the same kind of item |
| Food | 279359733 48 Whole Powdered Eggs Pouch - 6 pack | $136.67 | far below comparable items | $29.47 | comparable item: 48 Whole Powdered Eggs Pouch |
| Food | 355948612 McCormick Tasty Tangy Seasoning, 2 oz | $136.17 | far below comparable items | $3.87 | comparable item: McCormick Tasty Cheesy Seasoning, 1.8 oz |
| Food | 3920995668 Yoplait Foods Yoplait Stwbrr Parfait W/ Granola | $136.00 | far below comparable items | $2.89 | comparable item: Yoplait Foods Yoplait Parfait With Granola 23.44lb |
| Food | 17194707 Slim Jim Slim Jim, Original Mild, Canister, 4.5 oz. (Pack of 12) | $135.80 | far below comparable items | $72.80 | comparable item: Slim Jim Mild, 1.12 Oz. 12-Count |
| Food | 12939457334 Clean Co Non-Alcoholic Tequila Alternative 700ml Bottle - | with Premi | $134.98 | far below comparable items | $44.98 | comparable item: Clean Co Non-Alcoholic Tequila Alternative 700ml B |
| Food | 14271052506 Clean Co Non-Alcoholic Rum Alternative 700ml Bottle | with Premium Qua | $134.98 | far below comparable items | $44.98 | comparable item: Clean Co Non-Alcoholic Rum Alternative 700ml Bottl |
| Food | 876638768 Dubble Bubble 24" Gumball Machine w/ 200PCS Gumballs | $134.62 | far below comparable items | $54.80 | median per-unit price of comparable items |
| Food | 37182284 Generic Desserts On Us Laceys Macadamia & Milk C | $134.40 | far below comparable items | $7.08 | median price of the same kind of item |
| Food | 5441519949 Kraft 13z Caramels 4 | $134.10 | far below comparable items | $2.79 | comparable item: Kraft Caramels, 11 Oz. |
| Food | 170954749 Deli Component Alfredo Sauce | $132.48 | far below comparable items | $31.54 | comparable item: Sauce Alfredo, 16 Oz (pack Of 6) |
| Food | 374065775 Malher Seasoning-Saborin 0.17 oz - Sazonador (Pack of 80) | $132.22 | far below comparable items | $11.98 | comparable item: Malher Seasoning-Saborin 8.81 oz - Sazonador Sabor |
| Food | 607815930 JELLY BELLY GUMMI PET DINOSAUR 1.75oz, Case of 2 | $132.00 | far below comparable items | $1.86 | comparable item: Jelly Belly Pet Gator Gummi, 3 Oz, (pack |
| Food | 5224410927 SKITTLES GUMMIES MXD | $131.84 | far below comparable items | $7.12 | median per-unit price of comparable items |
| Food | 118962402 1/2 Pumpkin Cake Cream Cheese Filling | $131.76 | far below comparable items | $8.11 | median price of the same kind of item |
| Food | 823145892 Hemp Big Bears Gummies 50mg | $131.58 | far below comparable items | $65.79 | comparable item: Hemp Big Bears Gummies 50mg |
| Food | 2924427175 Fraser Hill Farm Happy Birthday Inflatables Bundle 3 6-ft. Cake with 4 | $131.36 | far below comparable items | $2.02 | median per-unit price of comparable items |
| Food | 172037183 30 Serving Parboiled Rice Pouch - 6 pack w/bucket | $131.34 | far below comparable items | $7.93 | median price of the same kind of item |
| Food | 941679301 Tortrix Creole Sauce Chips 6.3oz - Salsa Criolla (Pack of 2) | $131.22 | far below comparable items | $7.65 | comparable item: Tortrix Tacos Creole Sauce 6.34 oz - Salsa Criolla |
| Food | 54309156 Just Hemp Foods Seeds Hemp Toasted, 16 O | $131.20 | far below comparable items | $7.99 | comparable item: NOW Foods Toasted Hemp Seeds 12 Oz |
| Food | 616520662 Alfajor Cocunut Candy - Dulce De Coco 3.5 Oz 12 Units (Pack of 6) | $131.18 | far below comparable items | $24.16 | comparable item: Banderita Coconut Candy - Dulce De Coco 3.5 Oz 12  |
| Food | 19407314641 32 pc SKITTLES SUP TRY WM 32CT IDM | $131.00 | far below comparable items | $4.05 | median per-unit price of comparable items |
| Food | 21090274 Divina Artichoke Quarters With Piquillo | $130.89 | far below comparable items | $6.80 | median price of the same kind of item |
| Food | 14642221829 Minute Maid Aguas Frescas Lime Juice Drink Can, 16 fl oz | $130.12 | far below comparable items | $3.16 | comparable item: Minute Maid Fruit Punch Juice Drink Bottles, 16.9  |
| Food | 337486175 49 Servings Steel Cut Oats - 6 pack w/bucket | $130.00 | far below comparable items | $7.72 | median price of the same kind of item |
| Food | 15092974014 Slim Jim Monster Siz | $130.00 | far below comparable items | $31.78 | comparable item: Slim Jim® Monster Size™ Savag |
| Food | 8536723969 Fever Tree Sparkling Pink Grapefruit Soda - Mixer and Soda - Refreshin | $129.99 | far below comparable items | $24.98 | comparable item: Fever Tree Premium Tonic Water - Premium Quality M |
| Food | 721476852 Mountain High Organics Jasmine White Rice, 6 - 5 lb. Bags (6 Count) | $129.98 | far below comparable items | $5.44 | comparable item: Lundberg Family Farms White Basmati Rice - 6 ct |
| Food | 33652806 Louisiana Fish Fry Products Cajun Gift Box, 10 pc (Pack of 6) | $129.94 | far below comparable items | $5.88 | median price of the same kind of item |
| Food | 193627224 Acetaia Leonardi Condimento Balsamic Vinegar - 20 Year | $129.84 | far below comparable items | $42.98 | comparable item: Cavalli Balsamic Condimento Balsamic Vinegar, 500m |
| Food | 640606601 6 INCH WHITE CAKE LAYER | $129.65 | far below comparable items | $117.29 | comparable item: 12 INCH WHITE CAKE LAYER |
| Food | 110860640 Coffee Filter Packs Regular, 1.05 oz Filter Pack, 40/Carton | $129.47 | far below comparable items | $59.19 | comparable item: Folgers Coffee Filter Packs, Regular, 0.9 oz, 40 c |
| Food | 195765825 Puratos Chocolate Silky Smooth | $128.98 | far below comparable items | $9.22 | comparable item: Dove Silky Smooth Chocolate, 10.5 Oz. |
| Food | 187821270 Deli Component Exotic Grape Juice | $128.68 | far below comparable items | $4.31 | comparable item: Hansen's 100% Grape Juice, 64 Fl Oz |
| Food | 711535831 CHOCOLATE BTRCRME | $128.13 | far below comparable items | $3.17 | comparable item: Tcho Chocolate, 2.5 Oz |
| Food | 919159575 8 INCH WHITE CAKE LAYER | $128.03 | far below comparable items | $117.29 | comparable item: 12 INCH WHITE CAKE LAYER |
| Food | 152530897 Gsi Corporation Kate Spade Cosette Erv Tea Fade 48/19 | $128.00 | far below comparable items | $11.83 | median price of the same kind of item |
| Food | 383189928 Jelly Bean 12pc Side | $127.68 | far below comparable items | $2.67 | median per-unit price of comparable items |
| Food | 253819435 Deli Component Kit Lo Mein Vegetales Y Pollo Teriyaki | $127.57 | far below comparable items | $7.12 | median price of the same kind of item |
| Food | 153158746 White Cake Iced And Decorated | $127.43 | far below comparable items | $50.30 | comparable item: Marble Cake Iced And Decorated |
| Food | 1365060854 Nescafe 12524962 8 oz Pouch Clasico Dark Roast Instant Coffee | $126.08 | far below comparable items | $7.22 | comparable item: NESCAFE CLASICO Dark Roast Instant Coffee 7 oz. Ja |
| Food | 8553818140 Marketside Fresh Deli Sub Sandwich Tray, 6' | $126.00 | far below comparable items | $4.47 | comparable item: Marketside Turkey Ciabatta Half Sub Sandwich, 6.5  |
| Food | 21022355772 KFFKFF 2-in-1 Manual Meat Tenderizer and Jerky Slicer for Steak, Turke | $125.99 | far below comparable items | $10.40 | median price of the same kind of item |
| Food | 38056035 Enfamil Human Milk Fortifier - 0.71g Foi | $125.88 | far below comparable items | $7.95 | median price of the same kind of item |
| Food | 455074151 Deli Component Sauce Bbq Original Western | $125.68 | far below comparable items | $1.78 | comparable item: Hunt's Original BBQ Sauce, 18 oz |
| Food | 645191465 Chocolate Deluxe Buttercreme Icing | $125.41 | far below comparable items | $9.98 | comparable item: Wal-mart Bakery 1/8 Marble Cake Chocolate Whipped  |
| Food | 128722932 Pannus Cookie Sugar Trebol | $125.00 | far below comparable items | $7.59 | comparable item: SMASHMALLOW Sugar Cookie |
| Food | 5600879083 Coca-Cola Zero Sugar OREO Limited Edition Soda Pop Can, 12 fl oz | $125.00 | far below comparable items | $1.55 | comparable item: Coca-Cola Zero Sugar OREO Limited Edition Soda Pop |
| Food | 128775150 Deli Component Marinara Sauce | $124.72 | far below comparable items | $8.54 | comparable item: Scarpetta Marinara Sauce, 19.8 oz |
| Food | 29472782 Roland Greece Sliced Kalamata Olives, 6. | $124.16 | far below comparable items | $48.14 | comparable item: Roland Barche Kalamata Olives, 10.2 Oz, |
| Food | 55702760 Augason Farms Vegetable Variety Kit #10 Can 3-Pack | $123.43 | far below comparable items | $4.47 | median price of the same kind of item |
| Food | 54427504 Urbani Truffles Drsng Black Truffle Oil, | $123.39 | far below comparable items | $3.79 | comparable item: Blue Diamond Black Truffle Almonds, 5 Oz |
| Food | 867462679 Malher Full Sazon - Sazon Completa 12 Units (Pack of 40) | $122.68 | far below comparable items | $60.80 | comparable item: Malher Full Sazon - Sazon Completa 12 Units (Pack  |
| Food | 37181923 Generic Roland All Natural Sliced Mushrooms, 16 | $122.67 | far below comparable items | $3.67 | median price of the same kind of item |
| Food | 430966555 Sqwincher 23.83 Ounce Instant Powder Pack Assorted Flavors Electrolyte | $122.58 | far below comparable items | $8.97 | median price of the same kind of item |
| Food | 17196630 Weetabix Wholegrain Cereal Biscuits, 37g each, 24 count, (Pack of 12) | $122.28 | far below comparable items | $6.10 | comparable item: Weetabix Biscuits Whole Grain Cereal, Wheat Cereal |
| Food | 40771555 BUBBLE GUM DUBBLE BUBBLE PRO- BALL 72PC FLR DISP 4ASST GUM-, Case Pack | $122.22 | far below comparable items | $8.34 | comparable item: BUBBLE GUM TAPE 6FT BIG SPOOL 3 FLAVORS IN 12PC CO |
| Food | 112335499 Nido Dry Milk, Whol | $122.12 | far below comparable items | $9.40 | comparable item: Nestle Nido Fortificada Dry Milk Powder, 12.6 oz(P |
| Food | 25576973 Sqwincher Powder Pack Concentrated Activity Drink, Assorted, 32/Carton | $121.68 | far below comparable items | $17.48 | median per-unit price of comparable items |
| Food | 121300477 Bakery Component 2-6", 2-10" 2-12" White Weding Cake Lay | $121.46 | far below comparable items | $97.72 | comparable item: Bakery Component 5-inch White Cake Layer |
| Food | 40900454 Phipps Bisque 5'2" X 7'6" | $120.97 | far below comparable items | $3.92 | median price of the same kind of item |
| Food | 30901452 Sweet Home Farm Non-GMO Granola, Maple Pecan, 20.5 Oz | $120.50 | far below comparable items | $6.12 | comparable item: Sweet Home Farm Maple Pecan Granola with Real Mapl |
| Food | 37181969 Generic Roland Green Sushi Wraps, 20 Count, 1.76 | $120.34 | far below comparable items | $11.98 | median price of the same kind of item |
| Food | 970632442 Kabosu Marugoto Shibori (Kabosu Juice) - 1 bottle, 25.4 fl oz | $120.30 | far below comparable items | $62.09 | comparable item: Sudachi Marguoto Shibori (Sudachi Juice) - 1 bottl |
| Food | 29785513 Hain Celestial Group Imagine Organic Broth, 32 oz | $120.00 | far below comparable items | $6.42 | comparable item: Hain Celestial Group Imagine Organic Soup, 17.3 oz |
| Food | 475827048 24 Servings Dehydrated Elbow Macaroni - 6 pack | $120.00 | far below comparable items | $3.24 | median price of the same kind of item |
| Food | 668459284 22 Servings Freeze-Dried Strawberries Pouch - 6 pack | $120.00 | far below comparable items | $7.45 | median price of the same kind of item |
| Food | 988964421 40 Serving Chocolate Milk Pouch - 6 pack | $120.00 | far below comparable items | $5.71 | median price of the same kind of item |
| Food | 8476155405 Stirrings Simple Blood Orange Cocktail Mix 750ml Bottles - Real Juice  | $119.98 | far below comparable items | $17.99 | comparable item: Stirrings Simple Blood Orange Cocktail Mix 750ml B |
| Food | 12945965534 Clean Co Non-Alcoholic Rum Alternative 700ml Bottle | with Premium Qua | $119.98 | far below comparable items | $26.89 | comparable item: Clean Co Non-Alcoholic Rum Alternative 700ml Bottl |
| Food | 134717897 Hives & Honey 6pc6pk Opal Carton | $119.88 | far below comparable items | $79.84 | comparable item: Hives & Honey 8pc8pk Ceramic |
| Food | 460772725 Seasonal 12pcval Box W Candy | $119.76 | far below comparable items | $18.01 | comparable item: **seasonal Graduation Candy Can |
| Food | 121605219 Deli Component Lipton Ice Tea Mix | $119.40 | far below comparable items | $20.97 | comparable item: Lipton Diet Raspberry Tea Mix, 2.6 Oz, ( |
| Food | 35177015 Olive Queen Pttd 110-120ct, 1 Ga (pack O | $119.37 | far below comparable items | $6.57 | median price of the same kind of item |
| Food | 783879459 Basic Organic Vegan & Nut Milk Kit - Includes 2 Nut Milk Bags, Hemp He | $119.20 | far below comparable items | $7.08 | median price of the same kind of item |
| Food | 6865706569 NERDS CLUSTERS GUMMY | $119.00 | far below comparable items | $1.61 | median per-unit price of comparable items |
| Food | 21090344 Duff Goldman White Buttercream Icing, 3. | $118.89 | far below comparable items | $56.73 | comparable item: Duff Goldman White Buttercream Fondant, 32 oz, (Pa |
| Food | 851193163 Deli Component Ranch Dressing Spread | $118.86 | far below comparable items | $3.84 | comparable item: Sir Kensington's Dressing/Spread Buffalo Ranch 9 o |
| Food | 656832960 JELL-O Play Ocean and Jungle Cutters Kit Twin Pack, 2 - 6 oz Boxes | $118.82 | far below comparable items | $15.20 | comparable item: Jell-O Play Ocean Cutters Strawberry Gelatin Mix K |
| Food | 22557512 Erba Dolce Stevia Sweetener, 3.5 Oz, 100 | $118.80 | far below comparable items | $1.93 | comparable item: Complements Stevia Sweetener, 9.8 Oz, 12 Ct |
| Food | 148506554 Deli Component Mayo Premium Kraft | $118.52 | far below comparable items | $7.00 | median price of the same kind of item |
| Food | 29473755 Knudsen Just Cranberry Organic Juice, 32 | $118.30 | far below comparable items | $18.68 | comparable item: R.W. Knudsen Juice, Just Cranberry, 32 FL OZ (Pack |
| Food | 22557278 Ucreate Celtic Sea Salt Fine Ground Pouch, 1 Lbs | $118.29 | far below comparable items | $10.57 | comparable item: Selina Naturally Fine Ground Celtic Sea Salt, 1/2  |
| Food | 150032724 Hellmanns Ranch Dressing Hellmans | $118.02 | far below comparable items | $3.41 | comparable item: Hellmans Hellmann's Whipped Dressing |
| Food | 459277701 Raw Generation 3-Day Juice Cleanse - 18 Cold-Pressed Juices | Flash-Fr | $117.41 | far below comparable items | $6.29 | median price of the same kind of item |
| Food | 340929344 Pacific Organic Chicken Bone Broth, 32 fl oz, 12 pack | $117.26 | far below comparable items | $54.72 | median per-unit price of comparable items |
| Food | 21091397 SweetLeaf Chocolate Raspberry Liquid Stevia, 2 fl oz, (Pack of 12) | $116.74 | far below comparable items | $79.29 | median per-unit price of comparable items |
| Food | 260161532 Wafer With Milk Candy - Cono Con Cajeta (12 units) (Pack of 12) | $116.74 | far below comparable items | $26.45 | comparable item: Wafer With Milk Candy - Cono Con Cajeta (12 units) |
| Food | 620141505 30 Serving Parboiled Rice Pouch - 6 pack | $116.42 | far below comparable items | $7.93 | median price of the same kind of item |
| Food | 587830253 Urbani Truffles Drsng White Truffle Oil,55Ml (Pack Of 12) | $115.75 | far below comparable items | $8.71 | median per-unit price of comparable items |
| Food | 175566816 Bakery Component Double Chocolate Blondie | $115.50 | far below comparable items | $6.30 | comparable item: Buff Bake Cookies Double Chocolate, 1.79 Oz. |
| Food | 17194830 Elite Milk Chocolate Bars, 23ct, (Pack of 15) | $115.43 | far below comparable items | $5.70 | median price of the same kind of item |
| Food | 997192315 Raw Generation High-Protein 3-Day Cleanse | 18 Cold-Pressed Juices & S | $114.84 | far below comparable items | $6.29 | median price of the same kind of item |
| Food | 402127533 Urbani Truffles Sauce Mushrm Blk Truffle,180 Gm (Pack Of 6) | $114.51 | far below comparable items | $6.02 | median per-unit price of comparable items |
| Food | 35501262 Salsa & Sce Gftbx Banditos, 4 Pk (pack O | $114.26 | far below comparable items | $5.65 | median price of the same kind of item |
| Food | 579485636 Warrior Candy Premium Beef Jerky Traditional | $114.07 | far below comparable items | $101.64 | comparable item: Warrior Candy Premium Beef Jerky Carne Asada |
| Food | 720899806 Warrior Candy Premium Beef Jerky Orange Teriyaki | $114.07 | far below comparable items | $4.17 | comparable item: Slim Jim® Teriyaki Premium Beef Jerky 2.9 oz. Bag |
| Food | 826994040 Warrior Candy Premium Beef Jerky Sriracha | $114.07 | far below comparable items | $101.64 | comparable item: Warrior Candy Premium Beef Jerky Carne Asada |
| Food | 830720470 Warrior Candy Premium Beef Jerky Sweet & Spicy | $114.07 | far below comparable items | $4.86 | comparable item: Bridgford Sweet n Spicy Beef Jerky, 2.85 oz |
| Food | 896119008 Warrior Candy Premium Beef Jerky Whiskey | $114.07 | far below comparable items | $101.64 | comparable item: Warrior Candy Premium Beef Jerky Carne Asada |
| Food | 23527590 Woosley Bisque Runner 2'3" X 8' | $113.97 | far below comparable items | $3.92 | median price of the same kind of item |
| Food | 20114267136 Propel Protein 45ct Variety Pack | $113.91 | far below comparable items | $8.68 | median price of the same kind of item |
| Food | 1906372019 Bigelow® Green Tea Assortment, Tea Bags, 64/box, 6 Boxes/carton | $113.68 | far below comparable items | $3.52 | comparable item: (3 Boxes) Bigelow Green Tea, Tea Bags, 20 Ct |
| Food | 37181904 Generic Roland Diced Oven Roasted Tomatoes, 32 O | $113.67 | far below comparable items | $16.60 | comparable item: Roland Oven Roasted Tomatoes, 32 Oz |
| Food | 390916115 L'Oreal Frost & Design Highlights H65 Caramel 1 Each (Pack of 6) | $113.59 | far below comparable items | $6.70 | median price of the same kind of item |
| Food | 821473769 Malher Full Sazon - Sazon Completa 12 Units (Pack of 36) | $113.29 | far below comparable items | $60.80 | comparable item: Malher Full Sazon - Sazon Completa 12 Units (Pack  |
| Food | 532087968 160 Serving Chocolate Milk Bucket | $113.04 | far below comparable items | $5.71 | median price of the same kind of item |
| Food | 1595773547 Emirelli Organic Sun-Dried Calimyrna Figs | $113.01 | far below comparable items | $7.20 | comparable item: bettergoods Organic Sun-Dried Whole Figs, 8 oz |
| Food | 698371322 Urbani Truffles Drsng Black Truffle Oil,55Ml (Pack Of 12) | $113.00 | far below comparable items | $8.71 | median per-unit price of comparable items |
| Food | 585146277 Diet Pepsi Cola Soda Pop, 16.9 fl oz Bottle | $112.36 | far below comparable items | $0.79 | comparable item: Diet Pepsi Cola Soda Pop, 16.9 fl oz, 6 Pack Bottl |
| Food | 636739728 Lido Cremosa Cookies11oz - Galletas (Pack of 18) | $112.31 | far below comparable items | $11.45 | comparable item: Lido Cremosa Cookies 11 oz - Galletas |
| Food | 125088826 3OZ JELLY BEAN GRASS | $112.00 | far below comparable items | $1.82 | comparable item: Galerie Jelly Bean Blaster, 3.3 Oz. |
| Food | 145482936 12" Sugar Message Cookie | $111.72 | far below comparable items | $8.88 | comparable item: 12" Sugar Message Cookie |
| Food | 175120224 Deli Component Exotic Piña Juice | $111.72 | far below comparable items | $6.29 | median price of the same kind of item |
| Food | 791199232 Orange Crush Drink12 oz - Refresco de Naranja (Pack of 18) | $111.43 | far below comparable items | $68.99 | comparable item: Orange Crush Drink12 oz - Refresco de Naranja (Pac |
| Food | 55203424 ***ParentHRT GUMMY ASSORTMENT | $110.91 | far below comparable items | $5.60 | median price of the same kind of item |
| Food | 778713346 10 Servings Dehydrated Egg Noodles - 6 pack w/bucket | $110.00 | far below comparable items | $6.17 | median price of the same kind of item |
| Food | 903149707 49 Servings Steel Cut Oats - 6 pack | $110.00 | far below comparable items | $7.72 | median price of the same kind of item |
| Food | 22001490 Augason Farms Fruit 6 Pack | $109.99 | far below comparable items | $8.50 | comparable item: Augason Farms Beef Flavored Vegetarian M |
| Food | 592602979 Spice Select, Minced Garlic, 32 FL OZ | $109.99 | far below comparable items | $31.88 | comparable item: Spice Select Minced Garlic ‑ 8 fl oz |
| Food | 998552209 Peanut Candy - Palanqueta De Cacahuate 1.6 Oz (Pack of 12) | $109.99 | far below comparable items | $11.42 | comparable item: El Leoncito Cacahuate Peanut |
| Food | 8466250551 Stirrings Simple Margarita Cocktail Mix 750ml Bottles - Real Juice No  | $109.98 | far below comparable items | $18.08 | comparable item: Stirrings Simple Margarita Cocktail Mix 750ml Bott |
| Food | 8467403375 Stirrings Simple Cosmopolitan Cocktail Mix 750ml Bottles - Real Juice  | $109.98 | far below comparable items | $27.49 | comparable item: Stirrings Simple Cosmopolitan Cocktail Mix 750ml B |
| Food | 8468551399 Stirrings Simple Sour Cocktail Mix 750ml Bottles - Real Juice No Prese | $109.98 | far below comparable items | $59.99 | comparable item: Stirrings Simple Sour Cocktail Mix 750ml Bottles - |
| Food | 904632787 Juven Therapeutic Nutrition Drink Mix Single - Orange | $109.59 | far below comparable items | $2.63 | comparable item: Juven Therapeutic Nutrition Drink Powder, Orange,  |
| Food | 29473301 Mrs Adlers Fish Gefilte, No Salt, 24 Oz, | $109.44 | far below comparable items | $5.01 | comparable item: Mrs Adlers Fish Gefilte Bits,24Oz (Pack Of 12) |
| Food | 849990918 Malher Seasoning-Saborin 0.17 oz - Sazonador (Pack of 64) | $108.99 | far below comparable items | $9.58 | comparable item: Malher Seasoning-Saborin 8.81 oz - Sazonador Sabor |
| Food | 589282528 (Pack of 60) Seasoning, Malher Onion Salt 6 g - Sal De Cebolla | $108.89 | far below comparable items | $10.99 | comparable item: Malher Onion Salt 100g - Sal de Cebolla (Pack of 6 |
| Food | 127893417 Villa Manodori Artigianale & Dark Cherry Balsamic Vinegar, set of 2 | $108.80 | far below comparable items | $16.86 | comparable item: Lucini Italia Dark Cherry Balsamic Artisan Vinegar |
| Food | 629632820 Warrior Candy Premium Bacon Jerky Western BBQ | $108.71 | far below comparable items | $101.64 | comparable item: Warrior Candy Premium Beef Jerky Carne Asada |
| Food | 299710817 CANDY ICEE SPRAY OR SQUEEZE IN 2 ASST 2 FLAVORS 72 PC FLR DSPLY, Case  | $108.69 | far below comparable items | $18.75 | median per-unit price of comparable items |
| Food | 760296598 Chicks Gum - Chicles Chicks 60 x 4 Pastillas (Pack of 32) | $108.63 | far below comparable items | $84.56 | comparable item: Chicks Gum - Chicles Chicks 60 x 4 Pastillas (Pack |
| Food | 8171222202 Owen’s Craft Mixers Live Nation Exclusive Cherry Lemonade | $108.56 | far below comparable items | $49.98 | comparable item: Owen’s Craft Mixers Live Nation Exclusive Cherry L |
| Food | 386827637 Ziyad Tahini,1Gl (Pack Of 4) | $108.45 | far below comparable items | $7.87 | comparable item: Tahini |
| Food | 153463263 Cavalier Milk Choco | $108.44 | far below comparable items | $39.36 | comparable item: Barebells Choco Milk 325ml 12-pack |
| Food | 34480343 Buff Bake, Cookies Peanut Butter Cup, 1.79 Oz, Pack Of 8 | $108.00 | far below comparable items | $8.48 | comparable item: Keebler Chips Deluxe Peanut Butter Cup Cookies 11. |
| Food | 55292813 Augason Farms Corn Chowder Soup Mix 6 Ga | $107.92 | far below comparable items | $9.30 | comparable item: Augason Farms Cheesy Broccoli Soup Mix 1 |
| Food | 34480348 Buff Bake, Cookies Double Chocolate, 1.79 Oz, Pack Of 8 | $107.90 | far below comparable items | $50.40 | comparable item: Buff Bake Cookies Double Chocolate, 1.79 Oz. |
| Food | 43942018 Disney Frozen Assorted Fruit Flavor Candy Pieces, 0.8 oz | $107.85 | far below comparable items | $3.86 | comparable item: Galerie Disney Finding Dory Candy |
| Food | 818865617 Thai Kitchen Sweet Red Chili Dipping & All-Purpose Sauce, 6.57 Fz | $107.84 | far below comparable items | $3.56 | comparable item: Thai Kitchen Sweet Red Chili Dipping & All-Purpose |
| Food | 17338788 More Than Gourmet Classic Roasted Lamb Stock, 1.5 oz (Pack of 4) | $107.76 | far below comparable items | $15.16 | comparable item: More Than Gourmet Classic Chicken Stock, 1.5 oz (P |
| Food | 660638263 Wholesome Sweeteners Molasses Blackstrap Org F,16Oz (Pack Of 12) | $107.76 | far below comparable items | $72.48 | comparable item: Sweeteners Molasses, Blackstrap Organic, |
| Food | 1570211621 NR24-Sea Salt+Berry | $107.52 | far below comparable items | $8.98 | median price of the same kind of item |
| Food | 51258890 Freshness Guaranteed Walmart Chocolate Cupcakes | $107.50 | far below comparable items | $6.88 | comparable item: Freshness Guaranteed Cupcakes Chocolate 24ct |
| Food | 5157407434 36ct Lil Puffs Strw | $107.28 | far below comparable items | $21.88 | median per-unit price of comparable items |
| Food | 55292815 Augason Farms Cheesy Broccoli Rice 6 Gal | $107.22 | far below comparable items | $9.30 | comparable item: Augason Farms Cheesy Broccoli Soup Mix 1 |
| Food | 620745628 Hunts Sauce Alfredo Rtufrozen | $107.22 | far below comparable items | $2.53 | comparable item: Hunts Family Favorites Pizza Sauce |
| Food | 43776208 Office Snax Minneola Farms Maple Oatmeal Bowl | $107.13 | far below comparable items | $7.89 | median price of the same kind of item |
| Food | 427716433 Kettlez Fuego Potato Chips, Chili And Lime Artificially Flavored Chips | $107.06 | far below comparable items | $5.59 | comparable item: Ruffles Potato Chips Lime & Jalapeno Flavored 8 Ou |
| Food | 29472792 Roland Hearts Of Palm, 28 Oz, (pack Of 1 | $106.97 | far below comparable items | $4.14 | comparable item: Roland Organic Hearts Of Palm, 28 Oz, (p |
| Food | 931814414 Jell-O Instant Sugar-Free Fat-Free Chocolate Pudding & Pie Filling, 2  | $106.70 | far below comparable items | $7.83 | comparable item: Jell-O Instant Sugar-Free Fat-Free Chocolate Puddi |
| Food | 312977959 (Pack of 36) Seasoning, Malher Garlic Salt 0.21 oz - Sazonador Sal De  | $106.64 | far below comparable items | $6.54 | comparable item: Malher Garlic Salt 100g - Sal de Ajo (Pack of 6) |
| Food | 14279518884 Clean Co Non-Alcoholic Vodka Alternative 700ml Bottle | with Premium Q | $105.98 | far below comparable items | $74.98 | median per-unit price of comparable items |
| Food | 361522604 Clorets Gum 60 x 2 units - Chicles (Pack of 32) | $105.70 | far below comparable items | $7.47 | comparable item: Clorets Gum 60 x 2 units - Chicles (Pack of 1) |
| Food | 367449473 Mountain High Organics Certified Organic Green Lentils, 6 - 5 lb. Bags | $105.66 | far below comparable items | $6.87 | median price of the same kind of item |
| Food | 508933037 Gold Medal Wondra Quick Mixing All-Purpose Flour, 32 Oz | $105.59 | far below comparable items | $9.91 | comparable item: Gold Medal Wondra Quick Mixing, All-Purpose Flour, |
| Food | 101955623 Wholesome Sweetener | $105.15 | far below comparable items | $38.53 | comparable item: Wholesome Sweetener |
| Food | 537959479 Dry Sparkling Soda, Blood Orange, 12 Fl Oz | $105.01 | far below comparable items | $6.72 | comparable item: DRY Blood Orange Soda, 4 count, (Pack of 6) |
| Food | 27617653 Cool Fruits Fruit Juice Freezers, 14 Fl | $105.00 | far below comparable items | $1.04 | median per-unit price of comparable items |
| Food | 33655465 D.L. Jardine's Three Compadres Sampler Dip Set, (Pack of 6) | $105.00 | far below comparable items | $4.97 | median price of the same kind of item |
| Food | 268838830 Michael Foods Bett/egg Non-cho99% 15/2# | $105.00 | far below comparable items | $9.38 | median per-unit price of comparable items |
| Food | 55292818 Augason Farms Creamy Potato Soup Mix 6 G | $104.98 | far below comparable items | $7.67 | median price of the same kind of item |
| Food | 36760946 Cherries Maraschino Wo St, 1 Ga (pack Of | $104.74 | far below comparable items | $7.33 | median price of the same kind of item |
| Food | 8467316719 Stirrings Simple Blood Orange Cocktail Mix 750ml Bottles - Real Juice  | $104.70 | far below comparable items | $17.99 | comparable item: Stirrings Simple Blood Orange Cocktail Mix 750ml B |
| Food | 35500714 Peanut Butter Creamy Org, 16 Oz (pack Of | $104.57 | far below comparable items | $2.52 | comparable item: Jif Creamy Peanut Butter, 16 oz (Pack of 4) |
| Food | 36483339 Shasha Co. Original Ginger Snap Cookies, | $104.45 | far below comparable items | $2.77 | comparable item: Dr. Lucy's Cookies Ginger Snap, 1.25 Oz, Pack Of 2 |
| Food | 36483343 Shasha Co. Spelt Ginger Snap Cookies, 12 | $104.45 | far below comparable items | $2.77 | comparable item: Dr. Lucy's Cookies Ginger Snap, 1.25 Oz, Pack Of 2 |
| Food | 264653933 Sofrito Montero Ajo Molido Montero, Paila | $104.00 | far below comparable items | $60.00 | comparable item: Sofrito Montero 100% Natural, Paila |
| Food | 161991328 Kashi Cereal Berry | $103.94 | far below comparable items | $65.88 | comparable item: Kashi Berry Blossoms Cereal, 10.5 oz (Pack of 12) |
| Food | 47335513 Roland Barchetta Cut Kalamata Olive Halv | $103.64 | far below comparable items | $41.42 | comparable item: Roland Kalamata Oilves, 6.7 Oz, (pack Of |
| Food | 916152229 Chicks Gum - Chicles Chicks 60 x 4 Pastillas (Pack of 30) | $103.60 | far below comparable items | $84.56 | comparable item: Chicks Gum - Chicles Chicks 60 x 4 Pastillas (Pack |
| Food | 16207609671 Hostess Summer Singl | $102.96 | far below comparable items | $3.48 | median price of the same kind of item |
| Food | 51233455 Rockin' Rider Sprinkles Stable Unicorn | $102.95 | far below comparable items | $1.70 | comparable item: Wilton Sprinkles Unicorn Mix, 2.12 oz. |
| Food | 55203547 Lindt Lindor Assorted Milk Chocolate Truffle Hearts, 12 Count | $102.92 | far below comparable items | $13.37 | median per-unit price of comparable items |
| Food | 44014032 Mussel Wtr Slt Added, 9 Oz (pack Of 24) | $102.51 | far below comparable items | $138.24 | median per-unit price of comparable items |
| Food | 44883409 Jolly Rancher 80pchrshy Jly Rnchr | $102.40 | far below comparable items | $5.53 | median price of the same kind of item |
| Food | 651485662 UtyMax Cranberry Drink Mix - NNIUTYMAX | $102.29 | far below comparable items | $5.49 | median price of the same kind of item |
| Food | 750367117 Suja Organic 3 Day Juice Cleanse, 21 Juices + 3 Juice Shots | $102.24 | far below comparable items | $6.29 | median price of the same kind of item |
| Food | 51866527 Lindor Lindor Assorted Chocolate Truffles | $101.92 | far below comparable items | $13.25 | comparable item: Lindt Lindor Assorted Chocolate Truffles |
| Food | 43321510 Sqwincher 23.83 Ounce Powder Pack Instant Powder Concentrate Packet As | $101.88 | far below comparable items | $8.97 | median price of the same kind of item |
| Food | 47885449 Golden State Fruit The Classic Deluxe Fruit, Cheese, and Nuts Basket G | $101.25 | far below comparable items | $63.66 | comparable item: Golden State Fruit Classic Deluxe Christmas Fruit  |
| Food | 102763019 Deli Component Lasagna Cheese | $101.23 | far below comparable items | $1.83 | comparable item: Hamburger Helper Four Cheese Lasagna 10.3 oz |
| Food | 457661620 Oreo Crumbs | $100.46 | far below comparable items | $12.03 | comparable item: Paskesz Pretzel Crumbs |
| Food | 37181879 Generic Roland Pedro Ximenez Vinegar Reduction, | $100.26 | far below comparable items | $15.53 | comparable item: Roland Wine Reduction, Pedro Ximenez, 8.8 Oz |
| Food | 47234867 (24 Cups) Libby's Cut Green Beans With Sea Salt, 4 Oz -$0.11/Oz | $100.00 | far below comparable items | $15.12 | comparable item: Libby's Cut Green Beans Lightly Seasoned With Sea  |
| Food | 100901128 Hypermart Vegetable Rice | $99.99 | far below comparable items | $47.29 | comparable item: Mrs. Leeper's Rice Vegetable Twists, 12 oz (Pack o |
| Food | 331988114 Suja Organic Juice Immunity Shots Variety Pack, 2 oz 30 ct | $99.99 | far below comparable items | $9.29 | median per-unit price of comparable items |
| Food | 368772467 Spicewalla Kitchen Essentials Spices and Seasonings Set, 18 Spices Gif | $99.99 | far below comparable items | $1.34 | median per-unit price of comparable items |
| Food | 425888328 Suja Organic Juice Immunity Rebound Shot 2oz, 30 Count | $99.99 | far below comparable items | $9.29 | median per-unit price of comparable items |
| Food | 555026806 FreshJax Complete Premium Organic Spices Kit | 25 Organic Gourmet Sing | $99.99 | far below comparable items | $2.12 | median per-unit price of comparable items |
| Food | 648053826 Theo Organic 45% Milk Chocolate Hazelnut Crisp 3 oz | $99.99 | far below comparable items | $3.19 | comparable item: Theo - Organic Pure Milk 45% Milk Chocolate Bar, 3 |
| Food | 860966826 Spiral Sliced Ham | $99.99 | far below comparable items | $45.37 | comparable item: Spiral Sliced Country Ham Gift |
| Food | 14258874297 Clean Co Non-Alcoholic Tequila Alternative 700ml Bottle - | with Premi | $99.98 | far below comparable items | $41.82 | comparable item: Clean Co Non-Alcoholic Tequila Alternative 700ml B |
| Food | 14260559958 Clean Co Non-Alcoholic Rum Alternative 700ml Bottle | with Premium Qua | $99.98 | far below comparable items | $44.98 | comparable item: Clean Co Non-Alcoholic Rum Alternative 700ml Bottl |
| Food | 14271052789 Clean Co Non-Alcoholic Tequila Alternative 700ml Bottle - | with Premi | $99.98 | far below comparable items | $41.82 | comparable item: Clean Co Non-Alcoholic Tequila Alternative 700ml B |
| Food | 14275858565 Clean Co Non-Alcoholic Vodka Alternative 700ml Bottle | with Premium Q | $99.98 | far below comparable items | $44.98 | comparable item: Clean Co Non-Alcoholic Vodka Alternative 700ml Bot |
| Food | 14275858575 Clean Co Non-Alcoholic Rum Alternative 700ml Bottle | with Premium Qua | $99.98 | far below comparable items | $44.98 | comparable item: Clean Co Non-Alcoholic Rum Alternative 700ml Bottl |
| Food | 14301315343 Clean Co Non-Alcoholic Rum Alternative 700ml Bottle | with Premium Qua | $99.98 | far below comparable items | $44.98 | comparable item: Clean Co Non-Alcoholic Rum Alternative 700ml Bottl |
| Food | 734458543 Nestle®, NES25485CT, Rich Chocolate Hot Cocoa Packets, 6 / Carton | $99.90 | far below comparable items | $10.99 | comparable item: Nestle Hot Cocoa Mix, Rich Chocolate Hot Cocoa, Si |
| Food | 117369619 Clorets Gum 60 x 2 units - Chicles (Pack of 12) | $99.84 | far below comparable items | $7.47 | comparable item: Clorets Gum 60 x 2 units - Chicles (Pack of 1) |
| Food | 8469319378 Stirrings Simple Sour Cocktail Mix 750ml Bottles - Real Juice No Prese | $99.71 | far below comparable items | $59.99 | comparable item: Stirrings Simple Sour Cocktail Mix 750ml Bottles - |
| Food | 37181796 Generic Cherries Tart Dried, 5 Lb (pack Of 1) | $99.29 | far below comparable items | $51.50 | comparable item: Hoosier Hill Farm Dried Tart Cherries, 2 lbs |
| Food | 31219552 Mr. Jelly Belly Jelly Bean Machine with Jelly Beans, 1 oz, (Pack of 6) | $99.05 | far below comparable items | $4.67 | comparable item: Jelly Belly Bean Boozled Jelly Beans, 1.9 Oz. |
| Food | 105234338 Deli Component Sazon Tu Gusto | $99.00 | far below comparable items | $53.27 | comparable item: Deli Component Sazon Accent Original |
| Food | 25576477 Gatorade G Drink Mix, Glacier Freeze, 21 Oz, 1 Count | $98.78 | far below comparable items | $3.24 | comparable item: Gatorade Thirst Quencher Drink Mix, Frost Glacier  |
| Food | 54370161 Candy Crate Mega Holiday Nostalgic Candy Gift Tower, Red | $98.51 | far below comparable items | $48.75 | comparable item: Candy Crate Holiday Chalkboard Nostalgic Candy Gif |
| Food | 34480344 Buff Bake, Cookies Snickerdoodle, 1.79 Oz, Pack Of 8 | $98.31 | far below comparable items | $12.82 | comparable item: Enjoy Life Snickerdoodle Cookies, 1 oz (Pack of 24 |
| Food | 1722558862 Nutri Snacks Keto Granola, Low Carb and Ready to Use, 10.5 oz. Reseala | $98.22 | far below comparable items | $6.01 | median per-unit price of comparable items |
| Food | 152920392 Dawn Caramel Flaky Roll | $98.21 | far below comparable items | $19.98 | comparable item: Dawn 7"chocolate Caramel |
| Food | 161831153 Yoplait Foods Yoplait Smoothie Pro Tropical | $98.00 | far below comparable items | $9.03 | median price of the same kind of item |
| Food | 633366220 Watkins Caramel Flavor 1 Gallon (Shelf Stable Ambient, Liquid, Plastic | $97.98 | far below comparable items | $50.16 | median per-unit price of comparable items |
| Food | 37181968 Generic Roland Orange Sushi Wraps, 20 Count, 1.7 | $97.95 | far below comparable items | $11.98 | median price of the same kind of item |
| Food | 54427514 Urbani Truffles Sauce Tomato & Truffle, 180 GM (Pack of 6) | $97.76 | far below comparable items | $6.93 | comparable item: Sauce Tomato & Truffle, 180 Gm (pack Of |
| Food | 691495139 Pop-Ice Freezer Pops, Tropical Flavors, 1.5 Fl Oz, 80 Ct | $97.68 | far below comparable items | $4.98 | comparable item: Pop-Ice Freezer Pops, Tropical Flavors, 1.5 Fl Oz, |
| Food | 22389397 Betty Lous Powdereed Peanut Butter, Just | $97.08 | far below comparable items | $7.09 | median price of the same kind of item |
| Food | 50849963 Hard Candy Womens Prescription Glassees, HC31 DBLUE Dark Blue/Pattern | $97.00 | far below comparable items | $68.00 | comparable item: Hard Candy Womens Prescription Glassees, HC30 BWN  |
| Food | 50849965 Hard Candy Womens Prescription Glassees, HC32 BWN Brown/Pattern | $97.00 | far below comparable items | $68.00 | comparable item: Hard Candy Womens Prescription Glassees, HC30 BWN  |
| Food | 50849969 Hard Candy Womens Prescription Glassees, HC28 RED Red/Pattern | $97.00 | far below comparable items | $68.00 | comparable item: Hard Candy Womens Prescription Glassees, HC30 BWN  |
| Food | 50849973 Hard Candy Womens Prescription Glassees, HC29 DPUR Dark Purple/Pattern | $97.00 | far below comparable items | $68.00 | comparable item: Hard Candy Womens Prescription Glassees, HC30 BWN  |
| Food | 141211483 Pillsbury Baking Galleta 12" Chocolate Chip | $97.00 | far below comparable items | $36.44 | comparable item: Wow Baking Chocolate Chip, 2.75 Oz, Pack Of 12 |
| Food | 140873568 Bakery Brand Chocolate Heart In Pan W/dome | $96.98 | far below comparable items | $8.82 | median price of the same kind of item |
| Food | 12941655404 Clean Co Non-Alcoholic Tequila Alternative 700ml Bottle - | with Premi | $96.98 | far below comparable items | $44.98 | comparable item: Clean Co Non-Alcoholic Tequila Alternative 700ml B |
| Food | 14248873386 Clean Co Non-Alcoholic Rum Alternative 700ml Bottle | with Premium Qua | $96.98 | far below comparable items | $44.98 | comparable item: Clean Co Non-Alcoholic Rum Alternative 700ml Bottl |
| Food | 33655309 Castillo de Pinar Tomato Basil Spicy Peri-Peri Finishing Dressing, 5.1 | $96.96 | far below comparable items | $8.62 | median per-unit price of comparable items |
| Food | 1878624969 Splenda No Calorie Sweetener Packets - Packet - 0.035 Oz (1 G) - Artif | $96.65 | far below comparable items | $9.44 | median price of the same kind of item |
| Food | 25523268 Gatorade G Drink Mix, Orange, 21 Oz, 1 Count | $96.40 | far below comparable items | $4.70 | comparable item: Electromax Orange Drink Mix, 21.3 oz |
| Food | 25523290 Gatorade G Series Perform Lemon-Lime Sports Drink Powder, 21 oz | $96.40 | far below comparable items | $2.80 | comparable item: Gatorade G Series Perform Lemon-Lime Sports Drink  |
| Food | 27048743 Gatorade G Drink Mix, Riptide Rush, 21 Oz, 1 Count | $96.40 | far below comparable items | $1.50 | comparable item: Gatorade Frost Thirst Quencher Sports Drink, Ripti |
| Food | 27051992 Gatorade G Drink Mix, Fruit Punch, 21 Oz, 1 Count | $96.40 | far below comparable items | $3.01 | comparable item: Tang Fruit Punch Drink Mix, 18 Oz. |
| Food | 14609466677 Gold Peak Zero Sugar Raspberry Iced Tea Bottle, 18.5 fl oz | $96.15 | far below comparable items | $1.81 | median per-unit price of comparable items |
| Food | 15555814673 Post Pebbles & Puffs | $96.00 | far below comparable items | $3.98 | comparable item: Cheetos Puffs Family Size, 20.5 Oz. |
| Food | 491501246 Almas Gheimeh Bademjoon Stew (Gheimeh Stew with Eggplant) - Pack of 12 | $95.88 | far below comparable items | $5.76 | median price of the same kind of item |
| Food | 743128972 Almas Gheimeh Stew - Pack of 12 cans | $95.88 | far below comparable items | $5.76 | median price of the same kind of item |
| Food | 26632893 Fondant & Gum Paste Decorating Kit | $95.80 | far below comparable items | $10.99 | comparable item: Fondant Gum Paste Mold |
| Food | 27617715 Roland Coarse Cut Artichoke Hearts, 88 O | $95.66 | far below comparable items | $29.30 | comparable item: Mezzetta Marinated Artichoke Hearts, 6.5 |
| Food | 54371776 Ziyad Meat Luncheon Chicken & Beef, 12 O | $95.36 | far below comparable items | $2.67 | comparable item: Shahia Luncheon Meat, Beef & Chicken, 12 Oz |
| Food | 757829853 Tropiking Aloe Vera Drink 16.9 oz - Bebida de Savila (Pack of 24) | $95.28 | far below comparable items | $7.72 | median price of the same kind of item |
| Food | 166995125 Farm Rich Food Uniced 1/2 Sheet Chocolate Jwa | $95.00 | far below comparable items | $80.00 | comparable item: Farm Rich Food Bettercreme Chocolate Pw |
| Food | 169845768 Deli Component Soy Sauce La Choy | $95.00 | far below comparable items | $6.38 | median price of the same kind of item |
| Food | 8449558231 Stirrings Simple Mule Cocktail Mix 750ml Bottles - Real Juice No Prese | $94.99 | far below comparable items | $39.98 | comparable item: Stirrings Simple Mule Cocktail Mix 750ml Bottles - |
| Food | 8454122855 Stirrings Simple Bloody Mary Cocktail Mix 750ml Bottles - Real Juice N | $94.99 | far below comparable items | $61.99 | comparable item: Stirrings Simple Bloody Mary Cocktail Mix 750ml Bo |
| Food | 8468551398 Stirrings Simple Paloma Cocktail Mix 750ml Bottles - Real Juice No Pre | $94.99 | far below comparable items | $27.99 | comparable item: Stirrings Simple Paloma Cocktail Mix 750ml Bottles |
| Food | 128268818 Alpineaire 7 Day Meal Kit (14 Pouches) | $94.95 | far below comparable items | $7.34 | median price of the same kind of item |
| Food | 910039274 Larabar Coconut Kale & Cacao Organic Snack, 1.6 Oz | $94.66 | far below comparable items | $1.76 | comparable item: Larabar Organic with Superfoods Coconut Kale Cacao |
| Food | 973433663 AFTERSHOCKS POPPING CANDY 1.06OZ, Case of 2 | $94.43 | far below comparable items | $1.25 | median per-unit price of comparable items |
| Food | 46249864 Hawaiian Host Nut Macdma Onion Grlc, 4.5 Oz (pack Of 1 | $94.29 | far below comparable items | $5.89 | comparable item: Hawaiian Host Nut Macdma Dry Rstd Salt, 4.5 Oz (pa |
| Food | 54308642 Bulldog Vegetable & Fruit Sauce, 16.6 fl oz, (Pack of 10) | $94.26 | far below comparable items | $4.74 | median price of the same kind of item |
| Food | 901529423 Clorets Gum 60 x 2 units - Chicles (Pack of 28) | $94.10 | far below comparable items | $7.47 | comparable item: Clorets Gum 60 x 2 units - Chicles (Pack of 1) |
| Food | 141671946 Deli Component Sauce Hunt Hickory | $93.98 | far below comparable items | $17.88 | comparable item: Deli Component Sauce Hunt Hickory |
| Food | 911464843 Deli Component Pork Carnitas No Sauce | $93.98 | far below comparable items | $8.42 | comparable item: Isadora Pork Carnitas 8.8 oz |
| Food | 579495237 Native Harvest Expeller Pressed Non-GMO Olive/Canola Oil Blend, 2 Lite | $93.64 | far above the same kind of item | $9.49 | median price of the same kind of item |
| Food | 46265243 Augason Farms Patriot Pantry Emergency Instant Coffee Kit, 14 pc | $93.58 | far below comparable items | $8.77 | median price of the same kind of item |
| Food | 37181865 Generic Cat Cora's Kitchen Herbal Tea With Saffr | $93.43 | far below comparable items | $7.05 | median price of the same kind of item |
| Food | 22172344 International Cheese Affair | $93.33 | far below comparable items | $4.63 | median price of the same kind of item |
| Food | 948510236 Pirate Brands Booty Puffs, Aged White Cheddar, 12/.5 Oz, Pack Of 12 | $93.33 | far below comparable items | $34.02 | comparable item: Pirate Brands Booty Puffs - Aged White Cheddar , 6 |
| Food | 830358489 3D Semi Solid Chocolate Turkey - Large | $93.04 | far below comparable items | $44.30 | comparable item: 3D Solid Chocolate Small Turkey - 5 pc. |
| Food | 8454072877 Stirrings Simple Old Fashioned Cocktail Mix 750ml Bottles - Real Juice | $92.99 | far below comparable items | $59.99 | comparable item: Stirrings Simple Old Fashioned Cocktail Mix 750ml  |
| Food | 37185029 Chef's Banquet 150 Serving Mixed Tropica | $92.86 | far below comparable items | $1.89 | median price of the same kind of item |
| Food | 114651622 Puratos Shavings Chocolate- En | $92.86 | far below comparable items | $8.82 | median price of the same kind of item |
| Food | 197424530 Malher Chicken Bouillon 0.42 oz - Consome de Pollo (Pack of 32) | $92.03 | far below comparable items | $25.69 | comparable item: (Pack of 1) Malher Chicken Bouillon 8 oz - Consome |
| Food | 24182516 Jardines Sauce Sampler, 3 Count, 1 Count | $92.00 | far below comparable items | $5.98 | comparable item: Heinz 4 Flavor BBQ Sauce Sampler Pack, 4 ct Pack |
| Food | 8470323652 Stirrings Simple 5 Calorie Margarita Cocktail Mix 750ml Bottles - Real | $91.99 | far below comparable items | $39.98 | comparable item: Stirrings Simple 5 Calorie Margarita Cocktail Mix  |
| Food | 25522715 Gatorade G Series Perform Riptide Rush Sports Drink Powder, 50.9 oz | $91.91 | far below comparable items | $6.78 | comparable item: Gatorade G Series Perform Lemon-Lime Sports Drink  |
| Food | 777047586 Malher Suave Rico Seasoning 0.4 oz - Sazonador (Pack of 40) | $91.73 | far below comparable items | $14.09 | comparable item: Malher Seasoning-Saborin 8.81 oz - Sazonador Sabor |
| Food | 320353072 Don Julio Low-Sodium Chicken Bouillon With Parsley - Consome de Pollo  | $91.64 | far below comparable items | $21.87 | comparable item: Don Julio Low-Sodium Chicken Bouillon With Parsley |
| Food | 27617807 Spectrum Organic Butter Flavor Shortening, 24 oz, (Pack of 12) | $91.11 | far below comparable items | $87.03 | comparable item: Spectrum Organic All Vegetable Shortening, 24 oz ( |
| Food | 27617694 Pirate's Booty Baked Aged White Cheddar, Rice and Corn Puffs, 0.5 oz,  | $90.99 | far below comparable items | $24.24 | comparable item: Pirate's Booty Aged White Cheddar Rice and Corn Pu |
| Food | 55444716 Amy's, Vegetarian Frozen Entrees, (Pack of 12), Variety of Options to  | $90.89 | far below comparable items | $5.99 | median price of the same kind of item |
| Food | 54309017 Gianotti Sauce Pasta Meat, 26 Oz (pack O | $90.59 | far below comparable items | $7.75 | comparable item: Sauce Pasta, 32 Oz (pack Of 6) |
| Food | 22557434 Ener G Crackers, Wheat Free, Gluten Free | $90.44 | far below comparable items | $34.13 | comparable item: Ener G Pretzels, Wheat Free, Gluten Free |
| Food | 38453311 Nescafé Alegria Instant Coffee 4.05 oz. Box | $90.14 | far below comparable items | $11.41 | comparable item: Nescaf? Instant Coffee, Taster's Choice, 3.7 Oz |
| Food | 37182012 Generic Funnibonz Sweet & Tangy Mustard Barbeque | $90.00 | far below comparable items | $56.78 | comparable item: East Shore Specialty Foods Sweet and Tangy Mustard |
| Food | 276597327 10 Servings Dehydrated Egg Noodles - 6 pack | $90.00 | far below comparable items | $6.17 | median price of the same kind of item |
| Food | 55427151 Amy's, Vegetarian Frozen Entrees, (Pack of 12), Variety of Options to  | $89.99 | far below comparable items | $5.99 | median price of the same kind of item |
| Food | 55427154 Amy's, Vegetarian Frozen Entrees, (Pack of 12), Variety of Options to  | $89.99 | far below comparable items | $5.99 | median price of the same kind of item |
| Food | 55444718 Amy's, Vegetarian Frozen Entrees, (Pack of 12), Variety of Options to  | $89.99 | far below comparable items | $5.99 | median price of the same kind of item |
| Food | 8466300511 Stirrings Simple Paloma Cocktail Mix 750ml Bottles - Real Juice No Pre | $89.98 | far below comparable items | $27.99 | comparable item: Stirrings Simple Paloma Cocktail Mix 750ml Bottles |
| Food | 151347862 Deli Component Teriyaki Sauce La Choy | $89.97 | far below comparable items | $4.42 | comparable item: Sky Valley Teriyaki Sauce, 15 Oz |
| Food | 192352102 Golden State Fruit Enjoy and Share Snacking Deluxe 7 Box Tower | $89.95 | far below comparable items | $8.48 | median price of the same kind of item |
| Food | 55203418 Tin Can with Candy Gift Set, 3 pc | $89.92 | far below comparable items | $1.41 | comparable item: Alder Creek Monster Mash Assorted Candy Tin Gift S |
| Food | 111902105 Deli Component Spaguetti Sauce Heinz | $89.88 | far below comparable items | $7.19 | median price of the same kind of item |
| Food | 10688500361 PEEPS SLP&HDBD ASMT | $89.88 | far below comparable items | $1.86 | median price of the same kind of item |
| Food | 331721520 Malher Onion Salt 0.21 oz - Sazonador Sal de Cebolla (Pack of 48) | $89.76 | far below comparable items | $8.73 | comparable item: Malher Onion Salt 100g - Sal de Cebolla (Pack of 6 |
| Food | 37181886 Generic Goldbaum's Wonder Meals Bone In Chicken | $89.66 | far below comparable items | $5.15 | median price of the same kind of item |
| Food | 100174199 Message Brownie | $89.64 | far below comparable items | $7.10 | median price of the same kind of item |
| Food | 165541600 9"message Cookie- Chocolate Chip Cookie | $89.64 | far below comparable items | $58.56 | comparable item: Heart Chocolate Chip Message Cookie 12ct |
| Food | 47232596 Bernstein's Creamy Caesar Dressing 14 Fl Oz Plastic Bottle | $89.56 | far below comparable items | $6.50 | comparable item: Bernsteins Creamy Caesar Dressing 14 Fl Oz Plastic |
| Food | 23809771 Grandmothers Mincemeat Pie Filling, 28 O | $89.31 | far below comparable items | $17.32 | comparable item: Mix Pie Filling Strwbrry, 3.5 Oz (pack |
| Food | 12929913353 Clean Co Non-Alcoholic Rum Alternative 700ml Bottle | with Premium Qua | $88.98 | far below comparable items | $26.89 | comparable item: Clean Co Non-Alcoholic Rum Alternative 700ml Bottl |
| Food | 154994516 Cake Mate Sprinkles Chocolate, 2.5 OZ | $88.84 | far below comparable items | $5.20 | comparable item: bettergoods Chocolate Sprinkles, 2.5 oz |
| Food | 46264905 Sauce Cream & Truffle, 180 Gm (pack Of 1 | $88.62 | far below comparable items | $8.67 | comparable item: Urbani Truffles Sauce Cream & Truffle, 180 GM (Pac |
| Food | 926223199 Maxwell House Instant Coffee Single Serve, 500 ct Casepack, 6 oz Bags | $88.62 | far below comparable items | $8.77 | median price of the same kind of item |
| Food | 196084528 Apple & Eve Cookie Monster's Orange Tangerine 100% Juice, 4.23 fl oz,  | $88.46 | far below comparable items | $32.16 | comparable item: Apple & Eve Sesame Street Cookie Monster's Orange  |
| Food | 974491707 Crisco Professional Heavy Duty Fry Trans Fat Free Shortening 35lbs (PA | $88.37 | far below comparable items | $279.05 | median per-unit price of comparable items |
| Food | 258000593 Malher Chicken Rice Soup 2.1 oz - Sopa de Pollo con Arroz (Pack of 12) | $88.31 | far below comparable items | $39.99 | comparable item: Malher Chicken - Pasta Soup 1.07 oz - Sopa De Poll |
| Food | 792776714 Green Mountain Naturals Hot Apple Cider, K-Cup Portion Pack for Keurig | $88.03 | far below comparable items | $51.76 | comparable item: Green Mountain Naturals Hot Apple Cider K-Cup Pods |
| Food | 37406689 Sunpentown Multi-Functional Automatic Soymilk Maker, White | $88.00 | far below comparable items | $7.26 | median price of the same kind of item |
| Food | 177226459 Lamb Weston Potato Country Syle Wedge | $88.00 | far below comparable items | $3.39 | median price of the same kind of item |
| Food | 742093510 Wal-mart Bakery White Buttercreme Mbc Icing | $88.00 | far below comparable items | $7.00 | comparable item: Wal-mart Bakery 1/8 White Cake White Whipped Icing |
| Food | 21090587 Glutino Chocolate Covered Vanilla Wafers, 4.6 Ounce -- 12 per case. | $87.84 | far below comparable items | $6.19 | comparable item: Glutino Wafer Cookie Vanilla Milk Chocolate Covere |
| Food | 13517911597 Penn's Cooked Country Ham, 14-21 lbs. | $87.84 | far below comparable items | $3.12 | comparable item: Plumrose 4x6 Cooked Ham |
| Food | 36760982 Roland Pate With Orange Liqueur, 2.8 Oz, | $87.43 | far below comparable items | $1.67 | median per-unit price of comparable items |
| Food | 5111466340 PUFFS 32PC SK | $87.04 | far below comparable items | $19.45 | median per-unit price of comparable items |
| Food | 816580340 Divina Castelvetrano Olives - Pitted - 2 Ponds (Case of 4) | $86.99 | far below comparable items | $12.99 | comparable item: Divina Castelvetrano Olives, Pitted, 4.2 Oz. (Case |
| Food | 22557473 Cool Fruits Grape And Cherry Freezer Pop | $86.68 | far below comparable items | $8.25 | median price of the same kind of item |
| Food | 44013982 Sable & Rosenfeld Pastry Party Cup, 64PC (Pack of 10) | $85.89 | far below comparable items | $6.98 | median price of the same kind of item |
| Food | 166407677 Green Mountain Naturals Coffee Roasters Gourmet Single Cup Coffee Appl | $85.84 | far below comparable items | $24.44 | median per-unit price of comparable items |
| Food | 22001492 Augason Farms Vegetable 6 Pack | $85.59 | far below comparable items | $8.50 | comparable item: Augason Farms Beef Flavored Vegetarian M |
| Food | 21668073 Sunvoi Rice Stick 3 M | $85.29 | far below comparable items | $2.78 | comparable item: Hsin Tung Yang Rice Stick, 10.6 Oz |
| Food | 48614763 Rustichella d'Abruzzo Egg Garganelli 8.8 oz | $85.29 | far below comparable items | $1.99 | median per-unit price of comparable items |
| Food | 139856288 JELLY BELLY GUMMI PET DINOSAUR 1.75oz | $85.20 | far below comparable items | $0.93 | comparable item: Jelly Belly Pet Gator Gummi, 3 Oz, (pack |
| Food | 55212026 Lakewood Organic Juice, Tart Cherry, 32 Fl Oz, 1 Count | $85.08 | far below comparable items | $26.06 | comparable item: Lakewood Tart Cherry Juice Cherry, 12.5 Fl Oz |
| Food | 117980595 Pannus Bakery Pink Cookie Palvoron | $85.00 | far below comparable items | $6.29 | median price of the same kind of item |
| Food | 179365198 Pannus Plain Cookies | $85.00 | far below comparable items | $5.33 | comparable item: OREO COOKIES |
| Food | 46249865 Trail Mix Coco Nosh Org, 6 Oz (pack Of 1 | $84.96 | far below comparable items | $4.07 | comparable item: Trail Mix Mntain Mix, 6 Oz (pack Of 12) |
| Food | 110405933 Alpineaire 7 Day Meal Kit (14 Pouches) | $84.95 | far below comparable items | $7.34 | median price of the same kind of item |
| Food | 200995437 Goya Coriander & Annatto Seasoning 36 Pack - Sazon Culantro y Achiote  | $84.91 | far below comparable items | $6.11 | comparable item: Goya Coriander & Annatto Seasoning 8 Pack - Sazon  |
| Food | 37182214 Generic Unicorn Pop Rainbow Unicorn Lollipop, 1 | $84.82 | far below comparable items | $51.26 | comparable item: Unicorn Pop Lollipop, 2.5 oz, (Pack of 36) |
| Food | 55212061 Morton & Bassett San Francisco Bay Leaves, 0.14 oz | $84.62 | far below comparable items | $0.66 | median per-unit price of comparable items |
| Food | 55766040 BirthdayExpress White Candy Kit - Party Candy Buffet Table Assortment  | $84.53 | far below comparable items | $52.88 | comparable item: BirthdayExpress White Candy Kit - Party Candy Buff |
| Food | 29472874 Roland Sundried Tomatoes In Olive Oil, 1 | $84.17 | far below comparable items | $8.16 | comparable item: Mediterranean Organic Sundried Tomatoes In Olive O |
| Food | 22557270 Elite Chocolate Badatz Cookie Wafers, 17 | $84.00 | far below comparable items | $2.68 | comparable item: Voortman Chocolate Cookie Wafers, 14.1 Oz. |
| Food | 756665552 VUE Electrolyte Boost Drink Mix Packets, Multivitamin Nutrition Supple | $83.99 | far below comparable items | $5.49 | median price of the same kind of item |
| Food | 227058954 vanilla/pastries/donuts/glaze | $83.28 | far below comparable items | $2.24 | comparable item: Freshness Guaranteed Valentines Vanilla and Chocol |
| Food | 33665355 Notta Pasta Rice Lasagna, 7 oz, (Pack of 6) | $83.00 | far below comparable items | $9.98 | comparable item: Hamburger Helper, Lasagna, 6.9 oz box |
| Food | 153452952 Deli Component Beef Stew Carne Guisar | $83.00 | far below comparable items | $1.68 | comparable item: Great Value Beef Stew, 20 oz |
| Food | 451527780 VUE Energy Boost Drink Mix Packets, Multivitamin Nutrition Supplement  | $82.97 | far below comparable items | $25.49 | comparable item: VUE Energy Boost Drink Mix Packets, Multivitamin N |
| Food | 159688257 Bakery Component Cookie Crunch Bettercrem | $82.67 | far below comparable items | $8.79 | comparable item: Dream Pops Crunch, Cookie Dough |
| Food | 191771587 Deli Component Barbeque Sauce | $82.58 | far below comparable items | $67.00 | comparable item: FunniBonz Original Barbeque Sauce, 19 oz, (Pack of |
| Food | 21667957 Harry & David Moose Munch Milk Chocolate | $82.46 | far below comparable items | $5.70 | median price of the same kind of item |
| Food | 35500742 Gummi Twin Cherries, 5.29 Oz (pack Of 24 | $82.29 | far above the same kind of item | $41.25 | comparable item: Haribo, Twin Gummi Cherries: 5Lb Case |
| Food | 29473435 Lakewood Juice Pure Cranberry, 32 Fl Oz | $82.08 | far below comparable items | $1.22 | comparable item: Lakewood Pure Cranberry Juice, 32 Fl Oz (6 pack) |
| Food | 170577949 Deli Component Ceaser Dressing | $82.03 | far below comparable items | $4.12 | comparable item: Western The Original Dressing, 24 Fl Oz |
| Food | 154133735 Bakery Component Biz Brownie 1/2 Sheet Uniced Fudge | $82.00 | far below comparable items | $7.10 | median price of the same kind of item |
| Food | 48320097 Juven Therapeutic Nutrition Drink Mix - Orange, (30 Packets) | $81.62 | far above the same kind of item | $7.91 | median per-unit price of comparable items |
| Food | 39407061 Holiday Boneless Spiral Ham with Petite Smoked Turkey Breast, 2 pc | $81.60 | far below comparable items | $41.70 | comparable item: Boneless Petite Smoked Turkey Breast 3 |
| Food | 111152671 Deli Component Turkey Stew Masitas De Pavo | $81.38 | far below comparable items | $5.76 | median price of the same kind of item |
| Food | 36483371 Firehook Sundried Tomato Baked Crackers, | $81.23 | far below comparable items | $6.82 | comparable item: Firehook Mediterranean Baked Crackers, Sundried To |
| Food | 35053951 Lindon Farms 120 Servings Freeze Dried Corn | $81.00 | far below comparable items | $6.65 | median price of the same kind of item |
| Food | 200351471 Deli Component Sofrito Ito | $80.98 | far below comparable items | $2.00 | comparable item: Iberia Sofrito 12 oz |
| Food | 19475282 Reese Queen Olives Stuffed With Minced P | $80.94 | far below comparable items | $4.17 | comparable item: Great Value Stuffed Queen Olives with Minced Pimen |
| Food | 570617825 (Pack of 36) Seasoning, Malher Garlic Salt 0.21 oz - Sazonador Sal De  | $80.76 | far below comparable items | $6.54 | comparable item: Malher Garlic Salt 100g - Sal de Ajo (Pack of 6) |
| Food | 5266389946 Hostess SS ZingerDin | $80.64 | far below comparable items | $3.48 | median price of the same kind of item |
| Food | 5760172292 Hostess Mystery Flav | $80.64 | far below comparable items | $3.48 | median price of the same kind of item |
| Food | 14749424877 Hostess Cupcake Craz | $80.64 | far below comparable items | $4.58 | comparable item: Cruz Cupcake |
| Food | 922698914 Community Cappuccino Brown Sugar Cinnamon Swirl | $80.30 | far below comparable items | $5.22 | median price of the same kind of item |
| Food | 202104247 Imagine Chicken Bone Broth, 32 fl oz, 12 pack | $80.18 | far below comparable items | $54.72 | median per-unit price of comparable items |
| Food | 44391017 Sams Choice Half Spiral Brown Sugar | $80.13 | far below comparable items | $5.22 | median price of the same kind of item |
| Food | 29472765 Roland Curry Seasoning Powder Jar, 2 Oz, | $80.06 | far below comparable items | $3.47 | comparable item: Simply Organic Seasoning Mix, Curry Powder, 3 Oz |
| Food | 29473338 Mccann's Quick And Easy Steel Cut Oats, 12 Canisters (24 oz each) | $80.00 | far below comparable items | $5.87 | comparable item: Mccann'S Irish Oatmeal Quick And Easy Steel Cut, 2 |
| Food | 33655497 Dean Jacob's Bread Dipping Set, 1.98 oz, (Pack of, 12) | $80.00 | far below comparable items | $22.00 | comparable item: Dean Jacob's Bread Dipping Seasoning, 5.5 oz (Pack |
| Food | 39407060 Smithfield Lean Pork Tenderloins, 3 count | $80.00 | far below comparable items | $5.43 | median price of the same kind of item |
| Food | 102511244 Fat Cat Siamese Sriracha Chili-Garlic Sauce | $80.00 | far below comparable items | $29.93 | comparable item: Badia Hot Sriracha Chili Sauce with Garlic, 17 fl  |
| Food | 184120723 Deli Component Potato Regular Fries 3/8 | $80.00 | far below comparable items | $11.34 | comparable item: Mrs. Fisher's Regular Potato Chips 24oz |
| Food | 841807305 Celestial Seasonings 32pccelestial Every | $80.00 | far below comparable items | $6.67 | median price of the same kind of item |
| Food | 745027798 The 'Bloody Mary Hot Sauce Tour' Gift Set by Thoughtfully | Includes 4 | $79.99 | far below comparable items | $29.99 | comparable item: Bloody Mary Cocktail Gift Set with Mason Jar Glass |
| Food | 17270278 Miller's Select Claw Crab Meat 6.5 oz | $79.98 | far below comparable items | $6.78 | comparable item: Miller's Select Claw Crab Meat, 6.5 Oz Can |
| Food | 158281056 Nabisco Oreo Small | $79.98 | far below comparable items | $3.78 | comparable item: Oreo Fresa 6pk |
| Food | 8176453647 Owen’s Craft Mixers Live Nation Exclusive Strawberry Lemonade | $79.98 | far below comparable items | $49.98 | comparable item: Owen’s Craft Mixers Live Nation Exclusive Strawber |
| Food | 516307057 Tropiking Aloe Vera Drink 16.9 oz - Bebida de Savila (Pack of 18) | $79.91 | far below comparable items | $7.72 | median price of the same kind of item |
| Food | 55204610 Guy Fieri Coffee Hot Fudge Brownie, Single Serve Cup Portion Pack for  | $79.66 | far below comparable items | $59.80 | median per-unit price of comparable items |
| Food | 37182322 Generic Roland Habanero Pepper Sauce, 32 Fl Oz, | $79.60 | far below comparable items | $12.40 | comparable item: Generic Roland Black Pepper Sauce, 5.75 Fl Oz, ( |
| Food | 31222423 Dolores Ready To Eat Pickled Pork Rinds, 15 oz | $79.37 | far below comparable items | $4.01 | comparable item: Matt & Dana Ready To Eat Pickled Pork Hocks 16oz J |
| Food | 22389390 American Spoon Salsa, Mango Habanero, 14 | $79.24 | far below comparable items | $3.88 | comparable item: Mrs. Renfro's Mango Habanero Salsa, 16 oz |
| Food | 175841717 Boyer Peanut Butter Cups, 1.6 Oz | $79.20 | far below comparable items | $4.56 | comparable item: Boyer Peanut Butter Cups, 1.6 Oz |
| Food | 28367864 Aloha Maid Shoyu Soy Sauce, 24 Fl Oz, (p | $79.00 | far below comparable items | $24.17 | comparable item: Takumi White Soy Shoyu Sauce, 750 Ml |
| Food | 149389676 Pillsbury Baking Buttermilk Biscuit Southern | $78.98 | far below comparable items | $5.88 | median price of the same kind of item |
| Food | 462671121 Lindt Swiss Chocolate Milk Chocolate, 10.58 Oz, 10 Ct | $78.73 | far below comparable items | $5.71 | median price of the same kind of item |
| Food | 54427487 Motherlode Provisions Sauce Steak Mother | $78.72 | far below comparable items | $43.84 | comparable item: Sauce Steak, 10 Oz (pack Of 12) |
| Food | 22389382 Bred Dip Feta & Pink Peppercorn Bread Di | $78.64 | far below comparable items | $6.37 | median price of the same kind of item |
| Food | 540600173 Malher Suave Rico Seasoning 0.4 oz - Sazonador (Pack of 32) | $78.11 | far below comparable items | $11.27 | comparable item: Malher Seasoning-Saborin 8.81 oz - Sazonador Sabor |
| Food | 152207384 *valentines Day Chocolate Cupcake Kit | $78.00 | far below comparable items | $7.07 | comparable item: Great Value Day of The Dead Chocolate Cupcake Kit |
| Food | 170680717 *easter Chocolate Cupcake Kit | $78.00 | far below comparable items | $8.82 | comparable item: Wilton Cupcake Decorating Kit, Easter 2109-6034 |
| Food | 8476155409 Stirrings Simple Bloody Mary Cocktail Mix 750ml Bottles - Real Juice N | $77.99 | far below comparable items | $61.99 | comparable item: Stirrings Simple Bloody Mary Cocktail Mix 750ml Bo |
| Food | 8483868898 Stirrings Simple Cosmopolitan Cocktail Mix 750ml Bottles - Real Juice  | $77.99 | far below comparable items | $27.49 | comparable item: Stirrings Simple Cosmopolitan Cocktail Mix 750ml B |
| Food | 8489413541 Stirrings Simple Mule Cocktail Mix 750ml Bottles - Real Juice No Prese | $77.99 | far below comparable items | $39.98 | comparable item: Stirrings Simple Mule Cocktail Mix 750ml Bottles - |
| Food | 36009304 Frabill 1426 Shrimp Shak | $77.76 | far below comparable items | $13.96 | comparable item: Ssnng Shrimp, 1.5 Oz (pack Of 6) |
| Food | 185795184 Snappy's Premium Funnel Cake Mix (6 - 5 Lb.) | $77.70 | far below comparable items | $8.94 | comparable item: Duff Goldman Zebra Premium Cake Mix, 18.0 OZ (Pack |
| Food | 36483366 Firehook Cinnamon Baked Crackers, 7 Oz, | $77.66 | far below comparable items | $6.77 | comparable item: Ener-G Cinnamon Crackers, 5.92 oz (Pack of 6) |
| Food | 36483372 Firehook Sea Salt Baked Crackers, 7 Oz, | $77.66 | far below comparable items | $10.51 | comparable item: Firehook Baked Crackers, Sea Salt, 5.5 Oz |
| Food | 27617701 Garden of Eatin' Blue Corn Taco Dinner Kit, 9.4 oz, (Pack of 12) | $77.26 | far below comparable items | $5.48 | comparable item: Garden Of Eatin' Blue Corn Taco Dinner Kit - Blue  |
| Food | 652556873 One Bite Frozen Pizza Multipack (8 count) | $76.98 | far below comparable items | $6.04 | median price of the same kind of item |
| Food | 17804055 Bragg Organic Apple Cider Vinegar, 1GA (Pack of 4) | $76.96 | far below comparable items | $8.00 | comparable item: Spring Valley Organic Apple Cider Vinegar, 32 fl.  |
| Food | 526712213 0.25 OZ JELLY BELLY0 | $76.91 | far below comparable items | $2.44 | comparable item: License Jelly Belly |
| Food | 182228065 8 PACKS : General Mills Milk N Cinnamon Toast Crunch Cereal Bar | $76.90 | far below comparable items | $8.16 | comparable item: General Mills Cinnamon Toast Crunch Cereal, 20.25  |
| Food | 55212071 Simply Delish Natural Instant Vanilla Pudding - Sugar Free, Non GMO, G | $76.86 | far below comparable items | $7.64 | median per-unit price of comparable items |
| Food | 552102380 Freshness Guaranteed Chocolate Conchas | $76.80 | far below comparable items | $6.88 | comparable item: Freshness Guaranteed Cupcakes Chocolate 24ct |
| Food | 21090275 Divina Stuffed Green Olives with Feta Cheese, 4 oz, (Pack of 2) | $76.78 | far below comparable items | $4.55 | comparable item: Great Value Stuffed Feta Cheese Green Olives, 7 oz |
| Food | 21090589 Glutino Pretzel Twists, 14.1 Oz, (pack O | $76.60 | far below comparable items | $8.66 | comparable item: Glutino Pretzel Twists, 8 oz (Pack of 12) |
| Food | 22557597 Dell Amore Sweet Basil Marinara Sauce, 1 | $76.52 | far below comparable items | $8.38 | comparable item: Dell Amore Marinara Sauce, Original Recipe, 26 Oz |
| Food | 46264917 Sauce Pasta Tmto Basil, 26 Oz (pack Of 1 | $76.39 | far below comparable items | $7.75 | comparable item: Sauce Pasta, 32 Oz (pack Of 6) |
| Food | 54370178 Candy Crate Mega Snowman Tower of Nostalgic Candy | $76.32 | far below comparable items | $48.75 | comparable item: Candy Crate Holiday Chalkboard Nostalgic Candy Gif |
| Food | 24182473 Coconut Dream Vanilla Enriched Coconut M | $76.08 | far below comparable items | $3.28 | comparable item: Coconut Dream Enriched Vanilla Coconut Drink, 32 F |
| Food | 33653012 Unicorn Pop Mini Lollipop, 0.42 oz | $76.00 | far below comparable items | $6.97 | median price of the same kind of item |
| Food | 31197514 Rice Dream Classic Original Organic Rice Drink, 32 fl oz, (Pack of 12) | $75.99 | far below comparable items | $29.88 | comparable item: Rice Dream Organic Original Rice Drink, 64 Fl. Oz. |
| Food | 8487702813 Stirrings Simple Old Fashioned Cocktail Mix 750ml Bottles - Real Juice | $75.99 | far below comparable items | $59.99 | comparable item: Stirrings Simple Old Fashioned Cocktail Mix 750ml  |
| Food | 758572234 Malher Garlic Salt 0.21 oz - Sazonador Sal de Ajo (Pack of 48) | $75.93 | far below comparable items | $8.73 | comparable item: Malher Garlic Salt 100g - Sal de Ajo (Pack of 6) |
| Food | 147506469 Deli Component Marsala Mushroom Sauce | $75.87 | far below comparable items | $3.85 | comparable item: Prego Mushroom Sauce, 45 oz Jar |
| Food | 31197513 Rice Dream Original Enriched Rice Drink, 32 fl oz, (Pack of 12) | $75.60 | far below comparable items | $41.97 | comparable item: (Pack of 12) Rice Dream Vanilla Enriched Rice Drin |
| Food | 895295900 Enlightened Crisps Sriracha, 4.5 Oz | $75.56 | far below comparable items | $8.37 | comparable item: Enlightened Crisps Bbq, 4.5 Oz |
| Food | 27617764 Paskesz Old Fashion Candy Buttons, 1.5 O | $75.52 | far below comparable items | $6.60 | comparable item: Primrose Old Fashion Candy Mix |
| Food | 109454834 Jell-O Instant Sugar-Free Fat-Free Pistachio Pudding & Pie Filling 1 o | $75.50 | far below comparable items | $7.44 | comparable item: Jell-O Instant Sugar-Free Fat-Free Pistachio Puddi |
| Food | 29472952 Quaker Crunchy Corn Bran Cereal, 15 Oz, | $75.41 | far below comparable items | $2.27 | comparable item: Great Value Crunchy Raisin Bran Cereal, 18.2 Oz |
| Food | 152217746 Deli Component Dressing Chipotle Ranch | $75.20 | far below comparable items | $5.94 | comparable item: Wish-Bone Chipotle Ranch Dressing, 16 fl oz (Pack  |
| Food | 35500808 Sauce Tonkatsu Steak, 16.6 Fo (pack Of 1 | $75.01 | far below comparable items | $9.27 | comparable item: A1 Steak Sauce, 15 Fl Oz |
| Food | 182559335 Deli Component Pineapple Chunks Natural | $75.00 | far below comparable items | $29.69 | comparable item: YANKEETRADERS Pineapple Chunks - 4 lbs. |
| Food | 15262129 Dixie Superware Sage Paper Plate | $74.99 | far below comparable items | $17.23 | comparable item: Dixie Ultra 10 1/16 in Paper Plate 186-count |
| Food | 1132096707 ReadyWise Simple Kitchen Freeze-Dried Seasoned Beef Patty Crumbles, 22 | $74.99 | far below comparable items | $127.90 | median per-unit price of comparable items |
| Food | 8476155411 Stirrings Simple 5 Calorie Margarita Cocktail Mix 750ml Bottles - Real | $74.99 | far below comparable items | $39.98 | comparable item: Stirrings Simple 5 Calorie Margarita Cocktail Mix  |
| Food | 36760987 Sauce Duck Swt & Sour, 1 Ga (pack Of 4) | $74.98 | far below comparable items | $57.26 | comparable item: Sauce Duck Swt & Sour, 19 Oz (pack Of 12 |
| Food | 14260559960 Clean Co Non-Alcoholic Rum Alternative 700ml Bottle | with Premium Qua | $74.98 | far below comparable items | $44.98 | comparable item: Clean Co Non-Alcoholic Rum Alternative 700ml Bottl |
| Food | 14278561971 Clean Co Non-Alcoholic Rum Alternative 700ml Bottle | with Premium Qua | $74.98 | far below comparable items | $44.98 | comparable item: Clean Co Non-Alcoholic Rum Alternative 700ml Bottl |
| Food | 14278761378 Clean Co Non-Alcoholic Rum Alternative 700ml Bottle | with Premium Qua | $74.98 | far below comparable items | $44.98 | comparable item: Clean Co Non-Alcoholic Rum Alternative 700ml Bottl |
| Food | 55204621 Guy Fieri Coffee Caramel Apple Bread Pudding, Single Serve Cup Portion | $74.88 | far below comparable items | $3.64 | median price of the same kind of item |
| Food | 182292883 Snyder's of Hanover Brick Oven Style Pizza Pretzel Sandwiches, 2 oz. ( | $74.88 | far below comparable items | $5.52 | comparable item: Snyder's of Hanover Pretzel Sandwiches, Brick Oven |
| Food | 21090478 Gefen Apple Sauce, 6 Count, (pack Of 12) | $74.79 | far below comparable items | $48.91 | comparable item: Gefen Natural Unsweetened Apple Sauce, 4 |
| Food | 117226310 Halloween Chocolate Candy Mix - Halloween - Chocolate - 650 Pieces | $74.64 | far above the same kind of item | $58.63 | comparable item: Mars® XXL Chocolate Candy Variety Bag - Halloween  |
| Food | 156994225 Community Bread Pudding | $74.50 | far below comparable items | $7.48 | comparable item: Carter's Country Pudding, 40 Oz. |
| Food | 17769173 Dave's Gourmet Temporary Insanity Hurtin' Jalapeno Roasted Garlic Cool | $74.28 | far below comparable items | $29.90 | median per-unit price of comparable items |
| Food | 696668509 Jell-O Cook & Serve Chocolate Fudge Pudding & Pie Filling 3.4 oz Box ( | $74.16 | far below comparable items | $8.88 | comparable item: Jell-O Cook & Serve Chocolate Fudge Pudding & Pie  |
| Food | 44897741 Sauce Africa Stew Veg Hot, 24 Oz (pack O | $74.15 | far below comparable items | $14.29 | median per-unit price of comparable items |
| Food | 690518635 L'Oreal Paris Infallible Pro-Last Lip Color, Everlasting Caramel [201] | $73.72 | far below comparable items | $6.70 | median price of the same kind of item |
| Food | 44897562 Popcorn Simply Salted, 4.4 Oz (pack Of 1 | $73.60 | far below comparable items | $3.26 | comparable item: Popcorn, 4 Oz (pack Of 12) |
| Food | 617740132 Kraft Kool-Aid, Black Cherry, 0.13 Oz, Pack of 192 | $73.60 | far below comparable items | $2.50 | median price of the same kind of item |
| Food | 21091560 Vidalia Onion Blossom Kit, 3 pc, (Pack of 6) | $73.50 | far below comparable items | $5.83 | median price of the same kind of item |
| Food | 758987543 AFTERSHOCKS POPPING CANDY 1.06OZ | $73.50 | far below comparable items | $7.09 | median price of the same kind of item |
| Food | 37182028 Generic Roland Stuffed Cannonball Queen Olives, | $73.44 | far below comparable items | $6.57 | median price of the same kind of item |
| Food | 40901760 Tajin Mini To Go Seasoning With Lime, 0. | $73.37 | far below comparable items | $2.50 | comparable item: Tajin To Go Packets Cl??sico Seasoning with Lime,  |
| Food | 14278811027 Clean Co Non-Alcoholic Tequila Alternative 700ml Bottle - | with Premi | $73.32 | far below comparable items | $41.82 | comparable item: Clean Co Non-Alcoholic Tequila Alternative 700ml B |
| Food | 21090935 Mama Jess Bean Pasta Sauce, 24 oz, 12 oz | $73.31 | far below comparable items | $6.11 | comparable item: Mama Jess 5 Vegetable Pasta Sauce, 24 oz, (Pack of |
| Food | 22389352 Bell's Seasoning For Poultry, Salt Free, | $73.28 | far below comparable items | $2.51 | comparable item: Lawry's Salt Free 17 Seasoning, 2 oz |
| Food | 35501074 Vanilla Sugar Mdgscr Pure, 8.5 Oz (pack | $73.20 | far below comparable items | $14.08 | comparable item: The Maple Guild, Pure Maple Sugar, 8 oz |
| Food | 27617760 Cavendish & Harvey Fruit Candies, 10.5 O | $73.00 | far below comparable items | $15.90 | comparable item: Jujyfruits Chewy Fruit Candies, 5 Oz. |
| Food | 165016675 Deli Component Dressing Blue Cheese | $72.98 | far below comparable items | $3.28 | comparable item: Kraft Roka Blue Cheese Dressing, 16 fl oz Bottle |
| Food | 17194084 (12 Packs) Pirate's Booty Aged White Cheddar Puffs, 6 Ct per pack | $72.86 | far below comparable items | $34.68 | comparable item: Pirate'S Booty Aged White Cheddar Baked Rice & Cor |
| Food | 47335413 Maranatha Sunflower Seed Butter, 12 Oz ( | $72.86 | far below comparable items | $5.76 | comparable item: SunButter Creamy Sunflower Seed Butter, 16 oz pack |
| Food | 22389380 American Spoon Preserves, Red Raspberry, | $72.80 | far below comparable items | $29.23 | comparable item: Dickinsons Red Raspberry Preserves, 10 O |
| Food | 157790220 Malher Chicken Bouillon 0.42 oz - Consome de Pollo (Pack of 24) | $72.66 | far below comparable items | $19.26 | comparable item: (Pack of 1) Malher Chicken Bouillon 8 oz - Consome |
| Food | 33652993 Quaker Lower Sugar Instant Oatmeal Variety Pack, 1.23 oz, 10 count, (P | $72.51 | far below comparable items | $5.87 | comparable item: Quaker Instant Oatmeal Lower Sugar Variety 1.5 oz, |
| Food | 22389363 Capeachio Crackers, Assorted Specialty C | $72.27 | far below comparable items | $39.22 | comparable item: Capeachio Original Water Crackers, 4.4 O |
| Food | 840415772 Black Bar - Organic Dark Chocolate 100% Cacao No Sugar | $72.10 | far below comparable items | $12.88 | comparable item: Organic Dark Chocolate 70% Cacao |
| Food | 569018414 Don Julio Low-Sodium Chicken Bouillon With Parsley - Consome de Pollo  | $72.04 | far below comparable items | $21.87 | comparable item: Don Julio Low-Sodium Chicken Bouillon With Parsley |
| Food | 178180486 1/4 Sht Ts Bkd Choc Chip Msg Cookie | $72.00 | far below comparable items | $6.29 | median price of the same kind of item |
| Food | 190568866 1/4 Sht Ts Bkd Choc Chip Msg Cookie | $72.00 | far below comparable items | $6.29 | median price of the same kind of item |
| Food | 224403163 Mccormick 72pcgm Brown Sugar | $72.00 | far below comparable items | $7.63 | comparable item: Emergency Essentials Brown Sugar, 60 oz |
| Food | 675822296 PULP STORY Pomegranates of The Caribbean Cold Pressed Raw Turmeric Jui | $72.00 | far below comparable items | $6.29 | median price of the same kind of item |
| Food | 5505795688 24pc6in. Gummy Sele | $72.00 | far below comparable items | $5.60 | median price of the same kind of item |
| Food | 35177057 Raspberry Frz Drd Org, 1.3 Oz (pack Of 1 | $71.84 | far below comparable items | $5.51 | comparable item: Natierra Raspberry Frz Drd Org,1.3Oz (Pack Of 12) |
| Food | 21090158 Boscoli Family Giardiniera Pickled Mixed | $71.66 | far below comparable items | $51.07 | comparable item: Boscoli Family Spicy Pickled Garlic, 12 |
| Food | 54371745 World Of Chia Chia Spread Blackberry Aga | $71.44 | far below comparable items | $7.16 | median price of the same kind of item |
| Food | 43941872 Rice Dream Vanilla Enriched Rice Drink, 64 fl oz, (Pack of 8) | $71.17 | far below comparable items | $27.85 | comparable item: Rice Dream Original Rice Drink Enriched Vanilla, 6 |
| Food | 44785521 cookie Butterscothch, 6. | $71.12 | far below comparable items | $33.02 | comparable item: Cookie Penguin, 7.09 Oz (pack Of 12) |
| Food | 28367423 Grandma Hoerner's All Natural Pumpkin Bu | $71.00 | far below comparable items | $1.98 | comparable item: MW Polar Pumpkin - All Natural 15 oz. |
| Food | 579534867 Dawn Foods Dawn White Flat Icing | $71.00 | far below comparable items | $13.68 | comparable item: Betty Crocker White Icing, 4.25 oz (Pack of 6) |
| Food | 19476562 6 In 1 All Purpose Ground Tomatoes, 28 O | $70.92 | far below comparable items | $1.98 | comparable item: Cento - All Purpose Crushed Tomatoes, 15 Oz (Pack  |
| Food | 16309174750 Oreo/Reese's King Size 36CT Tray | $70.92 | far below comparable items | $27.60 | comparable item: Nabisco Oreo 12 pack tray, 6 count |
| Food | 55427152 Amy's, Vegetarian Frozen Entrees, (Pack of 12), Variety of Options to  | $70.83 | far below comparable items | $5.99 | median price of the same kind of item |
| Food | 509542885 Santa Eduviges Peperecha Sweet Bread Bar 10 Pack - Panela Bar Peperech | $70.77 | far below comparable items | $63.11 | comparable item: Santa Eduviges Peperecha Sweet Bread Bar 10 Pack - |
| Food | 7563569631 Great Scott Cheese, | $70.45 | far below comparable items | $2.92 | comparable item: Spam, with Cheese, 12oz Can |
| Food | 172639765 Kashi Cereal Promis | $70.11 | far below comparable items | $6.62 | median price of the same kind of item |
| Food | 993510729 Orange Whole Oats Sugar Free Cookies - Galletas de Naranja Sin Azúcar  | $70.09 | far below comparable items | $43.04 | comparable item: Orange Whole Oats Sugar Free Cookies - Galletas de |
| Food | 21090949 Mary's Gone Crackers Organic Original Cr | $69.99 | far below comparable items | $6.22 | median price of the same kind of item |
| Food | 27617705 Masa Preparada Preparada Masa, 4 Lbs, (p | $69.99 | far below comparable items | $7.46 | comparable item: Ramirez Masa, 5lbs |
| Food | 39574611 Candy Sprinkles Snowman | $69.99 | far below comparable items | $9.84 | comparable item: Wilton Sprinkles, Candy Cane 2 oz. 710-1107 |
| Food | 420221797 Suja Organic Juice Immunity Defense Shot 2oz, 20 count | $69.99 | far below comparable items | $59.00 | comparable item: Suja Organic Juice Immunity Defense Shot 2oz, 30 c |
| Food | 8529671168 Fever Tree Sparkling Sicilian Lemonade - Premium Quality Mixer and Sod | $69.98 | far below comparable items | $11.56 | comparable item: Fever Tree Premium Tonic Water - Premium Quality M |
| Food | 21090491 Gefen Whole Berry Cranberry Sauce, 16 Oz | $69.94 | far below comparable items | $1.97 | comparable item: Great Value Whole Berry Cranberry Sauce, 14 oz |
| Food | 21091249 Savory Choice Turkey Flavor Liquid Broth | $69.94 | far below comparable items | $3.72 | median price of the same kind of item |
| Food | 21667927 Gefen Seasoning, Black Pepper, Passover, | $69.94 | far below comparable items | $34.28 | comparable item: Gefen Seasoning, Onion Powder, Passover, |
| Food | 19475787 Amore Sun-Dried Tomato Paste, 2.8 oz (Pack of 12) | $69.66 | far below comparable items | $17.62 | comparable item: Gia Sun Dried Tomato Paste In Tube 80 Grams |
| Food | 54308906 Duff Decorating Cookie Mix Tie Dye Swirl | $69.57 | far below comparable items | $20.33 | comparable item: Duff Decorating Mix Biscuit Beer, 14 Oz |
| Food | 17194608 Mott's Golden Delicious Hot Spiced Cider Drink Mix, 0.74 oz (Pack of 1 | $69.48 | far below comparable items | $9.43 | comparable item: Mott's Hot Spiced Caramel Cider Drink Mix, .74 oz  |
| Food | 29473466 Knudsen Acai Berry Organic Juice, 32 Fl | $69.44 | far below comparable items | $24.23 | comparable item: Knudsen Juice, Tomato Organic, 32 Fl Oz, |
| Food | 283159801 Malher Tomato Beef Bouillon 0.35 oz - Consome de Tomate Res (Pack of 4 | $69.29 | far below comparable items | $6.62 | comparable item: Malher Tomato Beef Bouillon 16 oz - Consome De Tom |
| Food | 29472833 Roland Pieces And Stem Straw Mushrooms, | $69.28 | far below comparable items | $29.77 | comparable item: Roland Broken Straw Mushrooms, 15 Oz, (p |
| Food | 29651661 Chicken Soup For The Soul: Think Positiv | $69.23 | far below comparable items | $43.08 | comparable item: Chicken Soup For The Soul: Tower For The |
| Food | 17771031 Banderita Tortilla, White Corn, 30ct, 27 | $69.09 | far above the same kind of item | $2.35 | comparable item: Great Value Corn Tortilla, 30 Count |
| Food | 44785519 cookie Oatml Choc Chp, 5 | $69.09 | far below comparable items | $22.77 | comparable item: Cookie Triple Choc, 6 Oz (pack Of 6) |
| Food | 44785520 cookie Choc Chip, 5.00 O | $69.09 | far below comparable items | $36.80 | comparable item: Cookie Choc Chip, 9 Oz (pack Of 8) |
| Food | 33652994 Quaker Lower Sugar Apples & Cinnamon Instant Oatmeal, 1.09 oz, 10 coun | $69.00 | far below comparable items | $3.00 | comparable item: Quaker Lower Apples & Cinnamon Instant Oatmeal 10- |
| Food | 23810041 Lakewood Juice, Pure Cranberry Organic, | $68.93 | far below comparable items | $8.93 | comparable item: Lakewood Organic Pure Cranberry Juice, 32 Fl Oz (6 |
| Food | 54707129 Libby's, 100% Pure Pumpkin, 15oz Can (Pack of 24) | $68.83 | far below comparable items | $41.76 | comparable item: LIBBY'S 100% Pure Pumpkin 15 oz Can |
| Food | 17193520 Quaker Instant Cheddar Cheese Flavor Grits, 12ct (Pack of 12) | $68.79 | far below comparable items | $51.65 | comparable item: Quaker Instant Grits Flavor Variety, 12ct (Pack of |
| Food | 17338617 Knorr Tomato With Chicken Flavor Bouillon, 24ct (Pack of 36) | $68.76 | far below comparable items | $35.28 | comparable item: Knorr Tomato Bouillon With Chicken Flavor |
| Food | 42765662 3.5" Tomato, Pack Of 12. | $68.73 | far below comparable items | $4.22 | median price of the same kind of item |
| Food | 23467677 Pure Vitis Zinfandel 100% Grape Juice (n | $68.57 | far below comparable items | $12.23 | comparable item: Pure Vitis Zinfandel 100% Grape Juice (n |
| Food | 23467679 Pure Vitis Chardonnay 100% Grape Juice ( | $68.57 | far below comparable items | $12.23 | comparable item: Pure Vitis Chardonnay 100% Grape Juice ( |
| Food | 23467680 Pure Vitis Merlot Blend 100% Grape Juice | $68.57 | far below comparable items | $12.23 | comparable item: Pure Vitis Merlot Blend 100% Grape Juice |
| Food | 159459450 Deli Component 1000 Island Dressing | $68.57 | far below comparable items | $1.97 | comparable item: Kraft Thousand Island Dressing, 8 fl oz Bottle |
| Food | 417556191 Red Bull Energy Drink Strawberry Apricot Amber Edition contains caffei | $68.56 | far below comparable items | $2.58 | comparable item: Red Bull Energy Drink Strawberry Apricot Amber Edi |
| Food | 131107188 Deli Component Orange Juice Florida Natural | $68.50 | far below comparable items | $2.97 | comparable item: Great Value Orange 100% Juice, 64 fl oz |
| Food | 430368635 Tortrix Creole Sauce Chips 6.3oz - Salsa Criolla (Pack of 1) | $68.35 | far below comparable items | $3.83 | comparable item: Tortrix Tacos Creole Sauce 6.34 oz - Salsa Criolla |
| Food | 148439145 Deli Component French Dressing | $68.10 | far below comparable items | $4.16 | comparable item: Margaritaville French Dressing, 14 oz |
| Food | 149584033 Malher Suave Rico Seasoning 0.4 oz - Sazonador (Pack of 24) | $68.08 | far below comparable items | $8.45 | comparable item: Malher Seasoning-Saborin 8.81 oz - Sazonador Sabor |
| Food | 17769890 Kitchen Salsa, Papaya, 16 Oz. (pack Of 1 | $68.04 | far below comparable items | $4.23 | comparable item: Salsa Pineapple, 16 Oz (pack Of 6) |
| Food | 221687361 Lemon Lime Whole Oats Sugar Free Cookies - Galletas de Lima Limón Sin  | $68.01 | far below comparable items | $43.32 | comparable item: Lemon Lime Whole Oats Sugar Free Cookies - Galleta |
| Food | 813078452 Chocolate Whole Oats Sugar Free Cookies - Galletas de Chocolate Sin Az | $68.01 | far below comparable items | $15.34 | comparable item: Chocolate Whole Oats Sugar Free Cookies - Galletas |
| Food | 879104981 Holiday Greetings Cookies & Sweets Gift Tower, 5 boxes | $67.99 | far below comparable items | $49.99 | comparable item: Holiday Truffle Gift Tower, 5 boxes |
| Food | 129099898 Dancing Deer Cookie | $67.89 | far below comparable items | $21.26 | comparable item: Cookie Maria, 7 Oz (pack Of 24) |
| Food | 15171962805 Starbucks Brown Sugar Cinnamon, Hot or Iced Coffee, Flavored K-Cup Cof | $67.88 | far below comparable items | $5.22 | median price of the same kind of item |
| Food | 204616516 Garden of Eatin' Yellow Corn Taco Dinner Kit - Dinner Kit - Case of 12 | $67.86 | far below comparable items | $5.48 | comparable item: Garden of Eatin' Yellow Corn Taco Dinner Kit - Din |
| Food | 22389369 Absolutely Gluten Free Original Crackers | $67.54 | far below comparable items | $51.44 | comparable item: Absolutely Gluten-free Original Crackers |
| Food | 567470852 Wal-mart Bakery *halloween Cookies | $67.50 | far below comparable items | $28.78 | comparable item: Wal-mart Bakery Cookies 5ct |
| Food | 326781234 CHOMP by Nightingale, Salted Caramel Ice Cream Sandwiches, 4 Ice Cream | $67.34 | far below comparable items | $4.63 | median price of the same kind of item |
| Food | 121499596 Deli Component Sliced Ripe Olives | $67.31 | far below comparable items | $1.48 | comparable item: Pampa Sliced Ripe Olives |
| Food | 29473975 Jelly Belly Jelly Bean Gift Box, 40 Coun | $67.29 | far below comparable items | $24.30 | comparable item: Jelly Belly Mint Chocolate Drips Jelly B |
| Food | 17768262 Domino Sugar, 100ct (Pack of 12) | $67.20 | far below comparable items | $6.24 | median price of the same kind of item |
| Food | 54308852 Dell Alpe Giardiniera Relish Hot, 16 Oz | $67.16 | far below comparable items | $5.11 | comparable item: Dell Alpe Mild Giardiniera Relish 16 oz (Pack Of 1 |
| Food | 17193589 Cascadian Farm Organic Peanut Butter Chip Chewy Granola Bars, 6ct | $67.08 | far below comparable items | $6.28 | comparable item: Cascadian Farm Organic Kids Chewy Granola Bars, Pe |
| Food | 17193590 Cascadian Farm Organic Vanilla Chip Chewy Granola Bars, 6ct | $67.08 | far below comparable items | $2.99 | comparable item: Cascadian Farm Organic Chewy Granola Bars, Chocola |
| Food | 498664395 PULP STORY Cleanse Pack Cold Pressed Turmeric Juice Multi Flavor Healt | $67.01 | far below comparable items | $4.96 | median per-unit price of comparable items |
| Food | 27617634 Paskesz Trios Fudge Filled Chocolate San | $67.00 | far below comparable items | $54.70 | comparable item: Generic Paskesz Trios Fudge Filled Chocolate San |
| Food | 581701482 PULP STORY Cherry Poppins Cold Pressed Turmeric Juice Health Shots, 2  | $66.94 | far below comparable items | $4.96 | median per-unit price of comparable items |
| Food | 17769602 Bragg Organic Hawaiian Dressing & Marina | $66.88 | far below comparable items | $43.92 | comparable item: Bragg Organic Braggberry Dressing & Mari |
| Food | 22389379 Busha Browne's Hot Original Pepper Jelly | $66.78 | far below comparable items | $6.36 | comparable item: Walkerswood Hot Pepper Jelly, 7 oz |
| Food | 442002996 Malher Tomato Beef Bouillon 0.35 oz - Consome de Tomate Res (Pack of 3 | $66.70 | far below comparable items | $5.29 | comparable item: Malher Tomato Beef Bouillon 16 oz - Consome De Tom |
| Food | 435648372 Apple and Cinnamon Whole Oats Sugar Free Cookies - Galletas de Manzana | $66.68 | far below comparable items | $44.28 | comparable item: Apple and Cinnamon Whole Oats Sugar Free Cookies - |
| Food | 162284151 Deli Component Italian Dressing | $66.47 | far below comparable items | $8.27 | comparable item: Olive Garden Italian Dressing Family Size, 36 fl o |
| Food | 54308913 Duff Decorating Cake Mix Lemon Sublime, | $66.46 | far below comparable items | $4.43 | comparable item: Duff Goldman Duff Lemon Sublime Fridge Cake Mix |
| Food | 22001476 Long-Grain White Rice Emergency Food Supply, 242 Servings, 30 Year She | $66.42 | far below comparable items | $5.57 | median price of the same kind of item |
| Food | 33653253 Vigo Nonpareilles Capers, 16 fl oz, (Pack of 12) | $66.29 | far below comparable items | $6.51 | median price of the same kind of item |
| Food | 37182348 Generic Cracker Vintage Santa, 12 Pk (pack Of 6) | $66.26 | far below comparable items | $28.74 | comparable item: Digestives The Original Cracker, 14 oz (Pack of 6) |
| Food | 126203291 Kettle Brand Potato Chips, Sea Salt and Vinegar Kettle Chips, Snack Ba | $66.24 | far below comparable items | $0.92 | comparable item: Kettle Brand Sea Salt & Vinegar Potato Chips, 5 oz |
| Food | 55212057 Morton & Bassett Cumin Seed, 2 oz | $66.10 | far below comparable items | $7.04 | comparable item: Morton & Bassett Cumin Seed, 2 oz, (Pack of 3) |
| Food | 105697311 Deli Component Fat Free 1000 Island Dressing Ind | $65.98 | far below comparable items | $36.50 | comparable item: Deli Component Fat Free Ranch Dressing Ind |
| Food | 111998265 Deli Component Fat Free Italian Dressing Ind | $65.98 | far below comparable items | $36.50 | comparable item: Deli Component Fat Free Ranch Dressing Ind |
| Food | 164590302 Deli Component Bbq Sauce Dip | $65.98 | far below comparable items | $3.98 | comparable item: Kinder's Original BBQ Sauce, Dip, and Glaze, 15.5  |
| Food | 188976413 Deli Component Caesar Salad Dressing Cup | $65.98 | far below comparable items | $13.76 | comparable item: Cardini's Salad Dressing, Original Caesar, 32 Fl O |
| Food | 500913368 Jell-O Instant Sugar-Free Cheesecake Pudding & Pie Filling, 1 oz Box ( | $65.74 | far below comparable items | $5.94 | comparable item: Jell-O Instant Sugar-Free Cheesecake Pudding & Pie |
| Food | 29472899 Roland Wild Forest Mushrooms In Jar, 6.5 | $65.66 | far below comparable items | $29.77 | comparable item: Roland Broken Straw Mushrooms, 15 Oz, (p |
| Food | 22557567 Consul Sardine Oval Tomato Sauce, 15 Oz, | $65.49 | far below comparable items | $3.09 | comparable item: Sauce Tomato Oval, 15 Oz (pack Of 24) |
| Food | 140452120 Quaker Q Instant Oats | $65.49 | far below comparable items | $8.99 | comparable item: La Fe Instant Oats, 14 oz Bag |
| Food | 54316113 Essential Bread Bread Rosemary Bah, 16 O | $65.29 | far below comparable items | $62.06 | comparable item: Generic Essential Bread Baquette French Bah, 12 |
| Food | 54308662 Carmelina E San Marzano Tomato Ital Whl | $65.28 | far below comparable items | $38.64 | comparable item: Carmelina E San Marzano Tomato Ital Chpd |
| Food | 863557618 Campbell Soup V-8 Creamy Tomate/bas/bi | $64.98 | far below comparable items | $4.98 | median price of the same kind of item |
| Food | 153838676 Freshé Gourmet Canned Tuna Variety Pack (4 Pack of 4.25 oz. Tins) Cont | $64.77 | far below comparable items | $10.88 | median per-unit price of comparable items |
| Food | 17194612 Mott's Hot Apple Pie Drink Mix, 0.74 oz (Pack of 15) | $64.74 | far below comparable items | $9.43 | comparable item: Mott's Hot Apple Pie Drink Mix, 0.74 oz (Pack of 1 |
| Food | 17771016 La Comadre Corn Tortilla White, 26.25 Oz | $64.74 | far below comparable items | $2.43 | comparable item: HERDEZ 5.5 Inch White Corn Tortilla, 16 oz, 18 Cou |
| Food | 22389340 Bechtle Egg Noodles, Spaetzle, 17.6 Oz, | $64.71 | far below comparable items | $4.72 | comparable item: Pack of 12, Bechtle Traditional German Egg Pasta S |
| Food | 17768633 Famous Dave's Devil's Spit Bbq Sauce, 19 | $64.32 | far below comparable items | $3.23 | comparable item: Famous Dave's Devil's Spit BBQ Sauce, 19 oz |
| Food | 17768634 Famous Dave's Rich & Sassy Bbq Sauce, 20 | $64.32 | far below comparable items | $2.98 | comparable item: Famous Dave's Rich & Sassy BBQ Sauce 29 oz. Bottle |
| Food | 388543883 Buenacho Jalapeno Flavored tortilla chips 5.7oz - tortillas de maiz co | $64.21 | far below comparable items | $6.79 | comparable item: Buenacho Jalapeno Flavored tortilla chips 5.7oz -  |
| Food | 35176845 Hearts Of Palm Jar Org, 14.46 Oz (pack O | $64.00 | far below comparable items | $4.19 | comparable item: Reese Hearts Of Palm, 14.8 Oz |
| Food | 192877123 Farm Rich Food Bettercreme Cookies & Crm Pw | $64.00 | far below comparable items | $6.29 | median price of the same kind of item |
| Food | 5130059963 Nutrisystem Pizza Lover’s Variety Pack, Frozen Pizza with Marinara to  | $63.99 | far below comparable items | $59.99 | comparable item: Nutrisystem Meat Lover’s Variety Pack, Frozen Meal |
| Food | 17197240 Dr. Sears Family Essentials Popumz Chocolate Drizzle Popped Whole Grai | $63.90 | far below comparable items | $1.94 | median per-unit price of comparable items |
| Food | 17197242 Dr. Sears Family Essentials Popumz Caramel Drizzle Snack Crisps, 4ct ( | $63.90 | far below comparable items | $5.96 | median price of the same kind of item |
| Food | 18020416445 Red Bull Sugarfree Energy Drink Sudachi Lime Summer Edition contains c | $63.88 | far below comparable items | $3.14 | comparable item: Red Bull Sugarfree Energy Drink Sudachi Lime Summe |
| Food | 630810912 Garden of Eatin' Blue Corn Taco Dinner Kit - Blue Corn - Case of 12 -  | $63.87 | far below comparable items | $5.48 | comparable item: Garden Of Eatin' Blue Corn Taco Dinner Kit - Blue  |
| Food | 44014031 Sauce Tmo Oval Pica Pica, 15 Oz (pack O | $63.68 | far below comparable items | $12.15 | comparable item: La Sirena Sardines Pica Pica in Spicy Tomato Sauce |
| Food | 22172337 Spanish Cheese Collection | $63.29 | far below comparable items | $21.19 | comparable item: Tut's Spanish Cheese 2.5 lb |
| Food | 54371743 Womens Bean Project Mix Soup Spicy Splt | $63.20 | far below comparable items | $19.08 | comparable item: Lysander's Black Bean Soup Mix, 11 Oz, ( |
| Food | 22985191 Augason Farms Emergency Food Banana Yogu | $63.00 | far below comparable items | $3.81 | median price of its category |
| Food | 171991707 MEDIA NOCHE ROLLS | $63.00 | far below comparable items | $4.73 | comparable item: MEDIA NOCHE |
| Food | 39470728 Vigo Importing Alessi Soup, 4 oz | $62.60 | far below comparable items | $3.12 | comparable item: Vigo Importing Alessi Split Pea Soup, 6 oz |
| Food | 17771026 Ole Mexican La Banderita Yellow Tortilla | $61.14 | far below comparable items | $3.59 | median price of the same kind of item |
| Food | 22557572 Dal Raccolto Fusilli Pugliese Pasta, 17. | $60.98 | far below comparable items | $4.36 | median price of the same kind of item |
| Food | 900909309 Wilton Candy Melts Essentials Kit | $60.93 | far below comparable items | $6.40 | comparable item: Wilton Candy Melts, Orange, 12 oz. |
| Food | 19475850 Dynasty Whole Peeled Straw Mushrooms, 15 | $60.73 | far below comparable items | $20.98 | comparable item: Tiger Tiger Whole Peeled Straw Mushrooms |
| Food | 29473312 Mid's Italian Sausage Pasta Sauce With P | $60.48 | far below comparable items | $4.18 | comparable item: Mid's Pasta Sauce: Italian Sausage w/Peppers Pasta |
| Food | 55455587 Trolli, Very Berry Sour Brite Crawlers Gummy Candy, 30.4 Oz | $60.48 | far below comparable items | $2.50 | comparable item: Trolli Very Berry Sour Brite Crawlers Gummy Worms  |
| Food | 243840910 Jell-O Instant Sugar-Free Fat-Free Banana Pudding & Pie Filling 0.9 oz | $60.48 | far below comparable items | $6.36 | comparable item: Jell-O Instant Sugar-Free Fat-Free Banana Pudding  |
| Food | 688430782 Jell-O Instant Sugar-Free Fat-Free Vanilla Pudding & Pie Filling 1 oz  | $60.48 | far below comparable items | $6.78 | comparable item: Jell-O Instant Sugar-Free Fat-Free Vanilla Pudding |
| Food | 814676873 Jell-O White Chocolate Sugar-Free-Fat-Free Instant Pudding & Pie Filli | $60.48 | far below comparable items | $7.44 | comparable item: Jell-O White Chocolate Sugar-Free-Fat-Free Instant |
| Food | 919201525 Jell-O Instant Sugar-Free Fat-Free Chocolate Pudding & Pie Filling 1.3 | $60.48 | far below comparable items | $6.24 | comparable item: Jell-O Instant Sugar-Free Fat-Free Chocolate Puddi |
| Food | 29472740 Rural Route White Fudge With Cranberry P | $60.20 | far below comparable items | $5.91 | median price of the same kind of item |
| Food | 19475826 Las Palmas Whole Mild Green Chiles, 27 O | $60.18 | far below comparable items | $3.87 | comparable item: Ortega Mild Whole Green Chiles |
| Food | 525708180 Malher Chicken Bouillon 0.42 oz - Consome de Pollo (Pack of 40) | $60.08 | far below comparable items | $32.11 | comparable item: (Pack of 1) Malher Chicken Bouillon 8 oz - Consome |
| Food | 36483198 Imagine Organic Creamy Carrot Almond Sou | $60.00 | far below comparable items | $6.18 | median per-unit price of comparable items |
| Food | 347194971 Red Velvet Cupcake Kit | $60.00 | far below comparable items | $10.98 | comparable item: 10"red Velvet |
| Food | 12769310231 Campbell’s® Holiday Side Dishes Gift Box Set | $60.00 | far below comparable items | $2.40 | median price of the same kind of item |
| Food | 441148182 CHOMP by Nightingale, Chocolate Blackout Ice Cream Sandwiches, 4 Ice C | $59.99 | far below comparable items | $2.34 | comparable item: Purity Premium Chocolate Ice Cream, 12 Count |
| Food | 532911575 South Beach Diet Chicken Entrees Variety Pack, 10 Ct | $59.99 | far below comparable items | $44.99 | comparable item: South Beach Diet Soup Variety Pack 10CT |
| Food | 171409049 Red Bull Energy Drink Tropical Yellow Edition contains caffeine, tauri | $59.98 | far below comparable items | $2.50 | comparable item: Red Bull Energy Drink Tropical Yellow Edition cont |
| Food | 287089586 Red Bull Energy Drink contains caffeine, taurine, some B-vitamins, and | $59.98 | far below comparable items | $10.34 | comparable item: Red Bull Energy Drink contains caffeine, taurine,  |
| Food | 451916009 Red Bull Sugarfree Energy Drink contains caffeine, taurine, some B-vit | $59.98 | far below comparable items | $2.58 | comparable item: Red Bull Sugarfree Energy Drink contains caffeine, |
| Food | 2847616826 Red Bull Energy Drink Strawberry Apricot Amber Edition contains caffei | $59.98 | far below comparable items | $2.58 | comparable item: Red Bull Energy Drink Strawberry Apricot Amber Edi |
| Food | 5113183928 Red Bull Energy Drink Juneberry Sea Blue Edition contains caffeine, ta | $59.98 | far below comparable items | $2.58 | comparable item: Red Bull Energy Drink Juneberry Sea Blue Edition c |
| Food | 11135423861 Red Bull Sugarfree Energy Drink White Peach Peach Edition contains caf | $59.98 | far below comparable items | $3.14 | comparable item: Red Bull Sugarfree Energy Drink White Peach Peach  |
| Food | 11150468928 Red Bull Winter Edition Sugarfree Energy Drink, Fuji Apple & Ginger, 1 | $59.98 | far below comparable items | $13.60 | comparable item: Red Bull Winter Edition Sugarfree Energy Drink, Fu |
| Food | 13982958010 Red Bull Energy Drink White Peach Peach Edition contains caffeine, tau | $59.98 | far below comparable items | $3.14 | comparable item: Red Bull Energy Drink White Peach Peach Edition co |
| Food | 18020566833 Red Bull Energy Drink Pistachio & Berries Winter Edition contains caff | $59.98 | far below comparable items | $10.34 | comparable item: Red Bull Energy Drink Pistachio & Berries Winter E |
| Food | 18093052496 Red Bull Spring Edition Sugarfree Energy Drink, Cherry Sakura, 12 fl.  | $59.98 | far below comparable items | $12.55 | comparable item: Red Bull Spring Edition Sugarfree Energy Drink, Ch |
| Food | 18098318148 Red Bull Spring Edition Energy Drink, Cherry Sakura, 12 fl. oz., 6 x 4 | $59.98 | far below comparable items | $13.84 | comparable item: Red Bull Spring Edition Energy Drink, Cherry Sakur |
| Food | 18105014861 Red Bull Sugarfree Energy Drink Pistachio & Berries Winter Edition con | $59.98 | far below comparable items | $10.34 | comparable item: Red Bull Sugarfree Energy Drink Pistachio & Berrie |
| Food | 20113112950 Red Bull Energy Drink Coconut Berry Coconut Edition contains caffeine, | $59.98 | far below comparable items | $3.77 | comparable item: Red Bull Energy Drink Coconut Berry Coconut Editio |
| Food | 22389371 Bumble Bee White Albacore In Water, 12 O | $59.61 | far below comparable items | $3.88 | comparable item: Bumble Bee Solid White Albacore Tuna in Water, 3 c |
| Food | 24216793 Ener G Rice Pasta, Wheat Free Gluten Fre | $59.55 | far below comparable items | $19.78 | comparable item: Ener G Rice Bran Mix, Gluten Free Wheat |
| Food | 44013979 Bar 5ct Apple Crisp Whlgr, 6.15 Oz (pac | $59.47 | far below comparable items | $27.75 | comparable item: Bar Snk Gf Carml Apple, 5 Oz (pack Of 6 |
| Food | 17768464 Shotgun Willie's Texas Chili Seasoning, | $59.36 | far below comparable items | $2.91 | comparable item: Shotgun Willie's Texas Chili Seasoning, 3.1 oz |
| Food | 22985185 Augason Farms Cooked Freeze Dried Beef Steak Dices Can, Emergency Food | $59.15 | far below comparable items | $42.89 | comparable item: Augason Farms Cooked Freeze Dried White Meat Chick |
| Food | 984685370 Brill 10202034 Maple Icing Smoky Mountain 1-43 Pound | $59.14 | far below comparable items | $5.83 | median price of the same kind of item |
| Food | 27617788 Roland Sardines In Tomato Sauce With Chi | $58.99 | far below comparable items | $24.69 | comparable item: Roland Sardines With Tomato Sauce, 5.5 oz (Pack of |
| Food | 37182075 Generic Suzie's Vanilla Quinoamilk Beverage, 32 | $58.80 | far below comparable items | $4.53 | median price of the same kind of item |
| Food | 130358999 Quaker Grits Instan | $58.80 | far below comparable items | $52.16 | comparable item: Quaker Grits Instan |
| Food | 147280709 Borlotti Beans | $58.71 | far below comparable items | $0.74 | comparable item: Bartolini Italian Borlotti Beans - 17.6 Oz |
| Food | 200262709 Halo Top Pancakes & Waffles Light Ice Cream, 16 fl oz Pint | $58.50 | far below comparable items | $3.88 | comparable item: Halo Top S'mores Light Ice Cream, 16 fl oz Pint |
| Food | 469789298 Halo Top Caramel Macchiato Light Ice Cream Pint, 16 fl oz | $58.50 | far below comparable items | $3.88 | comparable item: Halo Top S'mores Light Ice Cream, 16 fl oz Pint |
| Food | 530475145 Halo Top Pumpkin Pie Light Ice Cream, 16 fl oz Pint | $58.50 | far below comparable items | $3.88 | comparable item: Halo Top S'mores Light Ice Cream, 16 fl oz Pint |
| Food | 860308848 Halo Top Cinnamon Roll Light Ice Cream, 16 fl oz Pint | $58.50 | far below comparable items | $3.88 | comparable item: Halo Top S'mores Light Ice Cream, 16 fl oz Pint |
| Food | 664255409 Malher Shrimp Bouillon 0.35 oz - Consome de Camaron (Pack of 40) | $58.45 | far below comparable items | $18.36 | comparable item: (Pack of 6) Malher Shrimp Bouillon 7 oz - Consome  |
| Food | 19476540 Sonoma Dried Tomatoes, 3 oz (Pack of 12) | $58.07 | far below comparable items | $22.36 | comparable item: Racconto Sun-Dried Tomatoes, 6.5 oz, (Pack of 6) |
| Food | 173173438 Deli Component Regular Cut Penne #40 | $58.03 | far below comparable items | $29.98 | comparable item: Deli Component Penne Rigate 1/20# |
| Food | 29472826 Roland Natural Sliced Pineapple In Juice | $57.60 | far below comparable items | $3.48 | comparable item: Hansen's Natural Pineapple Juice, 64 Fl. Oz. |
| Food | 684079789 Emvi The Fair Mini Bunny Milk Chocolate, 0.5 Oz. | $57.60 | far below comparable items | $1.22 | comparable item: Emvi Chocolate The Fair Egg Barrel Bunny Milk Choc |
| Food | 22557324 Chili Man Chili No Beans, 15 Oz, (pack O | $57.26 | far below comparable items | $3.00 | comparable item: VAN CAMP'S Chili, No Beans, 15 oz. |
| Food | 44014718 Bar Grnla Apple Cnnmn Om3, 5.3 Oz (pack | $57.26 | far below comparable items | $3.67 | median price of the same kind of item |
| Food | 54308621 Boves Of Vermont Sauce Pasta 3 Cheese To | $57.10 | far below comparable items | $7.79 | comparable item: Sauce Pasta 3 Cheese Tom 24 OZ |
| Food | 17353128 Mishima Instant Miso Soup, 1.05 oz (Pack of 24) | $57.06 | far below comparable items | $38.55 | comparable item: Miko Instant Miso Soup Wakame, 6.21 oz Bag |
| Food | 129985997 Evol Chicken and Cheddar Burrito, Frozen Meal, 6 oz. | $57.02 | far below comparable items | $2.41 | comparable item: Evol Teriyaki Chicken Frozen Meal, 9 oz (Frozen) |
| Food | 174025447 Evol Cilantro Lime Chicken Burrito, Frozen Meal, 6 oz. | $57.02 | far below comparable items | $2.41 | comparable item: Evol Teriyaki Chicken Frozen Meal, 9 oz (Frozen) |
| Food | 47335285 Delallo Imported Italian Lasagna, 9 Oz, | $57.01 | far below comparable items | $2.04 | median per-unit price of comparable items |
| Food | 44014627 RICKS PICKS - Handcrafted Deli - Style Sour Pickle Spears - 24 OZ, Cas | $56.91 | far below comparable items | $3.62 | median price of the same kind of item |
| Food | 37181989 Generic Tuna Salad Ylwfin W Veg, 5 Oz (pack Of 2 | $56.64 | far below comparable items | $4.04 | comparable item: Dolores Tuna Salad Ylwfin W Veg,5Oz (Pack Of 24) |
| Food | 19476035 Reese Large Artichoke Hearts, 14 Oz (pac | $56.40 | far below comparable items | $2.73 | comparable item: Reese Hearty Large Artichoke Hearts, 14 Oz |
| Food | 24491500 Nature's Path Organic Frosted Raspberry Toaster Pastries, 11 oz (Pack  | $56.01 | far above the same kind of item | $5.00 | median per-unit price of comparable items |
| Food | 789968265 McCormick Birthday Cake Naturally Flavored Sugar and Spice Blend, 2.5  | $56.00 | far below comparable items | $6.90 | comparable item: McCormick Blueberry Vanilla Naturally Flavored Sug |
| Food | 29651652 Chicken Soup For The Soul: Christmas Che | $55.88 | far below comparable items | $46.15 | comparable item: Chicken Soup For The Soul: Christmas Che |
| Food | 100559019 Dawn Carrot Cake Mix | $55.88 | far below comparable items | $2.98 | median price of the same kind of item |
| Food | 54371746 Womens Bean Project Mix Soup 10 Bean, 13 | $55.76 | far below comparable items | $19.04 | comparable item: Lysander's Chili Bean Soup Mix, 10 Oz, ( |
| Food | 17771040 La Fuerza Flour Tortilla 8 Inch , 17 Oz. | $55.74 | far below comparable items | $0.37 | comparable item: Don Pancho Flour Tortilla 10", 19.2 oz, 8 Count |
| Food | 43941908 Enjoy Life Dark Chocolate Morsels, 9 oz, (Pack of 12 | $55.70 | far below comparable items | $3.97 | median price of the same kind of item |
| Food | 29472926 Reese Hearts Of Palm In Glass, 14.8 Oz, | $55.58 | far below comparable items | $4.29 | comparable item: Reese Hearts Of Palm, 14.8 Oz |
| Food | 54371223 Original Soupman Soup Crab & Corn Chowde | $55.30 | far below comparable items | $4.98 | median price of the same kind of item |
| Food | 17768646 Sweet Baby Ray's Original Barbecue Sauce | $55.20 | far below comparable items | $8.94 | comparable item: Sweet Baby Ray's Original Barbecue Sauce, 40 oz (P |
| Food | 906553291 Jell-O Peach Sugar Free Gelatin Mix, 0.3 oz Box (Pack of 6) | $55.19 | far below comparable items | $9.18 | comparable item: Jell-O Peach Sugar Free Gelatin Mix, 0.3 oz Box |
| Food | 21091285 Shiloh's Chicken, Seafood & Steak Bearna | $55.16 | far below comparable items | $5.15 | median price of the same kind of item |
| Food | 195517265 Campbell Macaroni & Cheese | $55.03 | far below comparable items | $7.14 | comparable item: Great Value Original Macaroni and Cheese, 2.05 oz, |
| Food | 202741285 Lamb Weston Potato 5/16 Crispy Coated | $54.98 | far below comparable items | $3.39 | median price of the same kind of item |
| Food | 374260687 Walmart Deli Mac & Cheese | $54.97 | far below comparable items | $5.98 | comparable item: Walmart Deli Mac & Cheese |
| Food | 36157070 Chicken Soup For The Soul: Lavender Rela | $54.79 | far below comparable items | $43.48 | comparable item: Chicken Soup For The Soul: Tower For The |
| Food | 37181846 Generic Zatarain's Crispy Southern Chicken Fryin | $54.70 | far below comparable items | $4.65 | comparable item: Zatarain's Crispy Southern Chicken Breading Mix, 1 |
| Food | 23810103 Mama Africa Mint Zulu Chili Sauce, 4.23 | $54.69 | far below comparable items | $22.91 | comparable item: Mama Mary's Pizza Sauce, 14 Oz, (pack Of |
| Food | 963098056 Delallo Biodynamic Ww Penne Rigate, 16 Oz6 | $54.55 | far below comparable items | $3.56 | comparable item: Delallo Biodynamic Ww Penne Rigate, 16 Oz |
| Food | 31222479 Marukome Green Onion Miso Soup, 0.96 oz, (Pack of 24) | $54.54 | far below comparable items | $4.45 | median per-unit price of comparable items |
| Food | 55292830 Augason Farms Potato Variety Kit, 6 pc | $54.52 | far below comparable items | $3.74 | median per-unit price of comparable items |
| Food | 21667993 La Jolla Dressing, French, Passover, 16 | $54.51 | far below comparable items | $19.74 | comparable item: Dressing Original French, 16 Oz. (pack O |
| Food | 54308663 California Organic Evaporated Milk, 12 oz, (Pack of 12) | $54.30 | far below comparable items | $2.38 | median price of the same kind of item |
| Food | 18086815033 Red Bull Energy Drink Sudachi Lime Summer Edition contains caffeine, t | $54.04 | far below comparable items | $3.14 | comparable item: Red Bull Energy Drink Sudachi Lime Summer Edition  |
| Food | 35177018 Pasta Trecce Dell Orto, 12 Oz (pack Of 1 | $54.00 | far below comparable items | $1.98 | comparable item: Pasta Trecce Dell Orto |
| Food | 54309295 La Tortilla Factory Tortilla Ivory Teff (Pack of 10) 6 wraps per bag | $53.95 | far below comparable items | $3.59 | median price of the same kind of item |
| Food | 250267607 4505 Cracklins, Chili & Lime, 3 Oz, Pack Of 12 | $53.93 | far below comparable items | $23.62 | median per-unit price of comparable items |
| Food | 17196729 Aloha Maid Natural Lilikoi Passion Juice Drink, 6ct (Pack of 4) | $53.80 | far below comparable items | $47.94 | comparable item: Aloha Maid Natural Guava Nectar Juice Drinks, 6ct  |
| Food | 19475638 La Preferida Authentic Refried Beans, 7 | $53.76 | far below comparable items | $19.00 | comparable item: La Sierra Refried Beans With Cheese, 15. |
| Food | 21089969 A-grosik Polish Dill Pickles, 30 Fl Oz, | $53.51 | far below comparable items | $8.30 | comparable item: Krakus Polish Dill Pickles 30 fl oz |
| Food | 29472902 Rokeach Mushroom Tomato Sauce, Low Salt, | $53.49 | far below comparable items | $2.43 | median price of the same kind of item |
| Food | 22001491 Augason Farms Gourmet Soup Variety Kit No. 10 Can 6-Pack | $53.43 | far below comparable items | $4.98 | median price of the same kind of item |
| Food | 175697260 Welch’s Antioxidant Fruit Blend, 12 oz., (8-Pack) | $53.04 | far below comparable items | $30.34 | comparable item: Welch’s Antioxidant Fruit Blend, 3lbs, (6-Pack) |
| Food | 29472984 (Pack of 12) Pacific Ultra Soy Original Non-Dairy Beverage, 32 fl oz | $52.97 | far below comparable items | $41.74 | comparable item: Pacific Foods Plain Ultra Soy Non-Dairy Beverage,  |
| Food | 23810151 Maggi Jager Schnitzel Seasoning Mix, 1.0 | $52.80 | far below comparable items | $2.48 | median price of the same kind of item |
| Food | 54065314 Nestle Carnation Evaporated Fat Free Milk, vitamins A and D added, 12  | $52.80 | far below comparable items | $1.99 | comparable item: CARNATION Fat Free Evaporated Milk 5 fl. oz. Can |
| Food | 22389317 Ucreate Annie's Homegrown Bunny Shape Pasta With | $52.72 | far below comparable items | $4.36 | median price of the same kind of item |
| Food | 19475439 Wickles Hoagie & Sub Sandwich Relish, 16 | $52.68 | far below comparable items | $4.29 | median price of the same kind of item |
| Food | 17353131 Mishima Miso Soup, 3ct (Pack of 24) | $52.66 | far below comparable items | $2.10 | comparable item: San J Soup Instant White Miso |
| Food | 22389333 Bella Terra Pasta Linguine, Wide, 16 Oz, | $52.57 | far below comparable items | $3.62 | median per-unit price of comparable items |
| Food | 21090873 Las Sevillanas Candy Mini Wafers With Go | $52.41 | far below comparable items | $5.11 | median price of the same kind of item |
| Food | 36483256 Jovial Brown Rice Pasta Spaghetti, 12 Oz | $52.29 | far below comparable items | $4.79 | comparable item: Tinkyada, Pasta Brown Rice Spaghetti, 16 oz |
| Food | 17768644 Mississippi Barbecue Sauce Original Bbq | $52.11 | far below comparable items | $4.27 | median price of the same kind of item |
| Food | 21667944 Glicks Cooking Spray, | $52.11 | far below comparable items | $2.57 | comparable item: Great Value Original Cooking Spray, 8 oz |
| Food | 55685986 CROCK POT DIP ROSTD GRLIC RED PEPPR, 1.25 OZ ( Pack of 12) | $52.11 | far below comparable items | $32.57 | comparable item: CROCK POT DIP SOUTHWEST SANTA FE, 2 OZ ( Pack of 1 |
| Food | 17193935 Garners Green Mountain Gringo Tortilla Strips, 8 oz (Pack of 12) | $52.08 | far below comparable items | $33.68 | comparable item: Green Mountain Gringo Original Tortilla Strips, 8  |
| Food | 21091254 SCHAR, PASTA,SPAGHETTI,GF 12 OZ | $52.00 | far below comparable items | $1.16 | comparable item: Skinner 12 oz Spaghetti Pasta |
| Food | 37173217 Compakmanies 091251 Communion, Celebration Cup Prefilled Juice And Waf | $51.99 | far below comparable items | $5.11 | median price of the same kind of item |
| Food | 33665371 Marukome Tofu Miso Soup, 1.01 oz, (Pack of 24) | $51.98 | far below comparable items | $19.84 | comparable item: Marukome Instant Miso Soup Tofu, 1.01 oz, 3 Packet |
| Food | 44014818 Stagg White Chili Chicken W Bn, 15 Oz ( | $51.86 | far below comparable items | $2.23 | comparable item: Hormel White Chicken Chili with Beans, 15 oz (Pack |
| Food | 340940994 Native Forest Organic Simple Coconut Milk | $51.85 | far below comparable items | $26.26 | median per-unit price of comparable items |
| Food | 17340960 Milnot Original Evaporated Milk, 12 oz (Pack of 24) | $51.77 | far below comparable items | $2.38 | median price of the same kind of item |
| Food | 19475809 Rao's Homemade Italian Peeled Tomatoes, | $51.77 | far below comparable items | $31.36 | comparable item: Viva Italia Italian Peeled Tomatoes, 28 oz, (Pack  |
| Food | 36157066 Chicken Soup For The Soul: Sweet Bloom M | $51.43 | far below comparable items | $43.48 | comparable item: Chicken Soup For The Soul: Tower For The |
| Food | 21090916 Lucini Italia Tuscan Fiery Chili Cinque | $51.09 | far below comparable items | $3.52 | median price of the same kind of item |
| Food | 17338566 More Than Gourmet Glace Sauce Roasted Duck, 1.5 oz. (Pack of 12) | $51.05 | far below comparable items | $39.06 | comparable item: More Than Gourmet Glace Roasted Chicken Stock, 1.5 |
| Food | 22557568 Cucina Antica Pasta Sauce, Garlic Marina | $50.96 | far below comparable items | $5.12 | median price of the same kind of item |
| Food | 24182620 Imagine Creamy Celery Organic Soup, 32 F | $50.96 | far below comparable items | $4.98 | median price of the same kind of item |
| Food | 29651651 Chicken Soup For The Soul: Angels Among | $50.72 | far below comparable items | $4.98 | median price of the same kind of item |
| Food | 19475533 Mam Papaul's Red Velvet Cake & Frosting | $50.57 | far below comparable items | $2.50 | comparable item: Duncan Hines Cake & Frosting Mix Red Velvet Cupcak |
| Food | 21090445 Hearty Meals Ohio Valley Vegetable Soup | $50.29 | far above the same kind of item | $4.98 | median price of the same kind of item |
| Food | 752477930 Deli Component Pizza Sauce | $50.27 | far below comparable items | $16.20 | comparable item: Due Amici Pizza Sauce, 24oz |
| Food | 21667929 Gefen Pizza Sauce, Oregano, Passover, 26 | $50.06 | far below comparable items | $20.57 | comparable item: Sauce Pizza, 12 Oz (pack Of 6) |
| Food | 17771024 Mexican La Banderita Corn Tortilla, 73.4 oz. (Pack of 6) | $50.04 | far below comparable items | $113.38 | median per-unit price of comparable items |
| Food | 47225915 Maruchan Ramen Noodle Soup, Beef, 2.25 oz, 6 Ct (5 Packs) | $50.00 | far below comparable items | $2.40 | median per-unit price of comparable items |
| Food | 47228045 Armour Vienna Sausage, Barbecue, 4.6 Oz, 6 Ct (Pack of 4) | $50.00 | far below comparable items | $5.92 | comparable item: Armour Barbecue Flavored Vienna Sausage, 4.6 oz Ca |
| Food | 47228047 Armour Vienna Sausage Original - 6 CT (Pack of 4) | $50.00 | far below comparable items | $1.48 | median price of the same kind of item |
| Food | 127922603 Dawn Angel Cake Mix | $49.97 | far below comparable items | $2.49 | comparable item: Betty Crocker Angel Food Cake Mix, 16 oz - $0.16/o |
| Food | 5332753575 Red Bull Green Edition Energy Drink, Curuba Elderflower, 12 fl. oz., 6 | $49.97 | far below comparable items | $11.52 | comparable item: Red Bull Green Edition Energy Drink, Curuba Elderf |
| Food | 13779271059 Red Bull Sugarfree Energy Drink Iced Vanilla Berry Iced Edition contai | $49.97 | far below comparable items | $3.14 | comparable item: Red Bull Sugarfree Energy Drink Iced Vanilla Berry |
| Food | 2476279553 POP Foodies Hostess 4 pack (Cupcakes/ Ding Dongs/ HoHos/ Twinkies) | $49.95 | far below comparable items | $3.48 | median price of the same kind of item |
| Food | 166861442 Deli Component Garden Rotini #63 | $49.93 | far below comparable items | $6.23 | comparable item: Great Value Garden Rotini, 16 oz |
| Food | 17353133 Gayelord Hauser's Instant Vegetable Broth, 4 oz (Pack of 12) | $49.70 | far below comparable items | $22.08 | median per-unit price of comparable items |
| Food | 47335320 Heinz Curry Canned Beans, 13.7 oz | $49.61 | far below comparable items | $1.17 | comparable item: Ranch Style Beans, Canned Beans, 26 oz. |
| Food | 27617702 Quaker Masa Harina De Maiz Corn Tortilla | $49.09 | far below comparable items | $3.59 | median price of the same kind of item |
| Food | 22172329 The Cheese Lover's Favorite | $48.65 | far below comparable items | $8.00 | comparable item: Cheese Varieties |
| Food | 17770986 Ragin' Cajun Spicy Sweet Jalapeno Relish | $48.14 | far below comparable items | $21.02 | comparable item: Sechler's Jalapeno Sweet Relish, 16 Fl O |
| Food | 21667901 Farmo Pasta Gluten Fr | $48.00 | far below comparable items | $35.79 | comparable item: Farmo Macaroni Pasta, 14 Oz, (pack Of 12 |
| Food | 185962185 Marketside Large Vegetable Relish Tray | $48.00 | far below comparable items | $32.07 | comparable item: Marketside Medium Vegetable Relish Tray |
| Food | 386387005 Red Bull Sugarfree Energy Drink contains caffeine, taurine, some B-vit | $47.98 | far below comparable items | $2.12 | comparable item: Red Bull Sugarfree Energy Drink contains caffeine, |
| Food | 838269775 Banana MegaOne Meals - 15 Meals 2.4 lbs | $47.94 | far below comparable items | $16.80 | median per-unit price of comparable items |
| Food | 17770549 Osem Homestyle Golden Crisp Bread Crumbs | $47.88 | far below comparable items | $2.97 | comparable item: Osem Homestyle Bread Crumbs Golden Crisp, 15.0 OZ |
| Food | 21090387 Farmer's Market Organic Pumpkin, 15 oz, (Pack of 12) | $47.76 | far below comparable items | $30.01 | comparable item: Great Value Organic 100% Pumpkin, 15 oz |
| Food | 17768453 Six Gun Ol' Hired Hand Original Chili, 4 | $47.71 | far below comparable items | $3.52 | median price of the same kind of item |
| Food | 235826110 Walmart Deli Macaroni With Cheddar | $47.68 | far below comparable items | $4.98 | comparable item: Walmart Deli Macaroni With Cheddar |
| Food | 24491498 Nature's Path Organic Frosted Chocolate Toaster Pastries, 6 ct (Pack o | $47.66 | far below comparable items | $26.61 | median per-unit price of comparable items |
| Food | 24491520 Maggi Sauerbraten Seasoning Mix, 1.62 Oz | $47.43 | far below comparable items | $1.83 | comparable item: Lawry's Chili Seasoning Mix, 1.48 Oz (p |
| Food | 21091185 Puckered Pickle Co. Kosher Dill Pickle Spears, 24 oz, (Pack of 12) | $47.31 | far below comparable items | $35.83 | comparable item: Kosher Dill Spears, 24 oz. (Pack of 12) |
| Food | 1834195479 Campbell's Chunky Classic Chicken Noodle Soup - 15.25 fl oz - 8 / Cart | $47.25 | far below comparable items | $6.76 | comparable item: Campbells Condensed Campbells Chicken Noodle Famil |
| Food | 54308829 Delallo Pasta Gluten Free Crn&rce Fusill | $47.05 | far below comparable items | $42.52 | comparable item: Delallo Pasta Gluten Free Crn&rce Elbow, |
| Food | 485492093 Cast Iron Chili Mac | $47.05 | far below comparable items | $20.93 | comparable item: Allergaroo Chili Mac, 8 oz (Pack of 6) |
| Food | 3397227620 Peeps Color Twist Ba | $47.04 | far below comparable items | $1.86 | median price of the same kind of item |
| Food | 47913125 Silver Gelatin Sheets - Avg. 350-400 Sheets/box | $47.00 | far below comparable items | $3.43 | median per-unit price of comparable items |
| Food | 19475881 Sun Luck Stir Fry Mixed Vegetables, 10 O | $46.91 | far below comparable items | $15.60 | comparable item: Ka Me Mixed Stir-Fry Vegetables, 15 oz, (Pack of 6 |
| Food | 749684676 4505 Meats Chicharrones BBQ Seasoned Fried Pork Rinds 1.1 oz | $46.55 | far below comparable items | $1.71 | comparable item: 4505 Chicharrones Fried Pork Rinds, Smokehouse Bbq |
| Food | 29472691 Seasons Marinated Artichoke Hearts, 12 O | $46.31 | far below comparable items | $29.30 | comparable item: Mezzetta Marinated Artichoke Hearts, 6.5 |
| Food | 22389285 123 Gluten Free Cookie Mix, Chewy Chiple | $46.11 | far below comparable items | $5.87 | comparable item: Hodgson Mill Gluten Free Cookie Mix, 12 oz |
| Food | 192515172 Roland Grilled Roman Artichoke Hearts | $46.02 | far below comparable items | $7.47 | comparable item: Roland Grilled Artichoke Hearts, 8.3 Oz |
| Food | 21667919 Gefen Peach Sliced, L | $45.94 | far below comparable items | $38.68 | comparable item: Gefen Sliced Potato, 15 Oz, (pack Of 24) |
| Food | 580261146 Phillips Pasteurized Canned Lump Crab Meat, 16 oz. | $45.88 | far below comparable items | $4.01 | comparable item: Fortune Brand Canned Crab Meat, 6 Oz, 24 Ct |
| Food | 6921204598 OLIPOP 6g Fiber Prebiotic Soda, Strawberry Vanilla, 12 fl oz, 4 Pack,  | $45.77 | far below comparable items | $9.12 | comparable item: OLIPOP Prebiotic Soda, Strawberry Vanilla, 12 fl o |
| Food | 6925003428 OLIPOP 6g Fiber Prebiotic Soda, Cherry Cola, 12 fl oz, 4 Pack, Shelf S | $45.77 | far below comparable items | $9.12 | comparable item: OLIPOP 6g Fiber Prebiotic Soda, Cherry Cola, 12 fl |
| Food | 6935852499 OLIPOP 6g Fiber Prebiotic Soda, Ginger Ale, 12 fl oz, 4 Pack, Shelf St | $45.77 | far below comparable items | $11.71 | comparable item: OLIPOP MINIs 3g Fiber Prebiotic Soda, Ginger Ale,  |
| Food | 15826115450 OLIPOP 6g Fiber Prebiotic Soda, Citrus Rush, 12 fl oz, 4 Pack, Shelf S | $45.77 | far below comparable items | $20.76 | comparable item: OLIPOP 6g Fiber Prebiotic Soda, Cirtus Rush, 12 fl |
| Food | 21366368179 OLIPOP 6g Fiber Prebiotic Soda, Raspberry Sherbet, 12 fl oz, 4 Pack, S | $45.77 | far below comparable items | $9.12 | comparable item: OLIPOP 6g Fiber Prebiotic Soda, Raspberry Sherbet, |
| Food | 46264997 Duff Purple Rain Cake Mix 18.25 oz | $45.74 | far below comparable items | $3.28 | comparable item: Buff Goldman Purple Rain Premium Cake Mix, 18.25 o |
| Food | 54135767 Clif Bar Electrolyte Chews, Tropical Punch, 18 CT | $45.72 | far below comparable items | $23.33 | median per-unit price of comparable items |
| Food | 19475675 Westbrae Natural Organic Black Beans, 25 | $45.60 | far below comparable items | $2.79 | median price of the same kind of item |
| Food | 19476004 Delallo Artichoke Hearts In Brine, 13.75 | $45.60 | far below comparable items | $4.01 | median price of the same kind of item |
| Food | 125040267 Red Bull Energy Drink Tropical Yellow Edition contains caffeine, tauri | $45.58 | far below comparable items | $1.75 | comparable item: Red Bull Energy Drink Tropical Yellow Edition cont |
| Food | 297276472 Red Bull Energy Drink Watermelon Red Edition contains caffeine, taurin | $45.58 | far below comparable items | $1.75 | comparable item: Red Bull Energy Drink Watermelon Red Edition conta |
| Food | 350478323 Red Bull Energy Drink Strawberry Apricot Amber Edition contains caffei | $45.58 | far below comparable items | $1.81 | comparable item: Red Bull Energy Drink Strawberry Apricot Amber Edi |
| Food | 401071555 Red Bull Energy Drink Coconut Berry Coconut Edition contains caffeine, | $45.58 | far below comparable items | $2.64 | comparable item: Red Bull Energy Drink Coconut Berry Coconut Editio |
| Food | 681134790 Red Bull Energy Drink contains caffeine, taurine, some B-vitamins, and | $45.58 | far below comparable items | $2.00 | comparable item: Red Bull Energy Drink contains caffeine, taurine,  |
| Food | 812460246 Red Bull Energy Drink Strawberry Apricot Amber Edition contains caffei | $45.58 | far below comparable items | $1.81 | comparable item: Red Bull Energy Drink Strawberry Apricot Amber Edi |
| Food | 832535630 Red Bull Energy Drink Watermelon Red Edition contains caffeine, taurin | $45.58 | far below comparable items | $1.75 | comparable item: Red Bull Energy Drink Watermelon Red Edition conta |
| Food | 5332753573 Red Bull Red Edition Sugarfree Energy Drink, Watermelon, 80mg Caffeine | $45.58 | far below comparable items | $2.86 | comparable item: Red Bull Red Edition Sugarfree Energy Drink, Water |
| Food | 23809921 Annie's Homegrown Sour Cream & Onion Che | $45.47 | far below comparable items | $3.60 | comparable item: The Good Crisp Sour Cream And Onion, 5.6 Oz |
| Food | 42371492 Pasta Kanten, 0.5 Oz (pack Of 6) | $45.43 | far below comparable items | $0.98 | comparable item: Miracle Noodle Kanten Pasta, .5 Ounce (p |
| Food | 19475912 Allens Medium Green Lima Beans, 15.25 Oz | $45.36 | far below comparable items | $13.20 | comparable item: Del Monte Green Lima Beans, 15.25 oz |
| Food | 22389302 Arrowhead Mills Stuffing Mix Herb Organi | $45.08 | far below comparable items | $3.15 | comparable item: Arrowhead Mills Organic Savory Herb Stuffing Mix,  |
| Food | 21925647 CLIF BLOKS Tropical Punch Flavor with Caffeine Plant Based Energy Chew | $45.00 | far below comparable items | $21.03 | comparable item: CLIF BAR Cool Mint Chocolate Flavor with Caffeine  |
| Food | 54308874 Dollop Gourmet Frosting Peanutbutter Coo | $44.96 | far below comparable items | $3.37 | median price of the same kind of item |
| Food | 54308875 Dollop Gourmet Frosting Vanilla Madagasc | $44.96 | far below comparable items | $27.71 | comparable item: Cherrybrook Kitchen Vanilla Frosting Rea |
| Food | 24216781 La Comadre Flour Tortilla 8 Inch , 15 Oz | $44.91 | far below comparable items | $1.89 | median per-unit price of comparable items |
| Food | 19475903 The Allens Seasoned Turnip Greens, 14 Oz | $44.68 | far below comparable items | $1.48 | comparable item: The Allens Seasoned Turnip Greens, 14 Oz |
| Food | 55212003 Hatch Mild Red Enchilada Sauce, 15 oz | $44.54 | far below comparable items | $2.26 | comparable item: Old El Paso Red Enchilada Sauce, Mild, 14 Oz |
| Food | 21667871 Colemans Lamb Hotpot Sauce Mix, 1.4 Oz, | $44.49 | far below comparable items | $0.64 | comparable item: Colemans Parsley Sauce Mix, 0.7 Oz, (pac |
| Food | 27617716 Roland Marinated Artichoke Hearts, 12 Oz | $44.41 | far below comparable items | $1.83 | comparable item: Artichoke Hearts, Marinated, 12 Oz. (pac |
| Food | 11988942 Dunkin’ Midnight Dark Roast Ground Coffee, 11 oz Bag | $44.35 | far below comparable items | $8.33 | comparable item: Dunkin’ Midnight Dark Roast Ground Coffee, 16.5 oz |
| Food | 20525377 Dunkin' Pumpkin Spice Artificially Flavored Ground Coffee, 11 oz Bag | $44.35 | far below comparable items | $40.65 | comparable item: Dunkin' Vanilla Artificially Flavored Ground Coffe |
| Food | 40515319 Dunkin’ Cinnamon Roll Artificially Flavored Ground Coffee, 11 oz Bag | $44.35 | far below comparable items | $17.34 | comparable item: Dunkin’ Gingerbread Artificially Flavored Coffee,  |
| Food | 156382364 Dunkin’ S’mores Artificially Flavored Ground Coffee, 11 oz Bag | $44.35 | far below comparable items | $17.34 | comparable item: Dunkin’ Gingerbread Artificially Flavored Coffee,  |
| Food | 339421819 Dunkin’ Chocolate Covered Strawberry Ground Coffee, 11 oz bag | $44.35 | far below comparable items | $10.99 | comparable item: Dunkin’ Cold Ground Coffee, 10 oz Bag |
| Food | 696843492 Dunkin’ Caramel Nut Fudge Artificially Flavored Ground Coffee, 11 oz B | $44.35 | far below comparable items | $26.93 | comparable item: Dunkin’ Caramel Nut Fudge Artificially Flavored Co |
| Food | 1658828244 Dunkin Holiday Blend Ground Coffee, 11 oz. bag | $44.35 | far below comparable items | $11.20 | comparable item: Coffee - Holiday Blend - Ground - 12oz. |
| Food | 17065118934 Dunkin’ Turtle Love Ground Coffee, 11 oz Bag | $44.35 | far below comparable items | $10.99 | comparable item: Dunkin’ Cold Ground Coffee, 10 oz Bag |
| Food | 19322169566 Dunkin’ Pistachio Artificially Flavored Ground Coffee, 11 oz Bag | $44.35 | far below comparable items | $17.34 | comparable item: Dunkin’ Gingerbread Artificially Flavored Coffee,  |
| Food | 19621572429 Dunkin’ Frosted Sugar Cookie Artificially Flavored Ground Coffee, 11 o | $44.35 | far below comparable items | $17.34 | comparable item: Dunkin’ Gingerbread Artificially Flavored Coffee,  |
| Food | 225276269 Asiago Pasta Primav | $43.99 | far below comparable items | $23.49 | comparable item: Pasta Orechiette, 16 Oz (pack Of 12) |
| Food | 21090525 Gefen Original Classic Barbecue Sauce, 2 | $43.96 | far below comparable items | $10.94 | comparable item: Spring Creek Barbeque Classic Barbecue Sauce, 18 o |
| Food | 408527686 Annie's Homegrown Microwavable Gluten-Free Mac & Cheese With Real Aged | $43.89 | far below comparable items | $5.31 | comparable item: Annie's Real Aged Cheddar Microwave Mac and Cheese |
| Food | 19476291 Rose & Ivy Delightfully Decedent Peach L | $43.74 | far below comparable items | $4.07 | median price of the same kind of item |
| Food | 54371262 Pantry Club Onion Chive Dip Mix, 0.91 oz, (Pack of 12) | $43.68 | far below comparable items | $2.83 | median per-unit price of comparable items |
| Food | 24182439 Nature's Path Organic Frosted Strawberry Toaster Pastries, 6 Ct | $43.56 | far below comparable items | $3.56 | comparable item: Nature's Path Organic Toaster Pastries, Frosted Be |
| Food | 22001483 Augason Farms Freeze Dried Peas Can, Emergency Food Supply, Everyday M | $43.17 | far below comparable items | $21.99 | comparable item: Augason Farms Freeze Dried Sweet Corn Can, Emergen |
| Food | 54309123 Imagine Gravy Turkey Roasetd Organic, 13 | $42.99 | far below comparable items | $2.94 | median price of the same kind of item |
| Food | 17768442 French's Turkey Gravy Mix, 0.88 oz (Pack of 4) | $42.96 | far below comparable items | $3.92 | comparable item: Great Value Turkey Gravy Mix, 0.87 oz |
| Food | 17768443 French's Mushroom Gravy Mix, 0.75 oz (Pack of 4) | $42.96 | far below comparable items | $8.36 | comparable item: Great Value: Mushroom Gravy Mix, 0.75 oz |
| Food | 17768444 French's Pork Gravy Mix, 0.75 oz (Pack of 4) | $42.96 | far below comparable items | $8.59 | comparable item: McCormick Pork Gravy Mix, 0.87 OZ (Pack of 4) |
| Food | 15553607062 MiO Lemonade Zero Sugar Liquid Water Enhancer, 3.24 fl oz | $42.76 | far below comparable items | $4.47 | comparable item: MiO Lemonade Zero Sugar Liquid Water Enhancer, 3.2 |
| Food | 55351523 Bari Butter Olive Oil, 8.45 fl oz, 6 pack | $42.43 | far below comparable items | $33.08 | comparable item: Filippo Berio Olive Oil 8.4 fl oz |
| Food | 19476015 Fanci Food Quartered Artichoke Hearts, 1 | $41.88 | far below comparable items | $38.89 | comparable item: Artichoke Hearts , 13.75 Oz. (pack Of |
| Food | 19475711 Eden No Salt Added White Kidney Beans, 1 | $41.52 | far below comparable items | $2.66 | comparable item: Eden Organic Cannellini White Kidney Beans, No Sal |
| Food | 185053584 OliveNation Gourmet Madagascar Vanilla Beans, 10 Beans | $41.45 | far below comparable items | $2.64 | median price of the same kind of item |
| Food | 389092596 Gold Medal Enriched Bleached & Presifted Self-Rising Flour, 32 Oz | $41.42 | far below comparable items | $8.96 | comparable item: Self Rising Flour Bleached/Enriched/Presifted 5 lb |
| Food | 24182441 Nature's Path Organic Unfrosted Strawberry Toaster Pastries, 6 ct | $41.16 | far below comparable items | $3.51 | comparable item: Nature's Path Organic Unfrosted Berry Strawberry T |
| Food | 23809920 Good Seasons Garlic Herb Dressing Recipe Seasoning Mix, 0.75 oz Packet | $41.13 | far below comparable items | $1.38 | comparable item: Good Seasons Garlic & Herb Salad Dressing & Recipe |
| Food | 17236023 Manischewitz Fine Egg Noodles | $40.78 | far below comparable items | $1.78 | comparable item: Manischewitz Fine Egg Noodles, 12 oz |
| Food | 17768433 Durkee Turkey Gravy Mix, 0.87 oz (Pack of 4) | $40.56 | far below comparable items | $3.88 | comparable item: Great Value Turkey Gravy Mix, 0.87 oz |
| Food | 893412353 YummyArt Artisan Frosting Sheets 24 sheets - 17in x 11in | $40.49 | far below comparable items | $26.93 | comparable item: YummyArt Artisan Frosting Sheets 24 sheets - 8.5in |
| Food | 21090386 Etnia Merquen Smoked Chili Seasoning, 1 oz, (Pack of 6) | $40.37 | far below comparable items | $6.96 | comparable item: Williams Seasoning - Chili, 1 oz. |
| Food | 24491515 Maggi Hackbraten Seasoning Mix, 3.11 Oz, | $40.33 | far below comparable items | $17.45 | comparable item: Maggi Sofrito Seasoning Paste, 2.82 Oz, |
| Food | 27617894 Eko Mak Fine Nest Egg Noodles, 17.65 Oz, | $40.13 | far below comparable items | $4.44 | comparable item: Ronco Fine Egg Noodles, 12 Oz |
| Food | 115370199 Kitchen Accomplice Reduced Sodium Chicken Broth Concentrate, 12 oz | $40.09 | far below comparable items | $4.42 | comparable item: Kitchen Accomplice Broth Concentrate Chicken Reduc |
| Food | 49909677 Lay's Kettle Cooked 40% Less Fat Cream Cheese & Chive Potato Chips, 8  | $40.02 | far below comparable items | $3.48 | comparable item: Lay's Kettle Cooked Potato Chips, 40% Less Fat, Cr |
| Food | 49909683 Lay's Kettle Cooked Lattice Cut Sea Salt Potato Chips, 7 Oz. | $40.02 | far below comparable items | $5.09 | comparable item: Lay's Kettle Cooked Lattice Cut Potato Chips, Sea  |
| Food | 33652949 Plum Kids Organic Yo' Drops Berry Blast Crunchable Yogurt, 1.25 oz, (P | $40.00 | far below comparable items | $3.64 | median per-unit price of comparable items |
| Food | 52715119 Peas - Early Alaska Seed Packet - Collec | $39.99 | far below comparable items | $3.35 | median price of the same kind of item |
| Food | 239281632 Personalized Birthday Countdown Candle | $39.99 | far below comparable items | $3.83 | median price of the same kind of item |
| Food | 293825886 FlexFrost Lace Sheets - (20 lacy white frosting sheets) | $39.99 | far below comparable items | $25.12 | comparable item: FlexFrost Lace Sheets - (20 lacy white frosting sh |
| Food | 1095516270 ReadyWise Simple Kitchen Mashed Potatoes 45 Serving Can | $39.99 | far below comparable items | $2.00 | median price of the same kind of item |
| Food | 22389287 Albertos Egg Noodles, Italian Garlic, 16 | $39.94 | far below comparable items | $2.98 | median price of the same kind of item |
| Food | 17804125 La Banderita Whole Wheat Fajita Tortilla | $39.73 | far below comparable items | $3.59 | median price of the same kind of item |
| Food | 17769435 Walden Farms French Dressing, 12 Oz (pac | $39.59 | far below comparable items | $3.71 | comparable item: Girard's Original French Dressing, 12 oz (Pack of  |
| Food | 194897122 Jell-O Raspberry Sugar Free Gelatin Mix 0.3 oz Box (Pack of 6) | $39.32 | far below comparable items | $7.92 | comparable item: Jell-O Raspberry Sugar Free Gelatin Mix, 0.3 oz Bo |
| Food | 293059544 Jell-O Lime Sugar Free Gelatin Mix 0.3 oz Box (Pack of 6) | $39.32 | far below comparable items | $8.88 | comparable item: Jell-O Lime Sugar Free Gelatin Mix, 0.3 oz Box |
| Food | 408640557 Jell-O Black Cherry Sugar Free Gelatin Mix, 0.3 oz Box (Pack of 6) | $39.32 | far below comparable items | $8.34 | comparable item: Jell-O Black Cherry Sugar Free Gelatin Mix, 0.3 oz |
| Food | 617362778 Jell-O Lemon Sugar Free Gelatin Mix 0.3 oz Box (Pack of 6) | $39.32 | far below comparable items | $6.48 | comparable item: Jell-O Lemon Sugar Free Gelatin Mix, 0.3 oz Box |
| Food | 34781080 Reese Premium Croutons - Onion and Garlic - 6 oz. | $39.31 | far below comparable items | $2.66 | comparable item: Reese Onion & Garlic Croutons, 6 oz (Pack of 12) |
| Food | 531364559 Deli Component Del Verde Penne Rigate | $39.18 | far below comparable items | $29.98 | comparable item: Deli Component Penne Rigate 1/20# |
| Food | 14588809 Gatorade Frost Thirst Quencher Riptide Rush Sports Drink, 20 fl oz, 1  | $38.99 | far below comparable items | $5.70 | comparable item: Gatorade Thirst Quencher Frost Sports Drink, Ripti |
| Food | 17353033 G. Washington's Golden Seasoning & Broth, 1 oz (Pack of 24) | $38.99 | far below comparable items | $30.11 | comparable item: G. Washington's Brown Seasoning And Broth, 1.1 oz  |
| Food | 47335330 Organic Macaroni & White Cheddar | $38.88 | far below comparable items | $2.24 | comparable item: STOUFFER'S White Cheddar Macaroni & Cheese 12 oz B |
| Food | 55212038 Las Palmas Medium Enchilada Sauce, 19 oz | $38.82 | far below comparable items | $2.82 | comparable item: Las Palmas Medium Green Chile Enchilada Sauce, 19  |
| Food | 17768421 Golden Dipt Extra Crispy Chicken Fry Mix, 8 oz (Pack of 8) | $38.80 | far below comparable items | $16.90 | comparable item: McCormick Golden Dipt Seafood Fry Mix, 10 oz |
| Food | 19476091 Muir Glen Fire-roasted Diced Tomatoes, 2 | $38.68 | far below comparable items | $3.49 | comparable item: Muir Glen Organic Diced Fire Roasted Tomatoes, 28  |
| Food | 892787249 Santa Fe Fat Free Vegetarian Instant Refried Beans 6 oz | $38.49 | far below comparable items | $0.72 | comparable item: El Ebro Refried Beans Fat Free 16oz |
| Food | 37181830 Fresh Gourmet Italian Seasoned Croutons, 0.5 oz | $38.45 | far below comparable items | $3.63 | median price of the same kind of item |
| Food | 17338773 Eden Organic Chili with Great Northern Beans, Barley & Spices, 12 oz | $38.28 | far below comparable items | $3.54 | comparable item: Eden Organic Great Northern Beans, No Salt Added,  |
| Food | 19476537 Carmelina Italian Cannellini Beans, 14.2 | $38.16 | far below comparable items | $20.47 | comparable item: Beans, Cannellini, 15.5 Oz. (pack Of 12) |
| Food | 35176787 Mix Gf Pncke Apple Cnnmn, 13 Oz (pack Of | $37.89 | far below comparable items | $5.44 | comparable item: Granola Gf Apple, 12 Oz (pack Of 6) |
| Food | 535781005 Purely Elizabeth Banana Nut Butter Grain-Free Granola, 8 oz | $37.76 | far below comparable items | $8.50 | comparable item: Purely Elizabeth Grain-Free Nut Granola, Banana Nu |
| Food | 17770977 Sylvia's Restaurant Mixed Greens, 14.5 O | $37.69 | far below comparable items | $3.20 | comparable item: Allens Mixed Greens 14 oz Can |
| Food | 17353193 Rapunzel Vegetable Broth, 4.41 oz (Pack of 6) | $37.56 | far below comparable items | $5.64 | median per-unit price of comparable items |
| Food | 19475623 La Preferida Authentic Refried Beans, 16 oz | $37.48 | far below comparable items | $1.89 | comparable item: La Preferida Authentic Refried Beans, 30 oz (Pack  |
| Food | 54309421 Modern Table Rotini Red Lentil Sotwest, | $37.44 | far below comparable items | $3.53 | median price of the same kind of item |
| Food | 54309422 Modern Table Penne Red Lentil Italian, 1 | $37.44 | far below comparable items | $3.53 | median price of the same kind of item |
| Food | 861928933 Deli Component Del Verde Spaghetti | $37.20 | far below comparable items | $28.61 | comparable item: Del Verde Spaghetti Pasta, 16 Oz, 12ct |
| Food | 55211975 Daiya Cheddar Cheezy Macaroni, Dairy Fre | $37.19 | far below comparable items | $3.24 | median price of the same kind of item |
| Food | 17769147 Thymes Thai Chili Roasted Garlic Dipping | $37.16 | far below comparable items | $9.64 | comparable item: McCormick Fire Roasted Garlic Chili, 8 OZ (Pack of |
| Food | 19475721 Eden Organic Spicy Refried Black Beans, | $37.08 | far below comparable items | $2.79 | median price of the same kind of item |
| Food | 608580319 McCormick Golden Dipt Fry Easy Seasoned Chicken Fry Mix, Original Home | $37.05 | far below comparable items | $27.84 | comparable item: McCormick Golden Dipt Fry Easy Onion Ring Seasoned |
| Food | 47335314 Goya Home-style Refried Black Beans, 15 | $36.99 | far below comparable items | $1.33 | comparable item: Goya Goya Refried Black Beans, 16 oz |
| Food | 21090905 Los Chileros Red Enchilada Sauce Mix, 4 | $36.94 | far below comparable items | $1.38 | comparable item: La Preferida Enchilada Sauce Mix, 1.5 oz (5 pack) |
| Food | 149522222 Deli Component Tomato Sauce | $36.84 | far below comparable items | $0.98 | comparable item: Hunt's Tomato Sauce, 8 oz |
| Food | 38302921 Heinz Spaghetti In Tomato Sauce, 13.3oz (376g) | $36.75 | far below comparable items | $1.32 | comparable item: La Preferida Spaghetti & Meatballs In Tomato Sauce |
| Food | 21090497 Gefen Mandarin Oranges Broken Segments, | $36.69 | far below comparable items | $26.60 | comparable item: Lieber's Broken Mandarin Orange Segments |
| Food | 21090500 Gefen Mandarin Oranges Whole Segments, 1 | $36.69 | far below comparable items | $13.17 | comparable item: Roland Mandarin Oranges In Water, Whole |
| Food | 19987355637 Gatorade Cannister Bundle | $36.54 | far below comparable items | $16.35 | comparable item: Atkins Value Bundle |
| Food | 19475906 The Allens Seasoned Mixed Greens, 14 Oz | $36.37 | far below comparable items | $1.48 | comparable item: The Allens Seasoned Turnip Greens, 14 Oz |
| Food | 17339755 Cherrybrook Kitchen Gluten Free Yellow Cake Mix, 16.4 oz Box | $35.95 | far below comparable items | $2.15 | comparable item: Pillsbury Gluten Free Yellow Cake Mix, 17 oz - $0. |
| Food | 19476064 Westbrae Natural Fresh Cut Green Beans, | $35.88 | far below comparable items | $2.42 | median price of the same kind of item |
| Food | 54309120 Imagine Gravy Beef Organic, 13.5 Fo (pac | $35.87 | far below comparable items | $4.58 | comparable item: Imagine Organic Savory Beef Gravy, 13.5 fl oz Cart |
| Food | 17768802 Victoria Red Enchilada Sauce Traditional | $35.76 | far below comparable items | $4.45 | comparable item: GOYA Red Enchilada Sauce, 8 oz |
| Food | 37182225 Generic Boulder Canyon Natural Foods Sour Cream | $35.76 | far below comparable items | $3.25 | median price of the same kind of item |
| Food | 47335621 Zatarains New Orleans Style Rice Pudding | $35.65 | far below comparable items | $3.38 | median price of the same kind of item |
| Food | 17197194 Crunchies 100% Organic Peas, 2.25 oz (Pack of 6) | $35.57 | far below comparable items | $1.64 | comparable item: Great Value Organic Peas, 15 oz |
| Food | 29472974 PET EVAPORATED MILK 12 OZ (Pack Of 4) | $35.52 | far below comparable items | $14.21 | comparable item: PET Evaporated Milk, 5 oz |
| Food | 335053702 Inkedibles Bartender Frosting Sheets (24 Sheets Legal Size 8 x 14 inch | $35.52 | far below comparable items | $29.18 | comparable item: Inkedibles Bartender Frosting Sheets 24 sheets: Pr |
| Food | 102944712 Nestle Carnation Vitamin D Added Evaporated Milk, 97 fl oz, 96 Serving | $35.20 | far below comparable items | $6.40 | comparable item: Nestle Carnation Vitamin D Added Evaporated Milk 5 |
| Food | 24491558 Cento Sliced Pimientos, 4 Oz, (pack Of 1 | $35.12 | far below comparable items | $1.83 | comparable item: Dromedary Sliced Pimientos, 4 oz |
| Food | 54308604 Blue Runner Beans Navy Creole Cream Styl | $34.99 | far below comparable items | $2.64 | median price of the same kind of item |
| Food | 15490222924 Betty Crocker Dunkaroos Sugar Cookie Mix, Rainbow + Marshmallow, 12.6  | $34.99 | far below comparable items | $2.96 | comparable item: Betty Crocker Dunkaroos Sugar Cookie Mix, Rainbow  |
| Food | 21090118 Bechtle Traditional German Broad Egg Noodles, 17.6 oz | $34.98 | far below comparable items | $4.72 | comparable item: Pack of 12, Bechtle Traditional German Egg Pasta S |
| Food | 17769440 Walden Farms Asian Calorie-free Dressing | $34.95 | far below comparable items | $4.12 | comparable item: Walden Farms Calorie-Free Russian Dressing, 12 oz  |
| Food | 17768435 Hain Pure Foods Vegetarian Brown Gravy M | $34.93 | far below comparable items | $27.77 | comparable item: Lawry's Brown Gravy Mix, 0.88 Oz (pack |
| Food | 756078130 Foodstirs Minute Mug Cake Mix Molten Chocolate Chip, 6/2.65Oz, Pack Of | $34.85 | far below comparable items | $7.44 | comparable item: Foodstirs Mug Cake Mix, Organic Molten Chocolate C |
| Food | 17339800 Santini Evaporated Milk, 12 oz. (Pack of 24) | $34.77 | far below comparable items | $2.38 | median price of the same kind of item |
| Food | 700286875 Black & White Evaporated Milk, Extra Creamy, 13 Fl Oz, 24 Ct | $34.75 | far below comparable items | $1.38 | comparable item: Suiza Creamy Evaporated Milk, 12 Fl Oz Can |
| Food | 19864159146 Deli Component Whole Kernel Corn | $34.73 | far below comparable items | $12.44 | comparable item: Deli Component Whole Kernel Corn |
| Food | 21091569 Walnut Acres Maple & Onion Baked Beans, | $34.68 | far below comparable items | $18.10 | comparable item: Walnut Acres Baked Beans, 15 Oz (pack Of |
| Food | 859640904 Mother Earth Products Medley-Instant Beans Value Quart Jars | $34.67 | far below comparable items | $10.42 | median per-unit price of comparable items |
| Food | 999989806 Medley-Instant Beans Value quart jars | $34.67 | far below comparable items | $10.42 | median per-unit price of comparable items |
| Food | 19476257 Happy Baby Happy Melts Organic Strawberry Yogurt Snacks, 1 oz (Pack of | $34.40 | far below comparable items | $4.76 | median per-unit price of comparable items |
| Food | 47502617 Eden Navy Beans, Or | $34.24 | far below comparable items | $24.11 | comparable item: Eden Garbanzo Beans |
| Food | 54309124 Imagine Gravy Mushroom Wild Organic, 13. | $34.22 | far below comparable items | $3.99 | comparable item: Imagine Organic Vegan Wild Mushroom Gravy, 13.5 fl |
| Food | 31197502 Joyce Chen Fermented Black Beans, 1.75 oz, (Pack of 6) | $34.00 | far below comparable items | $1.49 | comparable item: Bioitalia Black Beans, 14 oz |
| Food | 130481042 Paesana Gravy Sicil | $33.98 | far below comparable items | $2.94 | median price of the same kind of item |
| Food | 47335234 Cake Boss Get Your Frosting On Viva Vani | $33.94 | far below comparable items | $3.37 | median price of the same kind of item |
| Food | 47335236 Cake Boss Get Your Frosting On Whole Lot | $33.94 | far below comparable items | $3.37 | median price of the same kind of item |
| Food | 29472924 Reese Grilled Marinated Artichoke Hearts | $33.77 | far below comparable items | $2.16 | comparable item: Reese Artichoke Hearts, Grilled Marinated, 7.5 oz. |
| Food | 47335204 Back To Nature Organic Alphabet Macaroni | $33.49 | far below comparable items | $3.24 | median price of the same kind of item |
| Food | 19475970 Delallo Diced Tomatoes With Basil In Hea | $33.48 | far below comparable items | $14.92 | comparable item: Diced Tomatoes & Jalapenos, 10 Oz (pack |
| Food | 21667991 La Feria Del Sabor White Corn Tortillas, | $33.45 | far below comparable items | $26.57 | comparable item: La Feria Del Sabor White Corn Tortillas, |
| Food | 54065316 Nestle Carnation Evaporated Milk, Gluten-Free, 2 Tbsp. (30mL) per Serv | $33.12 | far below comparable items | $2.38 | median price of the same kind of item |
| Food | 19475712 Eden Baked Beans With Sweet Sorghum, 15 | $32.97 | far below comparable items | $2.99 | comparable item: Eden Organic Sweet Sorghum Baked Beans, 15 Oz. |
| Food | 24182607 Cracovia Mediterranean Tuna Salad, 6.34 | $32.74 | far below comparable items | $3.07 | median price of the same kind of item |
| Food | 54309022 Glory Foods Seasoned Southern Style Mixed Greens 27 oz | $32.48 | far below comparable items | $2.52 | comparable item: Glory Foods Seasoned Southern Style Mixed Greens,  |
| Food | 765831760 Glory Foods Seasoned Southern Style Mixed Greens 27 Oz | $32.48 | far below comparable items | $2.52 | comparable item: Glory Foods Seasoned Southern Style Mixed Greens,  |
| Food | 55555718 Campbell's Chunky Soup, Microwavable Bow | $32.38 | far below comparable items | $2.58 | comparable item: Campbell's Chunky Microwavable Soup, Hearty Cheese |
| Food | 19475893 The Allens Blackeye Peas With Bacon, 15. | $32.32 | far below comparable items | $2.23 | median price of the same kind of item |
| Food | 36760949 Gravy Turkey All Natural, 12 Oz (pack Of | $32.06 | far below comparable items | $22.07 | comparable item: Plum Sauce, All Natural, 8.5 Oz. (pack O |
| Food | 21667972 Grande Fidelini Fine Egg Noodles, 16 Oz, | $31.98 | far below comparable items | $4.03 | comparable item: Ronco Fine Egg Noodles, 12 Oz |
| Food | 234732182 Happy Baby Organics Yogis, Banana Mango & Yogurt Organic Freeze-Dried  | $31.92 | far below comparable items | $3.48 | median per-unit price of comparable items |
| Food | 17768397 Drake's Crispy Fry Mix, 10 oz (Pack of 6) | $31.48 | far below comparable items | $59.34 | comparable item: Golden Dipt Fry Mix |
| Food | 55555719 Campbell's Chunky Soup, Microwavable Bow | $31.48 | far below comparable items | $2.58 | comparable item: Campbell's Chunky Microwavable Soup, Hearty Cheese |
| Food | 55555721 Campbell's Chunky Soup, Microwavable Bow | $31.48 | far below comparable items | $2.58 | comparable item: Campbell's Chunky Microwavable Soup, Hearty Cheese |
| Food | 187337610 A.G. Ferrari Seasoning Mix, Truffle Salt, 4 Oz | $31.48 | far below comparable items | $9.29 | comparable item: A.G. Ferrari Seasoning Mix, Tuscan Salt, 6 Oz |
| Food | 19475569 Embasa Carrots With Escabeche, 26 Oz (pa | $31.13 | far below comparable items | $4.01 | comparable item: Embasa In Escabeche Carrots, 7 Oz (pack |
| Food | 19475916 Grandma Maud's Bean Meals Blackeyed Peas | $31.08 | far below comparable items | $2.23 | median price of the same kind of item |
| Food | 717300042 Ziyad Large Fava Beans, 30 oz can | $30.99 | far below comparable items | $3.83 | comparable item: Ziyad Fava Beans Large,30 Oz (Pack Of 12) |
| Food | 19476560 Hunt's No Salt Added Tomato Paste, 6 Oz | $30.96 | far below comparable items | $1.02 | comparable item: Hunt's Tomato Paste No Salt Added, 6 oz |
| Food | 527697906 Lipton Tropical Flavor Iced Tea, 16.9 fl oz, 12 Pack Bottles | $30.70 | far below comparable items | $2.49 | comparable item: (24 Bottles) Lipton Iced Tea, Tropical, 16.9 Fl Oz |
| Food | 491767907 Happy Baby Organics Yogis, Mixed Berry & Yogurt Organic Freeze-Dried B | $30.56 | far below comparable items | $3.48 | median per-unit price of comparable items |
| Food | 17770423 Fiesta Green Chiles Diced, 4 Oz. (pack O | $30.52 | far below comparable items | $1.75 | comparable item: Giuliano Diced Green Chiles, 4 oz (Pack of 12) |
| Food | 19476574 Sugary Sam Cut Yams Sweet Potatoes In Sy | $30.40 | far below comparable items | $2.40 | median price of the same kind of item |
| Food | 19475972 Eden Diced Tomatoes With Sweet Basil, 14 | $30.17 | far below comparable items | $7.83 | comparable item: S&w Diced Tomatoes 102oz |
| Food | 55555717 Campbell's Chunky Soup, Microwavable Bow | $30.14 | far below comparable items | $2.58 | comparable item: Campbell's Chunky Microwavable Soup, Hearty Cheese |
| Food | 29472979 Patak's Tikka Masala Cooking Sauce, 15 O | $30.12 | far below comparable items | $6.92 | comparable item: Sharwood's Tikka Masala Cooking Sauce, 14.1 oz (Pa |
| Food | 29472688 Seasons Club Sardines In Oil, 4.375 Oz, | $29.99 | far below comparable items | $1.63 | comparable item: Season Sardines in Sunflower Oil, 4.375 Oz (Pack o |
| Food | 745247914 (Pack of 2) Peeps, Chick Party Easter Candy Pack, 60 Ct | $29.94 | far below comparable items | $1.86 | median price of the same kind of item |
| Food | 445957660 Kraft Mac and Cheese, 35 Boxes for Easy Dinner or Dinner Sides, Origin | $29.78 | far below comparable items | $11.27 | comparable item: Kraft Spirals Mac and Cheese, 4 Boxes for Easy Din |
| Food | 37182398 Snack Factory Honey Mustard & Onion Pretzel Crisps | $29.60 | far below comparable items | $2.41 | comparable item: Snack Factory Pretzel Crisps, Honey Mustard & Onio |
| Food | 17769434 Walden Farms Caesar Dressing, 12 Oz (pac | $29.43 | far below comparable items | $31.55 | comparable item: Newman's Own Caesar Dressing, 16 Oz (pac |
| Food | 19475654 Randall Deluxe Great Northern Beans, 24 | $29.28 | far below comparable items | $14.00 | comparable item: Randall Deluxe Great Northern Beans, 48.0 OZ |
| Food | 190868819 Post Fruity Pebbles Gluten Free Breakfast Cereal, Marshmallows, 15 Oz | $29.28 | far below comparable items | $2.99 | comparable item: Post Fruity PEBBLES with Marshmallows Breakfast Ce |
| Food | 37181977 Generic D'gari Pineapple Gelatin Dessert, 5 Oz, | $29.21 | far below comparable items | $1.04 | comparable item: D'gari Pineapple Gelatin Dessert, 6 oz (Pack of 24 |
| Food | 21578350 Chobani Yogurt | $29.10 | far below comparable items | $2.71 | comparable item: Chobani Yogurt |
| Food | 203226563 Duncan Hines Wilderness Simply Raspberry Pie Filling & Topping | $29.05 | far below comparable items | $3.70 | comparable item: Duncan Hines Wilderness Simply Cherry Pie Filling  |
| Food | 23809851 La Preferida Spanish Pimientos, 7.5 Oz, | $28.80 | far below comparable items | $18.74 | comparable item: La Preferida Medium Verde Salsa, 16.4 Oz |
| Food | 19475978 Ro*tel Diced Tomatoes With Lime Juice & | $28.63 | far below comparable items | $1.72 | median price of the same kind of item |
| Food | 21090455 Full Flavor Gluten-free Beef Gravy Mix, | $28.10 | far below comparable items | $22.40 | comparable item: Full Flavor Gluten-Free Pork Gravy Mix, 1.06 oz, ( |
| Food | 863424541 Kool-Aid Invisible Sugar-Sweetened Invisible Grape Powdered Soft Drink | $27.98 | far below comparable items | $2.50 | median price of the same kind of item |
| Food | 22389104 Blue Runner New Orleans Spicy Red Beans, | $27.49 | far below comparable items | $2.49 | comparable item: Blue Runner New Orleans Spicy Cream Style Red Bean |
| Food | 31219141 Rogers Oriental All Purpose Seasoning Mix, 4 fl oz, (Pack of 12) | $27.26 | far below comparable items | $18.74 | median per-unit price of comparable items |
| Food | 652444541 (Pack of 20) Ina Chow Mein Noodles With Soy - Chow Mein con Soya | $26.96 | far below comparable items | $10.04 | comparable item: Ina Chow Mein Noodles With Soy - Chow Mein con Soy |
| Food | 19475987 Rotel Original Diced Tomatoes & Green Ch | $26.72 | far below comparable items | $2.00 | comparable item: ROTEL Original Diced Tomatoes and Green Chilies, 2 |
| Food | 21667943 Gefen Tomato Sauce, No Salt, 15 Oz, (pac | $26.71 | far below comparable items | $2.52 | comparable item: Red Gold No Salt Added Tomato Sauce 15oz |
| Food | 19476067 Muir Glen Fire Roasted Diced Tomatoes Wi | $26.56 | far below comparable items | $1.72 | median price of the same kind of item |
| Food | 537684626 Palirria My Greek Meze Giant Beans with Tomato and Onion Sauce, 10 oz | $26.49 | far above the same kind of item | $4.38 | median per-unit price of comparable items |
| Food | 47502656 Eden Pinto Beans, O | $26.40 | far below comparable items | $2.62 | median price of the same kind of item |
| Food | 801640176 Maple Grove Fat Free Vidalia Onion Salad Dressing, 8 Oz | $26.20 | far below comparable items | $2.91 | comparable item: Maple Grove Fat Free Vidalia Onion Salad Dressing, |
| Food | 198630893 Starbucks Doubleshot Dark Chocolate Coffee & Protein Iced Coffee Drink | $25.88 | far below comparable items | $2.50 | comparable item: Starbucks Doubleshot Dark Chocolate Coffee & Prote |
| Food | 44709912 CARNATION Lowfat 2% Evaporated Milk 24-5 fl. oz. Cans | $25.87 | far below comparable items | $11.64 | median per-unit price of comparable items |
| Food | 19475559 Del Fuerte Tomato Sauce Seasoned With Sp | $25.76 | far below comparable items | $23.32 | comparable item: Del Monte Tomato Wedges, 14.5 Oz (pack O |
| Food | 19399899 French's Kosher White Cheddar Crispy Fried Onions, 6.0 oz | $25.74 | far below comparable items | $3.32 | comparable item: French's White Cheddar Crispy Fried Onions, 6 oz |
| Food | 47238813 SEEDS OF CHANGE Organic Spanish Style Rice, 8.5oz | $25.42 | far below comparable items | $2.17 | comparable item: SEEDS OF CHANGE Organic Spanish Style Rice, 8.5oz |
| Food | 52627986 Chef Boyardee Pizza Sauce with Cheese, 15 oz, (Pack - 6) | $25.19 | far below comparable items | $6.52 | comparable item: Goldfish Pizza Cheese Crackers, 6.6 oz Bag |
| Food | 17768369 Williams Chipotle Chili Seasoning, 1.13 | $25.03 | far below comparable items | $1.48 | comparable item: Williams Chili Seasoning, Chipotle, 1.125 oz |
| Food | 19476070 Muir Glen Diced Tomatoes With Basil And | $25.03 | far below comparable items | $1.72 | median price of the same kind of item |
| Food | 197128159 Mio Liquid Water Enhancer, Acai Berry Storm, 1.62 Fl Oz, 1 Count | $24.60 | far below comparable items | $2.81 | comparable item: MiO Energy Acai Berry Storm Liquid Water Enhancer, |
| Food | 393659235 Hormel Compleats Beef Tips & Gravy with Mashed Potatoes, 10 oz | $24.60 | far below comparable items | $2.20 | comparable item: Hormel Compleats Beef Rib Tips with Mashed Potatoe |
| Food | 17338539 Campbell's® Condensed Tomato Bisque Soup 11 oz | $24.00 | far below comparable items | $2.22 | comparable item: Campbell's Tomato Bisque Condensed Soup, 11 oz, 12 |
| Food | 5735523661 Bachan's Japanese Barbecue Sauce, 3 17 oz Bottles - 1 Original, 1 Swee | $23.94 | far below comparable items | $23.94 | comparable item: Bachan's Japanese Barbecue Sauce, 3 17 oz Bottles  |
| Food | 1930815350 Rice-A-Roni Heat & Eat 2 Flavor Variety Pack Rice, 6 Count | $23.75 | far below comparable items | $3.74 | median per-unit price of comparable items |
| Food | 55555720 Campbell's Chunky Soup, Microwavable Bow | $23.65 | far below comparable items | $2.58 | comparable item: Campbell's Chunky Microwavable Soup, Hearty Cheese |
| Food | 1360948133 Fast Twitch by Gatorade Energy Drink, Glacier Freeze, 12 fl oz, 12 Cou | $22.99 | far below comparable items | $23.00 | comparable item: Fast Twitch by Gatorade 3 Flavor Variety Pack Ener |
| Food | 2124414150 Fast Twitch by Gatorade Energy Drink, Strawberry Watermelon, 12 fl oz, | $22.99 | far below comparable items | $61.20 | comparable item: Fast Twitch by Gatorade Energy Drink, Strawberry L |
| Food | 2193721509 Fast Twitch by Gatorade Energy Drink, Cool Blue, 12 fl oz, 12 Count Bo | $22.99 | far below comparable items | $22.98 | comparable item: Fast Twitch by Gatorade Energy Drink, 3 Flavor Var |
| Food | 2207625809 Fast Twitch by Gatorade Energy Drink, Tropical Mango, 12 fl oz, 12 Cou | $22.99 | far below comparable items | $22.98 | comparable item: Fast Twitch by Gatorade Energy Drink, 3 Flavor Var |
| Food | 5290151507 Fast Twitch by Gatorade Grape Flavored Energy Drink, 12 fl oz, 12 Coun | $22.99 | far below comparable items | $22.98 | comparable item: Fast Twitch by Gatorade Energy Drink, 3 Flavor Var |
| Food | 1295868512 Fast Twitch by Gatorade Energy Drink, Orange, 12 fl oz, 12 Count Bottl | $22.98 | far below comparable items | $22.98 | comparable item: Fast Twitch by Gatorade Energy Drink, 3 Flavor Var |
| Food | 16627411 Keebler Soft Batch Chocolate Chip Cookies, 15 oz | $22.92 | far below comparable items | $2.48 | comparable item: Keebler Soft Batch Cookies Chocolate Chip 15 oz. P |
| Food | 19475935 Trappey's Baby Green Lima Beans, 15.5 Oz | $22.78 | far below comparable items | $13.42 | comparable item: Del Monte Green Lima Beans, 15.25 oz |
| Food | 120745098 Duncan Hines Wilderness Apple Pie Filling and Topping, 21 oz. | $22.40 | far below comparable items | $7.54 | comparable item: Duncan Hines Wilderness Original Caramel Apple Pie |
| Food | 133479105 Deli Component Pimientos Morron Red Diced | $22.12 | far below comparable items | $3.33 | comparable item: Roland Red Pimientos, Diced Peeled, 28 Oz |
| Food | 994201477 Spicewalla's Taco Seasoning 3 Pack Collection - Carne Asada, Al Pastor | $21.99 | far below comparable items | $1.69 | median price of the same kind of item |
| Food | 19181473275 Instant Hydration Sugar Free Electrolyte Powder, Lemon Lime, 15 Sticks | $21.98 | far below comparable items | $19.98 | median price of the same kind of item |
| Food | 663086260 Great Value Fruit Cocktail, 30 oz | $21.55 | far below comparable items | $3.46 | comparable item: Del Monte Fruit Cocktail, 15.25 oz |
| Food | 184604168 Deli Component Pimientos Verde En Slc | $21.38 | far below comparable items | $2.08 | median price of the same kind of item |
| Food | 881762267 Rice-A-Roni & Pasta Roni Variety Pack Box, 12 Cups | $20.80 | far below comparable items | $1.38 | median price of the same kind of item |
| Food | 541716019 Progresso Vegetable Classics Soup, Macaroni & Bean, 19 Oz | $20.40 | far below comparable items | $1.58 | comparable item: Progresso Vegetable Classics Macaroni and Bean Sou |
| Food | 884541354 Lipton Texas Style Sweet Tea Iced Tea, Bottled Tea Drink, 16.9 fl oz B | $20.34 | far below comparable items | $6.51 | comparable item: Lipton Sweet Iced Tea Bottled Tea Drink, 89 fl oz  |
| Food | 12026619416 Shottys Gelatin Shots Fall/Winter Pack | $19.98 | far below comparable items | $3.06 | median per-unit price of comparable items |
| Food | 929568597 Torani Hazelnut Flavored Syrup in Glass Bottle, 25.4 fl oz | $19.96 | far below comparable items | $10.28 | comparable item: Torani Hazelnut Flavored Syrup, 12.7 fl oz |
| Food | 935750442 Great Lakes Gelatin | $19.93 | far below comparable items | $1.58 | median price of the same kind of item |
| Food | 101613668 Tonnino Tuna Tuna With Lemon And Pepper, 6.7 Oz | $19.77 | far below comparable items | $1.55 | comparable item: Tonnino Tuna - Tuna W/lemon And Pepper - Case Of 6 |
| Food | 964165649 BODYARMOR Blueberry Raspberry Electrolyte Sports Drink Bottles, 12 fl  | $17.49 | far below comparable items | $7.94 | comparable item: BODYARMOR Blueberry Raspberry Electrolyte Sports D |
| Food | 477663314 Campbell's Chunky Soup, Philly Style Cheesesteak Soup, 18.8 Ounce Can | $17.22 | far below comparable items | $1.98 | comparable item: Campbell's Chunky Philly Style Cheesesteak Soup, 1 |
| Food | 1598304183 Red Bull Winter Edition Energy Drink, Fig Apple, 80mg Caffeine, Limite | $17.21 | far below comparable items | $5.84 | comparable item: Red Bull Winter Edition Sugarfree Energy Drink, Fu |
| Food | 20907603691 Nature Valley Protein Berry Crunch Bowl Meal Bundle | $17.09 | far below comparable items | $6.29 | median per-unit price of comparable items |
| Food | 485645384 Nordic Naturals Omega-3 Fish Gelatin, 1280 Mg, 60 Ct | $16.96 | far below comparable items | $1.58 | median price of the same kind of item |
| Food | 54401459 Snyder's of Hanover Hot Buffalo Wing Flavored Pretzel Pieces, 8 oz Bag | $16.68 | far below comparable items | $2.45 | comparable item: Snyder's of Hanover Pretzel Pieces, Hot Buffalo Wi |
| Food | 46175291 Chicken of the Sea Solid White Albacore Tuna In Water 5 oz | $16.40 | far below comparable items | $1.50 | comparable item: Chicken Of The Sea Albacore Solid White In Water T |
| Food | 400273244 Mtn Dew Soda, Voo Dew 2022, 12 fl oz, 12 Count | $16.25 | far below comparable items | $10.61 | comparable item: Mtn Dew Voo Dew Soda Mystery Flavor 2023, 12 fl oz |
| Food | 742037311 Mtn Dew Soda Fruit Quake 12 Fl Oz, 12 Count | $16.25 | far below comparable items | $8.48 | comparable item: Mountain Dew Soda Dragon Fruit 12 fl oz, 12 Count |
| Food | 55350464 French's Spicy Brown Mustard, 12 oz | $15.70 | far below comparable items | $4.44 | comparable item: French's Mustard Spicy Brown, 9.0 OZ |
| Food | 10034316249 Mountain Dew Game Fuel Soda Citrus Blackberry 12 fl Oz, 12 Pack Cans | $15.64 | far below comparable items | $45.14 | comparable item: Mountain Dew Game Fuel Soda Citrus Blackberry 20 f |
| Food | 918887617 Mtn Dew Soda Baja Mango Gem 12 Fl Oz, 12 Count | $15.60 | far below comparable items | $13.06 | comparable item: Mtn Dew Baja Soda Laguna Lemonade 12 Fl Oz 12 Coun |
| Food | 828423336 Marley's Mellow Mood Green Tea w/ Honey, 16 Fl Oz | $15.38 | far below comparable items | $1.73 | comparable item: Marley'S Mellow Mood Green Tea Honey, 15.5 Fl Oz. |
| Food | 17056922 Red Bull Energy Drink, 8.4 fl. oz. Can, 80mg Caffeine, Taurine & B Vit | $15.28 | far below comparable items | $2.20 | comparable item: Red Bull Energy Drink, 12 fl. oz. Can, 114mg Caffe |
| Food | 1034435032 Knorr No Artificial Flavors Cheddar Broccoli Rice Cooks in 7 Minutes,  | $14.88 | far below comparable items | $1.39 | comparable item: Knorr No Artificial Flavors Mushroom Rice Cooks in |
| Food | 31954182 (4 Cups) Del Monte Mango Pineapple Tidbits Fruit Cups in Juice, 4 oz | $14.65 | far below comparable items | $14.56 | comparable item: (2 Cups) Del Monte Fruit & Chia Mango in Pineapple |
| Food | 40617444 (4 Cups) Del Monte Pineapple Fruit Cups, Coconut Flavored, 4 oz | $14.65 | far below comparable items | $5.17 | comparable item: (6 Cups) Del Monte Fruit & Chia Mango in Pineapple |
| Food | 145436855 Kraft Mac and Cheese, 18 Boxes, for Easy Dinner or Dinner Sides, Origi | $14.48 | far below comparable items | $11.27 | comparable item: Kraft Spirals Mac and Cheese, 4 Boxes for Easy Din |
| Food | 189603214 Ocean Spray Jellied Cranberry Sauce, 8 oz | $14.40 | far below comparable items | $1.38 | comparable item: Ocean Spray Jellied Cranberry Sauce, 6-Pack 14 Oz. |
| Food | 2360316362 Red Bull Winter Edition Energy Drink, Pear Cinnamon, 80mg Caffeine, Li | $13.95 | far below comparable items | $7.16 | comparable item: Red Bull Winter Edition Pear Cinnamon Energy Drink |
| Food | 10534912 Welch's 100% Juice, White Grape Cherry, 96 fl oz Bottle | $13.11 | far below comparable items | $6.88 | comparable item: Welch's 100% Juice, White Grape Cherry, 96 Fl Oz,  |
| Food | 694686192 Del Monte Spinach, No Salt Added, 13.5 Oz | $12.91 | far below comparable items | $0.98 | comparable item: Del Monte Leaf Spinach, No Salt Added,13.5 Oz |
| Food | 415812597 Pop-Tarts Toaster Pastries, Breakfast Foods, Kids Snacks, Value Pack,  | $12.88 | far below comparable items | $4.48 | comparable item: Pop-Tarts Toaster Pastries, Breakfast Foods, Kids  |
| Food | 16967971240 Pop-Tarts Marvel Studios' The Fantastic Four Frosted Blue Raspberry To | $12.44 | far below comparable items | $4.09 | median per-unit price of comparable items |
| Food | 5115536288 Kraft Mac and Cheese, 12 Boxes for Easy Dinner or Dinner Sides, Origin | $11.97 | far below comparable items | $11.27 | comparable item: Kraft Spirals Mac and Cheese, 4 Boxes for Easy Din |
| Food | 10292777 Kool-Aid Unsweetened Lemon Lime Artificially Flavored Powdered Soft Dr | $11.57 | far below comparable items | $5.49 | median price of the same kind of item |
| Food | 5226963090 Halfday Prebiotic Peach Iced Tea | $11.06 | far below comparable items | $1.97 | median per-unit price of comparable items |
| Food | 588053301 Doritos Flamin' Hot Xxtra Nacho Flavored Tortilla Chips, 9 1/4 oz | $10.80 | far below comparable items | $26.32 | comparable item: Doritos Tortilla Chips Flamin' Hot Nacho Flavored, |
| Food | 17115956098 Lucky Energy Sugar Free Energy Drinks 16 fl oz Can, Watermelon Candy w | $10.54 | far below comparable items | $2.48 | comparable item: Lucky Energy Sugar Free Energy Drinks 16 fl oz Can |
| Food | 168958284 Tostitos Sweet Lime and Sea Salt Flavored Tortilla Chips, 11 oz | $10.50 | far below comparable items | $6.64 | comparable item: LATE JULY Snacks Restaurant Style Sea Salt & Lime  |
| Food | 687571122 McCormick Raspberry Extract With Other Natural Flavors, 1 FL OZ | $10.44 | far below comparable items | $2.58 | comparable item: McCormick Raspberry Extract With Other Natural Fla |
| Food | 47374567 Fanta Berry Soda Pop, 20 fl oz Bottle | $10.40 | far below comparable items | $1.40 | comparable item: Fanta Berry Soda Pop, 2 Liter Bottle |
| Food | 42391385 Gatorade G Thirst Quencher Tangerine Sports Drink, 28 fl oz, 1 Count B | $10.33 | far below comparable items | $2.69 | comparable item: Gatorade Thirst Quencher Tangerine Mandarina Sport |
| Food | 591649789 Cheetos Crunchy Flamin' Hot Chipotle Ranch Cheese Flavored Snacks, 8.5 | $10.33 | far below comparable items | $3.97 | comparable item: Cheetos Crunchy Cheese Flamin' Hot Flavored Snacks |
| Food | 8595621391 Tostitos Hint Of Queso Bite Sized Rounds Tortilla Chips, 11 oz Bag | $10.30 | far below comparable items | $3.98 | comparable item: Tostitos Bite Size Rounds Tortilla Chips, 12 oz |
| Food | 9574466668 Kool-Aid Ghoul-Aid Artificially Flavored Drink, 10 Pouches, for School | $10.05 | far below comparable items | $2.50 | comparable item: Kool-Aid Jammers Artificially Flavored Drink, 10 P |
| Food | 1602460948 Ruffles Honey Habanero Limited Edition Flavor Potato Snack Chips, 8 Ou | $9.99 | far below comparable items | $4.06 | comparable item: Ruffles Potato Chips Honey Habanero, 12.5 oz |
| Food | 479405022 Campbell's Condensed Tomato Packaged Soup Canned 10.75oz Four Pack | $9.93 | far below comparable items | $0.89 | comparable item: Campbell's Condensed Tomato Soup, 10.75 oz cans |
| Food | 923285684 Lay's Cheetos Cheese Flavored Potato Chips, 7 3/4 oz | $9.60 | far below comparable items | $21.76 | comparable item: Lay's Cheetos Cheese Flavored Potato Chips, 2.625o |
| Food | 11150718537 Red Bull Winter Edition Sugarfree Energy Drink, Fuji Apple & Ginger, 1 | $9.41 | far below comparable items | $8.34 | comparable item: Red Bull Winter Edition Sugarfree Energy Drink, Fu |
| Food | 22002490 Del Monte 50% Less Sodium Golden Sweet Whole Kernel Corn, 15.25 oz Can | $9.18 | far below comparable items | $0.99 | comparable item: Del Monte Fresh Cut Golden Sweet Whole Kernel Corn |
| Food | 10450647 Gatorade G2 Thirst Quencher, Grape, 20 fl oz Bottle | $9.09 | far below comparable items | $1.80 | comparable item: Gatorade Fierce Thirst Quencher Grape, 20 fl oz 6  |
| Food | 695029821 Red Bull Energy Drink Watermelon Red Edition contains caffeine, taurin | $8.99 | far below comparable items | $1.75 | comparable item: Red Bull Energy Drink Watermelon Red Edition conta |
| Food | 42391399 Gatorade G2 Lower Sugar Fruit Punch Sports Drink, 28 fl oz, 1 Count Bo | $8.90 | far below comparable items | $1.29 | comparable item: Gatorade G2 Lower Sugar Fruit Punch Sports Drink,  |
| Food | 16642710548 Gatorade Thirst Quencher Upside Down Citrus Cooler, 28 fl oz, 1 Count  | $8.84 | far below comparable items | $2.69 | comparable item: Gatorade Thirst Quencher Citrus Cooler Sports Drin |
| Food | 17718707805 Gatorade Thirst Quencher Citrus Cooler, 28 fl oz, 1 Count Bottle | $8.84 | far below comparable items | $2.69 | comparable item: Gatorade Thirst Quencher Citrus Cooler Sports Drin |
| Food | 15331874250 OLIPOP Prebiotic Soda Lemon Lime, 12 fl oz | $8.82 | far below comparable items | $1.88 | comparable item: poppi Lemon Lime Prebiotic Soda, 12 fl oz, 1 Pack  |
| Food | 13783708542 Lucky Energy Sugar Free Energy Drinks 16 fl oz Can, Bodacious Berry wi | $8.81 | far below comparable items | $2.48 | comparable item: Lucky Energy Sugar Free Energy Drinks 16 fl oz Can |
| Food | 20531337 Kool-Aid Jammers Peach Mango Flavored Drink, 10 Count Box, 6 fl oz Pou | $8.78 | far below comparable items | $6.71 | comparable item: Kool-Aid Jammers Cherry Limeade Flavored Drink 10- |
| Food | 1267639954 OLIPOP 9g Fiber Prebiotic Soda, Shirley Temple, 12 fl oz, Single, Refr | $8.78 | far below comparable items | $5.11 | comparable item: OLIPOP 9g Fiber Prebiotic Soda, Shirley Temple, 12 |
| Food | 5573179296 Gatorade Thirst Quencher Lightening Blast Sports Drink, 28 fl oz | $8.76 | far below comparable items | $7.98 | comparable item: Gatorade Thirst Quencher Sports Drink, Lemonade, 3 |
| Food | 45720680 Planters Salted Caramel Peanuts, 16 oz Bag | $8.73 | far below comparable items | $4.85 | comparable item: Planters Salted Caramel Peanuts, 6 oz Can |
| Food | 15383965967 OLIPOP Prebiotic Soda Ridge Rush, 12 fl oz | $8.73 | far below comparable items | $2.49 | comparable item: OLIPOP 9g Fiber Prebiotic Soda, Citrus Rush, 12 fl |
| Food | 907560221 Kool-Aid Sour Jammers Shockin' Blue Raspberry Artificially Flavored So | $8.64 | far below comparable items | $16.80 | comparable item: (40 Pouches) Kool-Aid Jammers Sours Blue Raspberry |
| Food | 45733432 Red Bull Blue Edition Energy Drink, Blueberry, 114mg Caffeine, 12 fl.  | $8.49 | far below comparable items | $2.46 | comparable item: Red Bull Blue Edition Energy Drink, Blueberry, 114 |
| Food | 11150668593 Red Bull Sugarfree Energy Drink Wild Berries Pink Edition contains caf | $8.43 | far below comparable items | $2.12 | comparable item: Red Bull Sugarfree Energy Drink Wild Berries Pink  |
| Food | 11150468924 Red Bull Sugarfree Energy Drink Juneberry Sea Blue Edition contains ca | $8.34 | far below comparable items | $2.00 | comparable item: Red Bull Sugarfree Energy Drink Juneberry Sea Blue |
| Food | 20897621 Quaker Chewy Granola Bars, Oatmeal Raisin 0.84 Oz, 8 Ct | $8.20 | far below comparable items | $5.09 | comparable item: Quaker Chewy Granola Bars, Oatmeal Raisin, 0.84 oz |
| Food | 452955157 (1 Can) Red Bull Energy Drink, Arctic Berry, 8.4 Fl Oz | $8.18 | far below comparable items | $1.90 | comparable item: Red Bull Energy Drink, Arctic Berry, 8.4 fl oz (24 |
| Food | 174937634 Goya Foods White Cargamanto Beans, 15.5 oz | $8.17 | far below comparable items | $3.18 | comparable item: GOYA - WHITE CARGAMANTO BEANS - 16OZ |
| Food | 15523124100 poppi Cherry Cola Prebiotic Soda, 12 fl oz, 1 Pach Can | $8.13 | far below comparable items | $7.26 | comparable item: poppi Classic Cola Prebiotic Soda, 12 fl oz Can |
| Food | 20920207086 poppi Cherry Cola Prebiotic Soda, 12 fl oz, 1 Pach Can | $8.13 | far below comparable items | $7.26 | comparable item: poppi Classic Cola Prebiotic Soda, 12 fl oz Can |
| Food | 13785152736 Lucky Energy Sugar Free Energy Drinks 16 fl oz Can, Orange Drizzle wit | $8.12 | far below comparable items | $2.48 | comparable item: Lucky Energy Sugar Free Energy Drinks 16 fl oz Can |
| Food | 15453715094 Gatorade Thirst Quencher Electric Flash, 28 fl oz | $8.11 | far below comparable items | $1.78 | comparable item: Gatorade Thirst Quencher Orange 28 fl oz Bottle |
| Food | 47235356 Hamburger Helper Deluxe Beef Stroganoff, 5.5 oz Box | $8.09 | far below comparable items | $1.64 | comparable item: Hamburger Helper, Deluxe Beef Stroganoff, 5.5 oz B |
| Food | 23740903 Red Bull Blue Edition Energy Drink, Blueberry, 80mg Caffeine, 8.4 fl.  | $7.95 | far below comparable items | $2.79 | comparable item: Red Bull Blue Edition Energy Drink, Blueberry, 80m |
| Food | 22234354 Lay's 40% Less Fat Applewood Smoked BBQ Kettle Cooked Potato Chips, 8  | $7.93 | far below comparable items | $7.20 | comparable item: Lay's 40% Less Fat Original Kettle Cooked Potato C |
| Food | 43722727 Lay's Kettle Cooked Wasabi Ginger Flavored Potato Chips, 8 Oz. | $7.77 | far below comparable items | $2.62 | comparable item: Lay's Kettle Cooked Wasabi Ginger Flavored Potato  |
| Food | 12013716009 Black Rifle Energy Project Mango Zero Sugar Energy Drink, 200mg Caffei | $7.69 | far below comparable items | $2.32 | comparable item: Black Rifle Energy Project Mango Zero Sugar Energy |
| Food | 687868370 Red Bull Energy Drink Strawberry Apricot Amber Edition contains caffei | $7.58 | far below comparable items | $1.81 | comparable item: Red Bull Energy Drink Strawberry Apricot Amber Edi |
| Food | 44185597 Lay's Kettle Cooked Potato Chips Sea Salt & Cracked Pepper Flavor 8 oz | $7.54 | far below comparable items | $3.68 | comparable item: Lay's Kettle Cooked Potato Chips, Sea Salt & Crack |
| Food | 17943558171 Prime Hydration Sports Drink, WWE, 16.9 fl oz, Bottle | $7.43 | far below comparable items | $1.66 | comparable item: Prime Hydration Sports Drink, WWE, 16.9 fl oz, 12  |
| Food | 739063241 Goldfish Disney Mickey Mouse Cheddar Crackers, Snack Crackers, 6.6 oz  | $7.37 | far below comparable items | $2.29 | comparable item: Goldfish Disney Mickey Mouse Cheddar Crackers, Sna |
| Food | 18897819261 Prime Hydration Sports Drink, Sour Watermelon, 16.9 fl oz, Bottle | $7.37 | far below comparable items | $1.68 | comparable item: Prime Hydration Sports Drink, Strawberry Watermelo |
| Food | 17681412584 Red Bull Spring Edition Energy Drink, Cherry Sakura, 8.4 fl.oz single  | $7.31 | far below comparable items | $2.42 | comparable item: Red Bull Spring Edition Energy Drink, Cherry Sakur |
| Food | 1874514996 Red Bull Winter Edition Energy Drink, Fig Apple, 80mg Caffeine, Limite | $7.27 | far below comparable items | $5.84 | comparable item: Red Bull Winter Edition Sugarfree Energy Drink, Fu |
| Food | 221305023 poppi Root Beer Prebiotic Soda, 12 fl oz Can, 1 Pack Can | $7.26 | far below comparable items | $1.99 | comparable item: poppi Root Beer Prebiotic Soda , 12 fl oz, 4 Pack  |
| Food | 515546825 Lay's Potato Chips, Lightly Salted Cheddar & Sour Cream Flavor, 7.75 o | $7.20 | far below comparable items | $2.43 | comparable item: Lays Lightly Salted Potato Chips, Cheddar & Sour C |
| Food | 1763909860 Lay's Potato Chips, Adobadas, 7.75 oz | $7.20 | far below comparable items | $16.95 | comparable item: Lay's Adobadas Flavored Potato Chips, 2 5/8 oz |
| Food | 1893818541 Pop-Tarts Apple Jacks Frosted Apple Cinnamon Flavor Toaster Pastries,  | $7.10 | far below comparable items | $4.62 | comparable item: Pop-Tarts Frosted Cinnamon Roll Toaster Pastries,  |
| Food | 996553789 Red Bull Green Edition Energy Drink, Dragon Fruit, 80mg Caffeine, 8.4  | $7.08 | far below comparable items | $1.90 | comparable item: Red Bull Green Edition Energy Drink, Dragon Fruit, |
| Food | 43722726 Lay's Cheddar Bacon Mac N Cheese Potato Chips, 7.75 Oz. | $7.03 | far below comparable items | $3.75 | comparable item: Lay's Potato Chips, Cheddar Bacon Mac N Cheese, 7. |
| Food | 388694030 Lay's Wavy Potato Chips, Hickory BBQ, 7.75 oz. Bag | $7.00 | far below comparable items | $2.50 | comparable item: Lay's Wavy Hickory BBQ Potato Chips, 7.75 Oz. |
| Food | 11146269242 Red Bull Spring Edition Energy Drink, Grapefruit, 8.4 fl. oz. Can, 80m | $6.96 | far below comparable items | $5.27 | comparable item: Red Bull Spring Edition Energy Drink, Grapefruit,  |
| Food | 177419346 Lay's Potato Chips, Lightly Salted Barbecue Flavored Potato Chips, 7.7 | $6.95 | far below comparable items | $2.50 | comparable item: Lay's Lightly Salted Barbecue Potato Chips, 7.75 o |
| Food | 13448799 McCormick Bag 'n Season Pork Chops Cooking & Seasoning Mix, 1.06 oz Pa | $6.90 | far below comparable items | $2.53 | comparable item: McCormick Bag 'n Season Pork Chops Cooking & Seaso |
| Food | 10321387 Campbell's Chunky Baked Potato with Steak & Cheese Soup, 18.8 oz Can | $6.72 | far below comparable items | $1.98 | comparable item: Campbell's Chunky Steak & Potato Soup, 18.8 oz Can |
| Food | 44474608 Campbell's Chunky Soup, Ready to Serve Pub-Style Chicken Pot Pie Soup, | $6.67 | far below comparable items | $2.48 | comparable item: Campbell's Chunky Pub-Style Chicken Pot Pie Soup M |
| Food | 21139700348 Pillsbury Funfetti Dots of Fun Vanilla Frosting, 15.6 oz Tub | $6.66 | far below comparable items | $2.18 | comparable item: Pillsbury Funfetti Vanilla Frosting, 15.6 oz Tub |
| Food | 14532562 Gatorade Frost Rain Berry Thirst Quencher Sports Drink, 20 fl oz, 1 Co | $6.64 | far below comparable items | $1.34 | median per-unit price of comparable items |
| Food | 47229429 Lay's Wavy Potato Chips, Hickory BBQ, 7.75 oz. Bag | $6.60 | far below comparable items | $2.50 | comparable item: Lay's Wavy Hickory BBQ Potato Chips, 7.75 Oz. |
| Food | 15182056497 Prime Hydration Sports Drink, Collectors Edition, 16.9 fl oz, Bottle | $6.47 | far below comparable items | $1.66 | comparable item: Prime Hydration Sports Drink, Prime X, 16.9 fl oz, |
| Food | 44185616 Lay's Wavy Roasted Garlic & Sea Salt Flavored Potato Chips, 7.75 Oz. | $6.46 | far below comparable items | $2.43 | comparable item: Lay's Wavy Roasted Garlic & Sea Salt Potato Chips, |
| Food | 24924349 LorAnn Oils Super Strength Flavoring - Used For Candy Making, Flavorin | $6.35 | far below comparable items | $2.89 | comparable item: LorAnn Oils Super Strength Flavoring - Used For Ca |
| Food | 121722762 Pillsbury Funfetti Midnight Black Chocolate Frosting, 15.6 Oz Tub | $6.31 | far below comparable items | $1.74 | comparable item: Pillsbury Funfetti Chocolate Fudge Frosting, 15.6  |
| Food | 1393711132 OLIPOP 9g Fiber Prebiotic Soda, Doctor Goodwin, 12 fl oz, Single, Refr | $6.29 | far below comparable items | $2.49 | comparable item: OLIPOP 9g Fiber Prebiotic Soda, Doctor Goodwin, 12 |
| Food | 1723898566 Pringles Elote Mexican Street Corn Potato Crisps Chips, Lunch Snacks,  | $6.28 | far below comparable items | $2.52 | comparable item: Pringles Original Potato Crisps Chips, Lunch Snack |
| Food | 18072903279 OLIPOP 6g Fiber Prebiotic Soda, Shirley Temple, 12 fl oz, Single, Shel | $6.23 | far below comparable items | $2.93 | comparable item: OLIPOP MINIs 3g Fiber Prebiotic Soda, Shirley Temp |
| Food | 51657309 Kikkoman Mongolian Beef Seasoning Mix, 1 oz Packet | $6.21 | far below comparable items | $1.48 | comparable item: Sun-Bird Mongolian Beef Seasoning Mix, 1 oz |
| Food | 5620283968 poppi Wild Berry Prebiotic Soda, 12 fl oz, 1 Pack Can | $6.13 | far below comparable items | $1.74 | comparable item: poppi Wild Berry Prebiotic Soda, 12 fl oz, 4 Pack  |
| Food | 20189818384 Yellow Cake Mix, Cream Cheese Frosting & Rainbow Sprinkles Dessert Bun | $6.13 | far below comparable items | $3.45 | comparable item: Betty Crocker Mug Treats Rainbow Chip Cake Mix wit |
| Food | 10308899 McCormick Pure Almond Extract, 1 fl oz | $6.08 | far below comparable items | $1.89 | comparable item: McCormick Pure Almond Extract, 2 FL OZ |
| Food | 10307922 Campbell's Chunky Soup, Ready to Serve New England Clam Chowder, 15.25 | $6.02 | far below comparable items | $1.38 | comparable item: Campbell's Chunky Soup, Ready to Serve New England |
| Food | 185677098 Bigs Buffalo Wing Sunflower Seeds, 5.35 oz | $6.01 | far below comparable items | $3.79 | comparable item: Bigs Frank's Redhot Buffalo Wing Sunflower Seeds,  |
| Food | 977829767 Pillsbury Funfetti Holiday Vanilla Flavored Ready-to-Use Frosting Bag, | $5.99 | far below comparable items | $5.11 | comparable item: Pillsbury Vanilla Flavored Ready-to-Use Frosting B |
| Food | 32247089 La Costeña Canned Refried Pinto Beans with Chicharron, 20.5 oz | $5.97 | far below comparable items | $1.83 | comparable item: La Costeña Canned Refried Pinto Beans, 20.5 oz |
| Food | 15171214418 poppi Grape Prebiotic Soda Cold, 12 fl oz can | $5.91 | far below comparable items | $1.88 | comparable item: poppi Grape Prebiotic Soda, 12 fl oz, 1 Pack Can |
| Food | 15172802364 poppi Strawberry Lemon Prebiotic Soda Cold, 12 fl oz Can | $5.91 | far below comparable items | $2.04 | comparable item: poppi Strawberry Lemon Prebiotic Soda, 12 fl oz, 4 |
| Food | 10448989 Medallion Nacho Cheese Flavor Tortilla Chips, 13oz | $5.89 | far below comparable items | $3.46 | comparable item: Great Value Nacho Cheese Tortilla Chips, 11 oz |
| Food | 5696125804 Nestle Nesquik Ready-to-Drink Milk, DJ Khaled, Another Bun, Cinnamon B | $5.85 | far below comparable items | $1.13 | median per-unit price of comparable items |
| Food | 15160203753 McCormick Flavor Maker Veggie Topping Seasoning, 2.75 oz Bottle | $5.81 | far below comparable items | $3.46 | comparable item: McCormick Flavor Maker Veggie Topping Seasoning, 5 |
| Food | 15258259738 OLIPOP Prebiotic Soda Cream Soda | $5.81 | far below comparable items | $1.88 | comparable item: poppi Cream Soda Prebiotic Soda, 12 fl oz, 1 Pack  |
| Food | 21296172 Campbell's Chunky Microwavable Soup, Kickin' Buffalo-Style Chicken Sou | $5.77 | far below comparable items | $1.85 | comparable item: Campbell's Chunky Soup, Kickin' Buffalo-Style Chic |
| Food | 38375867 Swanson Louisiana Cajun Flavor Infused Broth, 32 oz | $5.77 | far below comparable items | $2.48 | comparable item: Swanson Thai Ginger Flavor Infused Broth, 32 oz. |
| Food | 10307998 Campbell's Chunky Healthy Request New England Clam Chowder Soup, 18.8  | $5.73 | far below comparable items | $1.98 | comparable item: Campbell's Chunky New England Clam Chowder Soup, 1 |
| Food | 14945456962 Prime Hydration Sports Drink, Peso Pluma, 16.9 fl oz, Bottle | $5.73 | far below comparable items | $1.66 | comparable item: Prime Hydration Sports Drink, Prime X, 16.9 fl oz, |
| Food | 114050166 BODYARMOR Blackout Berry Electrolyte Sports Drink, 16 fl oz Bottle | $5.57 | far below comparable items | $1.44 | comparable item: BODYARMOR Blackout Berry Electrolyte Sports Drink  |
| Food | 14341000149 Campbell's Chunky Beefy Mac Soup, 18.8 oz Can | $5.53 | far below comparable items | $1.98 | comparable item: Campbell's Chunky Chili Mac Soup, 18.8 oz Can |
| Food | 15417356779 Prime Hydration Sports Drink, LA Dodgers 2025, 16.9 fl oz, Bottle | $5.47 | far below comparable items | $1.66 | comparable item: Prime Hydration Sports Drink, Prime X, 16.9 fl oz, |
| Food | 17431751447 Prime Hydration Sports Drink, Kevin Durant, 16.9 fl oz, Bottle | $5.47 | far below comparable items | $1.66 | comparable item: Prime Hydration Sports Drink, Kevin Durant, 16.9 f |
| Food | 5350181162 Gatorade Thirst Quencher Midnight Ice Sports Drink, 28 fl oz | $5.39 | far below comparable items | $1.38 | comparable item: Gatorade Thirst Quencher Midnight Ice 20 Fl Oz, 8  |
| Food | 21296173 Campbell's Chunky Microwavable Soup, Jammin' Jerk Chicken with Rice &  | $5.37 | far below comparable items | $1.85 | comparable item: Campbell's Chunky Soup, Jammin' Jerk Chicken with  |
| Food | 261823174 McCormick® Honey Garlic Stir Fry One Skillet Seasoning Mix 1.25 oz Env | $5.30 | far below comparable items | $1.48 | comparable item: McCormick Beef Stir Fry & Vegetables One Skillet S |
| Food | 10795067 Campbell's Chunky Microwavable Soup, Chicken Corn Chowder Soup, 15.25  | $5.25 | far below comparable items | $6.45 | comparable item: Campbell's Chunky Microwavable Soup, Beef Burrito  |
| Food | 1336949638 BODYARMOR Cherry Lime Electrolyte Sports Drink, 16 fl oz Bottle | $5.16 | far below comparable items | $1.33 | comparable item: BODYARMOR Zero Sugar Cherry Lime Electrolyte Sport |
| Food | 43139048 Campbell's Chunky Soup, Beef Burrito Soup, 18.6 Ounce Can | $5.13 | far below comparable items | $7.87 | comparable item: Campbell's Chunky Microwavable Soup, Beef Burrito  |
| Food | 6069766383 Halfday Prebiotic Raspberry Iced Tea | $5.13 | far below comparable items | $1.97 | median per-unit price of comparable items |
| Food | 10321429 Campbell’s Chunky Soup, Ready to Serve Sirloin Burger With Country Veg | $5.08 | far below comparable items | $1.24 | comparable item: Campbell’s Chunky Soup, Ready to Serve Sirloin Bur |
| Food | 42391383 Gatorade Fierce Thirst Quencher Blue Cherry Sports Drink, 28 fl oz, 1  | $5.08 | far below comparable items | $2.91 | comparable item: Gatorade Thirst Quencher Fierce Blue Cherry Sports |
| Food | 15191706142 poppi Root Beer Prebiotic Soda Cold, 12 fl oz Can | $4.98 | far below comparable items | $1.99 | comparable item: poppi Root Beer Prebiotic Soda , 12 fl oz, 4 Pack  |
| Food | 14869676 Kraft Mac and Cheese, 5 Boxes for Easy Dinner or Dinner Sides, Origina | $4.97 | far below comparable items | $11.27 | comparable item: Kraft Spirals Mac and Cheese, 4 Boxes for Easy Din |
| Food | 197769934 Kraft Mac and Cheese, 4 Boxes, for Easy Dinner or Dinner Sides, Origin | $4.95 | far below comparable items | $11.27 | comparable item: Kraft Spirals Mac and Cheese, 4 Boxes for Easy Din |
| Food | 951847575 StarKist Tuna Creations Bold, Jalapeno, 2.6 oz Pouch | $4.93 | far below comparable items | $1.11 | comparable item: StarKist Tuna Creations Bold, Jalapeno, 2.6 oz Pou |
| Food | 13348062976 Gatorade Thirst Quencher Aqua Blast Sports Drink, 28 fl oz | $4.91 | far below comparable items | $7.98 | comparable item: Gatorade Thirst Quencher Sports Drink, Lemonade, 3 |
| Food | 19206603456 Betty Crocker Super Moist Delights Cake Mix, America's Birthday Cake,  | $4.83 | far below comparable items | $1.94 | comparable item: Betty Crocker Delights Super Moist, Carrot Cake Mi |
| Food | 36343354 Goya Small White Beans, 15.5 oz | $4.79 | far below comparable items | $1.70 | comparable item: Goya Small White Beans, 16 oz (Pack of 24) |
| Food | 194912139 Martha White Pumpkin Spice Flavored Muffin Mix | $4.59 | far below comparable items | $5.14 | comparable item: Simple Mills Pumpkin Muffin Mix, 9Oz (Pack of 6) |
| Food | 20984823027 Betty Crocker Super Moist Red Velvet Delights Cake Mix - 13.25 oz Box | $4.33 | far below comparable items | $1.94 | comparable item: Betty Crocker Delights Super Moist Red Velvet Cake |
| Food | 21043756659 Betty Crocker Super Moist Strawberry Delights Cake Mix - 13.25 oz Box | $4.33 | far below comparable items | $2.06 | comparable item: Betty Crocker Super Moist Strawberry Cake Mix, 15. |
| Food | 1409722413 Betty Exclusives Wednesday Super Moist Dark Chocolate Cake Mix, 13.25  | $4.18 | far below comparable items | $1.85 | comparable item: Betty Crocker Super Moist Dark Chocolate Cake Mix, |
| Food | 347661139 Chef Boyardee Pasta in Butter Sauce, Ready-to-Eat Meal, 15 oz. Can | $4.15 | far below comparable items | $1.48 | comparable item: Chef Boyardee Beef Ravioli in Pasta Sauce, Ready-t |
| Food | 277626828 Jell-O Play Edible Ocean Berry Blue Gelatin Mix, 3 oz Box | $4.03 | far below comparable items | $2.02 | comparable item: Jell-O Play Edible Ocean Berry Blue Gelatin Mix &  |
| Food | 17927370580 Confetti Cheerios Breakfast Cereal Cup, Gluten Free, Single Serve Cere | $3.95 | far below comparable items | $1.08 | comparable item: Cheerios Breakfast Cereal Cup, Gluten Free, Single |
| Food | 10295141 Del Monte Diced Tomatoes Garlic Onion, 14.5 oz Can | $3.86 | far below comparable items | $1.20 | comparable item: Del Monte Quality Diced Tomatoes With Garlic & Oni |
| Food | 137179931 Jell-O Simply Good Mixed Berry Gelatin Mix 3 oz Pouch | $3.80 | far below comparable items | $1.51 | comparable item: Jell-O Simply Good Strawberry Gelatin Mix, 3 oz Po |
| Food | 365413908 Jell-O Simply Good Mixed Berry Gelatin Mix, 3 oz Pouch | $3.80 | far below comparable items | $1.51 | comparable item: Jell-O Simply Good Strawberry Gelatin Mix, 3 oz Po |
| Food | 551295873 Jell-O Play Edible Ocean Berry Blue Gelatin Mix, 3 oz Box | $3.79 | far below comparable items | $2.02 | comparable item: Jell-O Play Edible Ocean Berry Blue Gelatin Mix &  |
| Food | 10295174 Del Monte Petite Diced Tomatoes with Jalapeno & Habanero, 14.5 oz Can | $3.74 | far below comparable items | $0.98 | comparable item: Del Monte Petite Cut Diced Tomatoes With Jalapeno  |
| Food | 10321010 Chef Boyardee Overstuffed Italian Sausage Ravioli in Tomato Sauce with | $3.73 | far below comparable items | $1.41 | comparable item: Chef Boyardee Overstuffed Italian Sausage Ravioli, |
| Food | 10449170 Chef Boyardee Chili Macaroni, Microwave Pasta, 15 Oz | $3.72 | far below comparable items | $1.24 | comparable item: Chef Boyardee Chicken Alfredo Pasta Microwave Past |
| Food | 133273497 Pasta Roni Chicken Fettuccine Pasta, 4.7 oz Box | $3.49 | far below comparable items | $1.22 | comparable item: Pasta Roni Fettuccine Alfredo, 4.7 oz Box |
| Food | 6145474937 Great Value Cinnamon Roll Cake Mix, 15.25 oz | $3.43 | far below comparable items | $1.84 | comparable item: Great Value Spice Cake Mix, 15.25 oz |
| Food | 5212491409 Clear American Sparkling Water, Blueberry Pomegranate, 33.8 fl oz | $3.30 | far below comparable items | $2.72 | median per-unit price of comparable items |
| Food | 147256362 Chef Boyardee Cheese Ravioli in Tomato and Meat Sauce, Microwavable Me | $3.21 | far below comparable items | $1.12 | comparable item: Chef Boyardee Beefaroni in Tomato and Meat Sauce,  |
| Food | 981732118 StarKist Tuna Creations Bold, Tapatio, 2.6 Ounce Pouch | $3.07 | far below comparable items | $1.24 | comparable item: StarKist Tuna Creations Bold, Sriracha, 2.6 Ounce  |
| Food | 902643654 Clear American Strawberry Punch Snow Cone Sparkling Water Beverage, 33 | $3.06 | far below comparable items | $2.09 | median per-unit price of comparable items |
| Food | 10292774 Kool-Aid: Soft Drink Mix Invisible Watermelon Kiwi Unsweetened, .13 Oz | $2.83 | far below comparable items | $5.49 | median price of the same kind of item |
| Food | 13398010 Starkist Garlic & Herb Tuna | $2.69 | far below comparable items | $1.24 | comparable item: StarKist Tuna Creations, Herb and Garlic, 2.6 oz P |
| Food | 101913072 Manhattan Chocolates Chocolate Leather - Dark Chocolate - Case Of 36 - | $0.48 | far below comparable items | $35.28 | comparable item: Manhattan Chocolates Chocolate Leather - Dark Choc |
| Food | 738227719 Gloria Jean's Hazelnut Coffee, Flavored Keurig K-Cup Pod, Medium Roast | $0.45 | far below comparable items | $45.66 | comparable item: Gloria Jean's Hazelnut Coffee, Flavored Keurig K-C |
| Food | 161915524 Primo Purified Self-Service Refill Water with Added Minerals, 1 Gallon | $0.39 | far below comparable items | $2.70 | comparable item: Primo Water 5-Gallon Bottle with Water Refill Purc |
| Food | 47237939 Great Value Bite Size Tortilla Chips, 13 oz | $0.25 | far below comparable items | $2.47 | comparable item: Great Value Bite Size Tortilla Chips, 13 oz Bag |
| Food | 115047780 Blow Pop Lollipop, Assorted Berry, 100 Count | $0.24 | far below comparable items | $20.23 | comparable item: Charms Blow Pop Assorted - 100 Count |
| Food | 402935973 La Perruche Sugar Cubes, Brown Sugar, 8.8 Oz | $0.24 | far below comparable items | $4.12 | comparable item: La Perruche Sugar Cubes, 8.8 Oz |
| Food | 288687586 WEDDERSPOON MANUKA HONEY, KFACTOR 16, 8.8 OZ. | $0.22 | far below comparable items | $30.66 | comparable item: WEDDERSPOON MANUKA HONEY, KFACTOR 16, 11.5 OZ. |
| Food | 306530998 Badia Ground Nutmeg, 2 Oz | $0.19 | far below comparable items | $2.46 | comparable item: Badia Ground Nutmeg, 2 oz (Pack of 8) |
| Food | 538859240 De Cecco Gemelli no.97 Pasta, 16 oz (12 Pack) | $0.17 | far below comparable items | $25.23 | comparable item: De Cecco Gemelli Pasta, 5 lbs |
| Food | 125268073 Tootsie Pops Assorted Flavor Lollipops, 0.6 Oz., 100 Count | $0.12 | far below comparable items | $11.42 | comparable item: Dum Dum Pops Assorted Flavor Lollipops, 10.4 oz.,  |
| Food | 729323792 Santa Cruz Organic Lemonade Juice - Strawberry , 32 FZ | $0.12 | far below comparable items | $3.05 | comparable item: Santa Cruz Organic Juice - Lemonade , 32 Fz |
| Food | 845271651 Hunts Mushroom Pasta Sauce 24 oz | $0.12 | far below comparable items | $1.84 | comparable item: Hunt’s Mushroom Pasta Sauce, 24 oz. Can |
| Food | 47235546 Kraft Unicorn Shapes Macaroni & Cheese Dinner - 5.5 oz Box | $0.09 | below range | $3.57 | comparable item: Kraft Halloween Shapes Macaroni and Cheese Dinner, |
| Food | 524174901 True Grapefruit Sugar & Caffeine Free Powdered Drink Mix | $0.09 | below range | $4.97 | median price of the same kind of item |
| Food | 119703102 (288 Count) International Delight Cold Stone Sweet Cream Creamer | $0.07 | below range | $26.41 | comparable item: International Delight Cold Stone Sweet Cream Cream |
| Food | 815455656 Skinnypop Popcorn 100 Calorie Popcorn Bags , .65 Oz | $0.07 | below range | $0.93 | comparable item: Skinnypop Popcorn 100 Calorie Popcorn Bags, .65 Oz |
| Food | 829007865 (288 Count) International Delight Cinnabon Creamer | $0.07 | below range | $18.40 | comparable item: International Delight Hazelnut Creamer, 48 Ct (4 P |
| Food | 130204721 (288 Count) International Delight Hershey Chocolate caramel Creamer | $0.06 | below range | $76.20 | comparable item: International Delight HERSHEY’S Chocolate Caramel  |
| Food | 135282277 (288 Count) International Delight Irish Cream Creamer | $0.06 | below range | $10.98 | median price of its category |
| Food | 47242186 Vigo Yellow Rice, Saffron, 5 oz | $0.05 | below range | $1.06 | median per-unit price of comparable items |
| Food | 537464914 1907 New Zealand Artesian Water, 67.6 Fl Oz. | $0.05 | below range | $32.08 | comparable item: 1907 New Zealand Artesian Water, 16.9 fl oz, 6 cou |
| Food | 47229240 Planters P3 Honey Roasted Peanuts, Sweet & Spicy Teriyaki Beef Jerky & | $0.03 | below range | $2.05 | comparable item: Planters P3 Honey Roasted Peanuts, Maple Glazed Ha |
| Food | 510494953 General N Joy Sugar Packet | $0.03 | below range | $27.12 | comparable item: Genuine Joe Sugar Packets - Packet - 0.099 Oz (2.8 |
| Food | 551782729 Diamond Crystal Hometown Market Asprtmame Blue Sweetener | $0.03 | below range | $9.44 | median price of the same kind of item |
| Food | 910247393 Diamond Crystal Hometown Market Sugar Sub Pink Sweetener | $0.03 | below range | $9.44 | median price of the same kind of item |
| Food | 207777616 POP without AV | $0.02 | below range | $15.95 | median price of the same kind of item |
| Food | 36282224 Jack Link's Wild Side Teriyaki Sausage, 4 ct, 12 oz | $0.01 | below range | $13.37 | median per-unit price of comparable items |
| Food | 100140315 Fresh Cravings Chunky Mild Salsa 2oz | $0.01 | below range | $5.65 | median price of the same kind of item |
| Food | 114241839 DiLuigi Foods Beef Steak Kabobs with Peppers Onions | $0.01 | below range | $3.81 | median price of its category |
| Food | 139078114 SIMPSON FARMS Ground Beef 85% Lean/ 15% Fat | $0.01 | below range | $10.88 | comparable item: Jensen Ground Beef and Pork Blend Frozen Patties,  |
| Food | 143982970 DiLuigi Chicken Breast Kabobs | $0.01 | below range | $10.20 | comparable item: HORMEL BREAST OF CHICKEN 2/10oz |
| Food | 155698379 Wise Organic & Kosher Free-Range Chicken Drumsticks, 1.0 PACKAGE | $0.01 | below range | $81.48 | comparable item: Kitchen Basics Organic Free-Range Chicken Stock, 3 |
| Food | 158699169 Wise Organic & Kosher Free-Range Chicken Wings, 1.0 PACKAGE | $0.01 | below range | $6.53 | median price of its category |
| Food | 165824816 Kunzler All Natural Uncured Black Forest Ham | $0.01 | below range | $4.98 | comparable item: Prima Della Black Forest Ham |
| Food | 173972297 Fresh Cravings Pico De Gallo Mild Salsa 2oz | $0.01 | below range | $5.65 | median price of the same kind of item |
| Food | 182977430 The Piggery Pork Chips Dry Rubbed W/ Rosemany + Thyme, 2.0 CT | $0.01 | below range | $6.73 | median price of the same kind of item |
| Food | 192945244 Wise Organic & Kosher Whole Chicken, 1.0 CT | $0.01 | below range | $6.53 | median price of its category |
| Food | 196459912 Shady Brook Farms Young Turkey Breast, 1.0 CT | $0.01 | below range | $6.36 | median price of the same kind of item |
| Food | 201352560 Lunds & Byerlys Uncured Honey Ham 1 ea | $0.01 | below range | $3.12 | comparable item: Plumrose 4x6 Honey Ham |
| Food | 214944319 Brunckhorst Boars Head Cheese, 1 ea | $0.01 | below range | $4.63 | median price of the same kind of item |
| Food | 268276998 Prairie Fresh Pork Loin Backribs 1 ea | $0.01 | below range | $6.56 | comparable item: Prairie Fresh Prime Cracked Rosemary Pork Loin Fil |
| Food | 288411977 Instant K Cafe Solo Display | $0.01 | below range | $5.48 | median price of its category |
| Food | 308970211 Pride of the Farm Drumsticks Turkey 1 ea | $0.01 | below range | $2.73 | comparable item: Chef-Ko Smoked Turkey Drumsticks |
| Food | 351061195 Purely Inspired Customer Value Program For 12 Inch Bikes | $0.01 | below range | $23.12 | median price of the same kind of item |
| Food | 357582687 Clemens Food Group Hatfield Pork Tenderloin, 1 ea | $0.01 | below range | $6.53 | median price of its category |
| Food | 399053009 Coborn's Boneless Americas Cut Chop Premium Duroc Pork 1 ea | $0.01 | below range | $5.43 | median price of the same kind of item |
| Food | 416882967 Cust Value Prog Cvp | $0.01 | below range | $5.48 | median price of its category |
| Food | 428702933 Winchester Farms Ground Beef Stuffed Peppers 1 Each | $0.01 | below range | $6.53 | median price of its category |
| Food | 429767900 Services Non Taxable Cvmp | $0.01 | below range | $3.81 | median price of its category |
| Food | 441721276 Lunds & Byerlys Tinga Chicken Empanada 1 ea | $0.01 | below range | $7.13 | median price of its category |
| Food | 514084495 Hormel Always Tender Combo Pork Rib Chops 1 ea Tray | $0.01 | below range | $5.43 | median price of the same kind of item |
| Food | 555920767 Meijer Markets of Meijer Chicken Breast, 1 ea | $0.01 | below range | $5.95 | median price of the same kind of item |
| Food | 620674899 Bella Linea Coffee Red Display | $0.01 | below range | $15.37 | median price of the same kind of item |
| Food | 635961391 MTN DEW AMP GAME FUEL, 4 Flavor Variety Pack, 16 oz Cans, 12 Count + F | $0.01 | below range | $52.86 | median per-unit price of comparable items |
| Food | 653271293 Pride of the Farm Wings Turkey 1 ea | $0.01 | below range | $6.36 | median price of the same kind of item |
| Food | 661485947 Sugardale Center Slice Smoked Ham 1 ea | $0.01 | below range | $5.98 | median price of the same kind of item |
| Food | 684792813 Hormel Always Tender Hatch Seasoned Pork Rib Chop 1 ea | $0.01 | below range | $5.43 | median price of the same kind of item |
| Food | 687783849 Mitica Marcona Almonds With Skins | $0.01 | below range | $7.38 | comparable item: Nature's Tree Marcona Almonds, 8.5 oz Bag |
| Food | 731096895 N'Joy Saccharin Sugar Substitute, 83024 (21202066) | $0.01 | below range | $55.69 | median per-unit price of comparable items |
| Food | 735833430 DCK 2021 WM CFT 52FT. CDT POP KIT | $0.01 | below range | $15.95 | median price of the same kind of item |
| Food | 758679041 Lunds & Byerlys Premium Hard Salami 1 ea | $0.01 | below range | $5.48 | comparable item: Prima Della Hard Salami |
| Food | 759357673 Freshness Guaranteed Chocolate Chip Cookie Topped Donuts, 10 oz, 4 Cou | $0.01 | below range | $25.73 | comparable item: Freshness Guaranteed Chocolate Chip Muffin Minis,  |
| Food | 771705201 Smithfield Smithfield Smokehouse Reserve Ham, 1 ea | $0.01 | below range | $5.98 | median price of the same kind of item |
| Food | 818070456 Boar's Head Vermont Cheddar Cheese | $0.01 | below range | $5.43 | comparable item: Fritz Cheddar Cheese, 16 oz |
| Food | 869515102 Pride of the Farm Thighs Turkey 1 ea | $0.01 | below range | $6.36 | median price of the same kind of item |
| Food | 913604428 Red Smith Pigs Feet | $0.01 | below range | $7.15 | median price of its category |
| Food | 921416426 Lunds & Byerlys Smoked Uncured Ham 1 ea | $0.01 | below range | $9.97 | comparable item: Dietz And Watson D&w Ham Applewood Smoked Uncured  |
| Food | 978507180 Mr Coffee Cafe Barrista Display | $0.01 | below range | $8.26 | median price of the same kind of item |
| Health and Medicine | 114433396 Relief Pak HotSpot Portable Moist Heat Pack - for Spine-Large Size - 1 | $150.00 | far below comparable items | $15.59 | comparable item: Relief Pak® HotSpot® Moist Heat Pack - spine-small |
| Health and Medicine | 497317067 Tellsell Non-invasive & non-surgical Shape-N-Freeze Body Sculpting Bel | $150.00 | far below comparable items | $7.50 | comparable item: Professional Non Surgical Body Sculpting Shape N F |
| Health and Medicine | 920556603 Plant Therapy Boronia Absolute Essential Oil 5 mL (1/6 oz) 100% Pure | $149.95 | far below comparable items | $18.99 | comparable item: Plant Therapy Cardamom Essential Oil 5 mL (1/6 oz) |
| Health and Medicine | 447910751 Foam Insoles 3-Pack | $148.80 | far below comparable items | $36.99 | comparable item: 3-Pack Foam Insoles |
| Health and Medicine | 33944298 Relief Pak\xc2\xae Hot Button\xc2\xae Reusable Instant Hot Compress -  | $148.64 | far below comparable items | $62.74 | comparable item: Relief Pak\xc2\xae Hot Button\xc2\xae Reusable Ins |
| Health and Medicine | 33943494 Relief Pak\xc2\xae ColdSpot\xe2\x84\xa2 Black Urethane Pack - standard | $147.18 | far below comparable items | $92.74 | comparable item: Relief Pak\xc2\xae ColdSpot\xe2\x84\xa2 Black Uret |
| Health and Medicine | 316098547 Relief Pak\xc2\xae ColdSpot\xe2\x84\xa2 Black Urethane Pack - circular | $147.18 | far below comparable items | $13.47 | comparable item: Relief Pak\xc2\xae ColdSpot\xe2\x84\xa2 Black Uret |
| Health and Medicine | 805083485 Relief Pak Cold n\' Hot elastomer pack, head (3" x 12.5"), case of 12 | $146.84 | far below comparable items | $14.52 | comparable item: Relief Pak Cold n' Hot Elastomer Hot/Cold Pack, He |
| Health and Medicine | 590216836 Pu Health Bunion Corrector Hallux Valgus Relief Sleeve with Gel Cushio | $146.42 | far below comparable items | $21.42 | comparable item: Bunion Corrector, Hallux Valgus Bunion Brace Splin |
| Health and Medicine | 165400571 Optical 20/20 Lubricant - Lubricante Para Ojos 0.6 Oz Azul (Pack of 30 | $146.14 | far below comparable items | $115.20 | median per-unit price of comparable items |
| Health and Medicine | 114081880 ThermaCELL ProFLEX Heavy Duty Heated Shoe Insoles with Bluetooth Compa | $145.83 | far below comparable items | $113.53 | comparable item: Thermacell Heated Insoles ProFLEX-Large |
| Health and Medicine | 47075646 Combat Sports Contoured Thai Pads | $144.99 | far below comparable items | $13.99 | median price of its category |
| Health and Medicine | 129504247 Relief Pak\xc2\xae ColdSpot\xe2\x84\xa2 Black Urethane Pack - neck con | $144.14 | far below comparable items | $14.11 | comparable item: Relief Pak\xc2\xae ColdSpot\xe2\x84\xa2 Black Uret |
| Health and Medicine | 495347910 ALLERGY RELIEF 180 | $143.00 | far below comparable items | $7.96 | comparable item: ZYRTEC® Allergy Relief |
| Health and Medicine | 107670095 Plant Therapy Melissa Organic Essential Oil | 100% Pure, USDA Certifie | $142.95 | far below comparable items | $12.99 | comparable item: Plant Therapy Organic Lemon Essential Oil 100% Pur |
| Health and Medicine | 23439719 Medline Nonsterile Woven Gauze Sponges 8 Ply - 4" x 4" - 200/Box - Whi | $142.86 | far below comparable items | $5.40 | comparable item: Medline, MIINON25212, Nonsterile Woven Gauze Spong |
| Health and Medicine | 263504767 LIDOCAINE 4% CREAM | $142.71 | far below comparable items | $33.66 | comparable item: Anecream 4% Lidocaine Cream 30 g |
| Health and Medicine | 28906542 Vitamin C | $141.79 | far below comparable items | $11.39 | median price of the same kind of item |
| Health and Medicine | 1547999825 Band-aid Flexible Fabric adhsve Bandages - 1" - 1200/carton - 100 Per  | $141.31 | far below comparable items | $8.97 | comparable item: Band-Aid Brand Flexible Fabric Bandages, 100 Count |
| Health and Medicine | 47363603 Thermacell Heated Insoles ProFLEX-X-Large | $139.99 | far below comparable items | $113.53 | comparable item: Thermacell Heated Insoles ProFLEX-Large |
| Health and Medicine | 132831184 Gerbing 3V Heated Insole - S/M | $139.99 | far below comparable items | $116.99 | comparable item: Gerbing 3V Heated Insole - L/XL |
| Health and Medicine | 116373127 Face Pore for Men Daily Pads Facial Pore head Facial Cleaning Spatula  | $139.97 | far below comparable items | $90.72 | comparable item: Foam Pore Remover Hair Puff Comb Face Wash Facial  |
| Health and Medicine | 144596657 Skin Remover for Body Korean Electronic Remover for Feet Feet Scrapers | $139.97 | far below comparable items | $7.84 | median price of the same kind of item |
| Health and Medicine | 152119645 Shuliwen Artibetter Sole Insoles 4CM Height Increase Shoe Lifts for Me | $139.97 | far below comparable items | $13.60 | median price of the same kind of item |
| Health and Medicine | 156598834 Whipped Shave Butter Drunken Elephant Skin Care Face Roller Skin Care  | $139.97 | far below comparable items | $34.99 | comparable item: Hydro Facial compatible with Machine My Face Clean |
| Health and Medicine | 173405789 C for Face Mens Face Wash Ordinary Face Pore Eraser for Bigger at Home | $139.97 | far below comparable items | $10.64 | median price of the same kind of item |
| Health and Medicine | 197581039 Shea Conditioner Leave in Conditioner for Kids Natural Leave in Condit | $139.97 | far below comparable items | $81.63 | comparable item: Verb Hair Mini Comb Leave in Conditioner for Dry D |
| Health and Medicine | 709502761 Pediatric Aerosol Mask with Nebulizer - WST0312 | $139.43 | far below comparable items | $6.79 | median price of the same kind of item |
| Health and Medicine | 437123060 SURFIT Natura Durahesive Barrier CTF Wht Tape Collar by ConvaTec - SQU | $138.63 | far below comparable items | $99.58 | comparable item: SURFIT Durahesive Barrier w/CTF Opening w/o Collar |
| Health and Medicine | 1363352313 Sleep Gummy 14ct | $138.18 | far below comparable items | $4.21 | comparable item: Natrol® MelatoninMax™ Sleep Gummy, Blueberry Flavo |
| Health and Medicine | 784708049 SURFIT Natura Durahesive Barrier CTF Wht Tape Collar by ConvaTec - SQU | $137.17 | far below comparable items | $99.58 | comparable item: SURFIT Durahesive Barrier w/CTF Opening w/o Collar |
| Health and Medicine | 772889310 Patented Fat Freezing Tone and Sculpt System (Fat Freezer with 3 Pads  | $136.31 | far below comparable items | $11.99 | median price of the same kind of item |
| Health and Medicine | 620818095 Tylenol 20pc Inf Tylmtrn Sdk | $135.48 | far below comparable items | $10.36 | median price of the same kind of item |
| Health and Medicine | 1374516482 9pcjs Gauze Top Sol | $134.82 | far below comparable items | $7.49 | median price of the same kind of item |
| Health and Medicine | 180896158 Alka-seltzer As Chews Fspw 15pc | $134.55 | far below comparable items | $3.24 | median per-unit price of comparable items |
| Health and Medicine | 835649930 Alka-seltzer As Chew Mixed 20pc | $134.40 | far below comparable items | $4.32 | median per-unit price of comparable items |
| Health and Medicine | 461306491 Leg Massageing Slow Inflating Therapeutic Pain Reliever Device | $133.70 | far below comparable items | $9.47 | median price of the same kind of item |
| Health and Medicine | 44324532 Post-Op Sterile Gauze - NON21442 | $133.32 | far below comparable items | $12.77 | comparable item: Post-Op Sterile Gauze - NON21442Z |
| Health and Medicine | 228803980 Relief Pak Cold n\' Hot elastomer pack, eye (3" x 9"), case of 12 | $131.63 | far below comparable items | $12.50 | comparable item: Relief Pak Cold n' Hot Elastomer Eye Wrap, 3" x 9" |
| Health and Medicine | 441526718 Relief Pak\xc2\xae Cold Pack Cover - standard - Case of 12 | $131.10 | far below comparable items | $13.31 | comparable item: Relief Pak\xc2\xae Cold Pack Cover - standard |
| Health and Medicine | 103374350 WaxWel Paraffin - 36 x 1-lb Blocks - Rose Blossom Fragrance | $130.94 | far below comparable items | $34.10 | comparable item: WaxWel Paraffin - 6 x 1-lb Blocks - Rose Blossom F |
| Health and Medicine | 29004968 Arthur Andrew Medical, Syntol, 3-in-1 Formula with Probiotics, Prebiot | $129.99 | far below comparable items | $64.35 | median per-unit price of comparable items |
| Health and Medicine | 45010383 Reliefband Classic Nausea and Motion Sickness Relief Wristband | $129.99 | far below comparable items | $4.97 | comparable item: Pepto Nausea Motion Sickness Relief, 10 Count |
| Health and Medicine | 879977058 Elite Fat Freeze System. Patented Fat Freezer Body Sculpting System fo | $129.99 | far below comparable items | $101.56 | comparable item: Elite Fat Freeze System. Patented Fat Freezer Body |
| Health and Medicine | 990417356 Pedialyte AdvancedCare Plus Electrolyte Powder Packets, Variety Pack | $129.00 | far below comparable items | $1.98 | comparable item: Pedialyte AdvancedCare Plus Electrolyte Powder, Be |
| Health and Medicine | 162463507 Niferex 150 Iron Supplement, 90 Count | $128.48 | far below comparable items | $18.54 | comparable item: Feosol Iron Supplement Therapy, 40 count |
| Health and Medicine | 982151738 Extra Thick Cushioned Arch Support Pads for Aching and Painful Feet | $128.00 | far below comparable items | $9.81 | comparable item: Extra Thick Cushioned Arch Support Pads for Aching |
| Health and Medicine | 595275634 QTEST (Box of 20) ETG ALCOHOL 80 Hour detection single drug test dip i | $127.99 | far below comparable items | $6.99 | comparable item: QTEST ETG ALCOHOL 80 Hour detection single drug te |
| Health and Medicine | 33943946 Skillbuilders wrap-around collar | $127.89 | far below comparable items | $11.82 | median price of the same kind of item |
| Health and Medicine | 642082834 Elite Fat Freeze System. Patented Fat Freezer Body Sculpting System fo | $124.52 | far below comparable items | $114.93 | comparable item: Elite Fat Freeze System. Patented Fat Freezer Body |
| Health and Medicine | 119144412 Relief Pak\xc2\xae HotSpot\xc2\xae Moist Heat Pack - neck contour - 7" | $124.50 | far below comparable items | $83.83 | comparable item: Relief Pak\xc2\xae HotSpot\xc2\xae Moist Heat Pack |
| Health and Medicine | 33943515 Relief Pak\xc2\xae ColdSpot\xe2\x84\xa2 Blue Vinyl Pack - circular - 1 | $122.91 | far below comparable items | $97.37 | comparable item: Relief Pak\xc2\xae ColdSpot\xe2\x84\xa2 Blue Vinyl |
| Health and Medicine | 23477380 Medline Sterile 12 Ply Cotton Gauze Sponges 12 Ply - 3" x 3" - 80/Box  | $121.58 | far below comparable items | $22.91 | comparable item: Medline, MIINON21424, Sterile 12 Ply Cotton Gauze  |
| Health and Medicine | 15826757 Bulkee II Sterile Cotton Gauze Bandages - NON25865 | $121.57 | far below comparable items | $7.35 | comparable item: Bulkee II Sterile Cotton Gauze Bandages - NON25865 |
| Health and Medicine | 129655542 Relief Pak HotSpot Moist Heat Pack Cover - 12" Diameter - Circular - 1 | $121.25 | far below comparable items | $11.63 | comparable item: Relief Pak HotSpot Moist Heat Pack Cover - 12 in D |
| Health and Medicine | 766449656 Corrector and Hallux Valgus Relief Sleeve with liquid Cushion Pads, Be | $120.64 | far below comparable items | $11.99 | median price of the same kind of item |
| Health and Medicine | 513902151 Corrector and Hallux Valgus Relief Sleeve with liquid Cushion Pads, Be | $119.99 | far below comparable items | $26.39 | comparable item: IGIA Bunion Corrector and Bunion Relief Sleeve wit |
| Health and Medicine | 865845189 Corrector and Hallux Valgus Relief Sleeve with liquid Cushion Pads, Be | $119.99 | far below comparable items | $3.55 | median per-unit price of comparable items |
| Health and Medicine | 988637853 Corrector and Hallux Valgus Relief Sleeve with liquid Cushion Pads, Be | $119.99 | far below comparable items | $12.00 | comparable item: Bunion Corrector and Orthopedic Hallux Valgus Reli |
| Health and Medicine | 23439718 Medline, MIINON25312, Nonsterile Woven Gauze Sponges, 200 / Box, White | $119.47 | far below comparable items | $25.98 | comparable item: Medline, MIINON25408, Nonsterile Woven Gauze Spong |
| Health and Medicine | 152267484 3M Transparent Film Dressing Bandage, 4" x 4.75" | $117.00 | far below comparable items | $6.96 | comparable item: Equate Transparent Dressing, 8 Count |
| Health and Medicine | 135480174 Clean And Clear Face Wash Glam Glow Hand Scrub Hand Food Mens How to G | $116.64 | far below comparable items | $10.10 | median price of the same kind of item |
| Health and Medicine | 207603759 AllSource MD 12 Panel Drug Dip Test, 6125 Configuration (25 pack) | $116.13 | far below comparable items | $15.95 | comparable item: AllSource MD 6 Panel Dip Drug Test, 564 Configurat |
| Health and Medicine | 43238790 Sterile Bulkee Super Fluff Sponge - NON25852Z | $115.89 | far below comparable items | $47.29 | comparable item: Bulkee Lite Non-Sterile Conforming Bandages - NON2 |
| Health and Medicine | 282155471 Cobanâ„¢ Latex Cohesive Bandages by 3M Healthcare - MMM1584 | $112.07 | far below comparable items | $12.89 | comparable item: Microfoam Surgical Tape by 3M healthcare - MMM1528 |
| Health and Medicine | 393355220 AllSource MD 12 Panel Drug Dip Test, 1124 Configuration, 25 pk | $111.85 | far below comparable items | $15.95 | comparable item: AllSource MD 6 Panel Dip Drug Test, 564 Configurat |
| Health and Medicine | 596510738 Raw Generation 5-Day Protein Cleanse – High Protein Juice Cleanse with | $109.97 | far below comparable items | $9.03 | median price of the same kind of item |
| Health and Medicine | 133341341 Bath Spa Items Cute Korean Stuff Eyelid Wipes Makeup Stuff Piercing Af | $104.52 | far below comparable items | $8.31 | median price of the same kind of item |
| Health and Medicine | 158406515 Bath Spa Items Cute Korean Stuff Eyelid Wipes Makeup Stuff Piercing Af | $104.52 | far below comparable items | $8.31 | median price of the same kind of item |
| Health and Medicine | 50212257 Kerlix Bandage Roll Gauze, 3 yds | $104.42 | far below comparable items | $2.58 | comparable item: S/B Gauze Bandage 3 X2.5yds |
| Health and Medicine | 15688911216 Alka-Seltzer Efferve | $104.00 | far below comparable items | $9.23 | median price of the same kind of item |
| Health and Medicine | 720543551 Alka-seltzer As Mixed 15pc Fspw | $100.80 | far below comparable items | $3.24 | median per-unit price of comparable items |
| Health and Medicine | 15235650438 30" Antacid Chew 18 | $100.44 | far below comparable items | $6.96 | comparable item: Flanax Antacid 12 oz |
| Health and Medicine | 15319000312 EQ Antacid Chew 30 i | $100.00 | far below comparable items | $17.46 | comparable item: EQ ANTACID |
| Health and Medicine | 268483078 South Beach Diet 7 Day Phase 2 Frozen Weight Loss Kit, 21 Meals | $99.99 | far below comparable items | $5.99 | median price of the same kind of item |
| Health and Medicine | 704406445 AllSource MD 10 Panel Drug Dip Test, 4104 Configuration, (25 pack) | $99.75 | far below comparable items | $15.95 | comparable item: AllSource MD 6 Panel Dip Drug Test, 564 Configurat |
| Health and Medicine | 467098241 AllSource MD 10 Panel Drug Dip Test, 7104 Configuration, (25 pack) | $99.28 | far below comparable items | $15.95 | comparable item: AllSource MD 6 Panel Dip Drug Test, 564 Configurat |
| Health and Medicine | 185165182 Foot Remover Gel Cuticle Remover Gel Pumice Stone Feet Cuticle Care Fo | $93.31 | far below comparable items | $62.73 | comparable item: Foot Pumice Stone for Heavy Feet Grader Pretty Han |
| Health and Medicine | 100988891 Liquid Bandage Spray Liquid Skin Bandage Band Liquid Bandage Liquid Ba | $90.72 | far below comparable items | $5.09 | comparable item: Curad Liquid Spray Bandage, 40 mL |
| Health and Medicine | 176161685 Liquid Bandage Spray Liquid Skin Bandage Band Liquid Bandage Liquid Ba | $89.42 | far below comparable items | $5.09 | comparable item: Curad Liquid Spray Bandage, 40 mL |
| Health and Medicine | 50212364 Tubigrip Cotton Elastic Tubular Support Bandage, Size F, 2 yds | $87.92 | far below comparable items | $68.93 | comparable item: Tubigrip Cotton Elastic Tubular Support Bandage, S |
| Health and Medicine | 482378861 EYEGLASS CLEANING CLOTHS 2PK MICROFIBER AST COLOR/MERCH STRIP, Case Pa | $86.68 | far below comparable items | $6.23 | median price of the same kind of item |
| Health and Medicine | 32574505 Kleenex Alcohol-Free Foam Hand Sanitizer, 1,000 ml, Clear, 6/Carton | $86.56 | far below comparable items | $5.98 | median price of the same kind of item |
| Health and Medicine | 573769972 Co-Flex LF2 Non-Sterile Latex-Free Bandages - MDS089002 | $85.04 | far below comparable items | $12.67 | comparable item: Co-Flex LF2 Non-Sterile Latex-Free Bandages - MDS0 |
| Health and Medicine | 146119810 Filler for Deep Instantly Head Strip Nose Pimple Patch Daily Facial Mo | $83.61 | far below comparable items | $8.31 | median price of the same kind of item |
| Health and Medicine | 21464407840 Fabric Bandage Display | $83.00 | far below comparable items | $12.28 | comparable item: FABRIC BANDAGE3/4X3BX100 (Pack of 1) |
| Health and Medicine | 166178286 Skin Remover for Feet Pedicure Liners Disposable Wart Remover for Face | $81.29 | far below comparable items | $7.14 | median price of the same kind of item |
| Health and Medicine | 27757152 CURAD Sterile Xeroform Gauze - CUR253590H | $81.25 | far below comparable items | $27.36 | comparable item: CURAD Sterile Xeroform Gauze - CUR253440H |
| Health and Medicine | 50212360 Molnlycke 1438 Tubigrip Cotton Tubular Bandage | $81.24 | far below comparable items | $65.85 | comparable item: Molnlycke 1437 Tubigrip Cotton Tubular Bandage |
| Health and Medicine | 47075609 Ringside Ultimate Classic Boxing Gauze - 50 Rolls | $79.99 | far below comparable items | $69.99 | comparable item: Ringside Super Boxing Gauze - Box of 50 Rolls |
| Health and Medicine | 48938516 Oral Electrolyte Solution For Children & Adults, Hydration Drink, Stra | $79.99 | far below comparable items | $3.75 | comparable item: Oral Electrolyte Solution For Children & Adults, H |
| Health and Medicine | 50212362 Molnlycke 1448 Tubigrip Cotton Tubular Bandage | $79.87 | far below comparable items | $65.85 | comparable item: Molnlycke 1437 Tubigrip Cotton Tubular Bandage |
| Health and Medicine | 50212392 Molnlycke Lyofoam Max Dressing First Aid Gauze Box 10 Count | $78.90 | far below comparable items | $6.14 | median per-unit price of comparable items |
| Health and Medicine | 50212357 Molnlycke 1439 Tubigrip Tubular Bandage Size G Natural 4 1/2 in. x 10M | $78.87 | far below comparable items | $65.85 | comparable item: Molnlycke 1437 Tubigrip Cotton Tubular Bandage |
| Health and Medicine | 975505532 AllSource MD 10 Panel Dip Card, 6104 (25 Pack) | $77.38 | far below comparable items | $2.40 | comparable item: AllSource MD 2 Panel Buprenorphene / TCA Dip Card |
| Health and Medicine | 835669321 Co-Flex Sterile Latex Bandages - DYNJ086003 | $77.10 | far below comparable items | $9.01 | comparable item: Co-Flex Sterile Latex Bandages - DYNJ086004H |
| Health and Medicine | 14376703841 KFFKFF Scent Air Machine, 180ml Bluetooth Intelligent Aroma Oil Distri | $76.99 | far below comparable items | $45.07 | comparable item: KFFKFF Scent Air Machine, 480ml Intelligent Blueto |
| Health and Medicine | 499031593 Natural Aid For Scabies, Psoriasis, Jock Itch, Ringworm, Herpes - Herb | $74.97 | far below comparable items | $26.43 | median per-unit price of comparable items |
| Health and Medicine | 557343407 Natural Aid For Scabies, Psoriasis, Jock Itch, Ringworm, Herpes - Herb | $74.97 | far below comparable items | $26.43 | median per-unit price of comparable items |
| Health and Medicine | 43249183 Non-Sterile Matrix Elastic Bandages - MDS087006LF | $74.83 | far below comparable items | $38.56 | comparable item: Non-Sterile Matrix Elastic Bandages - MDS087002LF |
| Health and Medicine | 48319539 Acetaminophen Suppository Pediatric Perrigo Pharmaceuticals, 12 ct | $74.54 | far below comparable items | $1.80 | median per-unit price of comparable items |
| Health and Medicine | 54135660 Bayer Baby Aspirin Regimen Low Dose Ente | $73.70 | far below comparable items | $6.97 | median price of the same kind of item |
| Health and Medicine | 885495939 Easy@Home 10 Panel Instant Drug Test Kits - Testing Marijuana (THC), C | $73.65 | far below comparable items | $42.81 | comparable item: Easy@Home 12 Pack - Easy@Home 10 Panel Instant Dru |
| Health and Medicine | 797051566 Co-Flex LF2 Non-Sterile Latex-Free Bandages - MDS089004CP | $73.63 | far below comparable items | $12.67 | comparable item: Co-Flex LF2 Non-Sterile Latex-Free Bandages - MDS0 |
| Health and Medicine | 702697829 Co-Flex LF2 Non-Sterile Latex-Free Bandages - MDS089003 | $72.57 | far below comparable items | $12.67 | comparable item: Co-Flex LF2 Non-Sterile Latex-Free Bandages - MDS0 |
| Health and Medicine | 50212361 Tubigrip Cotton Tubular Bandage, Bx , 1 | $71.18 | far below comparable items | $57.89 | comparable item: Tubigrip Cotton/Elastic Elasticated Tubular Bandag |
| Health and Medicine | 733614234 Co-Flex Non-Sterile Latex Bandages - MDS086006 | $70.30 | far below comparable items | $12.27 | comparable item: Co-Flex Non-Sterile Latex Bandages - MDS086003H |
| Health and Medicine | 52645525 Cascadian Farm Protein Peanut Butter Chocolate Chip Chewy Bars, 5-1.77 | $64.18 | far below comparable items | $39.09 | comparable item: Cascadian Farm Organic Peanut Butter Chip Chewy Gr |
| Health and Medicine | 220476443 AllSource MD 5 Panel Drug Dip Test, 254 Configuration (25 Pack) | $61.90 | far below comparable items | $15.95 | comparable item: AllSource MD 6 Panel Dip Drug Test, 564 Configurat |
| Health and Medicine | 267139473 AllSource MD 5 Panel Drug Dip Test, 754 Configuration (25 Pack) | $61.90 | far below comparable items | $15.95 | comparable item: AllSource MD 6 Panel Dip Drug Test, 564 Configurat |
| Health and Medicine | 698648915 Atkins Chocolate Chip Cookie Dough Protein Meal Bar, High Fiber, Low S | $53.88 | far below comparable items | $8.00 | comparable item: FITCRUNCH High Protein Baked Bar, Chocolate Chip C |
| Health and Medicine | 39785136 NOW Essential Oils, Patchouli Oil, Earthy Aromatherapy Scent, Steam Di | $47.98 | far below comparable items | $57.96 | comparable item: NOW Essential Oils, Patchouli Oil, Earthy Aromathe |
| Health and Medicine | 638475636 Atkins Blueberry Greek Yogurt Protein Meal Bar, Fiber Bar, High Protei | $47.88 | far below comparable items | $7.98 | comparable item: Atkins Protein-Rich Meal Bar, Blueberry Greek Yogu |
| Health and Medicine | 55409166 Neogen Corporation 79200 Gallon Isopropyl Alcohol | $44.48 | far below comparable items | $17.24 | median price of its category |
| Health and Medicine | 55109205 Nutrisystem NutriCRUSH Lunch Strawberry Yogurt Bars, 1.8 oz, 5 count | $41.88 | far below comparable items | $6.98 | comparable item: Nutrisystem NutriCRUSH Lunch Strawberry Yogurt Bar |
| Health and Medicine | 55433625 Neogen Corporation GAL Isopropyl Alcohol 4 Pack | $40.90 | far below comparable items | $58.42 | comparable item: 91% Isopropyl Alcohol, 32 Fl Oz 2 count |
| Health and Medicine | 257212679 Nutrisystem® Strawberry Yogurt Bar Pack, 15 Count - Ready to Eat Lunch | $29.99 | far below comparable items | $2.50 | median price of the same kind of item |
| Health and Medicine | 39493979 NOW Essential Oils, Ylang Ylang Extra Oil, Steam Distilled, 100% Pure, | $26.39 | far below comparable items | $7.98 | comparable item: NOW Essential Oils, Tea Tree Oil, Steam Distilled, |
| Health and Medicine | 641237589 Premier Protein Shake, Pumpkin Spice, 30g Protein, 11.5 fl oz, 1 Ct | $8.39 | far below comparable items | $2.66 | comparable item: Premier Protein Shake, Pumpkin Spice, Limited Time |
| Health and Medicine | 15667503417 Premier Protein Shake, Indulgence Chocolate Strawberry, 30g Protein, 1 | $8.08 | far below comparable items | $2.66 | comparable item: Premier Protein Indulgence Shake, Chocolate Covere |
| Health and Medicine | 17355951834 Bloom Nutrition Pop Prebiotic Soda, Winter Pomberry Limited Edition, 1 | $5.46 | far below comparable items | $1.97 | comparable item: Bloom Nutrition Pop Prebiotic Soda, Orange, 12 fl  |
| Health and Medicine | 597141993 Doctor's Best High Absorption CoQ10 + BioPerine Softgels,100 Mg, 120 C | $0.50 | far below comparable items | $23.48 | comparable item: Doctor's Best High Absorption CoQ10 + BioPerine Ca |
| Health and Medicine | 444003742 LIT™ On-The-Go Pre-Workout, Snow Cone, 16 Ounces | $0.40 | far below comparable items | $5.49 | comparable item: Beyond Raw® LIT™ On-The-Go Pre-Workout, Jolly Ranc |
| Health and Medicine | 525433284 Sundown Melatonin 10 Mg, 90 Capsules | $0.16 | far below comparable items | $7.17 | comparable item: Life Extension Melatonin 1 mg, 60 Capsules |
| Health and Medicine | 641573941 Citracal +D3 Maximum Calcium Citrate Caplets, 120 Ct | $0.09 | below range | $7.44 | comparable item: Citracal Calcium Citrate Maximum Plus Caplets Plus |
| Health and Medicine | 11162655308 Pip Lancets 30G | $0.09 | below range | $3.34 | comparable item: Relion 30g Lancets 200ct |
| Health and Medicine | 390451725 ibuprofen | $0.08 | below range | $6.23 | comparable item: IBUPROFEN |
| Health and Medicine | 15557056062 LORAZEPAM TB ANI 2MG | $0.08 | below range | $17.24 | median price of its category |
| Health and Medicine | 15670901637 GLYCERIN USP M 100ML | $0.08 | below range | $5.37 | comparable item: Pharmacy Glycerin Liqui 473ml |
| Health and Medicine | 15685659367 ORA-PLUS ORAL 473ML | $0.08 | below range | $149.78 | median per-unit price of comparable items |
| Health and Medicine | 295737828 ibuprofen | $0.06 | below range | $6.23 | comparable item: IBUPROFEN |
| Health and Medicine | 103451097 Major Banophen Diphenhydramine Hydrochloride, Pink, 100 ct | $0.05 | below range | $5.97 | comparable item: Major Banophen Diphenhydramine Hydrochloride Mini  |
| Health and Medicine | 343961824 Easy Touch 21G X 1" | $0.04 | below range | $1.85 | median per-unit price of comparable items |
| Health and Medicine | 140282905 Major ProSight Vitamin & Mineral Ascorbic Acid Supplement Tabs, Gray,  | $0.03 | below range | $6.13 | comparable item: Major Certa-Vite Ascorbic Acid Vitamin & Mineral S |
| Health and Medicine | 15523469498 DIAZEPAM TB AURO 2MG | $0.03 | below range | $17.24 | median price of its category |
| Health and Medicine | 15541463002 DIAZEPAM TB AURO 2MG | $0.03 | below range | $17.24 | median price of its category |
| Health and Medicine | 400460056 72 PC SUNGLASS RACK | $0.02 | below range | $5.85 | median per-unit price of comparable items |
| Health and Medicine | 6932716225 INFUSE® for Astigmatism | $0.02 | below range | $130.00 | comparable item: INFUSE® MULTIFOCAL Bausch & Lomb |
| Health and Medicine | 10902524938 PRECISION 7 SPHERE TRIAL | $0.02 | below range | $22.42 | median price of its category |
| Health and Medicine | 13101116169 Clariti 1 D MF 3 Trial Add HI | $0.02 | below range | $22.42 | median price of its category |
| Health and Medicine | 19445268635 ACUVUE® OASYS MAX 1-Day Multifocal for Astigmatism | $0.02 | below range | $125.00 | comparable item: ULTRA® Multifocal for Astigmatism |
| Health and Medicine | 251424300 Bausch & Lomb +0.00 EUREKA! DAILY - 90 PACK | $0.01 | below range | $22.42 | median price of its category |
| Health and Medicine | 564171878 WMD49 2021 Polar Optics Sunglass Header GRAPHIC | $0.01 | below range | $15.00 | median price of its category |
| Health and Medicine | 635487500 Equate Folding Knee Walker with Storage Bag Riser Sample | $0.01 | below range | $138.00 | comparable item: Equate Folding Knee Walker with Adjustable Height  |
| Health and Medicine | 939162041 WMD49 2021 Polar Optics Tower Sunglass Header GRAPHIC | $0.01 | below range | $15.00 | median price of its category |
| Health and Medicine | 9772668018 OMEPRAZOLE 20 MG | $0.01 | below range | $92.99 | comparable item: Equaline Omeprazole 20mg, 42 CT (Pack of 3) |
| Home | 51406417 West Bend CL401V Venti Hot Beverage Maker, Black | $99.99 | far below comparable items | $33.34 | comparable item: West Bend CL50024 Cocoa Crazy 24-Ounce Hot Beverag |
| Home | 257302423 KitchenAid Metal Automatic Milk Frother Attachment, Onyx Black, KESMK5 | $99.99 | far below comparable items | $57.22 | comparable item: KitchenAid Metal Automatic Milk Frother Attachment |
| Home | 302350477 Convection Pizza Oven | $99.99 | far below comparable items | $48.52 | comparable item: Magic Chef Pizza Oven |
| Home | 638590366 Best Automatic Hand Sanitizer Dispenser with Tray 1,200 mL Capacity, 5 | $99.99 | far below comparable items | $31.90 | comparable item: Purell CS6 Automatic Hand Sanitizer Dispenser 1200 |
| Home | 778262298 KitchenAid Metal Automatic Milk Frother Attachment, Empire Red, KESMK5 | $99.99 | far below comparable items | $57.22 | comparable item: KitchenAid Metal Automatic Milk Frother Attachment |
| Home | 20172614028 Dreo BaristaMaker All-in-One Electric Milk Frother and Warmer, 15 oz S | $99.99 | far below comparable items | $45.99 | comparable item: Hamilton Beach Electric Milk Frother & Warmer, 3 F |
| Home | 20220116937 ONSON Food Dehydrator Machine, 8 Stainless Steel Trays, 650W Power, 16 | $99.99 | far below comparable items | $7.83 | median price of the same kind of item |
| Home | 23991112 Newwave Multi Purpose Pizza Maker | $99.98 | far below comparable items | $6.00 | median price of the same kind of item |
| Home | 2150626630 Presto Pizzazz Plus Rotating Pizza Oven, 03432 Black | $99.97 | far below comparable items | $6.00 | median price of the same kind of item |
| Home | 22256102 GOJO® Purell® LTX-7 Touch-Free Hand Sanitizer Dispenser, 700 mL., Blac | $99.39 | far below comparable items | $22.95 | comparable item: Purell® Es6 Hand Sanitizer Dispenser |
| Home | 5026151188 Granitestone PIEZANO 12 Inch Electric Indoor Pizza Oven Heats up to 80 | $98.80 | far below comparable items | $6.00 | median price of the same kind of item |
| Home | 5340366761 Presto Pizzazz Plus Electric Rotating Pizza Oven Green and Yellow, New | $97.96 | far below comparable items | $6.00 | median price of the same kind of item |
| Home | 250445741 Home Craft HCPO12BK Convection Pizza Oven with Glass Door and Stone | $97.77 | far below comparable items | $6.00 | median price of the same kind of item |
| Home | 667765019 Wusthof 8 Inch Serrated Bread Knife | Full Tang, High Carbon Stainless | $96.98 | far below comparable items | $21.43 | comparable item: MasterPan Masterlon Serrated Bread Knife with Cove |
| Home | 648018132 Tri-Ply Clad 5 Qt Covered Stainless Steel Dutch Oven | $96.00 | far below comparable items | $62.60 | comparable item: Tramontina 5-Qt Stainless Steel Tri-Ply Clad Cover |
| Home | 52224813 DeLonghi Distinta Electric Milk Frother, Metal Body | $95.35 | far below comparable items | $7.95 | median price of the same kind of item |
| Home | 23104314 Westbrass D2175-12 Country Modern Farmhouse Style Kitchen Sink Deck Mo | $95.04 | far below comparable items | $56.93 | comparable item: Westbrass D2170P-26 Air Gap Kitchen Sink Soap/Hand |
| Home | 794974383 10 Pack Replacement Range Hood Charcoal Filter fits Whirlpool W1038687 | $95.01 | far below comparable items | $48.59 | comparable item: 5 Pack Replacement Range Hood Charcoal Filter fits |
| Home | 458541728 TableTop Chefs Pizzarette Classic 4 Person Indoor Countertop Mini Pizz | $94.99 | far below comparable items | $6.00 | median price of the same kind of item |
| Home | 25618960 Marcato Atlas 180 Roller Manual Pasta Machine, Made in Italy | $94.95 | far below comparable items | $43.55 | comparable item: Marcato Atlas Pasta Bike Cutter with Interchangeab |
| Home | 592318421 Coastwide Professional J-Series Automatic Hand Soap Dispenser, 1,200 m | $94.59 | far below comparable items | $42.34 | comparable item: Coastwide Professional CWJMS-B-CC 1200 ml J Series |
| Home | 139036946 Gourmia GPM-1300 12" Countertop Crispy Crust Pizza Maker Oven with Rot | $92.84 | far below comparable items | $6.00 | median price of the same kind of item |
| Home | 744024184 RENOWN FMX-20 HAND SOAP DISPENSER, BLACK/CHROME | $92.71 | far below comparable items | $14.64 | comparable item: GOJO PRO 2,000 Hand Soap Dispenser, 2,000 mL, 7.06 |
| Home | 976298450 RENOWN FMX-20 HAND SOAP DISPENSER, WHITE/GRAY, per 3 Each | $92.71 | far below comparable items | $17.09 | comparable item: Genuine Joe Foam Hand Soap Dispenser, Gray/White |
| Home | 187185502 White Marble Pastry Slab 18x18x.75 | $92.00 | far below comparable items | $32.93 | comparable item: White Marble Cheese Board |
| Home | 49004434 Old Dutch Beverage Tub, 23" x 13.5" x 9", Copper | $91.86 | far below comparable items | $29.41 | comparable item: old dutch international solid beverage/smoothie la |
| Home | 148753638 Marcato Atlas 150 Roller Pasta Machine, Made in Italy | $91.56 | far below comparable items | $43.55 | comparable item: Marcato Atlas Pasta Bike Cutter with Interchangeab |
| Home | 2372076518 LG Genuine OEM AGM73269505 Washer Bleach and Fabric Softener Dispenser | $91.30 | far below comparable items | $22.55 | comparable item: LG Genuine OEM 5006ER3014B Washer Fabric Softener  |
| Home | 5286414005 KFFKFF Insulated Iced and Hot Beverage Server/Dispenser 2.5 Gallon Bev | $90.99 | far below comparable items | $84.42 | comparable item: SKYSHALO Insulated Iced and Hot Beverage Server/Di |
| Home | 14188551249 KFFKFF Thermal Beverage Holder, 2.5 Gallon, LDPE Material Suitable for | $90.99 | far below comparable items | $8.80 | median price of the same kind of item |
| Home | 24537635 BoardWalk 285TPK Unwrapped Jumbo Straws, 7 3/4", Plastic, Translucent, | $90.82 | far below comparable items | $75.45 | comparable item: BoardWalk 285BLKCT Unwrapped Jumbo Straws, 7 3/4", |
| Home | 21801169 Delta H2Okinetic Body Spray Trim, Chrome | $90.40 | far below comparable items | $13.98 | comparable item: AZZARO CHROME BODY SPRAY |
| Home | 21934199 San Jamar Countertop Napkin Dispenser 7 5/8 x 11 x 5 1/2 Capacity: 300 | $90.06 | far below comparable items | $7.51 | median price of the same kind of item |
| Home | 213642624 Sencor STX 002 Pasta Maker - Tagliatele Attachment for STM4x | $89.99 | far below comparable items | $4.36 | median price of the same kind of item |
| Home | 448389660 Sencor STX 003 Pasta Maker - Linguine Attachment for STM4x | $89.99 | far below comparable items | $4.36 | median price of the same kind of item |
| Home | 554524133 KitchenAid Full Size 24-Inch Expandable Dish-Drying Rack in Charcoal | $89.99 | far below comparable items | $34.83 | comparable item: KitchenAid Low Profile Metal Stacking Dish Drying  |
| Home | 862988579 Sencor STX 001 Pasta Maker - Lasagne Attachment for STM4x | $89.99 | far below comparable items | $4.36 | median price of the same kind of item |
| Home | 616020786 Mr. Coffee 3-in-1 Frappe Frozen Coffeemaker, Sake | $89.96 | far below comparable items | $5.99 | median price of the same kind of item |
| Home | 37487319 Bodum Pebo Vacuum Coffee Maker, 34 Ounce, Black | $89.95 | far below comparable items | $52.80 | comparable item: Bodum Bistro Programmable Coffee Maker, 51 Ounce,  |
| Home | 14845222838 LammaLoe Electric Pizza Oven Indoor, Crispy Crust 12" Stone Pizza Make | $89.95 | far below comparable items | $6.00 | median price of the same kind of item |
| Home | 15554923771 Cuisinart Hot/Cold Foam Milk Frother, FR-16 | $89.95 | far below comparable items | $7.95 | median price of the same kind of item |
| Home | 1055806349 Hamilton Beach 2 lb Bread Maker Machine with 12 Settings Plus Gluten F | $89.00 | far below comparable items | $86.24 | comparable item: Hamilton Beach 2 lb Bread Maker Machine, 14 Settin |
| Home | 14880148 BoardWalk 2851TCT Jumbo Straws, 7 3/4", Plastic, Translucent, 500/Pack | $88.30 | far below comparable items | $7.77 | median price of the same kind of item |
| Home | 2623229616 LG Genuine OEM ACZ73270501 Washer Bleach Dispenser | $87.80 | far below comparable items | $27.55 | comparable item: LG Genuine OEM 5006ER3022A Washer Bleach Dispenser |
| Home | 106863930 Rowenta, DW3182, Steamcare Steam Iron, 1600 Watts, Charcoal | $87.78 | far below comparable items | $71.46 | comparable item: Rowenta Iron Steam 1500W Auto Cordreel |
| Home | 21774323569 Festisoul 8 and 1.6 Gallon Stainless Steel Step Trash Can Set, Black | $86.10 | far below comparable items | $38.82 | comparable item: Festisoul 3.2 Gallon Stainless Steel Step Trash Ca |
| Home | 993804640 6 Layer Acrylic Cosmetic Nail Polish Bottle Storage Holder Display Wal | $86.04 | far below comparable items | $56.61 | comparable item: 6 Layer Acrylic Cosmetic Nail Polish Bottle Storag |
| Home | 10575905 PM1005WHGEN Pasta Maker | $85.99 | far below comparable items | $26.01 | comparable item: Amav - Pasta Maker |
| Home | 37001714 Ronco Electric Pasta Noodle and Sausage Maker Kitchen Machine, White | $85.99 | far below comparable items | $4.36 | median price of the same kind of item |
| Home | 14278302998 KFFKFF Automated Pasta Creation Device, 9 Customizable Density Options | $85.99 | far below comparable items | $4.36 | median price of the same kind of item |
| Home | 17545814464 KFFKFF Electric Pizza Oven, Indoor Pizza Maker with 5 Preset Modes, 12 | $85.21 | far below comparable items | $6.00 | median price of the same kind of item |
| Home | 21820661015 Festisoul 8 and 1.6 Gallon Stainless Steel Step Trash Can Set, White | $84.78 | far below comparable items | $80.09 | comparable item: Festisoul 13.2 Gallon Step Trash Can, Stainless St |
| Home | 100106758 Tojiro Bread Slicer 270mm F-687 | $84.17 | far below comparable items | $11.38 | comparable item: Rada Cutlery 6" Bread Slicer |
| Home | 700378937 Whirlpool W10187307 Bleach Dispenser | $83.78 | far below comparable items | $19.08 | comparable item: Whirlpool 8566266 Bleach Dispenser |
| Home | 35074945 CuiZen CPIZ - 2800 - Pizza oven | $82.41 | far below comparable items | $48.52 | comparable item: Magic Chef Pizza Oven |
| Home | 153171892 Classicware® Clear Plastic Plates, 6", Pack Of 180 | $82.31 | far below comparable items | $12.00 | comparable item: Clear Plastic Plates, 20-Pack |
| Home | 113486496 Dart DCC DLW626 Open-Top Dome Lid for 16-24 oz Plastic Cups, Clear, 1. | $81.20 | far below comparable items | $7.00 | median price of the same kind of item |
| Home | 25884325 Kingston Brass CC2162 8-3/8 Inch Clawfoot Tub Hanging Soap and Sponge  | $80.64 | far below comparable items | $58.70 | comparable item: Kingston Brass CC2161 8-3/8 Inch Clawfoot Tub Hang |
| Home | 4768220 General Electric Professional Pizza Oven | $80.19 | far below comparable items | $6.00 | median price of the same kind of item |
| Home | 49423662 Bodum Columbia Stainless Steel Double Wall French Press Coffee Maker,  | $80.00 | far below comparable items | $95.37 | comparable item: Bodum Columbia Stainless Steel Double Wall French  |
| Home | 220105912 Brentwood Appliances GA-401S 15-Ounce Cordless Electric Milk Frother,  | $79.99 | far above the same kind of item | $76.21 | comparable item: Brentwood Appliances Ga-401s 15-ounce Cordless Ele |
| Home | 717675457 Cordless Electric Milk Frother, Warmer, and Hot Chocolate Maker, 300ml | $79.99 | far above the same kind of item | $69.99 | comparable item: Brentwood GA-301BK 300ml (10oz) Cordless Electric  |
| Home | 8467180 Chef Pepin Juice Extractor | $79.98 | far below comparable items | $33.06 | comparable item: Zola Acai Original Juice, 12 oz (Pack of 12) |
| Home | 22848307 Tramontina Gourmet Prima 5-Quart Covered Dutch Oven with Tri-Ply Base | $79.95 | far below comparable items | $60.75 | comparable item: Tramontina Gourmet Prima 3-Quart Covered Casserole |
| Home | 700563164 KitchenAid Automatic Milk Frother Attachment, Black Matte, KESMK4 | $79.95 | far above the same kind of item | $57.22 | comparable item: KitchenAid Metal Automatic Milk Frother Attachment |
| Home | 3218 Presto Pizzazz Plus Rotating Pizza Oven, 03430 Black | $79.00 | far below comparable items | $6.00 | median price of the same kind of item |
| Home | 37894237 Renown Touch-Free Foam Hand Soap Dispenser, 1,200 Ml, Dove Gray | $78.58 | far below comparable items | $23.57 | comparable item: Foam Hand Soap Dispenser, 1,200 Ml, White/Gray |
| Home | 575733440 Professional Series Electric 1450 Watts Indoor Pizza Oven Stainless St | $78.00 | far below comparable items | $48.03 | comparable item: Oster Stainless Steel Pizza Oven |
| Home | 5296274391 Dextrus 12" Outdoor Grill Top Pizza Oven with Built in Thermometer, Pi | $78.00 | far below comparable items | $6.00 | median price of the same kind of item |
| Home | 29295093 Hamilton Beach Enclosed Pizza Maker, Pizza Oven with Viewing Window, M | $77.99 | far below comparable items | $6.00 | median price of the same kind of item |
| Home | 25884326 Kingston Brass CC2168 8-3/8 Inch Clawfoot Tub Hanging Soap and Sponge  | $77.97 | far below comparable items | $58.70 | comparable item: Kingston Brass CC2161 8-3/8 Inch Clawfoot Tub Hang |
| Home | 11780606824 Dart® Open-Top Dome Lid, Fits 9 Oz To 22 Oz Plastic Cups, Clear, 1.9"  | $77.63 | far below comparable items | $3.75 | median per-unit price of comparable items |
| Home | 29303671 Kingston Brass CC2165 8-3/8 Inch Clawfoot Tub Hanging Soap and Sponge  | $77.19 | far below comparable items | $58.70 | comparable item: Kingston Brass CC2161 8-3/8 Inch Clawfoot Tub Hang |
| Home | 21093504 Nine Stars Automatic Motion Sensor Trash Can Combo, 13.2 & 3.2 Gallon, | $76.70 | far below comparable items | $58.84 | comparable item: Nine Stars 13.2 Gallon Automatic Motion Sensor Tra |
| Home | 14875619585 LammaLoe Electric Pizza Oven Indoor, Crispy Crust 12" Stone Pizza Make | $76.22 | far below comparable items | $6.00 | median price of the same kind of item |
| Home | 963319914 La Gourmet Pizza Maker | $76.07 | far below comparable items | $49.99 | comparable item: Westinghouse Pizza Maker |
| Home | 21799608787 Festisoul 8 and 1.6 Gallon Stainless Steel Step Trash Can Set, Silver | $75.02 | far below comparable items | $27.24 | comparable item: Festisoul 1.3 Gallon Stainless Steel Step Trash Ca |
| Home | 37299947 Ziploc 16 Qt./4 Gal. WeatherShield Storage Box, 6 Pack, Clear | $74.99 | far below comparable items | $6.81 | median price of the same kind of item |
| Home | 22856244 Tramontina Gourmet Ceramica_01 Deluxe 5-Quart Covered Dutch Oven | $74.95 | far below comparable items | $69.95 | comparable item: Tramontina Gourmet Ceramica_01 Deluxe 6-Quart Cove |
| Home | 23104397 Westbrass D2175-26 Country Modern Farmhouse Style Kitchen Sink Deck Mo | $74.13 | far below comparable items | $56.93 | comparable item: Westbrass D2170P-26 Air Gap Kitchen Sink Soap/Hand |
| Home | 32571090 Dial Professional Duo Basics Hand Wash Dispenser Kit, 7 1/4x3 7/8x11 3 | $73.42 | far below comparable items | $26.80 | median per-unit price of comparable items |
| Home | 23103431 Westbrass D2178-26 Contemporary Kitchen Sink Deck Mounted Liquid Soap/ | $71.99 | far below comparable items | $56.93 | comparable item: Westbrass D2170P-26 Air Gap Kitchen Sink Soap/Hand |
| Home | 46645589 Oster 2-Pound Expressbake Bread Machine with 13-Hour Delay Timer | $71.80 | far below comparable items | $30.00 | median price of its category |
| Home | 134821467 Coastwide Professional CWJAS-B-CC J-series Automatic Hand Soap Dispens | $71.36 | far below comparable items | $42.34 | comparable item: Coastwide Professional CWJMS-B-CC 1200 ml J Series |
| Home | 880900427 OVENTE 1.7L Glass Electric Kettle with Tea Infuser, Silver KG733S | 15 | $71.10 | far below comparable items | $64.99 | comparable item: OVENTE 1.7L Electric Kettle & 27oz Glass Teapot Se |
| Home | 138130976 Georgia-Pacific Professional, Pacific Blue Ultra? Automated Touchless  | $71.00 | far below comparable items | $5.98 | median price of the same kind of item |
| Home | 22856245 Tramontina Gourmet Domus 5-Quart Covered Dutch Oven | $70.99 | far below comparable items | $69.97 | comparable item: Tramontina Gourmet 6.5-Quart Cast Iron Covered Dut |
| Home | 924564628 Wusthof 8 Inch Serrated Bread Knife | Full Tang, High Carbon Stainless | $70.00 | far below comparable items | $21.43 | comparable item: MasterPan Masterlon Serrated Bread Knife with Cove |
| Home | 25464611 Atlas 150 Color Home-made Pasta Machine | $69.99 | far below comparable items | $43.55 | comparable item: Marcato Atlas Pasta Bike Cutter with Interchangeab |
| Home | 29384682 Presto Stainless Steel Pizza Oven 03436 | $69.99 | far below comparable items | $48.03 | comparable item: Oster Stainless Steel Pizza Oven |
| Home | 40159361 Euro Cuisine Yogurt Maker - Makes 2 quarts Yogurt or Greek Yogurt, Gre | $69.99 | far below comparable items | $8.82 | median per-unit price of comparable items |
| Home | 16009971781 ONSON Pizza Maker with Ceramic Stone, Heats up to 800°F, 12 Inch Count | $69.99 | far below comparable items | $52.49 | comparable item: ONSON 12-Inch Pizza Maker with Ceramic Stone, Heat |
| Home | 18463663589 KFFKFF 12-Inch Electric Countertop Pizza Oven, 1200W, Cordierite Stone | $69.99 | far below comparable items | $47.90 | comparable item: KFFKFF Electric Pizza Oven, Model MB-PA15 |
| Home | 18477206237 KFFKFF Electric Pizza Oven with Cordierite Stone, Stainless Steel, 15× | $69.99 | far below comparable items | $47.90 | comparable item: KFFKFF Electric Pizza Oven, Model MB-PA15 |
| Home | 309805513 iTouchless Automatic Hand Soap Dispenser 325mL White (SFD002W) | $69.95 | far below comparable items | $44.19 | comparable item: iTouchless Ultraclean Automatic Hand Soap Dispense |
| Home | 489119328 Tramontina Gourmet 5 Quart Hard Anodized Aluminum Nonstick Dutch Oven  | $69.95 | far below comparable items | $37.90 | comparable item: Tramontina 5-Quart Gourmet Hard Anodized Nonstick  |
| Home | 169102974 Marcato Atlas Collapsible Pasta Drying Rack, Made In Italy, Red | $69.07 | far below comparable items | $43.55 | comparable item: Marcato Atlas Pasta Bike Cutter with Interchangeab |
| Home | 135438698 OVENTE Electric Coffee Grinder with One Touch Push-Button, Maroon CG22 | $68.99 | far below comparable items | $24.42 | comparable item: OVENTE Electric Coffee Grinder with 2 Removable Bo |
| Home | 15435975 KitchenAid Pasta Drying Rack (KPDR) | $68.88 | far below comparable items | $16.99 | comparable item: Norpro Pasta Drying Rack |
| Home | 32594193 Dial Complete Foam Hand Soap Starter Kit | $68.68 | far below comparable items | $4.77 | comparable item: (Pack of 4) Dial Complete Liquid Hand Soap Gold 11 |
| Home | 18250215245 KFFKFF 12-inch Electric Countertop Pizza Oven, 1200 W, Cordierite Ston | $67.74 | far above the same kind of item | $47.90 | comparable item: KFFKFF Electric Pizza Oven, Model MB-PA15 |
| Home | 34339974 Harold Import Pro Series Bread Knife 8" (Bx) | $67.72 | far below comparable items | $6.37 | median price of the same kind of item |
| Home | 990099311 Countertop Pizza Oven | $66.12 | far above the same kind of item | $48.52 | comparable item: Magic Chef Pizza Oven |
| Home | 23000708 Tramontina 5-Qt Stainless Steel Tri-Ply Clad Covered Dutch Oven | $65.97 | far below comparable items | $62.60 | comparable item: Tramontina 5-Qt Stainless Steel Tri-Ply Clad Cover |
| Home | 289772790 Coastwide Professional J Series Manual Hand Soap Dispenser, 1,200 mL B | $65.61 | far below comparable items | $42.34 | comparable item: Coastwide Professional CWJMS-B-CC 1200 ml J Series |
| Home | 3064346510 KYOKU Bread Knife, Shogun Series 8" Japanese VG10 Damascus Steel Blade | $64.99 | far below comparable items | $37.99 | comparable item: KYOKU Bread Knife, Shogun Gin Series 8" Serrated B |
| Home | 36779667 Tramontina Gourmet Ceramica_01 Deluxe 5-Quart Covered Dutch Oven | $64.95 | far below comparable items | $69.95 | comparable item: Tramontina Gourmet Ceramica_01 Deluxe 6-Quart Cove |
| Home | 55047941 French Press 8 Cup Coffee Maker - Coffee Blade Grinder - 34 oz. Water  | $63.32 | far below comparable items | $49.20 | comparable item: BODUM 1 Cup Matte Coffee French Press |
| Home | 40159362 Euro Cuisine Yogurt and Greek Yogurt Maker with 2 qt Glass Jar | $62.99 | far below comparable items | $39.05 | comparable item: Greek Yogurt Maker |
| Home | 19466724407 Ultimate Probiotic Yogurt Maker with 8 6 oz Glass Jars, Adjustable Tem | $62.09 | far below comparable items | $2.19 | median per-unit price of comparable items |
| Home | 45596933 Contigo Autoseal Cortland Water Bottle, 24 oz., Radiant Orchid | $61.67 | far below comparable items | $19.93 | comparable item: Contigo AUTOSEAL Cortland, 24oz, Sangria Water Bot |
| Home | 42859814 RENOWN® TOUCH-FREE FOAM HAND SOAP DISPENSER, 1,200 ML, BLACK | $61.33 | far below comparable items | $45.00 | comparable item: ES6 Touch-free Hand Soap Dispenser |
| Home | 38450427 cuisinart pasta maker attachment | $60.12 | far below comparable items | $26.01 | comparable item: Amav - Pasta Maker |
| Home | 15207744 Euro Cuisine YM260 Yogurt Maker | $60.00 | far below comparable items | $8.82 | median per-unit price of comparable items |
| Home | 38570913 Euro Cuisine YMX650 Digital Yogurt Maker with 7 Glass Jars and 15 hour | $59.99 | far below comparable items | $2.50 | median price of the same kind of item |
| Home | 14258211250 KFFKFF Pasta Creation Device, 9 Customizable Density Levels, Metallic  | $58.99 | far below comparable items | $35.99 | comparable item: KFFKFF Pasta Creation Device, 9 Customizable Densi |
| Home | 22103165 Tube Pasta Machine | $56.06 | far below comparable items | $34.99 | comparable item: Hamilton Beach Traditional Pasta Machine, 86655 |
| Home | 800900022 belle+bella Automatic Yogurt Maker with Bonus Yogurt Starter | $55.84 | far below comparable items | $20.00 | comparable item: Belle + Bella - YoMagic Automatic Yogurt Maker |
| Home | 274261828 Cuisinart 5-Piece Pasta Maker, Stainless Steel | $55.10 | far below comparable items | $19.65 | comparable item: Tabakh Sev Sancha Sev Manual Pasta Maker, Stainles |
| Home | 55047934 Bodum Eileen French Press 8 Cup Copper Coffee Maker | $55.00 | far above the same item's other variants | $38.50 | comparable item: Bodum French Press Kenya 8 Cup Coffee Maker, 1.0 C |
| Home | 784401424 BODUM Chambord French Press Coffee Maker with Borosilicate Glass Caraf | $55.00 | far above the same item's other variants | $19.99 | comparable item: BODUM Java French Press Coffee Maker with Borosili |
| Home | 973682090 Bodum Chambord Locking Lid Borosilicate Glass French Press Coffee Make | $55.00 | far above the same item's other variants | $51.70 | comparable item: Bodum Chambord Locking Lid French Press Coffee Mak |
| Home | 21930450 T-Fal YG2328US Balanced Living - Yogurt maker | $54.12 | far below comparable items | $2.50 | median price of the same kind of item |
| Home | 745672712 Dash Greek Yogurt Maker, White and BlueTrim | $54.00 | far below comparable items | $34.00 | comparable item: Dash Greek Yogurt Maker, White and BlueTrim |
| Home | 47843559 Preserve Flavored Toothpicks Birch Wood Toothpicks 24 Count, Cinnamint | $53.76 | far below comparable items | $4.41 | median price of the same kind of item |
| Home | 513117491 Proctor Silex Yogurt Maker|Model #86300 | $52.90 | far below comparable items | $2.50 | median price of the same kind of item |
| Home | 37017676 Greek Yogurt Maker | $52.00 | far below comparable items | $39.05 | comparable item: Greek Yogurt Maker |
| Home | 37017715 Dash DGY001WBU-C Greek Yogurt Maker, White With Blue Trim | $52.00 | far below comparable items | $34.00 | comparable item: Dash Greek Yogurt Maker, White and Pink Trim |
| Home | 42864015 Renown Touch-Free Foam Hand Soap Dispenser, 1,200 Ml, Nickel | $50.70 | far below comparable items | $45.00 | comparable item: ES6 Touch-free Hand Soap Dispenser |
| Home | 537405609 Bodum Eileen French Press Coffee Maker with Borosilicate Carafe, 34 Ou | $50.00 | far above the same item's other variants | $40.00 | comparable item: BODUM Eileen French Press Coffee Maker with Borosi |
| Home | 10247555 iTouchless Stainless Steel Automatic Sensor Hand Soap Dispenser ESD002 | $49.99 | far below comparable items | $44.19 | comparable item: iTouchless Ultraclean Automatic Hand Soap Dispense |
| Home | 548617443 Brentwood 40oz Electric Citrus Juicer in Black | $49.98 | far below comparable items | $22.35 | comparable item: Brentwood Appliances 40-ounce Electric Citrus Juic |
| Home | 565367689 Brentwood® Appliances J-17bk 40-ounce Electric Citrus Juicer (black) | $49.98 | far below comparable items | $22.35 | comparable item: Brentwood Appliances 40-ounce Electric Citrus Juic |
| Home | 37877926 Tribest Yolife YL-210-A Yogurt Maker, Black | $49.95 | far below comparable items | $2.50 | median price of the same kind of item |
| Home | 380402500 Tramontina Gourmet 3 Qt. Hard Anodized Aluminum Nonstick Covered Sauce | $49.95 | far below comparable items | $39.97 | comparable item: Tramontina 3-Quart Gourmet Hard Anodized Nonstick  |
| Home | 17003819698 Pasta Roller Kit Made in Italy | $49.95 | far below comparable items | $4.36 | median price of the same kind of item |
| Home | 111690691 Sterilite Large Storage Bin, 18 Gallon Plastic Storage Container with  | $49.92 | far below comparable items | $6.98 | comparable item: Sterilite Large Storage Bin, 18 Gallon Plastic Sto |
| Home | 704916246 OVENTE Electric Motor Attachment for Pasta Maker Machine, 70 Watts wit | $48.87 | far below comparable items | $4.36 | median price of the same kind of item |
| Home | 15207743 Euro Cuisine YM100 Authomatic Yogurt Maker with 7 Glass Jars & 15 hour | $48.00 | far below comparable items | $2.50 | median price of the same kind of item |
| Home | 116995370 OVENTE Pasta Maker Machine Stainless Steel, 7 Setting, Silver PA615S | | $47.98 | far below comparable items | $29.05 | comparable item: OVENTE Pasta Maker Stainless Steel, 7 Adjustable S |
| Home | 751686559 32 count Ice Pop Sidekick | $47.36 | far below comparable items | $3.48 | comparable item: 4 PC SIPPER ICE POP MOLD |
| Home | 50935158 NutriChef PKYM80 - Electronic Yogurt Maker | $46.68 | far below comparable items | $2.50 | median price of the same kind of item |
| Home | 35609012 Oster Mykonos Greek Digital Homemade Yogurt Maker, 2-Quart | $46.20 | far below comparable items | $8.82 | median per-unit price of comparable items |
| Home | 5893631 Total Chef Yogurt Maker, 1L (1.1 qt) with 7 Glass Jars and Lids, White | $45.99 | far below comparable items | $4.66 | median per-unit price of comparable items |
| Home | 252523104 Ello Cooper Vacuum Insulated Stainless Steel Water Bottle with Anti-Mi | $45.98 | far below comparable items | $21.88 | median price of the same kind of item |
| Home | 111065227 Gourmia GYM1720 Yogurt Maker | $45.48 | far below comparable items | $24.11 | comparable item: Gourmia GYM1610 Yogurt Maker |
| Home | 311686712 Noodle Spaghetti/pasta maker roller machine | $44.46 | far below comparable items | $19.46 | comparable item: 2017 New Pasta Roller Machine Fettuccine and Spagh |
| Home | 50935160 NutriChef Electronic Yogurt Maker | $43.95 | far below comparable items | $2.50 | median price of the same kind of item |
| Home | 797182608 AICOK Yogurt Maker, Automatic LED Yoghurt Maker Machine with 8 Glass J | $40.43 | far below comparable items | $2.50 | median price of the same kind of item |
| Home | 17772049 Baby Chef Artisan Yogurt Maker | $39.00 | far below comparable items | $2.50 | median price of the same kind of item |
| Home | 37016435 7 Jar Yogurt Maker | $39.00 | far below comparable items | $2.50 | median price of the same kind of item |
| Home | 968728068 Gourmia GYM1710 Yogurt Maker | $38.98 | far below comparable items | $24.11 | comparable item: Gourmia GYM1610 Yogurt Maker |
| Home | 50935159 NutriChef PKYM18 - Electric Yogurt Maker | $36.80 | far below comparable items | $2.50 | median price of the same kind of item |
| Home | 15207742 Euro Cuisine YM80 Electric Yogurt maker with 7 glass jars | $36.00 | far below comparable items | $2.50 | median price of the same kind of item |
| Home | 14321189 Aroma Housewares AYM-606 8-Cup Digital Yogurt Maker | $35.00 | far below comparable items | $2.50 | median price of the same kind of item |
| Home | 147304595 Kiona 20 ounce Insulated Water Bottle, Indigo & Charcoal, 2-piece set | $34.24 | far below comparable items | $29.17 | comparable item: Kiona 20 ounce Insulated Water Bottle, Tropic & In |
| Home | 300014524 Kiona 20 ounce Insulated Water Bottle, Lilac & Tropic, 2-piece set | $34.24 | far below comparable items | $29.17 | comparable item: Kiona 20 ounce Insulated Water Bottle, Tropic & In |
| Home | 363937001 Kiona 20 ounce Insulated Water Bottle, Charcoal & Lilac, 2-piece set | $34.24 | far below comparable items | $32.79 | comparable item: Genesis 18 ounce Water bottles, Lilac & Charcoal,  |
| Home | 12188094 Deni Yogurt Maker - Yogurt maker | $33.88 | far below comparable items | $2.50 | median price of the same kind of item |
| Home | 54732672 Epica Homemade Organic "Set and Go" Electric Yogurt Maker with Seven,  | $30.00 | far above the same kind of item | $2.19 | median per-unit price of comparable items |
| Home | 193996282 Gourmia GYM1620 Yogurt Maker | $29.99 | far above the same kind of item | $24.11 | comparable item: Gourmia GYM1610 Yogurt Maker |
| Home | 17909122830 Magnavox Digital Yogurt Maker Machine, 8 Glass Jars, Stainless steel | $29.99 | far above the same kind of item | $2.50 | median price of the same kind of item |
| Home | 1492181118 Ozeri ZK26 Kitchen Scale in Stainless Steel, with 0.1 g (0.01 oz) Weig | $25.95 | far below comparable items | $16.99 | comparable item: Ozeri ZK24 Garden and Kitchen Scale, with 0.5 g (0 |
| Home | 748334041 Mainstays 26-Ounce Plastic Tumbler with Straw, Multi Color | $21.75 | far below comparable items | $18.05 | comparable item: Mainstays 26 oz Multi Color Plastic Tumbler with S |
| Home | 146503361 Sterilite 18-Gallon Medium Plastic Storage Tote, Spearmint | $21.09 | far below comparable items | $27.17 | comparable item: Sterilite 30 Gallon Plastic Storage Tote, Green |
| Home | 19606207920 FIFA World Cup 2026 16oz White Brushstroke Stripe Mug | $20.35 | far below comparable items | $16.71 | comparable item: FIFA World Cup 2026 15oz Black Stripe Mug |
| Home | 16412823264 Thyme & Table 22 fl oz Stainless Steel Coffee Tumbler with Frother, Bl | $19.97 | far below comparable items | $10.98 | comparable item: Thyme & Table 22 fl oz Stainless Steel Coffee Tumb |
| Home | 16418401628 Thyme & Table 22 fl oz Stainless Steel Coffee Tumbler with Frother, Re | $19.97 | far below comparable items | $10.98 | comparable item: Thyme & Table 22 fl oz Stainless Steel Coffee Tumb |
| Home | 16426809610 Thyme & Table 22 fl oz Stainless Steel Coffee Tumbler with Frother, Bl | $19.97 | far below comparable items | $10.98 | comparable item: Thyme & Table 22 fl oz Stainless Steel Coffee Tumb |
| Home | 16446553854 Thyme & Table 22 fl oz Stainless Steel Coffee Tumbler with Frother, Cr | $19.97 | far below comparable items | $10.98 | comparable item: Thyme & Table 22 fl oz Stainless Steel Coffee Tumb |
| Home | 16446553855 Thyme & Table 22 fl oz Stainless Steel Coffee Tumbler with Frother, Bl | $19.97 | far below comparable items | $10.98 | comparable item: Thyme & Table 22 fl oz Stainless Steel Coffee Tumb |
| Home | 16446603584 Thyme & Table 22 fl oz Stainless Steel Coffee Tumbler with Frother, Bl | $19.97 | far below comparable items | $10.98 | comparable item: Thyme & Table 22 fl oz Stainless Steel Coffee Tumb |
| Home | 16456952747 Thyme & Table 22 fl oz Stainless Steel Coffee Tumbler with Frother, Bl | $19.97 | far below comparable items | $10.98 | comparable item: Thyme & Table 22 fl oz Stainless Steel Coffee Tumb |
| Home | 16480262247 Thyme & Table 22 fl oz Stainless Steel Coffee Tumbler with Frother, Re | $19.97 | far below comparable items | $10.98 | comparable item: Thyme & Table 22 fl oz Stainless Steel Coffee Tumb |
| Home | 918156620 Sterilite 17318V08 Lidded Stackable 18 Gal Storage Tote Container, Pur | $17.80 | far below comparable items | $8.64 | comparable item: Sterilite, 30 Gal./114 L Tote Box, Moda Purple |
| Home | 50791477 Zak Designs Fluted Stainless Steel Double Tumbler | $17.68 | far below comparable items | $20.77 | comparable item: Zak! Fluted 16 oz. Stainless Steel Travel Tumbler |
| Home | 5524104717 Zak Designs 16oz Barbie Sage Water Bottle For School or Travel, Durabl | $15.13 | far below comparable items | $6.41 | comparable item: Zak Designs 25oz Barbie Kids Straw Water Bottle, D |
| Home | 15564211873 Mainstays 26-Ounce Plastic Swirl Tumbler, Blue | $12.26 | far below comparable items | $5.06 | comparable item: Mainstays 30 Ounce Plastic Tumbler with Handle, Bl |
| Home | 5624762517 Mainstays - Green Round Plastic Tumbler, Ribbed, 18-Ounce | $10.52 | far below comparable items | $17.97 | median price of the same kind of item |
| Home | 1478814077 MS 26OZ TXT TUMBLER WHITE | $9.80 | far below comparable items | $6.27 | comparable item: MS TUMBLER ARCH WHITE |
| Home | 899336061 Mainstays 26-Ounce Acrylic Color Changing Textured Tumbler with Straw, | $9.43 | far below comparable items | $23.61 | comparable item: Mainstays 4-Pack 26-Ounce Color Changing Textured  |
| Home | 167523965 Mainstays 26-Ounce Acrylic Matte Textured Tumbler with Straw, Teal | $9.27 | far below comparable items | $19.98 | comparable item: Mainstays 4-Pack 26-Ounce Textured Tumbler with St |
| Home | 255253111 Mainstays 26-Ounce Acrylic Matte Textured Tumbler with Straw, Blue | $9.27 | far below comparable items | $19.98 | comparable item: Mainstays 4-Pack 26-Ounce Textured Tumbler with St |
| Home | 1045829828 Mainstays 26 oz Double Wall Plastic Ombre Painting Textured Tumbler, O | $9.10 | far below comparable items | $17.63 | comparable item: Mainstays MS 2PK 26oz Double Wall AS Plastic Textu |
| Home | 1289186167 Mainstays 26 oz Double Wall Plastic Ombre Painting Textured Tumbler, P | $9.10 | far below comparable items | $6.94 | comparable item: Holiday Time 26 oz Double Wall Iridescent Textured |
| Home | 1453598231 Mainstays 26 oz Double Wall Plastic Ombre Painting Textured Tumbler, B | $9.10 | far below comparable items | $17.63 | comparable item: Mainstays MS 2PK 26oz Double Wall AS Plastic Textu |
| Home | 995405554 Mainstays MS 26oz Double Wall AS Plastic Textured Tumbler Arctic White | $8.77 | far below comparable items | $14.57 | comparable item: Mainstays MS 2PK 26oz Double Wall AS Plastic Textu |
| Home | 1046183486 Mainstays 26 oz Double Wall Plastic Tinted Tumbler with Straw, Orange | $8.33 | far below comparable items | $26.00 | comparable item: Mainstays 26 oz Rose Gold Luster Double-Wall Plast |
| Home | 1595131042 Mainstays 26 oz Double Wall Plastic Tinted Tumbler with Straw, Green | $8.33 | far below comparable items | $26.00 | comparable item: Mainstays 26 oz Rose Gold Luster Double-Wall Plast |
| Home | 1679833727 Mainstays 26 oz Double Wall Plastic Tinted Tumbler with Straw, Blue | $8.33 | far below comparable items | $26.00 | comparable item: Mainstays 26 oz Rose Gold Luster Double-Wall Plast |
| Home | 5658905019 Mainstays - Blue Round Plastic Tumbler, 18-Ounce | $8.28 | far below comparable items | $17.97 | median price of the same kind of item |
| Home | 6851517799 Mainstays 26 oz Plastic Double Wall Textured Tumbler, White Iridescent | $8.17 | far below comparable items | $14.57 | comparable item: Mainstays MS 2PK 26oz Double Wall AS Plastic Textu |
| Home | 50912571 Mainstays 18 Ounce Teal Double Wall Can Tumbler | $7.64 | far below comparable items | $8.03 | comparable item: Mainstays 24 Ounce Teal Double Wall Soda Tumbler |
| Home | 328001815 Mainstays 26 oz Double-Wall AS Plastic Textured Tumbler, Rich Black | $7.50 | far below comparable items | $14.17 | comparable item: Mainstays MS 2PK 26oz Double Wall AS Plastic Textu |
| Home | 3411396655 Mainstays MS 26oz Double Wall Plastic Textured Tumbler Rich Black | $7.43 | far below comparable items | $14.17 | comparable item: Mainstays MS 2PK 26oz Double Wall AS Plastic Textu |
| Home | 106106423 Mainstays 26-Ounce Acrylic Iridescent Textured Tumbler with Straw, Tea | $6.94 | far below comparable items | $19.98 | comparable item: Mainstays 4-Pack 26-Ounce Acrylic Textured Tumbler |
| Home | 107773586 Mainstays 26-Ounce Acrylic Iridescent Textured Tumbler with Straw, Gre | $6.94 | far below comparable items | $19.98 | comparable item: Mainstays 4-Pack 26-Ounce Acrylic Texture Tumbler  |
| Home | 380048853 Mainstays 26-Ounce Acrylic Matte Textured Tumbler with Straw, Green | $6.94 | far below comparable items | $19.98 | comparable item: Mainstays 4-Pack 26-Ounce Textured Tumbler with St |
| Home | 406733117 Mainstays 26-Ounce Acrylic Iridescent Textured Tumbler with Straw, Blu | $6.94 | far below comparable items | $19.98 | comparable item: Mainstays 4-Pack 26-Ounce Acrylic Textured Tumbler |
| Home | 442068453 Mainstays 26-Ounce Acrylic Color Changing Textured Tumbler with Straw, | $6.94 | far below comparable items | $19.98 | comparable item: Mainstays 4-Pack 26-Ounce Color Changing Textured  |
| Home | 511090838 Mainstays 26-Ounce Acrylic Iridescent Textured Tumbler with Straw, Pin | $6.94 | far below comparable items | $20.79 | comparable item: Mainstays 4-Pack 26-Ounce Acrylic Textured Tumbler |
| Home | 534468601 Mainstays 26-Ounce Acrylic Matte Textured Tumbler with Straw, Pink | $6.94 | far below comparable items | $20.55 | comparable item: Mainstays 4-Pack 26-Ounce Textured Tumbler with St |
| Home | 607163331 Mainstays 26-Ounce Acrylic Color Changing Textured Tumbler with Straw, | $6.94 | far below comparable items | $26.26 | comparable item: Mainstays 4-Pack 26-Ounce Color Changing Textured  |
| Home | 692030655 Mainstays 26-Ounce Acrylic Color Changing Textured Tumbler with Straw, | $6.94 | far below comparable items | $31.14 | comparable item: Mainstays 4-Pack 26-Ounce Color Changing Textured  |
| Home | 960445788 Mainstays 26-Ounce Acrylic Iridescent Textured Tumbler with Straw, Cor | $6.94 | far below comparable items | $19.98 | comparable item: Mainstays 4-Pack 26-Ounce Acrylic Textured Tumbler |
| Home | 1534044466 Mainstays 26 oz Double Wall Plastic Ombre Painting Textured Tumbler, G | $6.94 | far below comparable items | $7.40 | comparable item: Mainstays 30oz Textured Tumbler with Straw and Han |
| Home | 1749067716 Mainstays 26 oz Double Wall Plastic Tinted Tumbler with Straw, Pink | $6.94 | far below comparable items | $26.00 | comparable item: Mainstays 26 oz Rose Gold Luster Double-Wall Plast |
| Home | 5839027167 Mainstays 26 oz Double-Wall Textured Tumbler, Pink Iridescent | $6.85 | far below comparable items | $6.94 | comparable item: Holiday Time 26 oz Double Wall Iridescent Textured |
| Home | 2446777196 Mainstays 26 ounce Arch Textured Double Wall Tumbler, Purple | $6.63 | far below comparable items | $11.62 | comparable item: Copco Double Wall Tumbler 16-Ounce, Purple |
| Home | 13328368775 Mainstays 26 oz Sun Ray Textured Plastic Tumbler, Purple | $6.52 | far below comparable items | $17.97 | median price of the same kind of item |
| Home | 3724283846 Mainstays 26 ounce Animal Print Textured Double Wall Tumbler, White | $6.47 | far below comparable items | $8.37 | comparable item: Mainstays 24-Ounce Double-Wall Chiller Tumbler, Ik |
| Home | 3787741980 Mainstays 26 ounce Animal Print Textured Double Wall Tumbler, Black | $6.47 | far below comparable items | $8.37 | comparable item: Mainstays 24-Ounce Double-Wall Chiller Tumbler, Ik |
| Home | 5355414739 Mainstays 26-Ounce Plastic Swirl Tumbler, Black | $6.44 | far below comparable items | $17.97 | median price of the same kind of item |
| Home | 13342970145 Mainstays 26 oz Sun Ray Textured Tumbler, Green | $6.42 | far below comparable items | $6.72 | comparable item: MAINSTAYS 30OZ TUMBLER GREEN |
| Home | 5352216363 Mainstays 26-Ounce Plastic Swirl Tumbler, Blue | $6.19 | far below comparable items | $5.06 | comparable item: Mainstays 30 Ounce Plastic Tumbler with Handle, Bl |
| Home | 5352609151 Mainstays 26-Ounce Plastic Swirl Tumbler, Purple | $6.19 | far below comparable items | $5.06 | comparable item: Mainstays 30 Ounce Plastic Tumbler with Handle, Pu |
| Home | 13313519490 Mainstays 26-Ounce Sun Ray Plastic Textured Tumbler, Blue | $6.16 | far below comparable items | $5.06 | comparable item: Mainstays 30 Ounce Plastic Tumbler with Handle, Bl |
| Home | 13318100873 Mainstays 26 oz Sun Ray Textured Plastic Tumbler, Pink | $6.12 | far below comparable items | $6.50 | comparable item: Mainstays 30-Ounce Plastic Prism Textured Tumbler  |
| Home | 5345153705 Mainstays 26-Ounce Plastic Swirl Tumbler, Pink | $6.04 | far below comparable items | $17.97 | median price of the same kind of item |
| Home | 200873544 Mainstays 26-Ounce Acrylic Color Changing Textured Tumbler with Straw, | $5.98 | far below comparable items | $21.63 | comparable item: Mainstays 4-Pack 26-Ounce Color Changing Textured  |
| Home | 5479562454 Mainstays 26-Ounce Capacity Plastic Double Wall Insulated Iridescent T | $5.96 | far below comparable items | $7.40 | comparable item: Mainstays 30oz Textured Tumbler with Straw and Han |
| Home | 848386440 Mainstays 26-Ounce Plastic Tumbler, Gray | $5.89 | far below comparable items | $17.97 | median price of the same kind of item |
| Home | 793763861 Mainstays - Blue Square Plastic Tumbler, 18-Ounce | $5.75 | far below comparable items | $17.97 | median price of the same kind of item |
| Home | 14988760530 Mainstays 18oz Coffee Tumbler, Blush Pink | $5.72 | far below comparable items | $17.97 | median price of the same kind of item |
| Home | 5188161474 Mainstays 26oz Diamond Scale Textured Plastic Tumbler with Straw, Ombr | $5.53 | far below comparable items | $7.40 | comparable item: Mainstays 30oz Textured Tumbler with Straw and Han |
| Home | 5188211334 Mainstays 26oz Diamond Scale Textured Plastic Tumbler with Straw, Ombr | $5.53 | far below comparable items | $7.40 | comparable item: Mainstays 30oz Textured Tumbler with Straw and Han |
| Home | 5193166886 Mainstays 26oz Diamond Scale Textured Plastic Tumbler with Straw, Ombr | $5.53 | far below comparable items | $7.40 | comparable item: Mainstays 30oz Textured Tumbler with Straw and Han |
| Home | 1420539880 Mainstays - Orange Square Plastic Tumbler, 18-Ounce | $5.40 | far below comparable items | $17.97 | median price of the same kind of item |
| Home | 897889062 Mainstays Back to College 26 oz Double Wall AS Plastic Textured Tumble | $5.29 | far below comparable items | $14.17 | comparable item: Mainstays MS 2PK 26oz Double Wall AS Plastic Textu |
| Home | 5376909845 Mainstays 26-Ounce Eco-Friendly Recycled Plastic Beverage Tumbler, Bei | $5.16 | far below comparable items | $9.20 | comparable item: Mainstays 24-Ounce Eco-Friendly Plastic Textured T |
| Home | 14961560593 Mainstays 18oz Plastic To Go Coffee Tumbler, Black Perfect for Your On | $5.16 | far below comparable items | $4.98 | comparable item: Mainstays 18oz Sage Green To-Go Coffee Cup Perfect |
| Home | 20901613442 Mainstays 18OZ Plastic Tumbler, Straw, Dog | $4.97 | far below comparable items | $6.81 | comparable item: Icee Plastic Tumbler with Straw, 22 oz |
| Home | 16349553380 Mainstays 26 oz Round Christmas Holly Tumbler, Green | $4.77 | far below comparable items | $17.97 | median price of the same kind of item |
| Home | 16359461092 Mainstays 26 oz Blue Gingerbread Plastic Holiday Tumbler | $4.76 | far below comparable items | $17.97 | median price of the same kind of item |
| Home | 3137787285 Mainstays - Cream Square Plastic Tumbler, 18-Ounce | $4.33 | far below comparable items | $17.97 | median price of the same kind of item |
| Home | 14918266118 Mainstays 18oz Plastic To Go Coffee Tumbler, Blue Perfect for Your On- | $4.20 | far below comparable items | $4.98 | comparable item: Mainstays 18oz Sage Green To-Go Coffee Cup Perfect |
| Home | 14924819583 Mainstays 18oz Plastic To Go Coffee Tumbler, Green Perfect for Your On | $4.20 | far below comparable items | $4.98 | comparable item: Mainstays 18oz Sage Green To-Go Coffee Cup Perfect |
| Home | 14972168143 Mainstays 18oz Plastic To Go Coffee Tumbler, Red Perfect for Your On-T | $4.20 | far below comparable items | $4.98 | comparable item: Mainstays 18oz Sage Green To-Go Coffee Cup Perfect |
| Home | 414921276 Mainstays 26-Ounce Recycled Plastic Beverage Tumbler, Vanilla Dream, 1 | $3.70 | far below comparable items | $2.61 | comparable item: Mainstays Vanilla Dream 38-Ounce Eco-Friendly Recy |
| Home | 5478419582 Mainstays Blush Pink Cereal Bowl, 38 oz | $3.70 | far below comparable items | $11.58 | median price of the same kind of item |
| Home | 14828757433 Mainstays - Purple Round Plastic Cereal Bowl, Wavy Checkered Etched, 3 | $3.61 | far below comparable items | $3.61 | comparable item: Mainstays - Purple Round Plastic Dinner Bowl, Wavy |
| Home | 14791201152 Mainstays - Grey Round Plastic Tumbler, Wavy Checkered Etched, 26-Ounc | $3.59 | far below comparable items | $17.97 | median price of the same kind of item |
| Home | 14811950723 Mainstays - Green Round Plastic Cereal Bowl, Wavy Checkered Etched, 38 | $3.59 | far below comparable items | $11.58 | median price of the same kind of item |
| Home | 16347817881 Mainstays 26 Ounce Round Plastic Ghost Tumbler, Grey | $3.59 | far below comparable items | $17.97 | median price of the same kind of item |
| Home | 16360652200 Mainstays 26 Ounce Round Plastic Etched Haunted House Tumbler, Purple | $3.59 | far below comparable items | $17.97 | median price of the same kind of item |
| Home | 16361054159 Mainstays 26 Ounce Round Plastic Etched Halloween Bat Tumbler, Black | $3.59 | far below comparable items | $17.97 | median price of the same kind of item |
| Home | 16974816725 Mainstays Blue Round Plastic Tumbler, Easter Egg Etched, 26 oz | $3.59 | far below comparable items | $3.59 | comparable item: Mainstays - Blue Round Plastic Dinner Bowl, Easter |
| Home | 16998122718 Mainstays Cereal Bowl, Blue Round Plastic, Easter Egg Etched, 38 oz | $3.59 | far below comparable items | $3.59 | comparable item: Mainstays - Blue Round Plastic Dinner Bowl, Easter |
| Home | 14791201153 Mainstays - Green Round Plastic Tumbler, Wavy Checkered Etched, 26-Oun | $3.58 | far below comparable items | $17.97 | median price of the same kind of item |
| Home | 14820803487 Mainstays - Purple Round Plastic Tumbler, Wavy Checkered Etched, 26-Ou | $3.58 | far below comparable items | $3.61 | comparable item: Mainstays - Purple Round Plastic Dinner Bowl, Wavy |
| Home | 14828757921 Mainstays - Pink Round Plastic Tumbler, Wavy Checkered Etched, 26-Ounc | $3.58 | far below comparable items | $17.97 | median price of the same kind of item |
| Home | 17034007470 Mainstays Round Plastic Tumbler, Green, Easter Bunny Etched, 26 oz | $3.58 | far below comparable items | $17.97 | median price of the same kind of item |
| Home | 14810909915 Mainstays - Pink Round Plastic Cereal Bowl, Wavy Checkered Etched, 38- | $3.36 | far below comparable items | $11.58 | median price of the same kind of item |
| Home | 16998271624 Mainstays 38 oz Purple Round Plastic Cereal Bowl, Braided Etched Desig | $3.36 | far below comparable items | $3.35 | comparable item: Mainstays Purple Round Plastic Plate, Braided Etch |
| Home | 17036463577 Mainstays Gray Round Polypropylene Tumbler, Braided Etched Matte Finis | $3.34 | far below comparable items | $17.97 | median price of the same kind of item |
| Home | 17054356792 Mainstays - Purple Round Plastic Tumbler, Interwoven Braided Etched, 2 | $3.34 | far below comparable items | $3.36 | comparable item: Mainstays - Purple Round Plastic Dinner Bowl, Inte |
| Home | 14851315521 Mainstays - Grey Round Plastic Cereal Bowl, Wavy Checkered Etched, 38- | $3.31 | far below comparable items | $3.62 | comparable item: Mainstays - Grey Plastic Plastic Dinner Bowl, Wavy |
| Home | 16995374208 Mainstays Navy Plastic Tumbler, Interwoven Braided Etched Matte Design | $3.29 | far below comparable items | $3.35 | comparable item: Mainstays 10.5 in Navy Round Polypropylene Plastic |
| Home | 13445474235 Mainstays - Blue Round Plastic Swirl Pattern Cereal Bowl, 38-Ounce | $3.23 | far below comparable items | $11.58 | median price of the same kind of item |
| Home | 13509621018 Mainstays - Pink Round Plastic Swirl Pattern Cereal Bowl, 38-Ounce | $3.23 | far below comparable items | $11.58 | median price of the same kind of item |
| Home | 5038390809 Mainstays - Orange Round Plastic Tumbler, Ribbed, 18-Ounce | $3.22 | far below comparable items | $17.97 | median price of the same kind of item |
| Home | 5039232839 Mainstays Ribbed Fuchsia Pink Round Plastic Tumbler, 18-Ounce | $3.22 | far below comparable items | $17.97 | median price of the same kind of item |
| Home | 5040628738 Mainstays - Blue Round Plastic Tumbler, Ribbed, 18-Ounce | $3.22 | far below comparable items | $17.97 | median price of the same kind of item |
| Home | 5325397203 Mainstays 26 Ounce Round Plastic Etched Ghost Tumbler, Purple | $3.21 | far below comparable items | $17.97 | median price of the same kind of item |
| Home | 5337046656 Mainstays 26 Ounce Round Plastic Etched Halloween Tumbler, Black | $3.21 | far below comparable items | $17.97 | median price of the same kind of item |
| Home | 5454354399 Mainstays 26 Ounce Round Plastic Etched Pumpkin Tumbler, Orange | $3.21 | far below comparable items | $17.97 | median price of the same kind of item |
| Home | 13348012997 Mainstays - Green Round Plastic Swirl Pattern Tumbler, 26-Ounce | $3.21 | far below comparable items | $17.97 | median price of the same kind of item |
| Home | 13391707778 Mainstays - Blue Round Plastic Swirl Pattern Tumbler, 26-Ounce | $3.21 | far below comparable items | $17.97 | median price of the same kind of item |
| Home | 17037570196 Mainstays Dinnerware 38 oz Navy Round Plastic Cereal Bowl, Braided Etc | $3.13 | far below comparable items | $3.36 | comparable item: Mainstays - Light Grey Round Plastic Cereal Bowl,  |
| Home | 5040539790 Mainstays - Green Round Plastic Tumbler, Ribbed, 18-Ounce | $3.12 | far below comparable items | $17.97 | median price of the same kind of item |
| Home | 787361890 Mainstays - Red Square Plastic Tumbler, 26-Ounce | $3.00 | far below comparable items | $17.97 | median price of the same kind of item |
| Home | 995963507 Mainstays - Cream Square Plastic Tumbler, 18-Ounce | $2.98 | far below comparable items | $17.97 | median price of the same kind of item |
| Home | 720834883 Mainstays - Green Square Plastic Tumbler, 18-Ounce | $2.82 | far below comparable items | $17.97 | median price of the same kind of item |
| Home | 17004169401 Mainstays Pink Round Plastic Cereal Bowl, Flower Etched, 38 oz | $2.80 | far below comparable items | $11.58 | median price of the same kind of item |
| Home | 474863925 Mainstays - Teal Square Plastic Tumbler, 26-Ounce | $2.72 | far below comparable items | $17.97 | median price of the same kind of item |
| Home | 1082184381 Mainstays - Orange Square Plastic Tumbler, 26-Ounce | $2.68 | far below comparable items | $17.97 | median price of the same kind of item |
| Home | 794405186 Mainstays - Orange Tie Dye Round Plastic Tumbler, 18-Ounce | $2.67 | far below comparable items | $17.97 | median price of the same kind of item |
| Home | 596858367 Mainstays - Blue Square Plastic Tumbler, 18-Ounce | $2.64 | far below comparable items | $17.97 | median price of the same kind of item |
| Home | 17944103130 Mainstays 38 oz Red Round Plastic Cereal Bowl, Strawberries Etched Des | $2.62 | far below comparable items | $11.58 | median price of the same kind of item |
| Home | 17956557337 Mainstays 38 oz Round Plastic Cereal Bowl, Blueberries Etched Pattern, | $2.62 | far below comparable items | $2.56 | comparable item: Mainstays 42-Ounce Round Plastic Dinner Bowl Navy  |
| Home | 17936250002 Mainstays 26 oz Round Plastic Etched Strawberry Tumbler, Red | $2.47 | far below comparable items | $17.97 | median price of the same kind of item |
| Home | 17912521922 Mainstays 38 Ounce Round Green Cereal Bowl with Pear Etched Design | $2.36 | far below comparable items | $11.58 | median price of the same kind of item |
| Home | 17946463576 Mainstays 26-Ounce Navy Blueberry Etched Plastic Tumbler | $2.36 | far below comparable items | $17.97 | median price of the same kind of item |
| Home | 17956607310 Mainstays 26 oz Round Green Plastic Tumbler with Etched Pear Design | $2.36 | far below comparable items | $17.97 | median price of the same kind of item |
| Home | 17963906283 Mainstays 26 oz Blue Daisy Etched Plastic Tumbler | $2.36 | far below comparable items | $2.57 | comparable item: Mainstays 10.5 in Round Plastic Etched Daisy Plate |
| Home | 172453576 Mainstays Green Square Plastic Tumbler, 26 oz | $2.25 | far below comparable items | $17.97 | median price of the same kind of item |
| Home | 193449539 Mainstays - Cream Square Plastic Tumbler, 26-Ounce | $2.25 | far below comparable items | $17.97 | median price of the same kind of item |
| Home | 368153221 Mainstays 26-Ounce Recycled Plastic Beverage Tumbler, Black | $2.25 | far below comparable items | $17.97 | median price of the same kind of item |
| Home | 887667822 Mainstays 26-Ounce Eco-Friendly Recycled Plastic Beverage Tumbler, Aqu | $2.25 | far below comparable items | $9.20 | comparable item: Mainstays 24-Ounce Eco-Friendly Plastic Textured T |
| Home | 738340262 Mainstays - Purple Tie Dye Round Plastic Tumbler, 18-Ounce | $2.10 | far below comparable items | $17.97 | median price of the same kind of item |
| Home | 902869914 Mainstays - Gray Square Plastic Tumbler, 26-Ounce | $2.10 | far below comparable items | $17.97 | median price of the same kind of item |
| Home | 946974939 Mainstays - Blue Square Plastic Tumbler, 26-Ounce | $2.10 | far below comparable items | $5.06 | comparable item: Mainstays 30 Ounce Plastic Tumbler with Handle, Bl |
| Home | 1629652504 Mainstays - Blue Square Plastic Tumbler, 26-Ounce | $2.09 | far below comparable items | $5.06 | comparable item: Mainstays 30 Ounce Plastic Tumbler with Handle, Bl |
| Home | 1642946900 Mainstays - Pink Square Plastic Tumbler, 26-Ounce | $2.09 | far below comparable items | $17.97 | median price of the same kind of item |
| Home | 1985214273 Mainstays - Teal Square Plastic Tumbler, 26-Ounce | $2.09 | far below comparable items | $17.97 | median price of the same kind of item |
| Home | 220946176 Mainstays - Black Translucent Round Plastic Tumbler, 18-Ounce | $2.07 | far below comparable items | $17.97 | median price of the same kind of item |
| Home | 302999401 Mainstays - Gray Square Plastic Tumbler, 18-Ounce | $2.07 | far below comparable items | $17.97 | median price of the same kind of item |
| Home | 377175767 Mainstays - Teal Square Plastic Tumbler, 18-Ounce | $2.07 | far below comparable items | $17.97 | median price of the same kind of item |
| Home | 409025283 Mainstays - Orange Square Plastic Tumbler, 18-Ounce | $2.07 | far below comparable items | $17.97 | median price of the same kind of item |
| Home | 1033547457 Mainstays - Teal Square Plastic Tumbler, 18-Ounce | $2.07 | far below comparable items | $17.97 | median price of the same kind of item |
| Home | 1694230389 Mainstays - Pink Square Plastic Tumbler, 18-Ounce | $2.07 | far below comparable items | $17.97 | median price of the same kind of item |
| Home | 1907980451 Mainstays - Blue Square Plastic Tumbler, 18-Ounce | $2.07 | far below comparable items | $17.97 | median price of the same kind of item |
| Home | 2875611221 Mainstays - Purple Round Plastic Tumbler, 18-Ounce | $2.07 | far below comparable items | $17.97 | median price of the same kind of item |
| Home | 3557046418 Mainstays - Blue Round Plastic Tumbler, 18-Ounce | $2.07 | far below comparable items | $17.97 | median price of the same kind of item |
| Home | 3656006463 Mainstays - Green Round Plastic Tumbler, 18-Ounce | $2.07 | far below comparable items | $17.97 | median price of the same kind of item |
| Home | 16364118187 Mainstays 26 Ounce Round Plastic Etched Pumpkin Tumbler, Orange | $2.07 | far below comparable items | $17.97 | median price of the same kind of item |
| Home | 17046968492 Mainstays Pink Round Plastic Tumbler, Flower Etched, 26 oz | $2.07 | far below comparable items | $17.97 | median price of the same kind of item |
| Home | 6479910253 MAINSTAYS CORAL 26OZ TUMBLER | $2.04 | far below comparable items | $18.51 | comparable item: FIREKI 24 oz Tumbler (Gloss Coral) |
| Home | 5351388961 Mainstays Recycled Plastic Beverage Tumbler, Soft Sea Green, 26 oz | $1.97 | far below comparable items | $4.16 | comparable item: Mainstays Soft Sea Green Recycled Plastic Dinner B |
| Home | 5357639397 Mainstays Blush Pink Recycled Plastic Beverage Tumbler, 26 oz | $1.97 | far below comparable items | $17.97 | median price of the same kind of item |
| Home | 5477404184 Mainstays Black Recycled Plastic Beverage Tumbler, 26 oz | $1.97 | far below comparable items | $17.97 | median price of the same kind of item |
| Home | 5477404185 Mainstays Blue Recycled Plastic Beverage Tumbler, 26 oz | $1.97 | far below comparable items | $5.06 | comparable item: Mainstays 30 Ounce Plastic Tumbler with Handle, Bl |
| Home | 5487674098 Mainstays Soft Sea Green Recycled Plastic Cereal Bowl, 38-Ounce | $1.97 | far below comparable items | $4.16 | comparable item: Mainstays Soft Sea Green Recycled Plastic Dinner B |
| Home | 16444719104 Mainstays Blue Recycled Plastic Ribbed Tumbler, 26 oz | $1.97 | far below comparable items | $1.97 | comparable item: Mainstays Recycled Plastic Ribbed Dinner Plate, Bl |
| Home | 16480662933 Mainstays Blush RPET Recycled Plastic Ribbed Tumbler, 26 oz | $1.97 | far below comparable items | $1.97 | comparable item: Mainstays Blush Ribbed Cereal Bowl, Recycled Plast |
| Home | 16481807170 Mainstays Soft Sea RPET Ribbed Tumbler, 26 oz | $1.97 | far below comparable items | $1.97 | comparable item: Mainstays Soft Sea RPET Recycled Plastic Ribbed Ce |
| Home | 16483904769 Mainstays Black Recycled Plastic Ribbed Tumbler, 26 oz | $1.97 | far below comparable items | $17.97 | median price of the same kind of item |
| Home | 5169079673 Hamilton Beach 1 cu ft Countertop Microwave Oven, Gray | $0.09 | below range | $62.63 | comparable item: Hamilton Beach 0.9 cu ft Countertop Microwave Oven |
| Home | 16352812095 Mainstays 38 Ounce Round Plastic Etched Holly Bowl, Green | $0.05 | below range | $0.50 | comparable item: Mainstays 38 Ounce Round Plastic Etched Tree Bowl, |
| Home | 135705331 Vendor Name Steamfast Traveliron Non-working Display | $0.04 | below range | $17.96 | median price of its category |
| Home | 165632493 Hamilton Beach Durathon Digital Display | $0.04 | below range | $49.22 | comparable item: Hamilton Beach Durathon Digital Steam Iron, Retrac |
| Home | 108533019 BLACK+DECKER Professional Steam Iron with Stainless Steel Soleplate an | $0.03 | below range | $49.99 | comparable item: BLACK+DECKER Allure™ Professional Steam Iron, Stai |
| Home | 142359748 Oster 1.3 Cubic Ft./1000 Watt Microwave | $0.03 | below range | $99.00 | comparable item: Hamilton Beach D14pl 1.6 Cubic Ft./1100 Watt Micro |
| Home | 194766243 Hamilton Beach Hb Retrac Cord Iron Display | $0.03 | below range | $19.94 | comparable item: Hamilton Beach Retractable Cord Iron | Model# 1428 |
| Home | 202646193 Instant Pot 20 Cup Rice Disp | $0.03 | below range | $80.83 | comparable item: Rosewill 5.5 -Cup Rice Cooker |
| Home | 213766919 Hamilton Beach Iron/steamer Display | $0.03 | below range | $21.91 | comparable item: Hamilton Beach Steam Iron 14672 |
| Home | 232991387 HOOVER SMARTWASH CARPET CLEANER DISPLAY DUFH52001G | $0.03 | below range | $88.07 | comparable item: Hoover SteamVac SpinScrub Carpet Cleaner, FH50028 |
| Home | 265249041 SHARK IZ340H STICK VAC DISPLAY | $0.03 | below range | $49.86 | comparable item: Shark Bagless Stick Vac |
| Home | 305322098 Cs6916-16 Vtech Display | $0.03 | below range | $30.00 | median price of its category |
| Home | 396358999 BLACK+DECKER™ One Step Steam Iron - SG Display | $0.03 | below range | $34.38 | comparable item: BLACK+DECKER One Step Steam Iron with Nonstick Sol |
| Home | 415788714 Hamilton Beach Retractable Cord Iron Dsp | $0.03 | below range | $19.94 | comparable item: Hamilton Beach Retractable Cord Iron | Model# 1428 |
| Home | 437416010 Chi Iron Retractable Cord Display | $0.03 | below range | $78.00 | comparable item: CHI Electronic Iron Digital Display with Retractab |
| Home | 558230060 BLACK+DECKER Non-Stick Smart Steam Iron OPP - SG Display | $0.03 | below range | $25.99 | comparable item: Black+Decker Smart Steam Iron, 1100 Watts, Adjusta |
| Home | 669412998 Chicago Cutlery Precision Cut Walnut Handle Block Knife Set, 14 Piece | $0.03 | below range | $52.47 | comparable item: Chicago Cutlery 14-Piece Walnut Knife Set |
| Home | 768982612 My Mini Noodle Cooker Display | $0.03 | below range | $14.00 | comparable item: MY KETO KITCHEN EGG COOKER |
| Home | 798723826 Chicago Cutlery Cc Precision Cut Intgrtd Ss 16pc Set Pp | $0.03 | below range | $14.68 | comparable item: Precision Cut 4pc Steakhouse Set |
| Home | 823434967 Hamilton Beach Durathon Iron Display | $0.03 | below range | $60.53 | comparable item: Hamilton Beach Durathon Nonstick Soleplate Iron Mo |
| Home | 877709102 Hamilton Beach Hb Iron Display For Iron/steamer | $0.03 | below range | $30.00 | median price of its category |
| Home | 925134126 Beautiful White Coffee Maker NON-WORKING DISPLAY | $0.03 | below range | $36.99 | median price of the same kind of item |
| Home | 966650042 BISSELL Little Green NWD | $0.03 | below range | $92.99 | comparable item: BISSELL Little Green 14007 Portable Vacuum Cleaner |
| Home | 1005868999 A10-D Plus NWD Dummy | $0.03 | below range | $67.60 | median price of the same kind of item |
| Home | 1597678711 Ninja Blast Cordless Blender Display, DSPBC100WMP | $0.03 | below range | $84.97 | comparable item: Ninja Blast Cordless Portable Blender, BC200PR |
| Home | 2586091480 PWRHERO11 ZT NWD Dummy | $0.03 | below range | $0.98 | comparable item: S10 ZT NWD Dummy Unit |
| Home | 5108000126 PowerForce Pet Turbo XL NWD | $0.03 | below range | $58.33 | comparable item: Bissell Powerforce Turbo |
| Home | 5108000127 PowerForce Pet XL NWD | $0.03 | below range | $0.98 | comparable item: Pet Hair Eraser DualBrush NWD |
| Home | 19862859913 BISSELL PowerClean DualBrush Stick Vacuum Non-Working Display | $0.03 | below range | $23.44 | comparable item: BISSELL 3-in-1 Stick Vacuum 2030U |
| Home | 19866965750 PowerLifter Allergen NWD | $0.03 | below range | $85.53 | comparable item: PowerLifter Pet |
| Home | 362152140 Hoover Cruise Display | $0.02 | below range | $30.00 | median price of its category |
| Home | 968973054 36IN TIRE RACK | $0.02 | below range | $41.68 | comparable item: Whirlpool 3406839 Rack |
| Home | 1477877746 Chefman Anti-Overflow Belgian Waffle Maker, Black - POP Display | $0.02 | below range | $39.70 | comparable item: CHEFMAN ANTI-OVERFLOW BELGIAN WAFFLE MAKER, TEMPER |
| Home | 14751101561 Thyme & Table Toaster Display | $0.02 | below range | $24.62 | comparable item: Pangea Brands Toaster |
| Home | 14754472921 Thyme & Table Espresso Machine Display | $0.02 | below range | $9.99 | comparable item: RSVP International Espresso Machine Brush |
| Home | 14769601100 Thyme & Table Countertop Blender Display | $0.02 | below range | $7.79 | comparable item: Blender Display |
| Home | 14799904777 Thyme & Table Single Serve Blender Display | $0.02 | below range | $14.88 | comparable item: Hamilton Beach Single-Serve Blender |
| Home | 14803756258 Thyme & Table Slow Cooker Display | $0.02 | below range | $57.78 | comparable item: Crock-Pot Slow Cooker |
| Home | 14804202617 Thyme & Table Mini Espresso Machine Display | $0.02 | below range | $61.79 | median price of the same kind of item |
| Home | 14804252237 Thyme & Table Pod Machine Display | $0.02 | below range | $17.97 | median price of the same kind of item |
| Home | 15629322702 Thyme & Table Coffee Backer Card | $0.02 | below range | $25.32 | median price of the same kind of item |
| Home | 15702410434 Thyme & Table Heated Backer Card | $0.02 | below range | $17.97 | median price of the same kind of item |
| Home | 15750754422 Thyme & Table Coffee Holder Display Rack | $0.02 | below range | $14.05 | comparable item: Single Serve Coffee Display Rack |
| Home | 20613753 Mainstays Silicone Red Zigzag Trivet | $0.01 | below range | $3.88 | comparable item: Mainstays Red Silicone Trivet |
| Home | 101634849 Hamilton Beach Hb 8qt Display | $0.01 | below range | $13.43 | comparable item: HB 1.1 MWO BSS DISPLAY |
| Home | 103646099 Shark Sh Apex 2.0 Display | $0.01 | below range | $30.00 | median price of its category |
| Home | 103909329 Oster Classic Black Blender Display | $0.01 | below range | $33.69 | comparable item: Oster Classic 3-Speed Blender, Smoothie Blender, B |
| Home | 105703152 Hoover Hv Power Scrub Elite Disp | $0.01 | below range | $30.00 | median price of its category |
| Home | 105718023 BISSELL Powerglide Liftoff Pet | $0.01 | below range | $85.53 | comparable item: PowerLifter Pet |
| Home | 105887390 Shark Display Rv750wm | $0.01 | below range | $30.00 | median price of its category |
| Home | 106331941 Black & Decker Lithium 2in1 Display | $0.01 | below range | $98.00 | comparable item: Black And Decker 18v Lithium Pivot, Bdh |
| Home | 106551826 Black & Decker B&d Cm2020b Non-working Display Sample | $0.01 | below range | $49.88 | comparable item: Black & Decker CM5050 Coffemaker |
| Home | 111554777 Oster Belgian Waffle Display | $0.01 | below range | $24.97 | comparable item: Oster Waffle Maker Belgian Ss Ost |
| Home | 111966192 BI PET HAIR ERASER SLIM CORDLESS NWD | $0.01 | below range | $6.49 | comparable item: BISSELL Pet Stain Eraser NWD |
| Home | 114077922 BISSELL Bagged Pet Powerlifter | $0.01 | below range | $85.53 | comparable item: PowerLifter Pet |
| Home | 115046998 Hamilton Beach Flexbrew Display | $0.01 | below range | $8.07 | comparable item: Hamilton Beach FLEXBREW GEN 4 TRIO DISPLAY |
| Home | 118665244 BISSELL Revolution Pet Pro Vacuum | $0.01 | below range | $28.63 | comparable item: BISSELL Pet Pack Vacuum Attachments, 3260 |
| Home | 121492398 Hamilton Beach 5 Quart Oval Stainless Steel Slow Cooker | $0.01 | below range | $40.00 | comparable item: Better Chef 5 Quart Stainless Steel Oval Slow Cook |
| Home | 123633892 Hamilton Beach Hb Hand Mixer W/case Display | $0.01 | below range | $19.84 | comparable item: Hamilton Beach Black Hand Mixer with Storage Case |
| Home | 128877236 Black & Decker Bd 2 Sl Blk Ss Toaster Display | $0.01 | below range | $24.97 | comparable item: Black & Decker Bd Dillybean 2s Toaster White |
| Home | 129450982 BISSELL Spotclean Proheat Pet Vacuum Cleaner | $0.01 | below range | $8.55 | comparable item: To Fit BISSELL PROHeat Vacuum Cleaner Belts for BI |
| Home | 130389835 Oster Jellybean 2 Slice Toaster | $0.01 | below range | $34.99 | comparable item: Oster® 2-Slice Toaster |
| Home | 131050906 Eureka Display Simply Clean Upright | $0.01 | below range | $95.10 | comparable item: Eureka Extreme Clean Upright Vacuum |
| Home | 133542987 Black & Decker Bd 400w Juice Extractor Display | $0.01 | below range | $36.30 | comparable item: Black & Decker Fruit & Vegetable Juice Extractor |
| Home | 133577039 Shark Rotator Pla Duoclean Display | $0.01 | below range | $30.00 | median price of its category |
| Home | 138411774 Hoover Hv Spotless Disp | $0.01 | below range | $30.00 | median price of its category |
| Home | 140570472 George Foreman 84in Grill Display | $0.01 | below range | $39.11 | comparable item: George Foreman 80'' Grill |
| Home | 141168893 Mr Coffee Espresso Maker Ss Display | $0.01 | below range | $50.77 | comparable item: Mr. Coffee 4 Cup Espresso Maker |
| Home | 141936108 Display Krups 4 Slice Toaster Ss | $0.01 | below range | $90.98 | comparable item: Krups Savoy 4 Slice Toaster |
| Home | 142090791 Oster Hand Mixer Display | $0.01 | below range | $29.99 | comparable item: Bella - Hand mixer - 200 W |
| Home | 144413136 CO2 Gravity Feeder 18ct | $0.01 | below range | $23.80 | median price of the same kind of item |
| Home | 145330729 Dyson V6 Motorhead Origin Display | $0.01 | below range | $30.00 | median price of its category |
| Home | 146032182 Hoover Hv React Pro Pet Display | $0.01 | below range | $30.00 | median price of its category |
| Home | 146964673 Ninja Performance Blender Display | $0.01 | below range | $47.24 | comparable item: Farberware Performance Blender |
| Home | 148879301 Hoover Hv Rewind Blue Disp | $0.01 | below range | $30.00 | median price of its category |
| Home | 151037691 Hoover Hv React Powered Disp | $0.01 | below range | $30.00 | median price of its category |
| Home | 152023284 Electrolux Display Ergorapido Stick | $0.01 | below range | $89.93 | comparable item: Electrolux Ergorapido EL 1010A - Vacuum cleaner -  |
| Home | 152603441 ZD400 DISPLAY | $0.01 | below range | $30.00 | median price of its category |
| Home | 156504824 Black & Decker Wifi Slow Cooker Display | $0.01 | below range | $42.23 | median price of the same kind of item |
| Home | 157071869 Eufy RoboVac G30 Display | $0.01 | below range | $29.99 | comparable item: Eufy RoboVac Replacement Kit |
| Home | 157147117 Krups Deep Fryer Display | $0.01 | below range | $2.84 | comparable item: Farberware Deep Fryer Display |
| Home | 163102287 POP DISPLAY 13 PC Cutlery Block Set | $0.01 | below range | $69.38 | comparable item: Ginsu 14 Pc. Natural Block Cutlery Set |
| Home | 163739709 Hamilton Beach Hb Soft Scrapes Hand Mixer Display | $0.01 | below range | $36.00 | comparable item: Hamilton Beach 6 Speeds Hand Mixer |
| Home | 163835790 Instant Pot Vortex 6Qt Display | $0.01 | below range | $14.50 | comparable item: Essentials 6Qt 3-in-1 Multi Cooker Display |
| Home | 165175103 Hoover Hv React Compact Disp | $0.01 | below range | $30.00 | median price of its category |
| Home | 166488582 Black & Decker B&d Xl Toaster Oven Display | $0.01 | below range | $58.82 | comparable item: Black & Decker Toaster Oven |
| Home | 168382294 Bissell Crosswave Nwd | $0.01 | below range | $1.00 | comparable item: BISSELL CROSSWAVE HF3 NWD |
| Home | 172650626 INP 5QT AF DISPLAY | $0.01 | below range | $14.50 | comparable item: Essentials 6Qt 3-in-1 Multi Cooker Display |
| Home | 172863096 Jack Lalanne Power Pressure Cooker 10qt Display | $0.01 | below range | $57.26 | comparable item: Better Chef 6QT Pressure Cooker |
| Home | 174168915 Display Krups Waffle Maker | $0.01 | below range | $32.17 | comparable item: West Bend 6201 Waffle Maker |
| Home | 174362573 Dirt Devil Dd Reach Max Disp | $0.01 | below range | $30.00 | median price of its category |
| Home | 176042501 Hoover Display Hvr Rewind Bagless Upright | $0.01 | below range | $88.00 | comparable item: Hoover Rewind Bagless Upright Vacuum Cleaner, UH71 |
| Home | 176225359 Hoover Hv Quest 600 Disp | $0.01 | below range | $30.00 | median price of its category |
| Home | 179070370 Dirt Devil Dd Power Swerve Disp | $0.01 | below range | $89.99 | comparable item: Dirt Devil Power Swerve 16V Cordless Stick Vacuum, |
| Home | 179921474 Bissell Display | $0.01 | below range | $12.50 | comparable item: Display Basket |
| Home | 182742914 Bissell Airram Nwd | $0.01 | below range | $1.00 | comparable item: BISSELL CROSSWAVE HF3 NWD |
| Home | 183613517 Bissell Robot Vacuum Nwd | $0.01 | below range | $21.44 | comparable item: BISSELL 3-in-1 Stick Vacuum |
| Home | 184132736 DPLY SLED KEUR BRWR KEXPE BLUE | $0.01 | below range | $0.98 | comparable item: DPLY SLED KEUR BRWR K-ELITE DISPLAY |
| Home | 186508055 Shark Rotator Powered Lift-away Speed Display | $0.01 | below range | $71.34 | comparable item: Shark® Rotator® Powered Lift-Away® Speed with Self |
| Home | 188718121 Bissell Spinwave Nwd | $0.01 | below range | $1.00 | comparable item: BISSELL CROSSWAVE HF3 NWD |
| Home | 192577891 Hoover Powerdash Barefloor Display | $0.01 | below range | $30.00 | median price of its category |
| Home | 192677811 Black & Decker Smartech Lift Off Display | $0.01 | below range | $29.76 | comparable item: Black & Decker Quesadilla Maker |
| Home | 195064183 Dirt Devil Dd Power Max Xl Disp | $0.01 | below range | $74.00 | comparable item: Dirt Devil Power Max XL Bagless Upright Vacuum Cle |
| Home | 195532998 Bissell Little Green Pro Nwd | $0.01 | below range | $98.00 | comparable item: Bissell Little Green Pro Heat Turbo Pet |
| Home | 196021393 DSPNV150WMP Display | $0.01 | below range | $0.98 | comparable item: Shark Upright Vacuum Display, DSPZU50WMP |
| Home | 196697243 Hoover Hv Power Scrub Disp | $0.01 | below range | $30.00 | median price of its category |
| Home | 199064588 Hamilton Beach Hb 12c Easy Access Coffee Maker Display | $0.01 | below range | $46.99 | comparable item: Hamilton Beach Programmble Easy Access Plus Coffee |
| Home | 199395887 Display Krups 2 Slice Toaster | $0.01 | below range | $90.98 | comparable item: Krups Savoy 4 Slice Toaster |
| Home | 200302381 Samsung 1.4cf Mwo Display | $0.01 | below range | $16.30 | comparable item: MAINSTAYS 1.1 MWO DISPLAY |
| Home | 201251260 Instant Pot Vortex Mini 2Qt Red Display | $0.01 | below range | $49.92 | comparable item: Instant™ Vortex™ Mini Air Fryer 2 Quart 4-in-1, Aq |
| Home | 201419807 Ninja Foodi 8 Qt Display | $0.01 | below range | $24.99 | comparable item: Ninja Foodi 6.5-Qt. Ceramic-Coated Inner Pot 102FY |
| Home | 201886459 DSPCM300WMP | $0.01 | below range | $30.00 | median price of its category |
| Home | 202342699 Bissell Bi Powerlifter Pet Rewind Nwd | $0.01 | below range | $85.53 | comparable item: PowerLifter Pet |
| Home | 208988311 Kitchenaid 4.5qt Classic Mixer Black Dis | $0.01 | below range | $59.00 | comparable item: Kalorik M 21847 - Mixer - 3.2 qt - 200 W - black/c |
| Home | 210529337 PowerXL Vortex Pro Air Fryer Plus 8 Quart Display | $0.01 | below range | $89.00 | comparable item: PowerXL Vortex Pro 8 Qt Air Fryer |
| Home | 214655836 Hamilton Beach Disply | $0.01 | below range | $17.96 | median price of its category |
| Home | 215150770 Ninja Coffeemaker Black Display | $0.01 | below range | $17.96 | median price of its category |
| Home | 215393493 Floor One S2 NWD | $0.01 | below range | $30.00 | median price of its category |
| Home | 217043972 Power Xl Pxl Vortex Air Fryer 10qt Dummy | $0.01 | below range | $89.00 | comparable item: PowerXL Vortex Pro 8 Qt Air Fryer |
| Home | 217411962 Hamilton Beach Hb 1 Liter Kettle Display Ss | $0.01 | below range | $24.99 | comparable item: Hamilton Beach 1.8 Liter Cordless Kettle. |
| Home | 219427125 Hoover Total Home Pet Display | $0.01 | below range | $30.00 | median price of its category |
| Home | 220554925 Mr. Coffee Display,cffemkr,mrc,12c,pg,red | $0.01 | below range | $15.37 | median price of the same kind of item |
| Home | 220776067 KES6403BM Espresso Display | $0.01 | below range | $15.88 | median price of the same kind of item |
| Home | 221867315 Hamilton Beach Hb Glass Jar Blender Black Ss Display | $0.01 | below range | $50.95 | comparable item: Hamilton Beach 700 W 40 oz Blender, Black |
| Home | 223892164 Mr. Coffee $89 Espresso Plexi Display | $0.01 | below range | $21.91 | median price of the same kind of item |
| Home | 224409869 Hoover Display Hvr Air Elite Duuh72460 | $0.01 | below range | $30.00 | median price of its category |
| Home | 225462904 Jack Lalanne Juicer Ss Display | $0.01 | below range | $13.43 | comparable item: Hamilton Beach 1.1 MWO SS DISPLAY |
| Home | 228982793 PowerXL Boost Blender Plus Display | $0.01 | below range | $57.99 | comparable item: PowerXL™ Boost Blender Plus™ 4 Speed, 800 Watts, 4 |
| Home | 229290476 SHARK 10" IN LINE VM200 DISPLAY | $0.01 | below range | $30.00 | median price of its category |
| Home | 229950762 Oster Big Jar Blender Display | $0.01 | below range | $7.79 | comparable item: Blender Display |
| Home | 234873070 Cosori 5.8qt Smart Air Fryer Display for Stores | $0.01 | below range | $68.76 | median price of the same kind of item |
| Home | 236960827 DPLY SHELL KEUR BRWR KSPR BLK DISPLAY | $0.01 | below range | $0.98 | comparable item: DPLY SLED KEUR BRWR K-ELITE DISPLAY |
| Home | 237951196 Mr Coffee 5 Cup Coffeemaker Display | $0.01 | below range | $39.99 | comparable item: Mr. Coffee 5 Cup Thermal Coffeemaker |
| Home | 238879193 DPLY SLED KEUR BRWR KEXPE RED DISPLAY | $0.01 | below range | $0.98 | comparable item: DPLY SLED KEUR BRWR K-ELITE DISPLAY |
| Home | 240690272 George Foreman Gf Gr2081hm Non-working Display Sample | $0.01 | below range | $19.68 | median price of its category |
| Home | 241668639 DSPBL780WMP DISPLAY | $0.01 | below range | $0.98 | comparable item: Display Crispi four qt, DSPFN100WMP |
| Home | 243780478 Ninja Air Fryer Display | $0.01 | below range | $68.76 | median price of the same kind of item |
| Home | 246289586 Shark Ion Force Zero-m Stick Vac Display | $0.01 | below range | $49.86 | comparable item: Shark Bagless Stick Vac |
| Home | 246442946 Dyson Light Ball Mf Display | $0.01 | below range | $30.00 | median price of its category |
| Home | 247340008 Beautiful 2SL Toaster WHITE NON-WORKING DISPLAY | $0.01 | below range | $37.34 | median price of the same kind of item |
| Home | 247433325 Dyson - V6 Mtohd Disp | $0.01 | below range | $30.00 | median price of its category |
| Home | 247865541 Mr. Coffee Mc Barista Plexi Display | $0.01 | below range | $18.88 | median price of the same kind of item |
| Home | 248327319 Hoover Display Hvr Steam Vac | $0.01 | below range | $30.00 | median price of its category |
| Home | 249989539 Oster Skillet Ost Dm Display Wm | $0.01 | below range | $29.99 | median price of the same kind of item |
| Home | 251347075 George Foreman 60in Grill Display | $0.01 | below range | $39.11 | comparable item: George Foreman 80'' Grill |
| Home | 251954134 Presto Kitchen Kettle Display | $0.01 | below range | $38.37 | comparable item: Presto Kitchen Kettle Multi-Cooker |
| Home | 253177211 Emerils Emerillagasse Pressure Airfryer Plus Dis | $0.01 | below range | $17.96 | median price of its category |
| Home | 253871926 Bissell Bi Pet Hair Eraser Slim Corded Nwd | $0.01 | below range | $6.49 | comparable item: BISSELL Pet Stain Eraser NWD |
| Home | 254633452 Mr Coffee 10c Coffeemkr Dis | $0.01 | below range | $15.37 | median price of the same kind of item |
| Home | 256898138 Fw Air Fryer Display | $0.01 | below range | $68.76 | median price of the same kind of item |
| Home | 257131502 Hamilton Beach D14pl 1.1 Cf/1000w Microwave Display | $0.01 | below range | $69.88 | comparable item: Hamilton Beach 0.9 Cf/900w Microwave |
| Home | 257612903 Bissell Display | $0.01 | below range | $12.50 | comparable item: Display Basket |
| Home | 259691161 Kitchenaid 7cup Food Processor Display | $0.01 | below range | $39.99 | comparable item: KitchenAid 3.5 Cup Mini Food Processor |
| Home | 260175382 Shark Rotator Pla Zerom Speed Display | $0.01 | below range | $30.00 | median price of its category |
| Home | 260306520 B 6QT AIRFRY DISPLAY | $0.01 | below range | $0.98 | comparable item: Thyme & Table 6 QT Air Fryer Display |
| Home | 264621838 Black & Decker Bd Souvide Dis | $0.01 | below range | $34.20 | comparable item: Black & Decker Bd 4 In 1 Coffermaker W&g |
| Home | 266567272 Hamilton Beach Hb 2slice Toaster Display | $0.01 | below range | $49.53 | comparable item: Hamilton Beach Hb 6 Slice Toaster Oven |
| Home | 267729592 Mr. Coffee 24oz Single Serve Coffee Dis | $0.01 | below range | $69.00 | comparable item: Mr Coffee 24oz Single Serve Coffee Maker |
| Home | 268547457 Brim Silver Kettle Display | $0.01 | below range | $60.96 | comparable item: Bella 1.2 L Silver Ceramic Kettle |
| Home | 271118068 Bissell Bi Powerforce Powerbrush Pet Nwd | $0.01 | below range | $91.00 | comparable item: Bissell Bi Powerforce Helix Turbo Rewind Nwd |
| Home | 272323596 Bodum 12 Cup Pour Over Coffee Maker with Permanent Filter | $0.01 | below range | $19.82 | comparable item: Bodum 8 Cup Black Pour Over Coffee Maker with Perm |
| Home | 273717714 Sunbeam Stand Mixer Display | $0.01 | below range | $69.94 | median price of the same kind of item |
| Home | 274017819 CUISINART Automatic Grind & Brew 12-Cup Coffeemaker DISPLAY | $0.01 | below range | $77.72 | comparable item: Restored Cuisinart Grind and Brew 12-Cup Coffeemak |
| Home | 274968747 Mr Coffee 12c Speed Brew Slate Display | $0.01 | below range | $15.37 | median price of the same kind of item |
| Home | 276645915 Display Shark Rocket Zero M | $0.01 | below range | $30.00 | median price of its category |
| Home | 276787286 Mainstays 0.7 Cu Ft White Microwave Oven | $0.01 | below range | $56.98 | comparable item: Mainstays 0.7 cu ft 700W Microwave Oven |
| Home | 277148543 Oster Personal Blendr Dis | $0.01 | below range | $17.96 | median price of its category |
| Home | 277473536 Bella Copper Waffle Disp | $0.01 | below range | $41.26 | comparable item: Bella Copper Ceramic Coated Waffle Maker |
| Home | 278032626 FW 6QT PRESSURE COOKER NWD | $0.01 | below range | $59.00 | comparable item: FW 6QT PRESSURE COOK |
| Home | 278977533 Oster Griddle Ost Dm Display Wm | $0.01 | below range | $33.22 | median price of the same kind of item |
| Home | 282926744 Bissell Powerforce Bagged Nwd | $0.01 | below range | $35.28 | comparable item: Bissell PowerForce Bagged Upright Vacuum, 1739 |
| Home | 283138929 Black & Decker Smartech 2-in-1 Display | $0.01 | below range | $4.05 | comparable item: Black & Decker Trowel Scrubber, Light Duty |
| Home | 283150010 Emeril Lagasse 6 Quart Pressure Air Fryer | $0.01 | below range | $72.99 | comparable item: Sboly 6-Quart Air Fryer |
| Home | 285869767 Shark Cyclone Hand Vac Display | $0.01 | below range | $57.00 | comparable item: Shark VX33 18V Bagless Hand Vac |
| Home | 285871877 CUISINART COMPACT GRIDDLER DISPLAY | $0.01 | below range | $17.96 | median price of its category |
| Home | 286604141 Hoover Hv Pet Upright Disp | $0.01 | below range | $30.00 | median price of its category |
| Home | 287083540 Hoover Smartwash Display | $0.01 | below range | $30.00 | median price of its category |
| Home | 287468444 Sharp Countertop Microwave 1.8cf Display | $0.01 | below range | $64.00 | comparable item: Sharp 1.8 Cu. Ft. 1100W Countertop Microwave |
| Home | 289196175 George Foreman Gf 60 Grill Display | $0.01 | below range | $39.11 | comparable item: George Foreman 80'' Grill |
| Home | 290013544 Black & Decker Steam Mop Display | $0.01 | below range | $10.00 | comparable item: Black & Decker Steam Iron |
| Home | 290165487 Kitchenaid Deluxe Stand Mixer Slvr Dis | $0.01 | below range | $69.94 | median price of the same kind of item |
| Home | 303144976 BI PROHEAT PET TURBO NWD | $0.01 | below range | $30.00 | median price of its category |
| Home | 304334359 Dyson Dy V6 Cordfree Origin Display | $0.01 | below range | $30.00 | median price of its category |
| Home | 306567595 LA500 DISPLAY | $0.01 | below range | $30.00 | median price of its category |
| Home | 307025618 Oster Personal Blendr Display | $0.01 | below range | $17.96 | median price of its category |
| Home | 307461311 Hamilton Beach Hb 4 Slice Toaster Oven Red Display | $0.01 | below range | $49.53 | comparable item: Hamilton Beach Hb 6 Slice Toaster Oven |
| Home | 307647771 Soda Stream Play Kit Display Black | $0.01 | below range | $16.34 | median price of the same kind of item |
| Home | 307796703 Kitchenaid 12cup Coffeemaker Display | $0.01 | below range | $25.94 | comparable item: Proctor Silex 48574Y 12 Cup Coffeemaker |
| Home | 309050064 Bunn 10 Cup Coffeemaker Display | $0.01 | below range | $25.94 | comparable item: Proctor Silex 48574Y 12 Cup Coffeemaker |
| Home | 309449019 Dyson Dc33 Display | $0.01 | below range | $30.00 | median price of its category |
| Home | 309739872 DSPHV370WMP | $0.01 | below range | $30.00 | median price of its category |
| Home | 311291200 DSPSS400WM | $0.01 | below range | $17.96 | median price of its category |
| Home | 312439663 Hoover Hv Impulse Stick Vac Display | $0.01 | below range | $65.99 | comparable item: Hoover Presto Stick Vac, BH20095 |
| Home | 313571155 Bissell Bi Powerforce Compact Nwd | $0.01 | below range | $41.52 | comparable item: PowerForce Compact |
| Home | 313595039 Frigidaire Display Frig 1.6 Ss Mwo | $0.01 | below range | $13.43 | comparable item: Hamilton Beach 1.1 MWO SS DISPLAY |
| Home | 313894488 Mr Coffee 3qt Ice Teamakr Display | $0.01 | below range | $18.88 | median price of the same kind of item |
| Home | 314059018 RugDoctor Deep Carpet Cleaner | $0.01 | below range | $19.97 | comparable item: RugDoctor Oxy-Stem Carpet Cleaner, 60 Oz. |
| Home | 314798522 Oster Os Duraceramic Griddle Display | $0.01 | below range | $37.11 | comparable item: Oster DuraCeramic Griddle |
| Home | 315330010 Lime Crime 4 foot empty replacement tray | $0.01 | below range | $30.00 | median price of its category |
| Home | 319515719 SHARK STEAM SCRUB DISPLAY | $0.01 | below range | $45.10 | comparable item: Shark S3101 Steam Mop |
| Home | 321765920 SB3651-E6 POP | $0.01 | below range | $19.88 | median price of the same kind of item |
| Home | 323848619 Black & Decker Bd 8cup Food Processor Display | $0.01 | below range | $46.97 | comparable item: Black & Decker Bd 8 Cup Food Processor |
| Home | 327328157 Display Oster Blender 12sp | $0.01 | below range | $7.79 | comparable item: Blender Display |
| Home | 331553518 Cuisinart 4sl Toaster Display | $0.01 | below range | $37.34 | median price of the same kind of item |
| Home | 331980239 Ninja Coffee Maker Display Ss Carafe | $0.01 | below range | $29.71 | comparable item: Coleman Carafe Propane Ss/coffee Maker P |
| Home | 332425027 Hamilton Beach Hb 6qt Probe Display | $0.01 | below range | $48.99 | comparable item: Hamilton Beach 33969 6 qt. Meat Probe Slow Cooker |
| Home | 332876335 Ninja Blender W/cup Display | $0.01 | below range | $7.79 | comparable item: Blender Display |
| Home | 334539314 Oster Classic Blender Wht Display | $0.01 | below range | $79.98 | comparable item: Classic 3-Speed Oster® Blender |
| Home | 336582368 Cuisinart Stand Mixer Red Display | $0.01 | below range | $69.94 | median price of the same kind of item |
| Home | 337864027 Presto 3.5l Deepfry Display | $0.01 | below range | $30.00 | median price of its category |
| Home | 340396068 Brim Mainstays 2 Sl Toaster Non-working Disp | $0.01 | below range | $37.34 | median price of the same kind of item |
| Home | 345324864 Bissell Powerlifter Rewind Display | $0.01 | below range | $88.00 | comparable item: Bissell Powerlifter Rewind, 1413 |
| Home | 345488092 Shark Ion Force Corded Display | $0.01 | below range | $30.00 | median price of its category |
| Home | 345583386 BlendJet2 Display- Walmart | $0.01 | below range | $17.96 | median price of its category |
| Home | 346013608 Oster Dfl Convection Oven Display | $0.01 | below range | $17.96 | median price of its category |
| Home | 349360641 Oster Os 12 Speed Blender W/fp Display | $0.01 | below range | $69.29 | comparable item: Oster 2 Speed Blender |
| Home | 349934192 Hamilton Beach Hb Digital Kettle Display | $0.01 | below range | $11.95 | comparable item: Hamilton Beach Hb Digital Microwave |
| Home | 349942383 Farberware Fp3000fbs Non-working Display | $0.01 | below range | $17.96 | median price of its category |
| Home | 353666093 Black & Decker B&d Fp1700b Non-working Display Sample | $0.01 | below range | $17.96 | median price of its category |
| Home | 353944336 Hoover Display Hvr Dual Power Max | $0.01 | below range | $30.00 | median price of its category |
| Home | 355152954 Services Power Liftway Display | $0.01 | below range | $30.00 | median price of its category |
| Home | 355884930 Hamilton Beach Hb 1.1 Mwo | $0.01 | below range | $13.43 | comparable item: HB 1.1 MWO BSS DISPLAY |
| Home | 356965855 Pure One Display | $0.01 | below range | $30.00 | median price of its category |
| Home | 357084582 Crock-Pot display 4.5 hinged Blk Pr | $0.01 | below range | $37.99 | median price of the same kind of item |
| Home | 357338320 Hamilton Beach Hb Pw Non Working Display | $0.01 | below range | $13.43 | comparable item: HB 1.1 MWO WSS DISPLAY |
| Home | 357486600 Crock-pot Cp Hook Up 2qt Round Display | $0.01 | below range | $50.83 | comparable item: Crock-Pot Hook Up SCCPMD1-CP - Slow cooker - 2 qt  |
| Home | 359710809 Oster Display 4sl Ss Tstr | $0.01 | below range | $29.92 | comparable item: Oster 2sl Ss Design For Life Toaster |
| Home | 361997669 Hamilton Beach Hb 2 In 1 Oven Display | $0.01 | below range | $13.43 | comparable item: HB 1.1 MWO WSS DISPLAY |
| Home | 362167420 Galanz 0.7 Retro Blue Mwo Display Sample | $0.01 | below range | $20.70 | median price of its category |
| Home | 362956445 Magic Bullet Nutribullet 600 Blender Display | $0.01 | below range | $7.79 | comparable item: Blender Display |
| Home | 364659213 Bissell Powerlifter Swivelrewind Nwd | $0.01 | below range | $85.53 | comparable item: PowerLifter Pet |
| Home | 365212489 Magic Bullet Display | $0.01 | below range | $16.30 | comparable item: MAINSTAYS 1.1 MWO DISPLAY |
| Home | 369141527 bubly Towel | $0.01 | below range | $23.99 | median price of the same kind of item |
| Home | 369572515 Hamilton Beach Display For Hb Sodastation | $0.01 | below range | $13.43 | comparable item: HB 1.1 MWO WSS DISPLAY |
| Home | 372000611 Hoover Display Dufh51200 For D/p Pro Cw | $0.01 | below range | $30.00 | median price of its category |
| Home | 374950780 B 2SL TOASTER DISPLY | $0.01 | below range | $37.34 | median price of the same kind of item |
| Home | 375652339 Samsung 1.9 Display | $0.01 | below range | $16.30 | comparable item: MAINSTAYS 1.1 MWO DISPLAY |
| Home | 377697410 NWD_2WCATGRAPHKIT_21 | $0.01 | below range | $30.00 | median price of its category |
| Home | 379453439 Powerxl Vortex Airfryer Plus 7qt Displa | $0.01 | below range | $17.96 | median price of its category |
| Home | 380076131 Instant Pot Duo 6Qt Display | $0.01 | below range | $79.00 | comparable item: Instant Pot Duo 6qt Copper Ss |
| Home | 380549503 Espressotoria Caprista Display White | $0.01 | below range | $99.00 | comparable item: Espressotoria Caprista White Espresso Coffee Pod M |
| Home | 381357526 Ninja 3-in-1 Cook System Dsp Acry Only | $0.01 | below range | $17.96 | median price of its category |
| Home | 382299747 Oster Party Jar Blendr W/ss Cup Display | $0.01 | below range | $17.96 | median price of its category |
| Home | 382394817 Hamilton Beach Hb Single Serve Blender Grey Display | $0.01 | below range | $14.88 | comparable item: Hamilton Beach Single-Serve Blender |
| Home | 386284975 DSPHZ600WMP | $0.01 | below range | $30.00 | median price of its category |
| Home | 386981665 Services Sh Stm Pkt | $0.01 | below range | $30.00 | median price of its category |
| Home | 387627698 BD QUIET BLENDER WITH PERSONAL JAR DISPLAY | $0.01 | below range | $34.00 | median price of the same kind of item |
| Home | 388498947 Kitchenaid Kitchen Aid Stand Mixer Black Display | $0.01 | below range | $69.94 | median price of the same kind of item |
| Home | 388534288 Hoover High Performance Bagless Upright Display | $0.01 | below range | $12.50 | comparable item: Hoover WindTunnel 3 High Performance Upright Pet V |
| Home | 389454447 Black & Decker Digital Extra-wide Toaster Oven, Gray | $0.01 | below range | $86.87 | comparable item: Black + Decker Extra-Wide Toaster Oven Stainless S |
| Home | 389570223 Jack Lalanne Power Cooker Display 8qt | $0.01 | below range | $14.50 | comparable item: Essentials 6Qt 3-in-1 Multi Cooker Display |
| Home | 389987258 Dirt Devil Power Max Pet Display | $0.01 | below range | $90.80 | comparable item: Dirt Devil Power Max Pet Upright Vacuum Cleaner, U |
| Home | 391399679 Mr Coffee 5 Cup Coffeemkr Display | $0.01 | below range | $54.98 | comparable item: Mr. Coffee 5 Cup Coffee Maker |
| Home | 393195730 Hoover Display Hvr Air Lift Upright Duuh72510 | $0.01 | below range | $78.55 | comparable item: Restored Hoover Air Lift Bagless Upright Vacuum, U |
| Home | 393362106 Oster Food Processor Ds Odfl | $0.01 | below range | $69.00 | comparable item: Oster FPSTFP4255 Food Processor |
| Home | 397133700 Jack Lalanne Power Air Fryer Non Working Display | $0.01 | below range | $79.00 | comparable item: Jack Lalanne 3.4 Quart Power Air Fryer |
| Home | 399071797 Keurig Kold Drinkmaker Display | $0.01 | below range | $4.98 | comparable item: Keurig® KOLD™ Fanta® 8 oz, 4/pack |
| Home | 399127500 Mr Coffee 12c Prog Coffee Maker Display | $0.01 | below range | $44.99 | comparable item: Mr. Coffee Coffee Maker |
| Home | 399943910 DSPSS350WM | $0.01 | below range | $17.96 | median price of its category |
| Home | 400268163 Bella Panini Maker Display | $0.01 | below range | $31.49 | comparable item: Bella Panini Maker |
| Home | 400767049 Presto Frydaddy Elite Display | $0.01 | below range | $17.96 | median price of its category |
| Home | 401765242 Mr. Coffee Optimal Brew Plexi Display | $0.01 | below range | $15.37 | median price of the same kind of item |
| Home | 402489631 Irobot E6 Robot Display | $0.01 | below range | $30.00 | median price of its category |
| Home | 405381226 Bissell Powerlifter Ion Pet Nwd | $0.01 | below range | $85.53 | comparable item: PowerLifter Pet |
| Home | 408069019 Black & Decker Bd 2in1 Stick Vac Display | $0.01 | below range | $49.86 | comparable item: Black & Decker 18V Dustbuster Hand Vac |
| Home | 409624878 Shark Ion Robot Display | $0.01 | below range | $64.94 | comparable item: Shark ION Robot® Series Replenishment Kit |
| Home | 410561891 Instant Pot 8qt Display | $0.01 | below range | $14.50 | comparable item: Essentials 6Qt 3-in-1 Multi Cooker Display |
| Home | 412310296 Galanz Ga Digital Microwave | $0.01 | below range | $75.91 | comparable item: Hamilton Beach Digital Microwave Oven |
| Home | 412397772 Bissell Smartclean Robot Nwd | $0.01 | below range | $30.00 | median price of its category |
| Home | 413081263 Oster Double Flip Waffle Red Display | $0.01 | below range | $49.96 | comparable item: Oster Double Flip Red Waffle Maker |
| Home | 413459083 Display Hoover Air Cordless Upright | $0.01 | below range | $1.00 | comparable item: Innova Upright Display |
| Home | 413540224 Black & Decker B&d 4 Slice, 2 Knob, Black Oven Display | $0.01 | below range | $42.00 | comparable item: Black & Decker 4-Slice Toaster Oven |
| Home | 413642000 Black & Decker Bd Quiet Single Serve Blender Display | $0.01 | below range | $34.00 | median price of the same kind of item |
| Home | 415096684 Bissell Display | $0.01 | below range | $12.50 | comparable item: Display Basket |
| Home | 417202019 Oster Os Versa Blender Display | $0.01 | below range | $7.79 | comparable item: Blender Display |
| Home | 419007532 Black & Decker Bd 12cup Coffeemkr Wht Display | $0.01 | below range | $12.66 | comparable item: Black & Decker Bd Jar 5cup Replacement |
| Home | 419284105 Rowenta Rw Iron Prom Dsp | $0.01 | below range | $1.00 | comparable item: New Display RW Ultimate Iron |
| Home | 420006123 Bissell Powerlifter Swivel Pet Nwd | $0.01 | below range | $85.53 | comparable item: PowerLifter Pet |
| Home | 420192048 Instant Pot 6qt Air Fryer Display | $0.01 | below range | $68.76 | median price of the same kind of item |
| Home | 420545802 DSPCFP300WMP | $0.01 | below range | $30.00 | median price of its category |
| Home | 421569530 Shark Display | $0.01 | below range | $12.50 | comparable item: Display Basket |
| Home | 421623954 BISSELL POWERFRESH NWD | $0.01 | below range | $1.00 | comparable item: BISSELL CROSSWAVE HF3 NWD |
| Home | 422864881 DSPOL500 | $0.01 | below range | $17.96 | median price of its category |
| Home | 426382385 Black & Decker Bd 6slice 12" Oven Display | $0.01 | below range | $42.00 | comparable item: Black & Decker 4-Slice Toaster Oven |
| Home | 427670440 Black & Decker B&d 2sl Blk Display | $0.01 | below range | $0.98 | comparable item: Black + Decker Quiet Blender Display |
| Home | 430880868 George Foreman Gf Grp2841r Non-working Display Sample | $0.01 | below range | $19.68 | median price of its category |
| Home | 431137927 Medelco Café Brew Pour Over Display | $0.01 | below range | $17.96 | median price of its category |
| Home | 431410533 Hoover Powerdash Portable Display | $0.01 | below range | $30.00 | median price of its category |
| Home | 431744881 Ninja Food Processor Display | $0.01 | below range | $99.00 | comparable item: Hamilton Beach 70595 Food Processor |
| Home | 431837235 Hamilton Beach Disply | $0.01 | below range | $17.96 | median price of its category |
| Home | 432017770 Yukon Charlies Tray For Max Security Modular | $0.01 | below range | $17.96 | median price of its category |
| Home | 433823298 Bissell Proheat Advanced Display | $0.01 | below range | $30.00 | median price of its category |
| Home | 434899776 Cuisinart 2sl Toaster Display | $0.01 | below range | $37.34 | median price of the same kind of item |
| Home | 434995298 Mainstays 4-Slice Black Toaster Oven | $0.01 | below range | $23.42 | comparable item: Mainstays 1000 W 4-Slice Black Toaster Oven |
| Home | 435253201 Memorex Display - Nes Vertuoplus Gray | $0.01 | below range | $17.96 | median price of its category |
| Home | 435978776 Hamilton Beach Hb 2sl Modern Chrome Toaster Display | $0.01 | below range | $42.10 | comparable item: Hamilton Beach Modern Chrome 2 Slice Toaster, 2279 |
| Home | 436174611 Instant Multicooker Disp | $0.01 | below range | $17.96 | median price of its category |
| Home | 436479721 Dirt Devil Display Dd Steam & Spray Mop | $0.01 | below range | $59.00 | comparable item: Dirt Devil Quick Clean Spray & Steam Mop, PD11030U |
| Home | 439198590 BLACK+DECKER 6 Cup Rice Cooker Display | $0.01 | below range | $63.99 | comparable item: Cuckoo 12Cup Rice Cooker Display |
| Home | 441362223 Black & Decker B&d Oven Blk Display | $0.01 | below range | $58.82 | comparable item: Black & Decker Toaster Oven |
| Home | 441547337 Ecovacs Ozmo U2SE Display | $0.01 | below range | $30.00 | median price of its category |
| Home | 446952512 BEAUTIFUL 8QT SLOW COOKER NON-WORKING DISPLAY | $0.01 | below range | $9.82 | comparable item: Pioneer Woman Speckle Design Slow Cooker, Non-Work |
| Home | 448177701 Black & Decker Bd 12 Cup Thermal Coffee Maker Display | $0.01 | below range | $74.99 | comparable item: Black & Decker 8-Cup Thermal Coffee Maker |
| Home | 449045645 BLACK+DECKER Flex 2-in-1 Stick Vacuum | $0.01 | below range | $21.44 | comparable item: BISSELL 3-in-1 Stick Vacuum |
| Home | 450716660 SHARK VAC DISPLAY | $0.01 | below range | $42.89 | comparable item: 12 GAL DISPLAY VAC |
| Home | 450846863 DSPQB3000SSWM | $0.01 | below range | $17.96 | median price of its category |
| Home | 451511752 Instant Pot Duo 8Qt Display | $0.01 | below range | $79.00 | comparable item: Instant Pot Duo 6qt Copper Ss |
| Home | 455444369 Shark Sh Rocket Cordless Display | $0.01 | below range | $30.00 | median price of its category |
| Home | 455451588 Farberware Battery Blender Display | $0.01 | below range | $7.79 | comparable item: Blender Display |
| Home | 456344040 Mr. Coffee Mc 12c Cfemkr Wh Display | $0.01 | below range | $15.37 | median price of the same kind of item |
| Home | 457088816 Beautiful 6qt Air Fryer WHITE NON-WORKING DISPLAY | $0.01 | below range | $68.76 | median price of the same kind of item |
| Home | 457591368 Ninja Blender W/cup Display | $0.01 | below range | $7.79 | comparable item: Blender Display |
| Home | 458331151 Instant Pot Viva 6qt Display | $0.01 | below range | $14.50 | comparable item: Essentials 6Qt 3-in-1 Multi Cooker Display |
| Home | 464678017 Shark Freestyle Crdlss Stick Vac Dsp | $0.01 | below range | $49.86 | comparable item: Shark Bagless Stick Vac |
| Home | 468634919 Iced Coffee Maker Black Display | $0.01 | below range | $49.00 | comparable item: Mr. Coffee TFTX85 - Coffee maker - black |
| Home | 468820817 Nutribullet Full-Size Blender Display - Matte Black | $0.01 | below range | $67.74 | comparable item: nutribullet® Full Size 56 oz. Blender 1000 Watt, M |
| Home | 469220667 CO2 Wire Rack 48ct | $0.01 | below range | $59.55 | comparable item: Foreside Home and Garden Farmhouse Wire Rack |
| Home | 470653546 Ninja Xl Oven Dsply | $0.01 | below range | $17.96 | median price of its category |
| Home | 471078632 Conair® Turbo ExtremeSteam® — Steam & Iron 2-IN-1 With Turbo Model GS1 | $0.01 | below range | $19.88 | median price of the same kind of item |
| Home | 472126235 Hamilton Beach Ham Beach Immersion Blender Blk Display | $0.01 | below range | $7.79 | comparable item: Blender Display |
| Home | 472295026 Jack Lalanne Juicer Display | $0.01 | below range | $11.80 | comparable item: Design Guild 14 oz. Juicer |
| Home | 474886404 Black & Decker 4 Slice, 9" Pizza Toaster Oven Ss Dis | $0.01 | below range | $42.00 | comparable item: Black & Decker 4-Slice Toaster Oven |
| Home | 476871489 Services Ss Hf Display | $0.01 | below range | $30.00 | median price of its category |
| Home | 477541151 BI VACUUM ACCESSORY DISPLAY | $0.01 | below range | $40.11 | median price of the same kind of item |
| Home | 477919873 Hamilton Beach Hb Smoothie Blender Display | $0.01 | below range | $7.79 | comparable item: Blender Display |
| Home | 480317470 Hamilton Beach 10 Spd Blender Display | $0.01 | below range | $7.79 | comparable item: Blender Display |
| Home | 480484404 Hamilton Beach Dual Bsm | $0.01 | below range | $30.00 | median price of its category |
| Home | 484331348 Mc 10c Coffeemkr Display | $0.01 | below range | $0.98 | comparable item: Mc 5cup Coffeemkr Dp |
| Home | 489991377 Presto Deep Fryer Display | $0.01 | below range | $2.84 | comparable item: Farberware Deep Fryer Display |
| Home | 491939676 Hamilton Beach Hb 12c Prgm Coffee Maker Display | $0.01 | below range | $68.00 | comparable item: HB TRIO COFFEE MAKER |
| Home | 493064118 Bunn Speed Brew Csb2 10 Cup Coffee Displ | $0.01 | below range | $16.07 | comparable item: BUNN 42683 8-Cup Glass Carafe for Phase Brew HG Ho |
| Home | 496130315 nutriBullet® Smart Touch Blender™ 1400W DISPLAY | $0.01 | below range | $7.79 | comparable item: Blender Display |
| Home | 496293267 Pure One S11 Spartan NWD - Final | $0.01 | below range | $30.00 | median price of its category |
| Home | 498151727 Hamilton Beach Display For Hb 2slice Toaster | $0.01 | below range | $49.53 | comparable item: Hamilton Beach Hb 6 Slice Toaster Oven |
| Home | 498297808 Frigidaire Display Frig 1.1 Cu. | $0.01 | below range | $17.96 | median price of its category |
| Home | 499712372 Neato Vacuum Display | $0.01 | below range | $10.99 | comparable item: MagicBag VACUUM |
| Home | 499714086 HART Brushless Stick Vacuum Display | $0.01 | below range | $21.44 | comparable item: BISSELL 3-in-1 Stick Vacuum |
| Home | 500995790 Shark Display | $0.01 | below range | $12.50 | comparable item: Display Basket |
| Home | 501812817 Presto Big Kettle Display | $0.01 | below range | $48.59 | comparable item: Presto Big Kettle 2.75 Qt. Multi-Cooker/Steamer 06 |
| Home | 504348868 DPLY SLED KEUR BRWR K-SLIM DISPLAY | $0.01 | below range | $0.98 | comparable item: DPLY SLED KEUR BRWR K- CAFÉ DISPLAY |
| Home | 507997499 Hamilton Beach Fullsize Iron Display | $0.01 | below range | $21.91 | comparable item: Hamilton Beach Steam Iron 14672 |
| Home | 509378810 Oster Display Toaster 2 Slice Red | $0.01 | below range | $40.92 | comparable item: Oster 2-Slice Toaster, Metallic Red |
| Home | 509392833 Mr Coffee 12c Coffee Maker Wh Dis | $0.01 | below range | $44.99 | comparable item: Mr. Coffee Coffee Maker |
| Home | 511308611 Kitchenaid Deluxe Stand Mixer Blue Dis | $0.01 | below range | $69.94 | median price of the same kind of item |
| Home | 512880545 DSPBN800 | $0.01 | below range | $17.96 | median price of its category |
| Home | 513112663 Farberware 4.7qt Stand Mixer Display | $0.01 | below range | $69.94 | median price of the same kind of item |
| Home | 514775243 Mr Coffee 12c Coffee Maker Dis | $0.01 | below range | $44.99 | comparable item: Mr. Coffee Coffee Maker |
| Home | 515235324 Hamilton Beach Hb 2 Slice Digital Toaster Display | $0.01 | below range | $53.00 | comparable item: Hamilton Beach 2 Slice Modern Toaster with Digital |
| Home | 516652590 Presto Dehydrator Display | $0.01 | below range | $63.70 | comparable item: Presto Food Dehydrator |
| Home | 522111593 Mr Coffee Burmill Grndr Display | $0.01 | below range | $18.88 | median price of the same kind of item |
| Home | 523379248 Emerson 1.2 Mwo Display | $0.01 | below range | $16.30 | comparable item: MAINSTAYS 1.1 MWO DISPLAY |
| Home | 524765073 Hoover Onepwr Evolve Display | $0.01 | below range | $30.00 | median price of its category |
| Home | 527183177 Delonghi Nespresso Vertuo Plus Black Display | $0.01 | below range | $17.96 | median price of its category |
| Home | 528167796 Bissell Display | $0.01 | below range | $12.50 | comparable item: Display Basket |
| Home | 530795079 Beautiful White 6qt Slow Cooker NON-WORKING DISPLAY | $0.01 | below range | $24.98 | comparable item: Beautiful by Drew Barrymore 4 Qt Slow Cooker, Touc |
| Home | 532525359 Hoover Display Hvr Steamscrub Mop Duwh20440 | $0.01 | below range | $49.58 | median price of the same kind of item |
| Home | 538456938 Mr Coffee Espresso Red Display | $0.01 | below range | $5.98 | comparable item: GSI 4 oz Espresso Cup-Red |
| Home | 539597757 Display Rowenta Ultimate DW80 Iron | $0.01 | below range | $1.00 | comparable item: New Display RW Ultimate Iron |
| Home | 539662127 Hamilton Beach Hb Flexbrew With Hot Water Display | $0.01 | below range | $13.43 | comparable item: HB 1.1 MWO BSS DISPLAY |
| Home | 543466274 Hamilton Beach Hb Glass Jar Blender Chrome Display | $0.01 | below range | $7.79 | comparable item: Blender Display |
| Home | 551119918 Magic Bullet Nutribullet 600 Blender Display | $0.01 | below range | $7.79 | comparable item: Blender Display |
| Home | 551976003 Shark Sh Self Empty Rbt Display | $0.01 | below range | $30.00 | median price of its category |
| Home | 553518204 Magic Bullet Nutribullet 900 Blender Display | $0.01 | below range | $7.79 | comparable item: Blender Display |
| Home | 553652709 Jack Lalanne Power Air Fryer 360 Plus Dummy Display | $0.01 | below range | $79.00 | comparable item: Jack Lalanne 3.4 Quart Power Air Fryer |
| Home | 555083877 Presto Cooldaddy Df Display | $0.01 | below range | $30.00 | median price of its category |
| Home | 558801688 Hamilton Beach Hb Double Breakfast Sandwich Display | $0.01 | below range | $13.43 | comparable item: HB 1.1 MWO BSS DISPLAY |
| Home | 559989410 Bissell Display | $0.01 | below range | $12.50 | comparable item: Display Basket |
| Home | 561236883 Hamilton Beach Dsp Expert Toast | $0.01 | below range | $17.96 | median price of its category |
| Home | 563065148 NV130 SPRING DISPLAY | $0.01 | below range | $30.00 | median price of its category |
| Home | 569610708 Puffy Tray Liner, 4.25 Oz. | $0.01 | below range | $30.00 | median price of its category |
| Home | 571913674 Mr. Coffee 14-Cup Coffeemaker Display | $0.01 | below range | $39.87 | comparable item: Mr. Coffee 12-Cup Coffeemaker, 12 5/8"H x 11 13/16 |
| Home | 572239889 BISSELL CROSSWAVE CORDLESS NWD | $0.01 | below range | $1.00 | comparable item: BISSELL CrossWave HydroSteam NWD 3632 |
| Home | 573009626 HART Stick Vacuum Display | $0.01 | below range | $21.44 | comparable item: BISSELL 3-in-1 Stick Vacuum |
| Home | 573362089 Hoover Dual Power Max Pet Display | $0.01 | below range | $30.00 | median price of its category |
| Home | 575544875 Hamilton Beach Hb No Mess Waffle Display | $0.01 | below range | $13.43 | comparable item: HB 1.1 MWO BSS DISPLAY |
| Home | 575604193 Black & Decker B & D Can Opener, Smp, Black Display | $0.01 | below range | $19.00 | comparable item: Black & Decker Can Opener |
| Home | 575895840 Instant Pot 6qt Viva Display | $0.01 | below range | $14.50 | comparable item: Essentials 6Qt 3-in-1 Multi Cooker Display |
| Home | 576566929 HART 20V High Capacity Cordless Stick Vacuum NWD | $0.01 | below range | $51.47 | comparable item: Eureka Cordless 2-in-1 Stick Vacuum, 95A |
| Home | 578320804 Black & Decker B&d Rice Display | $0.01 | below range | $32.89 | comparable item: Black & Decker 14-Cup Rice Cooker |
| Home | 583204601 Black & Decker B&d Je2200b Non-working Display Sample | $0.01 | below range | $17.96 | median price of its category |
| Home | 584065119 DSPIX140H | $0.01 | below range | $30.00 | median price of its category |
| Home | 584750517 Presto Digital Dehydrator Display | $0.01 | below range | $95.14 | comparable item: Presto Dehydro Digital Electric Food Dehydrator |
| Home | 585025428 Black & Decker B&d 2sl Red Display | $0.01 | below range | $17.96 | median price of its category |
| Home | 586924809 Black & Decker Bd Easy Dial 12 Cup Coffee Maker Display | $0.01 | below range | $51.62 | comparable item: Black & Decker 8 Cup Black Easy Coffee Maker |
| Home | 589310242 Hamilton Beach Hb Bsm Display | $0.01 | below range | $13.43 | comparable item: HB 1.1 MWO WSS DISPLAY |
| Home | 590809559 Hamilton Beach Hb 1.1 Mwo | $0.01 | below range | $13.43 | comparable item: HB 1.1 MWO BSS DISPLAY |
| Home | 591043629 Dsp Shark Rocket Deluxe Pro Vac | $0.01 | below range | $30.00 | median price of its category |
| Home | 591311586 GOURMIA Grind & Brew Display | $0.01 | below range | $79.99 | comparable item: Gourmia Automatic Grind and Brew Coffee Maker |
| Home | 594826717 Black & Decker Cm5000b Non-working | $0.01 | below range | $49.88 | comparable item: Black & Decker CM5050 Coffemaker |
| Home | 596102641 SAMSUNG DISPLAY Jet Cordless Stick Vacuum | $0.01 | below range | $51.47 | comparable item: Eureka Cordless 2-in-1 Stick Vacuum, 95A |
| Home | 596582271 Hoover Fusion Stick Vacuum Display | $0.01 | below range | $79.99 | comparable item: Hoover Flair Stick Vacuum With Powered N |
| Home | 601005642 Bissell Spotbot Display | $0.01 | below range | $30.00 | median price of its category |
| Home | 601211825 Mr Coffee 12 Cup Switch Black Display | $0.01 | below range | $30.00 | comparable item: Mr Coffee 12 Cup Switch Black Coffee Maker |
| Home | 601779136 Oster Dfl Xl Toaster Oven Display | $0.01 | below range | $52.86 | comparable item: MS XL TOASTER OVEN |
| Home | 602108945 BI POWERLIFTER PET LIFT-OFF NWD | $0.01 | below range | $85.53 | comparable item: PowerLifter Pet |
| Home | 603229976 Shark Sh Vacmop Robot Nwd | $0.01 | below range | $7.98 | comparable item: Shark VACMOP |
| Home | 603369704 Hoover Floormate Display | $0.01 | below range | $30.00 | median price of its category |
| Home | 605630155 Mr. Coffee 12cup Prg Coffee Maker Disply | $0.01 | below range | $54.98 | comparable item: Mr. Coffee 5 Cup Coffee Maker |
| Home | 606148914 Mr. Coffee® 12-Cup Programmable Coffee Maker with Strong Brew Selector | $0.01 | below range | $29.99 | comparable item: Mr. Coffee 12 Cup Programmable Coffee Maker with S |
| Home | 606207007 Instant Pot Duo80 Nwd | $0.01 | below range | $24.99 | median price of the same kind of item |
| Home | 606510215 HART Pro Upright Vacuum Display | $0.01 | below range | $40.11 | median price of the same kind of item |
| Home | 609189821 Emerils Emeril Lagasse Pressurecooker8qt Display | $0.01 | below range | $48.26 | comparable item: Emeril Lagasse 2qt Tri-Ply Sauce Pan |
| Home | 610445488 Hamilton Beach Hb Panini Display | $0.01 | below range | $30.00 | median price of its category |
| Home | 616571889 HART Hand Vacuum Display | $0.01 | below range | $18.18 | comparable item: HART 20V Hand Vacuum, HPHV01 |
| Home | 617087743 Mr Coffee Single Serve Brewer Display | $0.01 | below range | $68.77 | comparable item: Mr. Coffee Single Serve Red Coffee Brewer Machine |
| Home | 617335488 Mr. Coffee Mc Glass Ice Tea Maker Display | $0.01 | below range | $23.89 | comparable item: Mr Coffee Ice Tea Maker - Lime |
| Home | 617977106 George Foreman Grill Nw Dis | $0.01 | below range | $39.11 | comparable item: George Foreman 80'' Grill |
| Home | 620416009 BISSELL ProHeat 2X Revolution Pet NWD | $0.01 | below range | $0.98 | comparable item: Pet Hair Eraser DualBrush NWD |
| Home | 621032650 Black+decker Smartech Robot Vac Display | $0.01 | below range | $30.00 | median price of its category |
| Home | 622119494 Hoover Display Hvr Dual Power | $0.01 | below range | $30.00 | median price of its category |
| Home | 625723617 Ninja U Auto Iq Blender Display | $0.01 | below range | $89.00 | comparable item: Ninja Auto IQ Single Serve Blender |
| Home | 626914574 Mr. Coffee Mc 12cup Programmable Plexi Display | $0.01 | below range | $34.00 | comparable item: Mr. Coffee 12-cup Programmable Coffeemak |
| Home | 627944922 Dyson Disp | $0.01 | below range | $30.00 | median price of its category |
| Home | 627971275 Mr. Coffee 12-Cup Programmable Red Coffee Maker | $0.01 | below range | $39.22 | comparable item: Mr. Coffee 12 Cup Programmable Red Coffee Maker |
| Home | 629074747 Presto Fountain Popper Display | $0.01 | below range | $37.00 | comparable item: Presto Electric Hot Air Fountain Popper |
| Home | 632113508 Instant Pot Duo Mini 7-in-1 - Multi cooker - 3 qt - 700 W | $0.01 | below range | $50.00 | comparable item: Instant Pot DUO60 6 Qt 7-in-1 Multi-Use Programmab |
| Home | 638551525 Better Homes & Gardens Display Better Homes & Gardens Ellis Shutter Ca | $0.01 | below range | $38.23 | median price of the same kind of item |
| Home | 638700995 Oster Werrington Stainless Steel Cutlery Set, 12 Piece | $0.01 | below range | $29.84 | comparable item: Oster 6 Piece Black Stainless Steel Cutlery Set |
| Home | 639130485 Magic Bullet Display | $0.01 | below range | $16.30 | comparable item: MAINSTAYS 1.1 MWO DISPLAY |
| Home | 641685101 Ninja Product Display | $0.01 | below range | $15.38 | comparable item: American Standard Product 047194-0070A |
| Home | 645466074 Me Turbo Convection Oven - Ds | $0.01 | below range | $17.96 | median price of its category |
| Home | 646516518 Black & Decker B+d 12sp Fusion Blade Ss Blender Display | $0.01 | below range | $34.00 | median price of the same kind of item |
| Home | 647336827 Jack Lalanne Multi Cooker Display | $0.01 | below range | $17.96 | median price of its category |
| Home | 650079908 Black & Decker Bd Airswivel Lite Display | $0.01 | below range | $40.12 | comparable item: Black & Decker B D Airswivel Lite |
| Home | 650118461 Instant Pot Duo60 Nwd | $0.01 | below range | $24.99 | median price of the same kind of item |
| Home | 650425794 Instant Pot Duo 3Qt Display | $0.01 | below range | $79.00 | comparable item: Instant Pot Duo 6qt Copper Ss |
| Home | 652732947 B 14C COFFEE DISPLAY | $0.01 | below range | $38.98 | comparable item: BonJour Coffee - 2 Pack |
| Home | 652893109 Bella Waffle Maker Display | $0.01 | below range | $26.01 | comparable item: Bella Orangeflip Waffle Maker |
| Home | 654261866 Tineco Pure One S11 Spartan NWD | $0.01 | below range | $30.00 | median price of its category |
| Home | 654489696 Mr. Coffee 3-in-1 Frappe Frozen Coffeemaker Display | $0.01 | below range | $0.98 | comparable item: 12V FROZEN DISPLAY |
| Home | 655199002 Hamilton Beach Hb Glass Jar Blender Display Red | $0.01 | below range | $7.79 | comparable item: Blender Display |
| Home | 658722427 Aroma Ar 20c Ss Display | $0.01 | below range | $13.43 | comparable item: Hamilton Beach 1.1 MWO SS DISPLAY |
| Home | 659136575 Hoover Elite Rewind Plus Display | $0.01 | below range | $20.61 | comparable item: Restored Hoover UH71200 Elite Rewind Plus Upright  |
| Home | 660302682 Mr Coffee 12c Speed Brew Red Display | $0.01 | below range | $15.37 | median price of the same kind of item |
| Home | 661069550 Icoffee Davinci Coffee Maker Display | $0.01 | below range | $53.65 | comparable item: Hamilton Beach 44559 Coffee Maker |
| Home | 661962116 Mr Coffee 12c Coffee Maker Bk Dis | $0.01 | below range | $44.99 | comparable item: Mr. Coffee Coffee Maker |
| Home | 664353479 Rowenta Rw Iron Perm Dsp | $0.01 | below range | $9.18 | median price of the same kind of item |
| Home | 677447185 Oster Classic Plus Blender Display | $0.01 | below range | $79.98 | comparable item: Classic 3-Speed Oster® Blender |
| Home | 679964260 Ninja Air Grill Display | $0.01 | below range | $35.93 | median price of the same kind of item |
| Home | 680732209 Services Fusion Juicer Display | $0.01 | below range | $22.44 | median price of the same kind of item |
| Home | 684063061 Frigidaire Display Frig 1.4 Black Ss Mwo | $0.01 | below range | $46.80 | comparable item: MAINSTAYS 2.2 MWO BLACK DISPLAY |
| Home | 684727844 Ninja Steam Oven Display | $0.01 | below range | $17.96 | median price of its category |
| Home | 684748961 Hamilton Beach Hb Xl Oven Display | $0.01 | below range | $13.43 | comparable item: HB 1.1 MWO WSS DISPLAY |
| Home | 685147654 Bissell Bi Jetscrub Pet Nwd | $0.01 | below range | $0.98 | comparable item: Pet Hair Eraser DualBrush NWD |
| Home | 687323371 NutriBullet Juicer™ DISPLAY | $0.01 | below range | $11.80 | comparable item: Design Guild 14 oz. Juicer |
| Home | 687900534 Instant Pot PW Sweet Rose 6Qt Display | $0.01 | below range | $14.50 | comparable item: Essentials 6Qt 3-in-1 Multi Cooker Display |
| Home | 689004935 Hoover High Performance Swivel Display | $0.01 | below range | $30.00 | median price of its category |
| Home | 690920617 BD 6SL AIR FRYER TOASTER OVEN DISPLAY | $0.01 | below range | $84.06 | comparable item: Chefman 18L Toaster Oven Air Fryer, New |
| Home | 692155838 Hoover Power Dash Display | $0.01 | below range | $30.00 | median price of its category |
| Home | 693027577 Delonghi Nespresso Inissia Machine Black Display | $0.01 | below range | $17.96 | median price of its category |
| Home | 695389683 Ninja Digital Touch Blender Display | $0.01 | below range | $34.88 | comparable item: Oster Digital Blender |
| Home | 695472515 Rival Griddle Display | $0.01 | below range | $18.96 | comparable item: Rival Griddle |
| Home | 699578594 Oster Blndr W/prtyjar D | $0.01 | below range | $17.96 | median price of its category |
| Home | 700608064 DSPBN700WMP DISPLAY | $0.01 | below range | $0.98 | comparable item: Display Crispi four qt, DSPFN100WMP |
| Home | 703414869 Oster Waffle Display | $0.01 | below range | $33.43 | comparable item: Oster DuraCeramic Waffle Maker |
| Home | 703840388 Cuisinart Food Processor Display | $0.01 | below range | $52.61 | comparable item: 8-Cup Food Processor |
| Home | 703985328 Mr Coffee 12c Red Coffee Maker Display | $0.01 | below range | $39.22 | comparable item: Mr. Coffee 12 Cup Programmable Red Coffee Maker |
| Home | 709594756 DSPCE250WMP Display | $0.01 | below range | $30.00 | median price of its category |
| Home | 712641438 Mainstays Mainstay Griddle Display | $0.01 | below range | $15.03 | comparable item: Mainstay 11" Griddle, Red |
| Home | 712981007 Instant Pot Pw 6qt Frontier Display | $0.01 | below range | $14.50 | comparable item: Essentials 6Qt 3-in-1 Multi Cooker Display |
| Home | 714448911 Mc 12c Programmable Coffee Display Red | $0.01 | below range | $15.37 | median price of the same kind of item |
| Home | 720241847 Sodastream Exchange Upc | $0.01 | below range | $16.34 | median price of the same kind of item |
| Home | 720414144 Shark Comet 14 Inch Display | $0.01 | below range | $30.00 | median price of its category |
| Home | 724390775 GF 2 SERVING DISPLAY | $0.01 | below range | $30.00 | median price of its category |
| Home | 726600425 Hamilton Beach Toaster Display, Black | $0.01 | below range | $22.99 | comparable item: Hamilton Beach Smart Toast Toaster, Black, 22121 |
| Home | 726645200 Shark Sh Ion Robot Iq Display | $0.01 | below range | $64.94 | comparable item: Shark ION Robot® Series Replenishment Kit |
| Home | 733517050 Hamilton Beach Hb Food Processor Black Display | $0.01 | below range | $99.00 | comparable item: Hamilton Beach 70595 Food Processor |
| Home | 739255801 Ninja Kitchen Assistant Blender Display | $0.01 | below range | $24.88 | comparable item: Sunbeam Kitchen Assistant |
| Home | 746298575 Power Xl Vortex Airfryer Plus 5qt Dummy | $0.01 | below range | $17.96 | median price of its category |
| Home | 750373045 Plaid 11 Slot Left Paint Tray, 8 Fl. Oz. | $0.01 | below range | $17.96 | median price of its category |
| Home | 750593948 BLACK+DECKER 3 Cup Rice Cooker Display | $0.01 | below range | $63.99 | comparable item: Cuckoo 12Cup Rice Cooker Display |
| Home | 753659820 Black & Decker B&d Oven Ss Display | $0.01 | below range | $58.82 | comparable item: Black & Decker Toaster Oven |
| Home | 755779412 Bunn Grx-b 10 Cup Coffee Brewer Display | $0.01 | below range | $24.96 | comparable item: 5 Cup Coffee Brewer - Red |
| Home | 756590299 Shark Display For Ultralite Power | $0.01 | below range | $30.00 | median price of its category |
| Home | 757735250 BEAUTIFUL TOASTER OVEN/AIR FRYER NON-WORKING DISPLAY | $0.01 | below range | $68.76 | median price of the same kind of item |
| Home | 758021341 Mainstays 0.7cf/700w Mwo | $0.01 | below range | $14.16 | comparable item: Mainstays Ms 0.7 Cf Blk Mwo Dis |
| Home | 758171869 NJA CREAMI DISPLAY | $0.01 | below range | $0.98 | comparable item: Ninja Creami Display - XNC300BL |
| Home | 761251833 Shark Navigator Lift-away Vacuum Display | $0.01 | below range | $88.13 | comparable item: Refurbished Shark Navigator Lift-Away Upright Vacu |
| Home | 761630260 Gameday Outfitters Tray For 4' Modular | $0.01 | below range | $7.38 | comparable item: Rubbermaid "tray |
| Home | 761692761 CUISINART Coffee Center™ Brew Basics DISPLAY, 64 Oz | $0.01 | below range | $18.88 | median price of the same kind of item |
| Home | 761814730 Oster Classic White Blender Display | $0.01 | below range | $39.00 | comparable item: Oster Classic 3-Speed Blender, Smoothie Blender, W |
| Home | 764213355 Dyson - V6 Slim Blue Display | $0.01 | below range | $30.00 | median price of its category |
| Home | 765778584 Instant Pot Crisp Lite 6Qt Display | $0.01 | below range | $14.50 | comparable item: Essentials 6Qt 3-in-1 Multi Cooker Display |
| Home | 766993436 Dyson - Light Ball Animal Display | $0.01 | below range | $30.00 | median price of its category |
| Home | 768238889 Ninja Auto Iq Master System Blender Disl | $0.01 | below range | $90.30 | comparable item: Refurbished Nutri Ninja Blender System with Auto-i |
| Home | 768385860 Mc 5cup Coffee Display Black | $0.01 | below range | $15.37 | median price of the same kind of item |
| Home | 769495807 Mr. Coffee Ice Tea Maker Display | $0.01 | below range | $23.89 | comparable item: Mr Coffee Ice Tea Maker - Lime |
| Home | 773453480 Black & Decker B&d 12c Coffeemaker Non-working Display | $0.01 | below range | $17.00 | comparable item: Black + Decker 12 Cup Coffeemaker |
| Home | 775583126 JDZDESIGN 3M Scotchgard Down Alternative All Season Comforter Set | $0.01 | below range | $42.99 | comparable item: fangmm 3-Piece All-Season Down Alternative Comfort |
| Home | 776114519 Mrc Steam Espresso Wmt Sled | $0.01 | below range | $17.96 | median price of its category |
| Home | 778211045 JC100 DISPLAY | $0.01 | below range | $17.96 | median price of its category |
| Home | 779423083 Hamilton Beach Hb Roaster Disp | $0.01 | below range | $69.99 | comparable item: Hamilton Beach 32184 - Roaster - 21.6 qt |
| Home | 781850341 Shark Rotator Lift-away Duoclean Display | $0.01 | below range | $90.80 | comparable item: Shark® APEX™ DuoClean™ Powered Lift-Away®, AX950 |
| Home | 783660722 George Foreman 144 In Grill Display | $0.01 | below range | $39.11 | comparable item: George Foreman 80'' Grill |
| Home | 785173079 Mainstays 0.7cf/700w Mwo | $0.01 | below range | $14.16 | comparable item: Mainstays Ms 0.7 Cf Blk Mwo Dis |
| Home | 789821799 Black + Decker Party Jar Blender Display | $0.01 | below range | $34.00 | median price of the same kind of item |
| Home | 790628771 DISPLAY BLACK+DECKER POWERSERIES+ Cordless Stick Vacuum | $0.01 | below range | $99.99 | comparable item: BLACK+DECKER POWERSERIES+ 20V MAX Cordless Stick V |
| Home | 791076790 Black & Decker B&d 4 Slice Toaster Display | $0.01 | below range | $38.25 | comparable item: Black & Decker 2-slice Toaster |
| Home | 791610928 DPLY SLED KEUR BRWR KEXPE BLK DISPLAY | $0.01 | below range | $0.98 | comparable item: DPLY SLED KEUR BRWR K-ELITE DISPLAY |
| Home | 794258215 Bissell Crosswave Pet Nwd | $0.01 | below range | $1.00 | comparable item: BISSELL CrossWave HydroSteam NWD 3632 |
| Home | 796093691 Shark Ion Robot Display DSPRV754WM | $0.01 | below range | $64.94 | comparable item: Shark ION Robot® Series Replenishment Kit |
| Home | 799750639 Magic Bullet Nutribullet Veggie Bullet Display | $0.01 | below range | $17.96 | median price of its category |
| Home | 801144022 Presto 20" Griddle Display | $0.01 | below range | $31.73 | comparable item: Presto 20" Electric Griddle |
| Home | 805201599 Shark Sh Navigator Deluxe Display | $0.01 | below range | $30.00 | median price of its category |
| Home | 805655063 Hamilton Beach Hb Slow Cooker Display | $0.01 | below range | $27.66 | comparable item: Hamilton Beach 33147 Slow Cooker |
| Home | 805730342 Dyson Bll Ml Disp | $0.01 | below range | $30.00 | median price of its category |
| Home | 807245993 Mr. Coffee Mc Esprsso Plexi Display | $0.01 | below range | $18.88 | median price of the same kind of item |
| Home | 815633223 Shark Ion Robot with Ion Sabre Hand Vacuum | $0.01 | below range | $64.94 | comparable item: Shark ION Robot® Series Replenishment Kit |
| Home | 816075304 Hamilton Beach D14pl 1.1 Cu.ft. Digital | $0.01 | below range | $89.00 | comparable item: Hamilton Beach 1.3 Cu ft Digital Microwave Oven, B |
| Home | 816563750 Kitchenaid Culinary Center Dislay | $0.01 | below range | $17.96 | median price of its category |
| Home | 820088302 Dyson - Light Ball Mf Display | $0.01 | below range | $30.00 | median price of its category |
| Home | 826104219 Farberware Royalty Fw Toaster Oven Display | $0.01 | below range | $22.86 | comparable item: Farberware Royalty Farberware 2 Slice Toaster |
| Home | 827738441 Keurig Kold White Drinkmaker Display | $0.01 | below range | $17.96 | median price of its category |
| Home | 829691615 Bissell Proheat 2x Revolution Display Set | $0.01 | below range | $30.00 | median price of its category |
| Home | 832239743 Shark Sh Nav L-a Zerom Display | $0.01 | below range | $30.00 | median price of its category |
| Home | 833777369 Cbella, Eramic Kettle Display | $0.01 | below range | $34.99 | median price of the same kind of item |
| Home | 834478551 Panasonic Mwo 2.2 Cft Display "nn-t945sfdisp" | $0.01 | below range | $17.96 | median price of its category |
| Home | 835410845 Oster 2slice Toaster Ss Display | $0.01 | below range | $34.99 | comparable item: Oster® 2-Slice Toaster |
| Home | 840383420 DSPIZ640HWM | $0.01 | below range | $30.00 | median price of its category |
| Home | 841130993 BI PET STAIN ERASER POWERBRUSH NWD | $0.01 | below range | $6.49 | comparable item: BISSELL Pet Stain Eraser NWD |
| Home | 844152376 Bissell Bi-crosswave Cordless Max Nwd | $0.01 | below range | $21.99 | comparable item: BI CROSSWAVE CORDLESS MAX PET MULTI SURFACE BRUSH  |
| Home | 844446169 Mainstays Display Mwo | $0.01 | below range | $16.30 | comparable item: MAINSTAYS 1.1 MWO DISPLAY |
| Home | 846127136 Dyson V6 Slm Disp | $0.01 | below range | $30.00 | median price of its category |
| Home | 847267217 Bella Extra Large Grill Display | $0.01 | below range | $29.99 | median price of the same kind of item |
| Home | 847517216 Oster Stand Mixer Display | $0.01 | below range | $69.94 | median price of the same kind of item |
| Home | 847526008 Oster Os Classic Blender W/food Process Rd Dis | $0.01 | below range | $34.00 | median price of the same kind of item |
| Home | 849955814 Oster One Touch Blender Display | $0.01 | below range | $65.00 | comparable item: Oster 6 Cup One Touch Blender in Black |
| Home | 850145128 Crock-pot Cp Hook Up 3.5qt Oval Display | $0.01 | below range | $50.83 | comparable item: Crock-Pot Hook Up SCCPMD1-CP - Slow cooker - 2 qt  |
| Home | 850573944 Freestanding Rack For 54" Yard Goods, 16 | $0.01 | below range | $30.00 | median price of its category |
| Home | 854312257 Galanz Ga 0.7 Retro Cream Mwo Dis | $0.01 | below range | $9.38 | comparable item: Galanz 1.2cf Airfry Mwo Dis |
| Home | 854901872 Sled Display - Acrylic | $0.01 | below range | $14.93 | comparable item: Metal Earth Acrylic Display Cube, 4" x 4" x 4" |
| Home | 858435306 Ninja Foodi Display | $0.01 | below range | $17.96 | median price of its category |
| Home | 861537068 Ninja Pro Ss Blender Display | $0.01 | below range | $79.08 | comparable item: Ninja Pro Single Serve Blender |
| Home | 864508667 GOURMIA THERMAL COFF DSP | $0.01 | below range | $17.96 | median price of its category |
| Home | 866136387 Brim Ceramic Skillet Display | $0.01 | below range | $29.84 | comparable item: Bella Ceramic Skillet |
| Home | 866632951 Bissell Powerlifter Pet Display | $0.01 | below range | $85.53 | comparable item: PowerLifter Pet |
| Home | 866915815 Hamilton Beach Hb Big Mouth Juicer Display | $0.01 | below range | $13.43 | comparable item: HB 1.1 MWO BSS DISPLAY |
| Home | 867694765 Shark Sh Lift Away Go Display | $0.01 | below range | $30.00 | median price of its category |
| Home | 869335545 BD 4 SL AIR FRY TOASTER OVEN DISPLAY | $0.01 | below range | $84.22 | comparable item: GreenLife Air Fry Toaster Oven | Turquoise |
| Home | 871234713 Cuisinart 5n1 Grill Display | $0.01 | below range | $39.11 | comparable item: George Foreman 80'' Grill |
| Home | 871643029 Instant Pot Ib Mini Af Display | $0.01 | below range | $24.99 | median price of the same kind of item |
| Home | 871740677 Powerxl Vortex Air Fryer Slimline 9qt Du | $0.01 | below range | $89.00 | comparable item: PowerXL Vortex Pro 8 Qt Air Fryer |
| Home | 872942573 Hoover Onepwr Blade Display | $0.01 | below range | $30.00 | median price of its category |
| Home | 873123836 Shark Sh Vertex Crdls Nwd | $0.01 | below range | $30.00 | median price of its category |
| Home | 875521732 Mr. Coffee Burr Grinder Plexi Display | $0.01 | below range | $27.99 | comparable item: Mr. Coffee Coffee Grinder |
| Home | 875927096 Mr. Coffee Mc Hot Spot Station Display | $0.01 | below range | $15.37 | median price of the same kind of item |
| Home | 876967778 Hoover Display Hvr High Pererforamnce Pet | $0.01 | below range | $30.00 | median price of its category |
| Home | 877883769 Mr Coffee 12 Cup Display | $0.01 | below range | $21.56 | comparable item: Green Mountain Coffee Roasters® K-Cup Coffee |
| Home | 881796407 Shark Sh Lift-away Pro Display | $0.01 | below range | $59.99 | comparable item: Restored Shark Lift-Away Pro Steam Mop with Click  |
| Home | 882495430 Hamilton Beach 1.1 Cf/1000w Microwave | $0.01 | below range | $69.88 | comparable item: Hamilton Beach 0.9 Cf/900w Microwave |
| Home | 883072562 Oster Dfl 4slice Toaster Display | $0.01 | below range | $34.99 | comparable item: Oster® 2-Slice Toaster |
| Home | 886324009 Mainstays 0.7 Cu. Ft. 700W Microwave Oven | $0.01 | below range | $56.98 | comparable item: Mainstays 0.7 cu ft 700W Microwave Oven |
| Home | 889956036 Hamilton Beach HB RETRACTABLE CORD IRON | $0.01 | below range | $19.94 | comparable item: Hamilton Beach Retractable Cord Iron | Model# 1428 |
| Home | 890407061 Oster 14sp Blender B Dis | $0.01 | below range | $69.29 | comparable item: Oster 2 Speed Blender |
| Home | 893675224 Bissell Powerforce Compact Display | $0.01 | below range | $41.52 | comparable item: PowerForce Compact |
| Home | 894099047 Hoover Hv Air Steerable Disp | $0.01 | below range | $99.00 | comparable item: Hoover WindTunnel 3 Air Steerable |
| Home | 894709922 Tramontina Pop Display For 4pc Induction Cooking | $0.01 | below range | $76.90 | comparable item: Tramontina Portable Induction 4 Piece Cooking Syst |
| Home | 896561924 Paula Deen Red Cutlery Display | $0.01 | below range | $0.97 | comparable item: Red Cutlery |
| Home | 897267537 Ninja Duo Blender Display | $0.01 | below range | $7.79 | comparable item: Blender Display |
| Home | 900677511 Dirt Devil Power Stick Disp | $0.01 | below range | $43.10 | comparable item: Dirt Devil Power Stick Vacuum, M084100RED |
| Home | 901127796 Shark Sh Wandvac Go Display | $0.01 | below range | $30.00 | median price of its category |
| Home | 901232173 Rival 4 Slice Toaster Oven Display | $0.01 | below range | $25.16 | comparable item: Rival 4 Slice Toaster Oven |
| Home | 906080710 SS150 BLENDER DISPLAY | $0.01 | below range | $7.79 | comparable item: Blender Display |
| Home | 909231532 Presto Tilt Griddle Display | $0.01 | below range | $69.99 | comparable item: Presto Tilt 'n Drain Big Griddle Cool-Touch Electr |
| Home | 909397398 Oster Dfl 6slice Toaster Oven Display | $0.01 | below range | $69.88 | comparable item: Oster 6 Slice Toaster Oven (6293) - Electric oven |
| Home | 910195803 Oster Os 7cup Blender Display | $0.01 | below range | $60.33 | comparable item: Oster Hand Blender with Chopper & Cup |
| Home | 912213772 Services Disaply Unit For Hb Pod Coffee Maker | $0.01 | below range | $36.99 | median price of the same kind of item |
| Home | 913622492 Bissell Bi Powerlifter Superlight Disp | $0.01 | below range | $30.00 | median price of its category |
| Home | 916635224 Shark Rotator Lift Away Professional Display | $0.01 | below range | $84.99 | comparable item: Refurbished Shark Navigator Lift-Away Professional |
| Home | 916943374 Display HB Sandwich Maker | $0.01 | below range | $43.98 | comparable item: Hello Kitty Sandwich Maker |
| Home | 922125550 Powerxl Air Fryer Grill Plus Dummy Displ | $0.01 | below range | $89.99 | comparable item: 5QT 6-IN-1 AIR FRYER |
| Home | 924436876 Bissell Bolt Ext Pet Nwd | $0.01 | below range | $59.70 | comparable item: Bolt Pet Crdlss Hand Vac 14.4V |
| Home | 926191047 Bissell Powerforce Powerbrush Disp Unit | $0.01 | below range | $30.00 | median price of its category |
| Home | 927029841 Oster DiamondForce Waffle maker Display | $0.01 | below range | $28.00 | comparable item: Oster® DiamondForce™ Nonstick Belgian Waffle Maker |
| Home | 927647612 Shark Sh Rotr L-a Dc Zerom Display | $0.01 | below range | $30.00 | median price of its category |
| Home | 931115683 Hamilton Beach Easy Clean Juice Display | $0.01 | below range | $26.56 | median price of the same kind of item |
| Home | 932620090 Ninja Blender Iq Display | $0.01 | below range | $7.79 | comparable item: Blender Display |
| Home | 933072185 Jack Lalanne Copper Chef Skillet Display | $0.01 | below range | $29.99 | median price of the same kind of item |
| Home | 934463011 Shark Display Rocket Dlx Vacuum | $0.01 | below range | $49.38 | comparable item: Refurbished Shark Rocket Powerhead Vacuum |
| Home | 934585243 Oster French Door Oven With Air Fryer Display | $0.01 | below range | $68.76 | median price of the same kind of item |
| Home | 938447962 GF 144IN SS GRILL DISPLAY | $0.01 | below range | $54.88 | comparable item: BLACK+DECKER 144" Grill |
| Home | 938562645 Mainstays Personal Blender Display | $0.01 | below range | $15.13 | comparable item: Mainstays Personal Blender |
| Home | 938769435 DSPIG600P | $0.01 | below range | $17.96 | median price of its category |
| Home | 939511946 George Foreman Gf Gr2144p Non-working Display Sample | $0.01 | below range | $19.68 | median price of its category |
| Home | 947691419 Kitchenaid 12cup Coffeemaker Display | $0.01 | below range | $25.94 | comparable item: Proctor Silex 48574Y 12 Cup Coffeemaker |
| Home | 947917117 Hamilton Beach Disply | $0.01 | below range | $17.96 | median price of its category |
| Home | 947943283 George Foreman Gf 84 In Multi-plate Grill Display | $0.01 | below range | $21.35 | comparable item: George Foreman 36-Inch Fixed Plate Grill |
| Home | 948516969 Bissell Bissel Proheat Pet Advanced Display | $0.01 | below range | $19.92 | comparable item: BISSELL Advanced Pet Urine Eliminator, 50 oz. |
| Home | 949366307 Irobot Braava 245 Display | $0.01 | below range | $30.00 | median price of its category |
| Home | 950931894 Bissell Powerforce Helix Nwd | $0.01 | below range | $91.00 | comparable item: Bissell Bi Powerforce Helix Turbo Rewind Nwd |
| Home | 952677741 Bissell Pet Stain Eraser Nwd | $0.01 | below range | $6.43 | median price of the same kind of item |
| Home | 954081285 Keurig K-duo Brewer Display | $0.01 | below range | $13.49 | comparable item: K-Duo™ Brewer 3 Month Care Kit |
| Home | 954759336 Ninja Single Serve Coffee Maker | $0.01 | below range | $64.20 | comparable item: Salton 2-in-1 Single Serve Coffee Maker |
| Home | 955636486 Cuisinart Coffeemaker Display | $0.01 | below range | $99.95 | comparable item: Cuisinart Single Serve Coffeemaker |
| Home | 956943485 Bissell Bi Pf Helix Turbo Nwd | $0.01 | below range | $91.00 | comparable item: Bissell Bi Powerforce Helix Turbo Rewind Nwd |
| Home | 956963972 Emeril Lagasse Power Grill 360 Plus Dummy Display | $0.01 | below range | $77.84 | comparable item: Emeril Lagasse Power AirFryer 360 Plus |
| Home | 957237341 OS BLDNR RED DSPLY | $0.01 | below range | $17.96 | median price of its category |
| Home | 957791312 Instant Brands 10l Air Fry Oven Display | $0.01 | below range | $2.73 | comparable item: MS 0.9 Air Fry Display |
| Home | 958256127 Instant Pot Vortex 10Qt Display | $0.01 | below range | $14.50 | comparable item: Essentials 6Qt 3-in-1 Multi Cooker Display |
| Home | 960085141 Ninja Coffee Brewer Display | $0.01 | below range | $69.30 | comparable item: Refurbished Ninja Coffee Brewer with Auto-iQ, CF02 |
| Home | 960338423 Farberware Royalty Deep Fryer Disp | $0.01 | below range | $1.80 | comparable item: Farberware Royalty Farberware Deep Fryer Display |
| Home | 962833888 Shark Rocket Stick Display | $0.01 | below range | $64.00 | comparable item: Refurbished Shark Rocket Ultra-Light Corded Stick  |
| Home | 966528507 KitchenAid Food Processor Display | $0.01 | below range | $99.99 | comparable item: KitchenAid KFP715 Food Processor |
| Home | 967871257 Dyson - Upright Vacuum | $0.01 | below range | $49.94 | comparable item: Eureka Powerspeed Upright Vacuum |
| Home | 969421423 Irobot Category Display | $0.01 | below range | $30.00 | median price of its category |
| Home | 970155841 George Foreman Gf 100 In Ceramic Grill Display | $0.01 | below range | $39.11 | comparable item: George Foreman 80'' Grill |
| Home | 970790240 Mr Coffee Espresso Dis | $0.01 | below range | $58.98 | comparable item: BonJour Espresso - 2 Pack |
| Home | 971818822 Ninja Foodi Flip Oven Display | $0.01 | below range | $99.99 | comparable item: Ninja® Foodi™ 2-in-1 Flip Toaster, 2-Slice Toaster |
| Home | 973119853 Shark Sh Ionsabre Hand Vac Display | $0.01 | below range | $57.00 | comparable item: Shark VX33 18V Bagless Hand Vac |
| Home | 973821585 iFloor 2 NWD | $0.01 | below range | $30.00 | median price of its category |
| Home | 974696034 Aroma Ar 8c Rice Display | $0.01 | below range | $25.43 | median price of the same kind of item |
| Home | 975640322 Mr. Coffee 12-Cup Switch White Coffee Maker | $0.01 | below range | $27.43 | comparable item: Mr. Coffee 12-Cup Switch Coffee Maker, White |
| Home | 977639030 Shark Navigator® Lift-Away® XL Upright Vacuum DISPLAY | $0.01 | below range | $88.13 | comparable item: Refurbished Shark Navigator Lift-Away Upright Vacu |
| Home | 980807607 Shark Fuse Lift Away Corded Display | $0.01 | below range | $97.63 | comparable item: Shark Apex UpLight with Lift-Away DuoClean Corded  |
| Home | 981230282 Mr. Coffee Mc Mini Brewer Display | $0.01 | below range | $15.37 | median price of the same kind of item |
| Home | 982536975 Power Xl Pxl Microwave Af Oven Dummy | $0.01 | below range | $49.99 | median price of the same kind of item |
| Home | 983709814 Hamilton Beach Hb Flexcook Slow Cooker Display | $0.01 | below range | $27.66 | comparable item: Hamilton Beach 33147 Slow Cooker |
| Home | 985199426 Hamilton Beach D14pl 1.1 Cf/1000w Microwave | $0.01 | below range | $77.86 | comparable item: Hamilton Beach D14pl 1.1cf/1000w Microwave |
| Home | 985494811 B 7SP BLENDER DISPLY | $0.01 | below range | $34.00 | median price of the same kind of item |
| Home | 986438465 Powerxl Smokeless Grill Display | $0.01 | below range | $64.95 | comparable item: CRUX CRX14726 Smokeless Grill 12" x 16" |
| Home | 987888777 Mc Switch Coffee Display Black | $0.01 | below range | $15.37 | median price of the same kind of item |
| Home | 990551497 Oster 14sp Blender W Dis | $0.01 | below range | $69.29 | comparable item: Oster 2 Speed Blender |
| Home | 992734497 Cuisinart Toaster Oven Display | $0.01 | below range | $86.80 | comparable item: Cuisinart Convection Toaster Oven |
| Home | 994735908 GOURMIA HOT/ICE DS | $0.01 | below range | $17.96 | median price of its category |
| Home | 995874252 Puffy 7 Slot Tray Liner, 4.25 Fl. Oz. | $0.01 | below range | $17.96 | median price of its category |
| Home | 997624385 Black & Decker 12-Cup Programmable Coffee Maker | $0.01 | below range | $33.37 | comparable item: Black & Decker 12 Cup Programmable Coffee Maker |
| Home | 999691009 BISSELL POWERFORCE POWERBRUSH PET XL NWD | $0.01 | below range | $0.98 | comparable item: Pet Hair Eraser DualBrush NWD |
| Home | 1026447960 magic bullet Mini Juicer DISPLAY -w/o Cup | $0.01 | below range | $49.99 | comparable item: Magic Bullet Mini Juicer with Cup |
| Home | 1060056464 DSPWD100WMP Display | $0.01 | below range | $0.98 | comparable item: Shark Upright Vacuum Display, DSPZU50WMP |
| Home | 1066875094 1500W 9x15 SMOKELESS GRILL WITH PYRAMID STYLE PLATES & SS DECORATION - | $0.01 | below range | $35.93 | median price of the same kind of item |
| Home | 1084838419 BISSELL Revolution HydroSteam NWD, 3434 | $0.01 | below range | $1.00 | comparable item: BISSELL CrossWave HydroSteam NWD 3632 |
| Home | 1090264287 Display 12" Electric Skillet | $0.01 | below range | $69.98 | comparable item: Presto 7300 Electric Skillet |
| Home | 1111743608 DSPAZ3000WMP Display | $0.01 | below range | $0.98 | comparable item: Shark Upright Vacuum Display, DSPZU50WMP |
| Home | 1151954419 DSPHZ3000WMP Display | $0.01 | below range | $0.98 | comparable item: Shark Upright Vacuum Display, DSPZU50WMP |
| Home | 1163501568 Shark Cordless Stick Vacuum DISPLAY | $0.01 | below range | $51.47 | comparable item: Eureka Cordless 2-in-1 Stick Vacuum, 95A |
| Home | 1199032162 iHome Juno Non-Working Display | $0.01 | below range | $30.00 | median price of its category |
| Home | 1209104477 DSPSE460WMP Display | $0.01 | below range | $0.98 | comparable item: Shark Upright Vacuum Display, DSPZU50WMP |
| Home | 1230663676 Rise By Dash Egg Bite Maker Display | $0.01 | below range | $24.97 | comparable item: Salton Egg Bite Maker - 4 Bite |
| Home | 1268102806 BISSELL PowerForce Rewind Pet NWD, 3333W | $0.01 | below range | $91.00 | comparable item: Bissell Bi Powerforce Helix Turbo Rewind Nwd |
| Home | 1272002069 Beautiful 5.3QT Stand Mixer White Non-Working Display | $0.01 | below range | $69.94 | median price of the same kind of item |
| Home | 1275448348 BISSELL PowerForce Helix NWD, 3313W | $0.01 | below range | $91.00 | comparable item: Bissell Bi Powerforce Helix Turbo Rewind Nwd |
| Home | 1277813853 Crockpot 8Qt Slow Cooker Rhubarb Display | $0.01 | below range | $22.37 | comparable item: Crockpot 4.5 qt Slow Cooker SCR450-S |
| Home | 1279780695 SS-15P1WMDIS Display | $0.01 | below range | $13.43 | comparable item: Hamilton Beach 1.1 MWO SS DISPLAY |
| Home | 1292598748 BISSELL 3-in-1 & Powerlifter ION NWD 3711W | $0.01 | below range | $85.53 | comparable item: PowerLifter Pet |
| Home | 1383379322 Oster Classic White Blender Display | $0.01 | below range | $39.00 | comparable item: Oster Classic 3-Speed Blender, Smoothie Blender, W |
| Home | 1396523365 Cuisinart 14 Cup Coffee Maker Display, DCC-3200P1WMDIS | $0.01 | below range | $54.22 | comparable item: Cuisinart DCC-2850FR 12-Cup Coffee maker |
| Home | 1413341736 Instant Pot RIO Chef 8QT Pressure Cooker - NWD | $0.01 | below range | $99.64 | comparable item: Instant Pot Superior Cooker Chef Series 7.5Qt Slow |
| Home | 1447877686 DPLY DEMO KEU BRWR MINIP EVNG TEAL SHELL | $0.01 | below range | $17.96 | median price of its category |
| Home | 1497448827 Rise By Dash 7" Waffle Maker Displayer | $0.01 | below range | $99.00 | comparable item: Rival Waffle Maker |
| Home | 1502109190 DSPNC100WMP NINJA DISPLAY | $0.01 | below range | $30.00 | median price of its category |
| Home | 1530519110 Display for Aroma 20 Cup Rice Cooker ARC-390NGP-POP | $0.01 | below range | $33.91 | comparable item: Aroma Housewares ARC-730G 20 Cup Rice Cooker |
| Home | 1536230879 Hoover SMARTWASH ESSENTIALS DISPLAY | $0.01 | below range | $30.00 | median price of its category |
| Home | 1573377311 HART 20V BIN STICK NWD | $0.01 | below range | $30.00 | median price of its category |
| Home | 1585232376 NINJA SIZZ GRILL Display | $0.01 | below range | $35.93 | median price of the same kind of item |
| Home | 1588281586 Hamilton Beach 2 Slice Toaster NWD | $0.01 | below range | $36.45 | comparable item: SmartToast 4 Slice Toaster |
| Home | 1595154687 BISSELL PowerForce Turbo Pet NWD, 3332W | $0.01 | below range | $58.33 | comparable item: Bissell Powerforce Turbo |
| Home | 1627508534 DD MS Reach DISPLAY | $0.01 | below range | $30.00 | median price of its category |
| Home | 1638301730 Crockpot 7QT Slow Cooker Grey Display | $0.01 | below range | $22.37 | comparable item: Crockpot 4.5 qt Slow Cooker SCR450-S |
| Home | 1700626825 DD Power Max DISPLAY | $0.01 | below range | $13.00 | comparable item: Dirt Devil Power Max Bagless Upright Vacuum, UD701 |
| Home | 1739629375 DSPWS640WM Display | $0.01 | below range | $30.00 | median price of its category |
| Home | 1757448981 SHARK RV2300 8FT POD DISPLAY | $0.01 | below range | $30.00 | median price of its category |
| Home | 1771441537 WALMART HEADER DISPLAY 2023 USA | $0.01 | below range | $17.96 | median price of its category |
| Home | 1827449703 Chefman 4 Slice Panini Press Display | $0.01 | below range | $30.00 | median price of its category |
| Home | 1857958061 DSPNV250WMP Vacuum Display | $0.01 | below range | $40.11 | median price of the same kind of item |
| Home | 1904399446 ENV150B Nespresso Vertuo Omni Display | $0.01 | below range | $30.00 | median price of its category |
| Home | 1917003389 (Nova S1 Pro/iHRVS1PRO) 8ft POD | $0.01 | below range | $30.00 | median price of its category |
| Home | 1936191576 Display Big Kitchen Kettle | $0.01 | below range | $38.37 | comparable item: Presto Kitchen Kettle Multi-Cooker |
| Home | 1938135893 Rise By Dash Clear View 2-Slice Toaster Displayer | $0.01 | below range | $52.00 | comparable item: Rise by Dash Clear View Window 2-Slice Toaster Blu |
| Home | 1976944010 Mr Coffee 12 Cup Rapid Brew EHX Omni Display | $0.01 | below range | $15.37 | median price of the same kind of item |
| Home | 1979872325 eufy LR20 Display for LR20 | $0.01 | below range | $30.00 | median price of its category |
| Home | 1996067928 Instant Vortex 6QT Slim Air Fryer - NWD | $0.01 | below range | $22.14 | comparable item: PowerXL Vortex Pro 6 Qt Air Fryer |
| Home | 2067868586 Shark Carpet Extractor EX200 DISPLAY | $0.01 | below range | $30.00 | median price of its category |
| Home | 2074708789 Hoover WindTunnel w/ Tanglegaurd DISPLAY | $0.01 | below range | $30.00 | median price of its category |
| Home | 2089956551 Shark Rotator Pet Upright Vacuum DISPLAY | $0.01 | below range | $40.11 | median price of the same kind of item |
| Home | 2105708778 DD Multisurface DISPLAY | $0.01 | below range | $30.00 | median price of its category |
| Home | 2105810666 SHARK ROBOT RV2400WDWM DISPLAY | $0.01 | below range | $30.00 | median price of its category |
| Home | 2137803752 Ninja Thirsti Shelf Display DSPWC1000WM | $0.01 | below range | $22.07 | median price of its category |
| Home | 2142000501 Instant Pot RIO Chef 6QT Pressure Cooker - NWD | $0.01 | below range | $99.64 | comparable item: Instant Pot Superior Cooker Chef Series 7.5Qt Slow |
| Home | 2166127675 DISPLAY Aroma Professional 20Cup RC ARC1240W | $0.01 | below range | $41.44 | comparable item: Aroma Professional ARC-1000 Cooker & Steamer |
| Home | 2183861281 Espresso DSP | $0.01 | below range | $58.98 | comparable item: BonJour Espresso - 2 Pack |
| Home | 2190415228 DSPRV2300SWMP DISPLAY | $0.01 | below range | $30.00 | median price of its category |
| Home | 2199297081 SV1114 WM DISPLAY WMT | $0.01 | below range | $30.00 | median price of its category |
| Home | 2208544211 DPLY SLED KEUR BRWR KICDE GRAY WMT DISPLAY | $0.01 | below range | $0.98 | comparable item: DPLY SLED KEUR BRWR K-ELITE DISPLAY |
| Home | 2262419361 Hoover 20v Cleanslate DISPLAY | $0.01 | below range | $30.00 | median price of its category |
| Home | 2294348698 Shark Upright Vac with Powerfins DISPLAY | $0.01 | below range | $1.00 | comparable item: Innova Upright Display |
| Home | 2304947378 Ninja Blend Sense Duo Display | $0.01 | below range | $17.96 | median price of its category |
| Home | 2337019546 Hoover WindTunnel w/ Tangleguard DISPLAY DUUH77110WM | $0.01 | below range | $30.00 | median price of its category |
| Home | 2436874212 Wyze Robot Vacuum Display | $0.01 | below range | $40.11 | median price of the same kind of item |
| Home | 2445195390 DSPDCT400WMP NINJA OVEN MULTI Display | $0.01 | below range | $17.96 | median price of its category |
| Home | 2445460492 POWER 6QT AIRFRY NWD | $0.01 | below range | $89.99 | comparable item: 5QT 6-IN-1 AIR FRYER |
| Home | 2451558441 XRV2400WD SHARK RV2400WD 8FT POD | $0.01 | below range | $30.00 | median price of its category |
| Home | 2462413329 Bartesian Duet Display | $0.01 | below range | $17.96 | median price of its category |
| Home | 2466788573 Gourmia 4C Multi-Function 5-Bar Espresso Machine DISPLAY | $0.01 | below range | $64.69 | comparable item: Gourmia Espresso 15-Bar, 4-Cup Stainless Steel Aut |
| Home | 2468538421 Display for Aroma 6 Cup Rice Cooker ARC-393NG-POP | $0.01 | below range | $33.91 | comparable item: Aroma Housewares ARC-730G 20 Cup Rice Cooker |
| Home | 2483629378 DD MS Pet DISPLAY | $0.01 | below range | $45.94 | comparable item: DD EXPRESS COMPACT + Pet Powder |
| Home | 2497394268 Shark Rotator Pet Lift-Away ADV DISPLAY, DSPLA700WMP | $0.01 | below range | $71.34 | comparable item: Shark Rotator Lift-Away ADV Upright Vacuum, Pet Fr |
| Home | 2509771719 Shark Robot Display DSPRV2400WSWM | $0.01 | below range | $30.00 | median price of its category |
| Home | 2538454899 BISSELL PowerLifter Turbo Stick Vacuum NWD | $0.01 | below range | $23.44 | comparable item: BISSELL 3-in-1 Stick Vacuum 2030U |
| Home | 2631829102 SHARK DSP DSPRV2300WMP | $0.01 | below range | $30.00 | median price of its category |
| Home | 2650520454 HB BLENDER RED NWD | $0.01 | below range | $44.99 | comparable item: Hamilton Beach 53206HB 2-Speed Blender |
| Home | 2669354757 Instant Pot 7.5QT Slow Cooker - NWD | $0.01 | below range | $99.64 | comparable item: Instant Pot Superior Cooker Chef Series 7.5Qt Slow |
| Home | 2706562802 Mr. Coffee Speed Brew Stainless Steel Display | $0.01 | below range | $25.32 | median price of the same kind of item |
| Home | 2716756660 ENV90B POP PP WLMT DISPLAY | $0.01 | below range | $19.88 | median price of the same kind of item |
| Home | 2723304214 NINJA OVEN MULTI Display | $0.01 | below range | $17.96 | median price of its category |
| Home | 2761233281 Wyze Cordless Vacuum S Display | $0.01 | below range | $99.98 | comparable item: Wyze S2 Cordless Anti-Tangle Vacuum |
| Home | 2767298310 Little Green HydroSteam NWD | $0.01 | below range | $1.00 | comparable item: BISSELL CrossWave HydroSteam NWD 3632 |
| Home | 2779259893 HOOVER STREAMLINE DISPLAY | $0.01 | below range | $30.00 | median price of its category |
| Home | 2802592951 DSPHZ700WMP WALMART DISPLAY | $0.01 | below range | $0.98 | comparable item: Shark Upright Vacuum Display, DSPZU50WMP |
| Home | 2847471387 Inspirex Toaster NWD | $0.01 | below range | $24.62 | comparable item: Pangea Brands Toaster |
| Home | 2872617118 BlendJet2 Shelf Display | $0.01 | below range | $17.96 | median price of its category |
| Home | 2875494657 GOURM 4QT AIRFRY NWD | $0.01 | below range | $49.67 | comparable item: GOURMIA 4 QT AIR FRY |
| Home | 2906248354 Shark StainStrike PX200 DISPLAY | $0.01 | below range | $30.00 | median price of its category |
| Home | 2977145378 PowerXL Smokeless Grill Elite Plus Non-Working Display | $0.01 | below range | $35.93 | median price of the same kind of item |
| Home | 2979568032 Display Presto Pizza Oven | $0.01 | below range | $16.98 | median price of the same kind of item |
| Home | 2998961333 eufy 25C Robovac Wall Display | $0.01 | below range | $30.00 | median price of its category |
| Home | 3003798298 HB BLENDER BLACK NWD | $0.01 | below range | $50.95 | comparable item: Hamilton Beach 700 W 40 oz Blender, Black |
| Home | 3046610703 COSORI 5.0-Quart Rice Cooker with 9 Cooking Functions, Touch Control,  | $0.01 | below range | $85.32 | comparable item: COSORI 5.0-Quart Rice Cooker with 9 Cooking Functi |
| Home | 3078824710 NINJA 10Q AIRFRY Display | $0.01 | below range | $17.96 | median price of its category |
| Home | 3118274246 eufy G30 Robovac Wall Display | $0.01 | below range | $30.00 | median price of its category |
| Home | 3169663737 NINJA 10Q AIRFRY Display | $0.01 | below range | $17.96 | median price of its category |
| Home | 3388263305 Shark Carpet Extractor EX150 DISPLAY | $0.01 | below range | $30.00 | median price of its category |
| Home | 3415147021 SH RV2400WSWD 8FT POD | $0.01 | below range | $30.00 | median price of its category |
| Home | 3574568064 Oster One Touch Blender Display | $0.01 | below range | $65.00 | comparable item: Oster 6 Cup One Touch Blender in Black |
| Home | 3683012134 NINJA 7Q AIRFRY Display | $0.01 | below range | $17.96 | median price of its category |
| Home | 3684733178 eufy L50 Display Wall Display | $0.01 | below range | $81.46 | comparable item: CEP, Wall Display Rack, 1 Each, White |
| Home | 3721794520 Display Kitchen Kettle | $0.01 | below range | $38.37 | comparable item: Presto Kitchen Kettle Multi-Cooker |
| Home | 3737540451 Mr Coffee 14 Cup Stainlees Steel Omni Display | $0.01 | below range | $15.37 | median price of the same kind of item |
| Home | 3789995088 Pet Hair Eraser Slim Corded NWD | $0.01 | below range | $0.98 | comparable item: Pet Hair Eraser DualBrush NWD |
| Home | 3791655549 Shark Cordless Stick Vacuum AE DISPLAY | $0.01 | below range | $51.47 | comparable item: Eureka Cordless 2-in-1 Stick Vacuum, 95A |
| Home | 3797039266 eufy L50+ Wall Display | $0.01 | below range | $81.46 | comparable item: CEP, Wall Display Rack, 1 Each, White |
| Home | 3825676120 HV Wind Tunnel All Terrain DISPLAY | $0.01 | below range | $30.00 | median price of its category |
| Home | 3855622259 HB FOOD PROCESSOR NWD | $0.01 | below range | $99.00 | comparable item: Hamilton Beach 70595 Food Processor |
| Home | 3878197120 Oster Classic Black Blender Display | $0.01 | below range | $33.69 | comparable item: Oster Classic 3-Speed Blender, Smoothie Blender, B |
| Home | 3942656929 Ninja XL Processor DISPLAY | $0.01 | below range | $23.99 | comparable item: Ninja Professional XL Food Processor-Storage Box |
| Home | 3965648399 DD REWIND DISPLAY | $0.01 | below range | $30.00 | median price of its category |
| Home | 3970201516 (Nova S1/iHRVS1-) 8ft POD | $0.01 | below range | $30.00 | median price of its category |
| Home | 3978414164 8FT ROBOT SHARK VACMOP ROBOT RV2300S Dummy | $0.01 | below range | $30.00 | median price of its category |
| Home | 5055219449 Ultima Cosa Soda Maker DSP | $0.01 | below range | $49.99 | comparable item: Ultima Cosa Presto Frizzante Soda Maker- Black |
| Home | 5077879251 CHEFMAN 4-SLICE BELGIAN WAFFLE MAKER DISPLAY | $0.01 | below range | $74.95 | comparable item: Cuisinart 4-Slice Belgian Waffle Maker, Square |
| Home | 5089154478 Black Terra Machine Display | $0.01 | below range | $68.97 | comparable item: SodaStream Terra Sparkling Water Maker Bundle, Bla |
| Home | 5102884322 Beautiful Perfect Grind Programmable Single Serve Coffee Maker, White  | $0.01 | below range | $99.00 | comparable item: Beautiful Perfect Grind Programmable Single-Serve  |
| Home | 5106891258 HAMILTON BEACH LONG SLOT TOASTER DISPLAY | $0.01 | below range | $60.00 | comparable item: Hamilton Beach Long Slot Keep Warm Toaster, Model  |
| Home | 5106941727 Hamilton Beach Defrost Slow Cooker Display | $0.01 | below range | $27.66 | comparable item: Hamilton Beach 33147 Slow Cooker |
| Home | 5113183793 HB 12C COFFEE DISPLAY | $0.01 | below range | $13.43 | comparable item: HB 1.1 MWO WSS DISPLAY |
| Home | 5113233429 Ninja Grand Kitchen System 1200 DISPLAY, DSPKS500WMP | $0.01 | below range | $17.96 | median price of its category |
| Home | 5113283028 Beautiful 5.3qt Stand Mixer, Lavender by Drew Barrymore, NON-WORKING D | $0.01 | below range | $98.97 | comparable item: Beautiful by Drew Barrymore 5.3 QT Stand Mixer, To |
| Home | 5126097429 DSPIZ240WMP Cordless Vacuum Display | $0.01 | below range | $40.11 | median price of the same kind of item |
| Home | 5126097591 HV CLEANSLATE XL NWD DUFH15010VWM | $0.01 | below range | $30.00 | median price of its category |
| Home | 5129878895 Hamilton Beach Artisan Dough & Bread Maker Display, 29985DISW | $0.01 | below range | $98.95 | comparable item: Hamilton Beach 29886 Artisan Dough & Bread Maker |
| Home | 5129928169 Beautiful Rotating Waffle Maker, White Icing by Drew Barrymore, NON-WO | $0.01 | below range | $34.98 | comparable item: Beautiful Rotating Belgian Waffle Maker, White Ici |
| Home | 5129928207 Ember 2023 Mug Display | $0.01 | below range | $14.98 | median price of the same kind of item |
| Home | 5129928402 DD Carpet Washer Display DUFD50310WM | $0.01 | below range | $20.29 | median price of its category |
| Home | 5129928454 eufy G50 Wedge Display | $0.01 | below range | $19.95 | comparable item: Wedge Pack |
| Home | 5129928597 DSPIZ560HWMP Vacuum Display | $0.01 | below range | $40.11 | median price of the same kind of item |
| Home | 5130059950 BARTESIAN COCKTAIL MACHINE DISPLAY | $0.01 | below range | $17.96 | median price of its category |
| Home | 5137123968 HAMILTON BEACH SMOOTHIE BLENDER, WHITE, DISPLAY (50181FDISW) | $0.01 | below range | $7.79 | comparable item: Blender Display |
| Home | 5137123969 Hamilton Beach Single Serve Blender Display (51190FDISW) | $0.01 | below range | $14.88 | comparable item: Hamilton Beach Single-Serve Blender |
| Home | 5137969781 Hamilton Beach Smoothie Smart Blender, 48 Oz. Glass Jar, Display, (562 | $0.01 | below range | $49.88 | comparable item: Hamilton Beach Smoothie Smart Blender, 48 Oz. Glas |
| Home | 5138506547 HB 5C COFFEE DISPLAY | $0.01 | below range | $13.43 | comparable item: HB 1.1 MWO WSS DISPLAY |
| Home | 5144555098 Chi Lava Iron with Retractable Cord Display | $0.01 | below range | $78.00 | comparable item: CHI Electronic Iron Digital Display with Retractab |
| Home | 5144555099 CHI 360 Precision Steam Iron with Retractable Cord Display | $0.01 | below range | $87.58 | comparable item: CHI 360 Precision Steam Iron for Clothes with Tita |
| Home | 5150283323 Hamilton Beach FlexBrew Advanced 5-in-1 Coffee Maker Display WESTROCK  | $0.01 | below range | $65.00 | comparable item: Restored Hamilton Beach 49983 2-Way FlexBrew Coffe |
| Home | 5152138474 BLACK+DECKER 4-Slice Toaster with Extra-Wide Slots, Black/Silver, Non- | $0.01 | below range | $27.48 | comparable item: BLACK+DECKER 2-Slice Extra Wide Slot Toaster, Blac |
| Home | 5152138475 BLACK+DECKER 2-Slice Toaster with Extra Wide Slots, Black/Silver, Non- | $0.01 | below range | $27.48 | comparable item: BLACK+DECKER 2-Slice Extra Wide Slot Toaster, Blac |
| Home | 5152138629 BLACK+DECKER Rapid Toast 2-Slice Toaster, Black Stainless Steel, Non-W | $0.01 | below range | $58.44 | comparable item: BLACK+DECKER TR3500SD Rapid Toast 2-Slice Toaster, |
| Home | 5152188071 Black + Decker Pearl Glide Steam Iron with Pearl-Infused Ceramic Solep | $0.01 | below range | $40.92 | comparable item: BLACK+DECKER Pearl Glide Steam Iron for Clothes, 1 |
| Home | 5152188073 i3 Travel Steam Iron - Non Working Display | $0.01 | below range | $24.64 | comparable item: Hamilton Beach 10090 Travel Steam Iron |
| Home | 5152509117 Hamilton Beach Air Fry Toaster Oven Display | $0.01 | below range | $84.22 | comparable item: GreenLife Air Fry Toaster Oven | Turquoise |
| Home | 5164703312 Display Presto 16 " Ceramic Skillet | $0.01 | below range | $59.99 | comparable item: 12" Folding Ceramic Skillet |
| Home | 5164703666 DSPHV200WMP Corded Vac Display | $0.01 | below range | $0.98 | comparable item: Shark Upright Vacuum Display, DSPZU50WMP |
| Home | 5164703680 IONVAC LIDAR 4FT POD NWD | $0.01 | below range | $30.00 | median price of its category |
| Home | 5164703915 DD Cordless Stick NWD DUBD57010V | $0.01 | below range | $30.00 | median price of its category |
| Home | 5164753121 CUISIN AirFryer TOA 70 NWD | $0.01 | below range | $17.96 | median price of its category |
| Home | 5166665530 DSPMC1100WMP display | $0.01 | below range | $0.98 | comparable item: Display Crispi four qt, DSPFN100WMP |
| Home | 5166665877 DSPRV2300AEWMP Robot Display | $0.01 | below range | $30.00 | median price of its category |
| Home | 5166715091 DSPBU3120WMP Cordless Stick Vacuum Display | $0.01 | below range | $40.11 | median price of the same kind of item |
| Home | 5166715094 (Nova S1 Pro/iHRVS1PRO) 4ft POD | $0.01 | below range | $30.00 | median price of its category |
| Home | 5166715113 HV ONEPWR Emerge NWD DUBH53610VWM | $0.01 | below range | $30.00 | median price of its category |
| Home | 5166715322 CUISIN 2STOST SS NWD | $0.01 | below range | $17.96 | median price of its category |
| Home | 5169277018 MS 0.7 CF White DISpla | $0.01 | below range | $21.15 | comparable item: MS 1.1 CF DISPLAY |
| Home | 5171696131 Beautiful Countertop Microwave Oven, 1 cu ft, White, Model BFCMS811WES | $0.01 | below range | $99.99 | comparable item: Frigidaire 0.9 Cu. Ft. 900W Countertop Microwave O |
| Home | 5175790168 DPLY SHELL KEUR BRWR KEXPE PACIFIC BLUE DISPLAY | $0.01 | below range | $0.98 | comparable item: DPLY SLED KEUR BRWR K-ELITE DISPLAY |
| Home | 5193278355 Beautiful Espresso Machine, White Icing, WR NON-WORKING DISPLAY | $0.01 | below range | $61.79 | median price of the same kind of item |
| Home | 5195244199 Chefman RJ11 Pop Display | $0.01 | below range | $12.73 | median price of the same kind of item |
| Home | 5195244334 Beautiful Perfect-Grind Single Serve Coffee Maker, White Icing, WR NON | $0.01 | below range | $99.00 | comparable item: Beautiful Perfect Grind Programmable Single-Serve  |
| Home | 5195359842 DISPLPAY UNIT FOR - 1.5 cu. ft. Countertop Microwave with Smart Invert | $0.01 | below range | $49.99 | median price of the same kind of item |
| Home | 5200191335 DPLY SLED KEU BRWR KEXPE PACIFIC BLU WMT DISPLAY | $0.01 | below range | $0.98 | comparable item: DPLY SLED KEUR BRWR K-ELITE DISPLAY |
| Home | 5201411231 HB 0.9 CF SS DISPLAY | $0.01 | below range | $7.79 | comparable item: HB 0.9 CF SS MWO DIS |
| Home | 5201867973 GA 0.9 AIRFRY DISPLAY | $0.01 | below range | $17.96 | median price of its category |
| Home | 5202255728 GA 0.7 RETRO BLU DIS | $0.01 | below range | $17.96 | median price of its category |
| Home | 5202515284 Hamilton Beach Countertop Microwave Oven, 1 cu ft, 700 W, Gray | $0.01 | below range | $62.63 | comparable item: Hamilton Beach 0.9 cu ft Countertop Microwave Oven |
| Home | 5207222838 Display Nespresso VertuoPOP Dark Gray Coffee and Espresso | $0.01 | below range | $84.97 | comparable item: Nespresso VertuoPOP Dark Gray Coffee and Espresso  |
| Home | 5212441985 Chefman RJ38-SQSS-5T2P POP Display | $0.01 | below range | $12.73 | median price of the same kind of item |
| Home | 5212491671 MR. COFFEE 12 CUP SPEEDBREW OMNI DISPLAY | $0.01 | below range | $15.37 | median price of the same kind of item |
| Home | 5212491672 MR. COFFEE 12CUP PROG WOOD DISPLAY | $0.01 | below range | $15.37 | median price of the same kind of item |
| Home | 5212491673 MR. COFFEE SWITCH WOOD DISPLAY | $0.01 | below range | $15.37 | median price of the same kind of item |
| Home | 5212491674 MR. COFFEE 5 CUP WOOD DISPLAY | $0.01 | below range | $15.37 | median price of the same kind of item |
| Home | 5212541531 Beautiful 14-Cup Programmable Drip Coffee Maker, White Icing, WR NON-W | $0.01 | below range | $69.00 | comparable item: Beautiful by Drew Barrymore 14-Cup Programmable Dr |
| Home | 5212541797 Mr Coffee Brand Signage | $0.01 | below range | $15.37 | median price of the same kind of item |
| Home | 5212541983 George Foreman 2 Serving Contact Grill Display GR012F-1AGWDIS | $0.01 | below range | $32.98 | comparable item: George Foreman 2-Serving Classic Plate Grill , Bla |
| Home | 5212541991 Chefman ExacTemp 12 Quart Air Fryer w/ Thermometer POP Display | $0.01 | below range | $99.99 | comparable item: Better Chef 9 Quart Dual Basket Digital Display Ai |
| Home | 5212591274 Gourmia 4C Espresso WestRock Display | $0.01 | below range | $21.91 | median price of the same kind of item |
| Home | 5212591405 XCLBOXCGWM Corrugated Box Comparison DSP | $0.01 | below range | $30.00 | median price of its category |
| Home | 5212591507 nutribullet Pro Display - Matte Black | $0.01 | below range | $95.09 | comparable item: nutribullet Pro 32 oz. 900 Watt Personal Blender,  |
| Home | 5212591647 MR. COFFEE FRAPPE WOOD DISPLAY | $0.01 | below range | $15.37 | median price of the same kind of item |
| Home | 5218232175 DPLY DEMO KEUR BRWR KICDE GRAY SHELL | $0.01 | below range | $30.00 | median price of its category |
| Home | 5219476297 DPLY DEMO KEUR BRWR KEXPE BLK SHELL | $0.01 | below range | $30.00 | median price of its category |
| Home | 5222350385 DPLY SHELL KEUR BRWR KDUOE GEN2 DISPLAY | $0.01 | below range | $0.98 | comparable item: DPLY SLED KEUR BRWR K-ELITE DISPLAY |
| Home | 5226729105 DPLY DEMO KEUR BRWR KSLM BLK SHELL | $0.01 | below range | $30.00 | median price of its category |
| Home | 5226743375 Mainstays Single Serve Coffee Maker - NON-WORKING DISPLAY | $0.01 | below range | $64.20 | comparable item: Salton 2-in-1 Single Serve Coffee Maker |
| Home | 5229769719 Display Presto Ceramic Griddle/Warmer | $0.01 | below range | $45.87 | comparable item: Presto Ceramic Nonstick Electric Griddle/Warmer Pl |
| Home | 5229819274 Chefman Barista Pro Espresso Machine - Black POP Display | $0.01 | below range | $61.79 | median price of the same kind of item |
| Home | 5230946313 DPLY DEMO KEUR BRWR KELIT BRSH SLTE SHELL | $0.01 | below range | $30.00 | median price of its category |
| Home | 5232316310 Chefman Barista Pro Espresso Machine - Black POP Westrock Display | $0.01 | below range | $61.79 | median price of the same kind of item |
| Home | 5258440303 Cuisinart 12 Cup Coffee Maker Display, DCC-1220BKSDIS | $0.01 | below range | $54.22 | comparable item: Cuisinart DCC-2850FR 12-Cup Coffee maker |
| Home | 5258440304 Cuisinart 14 Cup Coffee Maker Display, DCC-3200WMDIS | $0.01 | below range | $54.22 | comparable item: Cuisinart DCC-2850FR 12-Cup Coffee maker |
| Home | 5258490260 CUISIN Air Fryer TOV-70 NWD | $0.01 | below range | $10.10 | comparable item: Mainstays Air Fryer Nwd |
| Home | 5258490290 CUISIN 2STOST SS NWD | $0.01 | below range | $17.96 | median price of its category |
| Home | 5262667294 ENV120BG OMNI Display | $0.01 | below range | $30.00 | median price of its category |
| Home | 5262667435 AIR FRYER DUAL DSP, DSPSL400WMP | $0.01 | below range | $68.76 | median price of the same kind of item |
| Home | 5262667436 AIR FRYER DSP, DSPAF180WMP | $0.01 | below range | $68.76 | median price of the same kind of item |
| Home | 5262667755 Ultima Cosa Semi Automatic Espresso Machine Display with Wooden Base | $0.01 | below range | $61.79 | median price of the same kind of item |
| Home | 5262667780 COFFEE MAKER DSP, XCE250 | $0.01 | below range | $53.65 | comparable item: Hamilton Beach 44559 Coffee Maker |
| Home | 5265004999 COFFEE MAKER DSP, XCFP300WM | $0.01 | below range | $36.99 | median price of the same kind of item |
| Home | 5265054000 COFFEE MAKER DSP, XCM300WM | $0.01 | below range | $36.99 | median price of the same kind of item |
| Home | 5265054199 Nespresso Pop Blk WR Wood Display | $0.01 | below range | $17.96 | median price of its category |
| Home | 5265054200 Nespresso Next by Delonghi Wood Display | $0.01 | below range | $17.96 | median price of its category |
| Home | 5265533635 CUISIN 4STOST SS NWD | $0.01 | below range | $17.96 | median price of its category |
| Home | 5275804758 DPLY DEMO KEUR BRWR KCFES BLK SHELL | $0.01 | below range | $30.00 | median price of its category |
| Home | 5275954304 INP 7.5QT PRESSURE NWD | $0.01 | below range | $81.05 | comparable item: Instant Pot 6QT Easy 3-in-1 Slow Cooker, Pressure  |
| Home | 5280863450 DPLY DEMO KEUR BRWR KEXPE RED SHELL | $0.01 | below range | $30.00 | median price of its category |
| Home | 5285700144 DSPWD260WMP SHARK HYDROVAC DISPLAY | $0.01 | below range | $0.98 | comparable item: Shark Upright Vacuum Display, DSPZU50WMP |
| Home | 5314190686 Ninja Thirsti Drink System Display POD Rack DSPWCFPWM6 | $0.01 | below range | $8.85 | median price of the same kind of item |
| Home | 5329710759 Display Smart Robot Vacuum with LIDAR | $0.01 | below range | $40.11 | median price of the same kind of item |
| Home | 5340416056 Display Nespresso VertuoPlus | $0.01 | below range | $17.96 | median price of its category |
| Home | 5347546854 Ninja® Slushi Professional Frozen Drink Maker Display, DSPFS300WMP | $0.01 | below range | $29.92 | comparable item: Ninja Frozen Treat and Drink Maker |
| Home | 5347596849 Cuisinart Elemental 8 Cup Food Processor Display, FP-8SVWMDIS | $0.01 | below range | $99.95 | comparable item: Cuisinart FP8GMP1 Elemental 8-Cup Food Processor |
| Home | 5373792356 Beautiful PowerExact 2.0 Blender, White Icing by Drew Barrymore NON-WO | $0.01 | below range | $34.00 | median price of the same kind of item |
| Home | 5378440035 Beautiful 3.5 QT Stand Mixer, White Icing by Drew Barrymore NON-WORKIN | $0.01 | below range | $69.94 | median price of the same kind of item |
| Home | 5525927838 Beast Blender | Ultimate Blending Bundle (Cloud White) DSP | $0.01 | below range | $34.00 | median price of the same kind of item |
| Home | 5532480271 nutribullet Ultra NB10500 Display | $0.01 | below range | $93.32 | comparable item: Nutribullet NB-50200 Select 2.0 |
| Home | 5534421021 MC Steam Espresso DISPLAY | $0.01 | below range | $21.91 | median price of the same kind of item |
| Home | 5534528391 Ninja Handheld Blender BC200 DSP | $0.01 | below range | $69.00 | comparable item: Ninja Warrior Handheld Blender |
| Home | 5548787422 MC Steam Espresso WOOD DISPLAY | $0.01 | below range | $21.91 | median price of the same kind of item |
| Home | 5555993878 Chefman Espresso Machine with Grinder Wood Display | $0.01 | below range | $61.79 | median price of the same kind of item |
| Home | 5671224294 MS Certified Glass Blender with Versatile Speeds and Accessories | $0.01 | below range | $11.16 | comparable item: MS GLASS BLENDER DIS |
| Home | 5673571363 Beast Mini® Blender Plus (Sand) DSP | $0.01 | below range | $34.00 | median price of the same kind of item |
| Home | 5685809422 Beast Blender | Ultimate Blending Bundle (Carbon Black) DSP | $0.01 | below range | $34.00 | median price of the same kind of item |
| Home | 5689657075 Beast Mini® Blender Plus (Mist) DSP | $0.01 | below range | $34.00 | median price of the same kind of item |
| Home | 5737469293 Chefman Espresso Machine with Grinder Display | $0.01 | below range | $61.79 | median price of the same kind of item |
| Home | 5878999065 EMERGE ALL TERRAIN PET DISPLAY WMT | $0.01 | below range | $30.00 | median price of its category |
| Home | 5954390113 Shark POWERDETECT Upright Vacuum Cleaner Display, DSPAZ4002WMP | $0.01 | below range | $37.98 | median price of the same kind of item |
| Home | 6005476296 Nutribullet 2FT Display | $0.01 | below range | $17.96 | median price of its category |
| Home | 6245902413 ONEPWR EVOLVE PET ELITE BUNDLE DISPLAY WMT | $0.01 | below range | $30.00 | median price of its category |
| Home | 6315410877 Shark Steam Sweep Mop Display, DSPSD200WMP | $0.01 | below range | $99.99 | comparable item: STEAM MOP 4.0 |
| Home | 6331965951 DISPLPAY UNIT FOR - LG NeoChef™ 1.5 cu. ft. Countertop Microwave with  | $0.01 | below range | $89.99 | comparable item: LG LMC0975ST - 0.9 Cu Ft NeoChef Counter Top Micro |
| Home | 6379954286 Shark Primus Cordless Display, DSPIP1250WMP | $0.01 | below range | $0.98 | comparable item: Shark Upright Vacuum Display, DSPZU50WMP |
| Home | 6471711713 Portable Carpet Cleaner Machine Shark StainStriker HairPro Pet Portabl | $0.01 | below range | $18.05 | median price of the same kind of item |
| Home | 6495613007 Shark Floor Cleaning Machine CarpetXpert HairPro Pet with StainStriker | $0.01 | below range | $14.03 | median price of the same kind of item |
| Home | 6532566297 NWD - Non- George Foreman 4-Serving Removable Plate Grill and Panini,  | $0.01 | below range | $45.82 | comparable item: George Foreman 4-Serving Removable Plate Grill and |
| Home | 6536051238 NWD - Non- George Foreman Beyond Grill 7in1 Electric Indoor Grill and  | $0.01 | below range | $68.76 | median price of the same kind of item |
| Home | 6551306208 NWD - Non- George Foreman 2 Serving Contact Grill | $0.01 | below range | $44.97 | comparable item: George Foreman 2-In-1 5 Serving Grill |
| Home | 6612614115 NWD - Non- George Foreman Contact Smokeless - Ready Grill, Family Size | $0.01 | below range | $29.99 | median price of the same kind of item |
| Home | 8170053016 GOUR 4.5Q SLWCK NWD | $0.01 | below range | $17.96 | median price of its category |
| Home | 9793372419 TREND POD BACKER | $0.01 | below range | $12.97 | comparable item: TREND POD DISPLAY MASTER DUBH53615VWM |
| Home | 9835918588 Trend Pod Acrylic Stand | $0.01 | below range | $12.97 | comparable item: TREND POD DISPLAY MASTER DUBH53615VWM |
| Home | 12998854355 Ninja Pod Rack Graphic Display Refresh, INSWCFDIS8WM | $0.01 | below range | $17.96 | median price of its category |
| Home | 13035519710 Chef iQ Smart Toaster Oven Air Fryer Display NG | $0.01 | below range | $84.06 | comparable item: Chefman 18L Toaster Oven Air Fryer, New |
| Home | 13052761043 Chef iQ Smart Thermometer 1-Probe Display | $0.01 | below range | $99.67 | comparable item: Chef iQ Smart Thermometer |
| Home | 13067062469 Chef iQ 6 Quart Smart Multicooker Display NG | $0.01 | below range | $17.96 | median price of its category |
| Home | 13106605163 SpinWave SmartSteam NWD | $0.01 | below range | $30.00 | median price of its category |
| Home | 13289508019 Black + Decker Food Processor Display | $0.01 | below range | $46.97 | comparable item: Black & Decker Bd 8 Cup Food Processor |
| Home | 13324413786 BJ3 Non-Working Standard Display | $0.01 | below range | $17.96 | median price of its category |
| Home | 13338066927 DPLY SLED KEUR BRWR KEXPE V2 RED WMT | $0.01 | below range | $29.71 | median price of the same kind of item |
| Home | 13368363377 DPLY SLED KEUR BRWR KEXPE V2 TEAL WMT | $0.01 | below range | $29.71 | median price of the same kind of item |
| Home | 13377701873 PowerClean FurFinder NWD | $0.01 | below range | $30.00 | median price of its category |
| Home | 13388862126 DPLY SLED KEUR BRWR KEXPE V2 BLK WMT | $0.01 | below range | $29.71 | median price of the same kind of item |
| Home | 13393169935 BISSELL Revolution HydroSteam Upright Deep Cleaner NWD 4126 | $0.01 | below range | $89.01 | comparable item: BISSELL Powersteamer Powerbrush Upright Deep Clean |
| Home | 13393219536 BISSELL CrossWave Edge NWD 4158 | $0.01 | below range | $1.00 | comparable item: BISSELL CrossWave HydroSteam NWD 3632 |
| Home | 13396417284 BISSELL CrossWave OmniEdge NWD 4170 | $0.01 | below range | $1.00 | comparable item: BISSELL CROSSWAVE HF3 NWD |
| Home | 13407954849 BISSELL PowerForce PowerBrush NWD 3956 | $0.01 | below range | $91.00 | comparable item: Bissell Bi Powerforce Helix Turbo Rewind Nwd |
| Home | 13411753859 PowerClean NWD | $0.01 | below range | $1.00 | comparable item: BISSELL CROSSWAVE HF3 NWD |
| Home | 13423210023 BISSELL Little Green Mini Portable Deep Cleaner NWD 4101 | $0.01 | below range | $75.00 | comparable item: Bissell Little Green Select Portable Carpet Cleane |
| Home | 13483066236 GAIA BLACK DISPLAY | $0.01 | below range | $69.00 | comparable item: SodaStream Gaia Sparkling Water Maker Bundle, Blac |
| Home | 13622569141 Nespresso Vertuo POP White Coffee and Espresso Maker | $0.01 | below range | $99.00 | comparable item: Nespresso by DeLonghi Vertuo Pop+ Deluxe Coffee an |
| Home | 13658407425 eufy IndoorCam C220 Display | $0.01 | below range | $30.00 | median price of its category |
| Home | 13743871453 DISPLAY DUUD76211VWM | $0.01 | below range | $30.00 | median price of its category |
| Home | 13777205136 Ninja Creami Swirl Display | $0.01 | below range | $17.96 | median price of its category |
| Home | 13842116692 DISPLAY DUUH77410VWM | $0.01 | below range | $12.97 | comparable item: TREND POD DISPLAY MASTER DUBH53615VWM |
| Home | 14173473433 Ninja Creami Swirl Display | $0.01 | below range | $0.98 | comparable item: Ninja Creami Display - XNC300BL |
| Home | 14267867363 Ninja Drip/Coffeemaker Display | $0.01 | below range | $30.00 | comparable item: Proctor-Silex 48571 Automatic Drip Coffeemaker |
| Home | 14269255245 PowerXL StirMax Display | $0.01 | below range | $17.96 | median price of its category |
| Home | 14284357312 Ninja Drip/Coffeemaker Display | $0.01 | below range | $30.00 | comparable item: Proctor-Silex 48571 Automatic Drip Coffeemaker |
| Home | 14522524949 Ninja Espresso Display | $0.01 | below range | $42.37 | median price of the same kind of item |
| Home | 14526509827 Ninja Single Serve Brewer Display | $0.01 | below range | $44.99 | comparable item: TRU Single Serve Brewer |
| Home | 14584273355 new display | $0.01 | below range | $30.00 | median price of its category |
| Home | 14603474727 new display | $0.01 | below range | $30.00 | median price of its category |
| Home | 14609117856 new display | $0.01 | below range | $30.00 | median price of its category |
| Home | 14609167619 new display | $0.01 | below range | $30.00 | median price of its category |
| Home | 14613958917 new display | $0.01 | below range | $30.00 | median price of its category |
| Home | 14614008894 new display | $0.01 | below range | $30.00 | median price of its category |
| Home | 14617104925 new display | $0.01 | below range | $30.00 | median price of its category |
| Home | 14620013239 new display | $0.01 | below range | $30.00 | median price of its category |
| Home | 14620811860 new display | $0.01 | below range | $30.00 | median price of its category |
| Home | 14621614137 new display | $0.01 | below range | $30.00 | median price of its category |
| Home | 14692812182 DPLY SLED KEUR BRWR MINIB DUSTY ROSE | $0.01 | below range | $29.71 | median price of the same kind of item |
| Home | 14717122146 Caffeinator Dual Brew Coffee Maker Display | $0.01 | below range | $36.99 | median price of the same kind of item |
| Home | 14737472657 Chef iQ Smart Thermometer 1 V3 Probe Display | $0.01 | below range | $99.67 | comparable item: Chef iQ Smart Thermometer |
| Home | 14754808945 Caffeinator Dual Brew Coffee Machine | $0.01 | below range | $18.88 | median price of the same kind of item |
| Home | 14760367586 bella 4 QT Slim Air Fryer, Oatmilk, NON-WORKING DISPLAY | $0.01 | below range | $50.51 | comparable item: BELLA 4.6 QT AIR FRYER, BLACK |
| Home | 14768903848 Beautiful 10 in 1 Multi-Cooker, White Icing, NON-WORKING DISPLAY | $0.01 | below range | $11.26 | median price of the same kind of item |
| Home | 14771261728 PowerXL AirMax AirFryer 6.3qt Display | $0.01 | below range | $0.98 | comparable item: PowerXL AirMax AirFryer 8qt Display |
| Home | 14787568015 Chef iQ Mini Oven Display | $0.01 | below range | $69.99 | comparable item: GreenLife Mini Oven, Turquoise |
| Home | 14803255002 Chefman 6 Qt. Stainless Steel Air Fryer Display | $0.01 | below range | $68.76 | median price of the same kind of item |
| Home | 14812315402 Crispinator 8 Qt. Air Fryer Display | $0.01 | below range | $99.99 | comparable item: Chefman Crispinator Air Fryer 1700W, 8 Qt, Concret |
| Home | 15095152018 GOURMIA 7Q PAN AIRFRY NWD | $0.01 | below range | $17.96 | median price of its category |
| Home | 15107716433 Smart Touch 4-Slice Digital Toaster Display | $0.01 | below range | $41.52 | comparable item: Chefman Smart Touch 2 Slice Digital Toaster with 6 |
| Home | 15113322969 DUBH59010VWM DISPLAY | $0.01 | below range | $12.97 | comparable item: TREND POD DISPLAY MASTER DUBH53615VWM |
| Home | 15143911170 GO Slim 150 NWD | $0.01 | below range | $30.00 | median price of its category |
| Home | 15145118782 GO Pet 303 NWD | $0.01 | below range | $30.00 | median price of its category |
| Home | 15152559919 Smart Touch 2-Slice Digital Toaster Display | $0.01 | below range | $41.52 | comparable item: Chefman Smart Touch 2 Slice Digital Toaster with 6 |
| Home | 15163562399 DPLY SLED KEUR BRWR KEEPL GRAY WMT | $0.01 | below range | $29.71 | median price of the same kind of item |
| Home | 15451862031 Magic Bullet 4ft Display | $0.01 | below range | $17.96 | median price of its category |
| Home | 15460306250 Nutribullet 4ft Display | $0.01 | below range | $17.96 | median price of its category |
| Home | 15616507536 Ninja Thirsti 3.0 NWD | $0.01 | below range | $29.98 | comparable item: Ninja Thirsti CO2 60ML Bottle |
| Home | 15779019720 Display MC Pro Sage- DSPMC2000WMP | $0.01 | below range | $11.18 | median price of the same kind of item |
| Home | 15827010325 Display French Door Oven- DSPFO100WMP | $0.01 | below range | $17.96 | median price of its category |
| Home | 15921556088 Ninja Traditional Blender Display- INSMTR8WMP1 | $0.01 | below range | $34.00 | median price of the same kind of item |
| Home | 15923414312 Ninja Traditional Blender Display- INSMTR12WMP1 | $0.01 | below range | $34.00 | median price of the same kind of item |
| Home | 15931565314 Blender Display | $0.01 | below range | $7.79 | comparable item: Blender Display |
| Home | 16201015739 DUUH77310VWM Windtunnel Upright Display Wmt | $0.01 | below range | $30.00 | median price of its category |
| Home | 16308473709 Shark Navigator Robot-DSPRV2100WMP | $0.01 | below range | $30.00 | median price of its category |
| Home | 16336920403 Shark DetectPro with DuoClean Detect and Lift-Away- DSPLA800WMP | $0.01 | below range | $30.00 | median price of its category |
| Home | 16340767294 Shark Navigator Robot-DSPRV2100AEWM | $0.01 | below range | $30.00 | median price of its category |
| Home | 16341267341 Shark® PowerDetect™ Corded Stick Vacuum Ultra-Light Display - DSPHZ400 | $0.01 | below range | $99.00 | comparable item: Shark Ultra-Light Corded Stick Vacuum |
| Home | 16353618234 Shark® PowerPro™ Flex Reveal Cordless Vacuum NWD - DSPIZ380HWMP | $0.01 | below range | $40.11 | median price of the same kind of item |
| Home | 16360602638 Shark Navigator Robot Display - INSRV2100WM | $0.01 | below range | $30.00 | median price of its category |
| Home | 16365114929 Shark® Cordless PowerDetect™ Clean & Empty System NWD - DSPIP3150WMP | $0.01 | below range | $30.00 | median price of its category |
| Home | 16366456734 FreeStyle Max Cordless Stick Vacuum NWD - DSPSV2000WMP | $0.01 | below range | $77.11 | comparable item: Shark Navigator Freestyle Cordless Stick Vacuum, S |
| Home | 16367510085 StainStriker HX100 Display - DSPHX100WMP | $0.01 | below range | $0.98 | comparable item: Shark Upright Vacuum Display, DSPZU50WMP |
| Home | 16369355719 Shark Detect Lift Away ADV Corded Upright Vacuum with PowerFins Detect | $0.01 | below range | $71.34 | comparable item: Shark Navigator Lift-Away ADV Upright Vacuum Clean |
| Home | 16431016438 PowerLifter Allergen Lift-Off NWD | $0.01 | below range | $53.71 | comparable item: BISSELL 29H3W Lift-Off Floors Bagless Vacuum |
| Home | 16431166954 HV Smartwash XL DIsplay DUFH62010VWM | $0.01 | below range | $30.00 | median price of its category |
| Home | 16526068607 SurfaceSense NWD | $0.01 | below range | $1.00 | comparable item: BISSELL CROSSWAVE HF3 NWD |
| Home | 16654209063 BISSELL SpinWave SmartSteam Scrubbing and Sanitizing Mop NWD 4359 | $0.01 | below range | $19.55 | median price of the same kind of item |
| Home | 17219166491 DSPBN300MTRWM | $0.01 | below range | $17.96 | median price of its category |
| Home | 17245971035 DSPBC200MTRWM | $0.01 | below range | $17.96 | median price of its category |
| Home | 17260100758 DSPBN400MTRWM | $0.01 | below range | $17.96 | median price of its category |
| Home | 17275711936 DSPTB400MTRWM | $0.01 | below range | $17.96 | median price of its category |
| Home | 17279613854 DSPJC150MTRWM | $0.01 | below range | $17.96 | median price of its category |
| Home | 17284665143 DSPBN75MTRWM | $0.01 | below range | $17.96 | median price of its category |
| Home | 17297260603 DSPBC100MTRWM | $0.01 | below range | $17.96 | median price of its category |
| Home | 17699066863 Dolphin (2026 Model) E10 Robotic Pool Vacuum Cleaner All Pools up to 3 | $0.01 | below range | $30.00 | median price of its category |
| Home | 17722219032 Dolphin (2026 Model) Explorer E20 Robotic Pool Vacuum Cleaner Pools up | $0.01 | below range | $30.00 | median price of its category |
| Home | 17763654336 Dolphin (2026 Model) Explorer E25 Wi-Fi Robotic Pool Vacuum Cleaner Po | $0.01 | below range | $30.00 | median price of its category |
| Home | 17777364607 Niya (2026 Model) Sonar Ray Robotic Pool Vacuum Cleaner Pools up to 26 | $0.01 | below range | $30.00 | median price of its category |
| Home | 18830070057 DPLY SLED KEUR BRWR KEXPE V2 STONE DISPLAY | $0.01 | below range | $29.71 | median price of the same kind of item |
| Home | 18956611851 Crockpot 7QT Slow Cooker Programmable Gray DISPLAY | $0.01 | below range | $22.37 | comparable item: Crockpot 4.5 qt Slow Cooker SCR450-S |
| Home | 19000857004 ECP3630 DISPLAY | $0.01 | below range | $17.96 | median price of its category |
| Home | 19180408122 Display Analog Flip Oven - DSPSP050WMP | $0.01 | below range | $17.96 | median price of its category |
| Home | 19195868995 Display Pressure Cooker Sage - DSPPC200WMP | $0.01 | below range | $11.18 | median price of the same kind of item |
| Home | 19196053271 Display Crispi Pro Station - DSPAS100WHWM | $0.01 | below range | $0.98 | comparable item: Ninja Crispi Pro Display - XFN100WMPK |
| Home | 19202452862 Display Digital Flip Oven - DSPSP140 | $0.01 | below range | $17.96 | median price of its category |
| Home | 19955119522 Shark Corded Stick Vacuum Display, DSPTV300WMP | $0.01 | below range | $99.00 | comparable item: Shark Ultra-Light Corded Stick Vacuum |
| Home | 19962874942 Ninja Mini Luxe Café | $0.01 | below range | $30.00 | median price of its category |
| Home | 19972350733 Shark Cordless Stick Vacuum Display, DSPBU3620WMP | $0.01 | below range | $40.11 | median price of the same kind of item |
| Home | 19979417315 Shark Cordless Stick Vacuum Display, DSPIA3140WMP | $0.01 | below range | $40.11 | median price of the same kind of item |
| Home | 19983302589 Shark Corded Stick Vacuum Display, DSPZS500WMP | $0.01 | below range | $99.00 | comparable item: Shark Ultra-Light Corded Stick Vacuum |
| Home | 19983765249 Shark Cordless Stick Display, DSPIP1251WMP | $0.01 | below range | $0.98 | comparable item: Shark Upright Vacuum Display, DSPZU50WMP |
| Home | 19985764550 Shark Cordless Stick Vacuum Display, DSPIZ370HWMP | $0.01 | below range | $77.11 | comparable item: Shark Navigator Freestyle Cordless Stick Vacuum, S |
| Home | 19987411603 Shark Upright Vacuum Display, DSPLA802WMP | $0.01 | below range | $40.11 | median price of the same kind of item |
| Home | 19991805167 Shark Upright Vacuum Display, DSPLX5002WMP | $0.01 | below range | $40.11 | median price of the same kind of item |
| Home | 19993218850 Shark Cordless Stick Vacuum Display, DSPBU1620WMP | $0.01 | below range | $40.11 | median price of the same kind of item |
| Home | 20002467900 Shark Robot Display, DSPRVB100Z1WM | $0.01 | below range | $30.00 | median price of its category |
| Home | 20031568320 NINJA 4FT BRAND DSP NWD - INSMTR4WMP1 | $0.01 | below range | $0.98 | comparable item: AIR FRYER DSP, DSPAF140WMP |
| Home Improvement | 27677259 Scott Hand Sanitizer Foam 40.6 fl oz (1200 mL) - Bacteria Remover - Ha | $98.87 | far below comparable items | $36.00 | comparable item: Dial Hand Sanitizer Foam Refill 40.6 fl oz (1200 m |
| Home Improvement | 100539248 uOffice Advanced Gel Hand Antiseptic Agent Moisturizing Aloe Vera (24  | $94.44 | far below comparable items | $6.43 | comparable item: uOffice Advanced Gel Hand Antiseptic Agent Moistur |
| Home Improvement | 657178324 Soft Care Instant Foam Hand Sanitizer 532 mL Pump Bottle, Clear,Alcoho | $93.58 | far below comparable items | $5.98 | median price of the same kind of item |
| Home Improvement | 146173448 Hand Sanitizer, 8 Fluid Ounce | $88.99 | far below comparable items | $0.88 | comparable item: Equate 8 fl. oz. Hand Sanitizer |
| Home Improvement | 46059217 Kutol Foam Instant Hand Sanitizer, 950 ml Pump, Clear, Pack of 8 | $84.08 | far below comparable items | $5.98 | median price of the same kind of item |
| Home Improvement | 305002116 Back to Business Hand Sanitizer package approved by FDA and WHO | $83.08 | far below comparable items | $32.00 | comparable item: WHO and FDA approved Bluegrass Distillers Hand San |
| Home Improvement | 952522557 Water Labs Hand Sanitizer 8 oz | $83.08 | far below comparable items | $1.48 | comparable item: Swan Hand Sanitizer, 8 oz |
| Home Improvement | 459044513 CanDo Hand Sanitizer, 16 oz., Case of 8 | $82.50 | far below comparable items | $5.98 | median price of the same kind of item |
| Home Improvement | 534573452 Full Spectrum Hemp Hand Sanitizer Spray | 6 oz. | Fresh Citrus |5-Pack | $79.99 | far below comparable items | $19.99 | comparable item: Full Spectrum Hemp Hand Sanitizer Spray | 6 oz. |  |
| Home Improvement | 46059253 Kutol Products 1298172 Alcohol-Free Foaming Hand Sanitizer, 950 ml Pum | $70.28 | far below comparable items | $47.41 | comparable item: Kutol Products 1298173 Alcohol-Free Foaming Hand S |
| Home Improvement | 46059496 Kutol Gel Instant Hand Sanitizer, 950 ml Pump, Clear, Pack of 8 | $70.26 | far below comparable items | $7.99 | comparable item: MedZone Hand Sanitizer Gel with Pump |
| Home Improvement | 241514938 NuuxSan Instant Antibacterial Hand Sanitizer Gel, 8 fl oz Flip Top Bot | $69.23 | far below comparable items | $5.98 | median price of the same kind of item |
| Home Improvement | 434517046 Water Labs Hand Sanitizer 6 oz | $69.23 | far below comparable items | $1.48 | comparable item: Swan Hand Sanitizer, 8 oz |
| Home Improvement | 46059487 Kutol Products 1329968 Instant Gel Hand Sanitizer, 64 oz Pump, Clear - | $68.99 | far below comparable items | $7.99 | comparable item: MedZone Hand Sanitizer Gel with Pump |
| Home Improvement | 989910546 Dial, DIA16694, FIT Touch-Free Hand Sanitizer Foam, 3 / Carton, Clear, | $66.99 | far below comparable items | $29.97 | comparable item: Dial Hand Sanitizer Foam Refill 40.6 fl oz (1200 m |
| Home Improvement | 277387309 Plant Therapy Essential Oils Unscented Hand Sanitizer 8 oz 8-Pack | $64.95 | far below comparable items | $34.95 | comparable item: Plant Therapy Essential Oils Unscented Hand Saniti |
| Home Improvement | 566800817 Plant Therapy Essential Oils Germ Fighter Hand Sanitizer 8 oz 8-Pack | $64.95 | far below comparable items | $34.95 | comparable item: Plant Therapy Essential Oils Germ Fighter Hand San |
| Home Improvement | 118269591 Hand Sanitizer with Aloe Vera (1 Gallon) ��� 70% Alcohol Based Liquid  | $61.11 | far below comparable items | $5.98 | median price of the same kind of item |
| Home Improvement | 290541164 SC Johnson, SJN55851CT, InstantFOAM Non-Alcohol Hand Sanitizer, 12 / C | $60.36 | far below comparable items | $19.47 | comparable item: Kleenex Alcohol-Free Foam Hand Sanitizer, 1,200 ml |
| Home Improvement | 527010602 Breeze Hand Sanitizer Gel 12 Pack with Aloe Vera. Kill Germs and Sanit | $58.57 | far below comparable items | $21.25 | comparable item: Equate Aloe Vera Hand Sanitizer, 12 fl oz |
| Home Improvement | 46059236 Kutol Instant Hand Sanitizer, 1.7 Ounces, Clear, Pack of 24 | $58.40 | far below comparable items | $2.97 | comparable item: Pfizer Purell Instant Hand Sanitizer, 8 oz |
| Home Improvement | 590318401 Celebrations Fix Single Bucket 1ct W/bucket | $0.01 | below range | $15.54 | median price of its category |
| Household Essentials | 25915783 Flowtron Portable Indoor Fly Trap, Outdoor, 500 Sq Ft, Dual Lure, Mosq | $149.99 | far below comparable items | $3.89 | median per-unit price of comparable items |
| Household Essentials | 15207441 Solo Cup Company 6RBU Bare Treated Paper Cone Water Cups, 6 Oz, White, | $149.95 | far below comparable items | $14.32 | median price of the same kind of item |
| Household Essentials | 790563263 Downy 20pc Dwygain Bead Sk | $149.40 | far below comparable items | $15.00 | comparable item: Refresh Your Car 36pc Ryc 36ct Sk |
| Household Essentials | 882517594 Zogics Cleaning Wipes, Z1000-4, (4 rolls/case) | $148.95 | far below comparable items | $5.19 | comparable item: Whirlpool Cleaning Wipes, 8212510A |
| Household Essentials | 4744592 ER-L515 Lithium Ion Notebook Battery | $147.92 | far below comparable items | $118.88 | comparable item: Lithium Ion Notebook Battery |
| Household Essentials | 771456419 Durable 18650 4000mAh 3.7V Original New Rechar geable lii on Battery F | $147.19 | far below comparable items | $124.46 | comparable item: Durable 18650 4000mAh 3.7V Original New Rechar gea |
| Household Essentials | 1158888224 Genuine Joe Heavy-duty Metal Dustpan - 12" Wide - Metal Pan - Black -  | $146.53 | far below comparable items | $78.85 | comparable item: Genuine Joe Lobby Dust Pan - 12" Wide - 30" Handle |
| Household Essentials | 596224528 Durable 18650 4000mAh 3.7V Original New Rechar geable lii on Battery F | $146.35 | far below comparable items | $124.46 | comparable item: Durable 18650 4000mAh 3.7V Original New Rechar gea |
| Household Essentials | 21932853 Unger Pro Window Cleaning Kit w/8ft Pole Scrubber Squeegee Scraper Spo | $145.40 | far below comparable items | $7.33 | median price of the same kind of item |
| Household Essentials | 1993206857 Solo Plastic Disposable Cups - 12 Fl Oz - 20 / Carton - Clear - Pete P | $142.50 | far below comparable items | $50.99 | comparable item: Genuine Joe Clear Plastic Cups - 20 / Pack - 12 Fl |
| Household Essentials | 1539878968 6 1/4 in. Reflections Design Heavyweight Plastic Spoons - Silver (600/ | $142.01 | far below comparable items | $67.33 | comparable item: WNA 610155 Heavyweight Plastic Forks, Reflections  |
| Household Essentials | 1360660714 Genuine Joe Retractable Feather Duster - Plastic Handle - 12 / Carton  | $141.69 | far below comparable items | $12.19 | comparable item: Boardwalk Retractable Feather Duster, 9" to 14" Ha |
| Household Essentials | 320338018 Seventh Generation, SEV22977CT, Laundry Detergent, 8 / Carton, White | $141.14 | far below comparable items | $129.56 | comparable item: Seventh Generation, SEV22803CT, Laundry Detergent, |
| Household Essentials | 40333938 Rubbermaid Commercial CirculAir 90 Solid Air Freshener & Deodorizer Re | $140.00 | far below comparable items | $1.76 | median per-unit price of comparable items |
| Household Essentials | 599591400 Hefty, RFPE84572CT, CinchSak 13 gal Tall Kitchen Bags, 270 / Carton, W | $139.79 | far below comparable items | $15.14 | median per-unit price of comparable items |
| Household Essentials | 19647294 Basement Watchdog Emergency Standby Battery, 6 Hours | $139.24 | far below comparable items | $12.57 | median price of the same kind of item |
| Household Essentials | 173827147 HE Low Sudsing Detergent for Front Loaders | $139.00 | far below comparable items | $36.99 | comparable item: HE Low Sudsing Detergent for Front Loaders |
| Household Essentials | 285827808 Durable 18650 4000mAh 3.7V Original New Rechar geable lii on Battery F | $138.99 | far below comparable items | $124.46 | comparable item: Durable 18650 4000mAh 3.7V Original New Rechar gea |
| Household Essentials | 1600441390 Gmt Radial Steel Wool Pads, Grade 2 (coarse): Stripping/scrubbing, 20" | $138.80 | far below comparable items | $40.31 | comparable item: Gmt Industrial-Quality Steel Wool Hand Pads, #1 Me |
| Household Essentials | 21489084 Crc Contact Cleaner,Aerosol Can,Alcohol 02130 02130 ZO-G4061163 | $138.62 | far below comparable items | $11.40 | median price of the same kind of item |
| Household Essentials | 156784075 Kleenex - Paper towel - 425 ft - white | $136.68 | far below comparable items | $10.47 | comparable item: Rubbermaid Paper Towel Holder, White |
| Household Essentials | 21068443 Duracell Coppertop Battery C Cell Bulk, 72 Per Case | $136.00 | far below comparable items | $116.90 | comparable item: Energizer 9V Cell Alkaline Battery EN22 72 per Cas |
| Household Essentials | 1544838636 Impact Products Telescopic Lambswool Duster - 12" Handle Length - 34"  | $136.00 | far below comparable items | $11.94 | comparable item: Impact Products Adjustable Lambswool Duster 60" Ov |
| Household Essentials | 47133583 Lithium Coin Battery 2450, 36/Carton | $135.41 | far below comparable items | $7.26 | comparable item: Duracell CR2032 Lithium Coin Battery, 3 V, 2-Count |
| Household Essentials | 857280521 Briggs and Stratton 193463GS Battery | $135.41 | far below comparable items | $2.99 | comparable item: Renata SA 321 Battery |
| Household Essentials | 298274255 Rechar geable Battery Durable 18650 4000mAh 3.7V Original New Rechar g | $133.84 | far below comparable items | $124.46 | comparable item: Durable 18650 4000mAh 3.7V Original New Rechar gea |
| Household Essentials | 338142749 2017 New Durable 18650 4000mAh 3.7V Original New Rechar geable lii on  | $133.64 | far below comparable items | $124.46 | comparable item: Durable 18650 4000mAh 3.7V Original New Rechar gea |
| Household Essentials | 54891119 Handi-Foil 2060-30-500 5.13 in. x 7.06 in. x 1.69 in. Aluminum Pan wit | $133.54 | far below comparable items | $8.01 | median price of the same kind of item |
| Household Essentials | 552441757 1pc 18650 4000mAh 3.7V Original New Rechar geable lii on Battery For F | $133.34 | far below comparable items | $124.46 | comparable item: Durable 18650 4000mAh 3.7V Original New Rechar gea |
| Household Essentials | 174229588 Duracell, DURMN1500B2ZCT, Coppertop Alkaline AA Battery 2-Packs, 112 / | $133.02 | far below comparable items | $59.66 | comparable item: Duracell, DURMN2400B8ZCT, Coppertop Alkaline AAA B |
| Household Essentials | 164048525 2017 New Durable 18650 4000mAh 3.7V Original New Rechar geable lii on  | $132.99 | far below comparable items | $124.46 | comparable item: Durable 18650 4000mAh 3.7V Original New Rechar gea |
| Household Essentials | 55149945 Reynolds Wrap Metro Aluminum Foil Roll, Lighter Gauge Standard, 18" x  | $132.18 | far below comparable items | $23.49 | comparable item: Reynolds Wrap Aluminum Foil (175 Square Foot Roll, |
| Household Essentials | 418428096 18650 4000mAh 3.7V Rechar geable lii on Battery For Flashlight | $131.98 | far below comparable items | $106.89 | comparable item: 18650 4000mAh 3.7V Rechar geable lii on Battery Fo |
| Household Essentials | 480133804 18650 4000Mah 3.7V Rechar geable lii on Battery For Flashlight | $131.98 | far below comparable items | $106.89 | comparable item: 18650 4000mAh 3.7V Rechar geable lii on Battery Fo |
| Household Essentials | 466217606 2 PCS 18650 4000mAh 3.7V Rechar geable lii on Battery For Flashlight | $131.97 | far below comparable items | $3.00 | comparable item: Rechar geable Battery 4 PCS 14500 3.7V 2300Mah Rec |
| Household Essentials | 927406055 18650 4000mAh 3.7V Rechar geable lii on Battery For Flashlight | $131.97 | far below comparable items | $106.89 | comparable item: 18650 4000mAh 3.7V Rechar geable lii on Battery Fo |
| Household Essentials | 118534060 Timemist Classic Metered Aerosol Fragrance Dispenser, White | $131.73 | far below comparable items | $62.32 | comparable item: 3.4 in. x 3.4 in. x 8.25 in. Plus Metered Aerosol  |
| Household Essentials | 198050149 Durable 18650 4000mAh 3.7V Original New Rechar geable lii on Battery F | $130.96 | far below comparable items | $124.46 | comparable item: Durable 18650 4000mAh 3.7V Original New Rechar gea |
| Household Essentials | 47335948 HFA INC Medallion Interfolded Foil Sheets 12 x 10 3/4 500/Box 6 Box/Ca | $129.99 | far below comparable items | $9.32 | median price of the same kind of item |
| Household Essentials | 2667949 Lithium Ion Notebook Battery | $129.87 | far below comparable items | $118.88 | comparable item: Lithium Ion Notebook Battery |
| Household Essentials | 2667951 Lithium Ion Notebook Battery | $129.87 | far below comparable items | $118.88 | comparable item: Lithium Ion Notebook Battery |
| Household Essentials | 48947433 Suede Cleaner Kit, Nubuck Shoe Cleaner with Brush & Towel, Removes Dir | $129.00 | far below comparable items | $11.40 | median price of the same kind of item |
| Household Essentials | 4744607 Lithium Ion Notebook Battery | $128.93 | far below comparable items | $118.88 | comparable item: Lithium Ion Notebook Battery |
| Household Essentials | 4744608 Lithium Ion Notebook Battery | $128.93 | far below comparable items | $118.88 | comparable item: Lithium Ion Notebook Battery |
| Household Essentials | 1821507504 Kleenex Trusted Care Tissues - 2 Ply - 8.20" X 8.40" - White - Soft, S | $128.83 | far below comparable items | $8.80 | comparable item: Kleenex Trusted Care Facial Tissues, 4 Flat Boxes, |
| Household Essentials | 509117799 Suma Break-Up Heavy-Duty Foaming Grease-Release Cleaner 1500Ml Bottle  | $128.09 | far below comparable items | $9.35 | comparable item: Suma Break-Up Heavy Duty Foaming Grease-Release Cl |
| Household Essentials | 144069931 PREUP Electric Spin Scrubber, Cordless Bathroom Scrubber with 6 Replac | $126.99 | far below comparable items | $42.68 | comparable item: BENTISM Electric Spin Scrubber 360 Cordless Shower |
| Household Essentials | 434325070 SereneLife PSLBZ58 - Electric Bug Zapper - Indoor/Outdoor Mosquito & F | $126.55 | far below comparable items | $59.99 | comparable item: SereneLife Outdoor UV Bug Zapper, Hanging Electric |
| Household Essentials | 102252763 Guildware Heavyweight Plastic Forks, Black, 1000/Carton | $126.36 | far below comparable items | $26.99 | comparable item: Heavyweight Plastic Cutlery Forks, White, 6.41", 5 |
| Household Essentials | 665916913 Dawn Professional HD Degreaser | $126.03 | far below comparable items | $8.66 | median price of the same kind of item |
| Household Essentials | 764727211 Downy Coin Vend Liquid Fabric Softener Single-Use Packet April Fresh 1 | $126.02 | far below comparable items | $7.97 | median price of the same kind of item |
| Household Essentials | 20251712181 Aenkyo Solar Bug Zapper Outdoor, 2 Pack, 4500V Mosquito & Fly Zapper,  | $125.99 | far below comparable items | $65.99 | comparable item: Aenkyo Solar Bug Zapper Outdoor, 4500V Mosquito &  |
| Household Essentials | 900235854 Plink Garbage Disposer Cleaner and Deodorizer Lemon Scent, 40 Use (Pac | $125.80 | far below comparable items | $62.24 | comparable item: Plink Garbage Disposer Cleaner and Deodorizer Lemo |
| Household Essentials | 22855969 Rubbermaid Comm. SeBreeze Fragrance Can Refill - RCP5158000000 | $124.99 | far below comparable items | $11.32 | median price of the same kind of item |
| Household Essentials | 996072666 Scrub Daddy Sponge Daddy Dual-Sided Sponge 3 3/8 x 5.563 x 2 5/8 Assor | $123.79 | far below comparable items | $4.69 | comparable item: Scrub Daddy, Dual-sided Sponge Scrubber, 8 Count |
| Household Essentials | 187912817 Cleaning Makeup Brush Spray Clear Glass Spray Bottles Travel Things fo | $123.43 | far below comparable items | $10.70 | median price of the same kind of item |
| Household Essentials | 1219911924 Kleenex Naturals Facial Tissue - 8" X 8.40" - White - Virgin Fiber, Fi | $122.82 | far below comparable items | $6.32 | median price of the same kind of item |
| Household Essentials | 21936894 Scott High-Capacity Hard Roll 1 Ply - 8" x 1000 ft - 7.87" Roll Diamet | $122.00 | far below comparable items | $8.99 | median price of the same kind of item |
| Household Essentials | 47440455 Hfa Handi-Foil Medallion Interfolded 12 X10 Foil Sheet, 200 Count, 12  | $121.97 | far below comparable items | $9.32 | median price of the same kind of item |
| Household Essentials | 34157189 Bite Shield™ Protector 1/4 Acre Non-Propane Mosquito Trap | $121.06 | far below comparable items | $10.99 | median price of the same kind of item |
| Household Essentials | 998649296 Webster, WBIHAB6FK100CT, Handi-Bag Flap Tie Tall Kitchen Bags, 600 / C | $119.99 | far below comparable items | $12.61 | median per-unit price of comparable items |
| Household Essentials | 1405771925 Reynolds Food Packaging Pactivreynolds Standard Aluminum Foil - 18" Wi | $119.93 | far below comparable items | $8.98 | median price of the same kind of item |
| Household Essentials | 1695075753 Lysol ATBC 30CT SK | $119.10 | far below comparable items | $59.45 | comparable item: ONEMOP 40-SK |
| Household Essentials | 1055281612 No Tree 4.4 in. Diameter x 4.5 in. h Sugarcane Paper Bowls - Natural ( | $117.74 | far below comparable items | $6.52 | median price of the same kind of item |
| Household Essentials | 314201060 Timemist Air Freshener Refill,30 day,Citrus,PK12 | $117.22 | far below comparable items | $6.80 | comparable item: TimeMist Metered Air Freshener Refill |
| Household Essentials | 5007634109 Dynatrap LED Mosquito and Insect Trap for 1 Acre, Outdoor Electric Ins | $116.00 | far below comparable items | $39.99 | comparable item: Dynatrap 1/4 Acre Outdoor Mosquito and Insect Trap |
| Household Essentials | 134328557 Pactiv Translucent Plastic Cups, 16 Oz, Clear, 80 Cups Per Pack, Carto | $115.44 | far below comparable items | $16.84 | comparable item: Clear Plastic PETE Cups, 16oz, 50/Bag, 10 Bags/Car |
| Household Essentials | 5306628356 Pledge FF SDK 20ct | $113.00 | far below comparable items | $5.99 | median price of the same kind of item |
| Household Essentials | 457563520 Pledge 20pcpldg Mxd 20ct S | $111.60 | far below comparable items | $5.99 | median price of the same kind of item |
| Household Essentials | 1070525671 World Centric BOPA24 4.4 in. Diameter x 4.4 in. h Paper Bowls - White  | $111.52 | far below comparable items | $6.52 | median price of the same kind of item |
| Household Essentials | 16374915566 Glade Falliday Aerosol 48ct Walmart Sidekick | $109.00 | far below comparable items | $6.75 | median price of the same kind of item |
| Household Essentials | 1277161958 Griots Garage Ceramic Glass Cleaner - 22oz | $107.94 | far below comparable items | $19.74 | comparable item: Glass & Ceramic Stovetop Cleaner 12oz |
| Household Essentials | 105890545 Microburst 3000 Air Freshener Refill Variety Pack, 2 oz Aerosol | $107.86 | far below comparable items | $12.50 | comparable item: Rubbermaid Commercial Microburst 9000 Air Freshene |
| Household Essentials | 1292324719 Rubbermaid Commercial Hygen Disposable Microfiber Pads - 19" Width X 4 | $107.55 | far below comparable items | $89.86 | comparable item: Rubbermaid Commercial HYGEN Disposable Microfiber  |
| Household Essentials | 45460357 Seventh Generation, SEV13719CT, 100% Recycled Facial Tissues, 36 / Car | $106.81 | far below comparable items | $10.92 | comparable item: Seventh Generation 100% Recycled Facial Tissues, 1 |
| Household Essentials | 226821188 Air Freshener Refill, 6.6oz, Cinnamon, PK12 | $105.62 | far below comparable items | $8.28 | comparable item: Metered Air Freshener Refill |
| Household Essentials | 50111863 Cascades Facial Tissue Pocket Packs, 2-Ply, 8.268 x 8.583, 15/Pack, 8/ | $105.50 | far below comparable items | $27.42 | comparable item: Cascades White 2-Ply Decor Facial Tissue, 100 shee |
| Household Essentials | 258688753 BRIGHT Air Electric Scented Oil Air Freshener Refill, Linen and Spring | $104.87 | far below comparable items | $4.78 | comparable item: Bright Air Electric Scented Oil Air Freshener Refi |
| Household Essentials | 822413895 Rubbermaid® Spill Mop Pads, Complete Kit | $103.63 | far below comparable items | $85.59 | median per-unit price of comparable items |
| Household Essentials | 1867465089 Kleenex Trusted Care Tissues - 2 Ply - 8.20" X 8.40" - White - Soft, S | $103.24 | far below comparable items | $8.80 | comparable item: Kleenex Trusted Care Facial Tissues, 4 Flat Boxes, |
| Household Essentials | 52775964 RMC Enviro Care All-purpose Cleaner - Concentrate Liquid - 64.2 fl oz  | $102.57 | far below comparable items | $11.96 | median per-unit price of comparable items |
| Household Essentials | 1581378350 Pacific Blue Select Cube Box Facial Tissue - 2 Ply - 7.65" X 8.85" - W | $102.01 | far below comparable items | $29.80 | comparable item: Genuine Joe 2-ply Facial Tissue - 30 Boxes - 2 Ply |
| Household Essentials | 614373735 OdoBan Germ Control Concentrate, 6-Pack, 64 Ounces Each, Fragrance Fre | $99.99 | far below comparable items | $8.99 | median price of the same kind of item |
| Household Essentials | 617398994 Mr.Garden Energy Radiant Barrier Insulation Aluminum Foil Roll 500 SQF | $99.99 | far below comparable items | $77.99 | comparable item: Mr.Garden Energy Radiant Barrier Insulation Alumin |
| Household Essentials | 530735292 GET SERIOUS Grease Trap Treatment Commercial Enzyme Drain Opener, Clea | $99.98 | far below comparable items | $51.96 | comparable item: GET SERIOUS Grease Trap Treatment Commercial Enzym |
| Household Essentials | 610669449 Clorox Turbo? Sprayer - 1 Count | $99.98 | far below comparable items | $7.38 | median price of the same kind of item |
| Household Essentials | 275066319 Clorox Clean Air Scent Odor Defense Air Spray, CLO31710, 6 Oz | $99.89 | far below comparable items | $21.66 | comparable item: Clorox Commercial Solutions Odor Defense, Clean Ai |
| Household Essentials | 30519295 Shower Squeegee with Smooth Handle - Oil Rubbed Bronze | $99.00 | far below comparable items | $9.09 | median price of the same kind of item |
| Household Essentials | 352916288 Dixie, DXEFH207CT, Heavyweight Plastic Cutlery, 1000 / Carton, White | $97.14 | far below comparable items | $7.00 | median price of the same kind of item |
| Household Essentials | 51935113 Green All Purpose Cleaner | $95.86 | far below comparable items | $6.39 | comparable item: Dreft All Purpose Cleaner - 22 oz |
| Household Essentials | 1411733181 Gen Standard Aluminum Foil Roll, 12" X 500 Ft, 6/carton | $94.69 | far below comparable items | $59.37 | comparable item: Durable Packaging Standard Aluminum Foil Roll, 12" |
| Household Essentials | 43620960 Scotch-Brite Lint Roller, Mini, 30 Sheets | $94.21 | far below comparable items | $1.67 | comparable item: Scotch-Brite Mini Lint Roller, 30 Sheets per Rolle |
| Household Essentials | 1992279486 Dixie BasicÂ® Lightweight Disposable Paper Bowls By Gp Pro - 125 / Pac | $92.76 | far below comparable items | $6.61 | comparable item: Great Value Compostable Disposable Paper Bowls, Mi |
| Household Essentials | 168131139 Easy Paks All-Purpose Cleaner/Deodorizer, 90 .5 oz Packets/Tub, 2 Tubs | $92.25 | far below comparable items | $6.74 | median price of the same kind of item |
| Household Essentials | 21444258 Comet® Cleaner w/Bleach, Liquid, 1 gal. Bottle | $91.91 | far below comparable items | $53.49 | comparable item: Comet Procter and Gamble Cleaner With Bleach, Liqu |
| Household Essentials | 44818883 Fresh Products Bio Conqueror 105 Liquid Concentrate, 1 Qt, Cherry Frag | $91.64 | far below comparable items | $55.91 | comparable item: Fresh Products Bio Conqueror 105 Liquid Concentrat |
| Household Essentials | 40884637 Microburst 9000 Air Freshener Dispenser, 9 3/8" x 3 3/8", White | $91.56 | far below comparable items | $36.57 | comparable item: Rubbermaid Commercial Products Microburst 3000 Air |
| Household Essentials | 43844073 Standard Facial Tissues - NON243275 | $91.49 | far below comparable items | $55.40 | comparable item: Standard Facial Tissues - NON243276 |
| Household Essentials | 1311312657 Modernware Designer Paper Bowls - Disposable - White - Paper Body - 28 | $90.73 | far below comparable items | $6.52 | median price of the same kind of item |
| Household Essentials | 163976146 Pledge® Beautify It Orange Furniture Polish Spray, Orange Scent, 9.7 F | $90.15 | far below comparable items | $57.71 | median per-unit price of comparable items |
| Household Essentials | 1496940094 Genuine Joe Clear Plastic Cups - 50 - 9 Fl Oz - 20 / Carton - Clear -  | $89.64 | far below comparable items | $41.57 | comparable item: Genuine Joe Clear Plastic Cups - 20 / Pack - 10 Fl |
| Household Essentials | 36877201 Amrep Halt Liquid Drain Opener, 1 Qt, Case Of 12 | $89.57 | far above the same kind of item | $59.29 | comparable item: Drano Liquid Drain Cleaner & Opener, 32 fl oz |
| Household Essentials | 942192216 Guildware Extra Heavyweight Plastic Cutlery, Teaspoons, Black, 1,000/c | $89.53 | far below comparable items | $7.00 | median price of the same kind of item |
| Household Essentials | 44389932 TimeMist Settings Micro Metered Aerosol Refills, Cinnamon Spice, 2oz,  | $87.99 | far below comparable items | $26.06 | median per-unit price of comparable items |
| Household Essentials | 589945158 Dixie TH207 Heavyweight Teaspoons Plastic Cutlery - White (1000/Carton | $86.80 | far below comparable items | $23.85 | comparable item: Dixie Cutlery Combo Box, Heavyweight, Polypropylen |
| Household Essentials | 27677293 Kimberly-Clark Air Freshener Refill | $85.82 | far above the same kind of item | $21.08 | comparable item: TimeMist TimeWick Air Freshener Refill |
| Household Essentials | 686733959 Handi-Foil HFA 4045L 6.25 in. x 8.37 in. Foil Laminated Board Lid for  | $85.47 | far below comparable items | $8.01 | median price of the same kind of item |
| Household Essentials | 1317384752 Genuine Joe Clear Plastic Cups - 20 / Pack - 16 Fl Oz - 20 / Carton -  | $85.03 | far below comparable items | $67.99 | comparable item: Genuine Joe Clear Plastic Cups - 20 / Pack - 12 Fl |
| Household Essentials | 39071692 Royal Plain Round Toothpicks, Case of 19,200 | $84.58 | far below comparable items | $3.47 | comparable item: 2/12/800ct. Round Toothpicks - Box |
| Household Essentials | 28680574 Premium Metered Air Freshener Refill, Spring Flowers, 6.6 oz Aerosol | $82.99 | far below comparable items | $18.53 | comparable item: Zep Premium Metered Air Freshener Refill, Spring F |
| Household Essentials | 28680884 TimeMist® Metered Air Freshener Refill, Bayberry | $82.99 | far below comparable items | $8.28 | comparable item: Metered Air Freshener Refill |
| Household Essentials | 111846938 Rubbermaid FG400695 Pump Dispenser Air Freshener with LED - White | $81.26 | far below comparable items | $6.22 | comparable item: Genuine Joe, GJO10442, Metered Dispenser Air Fresh |
| Household Essentials | 752274256 Dixie KH207 Plastic Cutlery, Heavyweight Knives - White (1000/Carton) | $79.95 | far below comparable items | $7.00 | median price of the same kind of item |
| Household Essentials | 169616420 CloroxPro Clorox Urine Remover for Stains and Odors Spray, 32 Ounces | $79.70 | far below comparable items | $10.68 | comparable item: Clorox CloroxPro EcoClean Glass Cleaner Spray Bott |
| Household Essentials | 1632929274 Genuine Joe Heavy-duty Steel Wool Hand Pad - 192/carton - Steel - Gray | $78.20 | far below comparable items | $3.83 | comparable item: Brillo Heavy Duty Steel Wool Scouring Pad (10 Coun |
| Household Essentials | 365395508 Comet Creme Deodorizing Cleanser, 32 oz Bottle, 10/Carton | $77.99 | far below comparable items | $18.83 | comparable item: Comet Procter and Gamble Creme Deodorizing Cleanse |
| Household Essentials | 944441392 Raid, SJN697322CT, Ant/Roach Killer Spray, 12 / Carton, Multi | $77.93 | far below comparable items | $8.64 | comparable item: Raid Essentials Ant, Spider & Roach Killer Spray |
| Household Essentials | 55507829 Kleenex White Facial Tissue, 2-Ply, 160/Box, 12 Two-Packs/Carton | $76.28 | far below comparable items | $3.47 | comparable item: Kleenex 100 Count 2 Ply Facial Tissue - White |
| Household Essentials | 48420108 Fantastik Ultra Concentrated All-Purpose Cleaner, 1.4 L Bottle - DVO95 | $75.29 | far below comparable items | $8.82 | median per-unit price of comparable items |
| Household Essentials | 753768425 All-Purpose Cleaner/Deodorizer, 90 .5 oz Packets/Tub, 2 Tubs/Carton | $75.17 | far below comparable items | $6.74 | median price of the same kind of item |
| Household Essentials | 857918775 8 oz. Max Odor Eliminator Air Freshener - Meadow Breeze (6/Carton) | $73.28 | far below comparable items | $10.24 | comparable item: Max Odor Eliminator Air Freshener Meadow Breeze, 8 |
| Household Essentials | 371155531 Genuine Joe, GJO58233CT, Clear Plastic Cups, 1000 / Carton, Clear, 9 f | $72.46 | far above the same kind of item | $37.34 | comparable item: Genuine Joe, GJO58232CT, Clear Plastic Cups, 500 / |
| Household Essentials | 49441115 SUN Color Safe Powder Bleach, Vend Pack, 1 load Box, 100/Carton | $71.85 | far below comparable items | $57.99 | comparable item: Color Safe Powder Bleach Vend Pack, 1 load Box, 10 |
| Household Essentials | 16352072 Kleenex® Professional Naturals Facial Tissue, Bulk (21272), 2-Ply, Whi | $71.82 | far below comparable items | $6.32 | median price of the same kind of item |
| Household Essentials | 219023038 Dixie TM207 Heavy Mediumweight Plastic Cutlery Teaspoons - White (1000 | $71.39 | far above the same kind of item | $8.18 | comparable item: Dixie Plastic Cutlery, Heavy Mediumweight Teaspoon |
| Household Essentials | 654915831 Diversey All Purpose Cleaner Degreaser,1.4L,PK2 95566732 | $70.26 | far below comparable items | $2.78 | comparable item: LA's Totally Awesome All Purpose Cleaner & Degreas |
| Household Essentials | 229023495 Walex OVAASST Portable Ovation Air Freshener - Assorted Scents, 24 Pac | $70.18 | far below comparable items | $5.34 | comparable item: "Choppers" air freshener, assorted scents (Availab |
| Household Essentials | 37762217 Industrial-Quality Steel Wool Hand Pad, #000 Extra Fine, 16/Pack, 192/ | $70.14 | far below comparable items | $40.31 | comparable item: Gmt Industrial-Quality Steel Wool Hand Pads, #1 Me |
| Household Essentials | 32575035 Comet Disinfecting Bathroom Cleaner Spray, 32 Oz | $70.00 | far below comparable items | $3.71 | comparable item: (2 Count) Clorox Disinfecting Bathroom Cleaner, Sp |
| Household Essentials | 1835417064 Pacific Blue Select Flat Box Facial Tissue - 2 Ply - 8.33" X 8" - Whit | $69.93 | far below comparable items | $29.80 | comparable item: Genuine Joe 2-ply Facial Tissue - 30 Boxes - 2 Ply |
| Household Essentials | 37892586 Renown Green Seal-Certified Facial Tissues, 2-Ply, 8 In. X 8 In., 160  | $69.88 | far below comparable items | $6.32 | median price of the same kind of item |
| Household Essentials | 542126923 Kleenex Cool Touch Facial Tissue, 4 Cube Boxes | $69.79 | far below comparable items | $5.20 | comparable item: Kleenex Expressions Facial Tissue, 3 Cube Boxes |
| Household Essentials | 108931550 SNiPER Hospital Disinfectant All-Purpose Cleaner, Set Of 4 Ounce Spray | $69.09 | far below comparable items | $60.66 | comparable item: SNiPER Hospital Disinfectant, Odor Eliminator and  |
| Household Essentials | 376768574 SNiPER Hospital Disinfectant All-Purpose Cleaner, Set Of 4 Ounce Spray | $69.09 | far below comparable items | $37.92 | comparable item: SNiPER Hospital Disinfectant, Odor Eliminator & Al |
| Household Essentials | 179698184 Joy Ultra Dishwashing Liquid Dish Soap, Lemon, 30 fl oz | $68.99 | far below comparable items | $6.80 | comparable item: Joy Ultra Dishwashing Liquid Dish Soap, Lemon, 30  |
| Household Essentials | 381991868 CITRONELLA CANDLES, SOLD BY 9 PIECES | $67.41 | far below comparable items | $41.81 | median per-unit price of comparable items |
| Household Essentials | 119182655 Alpine Corporation 14" Outdoor Cement Cylinder Candle with Oil Burner, | $66.98 | far below comparable items | $6.42 | median price of the same kind of item |
| Household Essentials | 36877170 Pill Window Cleaning Tablets, 100 Tablets/Pack | $66.73 | far below comparable items | $6.54 | median price of the same kind of item |
| Household Essentials | 314303299 Genuine Joe, GJO10322CT, Paper Bowls, 500 / Carton, Assorted | $66.67 | far below comparable items | $61.40 | comparable item: Genuine Joe Paper Bowls - Disposable - Assorted -  |
| Household Essentials | 251546952 Vend-rite Manufacturing Co Heavy Duty Coin-vend Powdered Chlorine Blea | $66.62 | far below comparable items | $6.26 | median price of the same kind of item |
| Household Essentials | 51438164 Seventh Generation Natural Dishwashing Liquid Ultra Power Plus Fresh S | $65.00 | far below comparable items | $8.27 | comparable item: Seventh Generation Natural Dishwashing Liquid, Ult |
| Household Essentials | 994986869 Cambridge bracket electric brass window candle White/sensor- set of 4 | $64.28 | far above the same kind of item | $6.42 | median price of the same kind of item |
| Household Essentials | 37691953 Gmt Industrial-Quality Steel Wool Hand Pad #3 Medium 16/Pack 192/Carto | $63.92 | far below comparable items | $40.31 | comparable item: Gmt Industrial-Quality Steel Wool Hand Pads, #1 Me |
| Household Essentials | 37684870 Gmt Industrial-Quality Steel Wool Hand Pad #4 Extra Coarse 16/Pack 192 | $59.29 | far below comparable items | $40.31 | comparable item: Gmt Industrial-Quality Steel Wool Hand Pads, #1 Me |
| Household Essentials | 40884665 Professional Lysol Disinfectant Spray, Lavender, 19oz | $57.71 | far below comparable items | $7.49 | comparable item: Professional Lysol Disinfectant Spray, Spring Wate |
| Household Essentials | 6023388337 Alvantor Beeswax Wood Polish & Conditioner 3.38fl.oz - Waterproof Furn | $49.99 | far below comparable items | $8.86 | comparable item: Alvantor Beeswax Wood Polish and Conditioner for F |
| Household Essentials | 21272507594 Alvantor Oxalic Acid Toilet Bowl Cleaner Spray, Rust & Limescale Remov | $49.99 | far below comparable items | $5.06 | comparable item: Alvantor Oxalic Acid Solubilizer Toilet Bowl Clean |
| Household Essentials | 2384912768 OdoBan Ready-to-Use Hard Surface Floor Cleaner, Streak Free and Neutra | $49.97 | far below comparable items | $33.79 | comparable item: OdoBan Ready-to-Use Hard Surface Floor Cleaner, St |
| Household Essentials | 51764838 1 lbs. Box Baking Soda (24/Carton) | $46.81 | far below comparable items | $29.76 | comparable item: Arm & Hammer Baking Soda 16 Oz |
| Household Essentials | 845323689 Nanoskin (25-797) 0000 Grade Steel Wool | $46.63 | far below comparable items | $5.50 | comparable item: Robtec Steel Wool, Medium Fine, Grade #0, Pack of  |
| Household Essentials | 23487919 Royal Plain Individual Cello Wrapped Toothpicks, Package of 15,000 | $42.36 | far above the same kind of item | $9.49 | comparable item: Royal Mint Individual Cello Wrapped Toothpicks, Pa |
| Household Essentials | 258655139 Febreze Unstopables Odor-Eliminating PLUG Air Freshener, Paradise (2)  | $39.99 | far below comparable items | $9.55 | comparable item: Febreze Unstopables Odor-Fighting PLUG Air Freshen |
| Household Essentials | 452972616 Lysol Bleach Toilet Bowl Cleaner - 24 fl oz (0.8 quart) - Bottle - 9 / | $39.52 | far below comparable items | $13.77 | comparable item: Lysol Hydrogen Peroxide Toilet Cleaner - 24 fl oz  |
| Household Essentials | 552100732 Febreze Origins Fade Defy Plug Air Freshener & Odor Fighter, Wood, (3) | $36.99 | far below comparable items | $14.64 | comparable item: Febreze Plug Air Freshener & Odor Fighter, Ember ( |
| Household Essentials | 572695596 Arm & Hammer Pure Baking Soda, Orange, 4 / Box (Quantity) | $33.00 | far above the same kind of item | $28.12 | comparable item: Arm & Hammer Pure Baking Soda, 12 lb Bag |
| Household Essentials | 803218571 Dawn Platinum Powerwash Dish Spray, Dish Soap, Fresh Scent Bundle, 1 s | $27.14 | far below comparable items | $11.93 | comparable item: Dawn Platinum Powerwash Dish Dish Soap, Apple Bund |
| Household Essentials | 773618195 Febreze Odor-Eliminating Fade Defy PLUG Air Freshener Refill, Berry an | $25.99 | far below comparable items | $5.43 | comparable item: Febreze Odor-Eliminating Fade Defy PLUG Air Freshe |
| Household Essentials | 441795506 Lysol Lime/Rust Toilet Bowl Cleaner - 24 fl oz (0.8 quart) - Atlantic  | $24.03 | far below comparable items | $13.77 | comparable item: Lysol Hydrogen Peroxide Toilet Cleaner - 24 fl oz  |
| Household Essentials | 239405137 Febreze Unstoppables Plug Odor-Fighting Air Freshener, Breeze (2) .87  | $23.97 | far below comparable items | $13.38 | comparable item: Febreze Odor-Fighting PLUG Air Freshener Peach, (2 |
| Household Essentials | 367127087 Febreze Odor-Fighting Fade Defy PLUG Air Freshener Honeysuckle, (2) .8 | $22.30 | far below comparable items | $5.44 | comparable item: Febreze Odor-Fighting Fade Defy PLUG Air Freshener |
| Household Essentials | 949209232 Reckitt Benckiser Disinfectant spry , Crisp Linen Scent, 19 Oz spry | $20.94 | far below comparable items | $6.08 | comparable item: Lysol Disinfectant Spray Crisp Linen Scent 19 Ounc |
| Household Essentials | 824074543 Febreze Odor-Eliminating Fade Defy PLUG Air Freshener Refill, Fresh-Ba | $19.99 | far below comparable items | $4.97 | comparable item: Febreze Odor-Eliminating Fade Defy PLUG Air Freshe |
| Household Essentials | 160848003 Febreze Plug Air Freshener & Odor Fighter, Ocean, Starter Kit & (2) .8 | $19.84 | far below comparable items | $15.34 | comparable item: Febreze Odor-Fighting PLUG Air Freshener, Gain Ori |
| Household Essentials | 661005091 Febreze Procter and Gamble Car Air Freshener, Hawaiian Aloha, 2 Ml Cli | $19.67 | far below comparable items | $10.52 | median price of the same kind of item |
| Household Essentials | 197891880 Clorox Urine Remover for Stains & Odors, 32 Fl Oz Spray Bottle + 1 Gal | $19.12 | far below comparable items | $22.75 | comparable item: Clorox Pet Carpet Stain Remover Refill for Urine S |
| Household Essentials | 5090863475 Lysol Air Sanitizer Spray, Air Freshener Alternative, White Linen Scen | $18.72 | far below comparable items | $6.97 | comparable item: Lysol Air Sanitizer Spray for Air Sanitization and |
| Household Essentials | 796542168 Febreze Odor-Eliminating Fade Defy PLUG Air Freshener Lilac, (2) .87 f | $18.47 | far below comparable items | $9.82 | comparable item: Febreze Odor-Eliminating Fade Defy PLUG Air Freshe |
| Household Essentials | 954620130 Febreze Unstopables Plug Air Freshener Fresh Starter Kit & (2) .87 fl. | $18.45 | far below comparable items | $15.34 | comparable item: Febreze Odor-Fighting PLUG Air Freshener, Gain Ori |
| Household Essentials | 799174380 Febreze Procter and Gamble Car Air Freshener, Sea spray, 2 Ml Clip, (P | $18.31 | far below comparable items | $10.52 | median price of the same kind of item |
| Household Essentials | 121583381 Febreze Odor-Fighting Plug Air Freshener Watermelon, (2) .87 fl oz Oil | $17.99 | far below comparable items | $13.38 | comparable item: Febreze Odor-Fighting PLUG Air Freshener Peach, (2 |
| Household Essentials | 12107003231 Dawn Powerwash Spray, Dish Soap, Dishwashing Liquid, Pumpkin Spice, Cr | $17.82 | far below comparable items | $11.88 | comparable item: Dawn Powerwash Spray, Dish Soap, Dishwashing Liqui |
| Household Essentials | 5338037509 Mrs. Meyer's Clean Day Multi-Surface Everyday Cleaner Concentrate Star | $16.67 | far below comparable items | $4.94 | comparable item: Mrs. Meyer's Clean Day Multi-Surface Everyday Clea |
| Household Essentials | 103208614 Palmolive Ultra Experientials Liquid Dish Soap, Aloe & Citrus Scent -  | $16.15 | far below comparable items | $9.99 | comparable item: Ultra Palmolive Antibacterial Dish Liquid, Citrus  |
| Household Essentials | 17752716457 Mr. Clean All Purpose Cleaner, Floor Cleaner, Mop Soap, Cleaning Liqui | $15.94 | far below comparable items | $5.94 | comparable item: Mr. Clean All Purpose Cleaner, Floor Cleaner, Mop  |
| Household Essentials | 14312786 Fabuloso Liquid All Purpose Cleaner, Ocean Paradise - 56 Fluid Ounces | $15.93 | far below comparable items | $2.98 | comparable item: Fabuloso All Purpose Cleaner, Ocean Paradise - 56  |
| Household Essentials | 28212775 Renuzit Adjustable Gel Air Freshener Cones, Tough on Pet Odors, Pure B | $13.33 | far below comparable items | $2.68 | comparable item: Renuzit Adjustable Gel Air Freshener Cone, Tough o |
| Household Essentials | 19092862995 Better Homes & Gardens Aroma Accents™ Dual-Scent Oil Diffuser, Graysto | $11.88 | far below comparable items | $11.97 | comparable item: Better Homes & Gardens Dual Aroma Accents Oil Diff |
| Household Essentials | 19106708197 Better Homes & Gardens Aroma Accents Dual-Scent Oil Diffuser, Soft Gre | $11.88 | far below comparable items | $11.97 | comparable item: Better Homes & Gardens Dual Aroma Accents Oil Diff |
| Household Essentials | 19117668369 Better Homes & Gardens Aroma Accents Dual-Scent Oil Diffuser, Gray Mau | $11.88 | far below comparable items | $11.97 | comparable item: Better Homes & Gardens Dual Aroma Accents Oil Diff |
| Household Essentials | 19126156076 Better Homes & Gardens Aroma Accents Dual-Scent Oil Diffuser, Artic Wh | $11.88 | far below comparable items | $11.97 | comparable item: Better Homes & Gardens Dual Aroma Accents Oil Diff |
| Household Essentials | 36052443 Windex Wndx Outdoor Gray Spray Bottle 24ctplt | $11.71 | far below comparable items | $2.19 | median per-unit price of comparable items |
| Household Essentials | 5153023196 Citrus Magic Odor Absorbing Solid Air Freshener, Bamboo Rainforest, 8- | $10.89 | far below comparable items | $3.98 | comparable item: Citrus Magic For Closets Odor Absorbing Solid Air  |
| Household Essentials | 16664824 Windex Outdoor Multi-Surface Cleaner, Concentrated Sprayer, 32 fl oz | $10.64 | far below comparable items | $4.74 | comparable item: OxiClean 1-Gallon Multi-surface Concentrated Outdo |
| Household Essentials | 51893575 CLOROX | $8.98 | far below comparable items | $10.14 | median per-unit price of comparable items |
| Household Essentials | 15941767593 Downy Liquid Fabric Softener, April Fresh, 24 fl oz, 32 Loads, Liquid  | $7.53 | far below comparable items | $2.34 | comparable item: Downy April Fresh Liquid Fabric Conditioner (Fabri |
| Household Essentials | 15028891 Renuzit Adjustable Solid Gel Air Freshener Cone, Forever Raspberry, No | $6.81 | far below comparable items | $25.69 | comparable item: Renuzit Adjustable Solid Gel Air Freshener Cone, F |
| Household Essentials | 15028893 Renuzit Adjustable Solid Gel Air Freshener Cones, Apple & Cinnamon, No | $6.81 | far below comparable items | $11.47 | comparable item: Renuzit Adjustable Solid Gel Air Freshener Cones,  |
| Household Essentials | 16604603750 Glade Odor Fighting Air Freshener Spray, Lemon, 7.3 oz | $6.30 | far below comparable items | $2.54 | comparable item: Glade Air Freshener Room Spray, Pet Fresh Scent, P |
| Household Essentials | 18135822553 Glade® Soft Mist Odor Fighting Aerosol Air Freshener, Watermelon & Cuc | $6.11 | far below comparable items | $1.48 | comparable item: Glade® Soft Mist Odor Fighting Aerosol Air Freshen |
| Household Essentials | 18154870611 Glade® Soft Mist Odor Fighting Aerosol Air Freshener, Sweet Summertime | $6.09 | far below comparable items | $1.48 | comparable item: Glade® Soft Mist Odor Fighting Aerosol Air Freshen |
| Household Essentials | 20053358498 Glade® Soft Mist Air Freshener Room Spray, Summer Pops, 7.3oz., 1 coun | $5.91 | far below comparable items | $1.48 | comparable item: Glade® Soft Mist Air Freshener Room Spray, Beach L |
| Household Essentials | 20041962076 Glade® Soft Mist Air Freshener Room Spray, Berries and Cream, 7.3oz.,  | $5.85 | far below comparable items | $1.48 | comparable item: Glade® Soft Mist Air Freshener Room Spray, Beach L |
| Household Essentials | 16603803696 Glade Odor Fighting Air Freshener Spray, Passion Fruit, 7.3 oz, 1pk | $5.79 | far below comparable items | $2.54 | comparable item: Glade Air Freshener Room Spray, Pet Fresh Scent, P |
| Household Essentials | 165863844 Renuzit Adjustable Solid Gel Air Freshener Cones, Hawaiian Sunset, Non | $5.73 | far below comparable items | $11.47 | comparable item: Renuzit Adjustable Solid Gel Air Freshener Cones,  |
| Household Essentials | 18124617244 Glade Soft Mist Air Freshener Room Spray, Coconut Water & Beach Grass, | $5.65 | far below comparable items | $1.48 | comparable item: Glade® Soft Mist Air Freshener Room Spray, Beach L |
| Household Essentials | 18149070614 Glade® Odor Fighting Soft Mist Air Freshener Room Spray, Lemon Zest &  | $5.47 | far below comparable items | $1.48 | comparable item: Glade Soft Mist Air Freshener Room Spray, Dewdrop  |
| Household Essentials | 27140952 Renuzit Gel Air Freshener, Lovely Lavender, 7.0 Ounce | $5.33 | far below comparable items | $32.95 | comparable item: Dial, DIA35001CT, Lovely Lavender Gel Air Freshene |
| Household Essentials | 20094568249 Glade Soft Mist Air Freshener Room Spray, Brandied Cherry, 7.3 oz, 1 C | $5.27 | far below comparable items | $1.48 | comparable item: Glade® Soft Mist Air Freshener Room Spray, Beach L |
| Household Essentials | 16573669836 Glade Odor Fighting Air Freshener Spray, Sea Waves, 7.3 oz | $5.24 | far below comparable items | $1.48 | comparable item: Glade Soft Mist Air Freshener Room Spray, Sea & Cy |
| Household Essentials | 18182960449 Glade® Odor Fighting Soft Mist Air Freshener Room Spray, Lush Greens & | $4.90 | far below comparable items | $1.48 | comparable item: Glade Soft Mist Air Freshener Room Spray, Dewdrop  |
| Household Essentials | 20236800306 Glade® Soft Mist Air Freshener Room Spray,Warm Apple & Spices, 7.3oz., | $4.87 | far below comparable items | $6.16 | comparable item: Glade® Odor Fighting Soft Mist Air Freshener Room  |
| Household Essentials | 21132364130 Glade® Soft Mist Air Freshener Room Spray, Watercolor Peony, 7.3oz., 1 | $4.79 | far below comparable items | $1.48 | comparable item: Glade® Soft Mist Air Freshener Room Spray, Beach L |
| Household Essentials | 17904657337 Renuzit Adjustable Air Freshener Cone, Pure Breeze, 7 oz | $4.77 | far below comparable items | $1.24 | comparable item: Renuzit Gel Air Freshener, Pure Breeze, 1 Cone |
| Household Essentials | 45743145 Renuzit Lakeside Lemonade Gel Air Freshener, 7 oz | $3.95 | far below comparable items | $1.18 | comparable item: Renuzit Gel Air Freshener, Original Scent, 7 oz (P |
| Household Essentials | 21320732 Renuzit Adjustable Solid Gel Air Freshener Cone, Hawaiian Sunset, Nons | $3.44 | far below comparable items | $25.69 | comparable item: Renuzit Adjustable Solid Gel Air Freshener Cone, F |
| Household Essentials | 638380636 Pine-Sol Sparkling Wave Multi-Surface Cleaner, 57.6 Oz. | $0.50 | far below comparable items | $3.69 | comparable item: Pine-Sol Multi-Surface Cleaner, Sparkling Wave, 48 |
| Household Essentials | 152125824 Mean Green Super Strength Cleaner & Degreaser, 40 fl oz | $0.06 | below range | $2.18 | comparable item: Mean Green Super Strength Cleaner & Degreaser, 1 g |
| Household Essentials | 316134769 Preparation H Totables Medicated Hemorrhoid Wipes and flushable Wipes  | $0.04 | below range | $2.17 | comparable item: Preparation H Totables Medicated Hemorrhoid Wipes  |
| Household Essentials | 32636381 BIN DUMP HLF PLT SIZE, 1 EA, (Pack of 1) | $0.03 | below range | $1.15 | median per-unit price of comparable items |
| Household Essentials | 553364584 Refresh Your Car Corrugate Only | $0.03 | below range | $10.89 | median price of its category |
| Household Essentials | 207321507 Dirt Devil Display Dd Spray Mop | $0.01 | below range | $26.46 | comparable item: Dirt Devil Spray Mop |
| Household Essentials | 254761369 Ap and G Inc Catchmaster 812sd Flour and Grain Moth Pantry Pest Traps  | $0.01 | below range | $10.89 | median price of its category |
| Household Essentials | 389400858 Paint 1st Md Pf | $0.01 | below range | $10.89 | median price of its category |
| Household Essentials | 573130848 Little Trees Tray | $0.01 | below range | $19.95 | median price of the same kind of item |
| Household Essentials | 729616804 California Scents 2-sided Fragrance Center (w/r Fc Fd-2s) | $0.01 | below range | $11.32 | median price of the same kind of item |
| Household Essentials | 762498501 NWD PowerPlus Motion Mop Shelf Display | $0.01 | below range | $19.55 | median price of the same kind of item |
| Household Essentials | 765525226 Ac Delco Heavy Duty Batteries, D, 2 Ct | $0.01 | below range | $2.32 | median per-unit price of comparable items |
| Household Essentials | 771654328 Hoover Display Dd Dry Mop | $0.01 | below range | $19.55 | median price of the same kind of item |
| Household Essentials | 14201314026 City Of Concord City Trash Bag | $0.01 | below range | $35.90 | comparable item: Trash Bag |
| Office Supplies | 627705085 JAM Paper Parchment Legal Size Paper, 8.5 x 14, 24 lb Green Recycled,  | $99.95 | far below comparable items | $23.64 | comparable item: JAM Paper Parchment Legal Size Paper, 8.5 x 14, 24 |
| Office Supplies | 3982618925 LUXPaper Certificate Holders for 8 1/2 x 11 Documents, 100 lb, Nautica | $99.95 | far below comparable items | $72.95 | comparable item: LUXPaper Certificate Holders for 8 1/2 x 11 Docume |
| Office Supplies | 54467044 JAM Paper & Envelope Passport Recycled Cardstock, 8.5 x 11, 250 per Pa | $99.13 | far below comparable items | $22.99 | comparable item: JAM Paper & Envelope Passport Recycled Cardstock,  |
| Office Supplies | 54465362 JAM Paper Parchment Cardstock, 8 1/2 x 11, 250/Pack, 65lb White Recycl | $98.88 | far below comparable items | $19.99 | comparable item: JAM Paper Parchment Cardstock, 8 1/2 x 11, 50 per  |
| Office Supplies | 54467081 JAM Paper Cardstock, 8 1/2 x 11, 65lb Blue, 250 per Pack | $98.88 | far below comparable items | $19.49 | comparable item: JAM Paper Letter Cardstock, 8 1/2 x 11, 65lb Blue, |
| Office Supplies | 14928697 Hammermill 86700 Great White Recycled Copy Paper, 92 Brightness, 20lb, | $98.60 | far below comparable items | $15.39 | comparable item: Hammermill Great White Recycled Copy Paper, 92 Bri |
| Office Supplies | 2641462694 JAM Paper Cardstock, 8.5 x 14, 65lb, Grocery Bag Brown, 250/Pack | $97.95 | far below comparable items | $27.95 | comparable item: JAM Paper Cardstock, 8.5 x 14, 65lb, Grocery Bag B |
| Office Supplies | 54465354 JAM Paper & Envelope Parchment Cardstock, 8.5 x 11, 250 per Pack, 65lb | $96.88 | far below comparable items | $19.48 | comparable item: JAM Paper & Envelope Parchment Cardstock, 8.5 x 11 |
| Office Supplies | 54465360 JAM Paper & Envelope Parchment Cardstock, 8.5 x 11, 250 per Pack, 65lb | $96.88 | far below comparable items | $19.48 | comparable item: JAM Paper & Envelope Parchment Cardstock, 8.5 x 11 |
| Office Supplies | 1047054139 JAM Paper 8.5 x 11 Cardstock, 110lb, Bronze Metallic, 250/Pack | $96.69 | far below comparable items | $25.05 | comparable item: JAM Paper 8.5 x 11 Cardstock, 110 lb, Bronze Metal |
| Office Supplies | 1904578965 LUXPaper Certificate Holders for 8 1/2 x 11 Documents, 100 lb, Black L | $95.95 | far below comparable items | $55.95 | comparable item: LUXPaper Certificate Holders for 8 1/2 x 11 Docume |
| Office Supplies | 2796559300 LUXPaper Certificate Holders with Tuck Tab for 8 1/2 x 11 Papers, Die  | $95.94 | far below comparable items | $65.94 | comparable item: LUXPaper Certificate Holders with Tuck Tab for 8 1 |
| Office Supplies | 226632146 JAM Paper & Envelope Vellum Bristol Legal Cardstock, 8.5 x 14, 150 per | $95.17 | far below comparable items | $13.99 | comparable item: JAM Paper Vellum Bristol Cardstock, 8 1/2 x 11, 67 |
| Office Supplies | 54466886 JAM Paper Cardstock, 8 1/2 x 11, 100lb Chocolate Brown, 250 per Pack | $92.99 | far below comparable items | $25.98 | comparable item: JAM Paper Heavyweight 100lb Cardstock, 8 1/2 x 11, |
| Office Supplies | 54467017 JAM Paper Matte 80lb Cardstock, 8 1/2 x 11, , Baby Blue, 250 /Ream | $92.99 | far below comparable items | $17.95 | comparable item: JAM Paper Legal Cardstock, 8 1/2 x 14, 100lb Baby  |
| Office Supplies | 828572430 JAM Paper & Envelope Cardstock, 8.5 x 11, 80lb Salmon Pink, 250 per Pa | $92.99 | far below comparable items | $22.99 | comparable item: JAM Paper & Envelope Cardstock, 8.5 x 11, 80lb Sal |
| Office Supplies | 929788062 JAM Paper Cardstock, 8.5 x 11, 80lb Black, 250 per Pack | $92.99 | far below comparable items | $23.49 | comparable item: JAM Paper Cardstock, 8.5 x 11, 80lb Black, 50 per  |
| Office Supplies | 15166904451 JAM Paper Solid Colors, 8 1/2 x 11, Smooth Black, 100lb, 250 per Pack | $92.99 | far below comparable items | $23.49 | comparable item: JAM Paper Solid Colors, 8 1/2 x 11, Smooth Black,  |
| Office Supplies | 15171114571 JAM Paper Solid Colors, 8 1/2 x 11, Navy Blue, 100lb, 250 Per Pack | $92.99 | far below comparable items | $39.99 | comparable item: JAM Paper Solid Colors, 8 1/2 x 11, Navy Blue, 32l |
| Office Supplies | 54501179 JAM Paper Legal Paper, 8.5x14, 24lb Yellow, 500/Pack | $92.75 | far below comparable items | $14.29 | comparable item: JAM Paper, 8.5x11, 24lb Yellow, 100/Pack |
| Office Supplies | 207919237 JAM Paper Legal Paper, 8.5x14, 24lb Violet, 500/Pack | $92.75 | far below comparable items | $36.25 | comparable item: JAM Paper Legal Cardstock, 8 1/2 x 14, 50 per Pack |
| Office Supplies | 285470283 JAM Paper Legal Paper, 8.5x14, 24lb Sea Blue, 500/Pack | $92.75 | far below comparable items | $22.99 | comparable item: JAM Paper Legal Paper, 8.5x14, 24lb Sea Blue, 100/ |
| Office Supplies | 446662909 JAM Paper Legal Paper, 8.5 x 14, 32lb, Fuchsia Pink, 500/Pack | $92.75 | far below comparable items | $36.99 | comparable item: JAM Paper Legal Cardstock, 8 1/2 x 14, Fuchsia Pin |
| Office Supplies | 2202802659 JAM Paper 8.5 x 14 Paper, 32lb, Mandarin Orange, 500/Pack | $90.94 | far below comparable items | $51.94 | comparable item: JAM Paper 8.5 x 14 Paper, 32lb Mandarin Orange, 25 |
| Office Supplies | 2261177736 JAM Paper 8.5 x 14 Paper, 32lb, Garnet Red, 500/Pack | $90.94 | far below comparable items | $51.94 | comparable item: JAM Paper 8.5 x 14 Paper, 32lb Garnet Red, 250/Pac |
| Office Supplies | 2430178490 JAM Paper 8.5 x 14 Paper, 32lb, Holiday Green, 500/Pack | $90.94 | far below comparable items | $12.95 | comparable item: JAM Paper 8.5 x 14 Paper, 32lb, Holiday Green, 50/ |
| Office Supplies | 54467000 JAM Paper Colored 65lb Cardstock, 8 1/2 x 11, Pink, 250/Pack | $86.99 | far below comparable items | $17.99 | comparable item: JAM Paper Letter Cardstock, 8 1/2 x 11, 50/Pack, 6 |
| Office Supplies | 54467045 JAM Paper & Envelope Passport Recycled Cardstock, 8.5 x 11, 250 per Pa | $86.99 | far below comparable items | $18.30 | comparable item: JAM Paper & Envelope Passport Recycled Cardstock,  |
| Office Supplies | 54467054 JAM Paper & Envelope Passport Recycled Cardstock, 8.5 x 11, 250 per Pa | $86.99 | far below comparable items | $19.79 | comparable item: JAM Paper & Envelope Passport Recycled Cardstock,  |
| Office Supplies | 54467063 JAM Paper Linen Cardstock, 8 1/2 x 11, 250 per Pack, 80lb Natural Whit | $86.99 | far below comparable items | $18.89 | comparable item: JAM Paper Strathmore 80lb Cardstock, 8 1/2 x 11, N |
| Office Supplies | 54467067 JAM Paper Laid Cardstock, 8.5 x 11, Natural White, 250 per Pack, 88lb | $86.99 | far below comparable items | $77.55 | comparable item: JAM Paper Laid Cardstock, 8 1/2 x 11, 88lb White,  |
| Office Supplies | 54467068 JAM Paper Wove Cardstock, 8 1/2 x 11, Natural White, 250 per Pack, 88l | $86.99 | far below comparable items | $19.48 | comparable item: JAM Paper Strathmore 80lb Cardstock, 8 1/2 x 11, N |
| Office Supplies | 54467083 JAM Paper Letter Cardstock, 8 1/2 x 11, 65lb Orange, 250 per Pack | $86.99 | far below comparable items | $77.55 | comparable item: JAM Paper Letter Cardstock, 8 1/2 x 11, 65lb Orang |
| Office Supplies | 54467085 JAM Paper Letter Cardstock, Sea Blue, 8 1/2 x 11, 65lb, 250 per Pack | $86.99 | far below comparable items | $19.49 | comparable item: JAM Paper Letter Cardstock, 8 1/2 x 11, 65lb Sea B |
| Office Supplies | 965014481 72 Rolls 45mm Box Carton Sealing Packing Package Clear Sticky Transpar | $84.80 | far below comparable items | $47.33 | comparable item: 72 Rolls 45mm Box Carton Sealing Packing Package C |
| Office Supplies | 562015931 72 Rolls 45mm Box Carton Sealing Packing Package Clear Sticky Transpar | $82.76 | far below comparable items | $47.33 | comparable item: 72 Rolls 45mm Box Carton Sealing Packing Package C |
| Office Supplies | 54467037 JAM Paper & Envelope Recycled Cardstock, 8.5 x 11, 250 per Pack, 80lb  | $82.04 | far below comparable items | $23.82 | comparable item: JAM Paper & Envelope Recycled Cardstock, 8.5 x 11, |
| Office Supplies | 448067468 JAM Paper Glossy Paper, 8.5x11, 32lb White 2, Sided, 500/Pack | $81.88 | far below comparable items | $48.44 | comparable item: JAM Paper Glossy Paper, 8.5x11, 32lb White 2, Side |
| Office Supplies | 977908537 JAM Paper Wove Paper, 8.5x11, 28lb Bright White, 500/Pack | $77.55 | far below comparable items | $19.48 | comparable item: JAM Wove Paper, 8.5x11, 28lb Bright White, 100/Pac |
| Office Supplies | 14922483 Hammermill Punched Copy Paper - For Laser, Inkjet Print - Letter - 8.5 | $76.88 | far below comparable items | $67.09 | comparable item: Domtar Earthchoice Copy & Multipurpose Paper - For |
| Office Supplies | 645784680 JAM Glossy Legal Paper, 8.5x14, 250/Pack, 32lb White 2-Sided | $73.63 | far below comparable items | $48.44 | comparable item: JAM Paper Glossy Paper, 8.5x11, 32lb White 2, Side |
| Office Supplies | 23157466 Hammermill Colored Copy Paper, 20Lb, 8-1/2"x14", 10 RM/CT, Ivory 10314 | $72.59 | far below comparable items | $26.64 | comparable item: HAMMERMILL PAPERS GROUP Colored Copy Paper, 20Lb,  |
| Office Supplies | 441665019 36 Rolls Premium Carton Sealing Shipping Packing Packaging Box Adhesvi | $72.33 | far below comparable items | $45.27 | comparable item: 36 Rolls Premium Carton Sealing Shipping Packing P |
| Office Supplies | 970192690 JAM Paper Laid Paper, 8.5 x 11, 24lb Bright White, 500/Pack | $68.96 | far below comparable items | $12.99 | comparable item: JAM Paper Laid Paper, 8.5 x 11, 24lb Bright White, |
| Office Supplies | 3948271924 LUXPaper #10 Regular Envelopes, 80lb. Black Linen, 50 Pack, 4 1/8 x 9  | $68.84 | far below comparable items | $19.95 | comparable item: LUXPaper #10 Regular Envelopes, 80lb. Black Linen, |
| Office Supplies | 21043168 Business Source, BSN42103, 28 lb. White Catalog Envelopes, 250 / Box,  | $68.38 | far below comparable items | $52.62 | comparable item: Business Source, BSN42102, 28 lb. White Catalog En |
| Office Supplies | 54465334 JAM Parchment 24lb Paper, 8.5 x 11, Antique Gold Recycled, 500 Sheets/ | $67.59 | far below comparable items | $14.99 | comparable item: JAM Parchment 24lb Paper, 8.5 x 11, Antique Gold R |
| Office Supplies | 504731512 JAM Paper 8.5 x 11 Paper, 32lb Orange, 500/Pack | $67.59 | far below comparable items | $3.39 | comparable item: Viva Decor Orange |
| Office Supplies | 2323375967 LUXPaper Cardstock, 8.5 x 14, 100lb Wasabi Green, 250/Pack | $67.52 | far below comparable items | $19.56 | comparable item: LUXPaper Cardstock, 8.5 x 14, 100lb Wasabi Green,  |
| Office Supplies | 410315769 JAM Paper Metallic Paper, 8.5 x 11, 32lb Lime Green, 100/Pack | $65.28 | far below comparable items | $20.04 | comparable item: JAM Paper Metallic Paper, 8.5 x 11, 32lb Lime Gree |
| Office Supplies | 802464658 Hot 36 Rolls Single-sided Carton Sealing Clear Packing Shipping Box Ta | $63.52 | far below comparable items | $48.75 | comparable item: 72 Rolls 45mmx110 Yards Shipping Box Carton Sealin |
| Office Supplies | 676965492 36 Rolls Single-sided Carton Sealing Clear Packing Shipping Box Tape 2 | $63.15 | far below comparable items | $48.75 | comparable item: 72 Rolls 45mmx110 Yards Shipping Box Carton Sealin |
| Office Supplies | 3536231710 JAM Paper 11 x 17 Paper, 24lb Pool, 250/Pack | $61.94 | far below comparable items | $13.11 | comparable item: LUX A2 4 3/8 x 5 3/4 50/Box Pool LUX-4870-102-50 |
| Office Supplies | 463197243 36 Rolls Durable Earthy Yellow Premium Carton Sealing Shipping Packing | $59.53 | far below comparable items | $41.52 | comparable item: 36 Rolls Durable Earthy Yellow Premium Carton Seal |
| Office Supplies | 150857650 72 Rolls 45mmx110 Yards Shipping Box Carton Sealing Packing Package Cl | $59.51 | far below comparable items | $48.75 | comparable item: 72 Rolls 45mmx110 Yards Shipping Box Carton Sealin |
| Office Supplies | 490909692 Tape,Yellow,36 Rolls Premium Carton Sealing Shipping Packing Packaging | $59.09 | far below comparable items | $45.27 | comparable item: 36 Rolls Premium Carton Sealing Shipping Packing P |
| Office Supplies | 3078446588 LUXPaper 13 x 19 Cardstock, 100lb Wasabi Green, 50/Pack | $57.13 | far below comparable items | $19.56 | comparable item: LUXPaper Cardstock, 8.5 x 14, 100lb Wasabi Green,  |
| Office Supplies | 259789509 72 Rolls 45mm Box Carton Sealing Packing Package Clear Sticky Transpar | $54.77 | far below comparable items | $47.33 | comparable item: 72 Rolls 45mm Box Carton Sealing Packing Package C |
| Office Supplies | 153268088 72 Rolls 45mm Box Carton Sealing Packing Package Clear Sticky Transpar | $54.55 | far below comparable items | $47.33 | comparable item: 72 Rolls 45mm Box Carton Sealing Packing Package C |
| Office Supplies | 803633814 72 Rolls 45mm Box Carton Sealing Packing Package Clear Sticky Transpar | $54.55 | far below comparable items | $47.33 | comparable item: 72 Rolls 45mm Box Carton Sealing Packing Package C |
| Office Supplies | 3171069410 LUXPaper Currency Envelopes, 70lb, Authentic Plaid, Red, 2 7/8 x 6 1/2 | $52.95 | far below comparable items | $19.44 | comparable item: LUXPaper Currency Envelopes, 70lb, White with Red  |
| Office Supplies | 151981274 36 Rolls Single-sided Carton Sealing Clear Packing Shipping Box Tape 2 | $52.53 | far below comparable items | $48.75 | comparable item: 72 Rolls 45mmx110 Yards Shipping Box Carton Sealin |
| Office Supplies | 619066840 Pen+Gear Copy Paper 10‑Ream Carton 92 Bright 20lb | $49.97 | far below comparable items | $7.72 | comparable item: Pen+Gear Copy Paper, White, 8.5" x 11", 20 lb., 92 |
| Office Supplies | 871830775 Barker Creek Computer Paper, Kai Ola Starfish, Decorative Paper, Stati | $32.68 | far below comparable items | $12.60 | comparable item: Barker Creek Designer Computer Paper, Kai Ola Star |
| Office Supplies | 1366781123 Pen+Gear Assorted Neon Card Stock, 8.5" x 11", 65 lb, 300 Sheets | $22.96 | far below comparable items | $4.74 | comparable item: Pen+Gear Assorted Neon Card Stock, 8.5" x 11", 65  |
| Office Supplies | 1644210800 Pen+Gear Assorted Pastel Copy Paper, 8.5" x 11", 20 lb, 600 Sheets | $22.96 | far below comparable items | $4.74 | comparable item: Pen+Gear Assorted Pastel Copy Paper, 8.5" x 11", 2 |
| Office Supplies | 2161537342 Pen+Gear Assorted Bright Card Stock, 8.5" x 11", 65 lb, 300 Sheets | $22.96 | far below comparable items | $7.45 | comparable item: Pen+Gear Assorted Bright Card Stock, 8.5" x 11", 6 |
| Office Supplies | 5144705708 Pen+Gear Kraft Card Stock Paper, 8.5"x 11", 65 lb, 180 Sheets | $20.88 | far below comparable items | $7.28 | comparable item: Pen+Gear Kraft Card Stock Paper, 8.5 in x 11 in, 6 |
| Office Supplies | 156912155 10PK Halloween Pencil Astm 2 | $0.09 | below range | $1.98 | comparable item: 24PK Halloween Pencil Astm 2 |
| Office Supplies | 36723647 Neon Eraser | $0.05 | below range | $26.06 | comparable item: Ticonderoga Neon Wedge Eraser, 30 Count |
| Office Supplies | 131554105 9-99433 ENVL - 7.25 x 5.5 - WHITE - POCKET - FLAP | $0.05 | below range | $14.06 | median price of its category |
| Office Supplies | 186223964 Services Ticketmaster Ticket | $0.03 | below range | $14.06 | median price of its category |
| Office Supplies | 335155404 Coats & Clark Tray Marker, 4 Feet, 1 Each | $0.03 | below range | $9.91 | median price of the same kind of item |
| Office Supplies | 678678795 Coats & Clark Tray Marker, 8ft, 1 Each | $0.03 | below range | $9.91 | median price of the same kind of item |
| Office Supplies | 15436188 Silly Bandz Fun Shapes - 24 Pack | $0.02 | below range | $23.07 | median price of its category |
| Office Supplies | 322609445 3 IN PDQ BOX | $0.02 | below range | $14.06 | median price of its category |
| Office Supplies | 736893703 24IN PDQ BOX | $0.02 | below range | $14.06 | median price of its category |
| Office Supplies | 3884684 JUMBO PAPER CLIPS | $0.01 | below range | $11.93 | comparable item: Office Impressions Paper Clips, Jumbo, 1000/Pack - |
| Office Supplies | 19340670 Office Impressions Colored Paper, 500 Sh | $0.01 | below range | $5.59 | comparable item: Office Impressions Colored Paper, 500 Sh |
| Office Supplies | 176304993 Scotch Tape Mail Perm Masking Tape Tray | $0.01 | below range | $9.18 | median price of the same kind of item |
| Office Supplies | 189186333 Homedics Demo 6 Sht Micro Cut Shrddr Bd-m600 Disp | $0.01 | below range | $14.06 | median price of its category |
| Office Supplies | 222427303 Homedics Demo 10 Sht Shredder Bd-10p Disp | $0.01 | below range | $39.76 | comparable item: HoMedics Black & Decker BD-61 Shredder |
| Office Supplies | 262611765 Label Refrigerate APOT 1000 | $0.01 | below range | $14.06 | median price of its category |
| Office Supplies | 430257767 Homedics Demo 6 Sht Cross Cut Shrddr Bd-s600 Disp | $0.01 | below range | $14.06 | median price of its category |
| Office Supplies | 580503573 Hairitage Department Manager Envelope | $0.01 | below range | $14.06 | median price of its category |
| Office Supplies | 595643923 WMT.com Preorder Dummy UPC 19 | $0.01 | below range | $14.06 | median price of its category |
| Office Supplies | 796069376 Homedics Demo 8 Sht Shredder Cc-800a Disp | $0.01 | below range | $49.88 | median price of the same kind of item |
| Office Supplies | 804138881 Licensed Bts Train - Highlighter | $0.01 | below range | $10.32 | median price of the same kind of item |
| Office Supplies | 841321478 Interactive Commicat Crk Select Card | $0.01 | below range | $10.00 | comparable item: Interactive Commicat Boost $10 Card |
| Office Supplies | 882625329 Colorbok Wm 28 Slot Paper Rack Display | $0.01 | below range | $23.07 | median price of its category |
| Office Supplies | 934457020 Licensed Bts Train - Marker | $0.01 | below range | $9.91 | median price of the same kind of item |
| Office Supplies | 2744224351 Jabra Walmart 1ft Display | $0.01 | below range | $29.99 | median price of its category |
| Office Supplies | 5853809546 BHG MAGNETIC STRIP RIVER GOLD O/S | $0.01 | below range | $14.06 | median price of its category |
| Office Supplies | 15616472437 8FT TAPE SIGNAGE 2025 | $0.01 | below range | $14.06 | median price of its category |
| Office Supplies | 15629123310 4FT TAPE SIGNAGE 2025 | $0.01 | below range | $14.06 | median price of its category |
| Office Supplies | 15629123311 4FT TAPE BIN STRIP W LTR | $0.01 | below range | $14.06 | median price of its category |
| Office Supplies | 15645521136 8FT TAPE BIN STRIP W LTR | $0.01 | below range | $14.06 | median price of its category |
| Office Supplies | 16818124328 Winning Ticket Redemption | $0.01 | below range | $14.06 | median price of its category |
| Party & Occasions | 23449654 Dixie Ultra®, GPC92117, 1/8-fold Premium Dinner Napkins, 400 / Carton, | $99.97 | far below comparable items | $7.51 | median price of the same kind of item |
| Party & Occasions | 500143366 PAPER PARTY GOODS EASTER SQUARE 8 PK 7&9IN PLATES/16 CT NAPKINS, Case  | $98.22 | far below comparable items | $64.73 | comparable item: GRADUATION PARTY STRAWS 20PK W/PAPER ICON 12PC MER |
| Party & Occasions | 471775171 150pc100ct Foil Pns | $98.10 | far below comparable items | $53.13 | comparable item: 24pc74ct Foil Tag A |
| Party & Occasions | 641829583 26" Peanuts 2D Pre-Lit Animated Yard Art Décor Snoopy and Woodstock on | $97.99 | far below comparable items | $6.06 | median price of the same kind of item |
| Party & Occasions | 881696005 LUAU LEI 4PC SET W/WRISTLETS & HEADBAND 6AST NEON COLORS, Case Pack of | $95.63 | far below comparable items | $95.63 | comparable item: LUAU LEI LEAFY ORCHIDS 3IN DIA 38IN L 5 AST COLORS |
| Party & Occasions | 39071427 Aristocrat Plastic Plates 10 1/4 Inches, White, Round, 125/Pack | $95.20 | far below comparable items | $25.00 | comparable item: Amscan Plastic Plates, 10-1/4", White, Pack Of 16  |
| Party & Occasions | 1365558957 Genuine Joe 10-1/4" Large Plastic Plates - 125 / Pack - Disposable - W | $95.16 | far below comparable items | $19.73 | comparable item: Genuine Joe, GJO10219, 3-compartment Disposable Pl |
| Party & Occasions | 21779005 Solo Cup Single-sided Poly Hot Cups - 8 fl oz - 1000 / Carton - Beige  | $93.66 | far below comparable items | $6.74 | median price of the same kind of item |
| Party & Occasions | 564752686 CANDY DISH CHRISTMAS 3AST SHAPES TREE/STAR/CANDY SHAPE 3COLORS, Case P | $92.35 | far below comparable items | $25.11 | comparable item: GIFT BOW CHRISTMAS STAR SHAPE 6IN 6AST HOLOGRAM CO |
| Party & Occasions | 16474716 9" Paper Plates, White (Pack of 75) | $92.34 | far below comparable items | $3.95 | comparable item: Paper Plates, 9 in, White, 20ct |
| Party & Occasions | 40744585 CANDY BUCKET W/LID PLASTIC CHRISTMAS PRINTS 2COLORS, Case Pack of 48 | $92.19 | far below comparable items | $7.23 | median price of the same kind of item |
| Party & Occasions | 1548261248 VEVOR 2-Person Ice Fishing Shelter Tent Portable Pop Up House Outdoor  | $91.51 | far below comparable items | $7.98 | median price of the same kind of item |
| Party & Occasions | 782906823 JAM Paper Medium Round Plastic Plates, Sea Blue, 9", 200 per Pack | $90.63 | far below comparable items | $7.74 | comparable item: JAM Paper Round Plastic Plates, Purple, 7", 20 per |
| Party & Occasions | 40593717 Silhouette Black Plastic Plates | $90.13 | far below comparable items | $1.60 | comparable item: 7" Black Plastic Plates, 12ct |
| Party & Occasions | 512349604 Seasonal 30in Foil Blue Wrap | $89.64 | far below comparable items | $12.77 | comparable item: Blue and White 3 Roll Reverse Foil Wrap |
| Party & Occasions | 46735459 Hoffmaster Dinner Napkins, 2-ply, 15 X 1 | $89.47 | far below comparable items | $4.37 | comparable item: Touch of Color Dinner Napkins, 2-Ply, 1/8 Fold, Iv |
| Party & Occasions | 382135088 6in Peeps Bunny Sk | $89.23 | far below comparable items | $1.96 | comparable item: PINK BUNNY |
| Party & Occasions | 698888535 Cascades PRO Select Dinner Napkins, 2-Ply, White, 16 3/4 x 14 3/4, 150 | $88.27 | far below comparable items | $46.85 | comparable item: Cascades Decor 1-Ply Dinner Napkins, White, 375 co |
| Party & Occasions | 661103051 Halloween Jack-O-Lantern Candy Bucket, Blue | $87.84 | far below comparable items | $1.58 | comparable item: Jack-o'-Lantern Banner, Multicolor, 7', Halloween  |
| Party & Occasions | 253967573 (500 pcs) 9" in Round Disposable Plates - Natural Sugarcane Bagasse Ba | $87.34 | far below comparable items | $18.99 | comparable item: (100 pcs) 9" in Round Disposable Plates - Natural  |
| Party & Occasions | 186856130 Bone Plastic Coffee Cups - 8oz Square Mugs with Handle - Disposable or | $85.71 | far below comparable items | $10.44 | comparable item: Black Plastic Coffee Cups - 8oz Square Mugs with H |
| Party & Occasions | 39071452 Genpak Silhouette Black Plastic Plates, 6 Inches, Round, 125/Pack | $85.69 | far below comparable items | $19.99 | comparable item: Hanna K Plastic Plates, Round, 10", Black, 50 Ct |
| Party & Occasions | 992973694 Cascades North River ServRite Dispenser Napkins, 1-Ply, 5x6 1/2, White | $85.47 | far below comparable items | $38.77 | comparable item: Cascades North River Perky Dispenser Napkins, 1-Pl |
| Party & Occasions | 737745284 BREKX Aspen Large Oval Stainless Steel Beverage Tub, 25 Qt, Hammered S | $84.99 | far below comparable items | $4.89 | median price of the same kind of item |
| Party & Occasions | 17197068 Canel's Rainbow Mix Candy, 48 oz (Pack of 12) | $84.96 | far below comparable items | $10.88 | comparable item: Now and Later Original Mix Candy Bag, 22 Oz |
| Party & Occasions | 24405383 Morcon Paper Dinner Napkins, 2-Ply, 15 x 17, White, 100/Pack, 30 Packs | $84.94 | far below comparable items | $41.40 | comparable item: Morcon Tissue Morsoft Dispenser Napkins, 1-Ply, 3. |
| Party & Occasions | 834587746 FirsTime & Co. Silver Homestead Outdoor Beverage Tub, Farmhouse, Aged, | $83.86 | far below comparable items | $4.89 | median price of the same kind of item |
| Party & Occasions | 54793308 #17 Mini Folded Card (2 9/16 x 3 9/16) - Candy Pink (500 Qty.) | $83.19 | far above the same kind of item | $23.90 | comparable item: #17 Mini Folded Card (2 9/16 x 3 9/16) - Candy Pin |
| Party & Occasions | 453481490 Christmas Airblown Inflatables Animated POP-Up Dog Gift Box, 2.7 ft. | $82.60 | far below comparable items | $53.10 | comparable item: Gemmy Airblown Inflatables Christmas Inflatable 9' |
| Party & Occasions | 39893647 Argento Black Plastic Cutlery Set - with White Napkin, Polka Dot Ribbo | $81.78 | far below comparable items | $18.75 | comparable item: Design Imports Z02035 Polka Dot Napkin - Red & Whi |
| Party & Occasions | 54521929 A7 Z-Fold Invitation (5 x 7) - Candy Pink (100 Qty.) | $80.88 | far above the same kind of item | $21.90 | comparable item: 6 1/4 x 6 1/4 Z-Fold Invitation - Candy Pink (10 Q |
| Party & Occasions | 690090223 Safavieh Naka 2 Tier Outdoor Copper Beverage Tub with Stand | $79.99 | far below comparable items | $4.89 | median price of the same kind of item |
| Party & Occasions | 42450821 Genpak Aristocrat Plastic Plates, 9 Inches, White, Round, 125/Pack | $79.61 | far below comparable items | $25.00 | comparable item: Amscan Plastic Plates, 10-1/4", White, Pack Of 16  |
| Party & Occasions | 630759427 Cascades Cascades for ServOne Napkins, 1-Ply, 6 1/2 x 4 1/4, Natural,  | $78.52 | far below comparable items | $36.06 | comparable item: Cascades Cascades for ServOne Napkins, 1-Ply, 6 1/ |
| Party & Occasions | 469035862 Cascades North River Dinner Napkins, 2-Ply, 3 3/4 x 8 1/2, White, 100/ | $78.36 | far below comparable items | $69.09 | comparable item: Cascades North River 2-Ply Dinner Napkins, White,  |
| Party & Occasions | 839280842 JAM Paper Small Round Plastic Plates, Purple, 7", 200 per Pack | $78.26 | far below comparable items | $7.74 | comparable item: JAM Paper Round Plastic Plates, Purple, 7", 20 per |
| Party & Occasions | 799333306 FAVOR BOXES 6PK CANDY SHAPE 4AST PRINTS 4 X 1.5IN X 1.5IN H, Case Pack | $78.04 | far above the same kind of item | $7.23 | median price of the same kind of item |
| Party & Occasions | 50111813 Cascades North River ServRite 1-Ply Dispenser Napkins, White, 500 coun | $77.68 | far below comparable items | $51.46 | comparable item: Cascades North River 1-Ply Dinner Napkins, White,  |
| Party & Occasions | 51935230 Genpak Aristocrat Plastic Plates, 6 Inches, White, Round, 125/Pack (70 | $76.86 | far below comparable items | $42.00 | comparable item: Huhtamaki Round Heavyweight Plastic Plates, 9" Dia |
| Party & Occasions | 51935137 Classicware® Clear Plastic Plates, 9", Pack Of 180 | $74.48 | far below comparable items | $59.46 | comparable item: WNA Classicware 6 in. Clear Plastic Plates, 10 cou |
| Party & Occasions | 940697033 Way To Celebrate 12pcse Ss Peeps T | $71.76 | far below comparable items | $4.88 | median price of the same kind of item |
| Party & Occasions | 779455127 ProductWorks Peanuts Snoopy Santa Pre Lit Christmas Yard Decoration | $71.44 | far below comparable items | $40.25 | comparable item: 18" Pre-Lit 3-D Sesame Street Waving Elmo Christma |
| Party & Occasions | 382855810 Foil Horns With Tassel Pk/100 | $69.99 | far below comparable items | $6.98 | comparable item: Beistle 9" Foil Horns Silver 30/Pack 88092-S |
| Party & Occasions | 10982421506 PEEPS IRIDESCENT AST | $65.37 | far below comparable items | $4.88 | median price of the same kind of item |
| Party & Occasions | 945124288 Sugarfiber Disposable 7 inch Compostable Natural Round Small Paper Pla | $63.38 | far below comparable items | $17.59 | comparable item: Sugarfiber Disposable 7 inch Compostable Natural R |
| Party & Occasions | 788183165 4.5 ft. L Christmas Yard Inflatables Peanuts Snoopy In Airplane Scene | $62.99 | far above the same kind of item | $32.56 | comparable item: Holiday Time Yard Inflatables Peanuts: Snoopy, 5 f |
| Party & Occasions | 239148094 24in Peeps Bunny Asm | $55.43 | far below comparable items | $1.96 | comparable item: PINK BUNNY |
| Party & Occasions | 302789365 Way to Celebrate 20 count Cello Easter Mini Treat Bags 4"x6" with 20 W | $0.09 | below range | $3.38 | comparable item: Way to Celebrate 20 count Cello Easter Treat Bags  |
| Party & Occasions | 710230799 Premium Hard Plastic 9 OZ Party Cups l Old Fashioned Tumblers 9-Ounce  | $0.09 | below range | $17.97 | median price of the same kind of item |
| Party & Occasions | 481025898 Premium Hard Plastic 9 OZ Party Cups l Old Fashioned Tumblers 9-Ounce  | $0.06 | below range | $102.48 | median per-unit price of comparable items |
| Party & Occasions | 126946337 Way To Celebrate Easter Bunny Ears Headband | $0.05 | below range | $4.27 | comparable item: Way To Celebrate Easter Bunny Ears Headband |
| Party & Occasions | 127401259 Celebrations 32h Xl: Hvd White Heart Pink & Red | $0.05 | below range | $2.37 | comparable item: Celebrations 18h Xl: Hvd White Heart Pink & Red |
| Party & Occasions | 203224987 Way To Celebrate Easter Pom Pom Bunny Ear Headband | $0.05 | below range | $1.61 | comparable item: Way To Celebrate Easter Bunny Ear Headband |
| Party & Occasions | 368147709 Way To Celebrate Easter Bunny Ear Headband | $0.05 | below range | $1.61 | comparable item: Way To Celebrate Easter Bunny Ear Headband |
| Party & Occasions | 950407817 Way To Celebrate Easter Gold Tone Crown Headband | $0.05 | below range | $4.88 | comparable item: Way To Celebrate Silver Crown Headband for Easter |
| Party & Occasions | 16361104855 Mainstays Red Bow Round Plastic Plate, 10.5 in | $0.05 | below range | $0.50 | comparable item: Mainstays - Red Round Plastic Plate, 10.5-inch |
| Party & Occasions | 138915089 Seasonal Happy Birthday Printed Streamer | $0.03 | below range | $5.41 | comparable item: Happy Birthday Jointed Banner, 1pk |
| Party & Occasions | 982372034 CARDBOARD 8 PEG SIDEKICK | $0.02 | below range | $11.90 | median price of its category |
| Party & Occasions | 685698692 Greeting Cards* | $0.01 | below range | $14.18 | median price of the same kind of item |
| Party & Occasions | 808660381 Harman Party Box Demo Station | $0.01 | below range | $11.90 | median price of its category |
| Party & Occasions | 944017180 Eero Pdq With Pull Cards | $0.01 | below range | $11.90 | median price of its category |
| Party & Occasions | 5395277452 Trend Pod WOW Header - DAP 5005 | $0.01 | below range | $17.92 | median price of its category |
| Party & Occasions | 5875461851 Wk 27 Trend Pod WOW Header - DAP 5064 | $0.01 | below range | $17.92 | median price of its category |
| Personal Care | 20121873121 Old Spice x NFL Ultimate Collector's Edition Gift Pack for Men, Authen | $150.00 | far below comparable items | $50.00 | comparable item: Old Spice x The Super Mario Galaxy Movie Ultimate  |
| Personal Care | 20175114040 Old Spice x NFL Ultimate Collector's Edition Gift Pack for Men with Au | $150.00 | far below comparable items | $15.00 | comparable item: Old Spice x NFL Collector's Edition Holiday Gift P |
| Personal Care | 716450722 Truefitt & Hill Wellington Razor Fusion Ebony | $149.99 | far below comparable items | $101.72 | comparable item: Truefitt & Hill Wellington Razor (FUSION) - # Porc |
| Personal Care | 36259400 Braun Series 5 5190cc ($20 Mail In Rebate Available) Men's Electric Fo | $149.97 | far below comparable items | $13.05 | median price of the same kind of item |
| Personal Care | 166425126 GilletteLabs Heated Razor Starter Kit - 1 Handle, 2 Blade Refills, 1 C | $149.97 | far below comparable items | $27.97 | comparable item: GilletteLabs Body + Intimate Razor Blade Refills,  |
| Personal Care | 407062822 FREE $20 Gift Card with Braun Series 5 5190cc Men's Electric Foil Shav | $149.97 | far below comparable items | $124.94 | comparable item: FREE $20 eGift Card with Braun Series 5 5190cc Men |
| Personal Care | 23861059 Philips Sonicare Flexcare HX6921/01 Rechargeable Sonic Toothbrush Hand | $149.95 | far below comparable items | $8.99 | median price of the same kind of item |
| Personal Care | 900390979 Free $25 Gift Card with Braun Series 5 5190cc Men's Electric Foil Shav | $149.94 | far below comparable items | $124.94 | comparable item: FREE $20 eGift Card with Braun Series 5 5190cc Men |
| Personal Care | 140652932 Pearl Tampons Regular, 36/Box, 12 Box/Carton | $148.03 | far below comparable items | $26.96 | comparable item: Tampax Pearl Unscented Tampons Regular (96 Count) |
| Personal Care | 15042009452 GN Neem Toothpaste S | $147.76 | far below comparable items | $4.50 | comparable item: Dabur Herbal Neem Toothpaste 154G |
| Personal Care | 503126689 Moroccan Black Soap - Vanilla - 5 Kilo | $147.04 | far below comparable items | $116.60 | comparable item: Moroccan Black Soap - Natural - 5 Kilo |
| Personal Care | 988446580 Moroccan Black Soap - Amber Musk - 5 Kilo | $147.04 | far below comparable items | $20.00 | comparable item: Moroccan Black Soap Exfoliating Experience - Amber |
| Personal Care | 211458532 Waterpik Sonic-Fusion Flossing Toothbrush, Electric Toothbrush & Water | $144.00 | far below comparable items | $8.99 | median price of the same kind of item |
| Personal Care | 242624260 Waterpik Sonic-Fusion Flossing Toothbrush, Electric Toothbrush & Water | $144.00 | far below comparable items | $74.74 | comparable item: Waterpik Complete Care 5.0 Water Flosser + Sonic E |
| Personal Care | 758800056 LOTION-SOAP DUO ASSO | $144.00 | far below comparable items | $13.61 | median price of the same kind of item |
| Personal Care | 249345607 Safety Razor African Cowhorn | $143.61 | far below comparable items | $30.00 | comparable item: BEVEL SAFETY RAZOR |
| Personal Care | 121800208 TTL 2PK + GUM TB 2CT | $143.28 | far below comparable items | $6.62 | median price of the same kind of item |
| Personal Care | 41069963 Treated Suction Toothbrush Kits | $142.23 | far below comparable items | $10.45 | comparable item: Open Suction Catheter Kits - DYND40972H |
| Personal Care | 845301835 Dial Professional DIA33125A Basic Bar Soap - 500 Per Case | $140.67 | far below comparable items | $4.86 | comparable item: Herban Cowboy - Dusk Bar Soap - 5 Ounce - 6 Per Ca |
| Personal Care | 100004431 Gillette Labs Men's Heated Razor Starter Kit - 1 Handle, 2 Blade Refil | $139.99 | far below comparable items | $29.89 | comparable item: Gillette Labs with Exfoliating Bar Men's Razor - 1 |
| Personal Care | 105545405 Lemongrass Extract Oil for Scalp And Oil Thick Realistic Dildo Soak Ro | $139.97 | far below comparable items | $81.29 | comparable item: Lemongrass Extract Oil for Scalp And Oil Thick Rea |
| Personal Care | 110160670 Soft Back Brush for Shower Slick Lotion Applicator for Back Parts Wash | $139.97 | far below comparable items | $62.71 | comparable item: Soft Back Brush for Shower Slick Lotion Applicator |
| Personal Care | 116419731 And Jillian Hair Removal Eyelash Conditioner Natural Curly Hair Organi | $139.97 | far below comparable items | $77.76 | comparable item: Home Hair Care Hair Drops for Growth for Shampoo O |
| Personal Care | 137534602 compatible with Mace Oil Soap Travel Holder Drops for Nails Oil Bulk 3 | $139.97 | far below comparable items | $13.61 | median price of the same kind of item |
| Personal Care | 139028901 Lemongrass Extract Oil for Scalp And Oil Thick Realistic Dildo Soak Ro | $139.97 | far below comparable items | $81.29 | comparable item: Lemongrass Extract Oil for Scalp And Oil Thick Rea |
| Personal Care | 148484549 Toothbrush Kids 5-7 Soft Toothbrushes Firm Very Expensive Items Toothb | $139.97 | far below comparable items | $8.99 | median price of the same kind of item |
| Personal Care | 196705508 Toothbrush Head Gel for Quality Motion All Toothbrush Hotel Toothbrush | $139.97 | far below comparable items | $8.99 | median price of the same kind of item |
| Personal Care | 39852850 Pure & Natural Body and Facial Soap, Fresh Scent, # 3/4 Flow Wrap Bar, | $138.99 | far below comparable items | $92.15 | comparable item: Body and Facial Soap Fresh Scent, 1 1/2 Flow Wrap  |
| Personal Care | 46635105 Philips Sonicare HealthyWhite Plus, Rechargeable toothbrush, HX8911/02 | $136.78 | far below comparable items | $59.51 | comparable item: Philips Sonicare Dailyclean 2100 Rechargeable Elec |
| Personal Care | 115411233 Straight Razor Horn | $136.03 | far below comparable items | $102.56 | comparable item: Straight Razor |
| Personal Care | 10652012 Philips Sonicare R710 Healthy White Rechargeable Toothbrush HX6711/02 | $135.99 | far below comparable items | $8.99 | median price of the same kind of item |
| Personal Care | 290820565 BONUS $30 eGift Card with Braun Series 7-790cc Men's Electric Foil Sha | $134.94 | far below comparable items | $124.94 | comparable item: FREE $20 eGift Card with Braun Series 5 5190cc Men |
| Personal Care | 27676553 Scott, KCC91748, Super-Duty Skin Cleanser, 2 / Carton, Green | $132.60 | far below comparable items | $74.02 | comparable item: Scott, KCC41863, Super Duty Skin Cleanser, 2 / Car |
| Personal Care | 228320282 Razolution Vintage Razor | $131.95 | far below comparable items | $88.62 | comparable item: Razolution Vintage Razor |
| Personal Care | 552872632 Razolution Vintage Razor | $131.95 | far below comparable items | $88.62 | comparable item: Razolution Vintage Razor |
| Personal Care | 707594776 Razolution Vintage Razor | $131.95 | far below comparable items | $88.62 | comparable item: Razolution Vintage Razor |
| Personal Care | 44320865 Scott, KCC41864, Super Duty Skin Cleanser, 2 / Carton, Green | $131.88 | far below comparable items | $74.02 | comparable item: Scott, KCC41863, Super Duty Skin Cleanser, 2 / Car |
| Personal Care | 54041006 Philips Sonicare 3 Series Rechargeable Sonic Toothbrush, HX6632/18 | $131.40 | far below comparable items | $64.99 | comparable item: Philips Sonicare 5700 Series Rechargeable Electric |
| Personal Care | 48173550 Sonicare FlexCare+ Toothbrush with $15 Gift Card | $129.95 | far below comparable items | $34.95 | comparable item: Sonicare Essence Toothbrush with $5 Gift Card |
| Personal Care | 48173551 Sonicare FlexCare+ w/o sanitizer Toothbrush with $15 Gift Card | $129.95 | far below comparable items | $8.99 | median price of the same kind of item |
| Personal Care | 48278117 Sonicare FlexCare+ Toothbrush with $20 Gift Card | $129.95 | far below comparable items | $34.95 | comparable item: Sonicare Essence Toothbrush with $5 Gift Card |
| Personal Care | 49433071 Braun Silk-Epil 9 Wet & Dry 3-in-1 Spa Epilation & Exfoliation System | $127.98 | far below comparable items | $59.57 | comparable item: Braun Silk-epil 5 5-511 - Wet & Dry Cordless Epila |
| Personal Care | 46887151 Dial Professional Dia00115A 0.75 Oz. Skin Care Bar Soap, Cocoa Butter | $124.99 | far below comparable items | $1.70 | comparable item: AMBI Cocoa Butter Bar Soap, 3.5 oz |
| Personal Care | 48278118 Sonicare FlexCare+ w/o sanitizer Toothbrush with $20 Gift Card | $123.90 | far below comparable items | $8.99 | median price of the same kind of item |
| Personal Care | 1540464439 Tampax® Pearl Tampons, Regular, 36/box, 12 Box/carton | $123.49 | far below comparable items | $26.96 | comparable item: Tampax Pearl Unscented Tampons Regular (96 Count) |
| Personal Care | 23157447 Tampax Hospeco Vending Machine Tampons Bulk | $123.08 | far below comparable items | $25.66 | comparable item: Tampax Hospeco Vending Machine Tampon Sleeves |
| Personal Care | 36151149 Gojo Shower Up Soap & Shampoo | $122.26 | far below comparable items | $8.09 | median price of the same kind of item |
| Personal Care | 50337130 Philips Sonicare HealthyWhite+ Electric Rechargeable Toothbrush w/Tong | $120.95 | far below comparable items | $59.51 | comparable item: Philips Sonicare Dailyclean 2100 Rechargeable Elec |
| Personal Care | 313762223 Horny Honey Stimulating Arousal - 144 Piece Display - 2 Cc. Pillow Pac | $120.58 | far below comparable items | $9.44 | median price of the same kind of item |
| Personal Care | 105086397 Oral-B Toothbrush, iO Series 6 Electric Toothbrush with (1) Brush Head | $119.97 | far below comparable items | $6.64 | median per-unit price of comparable items |
| Personal Care | 250704458 Oral-B Smart 5500 Electric Rechargeable Toothbrush, Black | $119.97 | far below comparable items | $79.99 | comparable item: Oral-B Smart 1500 Electric Rechargeable Toothbrush |
| Personal Care | 2112636038 NAIR 12ct MIXED | $119.64 | far below comparable items | $2.75 | comparable item: ONE Mixed Pleasures, 96-Count |
| Personal Care | 55489992 Vvf Amenities Dia06009A 0.75 Oz. Wrapped Basics Bar Soap | $117.48 | far below comparable items | $6.97 | median price of the same kind of item |
| Personal Care | 174136932 Care Ve Numbing Gel Super Sponge Body Lotion for Women Smell Good Fair | $116.64 | far below comparable items | $11.35 | median price of the same kind of item |
| Personal Care | 19217612 SCRUBS, ITW92991, Lemon Hand Sanitizer Wipes, 1 Each, Blue,White | $116.12 | far below comparable items | $5.98 | median price of the same kind of item |
| Personal Care | 192292563 Seal Coupons ning Mouthwash Travel Size Toothpaste without Fluoride To | $116.06 | far below comparable items | $6.47 | median price of the same kind of item |
| Personal Care | 583318771 24 Faubourg Body Lotion 6.5 Oz / 192 Ml for Women by Hermes | $115.00 | far below comparable items | $25.48 | comparable item: Guepard By Guepard For Women Body Lotion 6.7 Oz /  |
| Personal Care | 24511364 Oral-B PC1500 Professional Care 1500 Rechargable Toothbrush | $114.33 | far below comparable items | $8.99 | median price of the same kind of item |
| Personal Care | 293589493 LOLA SK Tampon 16 Count | $111.68 | far below comparable items | $9.82 | median price of the same kind of item |
| Personal Care | 948540827 Philips Satinelle Prestige Epilator, Wet & Dry Electric Hair Removal,  | $109.95 | far below comparable items | $9.99 | median price of the same kind of item |
| Personal Care | 2143924 Sonicare Elite 7200 Power Toothbrush | $108.32 | far below comparable items | $10.85 | comparable item: Smurfs Power Toothbrush 1ct |
| Personal Care | 409737010 BATH BOMB ASSOR | $108.00 | far below comparable items | $5.00 | comparable item: BATH BOMB |
| Personal Care | 376867215 Summers Eve Se Mix Wash 24pc | $107.52 | far below comparable items | $5.48 | median price of the same kind of item |
| Personal Care | 23215082 RMC, IMP25176488, Naturelle Tampons, 500 / Carton, White | $106.05 | far below comparable items | $64.14 | comparable item: Impact Products, IMP25189973, Naturelle Plus Sanit |
| Personal Care | 108627306 Vvf Amenities Dia00194A 1.5 Oz. Deodorant Bar Soap, White | $105.92 | far below comparable items | $1.38 | median per-unit price of comparable items |
| Personal Care | 1322092230 EVO SPM-1 Rechargeable Spider-Man Sonic Toothbrush with Travel Case fo | $104.88 | far below comparable items | $8.99 | median price of the same kind of item |
| Personal Care | 442211903 SmartMouth Mouthwash Travel Packets for 24 Hours of Fresh Breath Guara | $103.56 | far below comparable items | $25.89 | comparable item: SmartMouth Mouthwash Travel Packets for 24 Hours o |
| Personal Care | 47074141 Oral-B Deep Sweep 5000 Smartseries with Bluetooth Electric Rechargeabl | $102.76 | far below comparable items | $49.94 | comparable item: Oral-B Deep Sweep 1000 Electric Rechargeable Power |
| Personal Care | 771261822 Dazzlepro elements sonic toothbrush and uv sanitizing base - silver | $101.23 | far below comparable items | $26.80 | comparable item: Dazzlepro Elements Sonic Toothbrush and UV Sanitiz |
| Personal Care | 46213239 Dazzlepro elite sonic toothbrush with uv sanitizing charging case sky | $99.99 | far below comparable items | $70.80 | comparable item: Smile bright store platinum electronic sonic tooth |
| Personal Care | 779013103 Bluestone Rechargeable Sonic Toothbrush with UV Sanitizer and 12 Heads | $99.99 | far below comparable items | $18.79 | comparable item: Bluestone Rechargeable Sonic Toothbrush with 10 To |
| Personal Care | 916427761 WaterPik Complete Care 7.0 Toothbrush & Flosser | $99.99 | far below comparable items | $8.99 | median price of the same kind of item |
| Personal Care | 16019913569 MANSCAPED® Chairman Plus Precision Pack, Men's Electric Foil Shaver fo | $99.97 | far below comparable items | $16.76 | median per-unit price of comparable items |
| Personal Care | 3085946578 Oral‑B Toothbrush, iO Series 4 Rechargeable Electric Toothbrush for Ad | $99.94 | far below comparable items | $44.97 | comparable item: Oral-B Toothbrush, iO Series 2 Rechargeable Electr |
| Personal Care | 199418530 Bath Scrubbers for Elderly Long Shower Brush for Back Back Scrub Brush | $99.79 | far below comparable items | $8.91 | median price of the same kind of item |
| Personal Care | 111663708 Oral- B ProAdvantage Rechargeable Toothbrushes, 4 Ct | $97.79 | far below comparable items | $7.44 | comparable item: Oral-B ProAdvantage Deep Clean + Whitening Toothbr |
| Personal Care | 46739925 3/4 lbs. Face and Body Bar Soap - Beach Mist (1000/Carton) | $95.73 | far below comparable items | $43.60 | comparable item: 1-1/2 lbs. Face and Body Bar Soap - Beach Mist (50 |
| Personal Care | 389909575 No. 1-1/2 Unwrapped Amenity Bar Soap - Fresh Scent (500/Carton) | $95.73 | far below comparable items | $53.10 | comparable item: No. 3 Face and Body Amenity Soap - Floral Scent (1 |
| Personal Care | 986369405 Dazzlepro Elements Sonic Toothbrush and UV Sanitizing Base - Charcoal | $94.95 | far below comparable items | $26.80 | comparable item: Dazzlepro Elements Sonic Toothbrush and UV Sanitiz |
| Personal Care | 696200456 EVO IRM-1 Rechargeable Iron Man Sonic Toothbrush with Travel Case for  | $94.24 | far below comparable items | $8.99 | median price of the same kind of item |
| Personal Care | 105732934 Health Toe Instant Beauty Gel Cocoa Butter for Stretch Marks Enhanceme | $93.31 | far below comparable items | $8.09 | median price of the same kind of item |
| Personal Care | 169754297 Bath Scrubbers for Elderly Long Shower Brush for Back Back Scrub Brush | $93.31 | far below comparable items | $8.91 | median price of the same kind of item |
| Personal Care | 43583970 Philips Sonicare HealthyWhite+ electric rechargeable toothbrush, HX891 | $92.00 | far below comparable items | $59.51 | comparable item: Philips Sonicare Dailyclean 2100 Rechargeable Elec |
| Personal Care | 38335635 Sonicare Plaque Control Toothbrush Promo | $91.60 | far below comparable items | $34.95 | comparable item: Sonicare Plaque Control Black Toothbrush with $5 G |
| Personal Care | 133581210 Toothbrush Boys Toothbrush for Toothbrush Tooth Cap Tongue Cleaning An | $90.72 | far below comparable items | $8.99 | median price of the same kind of item |
| Personal Care | 168354660 Good Gums Brush Toothbrushes Soft Manual Toothbrush Medium Battery Too | $90.72 | far below comparable items | $8.99 | median price of the same kind of item |
| Personal Care | 54988049 Pursonic Pro Series Deluxe Dual Handle Rechargeable Sonic Toothbrush w | $90.26 | far below comparable items | $79.27 | comparable item: Pursonic Pro Series Deluxe Dual Handle Rechargeabl |
| Personal Care | 409369683 Dazzlepro Elements Sonic Toothbrush and UV Sanitizing Base - Gold | $89.99 | far below comparable items | $26.80 | comparable item: Dazzlepro Elements Sonic Toothbrush and UV Sanitiz |
| Personal Care | 48278106 Sonicare HealthyWhite Toothbrush with $10 Gift Card | $89.95 | far below comparable items | $34.95 | comparable item: Sonicare Essence Toothbrush with $5 Gift Card |
| Personal Care | 978382569 Oral-B Toothbrush, Pro 1000 CrossAction Rechargeable Electric Toothbru | $89.94 | far below comparable items | $29.97 | comparable item: Oral‑B Pro 500 Rechargeable Electric Toothbrush, B |
| Personal Care | 1805456598 Tork Clarity Hand Soap Foam S4 | $88.99 | far below comparable items | $1.97 | comparable item: Softsoap Hand Soap 8.5 Oz |
| Personal Care | 187894593 Vvf Amenities Dia06010A 1.5 Oz. Wrapped Basics Bar Soap | $88.53 | far below comparable items | $1.38 | median per-unit price of comparable items |
| Personal Care | 35501322 Kirk's Original Coco Castile Bar Soap, 4 | $87.09 | far below comparable items | $3.25 | comparable item: Kirk's Original Coco Castile Natural Bar Soap, 4 o |
| Personal Care | 588283175 WipesPlus, WIP37503, Hand Sanitizer Wipes, 12 / Carton, White | $86.95 | far below comparable items | $12.83 | comparable item: Caresour Hand Sanitizer Wipes 50 Wipes W-075 |
| Personal Care | 185345507 Teeth ning for Sensitive Teeth Desensitizing Toothpaste Nose Clean Tee | $86.40 | far below comparable items | $6.47 | median price of the same kind of item |
| Personal Care | 374945054 Johnson Diversey 05487. Soft Care Lotionized Hand Soap, 1,000 Ml cartr | $86.18 | far below comparable items | $4.99 | median price of the same kind of item |
| Personal Care | 912107196 Kerastase Chronologiste Le Bain Revitalising Shampoo 8.5 oz. & Chronol | $84.62 | far below comparable items | $4.86 | median per-unit price of comparable items |
| Personal Care | 2356038900 Holiday Bath Bomb As | $84.00 | far below comparable items | $5.00 | comparable item: BATH BOMB |
| Personal Care | 131600424 Relaxing Bath Bars for Kids Baby Bath for Toddler Bath Organic Kids Ba | $83.61 | far below comparable items | $8.01 | median price of the same kind of item |
| Personal Care | 140595431 Skin Spa Night Organic Oil Summers Eve Feminine Wash Cucumber Melon Sc | $83.61 | far below comparable items | $5.84 | median price of the same kind of item |
| Personal Care | 175438457 Baby Belly Button Band under 1 Plaque Remover Items under $5 Water Pic | $82.75 | far below comparable items | $7.69 | median price of the same kind of item |
| Personal Care | 863610011 Stain Remover Teeth Tooth Polisher Toothpaste Travel Pack Bio Clean Ha | $82.75 | far below comparable items | $6.47 | median price of the same kind of item |
| Personal Care | 51947314 Antimicrobial Foaming Hand Wash | $80.80 | far below comparable items | $61.38 | comparable item: Antimicrobial Foaming Hand Wash |
| Personal Care | 412623992 Philips sonicare essence+ gum health & airfloss rechargeable electric  | $79.95 | far below comparable items | $6.62 | median price of the same kind of item |
| Personal Care | 585899049 6 Pack - Listerine Ultraclean Antiseptic Arctic Mint 1000 mL | $79.94 | far below comparable items | $121.73 | comparable item: Listerine Ultraclean Antiseptic Mouthwash, Arctic  |
| Personal Care | 55521995 Philips Sonicare Essence+ Gum Health & Airfloss Rechargeable Electric  | $79.72 | far below comparable items | $6.62 | median price of the same kind of item |
| Personal Care | 371265548 Sterile Lubricating Jelly - MDS032273Z | $79.44 | far below comparable items | $9.94 | comparable item: Sterile Lubricating Jelly - MDS032285H |
| Personal Care | 37949498 Renown Foam Lotion Hand Soap Refill, Pink, 2,000Ml | $78.89 | far below comparable items | $47.11 | comparable item: Renown Counter-Mounted Foam Hand Soap Refill, Pink |
| Personal Care | 46635083 Philips Sonicare 3 Series Gum Health, Hx | $78.66 | far below comparable items | $6.62 | median price of the same kind of item |
| Personal Care | 145118495 Mint Fresh Mouthwash Fresh Breath Toothpaste for Puppies Toothpaste Ge | $77.37 | far below comparable items | $6.47 | median price of the same kind of item |
| Personal Care | 186577050 Three Wishes Mint Toothpaste with Fluoride Opulence Teeth ning Trays T | $77.37 | far below comparable items | $6.47 | median price of the same kind of item |
| Personal Care | 199208745 ning Teeth Kids ning Toothpaste Intensive Stain Removal ning Toothpast | $77.37 | far below comparable items | $6.47 | median price of the same kind of item |
| Personal Care | 115305363 Dial Antibacterial Deodorant Bar Soap, Floral, Unwrapped, White, 1.5 o | $76.93 | far below comparable items | $1.38 | median per-unit price of comparable items |
| Personal Care | 764812279 BATH SPONGE W/STRETCHY SILKY LOOP HANDLE 55GM AST COLORS IN, Case Pack | $75.31 | far below comparable items | $5.86 | median price of the same kind of item |
| Personal Care | 451257820 Sensodyne Pronamel Gentle Whitening Sensitive Toothpaste, Alpine Breez | $75.28 | far below comparable items | $6.97 | comparable item: Sensodyne Pronamel Gentle Whitening Sensitive Toot |
| Personal Care | 47217515 Sensodyne Pronamel Gentle Whitening Fluoride Toothpaste to Strengthen  | $71.72 | far below comparable items | $7.80 | comparable item: Sensodyne Pronamel Gentle Whitening Fluoride Tooth |
| Personal Care | 280725783 Summers Eve 18pcse Astd Cloth S | $68.04 | far below comparable items | $3.78 | comparable item: Summers Eve Summer's Eve Sensitive Cloth Bonus 40c |
| Personal Care | 15110836 BODYCOLOGY 6PC CREAM/HAND SANITIZER ACETATE SAMPLER BOX | $65.54 | far below comparable items | $10.00 | comparable item: BODYCOLOGY 6PC CREAM/BUTTER ACETATE SAMPLER BOX |
| Personal Care | 512091493 Go-jo Industries Antibacterial Plum Foam Hand Wash, Plum Scent, 1,200  | $63.45 | far below comparable items | $21.20 | comparable item: GOJO Antibacterial Foam Hand Wash, 700mL Refill, P |
| Personal Care | 37976680 Renown Efm Foam Hand Soap, 1,250Ml, Dark Green | $56.13 | far below comparable items | $23.55 | comparable item: Renown Counter-Mounted Foam Hand Soap Refill, Pink |
| Personal Care | 37699137 PURELL Advanced Instant Hand Sanitizer Gel, 1 oz Bottle, Lemon Scent,  | $56.06 | far below comparable items | $1.09 | comparable item: Purell Advanced Hand Sanitizer Refreshing Gel 2 oz |
| Personal Care | 55490006 Lever 2000 Perfectly Fresh Moisturizing Bar Hand Soap 3.15 oz CB327126 | $55.13 | far below comparable items | $3.96 | comparable item: Lever 2000 Moisturizing Bar, Fresh Aloe - Two 4 oz |
| Personal Care | 37917687 Renown Foam Hand Soap For Through-The-Counter Dispensers | $53.37 | far below comparable items | $47.11 | comparable item: Renown Counter-Mounted Foam Hand Soap Refill, Pink |
| Personal Care | 6010147853 Alvantor Whitening Toothpaste for Bad Breath and Tooth Care, 1 fl. oz | $49.99 | far below comparable items | $3.00 | comparable item: Alvantor Toothpaste Cleaning Bad Breath Tooth Care |
| Personal Care | 20732824521 Alvantor Toothache Pain Relief Spray, Soothes Gum and Instant Relief,  | $49.99 | far below comparable items | $8.07 | comparable item: Alvantor Toothache Pain Relief Spray, Soothes Gum  |
| Personal Care | 21082050095 Alvantor Turmeric Keratin Exfoliating Body Spray, 3.38 fl oz | $49.99 | far below comparable items | $7.99 | comparable item: Alvantor Turmeric Keratin Exfoliating Body Spray,  |
| Personal Care | 10290798 Dial Body Wash, Spring Water, 11.75 Ounce | $47.81 | far below comparable items | $2.51 | comparable item: Dial Body Wash, Spring Water, 21 Ounce |
| Personal Care | 20911156617 Dr Teal's 24 Hour Moisture Body Lotion with Lavender Essential Oil & ( | $38.75 | far below comparable items | $13.50 | comparable item: Dr Teal's 24 Hour Moisture Body Lotion with Lavend |
| Personal Care | 20838251880 ( & Dr Teal's Epsom Salt Magnesium Soak, Soothe & Sleep with Lavender, | $37.57 | far below comparable items | $4.22 | comparable item: Dr Teal's Epsom Salt Magnesium Soak, Soothe & Slee |
| Personal Care | 20892807272 ( & Dr Teal's Epsom Salt Magnesium Soak, Relax & Relief with Eucalyptu | $35.79 | far below comparable items | $9.84 | comparable item: Dr Teal's Epsom Salt Magnesium Soak, Relax & Relie |
| Personal Care | 14133208666 Dove Winter Treats Body Wash Variety Set, 20 oz | $34.29 | far below comparable items | $67.94 | comparable item: Dove Winter Treats Body Scrub Variety Set, 10.5 oz |
| Personal Care | 20836559783 Dr Teal's Eucalyptus & Spearmint Body Lotion & ( Bundle | $33.24 | far below comparable items | $7.29 | comparable item: Dr Teal's Eucalyptus and Spearmint Body Lotion, 18 |
| Personal Care | 16543772991 DOVE BODY WASH DEEP MOISTURE 1(4) 20 OZ./591 ML | $31.96 | far below comparable items | $9.98 | comparable item: Dove Body Wash Deep Moisture - 24oz |
| Personal Care | 16594804059 DOVE BODY WASH SS 1(4) 20 OZ /591 ML | $31.96 | far below comparable items | $1.73 | comparable item: Dove Body Wash |
| Personal Care | 18091316762 eos Shea Better 24H Moisture, Vanilla Cashmere Body Lotion, Oil, & Bod | $29.62 | far below comparable items | $22.95 | comparable item: eos Shea Better 24H Moisture, Vanilla Cashmere Bod |
| Personal Care | 3624918760 Duke Cannon Lump Of Coal Activated Charcoal Soap with tactical scrubbe | $28.99 | far below comparable items | $28.99 | comparable item: Duke Cannon Buffalo Trace Bar Soap & Tactical Scru |
| Personal Care | 20040570624 eos Pink Champagne Body Wash, Body Lotion, & Shave Oil Bundle | $27.92 | far below comparable items | $22.95 | comparable item: eos Shea Better 24H Moisture, Vanilla Cashmere Bod |
| Personal Care | 20065614840 eos Fresh & Cozy Body Wash, Body Lotion, & Shave Oil Bundle | $27.92 | far below comparable items | $9.98 | comparable item: eos Fresh & Cozy Body Wash, Clean Scented Hydratin |
| Personal Care | 20898507983 ( & Dr Teal's Foaming Bath with Pure Epsom Salt, Shea Butter & Almond  | $27.00 | far below comparable items | $11.74 | comparable item: Dr Teal's Foaming Bath with Pure Epsom Salt, Shea  |
| Personal Care | 19595674767 Old Spice Super Mario Body Bundle | $26.41 | far below comparable items | $9.28 | comparable item: Old Spice Body Wash for Men, Super Mario Galaxy, S |
| Personal Care | 1527393551 Crest Pro-Health Gum Detoxify and Restore Teeth Whitening Toothpaste,  | $26.37 | far below comparable items | $10.08 | comparable item: Crest Pro-Health Gum Detoxify and Restore Whitenin |
| Personal Care | 3041903756 Secret Clinically Proven Aluminum Free Deodorant Stick for Women Laven | $26.00 | far below comparable items | $15.59 | comparable item: Secret Clinically Proven Aluminum Free Deodorant S |
| Personal Care | 16270400327 Dove Men+Care Holiday Gift Set: Extra Fresh Body & Face Wash, Deodoran | $25.27 | far below comparable items | $9.50 | comparable item: Dove Men+Care Extra Fresh Body and Face Wash, 18 f |
| Personal Care | 17729953325 Dr Teal's Hawaiian Bliss Body Wash with Pure Epsom Salt, 24 fl oz | $24.53 | far below comparable items | $5.87 | comparable item: Dr Teal's Snowy Night Body Wash with Pure Epsom Sa |
| Personal Care | 18285706978 Therabreath Fresh Breath Alcohol-Free Mouthwash Bundle, Flavor Sample  | $24.31 | far below comparable items | $7.67 | comparable item: TheraBreath Fresh Breath Mouthwash, Mild Mint Flav |
| Personal Care | 19599722841 Old Spice Super Mario Body Bundle | $24.22 | far below comparable items | $9.28 | comparable item: Old Spice Body Wash for Men, Super Mario Galaxy, S |
| Personal Care | 19630266260 Old Spice Super Mario Body Cosmic Quest Bundle | $24.19 | far below comparable items | $8.97 | comparable item: Old Spice Body Wash for Men, Super Mario Galaxy, C |
| Personal Care | 20781317570 Alvantor Niacinamide Whitening Toothpaste, Gentle Formula for Brighter | $23.99 | far below comparable items | $11.99 | comparable item: Alvantor Whitening Toothpaste with Niacinamide for |
| Personal Care | 14141318905 Dove x Crumbl Lemon Cookie Body Wash, Scrub, & Deodorant Set | $23.82 | far below comparable items | $21.91 | comparable item: Dove x Crumbl Strawberry Cookie Body Wash, Scrub,  |
| Personal Care | 18197400209 Dr Teal's Magnesium Bath Bundle, Black Cherry & Vanilla | $23.11 | far below comparable items | $5.87 | comparable item: Dr Teal's Epsom Salt Magnesium Soak, Black Cherry  |
| Personal Care | 46694120 Dove Deep Moisture Nourishing Long Lasting Women's Body Wash Twin Pack | $22.98 | far below comparable items | $13.29 | comparable item: Dove Foaming Long Lasting Hypoallergenic Women's B |
| Personal Care | 142515927 Dove Ultimate Long Lasting Antiperspirant Deodorant Stick, Peony and R | $22.93 | far below comparable items | $6.84 | comparable item: Dove Ultimate Long Lasting Women's Antiperspirant  |
| Personal Care | 248645581 Dove Ultimate Long Lasting Women's Antiperspirant Deodorant Stick, Coc | $22.93 | far below comparable items | $6.64 | comparable item: Dove Ultimate Long Lasting Female Antiperspirant D |
| Personal Care | 919962656 Old Spice Kraken Figurine Deodorant Holder + Krakengard Anti-Perspiran | $22.32 | far below comparable items | $12.60 | comparable item: Old Spice Anti-Perspirant Deodorant for Men, Night |
| Personal Care | 326007756 Dove Ultimate Long Lasting Women's Antiperspirant Deodorant Stick, Cuc | $21.99 | far below comparable items | $9.48 | comparable item: Dove Ultimate Long Lasting Women's Antiperspirant  |
| Personal Care | 17773274987 Ear and Nose Hair Trimmer for Men, Upgraded Version Professional USB R | $21.01 | far below comparable items | $21.01 | comparable item: Ear and Nose Hair Trimmer for Men, Upgraded Versio |
| Personal Care | 784945219 ($20 Value) Old Spice Holiday Gift Pack Deodorant Holder with Dragonbl | $20.71 | far below comparable items | $8.40 | comparable item: P & G Old Spice Fresh Collection Anti-Perspirant & |
| Personal Care | 10293474 Suave Professionals Frizz Control Shine Enhancing Sleek Daily Shampoo  | $19.84 | far below comparable items | $7.67 | comparable item: Suave Professionals Moisturizing Frizz Control Sle |
| Personal Care | 413299661 Olay Moisture Ribbons Plus Shea + Lavender Oil Women's Body Wash, All  | $19.58 | far below comparable items | $6.47 | comparable item: Olay Body Wash, Moisture Ribbons Plus Shea and Lav |
| Personal Care | 496732089 Olay Age Defying Body Wash for Women with Vitamin E, 22 fl oz, Twin Pa | $19.58 | far below comparable items | $8.69 | comparable item: Olay Age Defying Body Wash for Women with Vitamin  |
| Personal Care | 18197350651 Dr Teal's Magnesium Bath Bundle, Snowy Night | $18.61 | far below comparable items | $5.87 | comparable item: Dr Teal's Epsom Salt Magnesium Soak, Snowy Night,  |
| Personal Care | 952884100 Colgate Kids Toothpaste, Manual and Battery Kids Toothbrushes with Too | $16.47 | far below comparable items | $15.04 | comparable item: Colgate Kids Toothbrush Set with Toothpaste, Batma |
| Personal Care | 19927700641 Scent Theory Underwater Friends Hand Sanitizer Spray Gift Set, 3 Spray | $16.20 | far below comparable items | $5.68 | median per-unit price of comparable items |
| Personal Care | 857573383 Crest Mouthwash 3D White Fresh Whitening, Great Tasting Whitening Guar | $16.10 | far below comparable items | $6.29 | comparable item: Crest 3D White Fresh Whitening Mouthwash, Alcohol- |
| Personal Care | 20897904442 Shea Sugar Scrub, Tropical Mango & Shea Sugar Scrub, Almond and Shea B | $15.19 | far below comparable items | $7.51 | comparable item: Equate Shea Sugar Scrub, Tropical Mango, 18 oz |
| Personal Care | 20104214087 Dr Teal's Foaming Bath with Pure Epsom Salt, Soothe & Sleep with Laven | $14.84 | far below comparable items | $11.13 | median per-unit price of comparable items |
| Personal Care | 971543582 Colgate Kids Toothpaste, Manual and Battery Kids Toothbrushes with Too | $14.10 | far below comparable items | $16.99 | comparable item: Colgate Kids Toothbrush Set with Toothpaste, Unico |
| Personal Care | 309830586 Colgate Kids Toothpaste, Manual and Battery Kids Toothbrushes with Too | $14.03 | far below comparable items | $16.99 | comparable item: Colgate Kids Toothbrush Set with Toothpaste, Unico |
| Personal Care | 277577931 Crest Kid's Toothpaste featuring Disney & Pixar's The Incredibles 2 (c | $10.33 | far below comparable items | $2.54 | comparable item: Crest Kid's Toothpaste featuring Disney & Pixar's  |
| Personal Care | 1459024304 Suave Invisible Solid Antiperspirant Deodorant, Cocoa Shea Butter, Uni | $9.98 | far below comparable items | $5.85 | comparable item: Suave Invisible Solid Antiperspirant Deodorant, Po |
| Personal Care | 434494862 Suave Deodorant For 24-Hour Odor Protection Almond & Shea Butter Alumi | $9.00 | far below comparable items | $8.23 | comparable item: Dove Aluminum Free Deodorant for Women Shea Butter |
| Personal Care | 10898679 Suave Tropical Paradise Antiperspirant Deodorant, 2.6 oz | $8.75 | far below comparable items | $10.49 | comparable item: Suave Tropical Paradise Antiperspirant Deodorant,  |
| Personal Care | 29874487 2 Pack - Summer's Eve Douche, Fresh Scent 2 ea | $8.24 | far below comparable items | $12.10 | comparable item: Summer's Eve Douche, Fresh Scent, 4 Units, 4.5 oz  |
| Personal Care | 778112637 Summer’s Eve Active Daily Perfomance Feminine Spray, 2 oz | $7.99 | far below comparable items | $7.15 | comparable item: Summer's Eve Ultra Daily Active Feminine Spray, 2  |
| Personal Care | 970062075 Crest 3D White Whitening Toothpaste, Arctic Fresh, 4.2 oz | $7.48 | far below comparable items | $5.09 | comparable item: Crest 3D White, Whitening Toothpaste Arctic Fresh, |
| Personal Care | 381696151 Crest Kid's Cavity Protection Toothpaste Pump featuring Disney's Froze | $6.50 | far below comparable items | $3.82 | comparable item: Crest Kid's Cavity Protection Toothpaste Pump feat |
| Personal Care | 32595610 Softsoap Antibacterial Liquid Hand Soap, Fresh Citrus - 7.5 fl oz | $6.10 | far below comparable items | $0.80 | comparable item: Softsoap Antibacterial Liquid Hand Soap Refill, Fr |
| Personal Care | 17033868858 Suave Antiperspirant Deodorant For Women, Invisible 48hr Protection, C | $6.09 | far below comparable items | $1.98 | comparable item: Suave Antiperspirant Deodorant For Women, 48hr Pro |
| Personal Care | 37332583 Equate Dry Skin Shave Gel, 7 oz | $5.97 | far below comparable items | $1.47 | comparable item: Equate Dry Skin Shave Gel 7 Oz. |
| Personal Care | 950108411 Equate 7 Oz. Women's Coconut Shave Gel with Argan Oil | $5.97 | far below comparable items | $5.83 | comparable item: Equate Women's Shave Gel with Argan Oil, Coconut,  |
| Personal Care | 839802357 Suave Fresh Vibes Deodorant Stick Berry Bliss, 1.2 OZ | $5.95 | far below comparable items | $2.21 | comparable item: Suave Fresh Vibes Berry Bliss 48 Hour Odor Protect |
| Personal Care | 169051651 Suave Deodorant, Antiperspirant & Deodorant Stick, Powder, 1.2 oz | $5.70 | far below comparable items | $6.33 | comparable item: Suave Powder Antiperspirant Deodorant, 1.4 oz |
| Personal Care | 5819223046 Softsoap Limited Edition Peppermint Liquid Hand Soap, 7.5 fl oz | $5.07 | far below comparable items | $1.24 | comparable item: Softsoap Limited Edition Liquid Hand Soap, Cool Pe |
| Personal Care | 895520870 Suave Fresh Vibes Deodorant Stick Awesome Blossom, 1.2 OZ | $5.05 | far below comparable items | $1.59 | comparable item: Suave Deodorant Antiperspirant & Deodorant Stick,  |
| Personal Care | 10323323 Softsoap Liquid Hand Soap, Black Raspberry and Vanilla - 7.5 fl oz | $4.95 | far below comparable items | $2.15 | comparable item: Softsoap Liquid Hand Soap, Black Raspberry and Van |
| Personal Care | 17721668270 Softsoap Limited Edition Liquid Hand Soap, Cherry Blossom Scent, 7.5 f | $4.73 | far below comparable items | $5.54 | comparable item: Softsoap Limited Edition Liquid Hand Soap, Cherry  |
| Personal Care | 5094916479 Softsoap Limited Edition Candied Apple Liquid Hand Soap, 7.5 fl oz Pum | $4.68 | far below comparable items | $4.66 | comparable item: Softsoap Limited Edition Liquid Hand Soap, Golden  |
| Personal Care | 17963356257 Softsoap Limited Edition Liquid Hand Soap, Meyer Lemon Scent, 7.5 fl o | $4.63 | far below comparable items | $3.43 | comparable item: Softsoap Limited Edition Liquid Hand Soap, Meyer L |
| Personal Care | 17797374369 Softsoap Limited Edition Liquid Hand Soap, Watermelon Scent, 7.5 fl oz | $4.57 | far below comparable items | $5.04 | comparable item: Softsoap Limited Edition Liquid Hand Soap, Coconut |
| Personal Care | 2294474736 Softsoap Limited Edition Liquid Hand Soap, Cherry Blossom, 7.5 Fluid O | $4.56 | far below comparable items | $1.20 | comparable item: Softsoap Limited Edition Liquid Hand Soap Refill,  |
| Personal Care | 2830838016 Softsoap Limited Edition Liquid Hand Soap, Blueberry, 7.5 Fluid Ounce  | $4.56 | far below comparable items | $1.14 | comparable item: Softsoap Limited Edition Liquid Hand Soap Refill,  |
| Personal Care | 3541252812 Softsoap Limited Edition Liquid Hand Soap, Golden Apple, 7.5 Fluid Oun | $4.56 | far below comparable items | $4.66 | comparable item: Softsoap Limited Edition Liquid Hand Soap, Golden  |
| Personal Care | 17763804931 Softsoap Limited Edition Liquid Hand Soap, Golden Apple Scent, 7.5 fl  | $4.47 | far below comparable items | $4.66 | comparable item: Softsoap Limited Edition Liquid Hand Soap, Golden  |
| Personal Care | 15738014462 Softsoap Limited Edition Holiday Cookie Liquid Hand Soap, Kitchen or B | $4.43 | far below comparable items | $1.24 | comparable item: Softsoap Limited Edition Liquid Hand Soap, Holiday |
| Personal Care | 17738705729 Softsoap Limited Edition Liquid Hand Soap, Blueberry Scent, 7.5 fl oz  | $4.31 | far below comparable items | $4.88 | comparable item: Softsoap Limited Edition Liquid Hand Soap, Blueber |
| Personal Care | 17774704000 Softsoap Limited Edition Liquid Hand Soap, Mango Scent, 7.5 fl oz Pump | $4.27 | far below comparable items | $5.04 | comparable item: Softsoap Limited Edition Liquid Hand Soap, Coconut |
| Personal Care | 15738206431 Softsoap Limited Edition Candied Apple Liquid Hand Soap, 7.5 fl oz Pum | $4.09 | far below comparable items | $4.66 | comparable item: Softsoap Limited Edition Liquid Hand Soap, Golden  |
| Personal Care | 17791110992 Softsoap Limited Edition Liquid Hand Soap, Kiwi Scent, 7.5 fl oz Pump  | $4.07 | far below comparable items | $5.04 | comparable item: Softsoap Limited Edition Liquid Hand Soap, Coconut |
| Personal Care | 17842165594 Softsoap Limited Edition Liquid Hand Soap, Coconut Scent, 7.5 fl oz Pu | $4.07 | far below comparable items | $5.04 | comparable item: Softsoap Limited Edition Liquid Hand Soap, Coconut |
| Personal Care | 3403170119 Softsoap Limited Edition Liquid Hand Soap, Meyer Lemon, 7.5 Fluid Ounc | $3.90 | far below comparable items | $1.05 | comparable item: Softsoap Limited Edition Liquid Hand Soap Refill,  |
| Personal Care | 38774521 Softsoap Liquid Hand Soap, Coconut and Warm Ginger - 7.5 fl oz | $3.46 | far below comparable items | $1.32 | comparable item: Softsoap Liquid Hand Soap, Coconut and Warm Ginger |
| Personal Care | 15725662476 Softsoap Limited Edition Sweet Pine Liquid Hand Soap, 7.5 fl oz Pump B | $3.42 | far below comparable items | $5.60 | comparable item: Softsoap Limited Edition Liquid Hand Soap, Pumpkin |
| Personal Care | 15696450500 Softsoap Limited Edition Coco Ginger Liquid Hand Soap, 7.5 fl oz Pump  | $3.39 | far below comparable items | $1.24 | comparable item: Softsoap Limited Edition Liquid Hand Soap, Coco Gi |
| Personal Care | 101175539 Softsoap Liquid Hand Soap, Fresh Breeze - 7.5 fl oz | $3.22 | far below comparable items | $1.24 | comparable item: Softsoap Liquid Hand Soap, Kitchen and Bathroom Ha |
| Personal Care | 10323292 Softsoap Liquid Hand Soap, Crisp Cucumber and Melon - 7.5 fl oz | $3.18 | far below comparable items | $0.81 | comparable item: Softsoap Liquid Hand Soap Refill, Cucumber and Mel |
| Personal Care | 10323299 Softsoap Liquid Hand Soap, Cherry Blossom - 7.5 fl oz | $3.18 | far below comparable items | $1.28 | comparable item: Softsoap Liquid Hand Soap, Cherry Blossom - 11.25  |
| Personal Care | 10323319 Softsoap Liquid Hand Soap, Lavender & Chamomile - 7.5 fl oz | $3.18 | far below comparable items | $3.27 | comparable item: Softsoap Liquid Hand Soap, Lavender & Chamomile -  |
| Personal Care | 32584606 Softsoap Antibacterial Liquid Hand Soap, Crisp Clean - 7.5 fl oz | $3.18 | far below comparable items | $3.09 | comparable item: Softsoap Antibacterial Liquid Hand Soap, Crisp Cle |
| Personal Care | 34720572 Softsoap Liquid Hand Soap, Pomegranate and Mango - 7.5 fl oz | $3.18 | far below comparable items | $1.82 | comparable item: Softsoap Liquid Hand Soap, Pomegranate and Mango - |
| Personal Care | 175432420 Loofah Soap Exfoliating Scrub Soap Bar Beach Breeze | $0.10 | far below comparable items | $3.22 | median per-unit price of comparable items |
| Personal Care | 748296080 Arm & Hammer Advance White Extreme Whitening Baking Soda and Peroxide  | $0.05 | below range | $3.98 | comparable item: Arm & Hammer Advance White Baking Soda & Peroxide  |
| Personal Care | 22614745 Free His/her Gillette Razors Courtesy Of | $0.02 | below range | $23.54 | comparable item: His n Hers Razors Assortment Pack |
| Personal Care | 21472859 Suave Water Pebble | $0.01 | below range | $27.83 | median price of the same kind of item |
| Personal Care | 862981383 Magic Bullet Veggie Bullet Compact Display | $0.01 | below range | $15.19 | median price of its category |
| Pets | 45681411 API Tap Water Conditioner, 8 fl oz - Super-Concentrated Dechlorinator  | $149.83 | far below comparable items | $10.88 | median price of the same kind of item |
| Pets | 781160924 Pedigree LITTLE CHAMPIONS Senior Morsels in Sauce with Lamb & Rice | $149.37 | far below comparable items | $1.70 | comparable item: Pedigree LITTLE CHAMPIONS Senior Morsels in Sauce  |
| Pets | 268454219 Lentek Smartphone-Controlled Pet Treat Dispenser with Camera and Two-W | $145.99 | far below comparable items | $4.52 | median per-unit price of comparable items |
| Pets | 16403703400 KFFKFF Plastic Whelping Box for Dogs, 48 x 48 x 18.1 inch, Durable PVC | $142.99 | far below comparable items | $9.90 | median price of the same kind of item |
| Pets | 328160785 DODO DOG BOWLS ASST | $140.88 | far below comparable items | $12.98 | median price of the same kind of item |
| Pets | 353236307 50-Pack 9.5 inch Dog Puppy Fun Thrower Chucker Launcher Play Training  | $139.88 | far below comparable items | $10.97 | median price of the same kind of item |
| Pets | 308692637 DOG TOY DOUBLE KNOTTED ROPE/ RUBBER CHEWS 3 STYLES 3 COLORS, Case Pack | $139.64 | far below comparable items | $4.87 | comparable item: Rubber and Rope Dog Toy, Assorted Colors |
| Pets | 528331900 Irene Inevent 80" Solid Sisal Rope Cat Tree Stable Cat Climber Cute Ca | $138.99 | far below comparable items | $59.59 | comparable item: Irene Inevent 36" Solid Cute Sisal Rope Plush Cat  |
| Pets | 679432869 50-Pack Dog Puppy Fun Thrower Chucker Launcher Play Training 9.5 inch  | $138.99 | far below comparable items | $10.97 | median price of the same kind of item |
| Pets | 940101746 50-Pack Dog Puppy Fun Thrower Chucker Launcher Play Training Diameter  | $138.99 | far below comparable items | $10.97 | median price of the same kind of item |
| Pets | 15009009278 Pedigree Drizzlers S | $134.00 | far below comparable items | $7.93 | median price of the same kind of item |
| Pets | 179510127 HuggleHounds Dog Toy - HuggleFleece Mat XX Large (37 x 54") | $132.81 | far below comparable items | $46.43 | comparable item: HuggleHounds Dog Toy - HuggleFleece Mat Large (26  |
| Pets | 54159162 DOG TOY VINYL W/SQUEAKER 2 ASST NEWSPAPER & DUMBELL ON CHAIN, Case Pac | $132.44 | far below comparable items | $86.24 | comparable item: DOG TOY VINYL W/SQUEAKER 2 STYLE ASSORTMENT ON CHA |
| Pets | 953273696 Dogness SMRCAMTRTBLU Pet Treat Dispenser with Camera - Blue | $129.97 | far below comparable items | $11.17 | median price of the same kind of item |
| Pets | 834867591 Dog Treat Dispenser with Camera Wifi Full HD Pet Monitor 2-Way Audio N | $129.95 | far below comparable items | $6.12 | median per-unit price of comparable items |
| Pets | 337472191 iFetch Frenzy Interactive Dog Toy, Self Fetch Mini Tennis Ball Machine | $126.57 | far below comparable items | $10.99 | median price of the same kind of item |
| Pets | 125453151 PetSafe Automatic Dog Toy Ball Launcher, Interactive for Dogs, Indoor  | $125.99 | far below comparable items | $10.99 | median price of the same kind of item |
| Pets | 30369748 PetKing Small White Rawhide Bones (Case of 72) | $125.13 | far below comparable items | $10.14 | median price of the same kind of item |
| Pets | 5890618647 Pedigree Canine Cook | $125.00 | far below comparable items | $7.93 | median price of the same kind of item |
| Pets | 13286008246 Beggin Nutcracker Po | $125.00 | far below comparable items | $9.82 | median price of the same kind of item |
| Pets | 44044099 DOG TOY VINYL NEWSPAPER/ROPE 0, Case Pack of 80 | $123.42 | far below comparable items | $65.40 | comparable item: DOG TOY CHRISTMAS VINYL WITH SQUEAKER, Case Pack o |
| Pets | 14421858728 KFFKFF Feline Activity Wheel, Spacious Indoor Cat Exercise Device, 43. | $115.69 | far below comparable items | $8.18 | median price of the same kind of item |
| Pets | 821248086 Chinese Rosewood 5 Leg Fishbowl Display Stand - Honey - Size 9.5 in. B | $114.23 | far below comparable items | $108.55 | comparable item: Chinese Rosewood 5 Leg Fishbowl Display Stand - Si |
| Pets | 5206400105 SHEBA PP GRAVY 96CT | $113.28 | far below comparable items | $2.15 | median price of the same kind of item |
| Pets | 47377210 Milk-Bone Original Dog Biscuits - for Medium-sized Dogs, 17-Ounce | $110.80 | far below comparable items | $2.12 | comparable item: Milk-Bone Original Dog Biscuits - for Medium-sized |
| Pets | 662792525 Chinese Rosewood 5 Leg Fishbowl Display Stand - Honey - Size 8.5 in. B | $109.00 | far below comparable items | $108.55 | comparable item: Chinese Rosewood 5 Leg Fishbowl Display Stand - Si |
| Pets | 1525759374 Icelandic+ Cod Skin Long Chew Sticks 10" - 12 Pack Bag - Dog Treats, H | $104.99 | far below comparable items | $17.99 | comparable item: Icelandic+ Long Chew Sticks: Cod Skin - 2Piece 10" |
| Pets | 974454052 Temptations Multiple Flavors Cat Treats for Adult Cats Holiday Pack, 6 | $101.76 | far below comparable items | $12.98 | comparable item: Temptations Advent Calendar Holiday Treats For Adu |
| Pets | 344144128 RelaxoPet PRO Vibration Relaxation Cat Toys Device with Noise Motion S | $99.95 | far below comparable items | $8.18 | median price of the same kind of item |
| Pets | 451791075 Pooper Scooper for Large & Medium, Small Dogs, Foldable Long Handle, S | $99.00 | far below comparable items | $18.63 | comparable item: Pooper Scooper for Large & Medium, Small Dogs, Fol |
| Pets | 956207440 Pooper Scooper for Large & Medium, Small Dogs, Foldable Long Handle, S | $99.00 | far below comparable items | $19.27 | comparable item: Pooper Scooper for Large & Medium, Small Dogs, Fol |
| Pets | 570069243 Bee Hive Box Self-Flowing Honey Bee Box Automatic Flow Honey Bee Hive  | $93.61 | far below comparable items | $16.99 | median price of its category |
| Pets | 600737507 CAT TOY ASST ON MERCH STRIP 6 STYLES PER STRIP 4 STRIPS PER, Case Pack | $91.97 | far below comparable items | $68.21 | comparable item: CAT TOY MERCH STRIP G ASSORTMENT 6 STYLES PER STRI |
| Pets | 251104255 CAT TOY ASST ON MERCH STRIP 6 STYLES PER STRIP 4 STRIPS PER, Case Pack | $86.99 | far below comparable items | $68.21 | comparable item: CAT TOY MERCH STRIP G ASSORTMENT 6 STYLES PER STRI |
| Pets | 714170734 TRIXIE Celeste Plush 4-Level 69" Cat Tree Sisal Scratching Posts Condo | $82.66 | far below comparable items | $64.20 | comparable item: TRIXIE Seli Plush 4-Level 59" Cat Tree with Sisal  |
| Pets | 5255111792 TRIXIE Roma Senior Plush & Sisal 7-Level 70" Cat Tree w-Scratching Pos | $82.43 | far below comparable items | $8.18 | median price of the same kind of item |
| Pets | 283442774 Wellness CORE Dry Dog Food, Grain Free, High Protein, Natural, Origina | $77.98 | far below comparable items | $15.99 | comparable item: Wellness CORE Dry Dog Food, Grain Free, High Prote |
| Pets | 150618711 Royal Canin Feline Health Nutrition Aging 12+ Loaf in Sauce All Breeds | $71.76 | far below comparable items | $34.34 | comparable item: (Case of 24) Royal Canin Feline Health Nutrition K |
| Pets | 49491604 Canidae Pure Treats Grain-Free Rabbit & Kale Chewy Dog Treats, 6 oz | $67.70 | far below comparable items | $8.05 | comparable item: Canidae Pure Treats Grain-Free Trout & Pomegranate |
| Pets | 43731396 Wellness CORE Puppy Dry Dog Food, Small Breed, Grain Free, High Protei | $63.99 | far below comparable items | $20.98 | comparable item: Wellness CORE Puppy Dry Dog Food, Small Breed, Gra |
| Pets | 7200509663 INABA Churu Cat Treats, Lickable, Squeezable Creamy Purée with Vitamin | $58.48 | far below comparable items | $2.48 | comparable item: INABA Churu Cat Treats, Creamy Lickable Purée Cat  |
| Pets | 7224763812 INABA Churu Cat Treats, Lickable, Squeezable Creamy Purée with Vitamin | $58.48 | far below comparable items | $2.48 | comparable item: INABA Churu Cat Treats, Creamy Lickable Purée Cat  |
| Pets | 867590729 Premium Cat Tree Tower and Temptations Classic Treats | $57.50 | far below comparable items | $49.95 | comparable item: Premium Cat Tree Tower Condo Scratch Furniture, 58 |
| Pets | 454592541 Friskies Party Mix 2 | $56.88 | far below comparable items | $1.50 | comparable item: Friskies Party Mix Cat Treat |
| Pets | 480663809 Premium Cat Tree Tower and Friskies Party Mix Treats | $55.61 | far below comparable items | $12.44 | comparable item: Purina Friskies Cat Treats, Party Mix Beachside Cr |
| Pets | 966705781 Clear Conscience Pet ARFredo SuperGravy Natural Dog Food Gravy Topper, | $54.95 | far below comparable items | $4.11 | median per-unit price of comparable items |
| Pets | 7198115714 INABA Churu Lickable Creamy Puree Cat Treats, Tuna Variety, 0.5 oz, 10 | $54.48 | far below comparable items | $2.48 | comparable item: Inaba Churu Creamy, Lickable Wet Cat Treats, 0.5 o |
| Pets | 7224763822 INABA Churu Lickable Cat Treats, Grain‑Free Creamy Purée, Chicken Vari | $54.48 | far below comparable items | $0.99 | comparable item: INABA Churu Grain-Free Lickable Purée Cat Treats,  |
| Pets | 135606558 Blue Buffalo Freedom Indoor Chicken Pate Wet Cat Food for Adult Cats,  | $49.99 | far below comparable items | $2.75 | comparable item: Blue Buffalo Freedom Indoor Chicken Pate Wet Cat F |
| Pets | 729855666 Clear Conscience Pet BARKinara SuperGravy Natural Dog Food Gravy Toppe | $49.95 | far below comparable items | $3.14 | median per-unit price of comparable items |
| Pets | 785388398 Clear Conscience Pet PAW Jus SuperGravy Natural Dog Food Gravy Topper, | $49.95 | far below comparable items | $3.60 | median per-unit price of comparable items |
| Pets | 35373043 Blue Buffalo Freedom Chicken Pate Wet Dog Food for Adult Dogs, Grain-F | $42.99 | far below comparable items | $3.25 | comparable item: Blue Buffalo Freedom Grain Free Natural Adult Wet  |
| Pets | 34205003 Purina Pro Plan High Protein Cat Food Wet Gravy, Chicken and Rice Entr | $42.72 | far below comparable items | $1.66 | comparable item: Purina Pro Plan High Protein Gravy Wet Cat Food, F |
| Pets | 20622522065 Purina Pro Plan Complete Essentials, Chicken, Wet Cat Food, 3 oz Cans | $42.72 | far below comparable items | $1.78 | comparable item: Purina Pro Plan Complete Essentials, Chicken & Tur |
| Pets | 20640169093 Purina Pro Plan Complete Essentials, Chicken, Wet Cat Food, 3 oz Cans | $42.72 | far below comparable items | $1.78 | comparable item: Purina Pro Plan Complete Essentials, Chicken & Tur |
| Pets | 20667853583 Purina Pro Plan Complete Essentials, Chicken, Wet Cat Food, 3 oz Cans | $42.72 | far below comparable items | $1.78 | comparable item: Purina Pro Plan Complete Essentials, Chicken & Tur |
| Pets | 35328814 Blue Buffalo Basics Grain Free Adult Wet Dog Food, Skin & Stomach Care | $41.76 | far below comparable items | $3.48 | comparable item: Blue Buffalo Basics Grain Free Adult Wet Dog Food, |
| Pets | 166288725 Nature's Logic Grain-Free Turkey Feast Wet Cat Food, 5.5 oz | $41.26 | far below comparable items | $4.17 | comparable item: Nature's Logic Grain-Free Sardine Feast Wet Cat Fo |
| Pets | 765462945 "I and love and you" - Chicky-Da-Lish Stew Wet Cat Food - Single 3 oz  | $40.99 | far below comparable items | $1.29 | comparable item: "I and love and you." Chicky Da Lish Stew Wet Cat  |
| Pets | 940506313 Blue Buffalo Wilderness High Protein Trout and Chicken Wet Dog Food fo | $39.49 | far below comparable items | $2.28 | comparable item: Blue Buffalo Wilderness High Protein Grain Free, N |
| Pets | 101986251 Blue Buffalo Freedom Lamb Pate Wet Dog Food for Adult Dogs, Grain-Free | $39.00 | far below comparable items | $2.79 | comparable item: Blue Buffalo Freedom Grain Free Natural Adult Wet  |
| Pets | 380100061 Clear Conscience Pet SuperGravy Natural Dog Food Gravy Topper Bundle,  | $38.54 | far below comparable items | $2.15 | median price of the same kind of item |
| Pets | 663467265 Vibrant Life Hog Grower & Finisher Pellet Feed, 40 lbs | $37.70 | far below comparable items | $19.97 | comparable item: Vibrant Life Hog Grower & Finisher Pellet Feed, 40 |
| Pets | 762269673 Tiki Cat Hookena Luau Grain-Free Ahi Tuna & Chicken Wet Cat Food, 6 oz | $37.60 | far below comparable items | $4.46 | comparable item: Tiki Cat Luau Ahi Tuna & Chicken Grain-Free Wet Ca |
| Pets | 44151482 Fancy Feast Creamy Broths Mackerel & Vegetables in a Decadent Creamy B | $37.44 | far below comparable items | $5.87 | comparable item: Purina Fancy Feast Broths, Wet Cat Food, Tuna & Ve |
| Pets | 12371310517 Purina Friskies Turchicken Gravy, Soft Variety Pack, Wet Cat Food, 5.5 | $35.16 | far below comparable items | $0.82 | comparable item: Purina Friskies Turchicken Wet Cat Food Variety Pa |
| Pets | 20665252149 Purina Friskies Turchicken Gravy, Soft Variety Pack, Wet Cat Food, 5.5 | $35.16 | far below comparable items | $0.73 | comparable item: Purina Friskies Shreds Wet Cat Food Variety Pack,  |
| Pets | 17509914016 Nature’s Miracle Dog Urine Remover Enzymatic Formula, for Carpet, Hard | $34.85 | far below comparable items | $11.03 | comparable item: Nature’s Miracle Dog Urine Remover Enzymatic Formu |
| Pets | 331751837 Purina Fancy Feast Medleys Seafood Recipe Variety Collection Wet Cat F | $34.49 | far below comparable items | $1.10 | comparable item: Purina Fancy Feast Medleys Seafood Collection Wet  |
| Pets | 48820502 Tiki Cat Hanalei Luau Grain-Free Wild Salmon Wet Cat Food, 2.8 oz | $31.98 | far below comparable items | $1.67 | comparable item: Tiki Cat Hanalei Luau Wild Salmon in Consomme Wet  |
| Pets | 303184218 Blue Buffalo Wilderness Wild Delights High Protein Chicken and Trout F | $31.53 | far below comparable items | $1.18 | comparable item: Blue Buffalo Wilderness Wild Delights Chicken & Tr |
| Pets | 10318951 Cesar Classic Loaf in Sauce Top Sirloin Flavor Adult Wet Dog Food, 3.5 | $30.72 | far below comparable items | $1.14 | comparable item: Cesar Classic Loaf in Sauce Filet Mignon Flavor Ad |
| Pets | 923584230 Purina Fancy Feast Broths, Wet Cat Food, Variety Pack, 1.4 oz Pouches | $30.60 | far below comparable items | $1.24 | comparable item: Purina Fancy Feast Classic Broths Variety Pack Wet |
| Pets | 55284013 Rachael Ray Nutrish Soup Bones Minis Dog Chews with Real Chicken & Veg | $30.32 | far below comparable items | $4.35 | comparable item: Rachael Ray Nutrish Soup Bones Minis Dog Chews Wit |
| Pets | 100695757 Party Animal Cocolicious Organic Grain-Free Beef & Turkey Wet Dog Food | $30.09 | far below comparable items | $3.03 | comparable item: Party Animal Cocolicious Organic Grain-Free Turkey |
| Pets | 934130716 "I and love and you." Wet Cat Food, Savory Salmon Pate - 3 oz. | $28.55 | far below comparable items | $1.71 | comparable item: "I and love and you." Savory Salmon Pate Wet Cat F |
| Pets | 43471270 Purina Fancy Feast Medleys Salmon Primavera Wet Cat Food, 3 oz Can | $28.08 | far below comparable items | $1.06 | comparable item: Purina Fancy Feast Medleys Cat Food, Wet Cat Food, |
| Pets | 818831533 Purina Fancy Feast Medleys Turkey Primavera Wet Cat Food, 3 oz Can | $28.08 | far below comparable items | $0.86 | comparable item: Purina Fancy Feast Medleys Turkey Primavera Wet Ca |
| Pets | 476475902 Tiki Cat Napili Luau Grain-Free Wild Salmon & Chicken Wet Cat Food, 2. | $27.36 | far below comparable items | $1.65 | comparable item: Tiki Cat Napili Luau Grain-Free Wild Salmon & Chic |
| Pets | 2271175477 Fancy Feast Petites in Gravy Wet Cat Food Chicken Turkey Beef Salmon & | $26.59 | far below comparable items | $10.18 | comparable item: Special Kitty Wet Cat Food Variety Pack, Beef, Oce |
| Pets | 530208557 Tiki Cat Puka Puka Luau Grain-Free Succulent Chicken Wet Cat Food, 6 o | $25.76 | far below comparable items | $4.69 | comparable item: Tiki Cat Puka Puka Luau Grain-Free Succulent Chick |
| Pets | 826526942 Purina Fancy Feast Medleys Wet Cat Food, Chicken Florentine & Cheese,  | $25.44 | far below comparable items | $1.17 | comparable item: Purina Fancy Feast Medleys Wet Cat Food, Chicken F |
| Pets | 43713696 Purina Beneful IncrediBites Small Wet Dog Food Real Beef, Rice & Veget | $25.16 | far below comparable items | $2.67 | comparable item: Purina Beneful Small Breed Wet Dog Food in Gravy,  |
| Pets | 779333966 Tiki Cat Gourmet Carnivore Grain-Free Chicken & Liver Wet Cat Food, 2. | $24.96 | far below comparable items | $16.68 | comparable item: Tiki Cat Gourmet Carnivore Grain-Free Chicken with |
| Pets | 857795514 Fancy Feast Natural, Grain Free Wet Cat Food Complement, Purely Filets | $24.80 | far below comparable items | $4.32 | comparable item: Fancy Feast Natural, Grain Free Wet Cat Food Compl |
| Pets | 49447404 Tiki Cat Hookena Luau Grain-Free Ahi Tuna & Chicken Wet Cat Food, 2.8  | $23.88 | far below comparable items | $2.08 | comparable item: Tiki Cat Luau Ahi Tuna & Chicken Grain-Free Wet Ca |
| Pets | 40258761 Little Giant Glass Mason Jar Baby Chick Waterer, 1 Quart | $23.79 | far below comparable items | $4.08 | comparable item: Little Giant 740 Poultry Waterer Base, Hot Pink, 1 |
| Pets | 610046584 CRAVE Grain Free Adult Canned Wet Dog Food Chicken and Beef Pate, 12.5 | $23.30 | far below comparable items | $2.85 | median per-unit price of comparable items |
| Pets | 43407062 Purina Fancy Feast Chicken Feast in Gravy Sliced Wet Cat Food, 3 oz Ca | $23.04 | far below comparable items | $0.86 | comparable item: Purina Fancy Feast Sliced Chicken Feast in Gravy W |
| Pets | 43410642 Purina Fancy Feast Grilled Liver and Chicken Feast Gourmet Wet Cat Foo | $23.04 | far below comparable items | $0.86 | comparable item: Purina Fancy Feast Grilled Liver & Chicken Feast i |
| Pets | 816938263 Fancy Feast Grilled Chicken Feast Wet Cat Food in Gravy, 3 oz | $23.04 | far below comparable items | $0.96 | comparable item: Purina Fancy Feast Grilled Chicken Feast in Gravy  |
| Pets | 938000985 Purina Fancy Feast Salmon & Shrimp Classic Pate Wet Cat Food, 3 oz Can | $23.04 | far below comparable items | $0.86 | comparable item: Fancy Feast Classic Pate Salmon & Shrimp Feast Wet |
| Pets | 975467633 Iams Perfect Portions Optimal Metabolism Adult Grain Free Wet Cat Food | $23.04 | far below comparable items | $1.38 | comparable item: IAMS PERFECT PORTIONS Grain Free Adult Wet Cat Foo |
| Pets | 20663163723 Purina Fancy Feast Grilled Salmon Feast in Gravy Wet Cat Food, 3 oz | $23.04 | far below comparable items | $0.86 | comparable item: Purina Fancy Feast Grilled Beef Feast in Gravy Wet |
| Pets | 258707229 Tiki Cat Gourmet Carnivore Grain-Free Beef Liver & Chicken Wet Cat Foo | $22.93 | far below comparable items | $22.93 | comparable item: Tiki Cat Gourmet Carnivore Grain-Free Chicken with |
| Pets | 518321875 Tiki Cat Gourmet Carnivore Grain-Free Beef & Liver Wet Cat Food, 6 oz | $22.93 | far below comparable items | $22.93 | comparable item: Tiki Cat Gourmet Carnivore Grain-Free Chicken with |
| Pets | 885766600 Tiki Cat Gourmet Carnivore Grain-Free Bonito Tuna Wet Cat Food, 6 oz | $22.93 | far below comparable items | $22.93 | comparable item: Tiki Cat Gourmet Carnivore Grain-Free Chicken with |
| Pets | 877719477 Purina Fancy Feast Classic Pate Chicken Feast Gourmet Wet Cat Food, 3  | $22.86 | far below comparable items | $0.86 | comparable item: Purina Fancy Feast Classic Pate Chicken Feast Wet  |
| Pets | 21220708241 Fancy Feast Glazed Seafood 24ct VP | $22.86 | far below comparable items | $1.53 | median price of the same kind of item |
| Pets | 21248257485 Fancy Feast Glazed Savory 24ct VP | $22.86 | far below comparable items | $1.53 | median price of the same kind of item |
| Pets | 798071436 Tiki Cat Hanalei Luau Grain-Free Wild Salmon Wet Cat Food, 6 oz | $22.65 | far below comparable items | $3.54 | comparable item: Tiki Cat Napili Luau Grain-Free Wild Salmon & Chic |
| Pets | 819229869 Tiki Cat Gourmet Carnivore Grain-Free Tilapia Wet Cat Food, 6 oz | $22.65 | far below comparable items | $22.93 | comparable item: Tiki Cat Gourmet Carnivore Grain-Free Chicken with |
| Pets | 906740934 Tiki Cat Gourmet Carnivore Grain-Free Seabass Wet Cat Food, 6 oz | $22.65 | far below comparable items | $22.93 | comparable item: Tiki Cat Gourmet Carnivore Grain-Free Chicken with |
| Pets | 43726759 Purina Beneful Small Breed Wet Dog Food in Gravy, IncrediBites with Re | $22.25 | far below comparable items | $0.97 | comparable item: Purina Beneful Small Breed Wet Dog Food in Gravy,  |
| Pets | 672122778 Purina Friskies Farm Favorites Pate, Chicken and Salmon, Wet Cat Food, | $22.19 | far below comparable items | $0.92 | comparable item: Purina Friskies Farm Favorites Pate, Chicken Carro |
| Pets | 978715608 Fancy Feast Natural, Grain Free Wet Cat Food Complement, Purely Filets | $21.47 | far below comparable items | $4.46 | comparable item: Fancy Feast Natural, Grain Free Wet Cat Food Compl |
| Pets | 21296129 Cesar Loaf & Topper In Sauce Rosemary Chicken And Vegetables, (24) 3.5 | $21.12 | far below comparable items | $0.88 | comparable item: CESAR Soft Wet Dog Food Classic Loaf in Sauce Oven |
| Pets | 277536379 Fancy Feast Natural, Grain Free Wet Cat Food Complement, Purely Filets | $20.90 | far below comparable items | $4.65 | comparable item: Fancy Feast Natural, Grain Free Wet Cat Food Compl |
| Pets | 342337512 "I and love and you." Tuna Fintastic Stew Wet Cat Food - 3 oz. | $20.88 | far below comparable items | $1.25 | median per-unit price of comparable items |
| Pets | 677591862 "I and love and you." Salmon Chanted Evening Stew Wet Cat Food - 3 oz. | $20.88 | far below comparable items | $1.25 | median per-unit price of comparable items |
| Pets | 644161563 Fancy Feast Natural, Grain Free Wet Cat Food Complement, Purely Filets | $20.37 | far below comparable items | $3.99 | comparable item: Fancy Feast Natural, Grain Free Wet Cat Food Compl |
| Pets | 48820496 Tiki Dog Lomi Lomi Luau Wild Salmon & Chicken Wet Dog Food, 2.8 oz | $19.99 | far below comparable items | $2.08 | comparable item: Tiki Cat Luau Wild Salmon & Chicken Wet Cat Food,  |
| Pets | 43730098 Purina Fancy Feast Gravy Lovers Wet Cat Food, Beef in Gravy, 3 oz Can | $19.92 | far below comparable items | $0.86 | comparable item: Purina Fancy Feast Gravy Lovers Beef Feast in Grav |
| Pets | 48820504 Tiki Cat Hawaiian Grill Grain-Free Ahi Tuna Wet Cat Food, 2.8 oz | $19.32 | far below comparable items | $1.79 | comparable item: Tiki Hawaiian Grill Ahi Tuna Wet Cat Food, 2.8 oz. |
| Pets | 745081651 SHEBA Wet Cat Food Pate With Sustainable Tuna (24) 2.6 oz. PERFECT POR | $19.20 | far below comparable items | $1.18 | comparable item: Sheba Perfect Portions Wet Cat Food Pate With Sust |
| Pets | 631270678 "I and love and you." Wet Cat Food, Beef, Right Meow! Pate - 3 oz | $19.15 | far below comparable items | $30.96 | comparable item: "I and love and you." Wet Cat Food, Beef, Right Me |
| Pets | 758479726 Tiki Cat Koolina Luau Grain-Free Succulent Chicken Wet Cat Food, 2.8 o | $18.96 | far below comparable items | $1.57 | comparable item: Tiki Cat Luau Grain-Free Wet Cat Food, Succulent C |
| Pets | 910752986 Purina Fancy Feast Broths, Wet Cat Food, Tuna & Vegetables, 1.4 oz Pou | $18.88 | far below comparable items | $2.87 | comparable item: Purina Fancy Feast Broths Classic with Tuna & Vege |
| Pets | 715099664 Tiki Cat Gourmet Carnivore Grain-Free Chicken & Liver Wet Cat Food, 6  | $18.80 | far below comparable items | $22.93 | comparable item: Tiki Cat Gourmet Carnivore Grain-Free Chicken with |
| Pets | 906242611 Tiki Cat Lanai Luau Grain-Free Tuna in Crab Surimi Wet Cat Food, 6 oz | $18.16 | far below comparable items | $10.20 | comparable item: Tiki Cat Lanai Luau Grain-Free Tuna in Crab Surimi |
| Pets | 501322556 Wellness CORE Simply Shreds Natural Grain Free Wet Cat Food Mixer Or T | $17.42 | far below comparable items | $1.32 | comparable item: Wellness CORE Simply Shreds Natural Grain Free Wet |
| Pets | 791515547 Wellness CORE Simply Shreds Natural Grain Free Wet Cat Food Mixer Or T | $17.42 | far below comparable items | $1.32 | comparable item: Wellness CORE Simply Shreds Natural Grain Free Wet |
| Pets | 854967884 Tiki Dog Pipeline Luau Ahi Tuna Wet Dog Food, 2.8 oz | $17.21 | far below comparable items | $0.75 | comparable item: Tiki Dog Pipeline Luau Ahi Tuna Wet Dog Food, 14.1 |
| Pets | 163563972 Halo Grain Free Natural Wet Cat Food, Sensitive Stomach Rabbit & Garde | $17.14 | far below comparable items | $4.97 | comparable item: Halo Grain Free Natural Wet Cat Food, Sensitive St |
| Pets | 34206084 9Lives Hearty Cuts Real Turkey Wet Cat Food , 5.5 oz. Can | $16.98 | far below comparable items | $1.68 | median per-unit price of comparable items |
| Pets | 196068207 Tiki Cat Gourmet Carnivore Grain-Free Beef & Liver Wet Cat Food, 2.8 o | $16.68 | far below comparable items | $16.68 | comparable item: Tiki Cat Gourmet Carnivore Grain-Free Chicken with |
| Pets | 200848054 Tiki Cat Gourmet Carnivore Grain-Free Beef Liver & Chicken Wet Cat Foo | $16.68 | far below comparable items | $16.68 | comparable item: Tiki Cat Gourmet Carnivore Grain-Free Chicken with |
| Pets | 431747432 Purina Fancy Feast Broths, Wet Cat Food, Chicken Collection, 1.4 oz Po | $16.64 | far below comparable items | $5.64 | comparable item: Purina Fancy Feast Broths, Wet Cat Food, Chicken C |
| Pets | 146344639 Friskies Farm Favorites Pate Wet Cat Food, Salmon Spinach, 5.5 oz Can | $16.53 | far below comparable items | $0.87 | comparable item: Purina Friskies Ocean Favorites Pate, Salmon, Wet  |
| Pets | 334685520 Tiki Cat Gourmet Carnivore Grain-Free Seabass Wet Cat Food, 2.8 oz | $16.48 | far below comparable items | $16.68 | comparable item: Tiki Cat Gourmet Carnivore Grain-Free Chicken with |
| Pets | 356257275 Tiki Cat Gourmet Carnivore Grain-Free Beef Liver & Lamb Wet Cat Food,  | $16.48 | far below comparable items | $16.68 | comparable item: Tiki Cat Gourmet Carnivore Grain-Free Chicken with |
| Pets | 485402103 Tiki Cat Makaha Luau Grain-Free Mackerel & Sardine Wet Cat Food, 6 oz | $15.41 | far below comparable items | $5.04 | comparable item: Tiki Cat Makaha Luau Grain-Free Mackerel & Sardine |
| Pets | 757598471 Tiki Cat Waimea Luau Tuna Wet Cat Food, 6 oz | $15.41 | far below comparable items | $2.51 | comparable item: Tiki Cat Hookena Luau Tuna & Chicken Wet Cat Food, |
| Pets | 863669824 Tiki Cat Hawaiian Grill Grain-Free Ahi Tuna Wet Cat Food, 6 oz | $15.41 | far below comparable items | $2.54 | comparable item: Tiki Cat Hawaiian Grill Ahi Tuna Wet Cat Food, 6 o |
| Pets | 909491548 Tiki Cat Tahitian Grill Grain-Free Sardine Cutlets Wet Cat Food, 6 oz | $15.41 | far below comparable items | $3.28 | comparable item: Tiki Cat Tahitian Grill Sardine Wet Cat Food, 2.8  |
| Pets | 988861476 Tiki Cat Waikiki Luau Tuna Wet Cat Food, 6 oz | $15.23 | far below comparable items | $2.51 | comparable item: Tiki Cat Hookena Luau Tuna & Chicken Wet Cat Food, |
| Pets | 23161887 9Lives Meaty Pate Turkey & Giblet All Stages Wet Cat Food, 5.5 Oz | $15.05 | far below comparable items | $0.88 | comparable item: 9Lives Meaty Pate Super Supper Wet Cat Food, 5.5 o |
| Pets | 15716619 Fancy Feast Gravy Wet Cat Food, Marinated Morsels Chicken Feast in Gra | $14.97 | far below comparable items | $0.86 | comparable item: Fancy Feast Marinated Morsels Chicken Feast in Gra |
| Pets | 847918850 Jinx All Natural Chicken & Sweet Potato Jerky Treats for Dogs, 5 oz Ba | $14.97 | far below comparable items | $4.98 | comparable item: Jinx All Natural Slow-Smoked Chicken & Sweet Potat |
| Pets | 34206467 9Lives Meaty Paté With Real Liver & Bacon Wet Cat Food, 5.5 Oz Cans | $14.40 | far below comparable items | $1.68 | median per-unit price of comparable items |
| Pets | 424027767 Pedigree Choice Cuts in Gravy Beef, Noodles and Vegetables Flavor in S | $14.28 | far below comparable items | $0.80 | median per-unit price of comparable items |
| Pets | 134834101 Purina Fancy Feast Gourmet Naturals Wet Cat Food Chicken, Grain-Free,  | $14.04 | far below comparable items | $1.17 | comparable item: Purina Fancy Feast Gourmet Naturals Wet Cat Food C |
| Pets | 827750313 Purina Fancy Feast Gourmet Naturals Pate Wet Cat Food, Alaskan Salmon, | $14.04 | far below comparable items | $1.11 | comparable item: Purina Fancy Feast Gourmet Naturals Pate Wet Cat F |
| Pets | 752782493 SHEBA Wet Cat Food Cuts in Gravy, Tender Turkey Entree, (12) 2.6 oz. P | $13.95 | far below comparable items | $1.24 | comparable item: Sheba Perfect Portions Tender Turkey Entree Cuts I |
| Pets | 990598984 Purina Fancy Feast Petites with Roasted Turkey Entrée with Sweet Potat | $13.44 | far below comparable items | $0.50 | comparable item: Purina Fancy Feast Petites Roasted Turkey Entree w |
| Pets | 690415895 Purina Friskies Farm Favorites Pate, Chicken Carrot, Wet Cat Food, 5.5 | $13.38 | far below comparable items | $0.92 | comparable item: Purina Friskies Farm Favorites Pate, Chicken Carro |
| Pets | 22234385 Purina Friskies Wet Cat Food Tasty Treasures Pate With Liver and Beef | $12.96 | far below comparable items | $0.73 | comparable item: Purina Friskies Tasty Treasures Pate, Beef Liver,  |
| Pets | 855471279 9Lives Meaty Pate Poultry Supper Wet Cat Food, 5.5 oz. Can | $12.19 | far below comparable items | $0.88 | comparable item: 9Lives Meaty Pate Super Supper Wet Cat Food, 5.5 o |
| Pets | 43727760 Weruva BFF Grain-Free Tuna & Chicken Chuckles Recipe Wet Cat Food, 3 O | $12.00 | far below comparable items | $1.09 | comparable item: Weruva BFF Tuna & Chicken Chuckles Grain-Free Wet  |
| Pets | 337495071 Halo Grain Free Natural Wet Cat Food, Chicken & Beef Recipe, 3 Oz. Can | $11.74 | far below comparable items | $0.71 | comparable item: Halo Grain Free Natural Wet Cat Food, Chicken & Be |
| Pets | 277203083 Tiki Cat Waikiki Luau Tuna Wet Cat Food, 2.8 oz | $11.56 | far below comparable items | $2.08 | comparable item: Tiki Cat Luau Wet Cat Food, Ahi Tuna & Mackerel, 2 |
| Pets | 828072389 Tiki Cat Tahitian Grill Grain-Free Sardine Cutlets Wet Cat Food, 2.8 o | $11.56 | far below comparable items | $1.53 | comparable item: Tiki Cat Tahitian Grill Sardine Wet Cat Food, 2.8  |
| Pets | 43710162 Purina Fancy Feast Gravy Lovers Wet Cat Food, Whitefish & Tuna in Grav | $11.22 | far below comparable items | $0.86 | comparable item: Purina Fancy Feast Gravy Lovers Wet Cat Food, Whit |
| Pets | 142890777 Pedigree High Protein Beef & Bison Flavor Adult Soft Wet Dog Food, 13. | $10.60 | far below comparable items | $0.88 | comparable item: Pedigree High Protein Beef & Lamb flavor In Gravy  |
| Pets | 120766251 Rachael Ray Nutrish Natural Wet Cat Food, Grain Free Beef & Chicken Ca | $10.54 | far below comparable items | $0.92 | comparable item: Rachael Ray Nutrish Natural Wet Cat Food, Grain Fr |
| Pets | 204967520 9Lives Meaty Pate Mixed Grill Wet Cat Food, 5.5 oz. Can | $10.08 | far below comparable items | $1.63 | median per-unit price of comparable items |
| Pets | 391448217 PEDIGREE Turkey & Bacon Flavor Chopped Ground Dinner Wet Dog Food for  | $10.08 | far below comparable items | $1.82 | comparable item: Pedigree Turkey & Bacon Chopped Ground Dinner Adul |
| Pets | 18909201248 INABA Churu Meal Chowder Adult Wet Cat Food, 2.29 oz cup, Tuna Variety | $9.98 | far below comparable items | $0.83 | comparable item: INABA Churu Meal Chowder Adult Wet Cat Food, 2.29  |
| Pets | 479767321 Purina Fancy Feast Gourmet Naturals Wet Cat Food Salmon, 3 oz Cans | $9.57 | far below comparable items | $1.17 | comparable item: Purina Fancy Feast Gourmet Naturals Wet Cat Food,  |
| Pets | 181483925 "I and love and you" - Whascally Wabbit Pâté Wet Cat Food - Single 3 o | $7.77 | far below comparable items | $1.29 | comparable item: "I and love and you." Whascally Wabbit Pate Wet Ca |
| Pets | 864722638 Purina Beneful Small Breed Wet Dog Food, IncrediBites Loaf With Real C | $7.48 | far below comparable items | $0.97 | comparable item: Purina Beneful Small Breed Wet Dog Food, IncrediBi |
| Pets | 188110128 Purina Beneful Small Breed Wet Dog Food, IncrediBites Loaf With Real S | $7.42 | far below comparable items | $0.97 | comparable item: Purina Beneful Small Breed Wet Dog Food, IncrediBi |
| Pets | 153101100 SHEBA Wet Cat Food Cuts in Gravy Multipack, Roasted Chicken Entree, 2. | $6.98 | far below comparable items | $1.24 | comparable item: Sheba Wet Cat Food Cuts in Gravy Roasted Chicken E |
| Pets | 613288937 Purina Beneful Small Breed Wet Dog Food, Incredibites Loaf With Real B | $6.83 | far below comparable items | $0.97 | comparable item: Purina Beneful Small Breed Wet Dog Food, Incredibi |
| Pets | 350825117 "I and love and you" Top That Tummy Wet Dog Food Pouch, Chicken Recipe | $6.44 | far below comparable items | $8.20 | comparable item: "I and love and you" - Top That Shine - Dog Food T |
| Pets | 863396224 FANCY FEAST MEDLEYS BEEF LOMO SALTADO 3OZ | $5.84 | far below comparable items | $1.17 | comparable item: Purina Fancy Feast Medleys, Beef Ragu & Pasta Cat  |
| Pets | 119614315 Purina Fancy Feast Medleys Wet Cat Food Chicken Primavera Tomato, 3 oz | $5.67 | far below comparable items | $1.17 | comparable item: Purina Fancy Feast Medleys Kitten Food, Wet Cat Fo |
| Pets | 17252412 Purina Friskies Chicken and Liver, Wet Cat Food, 5.5 oz Can | $5.60 | far below comparable items | $0.84 | comparable item: Purina Friskies Chicken and Liver, Wet Cat Food, 5 |
| Pets | 712794122 "I and love and you" - Savory Salmon Pâté Wet Cat Food - Single 3 oz c | $5.39 | far below comparable items | $1.71 | comparable item: "I and love and you." Savory Salmon Pate Wet Cat F |
| Pets | 34203124 Fancy Feast Gravy Wet Cat Food, Marinated Morsels Beef Feast in Gravy, | $5.37 | far below comparable items | $0.86 | comparable item: Purina Fancy Feast Marinated Morsels Beef Feast in |
| Pets | 51251287 Friskies Wet Cat Food, Cat Concoctions With Cod in Cheesy Bacon Flavor | $5.37 | far below comparable items | $1.53 | comparable item: Friskies Cat Concoctions with Cod in Cheesy Bacon  |
| Pets | 23601910 Ol' Roy Cuts in Gravy T-Bone Flavor Wet Dog Food, 13.2 Oz | $5.05 | far below comparable items | $1.41 | comparable item: Ol' Roy Cuts in Gravy T-Bone Flavor Wet Dog Food,  |
| Pets | 117659866 Purina Beneful Medleys Romana Style Wet Dog Food with Real Chicken, Ca | $4.98 | far below comparable items | $0.96 | comparable item: Purina Beneful Medleys Mediterranean Style Wet Dog |
| Pets | 22234384 Friskies Pate Wet Cat Food, Tasty Treasures With Chicken & Ocean Fish  | $4.80 | far below comparable items | $0.73 | comparable item: Friskies Pate Wet Cat Food, Tasty Treasures With C |
| Pets | 24191033 Fancy Feast Gravy Wet Cat Food, Medleys Whitefish & Shrimp Recipe With | $4.80 | far below comparable items | $1.06 | comparable item: Fancy Feast Gravy Wet Cat Food, Medleys Whitefish  |
| Pets | 14236722792 Purina Pro Plan Pate High Protein Wet Cat Food, Complete Essentials Tu | $4.77 | far below comparable items | $1.78 | comparable item: Purina Pro Plan Pate High Protein Wet Cat Food Com |
| Pets | 20464613956 Purina Pro Plan Pate High Protein Wet Cat Food, Complete Essentials Tu | $4.77 | far below comparable items | $1.78 | comparable item: Purina Pro Plan Pate High Protein Wet Cat Food Com |
| Pets | 21668260 Fancy Feast Gravy Wet Cat Food, Medleys Tuna & Shrimp Recipe With Wild | $4.23 | far below comparable items | $1.06 | comparable item: Fancy Feast Gravy Wet Cat Food, Medleys Tuna & Shr |
| Pets | 35953105 Friskies SauceSations | $4.18 | far below comparable items | $1.68 | median per-unit price of comparable items |
| Pets | 19461306572 Purina Pro Plan Vital Systems Tuna Entree Wet Cat Food Pate 4-in-1 Bra | $4.17 | far below comparable items | $4.17 | comparable item: Purina Pro Plan Vital Systems Tuna Entree Wet Cat  |
| Pets | 20472814610 Purina Pro Plan Vital Systems Tuna Entree Wet Cat Food Pate 4-in-1 Bra | $4.17 | far below comparable items | $4.17 | comparable item: Purina Pro Plan Vital Systems Tuna Entree Wet Cat  |
| Pets | 34207057 Purina Fancy Feast Medleys Shredded Turkey Fare with Spinach Wet Cat F | $4.15 | far below comparable items | $1.17 | comparable item: Purina Fancy Feast Medleys Cat Food, Wet Cat Food, |
| Pets | 24217532 Ol' Roy Cuts In Gravy Rottiserie Chicken Wet Dog Food, 13.2 Oz | $4.09 | far below comparable items | $2.49 | comparable item: Ol' Roy Hearty Cuts In Gravy With Chicken Wet Dog  |
| Pets | 10534960 Friskies Pate Country Style Dinner, Wet Cat Food, 5.5 oz Can, 24 Pack | $4.07 | far below comparable items | $1.68 | median per-unit price of comparable items |
| Pets | 40618488 Purina Friskies Extra Chunky Gravy, Soft Beef, Wet Cat Food, 5.5 oz Ca | $4.07 | far below comparable items | $0.84 | comparable item: Purina Friskies Extra Chunky Gravy, Soft Beef, Wet |
| Pets | 146719737 9Lives Meaty Paté with Real Chicken Wet Cat Food, 5.5-Ounce Cans | $4.04 | far below comparable items | $1.63 | median per-unit price of comparable items |
| Pets | 815996937 Blue Buffalo True Solutions Small Breed Senior Care Wet Dog Food, 5.5- | $3.78 | far below comparable items | $2.23 | comparable item: Blue Buffalo True Solutions Digestive Care Wet Dog |
| Pets | 47244060 Ol' Roy Strips In Gravy New York Strip Flavor Wet Dog Food, 13.2 Oz (P | $3.72 | far below comparable items | $1.07 | comparable item: Ol' Roy Strips in Gravy New York Strip Flavor Wet  |
| Pets | 158988627 Blue Buffalo Tastefuls Wet Cat Food Paté Ocean Fish and Tuna Entrée 3- | $3.55 | far below comparable items | $1.49 | comparable item: Blue Buffalo Tastefuls Natural Wet Cat Food Cans,  |
| Pets | 764711726 Cesar Classic Loaf in Sauce Dry-Aged Ribeye Flavor Adult Wet Dog Food, | $3.25 | far below comparable items | $1.04 | comparable item: Cesar Classic Loaf in Sauce Filet Mignon Flavor Ad |
| Pets | 23161484 9Lives Meaty Paté Super Supper Wet Cat Food, 5.5-Ounce Can | $3.15 | far below comparable items | $1.68 | median per-unit price of comparable items |
| Pets | 5000026155 Temptations Tasty Chicken Flavor Bites In Gravy Wet Cat Food For Adult | $3.04 | far below comparable items | $0.74 | comparable item: Temptations Bites in Gravy Catnip Fever Flavor Adu |
| Pets | 14089390 Fancy Feast Wet Cat Food, Medleys Wild Salmon Tuscany With Long Grain  | $3.02 | far below comparable items | $0.92 | comparable item: Fancy Feast Wet Cat Food, Medleys Wild Salmon Tusc |
| Pets | 20464613771 Purina Beneful Small Breed Wet Dog Food in Gravy, IncrediBites With Re | $2.88 | far below comparable items | $0.97 | comparable item: Purina Beneful Small Breed Wet Dog Food in Gravy,  |
| Pets | 20480204495 Purina Beneful Small Breed Wet Dog Food in Gravy, IncrediBites With Re | $2.88 | far below comparable items | $0.97 | comparable item: Purina Beneful Small Breed Wet Dog Food in Gravy,  |
| Pets | 34196360 Fancy Feast Wet Cat Food, Roasted Turkey Feast, 3 oz. Can | $2.87 | far below comparable items | $0.86 | comparable item: Fancy Feast Roasted Turkey Feast Wet Cat Food - 3  |
| Pets | 14711053 9Lives Ocean Whitefish Dinner Wet Cat Food, 5.5 Oz | $2.81 | far below comparable items | $1.68 | median per-unit price of comparable items |
| Pets | 345821998 Purina Friskies Ocean Favorites Meaty Bits, Tuna, Wet Cat Food, 5.5 oz | $2.77 | far below comparable items | $0.93 | comparable item: Purina Friskies Ocean Favorites Meaty Bits, Tuna,  |
| Pets | 21197412860 Friskies Tend'r Bits Chicken 5.5oz | $2.69 | far below comparable items | $0.84 | comparable item: Friskies Tend'r Bits Salmon 5.5oz |
| Pets | 194393796 Purina Fancy Feast Medleys Wet Cat Food, Chicken Florentine & Cheese,  | $2.61 | far below comparable items | $1.17 | comparable item: Purina Fancy Feast Medleys Wet Cat Food, Chicken F |
| Pets | 35953104 Friskies Wet Cat Food, SauceSations Chicken & Turkey Dinner in Cheesy  | $2.18 | far below comparable items | $0.92 | comparable item: Friskies Wet Cat Food, SauceSations Chicken & Turk |
| Pets | 830802857 9Lives Protein Plus Wet Cat Food, With Tuna and Chicken, 5.5 oz. Cans | $2.18 | far below comparable items | $1.42 | comparable item: 9Lives Protein Plus Wet Cat Food, With Tuna and Ch |
| Pets | 21668251 Purina Fancy Feast Grilled Kitten Food, Wet Cat Food, Turkey & Giblets | $0.76 | far below comparable items | $21.12 | comparable item: Purina Fancy Feast Grilled Kitten Food, Wet Cat Fo |
| Pets | 10318892 WHISKAS CHOICE CUTS Poultry Selections Variety Pack Wet Cat Food, 3 oz | $0.53 | far below comparable items | $6.04 | comparable item: WHISKAS CHOICE CUTS Chef's Favorites Variety Pack  |
| Pets | 14871856 Ol' Roy Soft & Moist Beef Flavor Dog Food Pouches | $0.44 | far below comparable items | $13.80 | median per-unit price of comparable items |
| Pets | 14871858 Ol Roy Soft & Moist Beef & Cheese Flavor Dog Food Pouches | $0.34 | far below comparable items | $12.26 | median per-unit price of comparable items |
| Pets | 43671618 Blue Buffalo Wilderness Wild Cuts Duck High Protein Grain Free Wet Cat | $0.24 | far below comparable items | $30.00 | comparable item: Blue Buffalo Wilderness Duck High Protein Grain Fr |
| Pets | 575746364 Blue Buffalo Wilderness Grain Free Beef & Chicken Grill Adult Canned W | $0.19 | far below comparable items | $3.26 | comparable item: Blue Buffalo Wilderness Adult Wet Dog Food, Beef & |
| Pets | 40618709 9Lives Meaty Paté With Real Beef Wet Cat Food, 13-Ounce | $0.17 | far below comparable items | $1.54 | comparable item: 9Lives Meaty Paté with Real Beef Wet Cat Food, 13  |
| Pets | 592236792 (Value 2 Pack) Pet All Star Training Pads, 22 in x 22 in, 200 Count | $0.13 | far below comparable items | $19.46 | comparable item: (Value 2 Pack) Pet All Star Training Pads, 22 in x |
| Pets | 731425169 Friskies Wet Cat Food, Flaked With Tuna, 5.5 oz. Cans | $0.07 | below range | $1.62 | comparable item: Friskies Wet Cat Food, Flaked With Tuna, 5.5 oz. C |
| Pets | 813789401 Snappy Tom Lites Chicken with Salmon Grain Free Wet Cat Food, 3 oz. Ca | $0.07 | below range | $1.55 | comparable item: Snappy Tom Lites Chicken with Salmon Grain Free We |
| Pets | 47220708 Free Litter! Littermaid 980 Multi-Cat Self-Cleaning Litter Box with Fr | $0.06 | below range | $109.97 | comparable item: Free Litter! Littermaid 980 Multi-Cat Self-Cleanin |
| Pets | 10318939 Pedigree Little Champions Chicken Flavor Wet Dog Food, 5.3 Oz | $0.04 | below range | $0.98 | comparable item: Pedigree Little Champions Variety Pack Chicken,Tur |
| Pets | 158097545 Fantasy Aquarium (Nintendo DS) | $0.03 | below range | $15.00 | comparable item: Paws & Claws Dogs & cats (Nintendo DS) |
| Pets | 206206717 Pet All Star Waste Bags with Dispenser, 360 count | $0.02 | below range | $10.57 | comparable item: Pet All Star Waste Bags with Dispenser, 24 Pack, 3 |
| Pets | 16401748 Iams Puppy Pack - free with purchase of any Iams Puppy food item | $0.01 | below range | $14.14 | median price of the same kind of item |
| Pets | 480559506 Voyager Step-In Air Dog Harness - All Weather Mesh, Step in Vest Harne | $0.01 | below range | $12.86 | comparable item: Voyager Step-In Air Dog Harness - All Weather Mesh |
| Pets | 758450316 Serta Gel Ortho Quilted Couch-D-MOF | $0.01 | below range | $16.99 | median price of its category |
| Pets | 892289853 BOX ON A STICK 2CT | $0.01 | below range | $5.93 | comparable item: Catit Raffia Mouse on a Stick |
| Pets | 974087509 .com Toy Dog (duplicate Upc #) | $0.01 | below range | $11.98 | median price of the same kind of item |
| Pets | 1978409147 PowerLifter Pet Rewind NWD 3405 | $0.01 | below range | $16.99 | median price of its category |
| Pets | 19250571762 PET HONESTY DOG ASSORTMENT PDQ 9X40X11 - PERMANENT On Shelf PDQ Tray - | $0.01 | below range | $23.99 | median price of the same kind of item |
| Pets | 19269412271 PET HONESTY CAT ASSORTMENT PDQ 7X25X11 - PERMANENT On Shelf PDQ Tray - | $0.01 | below range | $23.99 | median price of the same kind of item |
| Premium Beauty | 354367672 lancer instant contour firming treatment with squalane+cone snail 50ml | $150.00 | far below comparable items | $9.75 | median per-unit price of comparable items |
| Premium Beauty | 900929921 The Renewal Oil 5EXL-30ml/1oz | $150.00 | far below comparable items | $32.00 | median per-unit price of comparable items |
| Premium Beauty | 188020066 Phyto-Teint Expert Foundation - # 0 Porcelaine by Sisley for Women - 1 | $149.99 | far below comparable items | $6.00 | median per-unit price of comparable items |
| Premium Beauty | 520230632 Grapefruit Body Cream by Jo Malone for Unisex - 5.9 oz Body Cream | $149.96 | far below comparable items | $25.50 | comparable item: Akerat 10 by Avene for Unisex - 6.7 oz Body Cream |
| Premium Beauty | 124399433 Phyto-Teint Expert Foundation - # 1 Ivory by Sisley for Women - 1 oz F | $149.64 | far below comparable items | $78.34 | comparable item: Phyto-Teint Expert Foundation - # 2+ Sand by Sisle |
| Premium Beauty | 253398241 4 Pack - BareMinerals Butter Drench Restorative Rich Cr eam 1.7 oz | $148.64 | far below comparable items | $105.62 | comparable item: 2 Pack - BareMinerals Butter Drench Restorative Ri |
| Premium Beauty | 175568868 The Reparative Face Sun Lotion SPF 30 High by La Mer for Unisex - 1.7  | $144.91 | far below comparable items | $26.56 | comparable item: Ultimate Sun Protector Lotion SPF 50 by Shiseido f |
| Premium Beauty | 151120152 Creed Virgin Island Water for Men and Women 2.5 oz | $143.70 | far below comparable items | $54.31 | median per-unit price of comparable items |
| Premium Beauty | 379864717 MD Lash Factor Eyelash Conditioner, 0.2 Oz | $140.00 | far below comparable items | $13.80 | comparable item: Glo Skin Beauty Lash Thickener & Conditioner 0.23  |
| Premium Beauty | 285123763 Victoria's Secret Gift Set Dream Angel 3 Piece Perfume & Body Cream | $139.57 | far below comparable items | $4.36 | comparable item: Bodycology Assorted 6 Piece Body Cream Gift Set |
| Premium Beauty | 114215059 ShineClassic Powder Compact Set - 2 True Beige, by Sulwhasoo for Women | $139.05 | far below comparable items | $7.34 | median per-unit price of comparable items |
| Premium Beauty | 30913053 La Prairie Cellular Energizing Body Spray, 3.3 Oz | $138.64 | far below comparable items | $71.69 | median per-unit price of comparable items |
| Premium Beauty | 49691514 Sisley Botanical Restorative Facial Cream, Shea Butter, 1.6 Oz | $135.00 | far below comparable items | $17.34 | comparable item: Sisley Botanical Gentle Facial Buffing Cream, 1.4  |
| Premium Beauty | 103574622 Clinique Best Sellers Treatment Set Clinique 3 Pc Set Moisture Surge E | $135.00 | far below comparable items | $56.43 | comparable item: Clinique Moisture Surge Extended Thirst Relief, 2. |
| Premium Beauty | 574549530 Nocturne Air Professional Performance Hairdryer by GHD for Women - 1 P | $132.98 | far below comparable items | $39.47 | comparable item: GHD Wanderlust Air Professional Hair Dryer, Limite |
| Premium Beauty | 932610517 Sisley Floral Body Spray for Women, 4.2 Oz | $131.92 | far below comparable items | $15.09 | comparable item: Exclamation 2.5 oz Body Spray for Women |
| Premium Beauty | 166606531 Wanted Blush - 01 Glowing Peach by Helena Rubinstein for Women - 0.17  | $127.87 | far below comparable items | $50.82 | comparable item: Wanted Blush - 04 Glowing Sand by Helena Rubinstei |
| Premium Beauty | 101103699 Sisley Eau Efficace Gentle Make-Up Remover for Face & Eyes - All Skin  | $127.39 | far below comparable items | $108.21 | comparable item: Gentle Eye & Lip Make-Up Remover by Sisley for Wom |
| Premium Beauty | 264874888 Thalgo Prodige des Océans Body Cream | $120.00 | far below comparable items | $11.34 | median price of the same kind of item |
| Premium Beauty | 658423281 Lancer Lift & Plump Sheet Mask | $120.00 | far below comparable items | $35.00 | comparable item: Lancer Lift & Plump Sheet Mask |
| Premium Beauty | 52076699 Valmont LElixir Des Glaciers Swiss Poly-Active Bi-Phase Eye Makeup Rem | $117.02 | far below comparable items | $63.25 | comparable item: Valmont LElixir Des Glaciers Swiss Poly-Active Cle |
| Premium Beauty | 483494701 Nuits De Noho Body Silk by Bond No. 9 for Women - 6.7 oz Body Cream | $117.02 | far below comparable items | $93.59 | comparable item: Chinatown 24/7 Body Silk by Bond No. 9 for Women - |
| Premium Beauty | 137226350 Confort Extreme Body Cream by Sisley for Unisex - 5.2 oz Body Cream | $114.35 | far below comparable items | $22.48 | comparable item: Akerat 10 by Avene for Unisex - 6.7 oz Body Cream |
| Premium Beauty | 51746056 PRADA CANDY FLORALE 2.7 EDT SP FOR WOMEN | $111.48 | far below comparable items | $69.34 | comparable item: Prada Candy Florale By Prada Edt Spray 1.0 Oz (30  |
| Premium Beauty | 680353207 Prada Candy Gift Set for Women, 3 Pieces | $105.00 | far below comparable items | $37.97 | comparable item: Paris Hilton Can Can Gift Set for Women, 4 Pieces |
| Premium Beauty | 452761423 Dr. Brandt needles no more? NECK SCULPTING CREAM with GUA SHA Techniqu | $95.00 | far below comparable items | $9.89 | median per-unit price of comparable items |
| Premium Beauty | 571808706 Body Fantasies Signature Twilight Mist Body Spray for Women, 3.2 Oz | $95.00 | far below comparable items | $57.50 | comparable item: Body Fantasies Signature Coconut Fantasy Body Spra |
| Premium Beauty | 398857992 FOREO Issa Mini 2 Rechargeable Kids Electric Sensitive Toothbrush for  | $93.79 | far below comparable items | $89.00 | comparable item: Foreo ISSA mini 2 Kids Electric Toothbrush, Wild S |
| Premium Beauty | 893576418 Cambridge Knight English Laundry Cambridge Knight 3 Pc. Gift Set For M | $90.00 | far below comparable items | $26.67 | comparable item: Riviera English Laundry Riviera 3 Pc. Gift Set For |
| Premium Beauty | 37653324 L'Homme La Nuit Frozen Men by YSL 3.3 oz EDC | $87.40 | far below comparable items | $54.28 | median per-unit price of comparable items |
| Premium Beauty | 904013329 Caramel Latte Ti nted Moistu rizer Sp f 25 (Light To Medium), 1.2 Ounc | $86.64 | far below comparable items | $7.89 | comparable item: Eminence Vanilla Latte Tin ted Moistu rizer SP F 2 |
| Premium Beauty | 196039804 OPI Nail Lacquer, Infinite Shine, Linger Over Coffee, 0.5 Oz | $22.50 | far below comparable items | $7.19 | comparable item: OPI Nail Lacquer, Infinite Shine, Silver On Ice, 0 |
| Premium Beauty | 300420575 Chi Iron Professional Display | $0.03 | below range | $57.00 | comparable item: Hot Tools Professional Flat Iron |
| Premium Beauty | 157402861 Shark Wire Display Rack | $0.01 | below range | $29.12 | median price of its category |
| Premium Beauty | 439180469 DSPIZ540HWM Display | $0.01 | below range | $29.12 | median price of its category |
| Premium Beauty | 455940373 HZ2000 DISPLAY WMT | $0.01 | below range | $29.12 | median price of its category |
| Premium Beauty | 898239087 DSPIZ840HWM Display | $0.01 | below range | $29.12 | median price of its category |
| Premium Beauty | 949341448 Shark Sh Navigtor Pet Display | $0.01 | below range | $29.12 | median price of its category |
| Premium Beauty | 1116686716 DSPWS640AEWM Display | $0.01 | below range | $29.12 | median price of its category |
| Premium Beauty | 13473124207 GSI200WM Display | $0.01 | below range | $29.12 | median price of its category |
| Premium Beauty | 13512655387 GS13WM Display | $0.01 | below range | $29.12 | median price of its category |
| Premium Beauty | 13568805609 CHI STEAMPRESS DISPLAY | $0.01 | below range | $29.12 | median price of its category |
| Premium Beauty | 14619963568 new display | $0.01 | below range | $29.12 | median price of its category |
| Seasonal | 39746633 1/2 Carat T.g.w. Sapphire Diamond-accent | $89.00 | far below comparable items | $8.04 | median price of the same kind of item |
| Seasonal | 108975112 Celebrations Lrg Shp Valentine's Day Marquee | $0.05 | below range | $5.76 | comparable item: Celebrations Shp Happy Valentine's Day |
| Seasonal | 339211939 1Strand Painted Glass Round Bead Strands Baking Paint Light Green 6mm  | $0.01 | below range | $10.30 | median price of the same kind of item |
| Toys | 836035394 Lionel O Gauge General Motors Chevy Electric Train Auto Rack, Model Tr | $99.84 | far above the same kind of item | $9.38 | median price of the same kind of item |
| Toys | 561193689 Annual Plug-ins And Support Plan For Pro Tools (renewal) | $99.00 | far above the same kind of item | $8.30 | median price of the same kind of item |
| Toys | 507040268 Lionel O Gauge Coors Vintage Design Electric Train Reefer Car, Model T | $97.78 | far above the same kind of item | $86.98 | comparable item: Lionel O Scale Anheuser-Busch Vintage Reefer Car E |
| Toys | 762324828 Lionel O Gauge WWII Kiss The War Goodbye Electric Train Boxcar, Model  | $96.86 | far above the same kind of item | $83.31 | comparable item: Lionel O Gauge WWII Liberty Ships Electric Train B |
| Toys | 1538224949 "Peeps 24 inch Peeps Bunny" | $96.00 | far above the same kind of item | $27.91 | comparable item: Peeps 24 inch Peeps Bunny, Rainbow |
| Toys | 832296284 CAT TOY G ASST ON MERCH STRIP 6 STYLES PER STRIP 4 STRPS PER, Case Pac | $91.97 | far above the same kind of item | $68.21 | comparable item: CAT TOY MERCH STRIP G ASSORTMENT 6 STYLES PER STRI |
| Toys | 14259069109 KFFKFF Airbrush Kit, Professional Airbrushing Kit with Compressor, Ver | $89.65 | far above the same kind of item | $55.99 | comparable item: KFFKFF Airbrush Kit, Portable Airbrush Set with Co |
| Toys | 8035500898 BC PEEPS BUNNIES BUI | $79.52 | far above the same kind of item | $18.66 | comparable item: Little Tikes Little Bui |
| Toys | 576271954 Salusen Hand Sanitizer Wipes 75% Alcohol Based Antibacterial Wet Wipe, | $79.27 | far above the same kind of item | $19.23 | comparable item: Salusen Hand Sanitizer Wipes 75% Alcohol Based Ant |
| Toys | 242389900 6V Frozen Premium Toddler Quad | $79.00 | far above the same kind of item | $5.99 | median price of the same kind of item |
| Toys | 1832889642 "Peeps Emo Peeps Bunny" | $77.88 | far above the same kind of item | $8.02 | comparable item: Peeps Emo Peeps Bunny, Pink |
| Toys | 19494063374 Disney Frozen 6V Wiggle Car, Electric Ride-On Toy, Ages 3-8, Blue | $69.00 | far above the same kind of item | $5.99 | median price of the same kind of item |
| Toys | 45462706 Ever After High Sugar Coated Kitchen with Ginger Breadhouse Doll Play  | $60.32 | far above the same kind of item | $50.27 | comparable item: Ever After High Doll, Ginger Breadhouse |
| Toys | 352291413 Disney Frozen Karaoke, Jet Exclusive | $59.99 | far above the same kind of item | $5.99 | median price of the same kind of item |
| Toys | 263324281 95 pcs 14G J Bend 220mm x 2mm Bike Bicycle Spokes with Nipples Steel S | $27.63 | far above the same item's other variants | $15.83 | comparable item: 95pcs 14G J Bend 238mm x 2mm Bike Bicycle Spokes N |
| Toys | 47222329 Buzz Bee Walking Dead Abraham's M16 Blaster Bundle with 14 Ultra Tek L | $0.04 | below range | $6.93 | comparable item: Buzz Bee Toys Air Warriors 20 Count Ultra-Tek Dart |
| Toys | 187019861 One Direction Micro Assortment | $0.03 | below range | $50.48 | comparable item: Fortnite Micro Squad Mode 4- Pack Assortment |
| Toys | 411336022 Cs6124 Vtech Display | $0.03 | below range | $23.99 | median price of the same kind of item |
| Toys | 447202812 Cd1153 Vtech Display | $0.03 | below range | $23.99 | median price of the same kind of item |
| Toys | 827324690 Display Razor Rampage E100 Blue Elec Sct | $0.03 | below range | $97.69 | comparable item: Razor Black Label E90 Pk Elec Sct |
| Toys | 843382779 Cs6919-2 Vtech Display | $0.03 | below range | $23.99 | median price of the same kind of item |
| Toys | 14170354542 D72 Fall-2024 Apple iPad EOTF Table Signing Kit | $0.03 | below range | $17.97 | median price of the same kind of item |
| Toys | 10759933 Polly Pocket Pop n' Swap | $0.02 | below range | $22.88 | comparable item: Polly Pocket Pop 'N Swap Fashion Frenzy - Dance |
| Toys | 11331753 G.I. Joe Comic Book Duke | $0.01 | below range | $27.50 | comparable item: Plants VS Zombies Comic Book and 3" Figure Pack |
| Toys | 121263808 Disney Pixar Onward Figure Assortment | $0.01 | below range | $13.82 | comparable item: Disney Toy Story 2" Figure 5-Pack Assortment |
| Toys | 129578759 Display - Pay Doh Dump Bin | $0.01 | below range | $14.88 | median price of its category |
| Toys | 155264727 Display 12v Yamaha Raptor Atv | $0.01 | below range | $17.99 | median price of its category |
| Toys | 155402341 Display Monster Jam Grave Digger Replica | $0.01 | below range | $22.88 | comparable item: MJ REV GRAVE DIGGER |
| Toys | 155635979 Disney 24V Cinderella Carriage Powered Ride-On | $0.01 | below range | $49.98 | comparable item: Disney Cinderella Quad 6-Volt Battery-Powered Ride |
| Toys | 164428934 Display 24v Halo Warthog | $0.01 | below range | $0.98 | comparable item: ARKITEC DISPLAY |
| Toys | 169312843 6v Disney Princess Convertible Display | $0.01 | below range | $5.75 | comparable item: Disney Princess |
| Toys | 169525037 Disney - Disney Ec-1415, 12v New Frozen Suv | $0.01 | below range | $99.00 | comparable item: 6v Disney Frozen 3whl Scooter |
| Toys | 207626740 Vtech Display,leapster Explorer Gaming Pop Dis | $0.01 | below range | $23.99 | median price of the same kind of item |
| Toys | 210771956 Fisher Price Power Wheels Dune Racer Extreme Display | $0.01 | below range | $0.98 | comparable item: Power Wheels Dune Racer Dummy Display |
| Toys | 229077082 Disney Princess 6v Mercedes Princess Display | $0.01 | below range | $0.98 | comparable item: ARKITEC DISPLAY |
| Toys | 242516906 John Deere Peg Perego Display Jd Gator Xuv | $0.01 | below range | $29.99 | comparable item: JOHN DEERE 825I XUV GATOR 1:16 Scale |
| Toys | 283892544 Play-Doh In Line Header | $0.01 | below range | $12.62 | median price of the same kind of item |
| Toys | 312401359 Leap Frog Gaming Display - Leappad | $0.01 | below range | $8.49 | comparable item: LEAP FROG |
| Toys | 346547821 Magic Bullet Compact Display | $0.01 | below range | $0.98 | comparable item: ARKITEC DISPLAY |
| Toys | 363191158 Leap Frog Gaming Display - Explorer | $0.01 | below range | $8.49 | comparable item: LEAP FROG |
| Toys | 380796234 Display Rollplay 6v Ice Cream Truck | $0.01 | below range | $32.80 | comparable item: Kinetic Sand Ice Cream Truck with 8oz of Kinetic S |
| Toys | 384293152 Monster Jam Dtr Display El Toro Monster Truck | $0.01 | below range | $77.00 | comparable item: 6V El Toro Loco Monster Jam Monster Truck Powered  |
| Toys | 404564191 WMT.com Preorder Dummy UPC 18 | $0.01 | below range | $17.99 | median price of its category |
| Toys | 407360574 DISPLAY, 12V Corvette C8 Red | $0.01 | below range | $19.97 | comparable item: 1:16 Rc Corvette, Red |
| Toys | 424784763 Spiderman-marvel 6v Spiderman Supercar Display | $0.01 | below range | $10.77 | comparable item: Spiderman-marvel Spiderman 2099 |
| Toys | 482452628 Fisher Price Display - Power Wheels Corvette 6v | $0.01 | below range | $24.97 | comparable item: Little People Fisher Price - Little P |
| Toys | 501604890 Display Honda Talon | $0.01 | below range | $0.98 | comparable item: ARKITEC DISPLAY |
| Toys | 504300875 Hasbro Avenger Marvel Header | $0.01 | below range | $5.22 | comparable item: Hot Wheels Marvel Avenger Assortment |
| Toys | 520401726 Phillips Philips1; Wake-up Disp2 | $0.01 | below range | $17.99 | median price of its category |
| Toys | 528129293 WMT.com Preorder Dummy UPC 11 | $0.01 | below range | $17.99 | median price of its category |
| Toys | 535126253 Hot Wheels 1980 Dodge Macho Power Wagon Vehicle | $0.01 | below range | $12.10 | comparable item: Hot Wheels 80 Dodge Macho Power Wagon |
| Toys | 548335956 Leap Frog Display,leapster Explorer | $0.01 | below range | $35.00 | comparable item: Leap Frog Leapster Explorer Pet Pals 2 |
| Toys | 605718594 Disney Pixar Cars Golden Diecast Lightning Mcqueen Car Play Vehicle | $0.01 | below range | $10.13 | comparable item: Disney Pixar Cars WGP Lightning McQueen Car Play V |
| Toys | 622673715 Display Razor Pc100 Bl Aluminum Deck | $0.01 | below range | $39.93 | median price of the same kind of item |
| Toys | 645304174 Minnie Mouse Display 12v Minnie Mercedes | $0.01 | below range | $17.99 | median price of its category |
| Toys | 652566493 6V MINNIE CONVERTIBLE 2021 - DISPLAY SAMPLE | $0.01 | below range | $17.99 | median price of its category |
| Toys | 662328343 WMT.com Preorder Dummy UPC 46 | $0.01 | below range | $17.99 | median price of its category |
| Toys | 709476318 Fisher Price Display - 12v Power Wheels Wild Thing | $0.01 | below range | $103.94 | comparable item: Fisher-Price Power Wheels 6V Corvette, Black |
| Toys | 711244049 Fisher Price Display 12v Barbie Camper | $0.01 | below range | $14.14 | median price of the same kind of item |
| Toys | 769136194 Display 12v Minnie Mouse Mercedes | $0.01 | below range | $17.99 | median price of its category |
| Toys | 800900485 WMT.com Preorder Dummy UPC 35 | $0.01 | below range | $17.99 | median price of its category |
| Toys | 824439330 Display Razor Black Label E90 Electric S | $0.01 | below range | $93.72 | comparable item: Razor Black Label 3.0 Scooter |
| Toys | 836692286 DISPLAY 6V SPIDER-MAN SUPERCAR | $0.01 | below range | $0.98 | comparable item: ARKITEC DISPLAY |
| Toys | 865123594 Display Pulse Burner Pro Plus Scooter | $0.01 | below range | $28.33 | comparable item: Pulse Performance Burner Pro Plus Freestyle Scoote |
| Toys | 867705443 Display 24v Disney Princess Carriage | $0.01 | below range | $4.60 | comparable item: Sofia The First Sofia Carriage |
| Toys | 874747398 Display 6v Bmw I8 Concept Car | $0.01 | below range | $28.58 | comparable item: Revell 852067 1/25 Aerovette Concept Car |
| Toys | 884511806 Fisher Price Displayer For Fjj63 F-150 Raptor Extreme | $0.01 | below range | $14.34 | comparable item: Fisher-Price Imaginext Raptor |
| Toys | 966008563 DISPLAY, 12V Ford F-150 Raptor, GRAY | $0.01 | below range | $15.07 | comparable item: Adventure Wheels Ford Raptor |
| Toys | 1075899990 TINY LOVE 4-in-1 MAC, Tiny Farmland DISPLAY DNP | $0.01 | below range | $17.99 | median price of its category |
| Toys | 1536867174 Power Wheels Jurassic World Dino Racer Display | $0.01 | below range | $23.23 | comparable item: Jurassic World Mini Dino 3-Pack #1 |
| Toys | 1983991300 Power Wheels 12V Rubicorn Display | $0.01 | below range | $0.98 | comparable item: ARKITEC DISPLAY |
| Toys | 2092777007 Power Wheels 6V Jeep F23 Display | $0.01 | below range | $0.98 | comparable item: ARKITEC DISPLAY |
| Toys | 2172002708 Display Razor IconBL | $0.01 | below range | $39.93 | median price of the same kind of item |
| Toys | 2739531764 Display Razor RAMB16 | $0.01 | below range | $39.93 | median price of the same kind of item |
| Toys | 2744944254 Power Wheels 12V Jeep F23 Display | $0.01 | below range | $0.98 | comparable item: ARKITEC DISPLAY |
| Toys | 2820939560 DISPLAY Jetson Ryder PRO E-Scooter | $0.01 | below range | $42.74 | comparable item: Razor Pro Scooter |
| Toys | 5113283045 MONSTER FLAT DISPLAY | $0.01 | below range | $0.98 | comparable item: ARKITEC DISPLAY |
| Toys | 5310933881 John Deere Ground Force Display | $0.01 | below range | $31.56 | comparable item: John Deere Ground Force Mobile Play Set |
| Toys | 5318328719 Trend Pod Header - DAP 4695 | $0.01 | below range | $17.99 | median price of its category |
| Toys | 5395277713 DISPLAY PW BARB JEEP | $0.01 | below range | $17.99 | median price of its category |
| Toys | 5493850395 24V RAZOR DIRT QUAD Display | $0.01 | below range | $39.93 | median price of the same kind of item |
| Toys | 5493876579 Creator Model Box 6517380 | $0.01 | below range | $79.25 | comparable item: LEGO 4956 Creator - House |
| Toys | 5495392041 Gaming Model Box 6517385 | $0.01 | below range | $20.48 | comparable item: DC GAMING |
| Toys | 7775111063 October Trend Pod Header - DAP 5112 | $0.01 | below range | $17.99 | median price of its category |
| Toys | 14233309581 WMT Jan 2025 Header - DAP 5385 | $0.01 | below range | $17.99 | median price of its category |
| Toys | 19874207065 PD NONSALEABLE DUMP BIN - EMPTY | $0.01 | below range | $17.99 | median price of its category |
| Toys | 144285250 Shop All Toys | $0.01 | below range | $8.88 | comparable item: L.O.L. Surprise! Shop |
| Toys | 11143969653 Disney Jr signage kit | $0.01 | below range | $17.99 | median price of its category |

## Placeholder listings (24927): barcode lookup only, not in typed search
Names that identify no product ("Merchandise", a brand alone, "Discontinued", "coming soon", a supplier code); kept so a scan of the barcode still prices the item, named from another listing with the same UPC or Open Facts when possible. Test listings and store displays are not carried (rejects above). Names filled: {'none': 2248, 'open_facts': 2}. First examples:
- 3790 UPC 00047776018136 Toys: Merchandise -> (name not provided) ($23.96)
- 879801 UPC 00035051239819 Toys: Merchandise -> (name not provided) ($16.99)
- 1120260 UPC 00025217002609 Toys: coming soon -> (name not provided) ($5.4)
- 1762764 UPC 00046605999400 Toys: Merchandise -> (name not provided) ($42.43)
- 1762766 UPC 00046605710104 Toys: Merchandise -> (name not provided) ($22.62)
- 2233412 UPC 00708431545007 Toys: coming soon -> (name not provided) ($8.99)
- 2287724 UPC 00076930031612 Toys: Merchandise -> (name not provided) ($28.85)
- 2299739 UPC 00708431304215 Toys: coming soon -> (name not provided) ($17.7)
- 2508393 UPC 00076930847169 Toys: Merchandise -> (name not provided) ($9.96)
- 2652906 UPC 00046605717202 Toys: Merchandise -> (name not provided) ($42.6)
- 3129363 UPC 00079346813001 Toys: Merchandise -> (name not provided) ($9.82)
- 3192795 UPC 00027084206821 Toys: Merchandise -> (name not provided) ($27.58)
- 3636692 UPC 00653569044239 Toys: Merchandise -> (name not provided) ($14.86)
- 3933921 UPC 00050803922603 Toys: coming soon -> (name not provided) ($19.96)
- 3946730 UPC 00085955212357 Toys: Merchandise -> (name not provided) ($12.0)

## Live price differences (worst 22 of 500 checked)
- 47223454 Little Virtuoso Romping Stomping Piano Mat and Little Virtuoso Idol Maker Drum Set: snapshot 65.25 -> live not found
- 558572248 Wonder Wheels 28" Electronic Backseat Driver: snapshot 25.07 -> live not found
- 18543909687 Play-Doh Pasta Dinner Playset, Kitchen Playset with 35+ Play Kitchen Accessories: snapshot 47.99 -> live not found
- 16882816597 My Life As Art Bin Playset for 18-inch Dolls: snapshot 9.97 -> live not found
- 5020133617 Easter Large Dusty Blue Bunny Plush, 22 in, by Way To Celebrate: snapshot 15.0 -> live not found
- 30100362 Safety Guard Scooters: snapshot 25.28 -> live not found
- 926965497 New Kinetic Sand Playsets!: snapshot 14.96 -> live not found
- 872915631 Up to 75% OFF Top Vtech Toys for Baby: snapshot 9.96 -> live not found
- 913227104 PlayWorld Kitchen Connection Fast Food & Dessert Play Food Set For Kids - 30 pieces - Multicolor: snapshot 28.17 -> live not found
- 17118250423 Funko POP! Anime: Solo Leveling - Yoo Jinho: snapshot 13.21 -> live 10.9
- 18178716480 Mattel Brick Shop Hot Wheels ’24 Aston Martin Vantage GT3 Building Toy Kit (793 Pieces), for Collectors: snapshot 57.92 -> live 48.99
- 235835430 New Phone, Who Dis? Adult Party Card Game by Relatable, 3+ Players, Ages 17+: snapshot 15.19 -> live 12.91
- 17782806385 POP Star Wars: SWDS– Biggs: snapshot 14.23 -> live 12.94
- 19394173535 Funko POP! Television: Friends - Rachel Green, Wedding Dress: snapshot 15.9 -> live 16.99
- 260364549 Bouncyband Thingamajig Sensory Pillow, Fidget Activity Toy: snapshot 24.29 -> live 22.94
- 18876706612 Barbie Signature 2026 Holiday Blonde Ken Collectible Fashion Doll Wearing Full Suit with Red Jacket: snapshot 38.49 -> live 37.54
- 7284913908 Winfun: Shakin 'N Wobble Crab - Lights & Sounds Motion Toy, Button Activated Sideways Crab Walk, Flashing Lights, Sensory Toy, Baby Toddler Ages 9mo+: snapshot 25.99 -> live 25.35
- 18658969591 LEGO Botanicals Water Lilies 11511 Building Toy Set, 259 Pieces, Ages 9+: snapshot 29.6 -> live 29.0
- 669180995 Rock Slide Engineering AC-TR-102S-1 Any Tire Size EZ Rack Kit: snapshot 63.95 -> live 62.99
- 1773332847 Dorman - HELP 46838 Bumper Mounting Bracket: snapshot 17.82 -> live 17.69
- 1885810329 Crown 83500261 Exterior Mirror Arm Bushing Black Plastic Single: snapshot 11.06 -> live 11.11
- 17943974217 Masters of the Universe 2026 Movie Accurate Chronicles Man-At-Arms 6.5 Inch Scale Action Figure Hero: snapshot 23.89 -> live 23.9

## Live check by department (the sampled rows Walmart still lists)

| department | compared | within tolerance | share |
|---|---|---|---|
| Toys | 447 | 441 | 98.7% |

## Unit-price outliers (worst 25)
- 27506466 Glad Rags Cotton Pantyliners, Very Light, 3 Ct: 12.33/ct vs median 0.1248 (x98.798077), cat 15
- 20693139 Dingo Twist Sticks 50 Count, Rawhide For Dogs, Made With Real Chicken: 0.02/ct vs median 1.5237 (x0.013126), cat 19
- 197206620 IontoPatch STAT, 6 each patch/vial, 80mA-min: 10.1667/ct vs median 0.1835 (x55.40436), cat 14
- 3626444669 Plackers Kids Dual Gripz Floss Picks with Double Grip Handle, Wild Berry Flavor, 90 Count: 0.0327/ct vs median 1.7933 (x0.018235), cat 15
- 188067069 IontoPatch, 6 each patch, 80mA-min: 7.5833/ct vs median 0.15 (x50.555333), cat 14
- 270150947 Glisten Washer Magic Washing Machine Cleaner and Deodorizer, 6 Bottles: 4.8317/ct vs median 0.096 (x50.304008), cat 16
- 649844708 Flonase Sensimist Nasal Spray Severe Allergy Relief for Adults and Kids, 120 Sprays Total (2 Bottles of 60 Sprays Each): 16.01/ct vs median 0.3196 (x50.093867), cat 14
- 126070451 Cadet Bully Sticks Display 6 Inch (100 Count): 0.0346/ct vs median 1.6659 (x0.02077), cat 19
- 5122403727 SENTRY Portable Calming Pheromone Diffuser Refills for Dogs, Helps Reduce Stress, 2 Count: 8.39/ct vs median 0.2082 (x40.297791), cat 19
- 497740892 Oral-B Glide Dental Floss with Scope Outlast Mint Flavor, Value 6 Pack (40m Each): 2.66/ct vs median 0.0666 (x39.93994), cat 15
- 541588087 Oral-B Floss, Glide Deep Clean Dental Floss, Cool Mint, Value 6 Pack (40m Each): 2.66/ct vs median 0.0666 (x39.93994), cat 15
- 20576262 Oral-B Floss, Complete Satin Mint Dental Floss, 2 Pack: 2.485/ct vs median 0.0666 (x37.312312), cat 15
- 187906508 ICE BREAKERS, ICE CUBES, Spearmint Flavored Sugar Free Chewing Gum, Made with Xylitol, 40 Piece, Container, 4 Ct.: 4.98/ct vs median 0.1344 (x37.053571), cat 9
- 191022021 PUR Mints, Aspartame Free Mojito Lime Breath Mints, 20pcs, 12ct: 2.6217/ct vs median 0.0733 (x35.742331), cat 9
- 692314423 ORBIT WHITE PEPPERMINT SOFT CHEW BOTTLE 40PC 4CT: 4.605/ct vs median 0.1344 (x34.263393), cat 9
- 25581299 Simple Solution Large Washable Puppy Pad | Reusable Dog Pee Pad | Absorbent and Odor Controlling | 30x32 Inches, 2 Count: 17.645/ct vs median 0.5343 (x33.024518), cat 19
- 782121162 Nexcare Durapore Durable Cloth Tape 1 Inch X 10 Yards, 2 ea: 5.99/ct vs median 0.1829 (x32.750137), cat 14
- 27505555 Glad Rags Reusable Cotton Day Pads, Regular, 3 Ct: 12.35/ct vs median 0.3795 (x32.547108), cat 15
- 348766278 Lipton Diet Iced Tea Mix, Decaffeinated Lemon, 10 Qt: 0.0121/fl oz vs median 0.3903 (x0.030998), cat 10
- 47227526 Great Value Black Tea, Tea Bags, 100 Ct: 0.0194/ct vs median 0.6225 (x0.031165), cat 10
- 312113640 Great Value Black Tea, Tea Bags, 100 Ct: 0.0194/ct vs median 0.6225 (x0.031165), cat 10
- 26967293 Hylands - Bioplasma Sport With Electrolytes - 12 Packet(s): 1.3317/ct vs median 0.0438 (x30.40411), cat 14
- 476788692 Great Value Black Tea, Tea Bags, 100 Ct: 0.0212/ct vs median 0.6225 (x0.034056), cat 10
- 183919077 Mentos, NOWmints Spearmint, 12 Ct: 2.1383/ct vs median 0.0733 (x29.152011), cat 9
- 114037544 Trident White Sugar-Free Spearmint Gum Jumbo Pack, 60 Piece, 6 Count: 3.8483/ct vs median 0.1344 (x28.633185), cat 9

## Far above the other listings of their own line (first 25)
- 37765002 Dial Yogurt Aloe Vera Shampoo & Body Wash, Pleasant Scent, 1000mL Refill, 8/Carton: $73.34 as pack 1 vs $7.07 on its line -> left: several units
- 34762031 Simple Green® Lemon All-Purpose Cleaner, 24 Oz.: $42.58 as pack 1 vs $4.03 on its line -> left: unconfirmed
- 111468356 Crest 3D White Teeth Whitening Toothpaste Professional Enamel Protect with Fluoride, 3oz (Triple Pack): $27.99 as pack 1 vs $3.97 on its line -> left: several units
- 4383681 Regenerist Eye Lifting Serum: $48.95 as pack 1 vs $4.99 on its line -> left: unconfirmed
- 586278917 Clorox Commercial Solutions Odor Defense, Clean Air, 14 oz Aerosol, 12/Carton -CLO31711: $50.55 as pack 1 vs $5.28 on its line -> left: several units
- 15539768 Gerber - First Essentials 9oz Bottles, 9: $20.98 as pack 1 vs $3.43 on its line -> left: unconfirmed
- 9894135 Remedy Olivamine Skin Repair Cream,Off White,4.00 OZ: $57.47 as pack 1 vs $5.0 on its line -> left: unconfirmed
- 647121906 Dial Antibacterial Liquid Hand Soap, White Tea, 11 fl oz: $19.18 as pack 1 vs $2.47 on its line -> left: unconfirmed
- 41068247 DIAL Liquid Hand Soap,1000mL,Aloe,PK8 DIA 06046: $45.46 as pack 1 vs $4.58 on its line -> left: unconfirmed
- 186513510 Tone Bath Bar Soap, Cocoa Butter, 4.25 Ounce Bars, 1 Count: $10.44 as pack 1 vs $1.44 on its line -> left: unconfirmed
- 10291007 HORMEL COMPLEATS Chicken & Dressing, 20 grams of Protein Per Serving, Shelf-Stable, 9.5 oz Plastic Microwaveable Tray: $14.1 as pack 1 vs $1.98 on its line -> left: unconfirmed
- 47335266 Community Coffee Colombia Classico Mediu: $57.58 as pack 1 vs $5.86 on its line -> left: unconfirmed
- 10291141 Libby's Canned Asparagus Spears, 14.5 oz: $16.63 as pack 1 vs $1.14 on its line -> left: unconfirmed
- 47224351 (12 Cups) Libby's Whole Kernel Sweet Corn, 4 Oz: $100.0 as pack 12 vs $6.66 on its line -> left: several units
- 10291136 Libby's Crispy Sauerkraut, 14.5 Oz: $9.15 as pack 1 vs $0.77 on its line -> left: unconfirmed
- 10291327 Senecaa No Sugar Added Applesauce Cups, 4 oz. (6 Cups): $3.92 as pack 1 vs $0.29 on its line -> left: several units
- 47224825 Juicy Juice 100% Juice, Apple, 4.23 Fl Oz, 8 Count (Pack of 3): $7.14 as pack 3 vs $1.02 on its line -> left: several units
- 15204372889 Juicy Juice 100% Juice, Fruit Punch, 48 fl oz Bottle: $26.78 as pack 1 vs $3.72 on its line -> left: current
- 47235079 Quaker Instant Grits Cheese Lovers Variety Pack, 12 Count, 1 oz Packets (4 Packs): $8.12 as pack 4 vs $1.2 on its line -> left: several units
- 140825620 Diet Coke Diet Cola Soda Pop, 16.9 fl oz Bottles, 24 Pack: $5.28 as pack 1 vs $0.73 on its line -> left: several units
- 10535203 Sprite Lemon Lime Soda Pop, 12 fl oz Can: $10.6 as pack 1 vs $0.7 on its line -> left: unconfirmed
- 45794495 Sprite Zero Sugar Lemon-Lime Caffeine Free Soda Pop Can, 12 fl oz: $10.99 as pack 1 vs $0.7 on its line -> left: unconfirmed
- 294214627 Knorr Hispanic Chicken Cubes Bouillon (Case of 24): $15.44 as pack 24 vs $2.37 on its line -> left: several units
- 47375621 Squirt Caffeine Free Grapefruit Soda Pop, 12 fl oz, Bottle: $4.76 as pack 1 vs $0.54 on its line -> left: unconfirmed
- 42371386 Granola Apple Blubrry, 12.5 Oz (pack Of: $45.36 as pack 1 vs $5.73 on its line -> left: several units

## Price changes > 50% (first 50)
- 894752 Hot Wheels Gift Pack: 3.5 -> 9.0
- 7732655 Instep Pronto Bike Trailer: 21.0 -> 36.82
- 9885718 need content: 43.99 -> 97.5
- 11035698 Young Scientist Series - Set 12: Surface Tension (Kit 34) - Polymers (Kit 35) - Famous Scientists and Their Experiments (Kit 36): 15.11 -> 24.99
- 13432922 School Zone Preschool Workbooks, Counting 1-10: 4.21 -> 7.33
- 14658964 Bezzerwizzer Board Game by University Games: 29.97 -> 49.99
- 14971649 Barbie Doll Cafe Trunk, Pink, Kids 3+: 13.6 -> 34.99
- 15380226 Educational Insights Shapes Bean Bags, Set of 8, Toddler Learning Toys, Ages 3 and up: 26.99 -> 12.35
- 15907762 Badger Basket Doll Bunk Bed with Clothing Armoire and Hangers for Dolls up to 22 inches - White: 33.99 -> 52.99
- 16571633 Folding Doll Umbrella Stroller - Pink/Gingham: 24.99 -> 38.79
- 16631923 The Big Dig Sandbox Digger | Great for Sand, Dirt and Snow | Steel Outdoor Toy | Age 3+: 46.99 -> 76.67
- 17473165 Vivitar VIV-TELMIC-20 Refractor Telescope/Microscope Combo 20x/30x/40x with Tripod: 21.41 -> 41.99
- 19230179 Elite Microscope: 42.99 -> 20.99
- 19505388 Melissa & Doug Jumbo Extra-Thick Cardboard Building Blocks, 40-Piece Set in 3 Sizes, FSC-Certified Cardboard, Ages 2+: 30.49 -> 49.99
- 19589713 Diamond Select - Marvel Select Thor Movie Loki Action Figure (O/A), Diamond Select, Gifts: 22.21 -> 34.99
- 21861117 Charleston-Opoly City Themed Family Board Game, 2-6 Players: 24.99 -> 44.99
- 21867750 Late for the Sky Little Rock-Opoly Board Game, 2-6 Player, Traditional or 1hr Version: 19.99 -> 34.99
- 24576090 Melissa & Doug Deluxe Jumbo Knob Wooden Puzzle - Geometric Shapes (8 pcs): 17.49 -> 26.99
- 24576116 Melissa and Doug Felt Play Food Sandwich Set: 16.19 -> 24.99
- 24621006 Melissa & Doug 100 Wood Blocks: 13.99 -> 24.97
- 24621034 Melissa & Doug Deluxe Wooden Lacing Beads - Educational Activity With 27 Beads and 2 Laces: 12.39 -> 24.59
- 24628108 POLY FLEX BRUSHES: 28.08 -> 48.59
- 24905789 Learning Advantage Write-On Wipe-Off Dice - Small - Set of 4: 19.99 -> 31.23
- 24914717 Melissa & Doug Jungle Friends Safari Animals Jumbo Peg Wooden Puzzle: 9.99 -> 16.71
- 25134404 Scene-A-Rama Project Base & Backdrop - Large: 11.7 -> 21.76
- 25276658 Melissa & Doug Dinosaurs 4-in-1 Wooden Jigsaw Puzzles in a Storage Box (48 pcs) - FSC Certified: 6.3 -> 10.36
- 25299924 Melissa & Doug Sunny Yellow Lab Stuffed Animal Puppy Dog Plush: 13.49 -> 20.99
- 26961992 BREAKAWAY SWITCH 1-3 AXLE: 17.35 -> 39.66
- 26994885 DISC Woodland Scenics® Fine Turf Shaker Earth, 1Qt: 23.88 -> 38.05
- 27726824 JEWELRY KIT NON PIERCING: 4.87 -> 12.9
- 28420327 Late for the Sky Zombie-opoly Board Game: 29.99 -> 13.95
- 28939871 Bachmann Trains Hook And Loop Couplers (3 pair/pack) - Appropriate For Most Thomas & Friends Rolling Stock: 10.75 -> 18.84
- 29131901 GameCraft 16" Plastic Scooter: 12.69 -> 26.51
- 32286908 Dragon-i Mighty Megasaur Walking Dinosaur Toy, Brown, Kid 3+: 24.28 -> 47.99
- 32310513 KMC Chain Z410x112L Bike Chain, NP/BK: 10.46 -> 16.95
- 33290140 Funko Pop! Television: Game of Thrones - Daenerys Targaryen: 10.8 -> 18.0
- 33359403 PicWits! - Games - 1 Piece: 19.93 -> 32.99
- 33360842 BePuzzled Hanayama Vortex Cast Metal Brainteaser Puzzle, Level 5, Ages 12+: 11.97 -> 19.99
- 33360852 BePuzzled Hanayama Nutcase Cast Metal Brainteaser Puzzle Level 6 Ages 12+: 11.97 -> 19.99
- 33397354 Economy 24" Beach Ball, Inflates to 15" for Ultimate Summertime Fun (Pack of 12): 20.32 -> 32.46
- 33491891 Razor A2 Kick Scooter for Kids - Wheelie Bar, Foldable, Lightweight, Front Vibration Reducing System, Adjustable Height Bars: 9.8 -> 49.0
- 33664050 Learning Resources 15-Inch Hand Pointers, Set of 3: 21.81 -> 8.24
- 34931583 The Learning Journey Puzzle Doubles! - Glow in the Dark Wildlife: 100 Pcs: 14.99 -> 26.05
- 34931606 The Learning Journey Puzzle Doubles! - Glow in the Dark Sea Life: 100 Pcs: 14.59 -> 32.39
- 35317506 Reese 118136 Mounting Bracket & Clamp Long: 19.3 -> 34.9
- 35587356 THAT'S GROSS! SCIENCE LAB: 16.12 -> 25.0
- 35712830 New Path Learning Early Childhood Ela Word Families Readiness Flipchart 320022: 36.99 -> 83.04
- 35758840 Crayola Silly Putty, Bright Colors: 4.18 -> 11.48
- 35792085 FUNKO POP! TELEVISION: GAME OF THRONES - KHAL DROGO: 10.8 -> 18.0
- 35850838 Vinyl Dinosaurs (6Dz) - Toys - 72 Pieces: 8.99 -> 14.99
