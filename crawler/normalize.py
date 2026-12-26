"""Turn a raw Walmart item into a clean, searchable, priced row — or reject it with a reason.

Rules are deterministic and unit-tested (tests/test_normalize.py). Product name is the primary
source for size and pack because Walmart's `size` field is often wrong ("Each", "2", wrong oz).
"""
import re

from . import classify

UNIT_ALIASES = {
    "fl oz": "fl oz", "fl. oz": "fl oz", "fl.oz": "fl oz", "floz": "fl oz", "fluid ounce": "fl oz", "fluid ounces": "fl oz",
    "oz": "oz", "ounce": "oz", "ounces": "oz", "lb": "lb", "lbs": "lb", "pound": "lb", "pounds": "lb",
    "g": "g", "gram": "g", "grams": "g", "kg": "kg", "kilogram": "kg", "kilograms": "kg",
    "ml": "ml", "milliliter": "ml", "milliliters": "ml", "l": "l", "liter": "l", "liters": "l", "litre": "l", "litres": "l",
    "gal": "gal", "gallon": "gal", "gallons": "gal", "qt": "qt", "quart": "qt", "quarts": "qt", "pt": "pt", "pint": "pt", "pints": "pt",
    # abbreviations Walmart's truncated feed names use: "16.9 Fo", "22 Fz", "104 Gm", "150 grs", "1.5 Lt"
    "fz": "fl oz", "fo": "fl oz", "gm": "g", "gms": "g", "gr": "g", "grs": "g", "lt": "l", "ltr": "l", "ltrs": "l",
}
# convert to base: weight -> oz, volume -> fl oz
TO_BASE = {"oz": ("oz", 1), "lb": ("oz", 16), "g": ("oz", 0.035274), "kg": ("oz", 35.274),
           "fl oz": ("fl oz", 1), "ml": ("fl oz", 0.033814), "l": ("fl oz", 33.814), "gal": ("fl oz", 128),
           "qt": ("fl oz", 32), "pt": ("fl oz", 16), "ct": ("ct", 1)}

_UNIT_RX = (r"(fl\.?\s?oz|fluid\s+ounces?|fz|fo|ounces?|oz|lbs?|pounds?|kilograms?|kg|grams?|gms?|grs?|g|milliliters?|ml|"
            r"liters?|litres?|ltrs?|lt|l|gallons?|gal|quarts?|qt|pints?|pt)")
QTY = re.compile(r"(?<![\w.])(?<![a-z]-)(\d+(?:\.\d+)?|\.\d+)\s*-?\s*" + _UNIT_RX + r"(?![a-z])", re.I)   # not "FC-600L"
# a proper fraction of a unit: "1/2 oz", "1 1/2oz", "3/4 LT" (only halves, thirds, quarters and eighths: "6/16fo" is a pack)
FRACTION = re.compile(r"(?<![\w./])(?:(\d+)[\s-]+)?([1-7])/([2348])(?=\s*-?\s*" + _UNIT_RX + r"(?![a-z]))", re.I)
# a vulgar fraction, alone or behind a whole number: "½ oz", "2½ oz packs", "3½ Gallon" (audit F-WU03-011, 2026-10-21:
# they were not read, so the size was missing or came from a bare "Gallon"). NFKD would turn "1½" into "11⁄2"
VULGAR = re.compile(r"(?<![\w.])(?:(\d+)\s?)?([½¼¾⅓⅔⅛⅜⅝⅞])")
VULGAR_VALUE = {"½": 0.5, "¼": 0.25, "¾": 0.75, "⅓": 0.333, "⅔": 0.667, "⅛": 0.125, "⅜": 0.375, "⅝": 0.625, "⅞": 0.875}
MULTI = re.compile(r"(?<![\w.])(\d+)\s*(?:x|-|×)\s*(\d+(?:\.\d+)?)\s*-?\s*" + _UNIT_RX + r"(?![a-z])", re.I)
PACK = [
    re.compile(r"\((\d+)\s*(?:-\s*)?(?:pack|pk|count|ct)\)", re.I),
    re.compile(r"(?<![\w.])(\d+)\s*-?\s*(?:pack|pk|packs)\b", re.I),
    re.compile(r"\b(?:pack|case|box|set)\s+of\s+(\d+)\b", re.I),
    # a count in parentheses before the size of the containers it counts: "(12) 3.5 oz. Trays", "- (24) 5.5 oz. Cans",
    # "(5) 10-Oz Bags" (2026-12-23, issue #77: read as one tray at the price of twelve). Only before a plural container:
    # "Foundation Shade (6) 1 OZ" is a shade, "Spray (2014) 3.4 oz" a year
    re.compile(r"\((\d{1,3})\)\s*\d+(?:\.\d+)?\s*-?\s*" + _UNIT_RX + r"\.?\s+(?:[a-z-]+\s+){0,2}(?:cans|trays|pouches|bags|"
               r"bottles|canisters|packs|tubs|boxes|jars|cartons|tubes|bars|packets|sticks)\b", re.I),
]
COUNT_BEFORE_SIZE = PACK[-1]
COUNT = re.compile(r"(?<![\w.])(\d+)\s*-?\s*(?:count|ct|cnt)\b\.?", re.I)
# extended counts, used only when neither the name nor the size field states a weight or volume:
# "20 Tea Bags", "12 Bars", "40 K-Cup Pods", "100 Each", "42 pc", "18 Packets", "24 Stems"
COUNT_EXT = re.compile(r"(?<![\w.])(\d+)\s*-?\s*(?:count|ct|cnt|ea|each|pcs?|pieces?|(?:tea\s+)?bags?|teabags|bg|bars?|"
                       r"(?:k-?cup\s+)?pods?|k-?cups?|capsules?|packets?|sticks?|sachets?|pouches|bottles?|cans|"
                       r"servings?|svgs|sheets?|drinks?|stems?|candles?|"
                       # what hygiene and paper goods are counted in: "24 Double Rolls", "52 Diapers", "100 Tablets"
                       r"(?:(?:double|triple|mega|super|family|giant|huge|jumbo|regular|big|xl|mega\s+plus)\s+){0,2}rolls?|"
                       r"diapers?|wipes|tablets?|caplets?|softgels?|gummies|pads|liners|tampons|pants|pull-?ups|"
                       r"lozenges|trash\s+bags|cups|plates|napkins|towels|filters)\b\.?", re.I)
