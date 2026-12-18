import unittest
from decimal import Decimal

from stockroom.ledger import Ledger
from stockroom.ledger_rules import InvalidMovement, NegativeBalance


class LedgerTests(unittest.TestCase):
    def test_receipt_and_issue(self):
        led = Ledger()
        led.record("A1", "receipt", 10)
        led.record("A1", "issue", 4)
        self.assertEqual(led.balance("A1"), 6)
        self.assertEqual(led.balance("NOPE"), 0)

    def test_sku_is_normalized(self):
        led = Ledger()
        led.record(" a1 ", "receipt", 5)
        led.record("A1", "receipt", 2)
        self.assertEqual(led.balance("a1"), 7)
        self.assertEqual(list(led.balances()), ["A1"])

    def test_issue_beyond_stock_is_refused(self):
        led = Ledger()
        led.record("A1", "receipt", 3)
        with self.assertRaises(NegativeBalance):
            led.record("A1", "issue", 4)
        self.assertEqual(led.balance("A1"), 3)
        self.assertEqual(len(led.history()), 1)

    def test_bad_input(self):
        led = Ledger()
        with self.assertRaises(InvalidMovement):
            led.record("A1", "teleport", 1)
        with self.assertRaises(InvalidMovement):
            led.record("A1", "receipt", -1)
        with self.assertRaises(InvalidMovement):
            led.record("A1", "receipt", "lots")

    def test_adjust_may_be_negative(self):
        led = Ledger()
        led.record("A1", "receipt", 5)
        led.record("A1", "adjust", -2)
        self.assertEqual(led.balance("A1"), 3)

    def test_history_has_running_balance(self):
        led = Ledger()
        led.record("A1", "receipt", "1.5")
        led.record("B2", "receipt", 9)
        led.record("A1", "receipt", 0.25)
        led.record("A1", "issue", 1)
        self.assertEqual([e.running for e in led.history("A1")],
                         [Decimal("1.5"), Decimal("1.75"), Decimal("0.75")])
        self.assertEqual([e.seq for e in led.history()], [1, 2, 3, 4])

    def test_stock_count_reconciliation(self):
        led = Ledger()
        led.record("A1", "receipt", 10)
        led.record("B2", "receipt", 4)
        self.assertEqual(led.reconcile({"a1": 10, "B2": 3, "C3": 1}),
                         {"B2": Decimal(-1), "C3": Decimal(1)})
        led.apply_count({"B2": 3})
        self.assertEqual(led.balance("B2"), 3)

    def test_fractional_receipts_and_issue_net_to_zero(self):
        led = Ledger()
        led.record("OIL", "receipt", 0.1)
        led.record("OIL", "receipt", 0.2)
        led.record("OIL", "issue", 0.3)
        self.assertEqual(led.balance("OIL"), Decimal("0"))
        self.assertEqual(led.balances(), {})


if __name__ == "__main__":
    unittest.main()
