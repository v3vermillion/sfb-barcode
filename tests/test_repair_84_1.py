"""Issue #84 ([review-junk], price list 20261225-202626-refresh: Toys): the rows the sample review listed, with their
real names, brands and paths, against the rules that let them in (docs/DECISIONS.md 2026-12-26, "Seller listings the
feed returns as Walmart's own"). Every case fails on the rules before the fix."""
import json, unittest
from pathlib import Path

from crawler import classify as C, normalize as N, process as P

CFG = json.loads((Path(__file__).resolve().parent.parent / "data" / "categories.json").read_text())
DEPT = {d["name"]: d for d in CFG["departments"]}
ALL = "Home Page/Toys/All Toys & Games"
BIKES = "Home Page/Toys/Bikes/Bike Accessories/Bike Bags & Carriers"
UPC = "00190052547049"


def row(i, name, brand, dept="Toys", path=ALL, **kw):
    r = {"id": i, "name": name, "brand": brand, "size": None, "unit": None, "pack": 1, "base_qty": None, "base_unit": None,
         "price": 19.99, "unit_price": None, "dept": dept, "path": path, "size_src": "name", "upc": UPC,
         "flags": ["no_size"], "stock": "Not available", "online": False}
    r.update(kw)
    return r


def listed(rows):
    return {r["id"]: r for r in rows}


class SellerListings(unittest.TestCase):
    """127 of the alert's 169 rows: a marketplace seller's listing with no offer left, which the feed returns with
    `marketplace` false and no seller. One title, word for word, under several shop names."""

    PANNIER = "Bike Back Rear Bag Pannier Rack Bicycle Seat Post Frame Carrier Holder"          # 3 of the alert's rows
    BOARD = "CNMODLE Children Kids Learning Drawing Practice Handwriting Board Height Adjustable Floor Stand"

    def test_one_title_under_three_shop_names_is_a_seller_listing(self):
        rows = listed([row(718228673, self.PANNIER, "Holley", path=BIKES), row(825415239, self.PANNIER, "FEELFW", path=BIKES),
                       row(880593371, self.PANNIER, "Sunrain", path=BIKES), row(880593372, self.PANNIER, "Generic", path=BIKES),
                       row(1, "Melissa & Doug Wooden Building Blocks Set, 100 Blocks", "Melissa & Doug")])
        gone = P.seller_listings(rows)
        self.assertEqual(sorted(i for i, _ in gone), [718228673, 825415239, 880593371, 880593372])
        self.assertEqual({d for _, d in gone}, {"Toys"})
        self.assertEqual(list(rows), [1])

    def test_two_names_are_not_enough(self):
        # a maker and its distributor list one product ("Dc Comics Vs Basic Warrior Assortment" by Mattel and Versus)
        rows = listed([row(1, "Dc Comics Vs Basic Warrior Assortment Figure", "Mattel"),
                       row(2, "Dc Comics Vs Basic Warrior Assortment Figure", "Versus")])
        self.assertEqual(P.seller_listings(rows), [])

    def test_a_title_that_names_one_of_its_brands_belongs_to_that_brand(self):
        t = "My Life As Doll Clothing Set Pink"
        rows = listed([row(1, t, "My Life As"), row(2, t, "Funrise"), row(3, t, "Walmart"), row(4, t, "Online"), row(5, t, "Toyco")])
        self.assertEqual(P.seller_listings(rows), [])
        t = "Hot Wheels Monster Trucks 1:64 Scale Toy Truck"
        rows = listed([row(1, t, "Hot Wheels"), row(2, t, "Mattel"), row(3, t, "Fisher-Price"), row(4, t, "Toyco")])
        self.assertEqual(P.seller_listings(rows), [])

    def test_no_brand_and_short_titles_and_placeholders_are_not_read(self):
        short = "Assorted Doll Clothing"
        rows = listed([row(1, short, "Aaa"), row(2, short, "Bbb"), row(3, short, "Ccc"),
                       row(4, self.PANNIER, "Generic"), row(5, self.PANNIER, "Unbranded"), row(6, self.PANNIER, None),
                       row(7, self.PANNIER, "Great Value"), row(8, self.PANNIER, "Holley")])
        self.assertEqual(P.seller_listings(rows), [])
        rows = listed([row(i, self.PANNIER, b, flags=["no_size", "placeholder"]) for i, b in enumerate(("Holley", "FEELFW", "Sunrain"))])
        self.assertEqual(P.seller_listings(rows), [])

    def test_what_is_sold_today_and_other_departments_stay(self):
        rows = listed([row(1, self.PANNIER, "Holley"), row(2, self.PANNIER, "FEELFW"), row(3, self.PANNIER, "Sunrain", online=True),
                       row(4, self.PANNIER, "Keep", flags=["no_size", "store_price"]),
                       row(5, self.PANNIER, "Toray", dept="Home", path="Home Page/Home/Storage & Organization")])
        self.assertEqual(sorted(i for i, _ in P.seller_listings(rows)), [1, 2])
        self.assertEqual(sorted(rows), [3, 4, 5])
        # ... and a department outside SELLER_DEPTS is not read as evidence either
        rows = listed([row(i, self.PANNIER, b, dept="Home") for i, b in enumerate(("Holley", "FEELFW", "Sunrain"))])
        self.assertEqual(P.seller_listings(rows), [])

    def shop(self, name, titles):
        """A shop's name on `titles` copied titles, each also under two other shop names."""
        out = []
        for k in range(titles):
            t = f"Remote Control Quadcopter Spare Propeller Blade Set Number {k}"
            out += [row(1000 + 10 * k + j, t, b) for j, b in enumerate((name, "Dodomore", "OUTAD"))]
        return out

    def test_a_shop_name_takes_its_other_listings_with_it(self):
        own = "Sunrain 2.5m Dual Line Parafoil Kite Outdoor Beach Toy"
        rows = listed(self.shop("Sunrain", P.SELLER_SHOP_MIN) + [
            row(1, "Comfortable Bicycle Cycling Road Saddle MTB Sport Hollow Bike Saddle Seat", "Sunrain"),       # the alert's 479923960
            row(2, own, "Sunrain"), row(3, "Bicycle Crank Wheel Puller Mountain Crank Puller Pedal Removal Repair Tool", "Sunrain", online=True),
            row(4, "2017 New SolarStorm 5000 Lumen LED Bicycle Front Light Bike Headlamp Headlight", "Generic"),
            row(5, "Ceaco Thomas Kinkade Disney Dreams Jigsaw Puzzle 750 Pieces", "Ceaco")])
        gone = {i for i, _ in P.seller_listings(rows)}
        self.assertIn(1, gone)
        self.assertEqual(sorted(i for i in rows if i < 1000), [2, 3, 4, 5])
        self.assertEqual([i for i in rows if i >= 1000], [])

    def test_a_brand_with_a_few_copied_titles_is_no_shop(self):
        rows = listed(self.shop("Funko", P.SELLER_SHOP_MIN - 1)
                      + [row(1, "Pop! Animation Vinyl Figure Collectible Number 55", "Funko")])
        P.seller_listings(rows)
        self.assertIn(1, rows)
        # ... nor one whose copied titles are a small part of what it lists
        many = [row(5000 + k, f"Collectible Vinyl Figure Animation Series Number {k}", "Funko") for k in range(100)]
        rows = listed(self.shop("Funko", P.SELLER_SHOP_MIN) + many)
        P.seller_listings(rows)
        self.assertEqual(sum(1 for i in rows if i >= 5000), 100)
        # ... nor Walmart itself or a store brand, however many
        rows = listed(self.shop("Walmart", 30) + [row(1, "My Life As Doll Clothing Set Assorted Styles", "Walmart")])
        P.seller_listings(rows)
        self.assertIn(1, rows)