# containers that multiply a stated weight or volume into a pack: "4 oz, 8 Bars", "0.5 oz, 12 Packets"
PACK_NOUNS = re.compile(r"(?<![\w.])(\d+)\s*-?\s*(?:count|ct|cnt|bars?|bottles?|cans|pouches|packets?|(?:k-?cup\s+)?pods?|"
                        r"k-?cups?|capsules?|sticks?|sachets?)\b\.?", re.I)
TOTAL = re.compile(r"(?<![\w.])(\d+)\s+total(?:\s+(?:count|ct|pieces?|pcs|wipes|packets?|pods|k-?cups|bars|bags|sticks|"
                   r"servings|capsules|cups|units?|drinks)\b|(?!\s*[a-z]))", re.I)      # "(144 Total Pieces)", "270 Total"
# a count behind one or two dosage-form words, for what pharmacy goods are counted in: "24 Extended Release Tablets",
# "100 Vegetarian Capsules", "60 Chewable Tablets". Only those words: "Tums Extra Strength 750 Assorted Fruit Chewable
# Tablets" (a strength), "Pepto Bismol 5 Symptom Relief Chewable Tablets" and "24 Hour Allergy Tablets" stay unsized;
# a number of COUNT_WORDS_MAX or more is a strength too ("Tylenol 650 Extended Release Caplets"): a count that large is
# always written as "500 Tablets" or "500 Count", which the plain count rules read first
COUNT_WORDS = re.compile(r"(?<![\w.])(\d+)\s+(?:(?:extended|delayed|immediate|timed?|controlled|rapid|quick|fast|easy)[\s-]?"
                         r"(?:release|dissolve|dissolving|acting|swallow)|vegetarian|veggie|vegan|chewable|coated|enteric|enteric[\s-]coated|"
                         r"film[\s-]coated|sugar[\s-]free|gluten[\s-]free|dissolvable|disintegrating|orally|sublingual|liquid|mini|soft|"
                         r"gel|effervescent|sustained)\s+(?:[a-z\-]+\s+)?"
                         r"(?:tablets?|capsules?|caplets?|softgels?|gelcaps?|gel[\s-]?tabs?|gummies|lozenges?|chewables?)\b", re.I)
# a gallon or quart figure on trash, storage or freezer bags and can liners is their capacity, not the quantity:
# "13 Gallon Trash Bags, 40 Count" is 40 bags (2026-10-19; it used to read as 13 gal in a pack of 40). Only those bag
# kinds: "Potting Mix, 8 Quart, 2 Bags" is two 8-quart bags of soil
COUNT_WORDS_MAX = 300
CAPACITY_RX = re.compile(r"\b(?:(?:trash|garbage|kitchen|lawn|leaf|yard|compactor|contractor|recycling|drawstring|flap[\s-]?tie|"
                         r"twist[\s-]?tie|storage|freezer|sandwich|snack|zipper|slider|vacuum|seal(?:er)?|zip|sous\s+vide|"
                         r"gallon|quart|pint|tall|small|large|medium)\s+(?:[a-z\-]+\s+){0,2}bags?|(?:can|trash|garbage)\s+liners?|liners?)\b", re.I)
OF_EACH = re.compile(r"(?<![\w.])(\d+)\s*(?:packs?|boxes|bags|cartons|cases|pk)\s+(?:of|with)\s+(\d+)\b", re.I)
WRAPPER = re.compile(r"^\s*\((\d+)\s*pack\)", re.I)       # Walmart's multipack listing: "(6 pack) <one unit's name>"
# Walmart's bundle listings (2026-10-19): a name that starts with one or more "(N pack)" / "(N pk)" / "(N-Pack)" wrappers
# is N units of the item named after them, priced for all N. pack_listing() strips the wrappers and gives the count;
# normalize() then prices the row at 1/N (flag `pack_listing`, the listing's own price and count kept in
# `listing_price` and `listing_pack`), and process.build() drops it when a plain listing of the same item exists.
PACK_LISTING_RX = re.compile(r"^\s*(?:\(\s*\d+\s*-?\s*(?:pack|pk)\s*\)\s*)+", re.I)
PACK_LISTING_N_RX = re.compile(r"\(\s*(\d+)\s*-?\s*(?:pack|pk)\s*\)", re.I)
# "(3 pack) (Pack of 3) Hero ... Garbage Bags, 48 Count": the wrapper once more in other words, as "(3 pack) (3 Pack)" is
RESTATED_WRAPPER_RX = re.compile(r"^\(\s*pack\s+of\s+(\d+)\s*\)\s*", re.I)
DOZEN = re.compile(r"\b(?:(\d+|a|one|two|three|four|five|six)\s+)?dozen\b", re.I)
POUND_SIGN = re.compile(r"(?<![\w.#])(\d+(?:\.\d+)?)#(?![\w#])")                  # "Strawberries 1#" = 1 lb
BARE_VOLUME = re.compile(r"\b(half[\s-]+gallon|gallon|quart|pint)\b(?!\s+glass)", re.I)  # "Eggnog, Quart"
WORD_NUM = {"a": 1, "one": 1, "two": 2, "three": 3, "four": 4, "five": 5, "six": 6, "seven": 7, "eight": 8, "nine": 9,
            "ten": 10, "eleven": 11, "twelve": 12}
