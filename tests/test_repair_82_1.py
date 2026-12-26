"""Issue #82 ([review-junk], price list 20261224-122050-refresh: Home, Household Essentials, Party & Occasions): the rows
the sample review listed, with their real names, paths and prices, against the rules that let them in
(docs/DECISIONS.md 2026-12-25, "Vehicle hoses, costumes, and one count read twice"). Every case fails on the rules
before the fix."""
import json, unittest
from pathlib import Path

from crawler import classify as C, normalize as N, process as P

CFG = json.loads((Path(__file__).resolve().parent.parent / "data" / "categories.json").read_text())
DEPT = {d["name"]: d for d in CFG["departments"]}
HOSES = "Home Page/Home/Appliances/Appliances Parts & Accessories/Appliance Hoses"
TRASH = "Home Page/Household Essentials/Paper & Plastic/Trash Bags/All Trash Bags"
TOWELS = "Home Page/Home/Bath/Bath Towels/Hand Towels"
COSTUMES = "Home Page/Party & Occasions/Halloween/Halloween Costumes"


def raw(i, name, price, path, **kw):
    it = {"itemId": i, "name": name, "brandName": kw.pop("brand", "Brand"), "salePrice": price, "marketplace": False,
          "stock": "Available", "categoryPath": path, "upc": kw.pop("upc", "00190052547049")}
    it.update(kw)
    return it


def carried(i, name, price, dept, path, **kw):
    r = {"id": i, "name": name, "brand": "Brand", "size": None, "unit": None, "pack": 1, "base_qty": None, "base_unit": None,
         "price": price, "unit_price": None, "dept": dept, "path": path, "size_src": "name", "upc": "00190052547049",
         "flags": ["no_size", "carried_over"], "stock": "Not available"}
    r.update(kw)
    return r


class VehicleHoses(unittest.TestCase):
    """Walmart files car heater and A/C hoses under Home / Appliance Hoses: 1,513 rows of the list, 17 of the alert's 44."""

    ALERT = [
        "Vibrant Performance 2040 VIB2040 1/4IN (6MM) ID X 20 FT LONG SILICONE HEATER HOSE - GLOSS BLACK",
        "Gates 12441 Premium Molded Heater Hose",
        "GM Genuine Parts 84159083 Heater Outlet Hose",
        "Global Parts Distributors LLC 4811578 A/C Refrigerant Liquid Hose",
        "Professional Parts Sweden Heater Hose",
        "Murray Climate Control 66115 A/c Refrigerant Discharge Hose",
        "A/C Refrigerant Discharge Hose -- Discharge Line",
        "Santech/ Omega Envir. Tech. A/C Hose",
        "Elaplast Heater Hose",
        "Global Parts Distributors 4811916 Hose Discharge Line",
        "gpd Hose Discharge Line 4813540",
        "Nichirin Line Assembly - Suction P/S Return Hose",
    ]

    def test_the_rows_of_the_alert_are_auto_parts(self):
        for name in self.ALERT:
            self.assertEqual(C.exclusion(name, "Brand", HOSES, "Home", None, 40.0), "auto_part", name)

    def test_more_of_the_same_aisle(self):
        for name in ("Gates Molded Cooling Hose", "Rein Automotive CHE0170P Branched Engine Coolant Hose, Black EPDM",
                     "Four Seasons 65564 A/C Refrigerant Discharge/Suction Hose Assembly", "Genuine Breather Hose",
                     "Motorcraft Air Conditioner Hose Assembly, MTCF2607", "Discharge Line Hose Assembly",
                     "GM Genuine Parts 10118694 Positive Crankcase Ventilation Hose", "Genuine P/S Reservoir Line Hose"):
            self.assertEqual(C.exclusion(name, "Brand", HOSES, "Home", None, 40.0), "auto_part", name)

    def test_an_appliance_hose_stays(self):
        for name in ("Genuine Whirlpool WP8182767 Drain Pump Hose", "Coleman 8' High-Pressure Propane Hose, Black",
                     "Certified Appliance Accessories WM48BR2PK 2 Pk Black EPDM Washing Machine Hoses, 4ft",
                     "LG Genuine OEM 5214ER4001B Washer Dispenser Inlet Hose", "Flexible Aluminum Dryer Vent Hose, 4 in x 8 ft",
                     "Portable Air Conditioner Exhaust Hose, 5.9 Inch Diameter", "Mr. Heater Hose Assembly with Regulator, 12 ft", "Flexzilla Garden Hose, 5/8 in. x 50 ft"):
            self.assertIsNone(C.exclusion(name, "Brand", HOSES, "Home", None, 20.0), name)

    def test_a_crawled_hose_and_a_carried_one_leave(self):
        row, why = N.normalize(raw(2025962741, "Gates 12441 Premium Molded Heater Hose", 25.0, HOSES, brand="Gates"), DEPT["Home"], CFG)
        self.assertEqual((row, why), (None, "auto_part"))
        r = carried(573848236, "Elaplast Heater Hose", 17.9, "Home", HOSES)
        self.assertEqual(P.rejudge_carried(r, DEPT["Home"], CFG), "auto_part")


