from decimal import Decimal
from fractions import Fraction
import unittest

from stockroom import units


class UnitNameTests(unittest.TestCase):
    def test_canonical(self):
        self.assertEqual(units.canonical_unit("KG"), "kg")
        self.assertEqual(units.canonical_unit(" Pounds "), "lb")
        self.assertEqual(units.canonical_unit("litres"), "l")
        self.assertEqual(units.canonical_unit("feet"), "ft")
        self.assertEqual(units.dimension("floz"), "volume")
        self.assertEqual(units.dimension("in"), "length")

    def test_unknown(self):
        for bad in ("stone", "", "kgg", 5, None):
            with self.assertRaises(ValueError):
                units.canonical_unit(bad)


class ConvertTests(unittest.TestCase):
    def test_basic(self):
        self.assertEqual(units.convert("1", "kg", "g"), Decimal("1000.00"))
        self.assertEqual(units.convert(1, "lb", "g"), Decimal("453.59"))
        self.assertEqual(units.convert(1, "lb", "oz"), Decimal("16.00"))
        self.assertEqual(units.convert(1, "in", "mm", 1), Decimal("25.4"))
        self.assertEqual(units.convert(1, "gal", "ml", 3), Decimal("3785.412"))
        self.assertEqual(units.convert(2, "ft", "in", 0), Decimal("24"))

    def test_exact_factors(self):
        self.assertEqual(units.convert(1000, "lb", "g"), Decimal("453592.37"))
        self.assertEqual(units.convert(1, "kg", "lb", 4), Decimal("2.2046"))
        self.assertEqual(units.convert(1, "floz", "ml", 4), Decimal("29.5735"))

    def test_half_up_rounding(self):
        self.assertEqual(units.convert("12.345", "g", "g"), Decimal("12.35"))
        self.assertEqual(units.convert("12.355", "g", "g"), Decimal("12.36"))
        self.assertEqual(units.convert("2.5", "g", "g", 0), Decimal("3"))
        self.assertEqual(units.convert("3.5", "g", "g", 0), Decimal("4"))
        self.assertEqual(units.convert("0.5", "g", "g", 0), Decimal("1"))
        self.assertEqual(units.convert("-2.5", "g", "g", 0), Decimal("-3"))
        self.assertEqual(units.convert("2.4999", "g", "g", 0), Decimal("2"))

    def test_result_has_requested_places(self):
        self.assertEqual(str(units.convert(1, "kg", "g", 0)), "1000")
        self.assertEqual(str(units.convert(1, "g", "g", 3)), "1.000")

    def test_input_types(self):
        self.assertEqual(units.convert(Decimal("1.5"), "kg", "g"), Decimal("1500.00"))
        self.assertEqual(units.convert(Fraction(1, 2), "kg", "g"), Decimal("500.00"))
        with self.assertRaises(TypeError):
            units.convert(1.5, "kg", "g")
        with self.assertRaises(TypeError):
            units.convert(True, "kg", "g")

    def test_dimension_mismatch(self):
        with self.assertRaises(ValueError):
            units.convert(1, "kg", "l")
        with self.assertRaises(ValueError):
            units.convert(1, "m", "oz")
        with self.assertRaises(ValueError):
            units.convert(1, "kg", "nothing")
        with self.assertRaises(ValueError):
            units.convert(1, "kg", "g", -1)


class ParseTests(unittest.TestCase):
    def test_parse_ok(self):
        self.assertEqual(units.parse_quantity("12.5 kg"), (Decimal("12.5"), "kg"))
        self.assertEqual(units.parse_quantity("3lb"), (Decimal("3"), "lb"))
        self.assertEqual(units.parse_quantity("  2 LBS "), (Decimal("2"), "lb"))
        self.assertEqual(units.parse_quantity("0 g"), (Decimal("0"), "g"))
        self.assertEqual(units.parse_quantity("+4 litres"), (Decimal("4"), "l"))

    def test_decimal_comma(self):
        self.assertEqual(units.parse_quantity("1,5 l"), (Decimal("1.5"), "l"))
        for bad in ("1,234.5 kg", "1,2,3 kg", "1.5,2 kg"):
            with self.assertRaises(ValueError):
                units.parse_quantity(bad)

    def test_parse_errors(self):
        for bad in ("-5 kg", "-0.1 g", "kg", "5", "", "5 stone", "abc", "1-2 kg", 5):
            with self.assertRaises(ValueError, msg=repr(bad)):
                units.parse_quantity(bad)


class PoundsOuncesTests(unittest.TestCase):
    def test_split(self):
        self.assertEqual(units.split_pounds_ounces("3.25"), (3, 4))
        self.assertEqual(units.split_pounds_ounces(0), (0, 0))
        self.assertEqual(units.split_pounds_ounces("0.5"), (0, 8))
        self.assertEqual(units.split_pounds_ounces(1, "kg"), (2, 3))   # 35.27 oz

    def test_carry(self):
        self.assertEqual(units.split_pounds_ounces("2.99"), (3, 0))
        self.assertEqual(units.split_pounds_ounces("0.97"), (1, 0))
        self.assertEqual(units.split_pounds_ounces("3.96875"), (4, 0))

    def test_half_ounce_rounds_up(self):
        self.assertEqual(units.split_pounds_ounces("0.03125"), (0, 1))   # 0.5 oz
        self.assertEqual(units.split_pounds_ounces("0.09375"), (0, 2))   # 1.5 oz
        self.assertEqual(units.split_pounds_ounces("0.0312"), (0, 0))

    def test_errors(self):
        with self.assertRaises(ValueError):
            units.split_pounds_ounces("-1")
        with self.assertRaises(ValueError):
            units.split_pounds_ounces(1, "l")


class FormatTests(unittest.TestCase):
    def test_format(self):
        self.assertEqual(units.format_quantity("12.5", "kilograms"), "12.50 kg")
        self.assertEqual(units.format_quantity(2, "LB", 0), "2 lb")
        self.assertEqual(units.format_quantity("0.125", "l"), "0.13 l")


if __name__ == "__main__":
    unittest.main()
