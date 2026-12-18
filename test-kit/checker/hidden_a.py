import unittest

from stockroom.errors import InsufficientStock, InvalidWindow, UnknownReservation
from stockroom.inventory import Inventory
from stockroom.reservations import ReservationService


def make(stock=None):
    inv = Inventory()
    for sku, qty in (stock or {"A": 10, "B": 10}).items():
        inv.add_item(sku, qty)
    return ReservationService(inv)


class HiddenA(unittest.TestCase):
    def test_query_then_extend(self):
        s = make()
        r = s.reserve("A", 6, 0, 5)
        self.assertEqual(s.availability.available("A", 0, 10), 4)
        s.extend(r.id, 10)
        self.assertEqual(r.end, 10)

    def test_failed_extend_then_plain_query(self):
        s = make()
        r1 = s.reserve("A", 6, 0, 5)
        s.reserve("A", 5, 5, 10)
        with self.assertRaises(InsufficientStock):
            s.extend(r1.id, 10)
        self.assertEqual(s.availability.available("A", 0, 10), 0)
        self.assertFalse(s.can_reserve("A", 1, 0, 10))

    def test_failed_extend_then_reserve_must_fail(self):
        s = make()
        r1 = s.reserve("A", 6, 0, 5)
        s.reserve("A", 5, 5, 10)
        with self.assertRaises(InsufficientStock):
            s.extend(r1.id, 10)
        with self.assertRaises(InsufficientStock):
            s.reserve("A", 1, 0, 10)

    def test_alternating_ignore_ids(self):
        s = make()
        r1 = s.reserve("A", 2, 0, 5)
        r2 = s.reserve("A", 3, 0, 5)
        av = s.availability
        self.assertEqual(av.available("A", 0, 5, ignore_id=r1.id), 7)
        self.assertEqual(av.available("A", 0, 5, ignore_id=r2.id), 8)
        self.assertEqual(av.available("A", 0, 5), 5)
        self.assertEqual(av.available("A", 0, 5, ignore_id=r1.id), 7)
        self.assertEqual(av.available("A", 0, 5, ignore_id="nope"), 5)

    def test_ignore_first_then_plain(self):
        s = make()
        r1 = s.reserve("A", 6, 0, 5)
        self.assertEqual(s.availability.available("A", 0, 5, ignore_id=r1.id), 10)
        self.assertEqual(s.availability.available("A", 0, 5), 4)
        self.assertEqual(s.availability.reserved("A", 0, 5), 6)

    def test_reschedule_after_query(self):
        s = make()
        r1 = s.reserve("A", 4, 0, 5)
        s.reserve("A", 5, 5, 8)
        self.assertEqual(s.availability.available("A", 2, 8), 1)
        s.reschedule(r1.id, 2, 8)
        self.assertEqual((r1.start, r1.end), (2, 8))

    def test_reschedule_failure_then_query(self):
        s = make()
        r1 = s.reserve("A", 6, 0, 5)
        s.reserve("A", 5, 5, 8)
        with self.assertRaises(InsufficientStock):
            s.reschedule(r1.id, 2, 8)
        self.assertEqual(s.availability.available("A", 2, 8), 0)
        self.assertEqual(s.availability.available("A", 0, 5), 4)

    def test_extend_succeeds_after_competitor_cancelled(self):
        s = make()
        r1 = s.reserve("A", 6, 0, 5)
        r2 = s.reserve("A", 5, 5, 10)
        with self.assertRaises(InsufficientStock):
            s.extend(r1.id, 10)
        s.cancel(r2.id)
        s.extend(r1.id, 10)
        self.assertEqual(r1.end, 10)
        self.assertEqual(s.availability.available("A", 0, 10), 4)

    def test_other_sku_unaffected(self):
        s = make()
        ra = s.reserve("A", 6, 0, 5)
        s.reserve("B", 3, 0, 5)
        self.assertEqual(s.availability.available("B", 0, 10), 7)
        self.assertEqual(s.availability.available("A", 0, 10), 4)
        s.extend(ra.id, 10)
        self.assertEqual(s.availability.available("B", 0, 10), 7)

    def test_two_services_do_not_share_cache(self):
        s1, s2 = make(), make()
        r = s1.reserve("A", 6, 0, 5)
        self.assertEqual(s1.availability.available("A", 0, 10), 4)
        self.assertEqual(s2.availability.available("A", 0, 10), 10)
        s1.extend(r.id, 10)

    # normal behaviour
    def test_adjacent_full_windows(self):
        s = make()
        s.reserve("A", 10, 0, 5)
        s.reserve("A", 10, 5, 10)
        with self.assertRaises(InsufficientStock):
            s.reserve("A", 1, 4, 6)

    def test_extend_must_be_later(self):
        s = make()
        r = s.reserve("A", 1, 0, 5)
        with self.assertRaises(InvalidWindow):
            s.extend(r.id, 5)

    def test_unknown_ids(self):
        s = make()
        with self.assertRaises(UnknownReservation):
            s.extend("R7", 9)

    def test_cancel_then_reserve_again(self):
        s = make()
        r = s.reserve("A", 10, 0, 5)
        self.assertEqual(s.availability.available("A", 0, 5), 0)
        s.cancel(r.id)
        self.assertEqual(s.availability.available("A", 0, 5), 10)
        s.reserve("A", 10, 0, 5)

    def test_reserve_extend_chain(self):
        s = make()
        r = s.reserve("A", 5, 0, 2)
        for end in (4, 6, 8, 10):
            self.assertEqual(s.availability.available("A", 0, end), 5)
            s.extend(r.id, end)
        self.assertEqual(s.availability.reserved("A", 0, 10), 5)


if __name__ == "__main__":
    unittest.main()
