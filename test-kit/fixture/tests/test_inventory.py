import unittest

from stockroom.inventory import Inventory
from stockroom.locations import LocationMap


class InventoryTests(unittest.TestCase):
    def test_add_and_read(self):
        inv = Inventory()
        inv.add_item("A", 3)
        inv.add_item("A", 2)
        self.assertEqual(inv.stock_of("A"), 5)

    def test_negative_qty(self):
        with self.assertRaises(ValueError):
            Inventory().add_item("A", -1)

    def test_skus_sorted(self):
        inv = Inventory()
        inv.add_item("B", 1)
        inv.add_item("A", 1)
        self.assertEqual(inv.skus(), ["A", "B"])

    def test_locations(self):
        loc = LocationMap()
        loc.assign("A", "B12")
        self.assertEqual(loc.lookup("A"), "B12")
        self.assertIsNone(loc.lookup("Z"))


if __name__ == "__main__":
    unittest.main()
