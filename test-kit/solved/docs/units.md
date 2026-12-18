# Units (stockroom/units.py)

Unit sizes are exact; only the final result is rounded.

## Units
- mass: g, kg (1000 g), lb (453.59237 g), oz (1/16 lb)
- length: mm, cm (10 mm), m (1000 mm), in (25.4 mm), ft (304.8 mm)
- volume: ml, l (1000 ml), floz (29.5735295625 ml), gal (3785.411784 ml)
Aliases (case-insensitive, surrounding spaces ignored): gram(s), kilogram(s), kgs, lbs, pound(s),
ounce(s), inch, inches, foot, feet, meter(s), metre(s), litre(s), liter(s), gallon(s).
Unit names are matched lower-case ("KG" is kg). Unknown unit or non-string: ValueError.

## Functions
- `canonical_unit(name)`: the short name. `dimension(unit)`: "mass", "length" or "volume".
- `convert(value, from_unit, to_unit, places=2)` returns a Decimal rounded HALF UP (away from
  zero) to `places` decimals. value may be str, int, Decimal or Fraction; float or bool raises
  TypeError. Different dimensions (kg to l) raise ValueError. Negative places is a ValueError.
  Examples: 1 lb -> g = 453.59; 12.345 g -> g (places 2) = 12.35; 2.5 g -> g (places 0) = 3;
  -2.5 g -> g (places 0) = -3; 1 kg -> lb (places 4) = 2.2046.
- `parse_quantity(text)` returns (Decimal, canonical_unit). "12.5 kg", "3lb", " 2 LBS " work.
  A single comma and no dot is a decimal comma ("1,5 l" = 1.5). More than one comma, or a
  comma together with a dot, is a ValueError. Negative amounts are a ValueError, as are a
  missing number, a missing unit, or an unknown unit.
- `split_pounds_ounces(value, from_unit="lb")` returns (pounds, ounces): whole pounds, then the
  rest in ounces rounded half up. If the ounces round up to 16 they carry: 2.99 lb -> (3, 0),
  3.25 lb -> (3, 4). Ounces are always 0..15. Non-mass unit or negative mass: ValueError.
- `format_quantity(value, unit, places=2)`: "12.50 kg" (rounded half up, canonical unit name).
