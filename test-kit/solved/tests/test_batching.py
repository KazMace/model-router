import unittest
from datetime import datetime

from stockroom import batch_window
from stockroom.batch_policy import BatchPolicy
from stockroom.batching import Batcher, Order


def at(text):
    return batch_window.parse("2025-03-04 " + text)


def order(oid, hhmm, service="standard", weight=100):
    return Order(oid, service, at(hhmm), weight)


class BatchingTests(unittest.TestCase):
    def test_same_service_and_window_share_a_batch(self):
        batches = Batcher().build([order("A", "10:05"), order("B", "11:59")])
        self.assertEqual([b.ids for b in batches], [["A", "B"]])

    def test_window_boundary_belongs_to_the_next_window(self):
        batches = Batcher().build([order("A", "09:59"), order("B", "10:00")])
        self.assertEqual([b.ids for b in batches], [["A"], ["B"]])
        self.assertEqual(batches[1].window, "2025-03-04T10:00")

    def test_services_are_not_mixed(self):
        batches = Batcher().build([order("A", "10:00"), order("B", "10:00", "freight")])
        self.assertEqual(sorted(b.service for b in batches), ["freight", "standard"])

    def test_standard_cap_splits_a_window(self):
        orders = [order("O%d" % i, "10:%02d" % i) for i in range(5)]
        batches = Batcher().build(orders)
        self.assertEqual([len(b.orders) for b in batches], [4, 1])
        self.assertEqual([b.number for b in batches], [1, 2])

    def test_weight_limit_splits_a_batch(self):
        orders = [order("A", "10:00", weight=300), order("B", "10:01", weight=300),
                  order("C", "10:02", weight=150)]
        batches = Batcher().build(orders)
        self.assertEqual([b.ids for b in batches], [["A"], ["B", "C"]])

    def test_input_order_does_not_matter(self):
        a, b, c = order("A", "10:00"), order("B", "10:30"), order("C", "10:30")
        self.assertEqual(Batcher().summary([c, a, b]), Batcher().summary([b, c, a]))
        self.assertEqual(Batcher().summary([c, a, b]),
                         ["#1 standard 2025-03-04T10:00 A,B,C"])

    def test_explicit_caps_and_wide_windows(self):
        policy = BatchPolicy(caps={"standard": 2})
        batcher = Batcher(policy, width=360)
        orders = [order("A", "06:00"), order("B", "11:00"), order("C", "11:30")]
        self.assertEqual(batcher.summary(orders),
                         ["#1 standard 2025-03-04T06:00 A,B", "#2 standard 2025-03-04T06:00 C"])

    def test_cap_change_on_one_batcher_stays_there(self):
        loose = Batcher(BatchPolicy().set_cap("express", 3))
        orders = [order("E%d" % i, "08:%02d" % i, "express") for i in range(3)]
        self.assertEqual(len(loose.build(orders)), 1)
        normal = Batcher()
        self.assertEqual([len(b.orders) for b in normal.build(orders)], [2, 1])


if __name__ == "__main__":
    unittest.main()