class VehicleParts(unittest.TestCase):
    """15 of the alert's rows: parts catalogue listings under Toys / All Toys & Games."""

    ALERT = [
        "Dorman 925-612 Tailgate Molding, 1999-2004 Ford F-250, F-350, F-450, F-550 Super Duty, Gray",
        "TrailFX WSP001KIT Nerf Bar Step Pad for 3 Inch Round Bars, 5 Pin Mount with Clips",
        "Blue OX B1B-2931182 Tower Base Plate",
        "Dorman 926-589 Antenna Base Cover, Select 2004-2010 Toyota Sienna, Black",
        "TERREPOWER formerly BBB Industries 99-17308B Reman Caliper w/installation Hardware",
        "Extreme Max 5001.5781 Powder-Coated Steel Trailer Step - 5\" x 9\"",
        "LKQ FO1250138 Fender Splash Shield",
        "Metra 44-US71 Aftermarket Top Mount Antenna for Universal Applications, 4-Hole",
        "Windshield Trim New Polished Slotted Windshield Trim For 1996-2013 Harley-Davidson Motorcycle",
        "Liland IFP02A Engine Oil Pan for Select 1983-1996 Ford F-Series, Bronco, and Econoline",
        "Enginetech C87526-STD Engine Premium Piston Ring Complete Set",
        "Addictive Desert Designs AC11040NA0 Bed Side Molle Panels",
        "Fairchild Industries KF1007A Glass Run Channel Kit",
    ]

    def test_the_rows_of_the_alert_are_auto_parts(self):
        for name in self.ALERT:
            self.assertEqual(C.exclusion(name, "Brand", ALL, "Toys", UPC, 40.0), "auto_part", name)

    def test_more_of_the_same_aisle(self):
        for name in ("Westin 1994-2002 Dodge Ram Wade Front Cap - Black", "MBRP 2007-2009 Jeep Wrangler JK Windsheild Light Bracket",
                     "Dorman Autograde Splash Shield Hardware", "Omix-Ada Upper Inner Tailgate Hinge Cover - 11218.06"):
            self.assertEqual(C.exclusion(name, "Brand", ALL, "Toys", UPC, 40.0), "auto_part", name)

    def test_toys_and_models_stay(self):
        for name in ("AMT 1967-1969 Chevrolet Camaro Model Kit Skill Level 2", "Maisto 1:18 Scale 2015-2017 Ford Mustang GT Diecast",
                     "Hot Wheels 1967-1969 Chevy Camaro Toy Car", "New Bright RC 1:14 Scale Ford Raptor Truck",
                     "Hasbro Operation Game Classic", "Little Tikes Cozy Coupe Trailer", "Playmobil Fire Engine with Ladder",
                     "Beautiful by Drew Barrymore 5.3 qt Stand Mixer, Rose, with Flat Beater, Dough Hook, Balloon Whisk and Splash Shield",
                     "Genuine Joe Splash Shield Mop Bucket/wringer - 26 Quart - Plastic - Red - 1 Each"):
            self.assertIsNone(C.exclusion(name, "Brand", ALL, "Toys", UPC, 40.0), name)

    def test_a_carried_row_leaves_at_the_next_build(self):
        r = row(307812388, "LKQ FO1250138 Fender Splash Shield", "LKQ Corporation", price=57.36, flags=["no_size", "carried_over"])
        self.assertEqual(P.rejudge_carried(r, DEPT["Toys"], CFG), "auto_part")