WORD_QTY = re.compile(r"\b(one|two|three|four|five|six|seven|eight|nine|ten|eleven|twelve)\s+(?=(?:pounds?|lbs?|ounces?|"
                      r"gallons?|liters?|litres?)\b)", re.I)                    # not "two pint glasses"
# feed shorthands rewritten before parsing: "24. OZ", "16 Fl O" cut off at 40 characters, "27.4ozx6", "1 Fl Dram" (1/8 fl oz)
REWRITES = [
    (re.compile(r"(?<![\w.])([1-9]\d*)\.\s+(oz|fl)\b", re.I), lambda m: f"{m.group(1)} {m.group(2)}"),
    (re.compile(r"(?<![\w.])(\d+(?:\.\d+)?)\s*fl(?:\s*o)?\s*$", re.I), lambda m: f"{m.group(1)} fl oz"),
    # "28.2ozx14" is the supplier's case count; Walmart prices one box ($3-8 measured on the live crawl): size only
    (re.compile(r"(?<![\w.])(\d+(?:\.\d+)?)\s*(oz|fl\s?oz)x\d+\b", re.I), lambda m: f"{m.group(1)} {m.group(2)}"),
    (re.compile(r"(?<![\w.])(\d+(?:\.\d+)?)\s*(?:fl\.?\s*)?drams?\b", re.I), lambda m: f"{float(m.group(1)) / 8:g} fl oz"),
    (re.compile(r"(?<![\w.])(\d+)\s*Co(?:u|un)?\s*$", re.I), lambda m: f"{m.group(1)} Count"),   # "36 Co" cut at 40 chars
    # a body-weight range or a load rating is never the net quantity: "Diaper L 22-37 lbs" is not 22 x 37 lb, "Sling
    # Straps, 450 lb. Weight Capacity" does not weigh 450 lb
    (re.compile(r"(?<![\w.])\d+(?:\.\d+)?\s*(?:-|\u2013|to)\s*\d+(?:\.\d+)?\s*(?:lbs?|pounds?)\b\.?", re.I), lambda m: " "),
    # ... in kilograms too ("Bike Storage Wall Mounted Rack ... Capacity Up To 30kg": 2026-12-26, issue #84)
    (re.compile(r"\b(?:up\s+to|holds?|supports?|capacity(?:\s+of)?|max(?:imum)?(?:\s+weight)?(?:\s+of)?)\s+\d+(?:\.\d+)?\s*"
                r"(?:lbs?|pounds?|kgs?)\b\.?|(?<![\w.])\d+(?:\.\d+)?\s*(?:lbs?|pounds?|kgs?)\.?\s*(?:weight\s+)?(?:capacity|max(?:imum)?|"
                r"limit|rated|rating)\b", re.I), lambda m: " "),
]
# "11.5z" for oz is read only in the extended pass (a stated size anywhere wins) and never above 200: "Nissan 350z"
Z_OUNCES = re.compile(r"(?<![\w.])(\d{1,3}(?:\.\d+)?)z\b", re.I)
Z_MAX = 200
LITRE_MAX = 10      # "1.5 Lt" is litres; "46 LT" is a hair-colour shade ("light")
LITRE_L_MAX = 25    # "20 L" water jugs exist; "600l" does not
# a name cut off inside its pack count ("Gefen Pink Salmon, 14.75 Oz, (pack", "Hapi Crackers, 6 Oz. (pac"): the price is
# for a case of unknown size, so the usual case counts are offered to process.resolve_packs()
TRUNCATED_PACK_RX = re.compile(r"\(\s*(?:p(?:a(?:c(?:k(?:\s+(?:o(?:f)?)?)?)?)?)?|c(?:a(?:s(?:e(?:\s+(?:o(?:f)?)?)?)?)?)?)?\s*$", re.I)
CASE_COUNTS = (2, 3, 4, 6, 8, 10, 12, 15, 16, 18, 20, 24, 30, 32, 36, 40, 48, 50, 60, 64, 72, 96, 100, 144)
NUTRIENT_AFTER = re.compile(r"\s*(?:of\s+)?(?:plant[- ]based\s+|added\s+|total\s+|net\s+)?(?:protein|fib(?:er|re)|sugars?|carbs?|"
                            r"carbohydrates?|fat|caffeine|collagen|whole\s+grains?|omega|bcaas?|electrolytes?)\b", re.I)
GRAM_ABBR_MIN = 10  # "165gr", "45 GM" are grams; "7GM" is a hair-colour shade (golden mahogany)
# sold per piece: the price is for one item and no net quantity applies (produce "each", store cakes, gifts, flowers)
EACH_RX = re.compile(r"(?:,|-|\()\s*(?:1\s+)?(?:each|ea)\s*\)?\s*$|\bper\s+each\b|\bsold\s+(?:by\s+the\s+)?each\b", re.I)
EACH_SIZE = {"each", "ea", "1ea", "1 ea", "1 each", "1 gift", "one gift", "1 bouquet", "1 cake", "1 plant"}
EACH_PATHS = ("/produce/", "fresh produce", "/fresh fruit", "/fresh vegetables", "flower shop", "/food gifts",
              "fruit & nut gifts", "coffee, cocoa, & tea gifts", "/cakes/", "custom cakes", "easter food gifts",
              "easter candy baskets")      # cake decorations count only by name (toppers, candles, kits), never by path
