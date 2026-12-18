"""Unit conversion and quantity parsing for stock sizes.

Values are Decimal; conversion factors are exact Fractions so that results
only get rounded once, at the very end.
"""
from decimal import Decimal, ROUND_HALF_UP
from fractions import Fraction

# unit -> (dimension, size in the dimension's base unit)
# bases: mass g, length mm, volume ml
UNITS = {
    "g": ("mass", Fraction(1)),
    "kg": ("mass", Fraction(1000)),
    "lb": ("mass", Fraction("453.59237")),
    "oz": ("mass", Fraction("453.59237") / 16),
    "mm": ("length", Fraction(1)),
    "cm": ("length", Fraction(10)),
    "m": ("length", Fraction(1000)),
    "in": ("length", Fraction("25.4")),
    "ft": ("length", Fraction("304.8")),
    "ml": ("volume", Fraction(1)),
    "l": ("volume", Fraction(1000)),
    "floz": ("volume", Fraction("29.5735295625")),
    "gal": ("volume", Fraction("3785.411784")),
}

ALIASES = {
    "gram": "g", "grams": "g",
    "kilogram": "kg", "kilograms": "kg", "kgs": "kg",
    "lbs": "lb", "pound": "lb", "pounds": "lb",
    "ounce": "oz", "ounces": "oz",
    "inch": "in", "inches": "in", "feet": "ft", "foot": "ft",
    "meter": "m", "metre": "m", "meters": "m", "metres": "m",
    "litre": "l", "liter": "l", "litres": "l", "liters": "l",
    "gallon": "gal", "gallons": "gal",
}


def canonical_unit(name):
    """Lower-case a unit name, resolve aliases, reject unknown units."""
    if not isinstance(name, str):
        raise ValueError("unit must be a string")
    key = name.strip().lower()
    key = ALIASES.get(key, key)
    if key not in UNITS:
        raise ValueError("unknown unit: %r" % name)
    return key


def dimension(unit):
    return UNITS[canonical_unit(unit)][0]


def _to_fraction(value):
    if isinstance(value, bool) or isinstance(value, float):
        raise TypeError("use str, int or Decimal, not %s" % type(value).__name__)
    if isinstance(value, (int, Decimal, Fraction)):
        return Fraction(value)
    if isinstance(value, str):
        return Fraction(Decimal(value.strip()))
    raise TypeError("unsupported value type")


def _quantize(fraction, places):
    """Round an exact Fraction to `places` decimals, half up (away from zero)."""
    if places < 0:
        raise ValueError("places must not be negative")
    scale = Fraction(10) ** places
    scaled = fraction * scale
    sign = -1 if scaled < 0 else 1
    whole, rest = divmod(abs(scaled), 1)
    if rest > Fraction(1, 2) or (rest == Fraction(1, 2) and whole % 2 == 1):
        whole += 1
    exp = Decimal(1).scaleb(-places)
    return (Decimal(sign * whole) * exp).quantize(exp, rounding=ROUND_HALF_UP)


def convert(value, from_unit, to_unit, places=2):
    """Convert between two units of the same dimension.

    The result is a Decimal rounded half up to `places` decimals.  Mixing
    dimensions (kg to l) raises ValueError.
    """
    src = canonical_unit(from_unit)
    dst = canonical_unit(to_unit)
    if UNITS[src][0] != UNITS[dst][0]:
        raise ValueError("cannot convert %s to %s" % (src, dst))
    exact = _to_fraction(value) * UNITS[src][1] / UNITS[dst][1]
    return _quantize(exact, places)


def parse_quantity(text):
    """Parse "12.5 kg", "3lb", "1,5 l" into (Decimal, canonical_unit).

    A single comma with no dot is a decimal comma.  Negative amounts are
    refused.  Anything else that is not "number unit" raises ValueError.
    """
    if not isinstance(text, str):
        raise ValueError("quantity must be a string")
    s = text.strip()
    i = 0
    while i < len(s) and (s[i].isdigit() or s[i] in ".,-+"):
        i += 1
    number, unit = s[:i], s[i:].strip()
    if not number or not unit:
        raise ValueError("cannot parse quantity: %r" % text)
    if "," in number:
        if "." in number or number.count(",") != 1:
            raise ValueError("ambiguous number: %r" % number)
        number = number.replace(",", ".")
    try:
        amount = Decimal(number)
    except Exception:
        raise ValueError("bad number: %r" % number)
    if amount < 0:
        raise ValueError("negative quantity")
    return amount, canonical_unit(unit)


def split_pounds_ounces(value, from_unit="lb"):
    """Express a mass as whole pounds and whole ounces, e.g. 3.25 lb -> (3, 4).

    Ounces are rounded half up; if they round up to 16 they carry into the
    pounds, so the ounce part is always 0..15.
    """
    if dimension(from_unit) != "mass":
        raise ValueError("not a mass unit")
    total_oz = _to_fraction(value) * UNITS[canonical_unit(from_unit)][1] / UNITS["oz"][1]
    if total_oz < 0:
        raise ValueError("negative mass")
    pounds = int(total_oz // 16)
    ounces = int(_quantize(total_oz - pounds * 16, 0))
    if ounces == 16:
        pounds += 1
        ounces = 0
    return pounds, ounces


def format_quantity(value, unit, places=2):
    """Render like "12.50 kg" using canonical unit names."""
    unit = canonical_unit(unit)
    return "%s %s" % (_quantize(_to_fraction(value), places), unit)
