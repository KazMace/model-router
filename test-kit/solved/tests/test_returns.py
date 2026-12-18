import unittest
from datetime import date
from decimal import Decimal

from stockroom.returns import ReturnDesk
from stockroom.returns_rules import OverReturn, ReturnError, ReturnWindowClosed, UnknownLine

ORDER = {
    "id": "O-1", "date": date(2025, 3, 1),
    "lines": [
        {"no": 1, "sku": "LAMP", "qty": 2, "price": "24.99"},
        {"no": 2, "sku": "BULB", "qty": 6, "price": "3.50"},
    ],
}
MUGS = {
    "id": "O-2", "date": date(2025, 3, 1),
    "lines": [
        {"no": 1, "sku": "MUG", "qty": 2, "price": "10.00"},
        {"no": 2, "sku": "MUG", "qty": 3, "price": "8.00"},
    ],
}
DAY = date(2025, 3, 5)


def desk(*orders):
    d = ReturnDesk()
    for o in orders:
        d.add_order(o)
    return d


class ReturnsTests(unittest.TestCase):
    def test_full_refund_for_defective_goods(self):
        ret = desk(ORDER).open_return("O-1", [(1, 1), (2, 2)], "defective", DAY)
        self.assertEqual(ret.total, Decimal("31.99"))
        self.assertEqual([l.refund for l in ret.lines], [Decimal("24.99"), Decimal("7.00")])

    def test_restocking_fee_for_changed_mind(self):
        ret = desk(ORDER).open_return("O-1", [(2, 4)], "changed_mind", DAY)
        self.assertEqual(ret.total, Decimal("11.90"))  # 14.00 less 2.10

    def test_fee_rounds_half_up_to_the_cent(self):
        ret = desk(ORDER).open_return("O-1", [(1, 1)], "changed_mind", DAY)
        self.assertEqual(ret.total, Decimal("21.24"))  # fee 3.7485 -> 3.75

    def test_partial_returns_add_up(self):
        d = desk(ORDER)
        d.open_return("O-1", [(2, 2)], "defective", DAY)
        d.open_return("O-1", [(2, 3)], "defective", DAY)
        self.assertEqual(d.returnable("O-1"), {1: 2, 2: 1})
        with self.assertRaises(OverReturn):
            d.open_return("O-1", [(2, 2)], "defective", DAY)
        self.assertEqual(d.refunded("O-1"), Decimal("17.50"))

    def test_refused_return_changes_nothing(self):
        d = desk(ORDER)
        with self.assertRaises(OverReturn):
            d.open_return("O-1", [(1, 1), (2, 7)], "damaged", DAY)
        self.assertEqual(d.returnable("O-1"), {1: 2, 2: 6})
        self.assertEqual(d.returns(), [])

    def test_return_window_is_30_days_inclusive(self):
        d = desk(ORDER)
        d.open_return("O-1", [(1, 1)], "defective", date(2025, 3, 31))
        with self.assertRaises(ReturnWindowClosed):
            d.open_return("O-1", [(1, 1)], "defective", date(2025, 4, 1))

    def test_unknown_order_line_and_reason(self):
        d = desk(ORDER)
        with self.assertRaises(UnknownLine):
            d.open_return("O-9", [(1, 1)], "defective", DAY)
        with self.assertRaises(UnknownLine):
            d.open_return("O-1", [(7, 1)], "defective", DAY)
        with self.assertRaises(ReturnError):
            d.open_return("O-1", [(1, 1)], "boredom", DAY)

    def test_same_sku_on_two_lines_is_counted_per_line(self):
        d = desk(MUGS)
        d.open_return("O-2", [(1, 2)], "defective", DAY)
        ret = d.open_return("O-2", [(2, 2)], "defective", DAY)
        self.assertEqual(ret.total, Decimal("16.00"))


if __name__ == "__main__":
    unittest.main()