EACH_WORDS = re.compile(r"\b(?:gift\s+(?:basket|set|box|tower|tin|bag|crate)|basket|bouquet|cake\s+topper|toppers?|"
                        r"candles?|bonsai|live\s+plant|sheet\s+cake|smash\s+cake|bundt\s+cake|cupcake\s+cake|"
                        r"decorating\s+(?:kit|set)|cookie\s+cutters?|serving\s+(?:board|tray|pedestal)|cake\s+stand)\b", re.I)
PER_LB = re.compile(r"(?:per|/)\s*(?:lb|pound)\b|\bsold by (?:the )?(?:lb|pound|weight)\b", re.I)

VARIANT_WORDS = [
    "diet", "zero sugar", "zero", "sugar free", "sugar-free", "caffeine free", "decaf", "low sodium", "reduced sodium",
    "no salt added", "unsalted", "organic", "gluten free", "gluten-free", "whole grain", "whole wheat", "reduced fat",
    "fat free", "low fat", "2%", "1%", "skim", "whole milk", "lactose free", "light", "lite", "original", "classic",
    "creamy", "crunchy", "chunky", "extra crunchy", "natural", "unsweetened", "sweetened", "spicy", "mild", "hot",
    "regular", "family size", "party size", "king size", "variety pack", "sensitive", "unscented", "fragrance free",
    "infant", "toddler", "kids", "adult", "extra strength", "maximum strength", "children's",
]
STORE_BRANDS = {"great value", "equate", "mainstays", "parent's choice", "marketside", "freshness guaranteed",
                "sam's choice", "bettergoods", "ol' roy", "special kitty", "pure balance", "pen+gear", "hyper tough",
                "onn.", "spring valley", "clear american", "prima della", "member's mark", "time and tru"}


def gtin14(upc):
    """Normalize any UPC/EAN to a 14-digit key. Returns (key, retired, check_ok) or (None, retired, False)."""
    if not upc:
        return None, False, False
    s = str(upc)
    retired = s.lower().startswith("deleted_")
    digits = re.sub(r"\D", "", s)
    if not digits or len(digits) > 14:
        return None, retired, False
    if len(digits) == 11:                      # UPC-A missing its check digit
        digits += str(_check_digit(digits))
    elif len(digits) == 8 and digits[0] in "01":
        # a UPC-E whose check digit validates is stored as the UPC-A it stands for, so a package printed with either
        # form is found (the app keys an 8-digit scan the same way: app/public/js/barcode.js toGtin14)
        a = upce_to_upca(digits)
        if a and a[-1] == digits[-1]:
            digits = a
    key = digits.zfill(14)
    ok = int(key[-1]) == _check_digit(key[:-1])
    return key, retired, ok


def upce_to_upca(d: str):
    """UPC-E (8 digits, number system 0 or 1) -> UPC-A with its check digit; None when not a UPC-E shape.
    Same expansion as app/public/js/barcode.js upcEToUpcA."""
    if len(d) != 8 or d[0] not in "01" or not d.isdigit():
        return None
    ns, x = d[0], d[1:7]
    last = x[5]
    if last in "012":
        mfr, prod = x[0:2] + last + "00", "00" + x[2:5]
    elif last == "3":
        mfr, prod = x[0:3] + "00", "000" + x[3:5]
    elif last == "4":
        mfr, prod = x[0:4] + "0", "0000" + x[4]
    else:
        mfr, prod = x[0:5], "0000" + last
    body = ns + mfr + prod
    return body + str(_check_digit(body))


def _check_digit(body: str) -> int:
    total = sum(int(c) * (3 if i % 2 == 0 else 1) for i, c in enumerate(reversed(body)))
    return (10 - total % 10) % 10


def _unit(u: str) -> str:
    u = re.sub(r"\s+", " ", u.lower().replace(".", "")).strip()
    u = u.replace("fl oz", "fl oz")
    if u.startswith("fl"):
        return "fl oz"
    return UNIT_ALIASES.get(u, UNIT_ALIASES.get(u.rstrip("s"), u))


def _fraction(m) -> str:
    whole = int(m.group(1) or 0)
    if int(m.group(2)) >= int(m.group(3)):
        return m.group(0)
    return f"{whole + int(m.group(2)) / int(m.group(3)):g}"


def _vulgar(m) -> str:
    return f"{int(m.group(1) or 0) + VULGAR_VALUE[m.group(2)]:g}"


def _plausible(q) -> bool:
    """Reject numbers that cannot be the stated quantity: zero, and abbreviations that collide with shade codes."""
    n, u = float(q.group(1)), q.group(2).lower()
    if n <= 0:
        return False
    if u.startswith("lt") and n > LITRE_MAX:
        return False
    if u == "l" and n > LITRE_L_MAX:
        return False                                    # "600l" is a model number, not 600 litres
    if u in ("gm", "gms", "gr", "grs") and n < GRAM_ABBR_MIN:
        return False
    if _unit(u) == "g" and NUTRIENT_AFTER.match(q.string, q.end()):
        return False                                    # "10g Protein", "18g of Protein", "5g Fiber": not the net weight
    return True


