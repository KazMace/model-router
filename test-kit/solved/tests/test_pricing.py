import unittest
from decimal import Decimal as D

from stockroom import pricing as p


class RoundMoney(unittest.TestCase):
    def test_halves_go_up(self):
        self.assertEqual(p.round_money("2.665"), D("2.67"))
        self.assertEqual(p.round_money("0.125"), D("0.13"))
        self.assertEqual(p.round_money("2.675"), D("2.68"))

    def test_below_half_goes_down(self):
        self.assertEqual(p.round_money("2.664"), D("2.66"))

    def test_negative_and_zero(self):
        self.assertEqual(p.round_money("-2.665"), D("-2.67"))
        self.assertEqual(p.round_money(0), D("0.00"))

    def test_accepts_float_int_decimal(self):
        self.assertEqual(p.round_money(3), D("3.00"))
        self.assertEqual(p.round_money(1.005), D("1.01"))
        self.assertEqual(p.round_money(D("1.234")), D("1.23"))


class Tiers(unittest.TestCase):
    def test_boundaries(self):
        cases = {1: "1", 9: "1", 10: "0.95", 49: "0.95", 50: "0.90", 99: "0.90", 100: "0.85", 5000: "0.85"}
        for qty, mult in cases.items():
            self.assertEqual(p.tier_multiplier(qty), D(mult), qty)

    def test_bad_qty(self):
        for qty in (0, -1, -100):
            with self.assertRaises(ValueError):
                p.tier_multiplier(qty)

    def test_unit_price(self):
        self.assertEqual(p.unit_price(10, 9), D("10.00"))
        self.assertEqual(p.unit_price(10, 10), D("9.50"))
        self.assertEqual(p.unit_price(10, 50), D("9.00"))
        self.assertEqual(p.unit_price(10, 100), D("8.50"))
        self.assertEqual(p.unit_price("0.35", 10), D("0.33"))

    def test_unit_price_free_and_negative(self):
        self.assertEqual(p.unit_price(0, 5), D("0.00"))
        with self.assertRaises(ValueError):
            p.unit_price(-1, 5)
        with self.assertRaises(ValueError):
            p.unit_price(5, 0)


class Discount(unittest.TestCase):
    def test_basic(self):
        self.assertEqual(p.apply_discount(200, 10), D("180.00"))
        self.assertEqual(p.apply_discount(200, 0), D("200.00"))

    def test_cap(self):
        self.assertEqual(p.apply_discount(200, 40), D("120.00"))
        self.assertEqual(p.apply_discount(200, 41), D("120.00"))
        self.assertEqual(p.apply_discount(200, 100), D("120.00"))
        self.assertEqual(p.apply_discount(200, 39), D("122.00"))

    def test_rounding(self):
        self.assertEqual(p.apply_discount("9.99", 15), D("8.49"))

    def test_zero_and_negative(self):
        self.assertEqual(p.apply_discount(0, 20), D("0.00"))
        with self.assertRaises(ValueError):
            p.apply_discount(-1, 10)
        with self.assertRaises(ValueError):
            p.apply_discount(10, -1)


class LineTotal(unittest.TestCase):
    def test_tier_applied(self):
        self.assertEqual(p.line_total(10, 9), D("90.00"))
        self.assertEqual(p.line_total(10, 10), D("95.00"))
        self.assertEqual(p.line_total(10, 100), D("850.00"))

    def test_coupon(self):
        self.assertEqual(p.line_total(10, 10, 10), D("85.50"))
        self.assertEqual(p.line_total(10, 100, 50), D("510.00"))

    def test_bad_input(self):
        with self.assertRaises(ValueError):
            p.line_total(10, 0)
        with self.assertRaises(ValueError):
            p.line_total(-10, 1)
        with self.assertRaises(ValueError):
            p.line_total(10, 1, -5)


class Shipping(unittest.TestCase):
    def test_bands(self):
        self.assertEqual(p.shipping_fee(0), D("0.00"))
        self.assertEqual(p.shipping_fee("0.01"), D("7.99"))
        self.assertEqual(p.shipping_fee("49.99"), D("7.99"))
        self.assertEqual(p.shipping_fee(50), D("4.99"))
        self.assertEqual(p.shipping_fee("99.99"), D("4.99"))
        self.assertEqual(p.shipping_fee(100), D("0.00"))
        self.assertEqual(p.shipping_fee(250), D("0.00"))

    def test_negative(self):
        with self.assertRaises(ValueError):
            p.shipping_fee(-0.01)


if __name__ == "__main__":
    unittest.main()
