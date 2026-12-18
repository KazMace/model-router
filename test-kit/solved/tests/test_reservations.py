import unittest

from stockroom.errors import InsufficientStock, InvalidWindow, UnknownReservation
from stockroom.inventory import Inventory
from stockroom.reservations import ReservationService


def make_service():
    inv = Inventory()
    inv.add_item("A", 10)
    inv.add_item("B", 4)
    return ReservationService(inv)


class ReservationTests(unittest.TestCase):
    def setUp(self):
        self.svc = make_service()

    def test_reserve_reduces_availability(self):
        self.svc.reserve("A", 3, 0, 10)
        self.assertEqual(self.svc.availability.available("A", 0, 10), 7)

    def test_reserve_too_much_fails(self):
        with self.assertRaises(InsufficientStock):
            self.svc.reserve("B", 5, 0, 10)

    def test_adjacent_windows_do_not_conflict(self):
        self.svc.reserve("B", 4, 0, 5)
        self.svc.reserve("B", 4, 5, 10)
        self.assertEqual(len(self.svc.store.all()), 2)

    def test_overlapping_windows_conflict(self):
        self.svc.reserve("B", 3, 0, 6)
        with self.assertRaises(InsufficientStock):
            self.svc.reserve("B", 2, 5, 10)

    def test_cancel_frees_stock(self):
        r = self.svc.reserve("A", 10, 0, 5)
        self.assertFalse(self.svc.can_reserve("A", 1, 0, 5))
        self.svc.cancel(r.id)
        self.assertTrue(self.svc.can_reserve("A", 10, 0, 5))

    def test_unknown_reservation(self):
        with self.assertRaises(UnknownReservation):
            self.svc.cancel("R99")

    def test_empty_window_rejected(self):
        with self.assertRaises(InvalidWindow):
            self.svc.reserve("A", 1, 5, 5)

    def test_extend_into_free_time(self):
        r = self.svc.reserve("A", 4, 0, 5)
        self.svc.extend(r.id, 8)
        self.assertEqual(r.end, 8)

    def test_extend_blocked_by_other_reservation(self):
        r = self.svc.reserve("B", 3, 0, 5)
        self.svc.reserve("B", 2, 5, 10)
        with self.assertRaises(InsufficientStock):
            self.svc.extend(r.id, 10)

    def test_extend_after_checking_availability(self):
        r = self.svc.reserve("A", 6, 0, 5)
        self.assertEqual(self.svc.availability.available("A", 0, 10), 4)
        self.svc.extend(r.id, 10)
        self.assertEqual(r.end, 10)


if __name__ == "__main__":
    unittest.main()
