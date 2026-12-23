"""Issue #77 ([review-junk], price list 20261223-045243-refresh, Pets): the rows the sample review listed, with their
real names and prices, against the rules that let them in (docs/DECISIONS.md 2026-12-23, "Pack and price that disagree").
Every case fails on the rules before the fix."""
import json, unittest
from pathlib import Path

from crawler import classify as C, normalize as N, process as P

CFG = json.loads((Path(__file__).resolve().parent.parent / "data" / "categories.json").read_text())
PETS = next(d for d in CFG["departments"] if d["name"] == "Pets")
WET_DOG = "Home Page/Pets/Dogs/Dog Food/Wet Dog Food"
WET_CAT = "Home Page/Pets/Cats/Cat Food/Wet Cat Food"


def raw(i, name, price, path=WET_DOG, **kw):
    it = {"itemId": i, "name": name, "brandName": kw.pop("brand", "Brand"), "salePrice": price, "marketplace": False,
          "stock": "Available", "categoryPath": path, "upc": kw.pop("upc", None)}
    it.update(kw)
    return it


def unit(i, name, price, size, pack, n, path=WET_DOG, **kw):
    """One unit of a "(n pack)" bundle listing as normalize() leaves it."""
    r = {"id": i, "name": name, "brand": "Brand", "size": size, "unit": "oz", "pack": pack, "base_qty": size, "base_unit": "oz",
         "price": price, "unit_price": round(price / (size * pack), 4), "dept": "Pets", "path": path, "size_src": "name",
         "flags": ["pack_listing"], "listing_price": round(price * n, 2), "listing_pack": n, "stock": "Not available"}
    r.update(kw)
    return r


def shelf(path=WET_DOG, per_oz=0.30, n=60):
    """Comparable rows: single cans around `per_oz` an ounce."""
    return [{"id": 10_000 + i, "name": f"Brand Stew {i}, 13 oz Can", "size": 13.0, "unit": "oz", "pack": 1, "base_qty": 13.0,
             "base_unit": "oz", "price": round(13 * per_oz * (0.8 + 0.4 * i / n), 2),
             "unit_price": round(per_oz * (0.8 + 0.4 * i / n), 4), "dept": "Pets", "path": path, "flags": []} for i in range(n)]


class CountBeforeTheSize(unittest.TestCase):
    """'(12) 3.5 oz. Trays' is twelve trays: the row said one 3.5 oz tray at the price of twelve."""

    def test_the_names_of_the_alert(self):
        for name, want in [
            ("CESAR HOME DELIGHTS Wet Dog Food Turkey & Pot Roast Variety Pack, (12) 3.5 oz. Trays", (3.5, "oz", 12)),
            ("Purina ONE Grain-Free Classic Pate Beef Recipe Wet Cat Food - (24) 3 oz. Pull-Top Cans", (3.0, "oz", 24)),
            ("Nutro Crunchy Dog Treats Variety Pack with Five Flavors, (5) 10-Oz Bags", (10.0, "oz", 5)),
            ("Cesar Loaf & Topper In Sauce Rosemary Chicken And Vegetables, (24) 3.5 Oz. Easy Peel Trays", (3.5, "oz", 24)),
        ]:
            self.assertEqual(N.parse_quantity(name, extended=False), want, name)

    def test_a_number_in_parentheses_that_counts_nothing_is_left(self):
        self.assertEqual(N.parse_quantity("Giorgio Armani Luminous Silk Perfect Glow Flawless Foundation Shade (6) 1 OZ")[2], None)
        self.assertEqual(N.parse_quantity("Summer Eau De Toilette Spray (2014) 3.4 oz For Men")[2], None)
        self.assertEqual(N.parse_quantity("Redken Pro-Oxide 20 Vol (6) 33.8 oz")[2], None)
        self.assertEqual(N.parse_quantity("Ninja Blender, (2) 20-Oz Dishwasher-Safe To-Go Cups")[2], None)

    def test_a_crawled_bundle_of_twelve_tray_packs(self):
        row, why = N.normalize(raw(329681176, "(3 pack) CESAR HOME DELIGHTS Wet Dog Food Chicken & Vegetables and Beef Stew "
                                   "Variety Pack, (12) 3.5 oz. Trays", 50.94, brand="Cesar"), PETS, CFG)
        self.assertIsNone(why)
        self.assertEqual((row["price"], row["size"], row["pack"]), (16.98, 3.5, 12))
        self.assertAlmostEqual(row["unit_price"], 16.98 / 42, places=3)

    def test_a_carried_row_is_read_again(self):
        r = unit(931868111, "CESAR HOME DELIGHTS Wet Dog Food Turkey & Pot Roast Variety Pack, (12) 3.5 oz. Trays", 16.96, 3.5, 1, 3,
                 unit_price=None, flags=["pack_listing", "unit_price_suspect", "carried_over"])
        self.assertTrue(P.reread_stated_pack(r))
        self.assertEqual(r["pack"], 12)
        self.assertAlmostEqual(r["unit_price"], 16.96 / 42, places=3)
        self.assertNotIn("unit_price_suspect", r["flags"])
        self.assertFalse(P.reread_stated_pack(r), "once")

    def test_a_carried_row_the_build_decided_or_withheld_is_left(self):
        name = "Greenies Original Flavor Adult Natural Dental Dog Treats Teenie Size, (4) 18-oz Packs"
        for extra in (["pack_resolved"], ["price_withheld"]):
            r = unit(1, name, 23.98, 18.0, 1, 2, flags=["pack_listing", "carried_over"] + extra)
            self.assertFalse(P.reread_stated_pack(r))
            self.assertEqual(r["pack"], 1)
        r = unit(2, name, 23.98, 18.0, 1, 2, size_src="size_field")
        self.assertFalse(P.reread_stated_pack(r))