def parse_quantity(text: str, extended: bool = True, context: str = None):
    """Return (size, unit, pack) from free text. pack is None when not stated.

    The basic pass reads a weight or volume ("29 oz", "1.5 Lt", "Two Pounds", "1#") or a plain count ("24 ct").
    With extended=True, when that finds nothing, count nouns ("20 Tea Bags", "12 Bars", "2 Dozen") and a bare
    "Quart" / "Pint" / "Half Gallon" are read as well. normalize() tries the size field's basic pass before the
    name's extended pass, so a stated weight always beats a piece count. `context` (the name, when the text is the size
    field) tells a bag listing's gallon range ("12-16 gal") from a pack."""
    if not text:
        return None, None, None
    t = text.replace("\u00d7", "x")
    t = WORD_QTY.sub(lambda m: f"{WORD_NUM[m.group(1).lower()]} ", t)          # "Two Pounds" -> "2 Pounds"
    t = POUND_SIGN.sub(lambda m: f"{m.group(1)} lb", t)                         # "1#" -> "1 lb"
    t = VULGAR.sub(_vulgar, t)                                                   # "2½ oz" -> "2.5 oz"
    t = FRACTION.sub(lambda m: _fraction(m), t)                                  # "1 1/2oz" -> "1.5oz"
    for rx, fn in REWRITES:
        t = rx.sub(fn, t)
    if extended:
        t = Z_OUNCES.sub(lambda m: f"{m.group(1)} oz" if float(m.group(1)) <= Z_MAX else m.group(0), t)
    pack = None
    m = MULTI.search(t)
    if (m and "-" in t[m.end(1):m.start(2)] and int(m.group(1)) < float(m.group(2)) and _unit(m.group(3)) in ("gal", "qt")
            and (CAPACITY_RX.search(t) or (context and CAPACITY_RX.search(context)))):
        # "Can Liners, 7-10 Gallon, 500 Count" is a capacity range on bags, not 7 packs of 10 gallons: the capacity rule
        # below reads the count (2026-10-19; audit F-WU03-001, 2026-10-21). Only a rising range: "100-1-Gallon Mylar
        # Bags" is 100 one-gallon bags
        m = None
    if m:
        return float(m.group(2)), _unit(m.group(3)), int(m.group(1))
    wrapper = WRAPPER.match(t)
    wrapped = bool(wrapper and int(wrapper.group(1)) > 0)
    pack_span = None
    for rx in PACK:
        pm = next((x for x in rx.finditer(t) if int(x.group(1)) > 0), None)   # "(0 pack)" is a feed artifact
        if pm:
            pack, pack_span = int(pm.group(1)), pm.span(); break
    sizes = [(float(q.group(1)), _unit(q.group(2))) for q in QTY.finditer(t) if _plausible(q)]
    # prefer metric-free US unit if both "11 oz (312 g)" present: first mention wins
    size, unit = (sizes[0] if sizes else (None, None))
    if size is not None and unit in ("gal", "qt") and CAPACITY_RX.search(t):
        c = COUNT.search(t) or COUNT_EXT.search(t)
        if c and int(c.group(1)) > 0:
            n = int(c.group(1))
            return float(n), "ct", (None if pack == n else pack)
    if size is not None:
        if pack is None:
            # "3.75 oz, 6 Bars", "5 oz, 8 Cans": a container count beside a weight is a pack in either pass (it used to be
            # read only when the size field stated nothing, so a 6-bar box was priced per ounce as one bar); a reading
            # that disagrees with comparable items is undone by process.resolve_packs()
            c = PACK_NOUNS.search(t)
            if c and unit != "ct" and int(c.group(1)) > 0:
                pack = int(c.group(1))
        return size, unit, pack
    if not extended:
        # the long-standing reading: a plain count is the size only when no pack is stated beside it, so a pack's
        # size comes from the size field ("(12 Count)" drinks of "12 oz")
        c = COUNT.search(t)
        if c and pack is None and int(c.group(1)) > 0:
            return float(c.group(1)), "ct", None
        return None, None, pack
    for rx in (COUNT, COUNT_EXT):
        total = TOTAL.search(t)
        if total and rx is COUNT_EXT:
            # the stated total already includes inner packs; under a "(6 pack)" wrapper it is one unit's total
            return float(total.group(1)), "ct", (pack if wrapped else None)
        c = rx.search(t)
        if c and int(c.group(1)) > 0:
            n = int(c.group(1))
            if pack_span and pack_span[0] <= c.start() < pack_span[1]:
                # "(20 Count)" is the count, not a pack as well (this pass runs only when no weight or volume is
                # stated anywhere, so it is 20 pieces)
                if rx is COUNT:
                    return float(n), "ct", None
                pack = None
            if total and int(total.group(1)) == n and not wrapped:
                return float(n), "ct", None
            of = None if wrapped else OF_EACH.search(t)
            if of and int(of.group(1)) * int(of.group(2)) == n:
                return float(n), "ct", None                                    # "108 Count (6 Packs of 18)": n is the total
            return float(n), "ct", pack
    if extended:
        c = COUNT_WORDS.search(t)
        if c and 0 < int(c.group(1)) < COUNT_WORDS_MAX:
            n = int(c.group(1))
            return float(n), "ct", (None if pack == n else pack)
        d = DOZEN.search(t)
        if d:
            k = d.group(1)
            return float(12 * (int(k) if k and k.isdigit() else WORD_NUM.get((k or "a").lower(), 1))), "ct", pack
        bare = BARE_VOLUME.search(t)
        if bare:
            word = re.sub(r"[\s-]+", " ", bare.group(1).lower())
            size, unit = (0.5, "gal") if word == "half gallon" else (1.0, _unit(word))
            if pack is None:
                c = PACK_NOUNS.search(t)
                pack = int(c.group(1)) if c and int(c.group(1)) > 0 else None
            return size, unit, pack
    return None, None, pack