class CostumeAisles(unittest.TestCase):
    """"/costumes" never matched "Halloween Costumes" or "Men's Costumes": a costume named by its character stayed."""

    PARTY = DEPT["Party & Occasions"]

    def test_the_rows_of_the_alert(self):
        for name, path in [
            ("Men's Green Inflatable Skin Suit", COSTUMES),
            ("WIZ OF OZ DOROTHY AD SMALL", COSTUMES + "/Adult Halloween Costumes/Womens Costumes/Other Women's Halloween Costumes"),
            ("Mad Doctor Adult Xxl", COSTUMES + "/Adult Halloween Costumes/Men's Costumes/Other Men's Halloween Costumes"),
            ("Ladies Halloween Tee", "Home Page/Party & Occasions/Halloween/Halloween Themed Clothing"),
        ]:
            self.assertEqual(C.exclusion(name, "Rubies", path, "Party & Occasions", None, 39.99), "apparel", name)

    def test_a_food_or_a_garment_in_a_costume_aisle_is_the_costume(self):
        for name in ("CO-DEVILED EGG", "Halloween Toddler Cupcake Cutie", "SecondSkin Full Body Spandex/Lycra Suit (S, Orange)",
                     "Men's Halloween Graphic Tee Shirt and Drink Can Cooler Gift Set, 3-Pack, Sizes S-3XL"):
            self.assertEqual(C.exclusion(name, "Brand", COSTUMES, "Party & Occasions", None, 20.0), "apparel", name)

    def test_what_names_a_product_stays(self):
        for name in ("Halloween Makeup Kit, Zombie, 6 Colors", "Star Wars Electronic Lightsaber Toy",
                     "Orange Halloween Treat Bags, 20 Count", "Way To Celebrate Halloween Paper Plates, 9 in, 8 Count"):
            self.assertIsNotNone(C.product_noun(name), name)
            self.assertIsNone(C.exclusion(name, "Brand", COSTUMES, "Party & Occasions", None, 9.99), name)

    def test_a_pet_costume_aisle_and_another_aisle_are_left(self):
        pets = "Home Page/Party & Occasions/Halloween/Halloween Costumes/Pet Costumes/Other Dog Costumes"
        self.assertIsNone(C.exclusion("Tortoise", "Brand", pets, "Party & Occasions", None, 12.0))
        self.assertIsNone(C.exclusion("Plum Pixie Child", "Brand", "Home Page/Party & Occasions/Party Supplies/Party Favors",
                                      "Party & Occasions", None, 12.0))

    def test_a_carried_costume_leaves(self):
        r = carried(27112682, "Men's Green Inflatable Skin Suit", 39.99, "Party & Occasions", COSTUMES)
        self.assertEqual(P.rejudge_carried(r, self.PARTY, CFG), "apparel")


class RetiredListings(unittest.TestCase):
    """'retire' at $22.19 under Vacuum Cleaners: the name a seller gives a withdrawn listing (671 rows of the list)."""

    def test_the_whole_name(self):
        for name in ("retire", "Retire", "Retired", "RETIRED."):
            self.assertEqual(C.placeholder_kind(name, "Retired Collection", 22.19), "generic", name)

    def test_a_product_with_the_word_is_left(self):
        for name in ("Happy Retirement Banner, 6 ft", "Retired Teacher Coffee Mug, 11 oz", "Retire Rich Board Game"):
            self.assertIsNone(C.placeholder_kind(name, "Brand", 9.99), name)

    def test_a_carried_row_becomes_barcode_only(self):
        r = carried(366786097, "retire", 22.19, "Home", "Home Page/Home/Appliances/Vacuums, Steamers & Floor Care/Vacuum Cleaners",
                    brand="Retired Collection", upc="00716970767088")
        self.assertIsNone(P.rejudge_carried(r, DEPT["Home"], CFG))
        self.assertIn("placeholder", r["flags"])


