import unittest

from stockroom.availability import Availability
from stockroom.cache import make_key
from stockroom.errors import InvalidWindow, UnknownSku
from stockroom.inventory import Inventory
from stockroom.models import Reservation
from stockroom.store import ReservationStore


class AvailabilityTests(unittest.TestCase):
    def setUp(self):
        self.inv = Inventory()
        self.inv.add_item("A", 10)
        self.store = ReservationStore()
        self.av = Availability(self.inv, self.store)

    def test_no_reservations(self):
        self.assertEqual(self.av.available("A", 0, 10), 10)

    def test_half_open_boundary(self):
        self.store.add(Reservation("R1", "A", 4, 0, 5))
        self.assertEqual(self.av.available("A", 5, 10), 10)
        self.assertEqual(self.av.available("A", 4, 10), 6)

    def test_unknown_sku(self):
        with self.assertRaises(UnknownSku):
            self.av.available("Z", 0, 1)

    def test_bad_window(self):
        with self.assertRaises(InvalidWindow):
            self.av.available("A", 3, 3)

    def test_repeat_query_hits_cache(self):
        self.av.available("A", 0, 10)
        self.av.available("A", 0, 10)
        self.assertEqual(self.av.cache.hits, 1)

    def test_make_key_positional(self):
        self.assertEqual(make_key("x", 1), make_key("x", 1))
        self.assertNotEqual(make_key("x", 1), make_key("x", 2))


if __name__ == "__main__":
    unittest.main()