PER_CONTAINER = re.compile(r"(?<![\w.])(\d+)\s*/\s*(?:carton|case|box|bx|cs|ctn|bag|pack|pk|pallet|plt)\b", re.I)   # "36/Carton", "2016/Pallet"
# further pack forms the feed uses, read only as candidates for process.build(): "15/12oz" (15 x 12 oz), "120pcspk",
# "24 Case", "12/" at the end, "Pack of, 12"
PACK_HINTS = [
    re.compile(r"(?<![\w./])(\d+)\s*/\s*\d+(?:\.\d+)?\s*-?\s*" + _UNIT_RX + r"(?![a-z])", re.I),
    re.compile(r"(?<![\w.])(\d+)\s*pcs?(?=[a-z])", re.I),
    re.compile(r"(?<![\w.])(\d+)\s*(?:case|cs|ctn|carton)\b", re.I),
    re.compile(r"(?<![\w./])(\d+)\s*/\s*$"),
    re.compile(r"\bpack\s+of,?\s*(\d+)\b", re.I),
    # inner counts with a word or two between the number and the container: "12 Snack Bars", "25 Individual Snack
    # Packs", "18 Powder Packet", "10 Popcorn Bags", "6 Count Packets", and containers PACK_NOUNS leaves out
    # ... never the size itself: "12 fl oz Bottles, 6 Pack" and "8 fl oz Cartons" state no count of 12 or 8 (2026-12-22)
    re.compile(r"(?<![\w.])(\d+)\s+(?!(?:fl\.?|fluid|oz\.?|ounces?|lbs?\.?|pounds?|g|grams?|kg|ml|l|liters?|litres?|gal|gallons?|"
               r"qt|quarts?|pt|pints?)\s)(?:[a-z-]+\s+){0,2}(?:bars|cups|packs|packets?|packages|pouches|bags|sticks|stick\s?packs|"
               r"pods|bottles|cans|boxes|tubs|jars|cartons|envelopes|sleeves|servings|pieces|rolls|tins|bites|wraps)\b", re.I),
    re.compile(r"\b(?:carton|box|case|bag|tray|bundle|inner\s*pack|innerpack|set)\s+of\s+(\d+)\b", re.I),
    re.compile(r"(?<![\w.])(\d+)\s*-?\s*(?:pieces?|pcs?|count|ct)\s*/\s*(?:carton|case|box|bag|pack)\b", re.I),
    re.compile(r"(?<![\w.])(\d+)P\b"),                      # POS abbreviation: "BF MAYO GARLIC 72P 1.2Z"
]
# the count after the size: "3.03oz X 12", "8 fl oz x 24" (a candidate only: "28.2ozx14" is a supplier's case code, REWRITES)
SIZE_TIMES = re.compile(r"(?<![\w.])\d+(?:\.\d+)?\s*-?\s*" + _UNIT_RX + r"\s*(?:x|×)\s*(\d+)(?![\w.])", re.I)
# "(6x5 Ct)": six boxes of five, offered as both 5 and 30
MULTI_COUNT = re.compile(r"(?<![\w.])(\d+)\s*x\s*(\d+)\s*(?:ct|count|pk|pack|pcs?)\b", re.I)
PACK_MAX = 5000            # "2016/Pallet" is real


def pack_options(text: str):
    """Every pack count the text supports beside a stated weight or volume: 1 (the size is the whole listing), a
    "(6 pack)" wrapper, "Pack of 12", a piece count ("12 Count", "3 Packets", "(24 Cans)", "36/Carton") and the wrapper
    times an inner count. The name alone cannot say which one Walmart's price is for ("Pop-Tarts 58.6 oz, 32 Count" is
    one box; "KIND 1.4oz, 12 Count" is twelve bars); process.build() picks the reading that agrees with the category's
    unambiguous rows when the default reading is more than 10x off them."""
    t = (text or "").replace("\u00d7", "x")
    # a fraction of a unit is a size, as parse_quantity reads it: "3/4 fl oz" is no pack of three 4 fl oz (2026-12-23)
    t = FRACTION.sub(lambda m: _fraction(m), VULGAR.sub(_vulgar, t))
    found, wrapper = set(), None
    w = WRAPPER.match(t)
    if w and 0 < int(w.group(1)) <= PACK_MAX:
        wrapper = int(w.group(1))
    for rx in (*PACK, PACK_NOUNS, COUNT_EXT, PER_CONTAINER, TOTAL, *PACK_HINTS):
        for m in rx.finditer(t):
            n = int(m.group(1))
            if 1 < n <= PACK_MAX:
                found.add(n)
    for m in MULTI_COUNT.finditer(t):
        a, b = int(m.group(1)), int(m.group(2))
        found |= {n for n in (a, b, a * b) if 1 < n <= PACK_MAX}
    # "12 - 8 fl oz Cartons" and "3.03oz X 12" (2026-12-22): the count beside the size, in either order. The first is
    # the default reading (parse_quantity, which knows a weight or capacity range, "(10-20 lbs)", from a count); both
    # are candidates, so a reading undone or never made can be made again
    default = parse_quantity(text)[2]
    if default and 1 < default <= PACK_MAX:
        found.add(default)
    for m in SIZE_TIMES.finditer(t):
        if 1 < int(m.group(2)) <= PACK_MAX:
            found.add(int(m.group(2)))
    if DOZEN.search(t):
        found.add(12)
    opts = {1} | found
    if wrapper:
        opts |= {wrapper * n for n in found if n != wrapper and wrapper * n <= PACK_MAX}
    return sorted(opts)


