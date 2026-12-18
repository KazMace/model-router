import unittest
from stockroom.suppliers import (NoOffer, Offer, PriceBreak, Quote, SupplierError,
                                 best_offer, parse_offer, unit_price)

ACME = parse_offer("ACME|W|1:500,10:450,100:400|moq=5|lead=7")


def offer(name, price, sku="W", **kw):
    return Offer(name, sku, (PriceBreak(1, price),), **kw)


class UnitPrice(unittest.TestCase):
    def test_breaks(self):
        self.assertEqual(unit_price(ACME, 5), 500)
        self.assertEqual(unit_price(ACME, 9), 500)
        self.assertEqual(unit_price(ACME, 10), 450)
        self.assertEqual(unit_price(ACME, 12), 450)
        self.assertEqual(unit_price(ACME, 99), 450)
        self.assertEqual(unit_price(ACME, 100), 400)
        self.assertEqual(unit_price(ACME, 5000), 400)

    def test_unsorted_breaks(self):
        o = Offer("S", "W", (PriceBreak(100, 400), PriceBreak(1, 500), PriceBreak(10, 450)))
        self.assertEqual(unit_price(o, 50), 450)
        self.assertEqual(unit_price(o, 100), 400)
        self.assertEqual(unit_price(o, 3), 500)

    def test_below_moq(self):
        with self.assertRaises(SupplierError):
            unit_price(ACME, 4)

    def test_no_break_applies(self):
        o = Offer("S", "W", (PriceBreak(10, 450),), moq=1)
        with self.assertRaises(SupplierError):
            unit_price(o, 9)
        self.assertEqual(unit_price(o, 10), 450)

    def test_bad_qty(self):
        for q in (0, -3, 2.0, "5", True, None):
            with self.assertRaises(SupplierError):
                unit_price(ACME, q)

    def test_rebate_not_in_unit_price(self):
        self.assertEqual(unit_price(offer("S", 460, rebate_bp=1000), 3), 460)


class BestOffer(unittest.TestCase):
    def test_rebate_wins(self):
        b = parse_offer("BOLT|W|1:460|lead=3|rebate_bp=1000")
        got = best_offer([ACME, b], "W", 12)
        self.assertEqual(got, Quote("BOLT", "W", 12, 460, 4968, 3))

    def test_plain_cheapest(self):
        got = best_offer([offer("A", 500), offer("B", 400), offer("C", 450)], "W", 10)
        self.assertEqual((got.supplier, got.unit_cents, got.total_cents), ("B", 400, 4000))
        self.assertEqual(got.qty, 10)
        self.assertEqual(got.sku, "W")

    def test_rounding_half_up(self):
        got = best_offer([offer("A", 5, rebate_bp=1000)], "W", 1)   # 4.5 -> 5
        self.assertEqual(got.total_cents, 5)
        got = best_offer([offer("A", 25, rebate_bp=2000)], "W", 3)   # 60.0 exactly
        self.assertEqual(got.total_cents, 60)
        got = best_offer([offer("A", 15, rebate_bp=3000)], "W", 1)   # 10.5 -> 11
        self.assertEqual(got.total_cents, 11)
        got = best_offer([offer("A", 14, rebate_bp=3000)], "W", 1)   # 9.8 -> 10
        self.assertEqual(got.total_cents, 10)

    def test_tie_lead_days(self):
        got = best_offer([offer("A", 100, lead_days=9), offer("B", 100, lead_days=2)], "W", 4)
        self.assertEqual(got.supplier, "B")
        self.assertEqual(got.lead_days, 2)

    def test_tie_supplier_name(self):
        got = best_offer([offer("Zed", 100, lead_days=2), offer("Abe", 100, lead_days=2)], "W", 4)
        self.assertEqual(got.supplier, "Abe")
        got = best_offer([offer("b", 100), offer("B", 100)], "W", 4)
        self.assertEqual(got.supplier, "B")

    def test_tie_input_order_same_supplier(self):
        o1 = Offer("S", "W", (PriceBreak(1, 100),))
        o2 = Offer("S", "W", (PriceBreak(1, 125),), rebate_bp=2000)   # same total 100
        self.assertEqual(best_offer([o1, o2], "W", 1).unit_cents, 100)
        self.assertEqual(best_offer([o2, o1], "W", 1).unit_cents, 125)

    def test_same_supplier_cheaper_offer_wins(self):
        o1 = Offer("S", "W", (PriceBreak(1, 100),))
        o2 = Offer("S", "W", (PriceBreak(1, 90),), rebate_bp=1000)
        self.assertEqual(best_offer([o1, o2], "W", 1).total_cents, 81)

    def test_ineligible_skipped(self):
        cheap_but_big_moq = offer("A", 100, moq=50)
        got = best_offer([cheap_but_big_moq, offer("B", 900)], "W", 10)
        self.assertEqual(got.supplier, "B")

    def test_other_sku_ignored(self):
        got = best_offer([offer("A", 1, sku="X"), offer("B", 900)], "W", 1)
        self.assertEqual(got.supplier, "B")

    def test_break_choice_changes_winner(self):
        a = parse_offer("A|W|1:100,50:60")
        b = parse_offer("B|W|1:80")
        self.assertEqual(best_offer([a, b], "W", 10).supplier, "B")
        self.assertEqual(best_offer([a, b], "W", 50).supplier, "A")

    def test_no_offer(self):
        for args in (([], "W", 1), ([ACME], "W", 3), ([ACME], "Q", 10)):
            with self.assertRaises(NoOffer):
                best_offer(*args)

    def test_bad_qty_even_without_offers(self):
        for q in (0, -1, 1.5, True):
            with self.assertRaises(SupplierError) as cm:
                best_offer([], "W", q)
            self.assertNotIsInstance(cm.exception, NoOffer)


if __name__ == "__main__":
    unittest.main()