class OneCountReadTwice(unittest.TestCase):
    """A count stated once was the size and the pack: 'Hand Towel Set of 6' was six sets of six."""

    def test_the_names_of_the_alert(self):
        for name, n in [
            ("Superior Harisson Zero-Twist Egyptian Cotton Pile Hand Towel Set of 6, Gold", 6),
            ("Superior Madeline 4-Piece Vanity Hand Towel Pack, Thick Egyptian Cotton Pile, Ash Grey", 4),
            ("Unique Bargains 4-Pack Microfiber Absorbent Cleaning Cloths, 12\" x 12\", Dog Letters Pattern A", 4),
            ("Stupell Ind - Rustic Boho Striped Animals 2pc Outdoor Pillow Set 18x18 by Janet Tava", 2),
        ]:
            self.assertTrue(N.count_read_twice(name, float(n), "ct", n), name)

    def test_a_count_stated_twice_or_another_number_is_left(self):
        self.assertFalse(N.count_read_twice("Honey Nut Cheerios Cereal Bar, 6 ct (Pack of 6)", 6.0, "ct", 6))
        self.assertFalse(N.count_read_twice("Stride Spearmint Gum 3 ct, 3pk", 3.0, "ct", 3))
        self.assertFalse(N.count_read_twice("Coffee-Mate Creamer 50 ct Box (2 Pack)", 50.0, "ct", 2))
        self.assertFalse(N.count_read_twice("Juice, 6 fl oz, 6 Pack", 6.0, "fl oz", 6))
        self.assertFalse(N.count_read_twice("Paper Towels, 6 Rolls", 6.0, "ct", 1))

    def test_a_crawled_row_whose_size_field_repeats_the_name(self):
        row, why = N.normalize(raw(21812102341, "Superior Harisson Zero-Twist Egyptian Cotton Pile Hand Towel Set of 6, Gold", 26.0,
                                   TOWELS, brand="Superior", size="6 Count"), DEPT["Home"], CFG)
        self.assertIsNone(why)
        self.assertEqual((row["size"], row["unit"], row["pack"]), (6.0, "ct", 1))
        row, why = N.normalize(raw(21435173238, "Unique Bargains 4-Pack Microfiber Absorbent Cleaning Cloths, 12\" x 12\", Dog Letters "
                                   "Pattern A", 10.79, "Home Page/Household Essentials/Cleaning Supplies/Cleaning Tools/Cleaning Refills",
                                   brand="Unique Bargains", size="4 Count"), DEPT["Household Essentials"], CFG)
        self.assertIsNone(why)
        self.assertEqual((row["size"], row["pack"]), (4.0, 1))
        if row["unit_price"] is not None:
            self.assertAlmostEqual(row["unit_price"], 10.79 / 4, places=3)

    def test_a_real_pack_of_counts_is_still_a_pack(self):
        row, _ = N.normalize(raw(1, "Brand Facial Tissues, 120 Count, 4 Pack", 6.0, TRASH, size="4 Pack"), DEPT["Household Essentials"], CFG)
        self.assertEqual((row["size"], row["pack"]), (120.0, 4))

    def test_a_carried_row_is_read_again(self):
        r = carried(21435173238, "Unique Bargains 4-Pack Microfiber Absorbent Cleaning Cloths, 12\" x 12\", Dog Letters Pattern A", 10.79,
                    "Household Essentials", TRASH, size=4.0, unit="ct", pack=4, base_qty=4.0, base_unit="ct", unit_price=0.6744,
                    flags=["carried_over"])
        self.assertTrue(P.reread_restated_count(r))
        self.assertEqual(r["pack"], 1)
        self.assertAlmostEqual(r["unit_price"], 10.79 / 4, places=3)
        self.assertEqual(r["price"], 10.79)
        self.assertFalse(P.reread_restated_count(r), "once")

    def test_a_carried_row_the_build_decided_or_withheld_is_left(self):
        for extra in (["pack_resolved"], ["price_withheld"]):
            r = carried(1, "Brand Hand Towel Set of 6, Gold", 26.0, "Home", TOWELS, size=6.0, unit="ct", pack=6, base_qty=6.0,
                        base_unit="ct", flags=["carried_over"] + extra)
            self.assertFalse(P.reread_restated_count(r), extra)
            self.assertEqual(r["pack"], 6)