class TheWrapperRestatesTheCount(unittest.TestCase):
    """'(12 pack) Halo ... 5.5-Ounce Can (Pack of 12)' at $31.68: the row said a pack of 12 for $2.64."""

    def settle(self, *rows):
        rows = list(rows)
        n = P.settle_pack_listings(rows + shelf() + shelf(WET_CAT, 0.36), 50)
        return n, rows

    def test_the_rows_of_the_alert_are_one_piece(self):
        n, rows = self.settle(
            unit(557366124, "Halo Vegan Natural Wet Dog Food, Garden of Vegan Recipe, 5.5-Ounce Can (Pack of 12)", 2.64, 5.5, 12, 12),
            unit(780644441, "Halo Natural Wet Dog Food, Chicken Recipe, 5.5-Ounce Can (Pack of 12)", 1.99, 5.5, 12, 12),
            unit(404649233, "Sheba Perfect Portions Pate` in Natural Juices Signature Seafood Entree` Wet Cat Food Tray"
                            "(6-Pack 2.6 Ounce Each Tray)", 0.94, 2.6, 6, 24, path=WET_CAT))
        self.assertEqual(n, 3)
        for r in rows:
            self.assertEqual(r["pack"], 1, r["name"])
            self.assertIn("pack_resolved", r["flags"])
            self.assertAlmostEqual(r["unit_price"], r["price"] / r["size"], places=3)
        self.assertEqual((rows[0]["price"], rows[0]["listing_price"], rows[0]["listing_pack"]), (2.64, 31.68, 12), "the price stays")

    def test_a_row_once_flagged_as_an_outlier_gets_its_unit_price_back(self):
        n, rows = self.settle(unit(1, "Halo Natural Wet Dog Food, Turkey Recipe, 5.5-Ounce Can (Pack of 12)", 2.23, 5.5, 12, 12,
                                   unit_price=None, flags=["pack_listing", "unit_price_suspect", "carried_over"]))
        self.assertEqual((n, rows[0]["pack"]), (1, 1))
        self.assertAlmostEqual(rows[0]["unit_price"], 2.23 / 5.5, places=3)
        self.assertNotIn("unit_price_suspect", rows[0]["flags"])

    def test_a_bundle_of_real_packs_stays_a_pack(self):
        # four 4-packs for $8.71 is $2.18 a 4-pack: priced like the shelf as a pack, so the wrapper multiplied
        n, rows = self.settle(unit(1, "Brand Stew Cups, 13 oz, 4 Pack", 14.5, 13.0, 4, 4))
        self.assertEqual((n, rows[0]["pack"]), (0, 4))
        self.assertNotIn("pack_resolved", rows[0]["flags"])

    def test_what_the_price_cannot_decide_is_left(self):
        n, rows = self.settle(
            unit(1, "Brand Stew, 13 oz (Pack of 12)", 0.24, 13.0, 12, 12),                  # far too cheap as one can as well
            unit(2, "Brand Stew, 13 oz (Pack of 12)", 3.9, 13.0, 12, 12, flags=["pack_listing", "price_withheld"]),
            unit(3, "Brand Stew, 13 oz (Pack of 5)", 3.9, 13.0, 5, 12),                      # 12 is no multiple of 5
            unit(4, "Brand Stew, 13 oz (Pack of 12)", 3.9, 13.0, 12, 12, flags=[]),          # no bundle listing
            unit(5, "Brand Stew, 13 oz (Pack of 12)", 3.9, 13.0, 12, 12, unit_price=None),   # no per-unit price by rule (durable)
            unit(6, "Brand Stew, 13 oz (Pack of 12)", 3.9, 13.0, 12, 12, unit="fl oz", base_unit="fl oz"))       # nothing comparable
        self.assertEqual(n, 0)
        self.assertEqual([r["pack"] for r in rows], [12, 12, 5, 12, 12, 12])

    def test_the_second_run_changes_nothing(self):
        rows = [unit(1, "Halo Natural Wet Dog Food, Chicken Recipe, 5.5-Ounce Can (Pack of 12)", 1.99, 5.5, 12, 12)] + shelf()
        self.assertEqual(P.settle_pack_listings(rows, 50), 1)
        before = json.dumps(rows, sort_keys=True)
        self.assertEqual(P.settle_pack_listings(rows, 50), 0)
        self.assertEqual(json.dumps(rows, sort_keys=True), before)