class NotToys(unittest.TestCase):
    def test_lab_coats_are_apparel(self):
        for name in ("NCAA Southeastern - Short White Labcoat", "Gelscrubs Unisex NCAA UCLA Bruins Short Labcoat",
                     "Rocket Scientist Lab Coat, Size 6/8"):
            self.assertEqual(C.exclusion(name, None, "Home Page/Toys/All Toys", "Toys", UPC, 21.05), "apparel", name)
        name = "Little Medical School - Pediatrician Kit with a Cloth Lab Coat"
        self.assertIsNone(C.exclusion(name, "Little Medical School", "Home Page/Toys/Pretend Play/Play Medical Toys", "Toys", UPC, 38.5))

    def test_video_games_are_media(self):
        for name, brand in (("Ener-G Dance Squad (Nintendo DS)", "Ubisoft"), ("CANCEL/DROP Rebel Street Racing: London PlayStation", "Crave"),
                            ("Lego: The Hobbit (xbox 360)", "Microsoft"), ("Yggdra Union (PSP) - Pre-Owned", "Atlus"),
                            ("The Crew 2 (XBOX ONE)", None), ("Lego Worlds (Nintendo Switch)", "LEGO")):
            self.assertEqual(C.exclusion(name, brand, ALL, "Toys", UPC, 13.0), "media", name)

    def test_what_is_played_with_beside_a_game_stays(self):
        for name in ("PowerA Enhanced Wired Controller for Nintendo Switch", "Amiibo: The Kirby Series - Meta Knight for Nintendo Wii U",
                     "Skylanders Single Character Wave 2 Assortment (Wii)", "Sakar Wii Cars 2 Inflatable Car (Wii)",
                     "Nintendo Switch Carrying Case, Mario Red"):
            self.assertIsNone(C.exclusion(name, "Brand", ALL, "Toys", UPC, 13.0), name)

    def test_stress_test_listings_are_test_listings(self):
        for name in ("DummyStressTest2021T10", "DummyStressTestConfigBundle4", "DummyStressTestInflexKit1"):
            self.assertEqual(C.placeholder_kind(name, "Yamaha", 78.0), "test", name)
            self.assertEqual(N.normalize({"itemId": 12517213955, "name": name, "brandName": name, "salePrice": 78.0, "marketplace": False,
                                          "stock": "Available", "categoryPath": "Home Page/Toys/Novelty Toys/Sensory Toys",
                                          "upc": UPC}, DEPT["Toys"], CFG), (None, "test_listing"), name)

    def test_names_that_name_nothing(self):
        for name, brand in (("retail", "rain"), ("11", "Generic"), ("0", "LESHP"), ("2683", "Sun Traders"),
                            ("CANCEL/DROP Sing Along Microphone", "Crave")):
            self.assertEqual(C.placeholder_kind(name, brand, 12.15), "generic", name)
        for name in ("Retail Therapy Party Game", "Uno", "7 Wonders Board Game", "1000 Piece Jigsaw Puzzle", "Cancel Culture Card Game"):
            self.assertIsNone(C.placeholder_kind(name, "Brand", 12.15), name)

    def test_a_carried_placeholder_is_flagged_in_place(self):
        r = row(564604881, "retail", "rain", price=61.3, flags=["no_size", "carried_over"])
        self.assertIsNone(P.rejudge_carried(r, DEPT["Toys"], CFG))
        self.assertIn("placeholder", r["flags"])


class LoadRatings(unittest.TestCase):
    def test_a_capacity_in_kilograms_is_not_the_size(self):
        for name in ("Bike Storage Wall Mounted Rack Stand Hook Hanger Holder Capacity Up To 30kg",
                     "Wall Shelf Bracket, Holds 20 kg", "Folding Step Stool 150kg Capacity"):
            self.assertEqual(N.parse_quantity(name), (None, None, None), name)
        self.assertEqual(N.parse_quantity("Basmati Rice, 5 kg Bag"), (5.0, "kg", None))


if __name__ == "__main__":
    unittest.main()