class TheWrapperInOtherWords(unittest.TestCase):
    """'(2 pack) (Pack of 2) Glad ... 34 Count' at $9.27 is two boxes: the unit said a pack of two at the price of one."""

    GLAD = "Glad OdorShield Small Drawstring Trash Bags - Febreze Beachside Breeze - 4 Gallon - 34 Count"

    def test_pack_listing_strips_the_repeat(self):
        self.assertEqual(N.pack_listing("(2 pack) (Pack of 2) " + self.GLAD), (self.GLAD, 2))
        self.assertEqual(N.pack_listing("(3 pack) (Pack of 3) Hero Scent Stripes Small Flap Tie Garbage Bags, Lemon Citrus, 4 Gallon, "
                                        "48 Count")[1], 3)

    def test_another_count_or_no_wrapper_is_left(self):
        self.assertEqual(N.pack_listing("(2 pack) (Pack of 6) Brand Soap, 4 oz"), ("(Pack of 6) Brand Soap, 4 oz", 2))
        self.assertEqual(N.pack_listing("(Pack of 2) " + self.GLAD), ("(Pack of 2) " + self.GLAD, None))
        self.assertEqual(N.pack_listing("(2 pack) Brand Soap, 4 oz (Pack of 2)"), ("Brand Soap, 4 oz (Pack of 2)", 2))

    def test_a_crawled_bundle_is_one_box_at_half_the_price(self):
        row, why = N.normalize(raw(500489584, "(2 pack) (Pack of 2) " + self.GLAD, 9.27, TRASH, brand="Glad", upc=None),
                               DEPT["Household Essentials"], CFG)
        self.assertIsNone(why)
        self.assertEqual((row["name"], row["size"], row["unit"], row["pack"]), (self.GLAD, 34.0, "ct", 1))
        self.assertEqual((row["price"], row["listing_price"], row["listing_pack"]), (4.63, 9.27, 2))

    def test_a_carried_unit_is_read_again(self):
        r = carried(500489584, "(Pack of 2) " + self.GLAD, 4.63, "Household Essentials", TRASH, size=34.0, unit="ct", pack=2,
                    base_qty=34.0, base_unit="ct", flags=["pack_listing", "carried_over"], listing_price=9.27, listing_pack=2)
        self.assertTrue(P.reread_restated_count(r))
        self.assertEqual((r["name"], r["pack"], r["price"]), (self.GLAD, 1, 4.63))
        self.assertFalse(P.reread_restated_count(r), "once")

    def test_a_unit_that_states_a_pack_of_its_own_waits_for_its_crawl(self):
        name = "(Pack of 2) Irish Spring Original, Deodorant Bar Soap, 3.7 Ounce, 8 Bar Pack"
        r = carried(236818866, name, 3.97, "Personal Care", "Home Page/Personal Care/Bath & Body/Bar Soap", size=3.7, unit="oz",
                    pack=2, base_qty=3.7, base_unit="oz", unit_price=0.5365, flags=["pack_listing", "carried_over"],
                    listing_price=7.94, listing_pack=2)
        self.assertFalse(P.reread_restated_count(r))
        self.assertEqual((r["name"], r["pack"]), (name, 2))
        row, _ = N.normalize(raw(236818866, "(2 pack) " + name, 7.94, r["path"], brand="Irish Spring"), DEPT["Personal Care"], CFG)
        self.assertEqual((row["name"], row["size"], row["pack"], row["price"]), (name[len("(Pack of 2) "):], 3.7, 8, 3.97))

    def test_a_unit_whose_pack_is_not_the_wrappers_is_left(self):
        r = carried(1, "(Pack of 3) Brand Tea Bags, 20 Ct", 5.0, "Food", "Home Page/Food/Beverages/Tea", size=20.0, unit="ct", pack=3,
                    base_qty=20.0, base_unit="ct", flags=["pack_listing", "carried_over"], listing_price=30.0, listing_pack=6)
        self.assertFalse(P.reread_restated_count(r))
        self.assertEqual(r["pack"], 3)


if __name__ == "__main__":
    unittest.main()
