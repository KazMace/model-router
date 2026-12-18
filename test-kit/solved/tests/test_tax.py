import unittest

from stockroom import tax


class RoundingTests(unittest.TestCase):
    def test_div_round_half_away(self):
        self.assertEqual(tax.div_round(5, 2), 3)
        self.assertEqual(tax.div_round(-5, 2), -3)
        self.assertEqual(tax.div_round(4, 3), 1)
        self.assertEqual(tax.div_round(-4, 3), -1)
        self.assertEqual(tax.div_round(0, 7), 0)
        with self.assertRaises(ValueError):
            tax.div_round(1, 0)

    def test_tax_on_positive(self):
        self.assertEqual(tax.tax_on(1000, "standard"), 200)
        self.assertEqual(tax.tax_on(105, "reduced"), 7)    # 7.35
        self.assertEqual(tax.tax_on(50, "reduced"), 4)     # 3.5
        self.assertEqual(tax.tax_on(100, "zero"), 0)
        self.assertEqual(tax.tax_on(0, "standard"), 0)

    def test_tax_on_negative_mirrors(self):
        self.assertEqual(tax.tax_on(-105, "reduced"), -7)
        self.assertEqual(tax.tax_on(-50, "reduced"), -4)
        self.assertEqual(tax.tax_on(-50, "standard"), -10)
        self.assertEqual(tax.tax_on(-25, "super_reduced"), -1)   # -0.625

    def test_unknown_category(self):
        with self.assertRaises(ValueError):
            tax.tax_on(100, "luxury")
        with self.assertRaises(ValueError):
            tax.rate_bp("Standard")

    def test_split_gross(self):
        self.assertEqual(tax.split_gross(1000, "standard"), (833, 167))
        self.assertEqual(tax.split_gross(107, "reduced"), (100, 7))
        self.assertEqual(tax.split_gross(0, "standard"), (0, 0))
        n, t = tax.split_gross(-1000, "standard")
        self.assertEqual((n, t), (-833, -167))
        for g in range(0, 300, 7):
            n, t = tax.split_gross(g, "reduced")
            self.assertEqual(n + t, g)


class DiscountTests(unittest.TestCase):
    def test_apply_discount(self):
        self.assertEqual(tax.apply_discount(1000, 0), 1000)
        self.assertEqual(tax.apply_discount(1000, 1000), 900)
        self.assertEqual(tax.apply_discount(1005, 1000), 904)   # discount 100.5 -> 101
        self.assertEqual(tax.apply_discount(1000, 10000), 0)

    def test_discount_range(self):
        with self.assertRaises(ValueError):
            tax.apply_discount(1000, -1)
        with self.assertRaises(ValueError):
            tax.apply_discount(1000, 10001)


class InvoiceTests(unittest.TestCase):
    def test_empty(self):
        self.assertEqual(tax.invoice_totals([]),
                         {"net": 0, "tax": 0, "gross": 0, "by_category": {}})

    def test_tax_per_category_not_per_line(self):
        r = tax.invoice_totals([(1050, "reduced"), (1050, "reduced")])
        self.assertEqual(r["tax"], 147)
        self.assertEqual(r["gross"], 2247)
        self.assertEqual(r["by_category"], {"reduced": (2100, 147)})

    def test_mixed_categories(self):
        r = tax.invoice_totals([(1000, "standard"), (500, "reduced"),
                                (300, "zero"), (200, "standard")])
        self.assertEqual(r["by_category"], {"reduced": (500, 35),
                                            "standard": (1200, 240),
                                            "zero": (300, 0)})
        self.assertEqual((r["net"], r["tax"], r["gross"]), (2000, 275, 2275))

    def test_discount_then_tax(self):
        r = tax.invoice_totals([(1005, "standard")], discount_bp=1000)
        self.assertEqual(r["by_category"], {"standard": (904, 181)})  # 180.8
        self.assertEqual(r["gross"], 1085)

    def test_full_discount_allowed(self):
        r = tax.invoice_totals([(1000, "standard")], discount_bp=10000)
        self.assertEqual((r["net"], r["tax"], r["gross"]), (0, 0, 0))

    def test_export_and_credit_note(self):
        r = tax.invoice_totals([(1000, "standard")], export=True)
        self.assertEqual((r["tax"], r["gross"]), (0, 1000))
        r = tax.invoice_totals([(-1050, "reduced"), (-1050, "reduced")])
        self.assertEqual(r["tax"], -147)
        with self.assertRaises(ValueError):
            tax.invoice_totals([(100, "bogus")])


class CashTests(unittest.TestCase):
    def test_cash_round(self):
        expected = {1000: 1000, 1001: 1000, 1002: 1000, 1003: 1005, 1004: 1005,
                    1005: 1005, 0: 0, 2: 0, 3: 5}
        for cents, want in expected.items():
            self.assertEqual(tax.cash_round(cents), want, cents)

    def test_cash_round_negative(self):
        self.assertEqual(tax.cash_round(-1002), -1000)
        self.assertEqual(tax.cash_round(-1003), -1005)
        self.assertEqual(tax.cash_round(-2), 0)

    def test_effective_rate(self):
        self.assertEqual(tax.effective_rate_bp(1000, 200), 2000)
        self.assertEqual(tax.effective_rate_bp(0, 0), 0)
        self.assertEqual(tax.effective_rate_bp(-1000, -200), 2000)
        self.assertEqual(tax.effective_rate_bp(3, 1), 3333)
        self.assertEqual(tax.effective_rate_bp(200, 1), 50)  


if __name__ == "__main__":
    unittest.main()