class AFractionIsASize(unittest.TestCase):
    def test_three_quarters_of_a_fluid_ounce_is_no_pack_of_three(self):
        self.assertEqual(N.parse_quantity("Kordon Rapid-Cure Ich Disease Treatment, 3/4 fl oz"), (0.75, "fl oz", None))
        self.assertEqual(N.pack_options("Kordon Rapid-Cure Ich Disease Treatment, 3/4 fl oz"), [1])
        self.assertEqual(N.pack_options("Spice Blend, 1 1/2 oz"), [1])

    def test_a_case_code_is_still_a_candidate(self):
        self.assertIn(15, N.pack_options("Juice Drink 15/12oz"))
        self.assertIn(6, N.pack_options("Soda 6/16fo"))


class NotPetGoods(unittest.TestCase):
    def test_car_parts_filed_under_pets(self):
        for name, path in [
            ("Rein Cooling Hose Fits select: 2011-2013 BMW X5, 2012 BMW 650", "Home Page/Pets/Horses/All Horse Supplies"),
            ("Rein Automotive HWB0009 OE Quality Wheel Lug Bolt", "Home Page/Pets/Horses/All Horse Supplies"),
            ("Genuine SKP Engine Water Pump", "Home Page/Pets/Fish Supplies/All Fish Tanks and Supplies"),
            ("Rein ESK0213 OE Quality Oil Pan Kit Fits select: 2013-2016 Nissan Sentra, 2012-2018 Nissan Versa", "Home Page/Pets/Horses"),
        ]:
            self.assertEqual(C.exclusion(name, "Rein Automotive", path, "Pets", None, 40.0), "auto_part", name)
            self.assertEqual(N.normalize(raw(1, name, 40.0, path=path, upc="00843266067307"), PETS, CFG), (None, "auto_part"))

    def test_pet_goods_with_a_pump_or_a_fit_stay(self):
        for name in ("Tetra Whisper Aquarium Water Pump, 10 Gallon", "Aqueon QuietFlow Submersible Aquarium Pump",
                     "PetSafe Easy Walk Harness, Fits Large Dogs", "Kurgo Dog Seat Cover, Fits Most Cars"):
            self.assertIsNone(C.exclusion(name, "Brand", "Home Page/Pets/Fish Supplies", "Pets", None, 20.0), name)

    def test_a_carried_car_part_leaves_the_list(self):
        r = {"id": 475026210, "upc": "00888544083495", "name": "Rein Cooling Hose Fits select: 2011-2013 BMW X5, 2012 BMW 650",
             "brand": "Rein Automotive", "price": 76.77, "dept": "Pets", "path": "Home Page/Pets/Horses/All Horse Supplies",
             "flags": ["no_size", "carried_over"]}
        self.assertEqual(P.rejudge_carried(r, PETS, CFG), "auto_part")


class DiscontinuedPerVendor(unittest.TestCase):
    def test_the_name_identifies_no_product(self):
        for name in ("Discontinued Per Vendor's Request", "Discontinued Per Vendor", "Discontinued per vendor.",
                     "discontinued per vendor, 1/21/16"):
            self.assertEqual(C.placeholder_kind(name, "Smart Pet Love", 10.09), "generic", name)

    def test_a_product_with_the_marker_is_a_product(self):
        self.assertIsNone(C.placeholder_kind("Discontinued per Vendor 1/24 scale Audi R8", "Maisto", 12.0))

    def test_a_carried_row_becomes_a_barcode_only_row(self):
        r = {"id": 52639467, "upc": "00656402502330", "name": "Discontinued Per Vendor's Request", "brand": "Smart Pet Love",
             "price": 10.09, "dept": "Pets", "path": "Home Page/Pets/Pet Blankets", "flags": ["no_size", "discontinued", "carried_over"]}
        self.assertIsNone(P.rejudge_carried(r, PETS, CFG))
        self.assertIn("placeholder", r["flags"])
        r = dict(r, upc=None, flags=["no_size"])
        self.assertEqual(P.rejudge_carried(r, PETS, CFG), "placeholder_no_barcode")


if __name__ == "__main__":
    unittest.main()
