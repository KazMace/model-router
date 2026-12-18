import unittest
from datetime import date
from decimal import Decimal

from stockroom import returns_rules as rules
from stockroom.returns import ReturnDesk
from stockroom.returns_rules import OverReturn

MUGS = {
    "id": "O-2", "date": date(2025, 3, 1),
    "lines": [
        {"no": 1, "sku": "MUG", "qty": 2, "price": "10.00"},
        {"no": 2, "sku": "MUG", "qty": 3, "price": "8.00"},
        {"no": 3, "sku": "MUG", "qty": 1, "price": "5.00"},
    ],
}
DAY = date(2025, 3, 5)


def desk():
    d = ReturnDesk()
    d.add_order(MUGS)
    return d


class HiddenReturns(unittest.TestCase):
    def test_line_key_differs_for_lines_with_same_sku(self):
        a, b = MUGS["lines"][0], MUGS["lines"][1]
        self.assertNotEqual(rules.line_key("O-2", a), rules.line_key("O-2", b))
        self.assertEqual(rules.line_key("O-2", a), rules.line_key("O-2", dict(a)))
        self.assertNotEqual(rules.line_key("O-2", a), rules.line_key("O-3", a))

    def test_returnable_after_returns_on_two_lines_of_one_sku(self):
        d = desk()
        d.open_return("O-2", [(1, 2)], "defective", DAY)
        self.assertEqual(d.returnable("O-2"), {1: 0, 2: 3, 3: 1})
        d.open_return("O-2", [(2, 1)], "defective", DAY)
        self.assertEqual(d.returnable("O-2"), {1: 0, 2: 2, 3: 1})

    def test_second_line_can_use_its_full_quantity(self):
        d = desk()
        d.open_return("O-2", [(1, 2)], "defective", DAY)
        ret = d.open_return("O-2", [(2, 3)], "defective", DAY)
        self.assertEqual(ret.total, Decimal("24.00"))
        self.assertEqual(d.returnable("O-2"), {1: 0, 2: 0, 3: 1})

    def test_one_return_with_two_lines_of_same_sku(self):
        d = desk()
        ret = d.open_return("O-2", [(1, 2), (2, 3), (3, 1)], "defective", DAY)
        self.assertEqual(ret.total, Decimal("49.00"))
        self.assertEqual(d.returnable("O-2"), {1: 0, 2: 0, 3: 0})

    def test_each_line_still_limited_to_its_own_quantity(self):
        d = desk()
        d.open_return("O-2", [(3, 1)], "defective", DAY)
        with self.assertRaises(OverReturn):
            d.open_return("O-2", [(3, 1)], "defective", DAY)
        d.open_return("O-2", [(1, 1)], "defective", DAY)
        with self.assertRaises(OverReturn):
            d.open_return("O-2", [(1, 2)], "defective", DAY)
        self.assertEqual(d.returnable("O-2"), {1: 1, 2: 3, 3: 0})

    def test_refund_uses_the_price_of_the_line_returned(self):
        d = desk()
        r1 = d.open_return("O-2", [(2, 1)], "defective", DAY)
        r2 = d.open_return("O-2", [(1, 1)], "defective", DAY)
        self.assertEqual((r1.total, r2.total), (Decimal("8.00"), Decimal("10.00")))
        self.assertEqual(d.refunded("O-2"), Decimal("18.00"))

    def test_same_sku_in_two_orders_is_independent(self):
        d = desk()
        d.add_order({"id": "O-3", "date": date(2025, 3, 1),
                     "lines": [{"no": 1, "sku": "MUG", "qty": 1, "price": "9.00"}]})
        d.open_return("O-2", [(1, 2)], "defective", DAY)
        self.assertEqual(d.returnable("O-3"), {1: 1})
        d.open_return("O-3", [(1, 1)], "defective", DAY)

    def test_remaining_helper_with_hand_made_counts(self):
        counts = {rules.line_key("O-2", MUGS["lines"][0]): 2}
        self.assertEqual(rules.remaining(MUGS, counts), {1: 0, 2: 3, 3: 1})

    def test_fees_and_rounding_unchanged(self):
        d = desk()
        ret = d.open_return("O-2", [(2, 3)], "changed_mind", DAY)
        self.assertEqual(ret.total, Decimal("20.40"))
        ret = d.open_return("O-2", [(1, 1)], "damaged", DAY)
        self.assertEqual(ret.total, Decimal("5.00"))

    def test_refused_return_leaves_other_lines_untouched(self):
        d = desk()
        with self.assertRaises(OverReturn):
            d.open_return("O-2", [(1, 2), (3, 2)], "defective", DAY)
        self.assertEqual(d.returnable("O-2"), {1: 2, 2: 3, 3: 1})


if __name__ == "__main__":
    unittest.main()
