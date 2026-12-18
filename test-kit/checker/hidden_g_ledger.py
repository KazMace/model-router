import unittest
from decimal import Decimal

from stockroom.ledger import Ledger
from stockroom.ledger_rules import NegativeBalance


class HiddenLedger(unittest.TestCase):
    def test_float_sum_is_exact(self):
        led = Ledger()
        for q in (0.1, 0.2):
            led.record("OIL", "receipt", q)
        led.record("OIL", "issue", 0.3)
        self.assertEqual(led.balance("OIL"), 0)
        self.assertEqual(led.balances(), {})

    def test_issue_whole_stock_in_float_pieces(self):
        # 0.3 received, then 0.1 and 0.2 issued: must not look negative
        led = Ledger()
        led.record("OIL", "receipt", 0.3)
        led.record("OIL", "issue", 0.1)
        led.record("OIL", "issue", 0.2)
        self.assertEqual(led.balance("OIL"), 0)

    def test_issue_exact_stock_in_one_go(self):
        led = Ledger()
        led.record("X", "receipt", 0.1)
        led.record("X", "receipt", 0.2)
        led.record("X", "issue", 0.3)  # would raise if books held 0.30000000000000001665
        led.record("X", "receipt", 1.1)
        led.record("X", "issue", 1.1)
        self.assertEqual(led.balance("X"), 0)

    def test_running_balance_in_history_is_exact(self):
        led = Ledger()
        led.record("A", "receipt", 0.1)
        led.record("A", "receipt", 0.2)
        led.record("A", "issue", 0.3)
        self.assertEqual([e.running for e in led.history("A")],
                         [Decimal("0.1"), Decimal("0.3"), Decimal("0")])

    def test_entry_quantities_are_the_decimal_text(self):
        led = Ledger()
        e = led.record("A", "receipt", 0.7)
        self.assertEqual(e.qty, Decimal("0.7"))
        e = led.record("A", "issue", 0.1)
        self.assertEqual(e.qty, Decimal("-0.1"))
        self.assertEqual(e.running, Decimal("0.6"))

    def test_many_small_receipts(self):
        led = Ledger()
        for _ in range(10):
            led.record("W", "receipt", 0.1)
        self.assertEqual(led.balance("W"), 1)
        led.record("W", "issue", 1)
        self.assertEqual(led.balance("W"), 0)
        self.assertEqual(led.balances(), {})

    def test_total_by_kind_and_snapshot(self):
        led = Ledger()
        led.record("A", "receipt", 0.1)
        led.record("A", "receipt", 0.2)
        led.record("B", "receipt", 2.5)
        self.assertEqual(led.total_by_kind("receipt"), Decimal("2.8"))
        self.assertEqual(led.snapshot(), "A 0.3\nB 2.5")

    def test_reconcile_against_exact_count(self):
        led = Ledger()
        led.record("A", "receipt", 0.1)
        led.record("A", "receipt", 0.2)
        self.assertEqual(led.reconcile({"A": "0.3"}), {})
        self.assertEqual(led.reconcile({"A": 0.3}), {})
        led.apply_count({"A": "0.3"})
        self.assertEqual(len(led.history()), 2)

    def test_low_stock_boundary(self):
        led = Ledger()
        led.record("A", "receipt", 0.1)
        led.record("A", "receipt", 0.2)
        self.assertEqual(led.low_stock("0.3"), [])
        self.assertEqual(led.low_stock(0.4), ["A"])

    def test_strings_ints_decimals_unchanged(self):
        led = Ledger()
        led.record("A", "receipt", "2.50")
        led.record("A", "receipt", Decimal("0.25"))
        led.record("A", "issue", 1)
        self.assertEqual(led.balance("A"), Decimal("1.75"))
        with self.assertRaises(NegativeBalance):
            led.record("A", "issue", 2)

    def test_balance_type_is_decimal(self):
        led = Ledger()
        led.record("A", "receipt", 3)
        self.assertIsInstance(led.balance("A"), Decimal)


if __name__ == "__main__":
    unittest.main()