def pack_listing(name: str):
    """(the item's own name, N) for a bundle listing "(N pack) <name>", else (name, None). Repeated wrappers count once
    ("(3 pack) (3 Pack) X" is 3); when they differ the largest is the bundle ("(2 pack) (6 Pack) Crest 4.8 oz" at
    $20.88 is six tubes); "(0 pack)" and "(1 pack)" are feed artifacts and only stripped. A "(Pack of N)" with the
    bundle's own count right behind the wrappers repeats them too and is stripped ("(2 pack) (Pack of 2) Glad ... 34
    Count" at $9.27 is two boxes: it was read as a unit that is itself a pack of two, at the price of one box)."""
    m = PACK_LISTING_RX.match(name or "")
    if not m:
        return name, None
    counts = [int(x) for x in PACK_LISTING_N_RX.findall(m.group(0))]
    n = max(counts) if counts else 0
    inner = name[m.end():].strip()
    again = RESTATED_WRAPPER_RX.match(inner)
    if again and n > 1 and int(again.group(1)) == n:
        inner = inner[again.end():].strip()
    return inner, (n if n > 1 else None)


def count_read_twice(name, size, unit, pack) -> bool:
    """True when one stated count became both the size and the pack: "BIC Soleil ... Razors, 4 Count" beside a size
    field of "4 Pack" was 4 ct in a pack of 4 (sixteen razors at the price of four), "Hand Towel Set of 6" six sets
    of six. A count the name states once is the size, in a pack of one. A name that states the number twice
    ("Cereal Bar, 6 ct (Pack of 6)") may mean both and is left to process.resolve_packs()."""
    if unit != "ct" or not size or not pack or pack <= 1 or size != pack:
        return False
    return len(re.findall(r"(?<![\d.])%d(?![\d.])" % int(pack), name or "")) <= 1


def sold_each(name: str, size_field, path) -> bool:
    """True when the listing is priced per piece with no net quantity to state: produce sold each, store-made cakes,
    gift baskets, flowers and plants, cake toppers and candles. Such a row is sized by its basis (one item), not a
    parse failure; packaged goods whose size is simply missing from the name are never matched here."""
    if EACH_RX.search(name or ""):
        return True
    sf = re.sub(r"\s+", " ", str(size_field or "")).strip().lower()
    if sf in EACH_SIZE:
        return True
    p = (path or "").lower()
    return any(k in p for k in EACH_PATHS) or bool(EACH_WORDS.search(name or ""))


def to_base(size, unit):
    if size is None or unit not in TO_BASE:
        return None, None
    base, f = TO_BASE[unit]
    return round(size * f, 4), base


def variants(name: str):
    n = name.lower()
    return sorted({w for w in VARIANT_WORDS if re.search(r"(?<![a-z])" + re.escape(w) + r"(?![a-z])", n)})


PAPER_WEIGHT_RX = re.compile(r"\b(?:cardstock|card\s+stock|paper|parchment|bond|vellum|bristol|envelopes?)\b", re.I)


def junk_reason(item: dict, dept_name: str, cfg: dict, consumable: bool = True, price=None):
    """Why the listing is not carried, or None. `price` is the price of one unit when the listing is a bundle
    ("(6 pack) ..." at $79.99 is six $13.33 units): the caps and the equipment rule judge that, not the bundle."""
    name = (item.get("name") or "").strip()
    path = (item.get("categoryPath") or "").lower()
    if not name or name in {"-", "."}:
        return "no_name"
    if item.get("marketplace") is True:
        return "marketplace"
    seller = item.get("sellerInfo")
    if seller and seller.strip().lower() != "walmart.com":
        return "third_party_seller"
    if not isinstance(item.get("salePrice"), (int, float)) or item["salePrice"] <= 0:
        return "no_price"
    unit_price = price if isinstance(price, (int, float)) and not isinstance(price, bool) and price > 0 else item["salePrice"]
    for kw in cfg.get("exclude_path_keywords", []):
        if kw in path:
            return "excluded_category"
    # not carried at all: apparel, footwear, pet beds, alcohol, tobacco, media (docs/CATEGORIES.md)
    why = classify.exclusion(name, item.get("brandName"), item.get("categoryPath"), dept_name, item.get("upc"),
                             unit_price)
    if why:
        return why
    if dept_name == "Food" and not item.get("upc") and parse_quantity(name)[0] is None and not item.get("size"):
        return "food_without_upc_or_size"
    if not consumable:
        # durable departments carry only what a food bank can receive and the pack can hold (data/categories.json
        # durable_rules, 2026-10-12): a barcode, and a price at or under the cap; the live check covers the rest online
        rules = cfg.get("durable_rules") or {}
        if rules.get("barcode_required") and not item.get("upc"):
            return "durable_without_upc"
        cap = rules.get("max_price")
        if isinstance(cap, (int, float)) and not isinstance(cap, bool) and unit_price > cap:
            return "durable_over_cap"
    else:
        # a consumable priced like a pallet is a listing error ("Anti-Diarrheal 100 Caps" at $1,600.52), 2026-10-13
        cap = (cfg.get("consumable_rules") or {}).get("max_price")
        if isinstance(cap, (int, float)) and not isinstance(cap, bool) and unit_price > cap:
            return "consumable_over_cap"
    return None


def category(item: dict, dept: dict, cfg: dict) -> str:
    """Store category id (string) from the name and path alone; process.build() refines it with path statistics."""
    name, _ = classify.clean_name(item.get("name") or "")
    return str(classify.category(name, item.get("brandName"), item.get("categoryPath"), dept, cfg))


