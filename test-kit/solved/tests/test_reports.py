import unittest

from stockroom.cli import main
from stockroom.inventory import Inventory
from stockroom.reports import report_ttl, stock_report
from stockroom.reservations import ReservationService


class ReportTests(unittest.TestCase):
    def test_report_rows(self):
        inv = Inventory()
        inv.add_item("A", 10)
        inv.add_item("B", 2)
        svc = ReservationService(inv)
        svc.reserve("A", 4, 0, 5)
        rows = stock_report(inv, svc.availability, 0, 5)
        self.assertEqual(rows[0], {"sku": "A", "stock": 10, "reserved": 4, "available": 6})
        self.assertEqual(rows[1]["available"], 2)

    def test_report_ttl(self):
        self.assertEqual(report_ttl(), 120)

    def test_cli_usage(self):
        self.assertEqual(main([]), 2)


if __name__ == "__main__":
    unittest.main()