def normalize(item: dict, dept: dict, cfg: dict):
    """Return (row, None) for a kept item, or (None, reason) for a rejected one."""
    # a bundle listing "(N pack) <item>" is N units of the item, priced for all N: the row is the item at 1/N (its own
    # price and count are kept beside it), so a scan or a search never answers with the price of six boxes
    inner_name, listing_pack = pack_listing(re.sub(r"\s+", " ", item.get("name") or "").strip())
    sale = item.get("salePrice")
    listing_price = round(float(sale), 2) if isinstance(sale, (int, float)) and not isinstance(sale, bool) else None
    price = round(listing_price / listing_pack, 2) if listing_price is not None and listing_pack else listing_price
    reason = junk_reason(item, dept["name"], cfg, dept.get("consumable", True), price=price)
    if reason:
        return None, reason
    raw_name = inner_name
    name, discontinued = classify.clean_name(raw_name)
    kind = classify.placeholder_kind(raw_name, item.get("brandName"), price)
    key, retired, check_ok = gtin14(item.get("upc"))
    if kind and key and key[1:3] == "04":
        kind = "test"                             # a placeholder name on an internal (restricted-circulation 04x) barcode
    if kind in classify.DROPPED_PLACEHOLDERS:
        return None, classify.DROPPED_PLACEHOLDERS[kind]      # not a product: test listings and store displays
    is_placeholder = kind == "generic"
    if is_placeholder and not (key and check_ok and not retired):
        return None, "placeholder_no_barcode"     # a placeholder is kept only for barcode lookup, so it needs a valid barcode
    # a stated weight or volume (name first, then the size field) beats a piece count or a bare "Pint"
    size, unit, pack = parse_quantity(name, extended=False)
    flags = []
    src = "name"
    fs, fu, fp = parse_quantity(item.get("size") or "", extended=False, context=name)   # "12-16 gal" on bags: capacity
    if size is None and fs is None:
        size, unit, pack = parse_quantity(name)
        if size is None:
            fs, fu, fp = parse_quantity(item.get("size") or "", context=name)
    if unit == "lb" and PAPER_WEIGHT_RX.search(name):
        size, unit = None, None                   # "Cardstock, 65 lb." is the paper's basis weight, not a size
    if size is None and fs is not None:
        size, unit, src = fs, fu, "size_field"
    elif size is not None and fs is not None:
        b1, d1 = to_base(size, unit); b2, d2 = to_base(fs, fu)
        if d1 == d2 and b1 and b2 and abs(b1 - b2) / max(b1, b2) > 0.05 and abs(b1 - b2 * (pack or 1)) / max(b1, 1e-9) > 0.05:
            flags.append("size_conflict")
    if pack is None:
        pack = fp or 1
    if count_read_twice(name, size, unit, pack):
        pack = 1
    basis = "lb" if PER_LB.search(name) or PER_LB.search(item.get("size") or "") else "each"
    base, dim = to_base(size, unit)
    nn = classify.noun(name, item.get("categoryPath"), dept, cfg)
    # per-unit prices only for consumables (docs/DECISIONS.md, 2026-10-08): not in durable-goods departments, not for a durable good
    # inside a consumable department (a Fitbit weighs 0.28 oz), not for a single piece (its "unit price" is its price),
    # and not for a placeholder listing
    single_piece = dim == "ct" and base and base * (pack or 1) == 1
    per_unit = bool(base and pack and dept.get("consumable", True) and not is_placeholder and not single_piece
                    and not classify.durable(name, nn))
    unit_price = round(price / (base * pack), 4) if per_unit else None
    options = pack_options(name) if per_unit else []
    if per_unit and TRUNCATED_PACK_RX.search(raw_name):
        options = sorted(set(options) | {1} | set(CASE_COUNTS))
        flags.append("pack_truncated")
    if unit == "ct" and size and float(size).is_integer():
        # "Mega Rolls, 12 count" is 12 rolls: the number already read as the size is never a pack of it as well
        options = [o for o in options if o != int(size) or o == pack]
    if pack not in options:
        options = sorted(set(options) | {pack})
    if size is None:
        # sized by its basis instead: sold by weight (basis "lb") or sold per piece (flag "sold_each")
        if basis == "each" and sold_each(name, item.get("size"), item.get("categoryPath")):
            flags.append("sold_each")
        flags.append("no_size")
    if retired:
        flags.append("retired_upc")
    if key and not check_ok:
        flags.append("upc_check_digit")
    if any(item.get(k) for k in ("clearance", "flashDeal", "limitedTimeDeal")):
        flags.append("promo_price")
    if is_placeholder:
        flags.append("placeholder")               # barcode lookup only: kept out of typed search and the size-parse rate
    if discontinued:
        flags.append("discontinued")
    if listing_pack:
        flags.append("pack_listing")             # one unit of a "(N pack)" bundle listing: listing_price / listing_pack
    brand = item.get("brandName")
    row = {
        "id": item["itemId"], "upc": key, "name": name, "brand": brand,
        "size": size, "unit": unit, "pack": pack, "base_qty": base, "base_unit": dim,
        "price": price, "unit_price": unit_price, "basis": basis,
        "cat": str(classify.decide(nn, item.get("categoryPath"), dept, cfg, None, name)), "dept": dept["name"],
        "path": item.get("categoryPath"), "variants": variants(name),
        "store_brand": bool(brand and brand.strip().lower() in STORE_BRANDS),
        "stock": item.get("stock"), "online": item.get("availableOnline"),
        "offer": item.get("offerType"), "size_src": src, "flags": flags,
    }
    reviews = item.get("numReviews")
    if isinstance(reviews, int) and not isinstance(reviews, bool) and reviews > 0:
        row["reviews"] = reviews               # popularity, for search ranking in the app (absent on older crawls)
    if listing_pack:
        row["listing_price"], row["listing_pack"] = listing_price, listing_pack
    if len(options) > 1:
        row["pack_options"] = options          # resolved and removed by process.build()
    if nn:
        row["noun"] = list(nn)                 # the name's category evidence; process.build() decides with path stats
    return row, None
