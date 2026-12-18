import unittest

from stockroom import batch_policy, batch_window
from stockroom.batch_policy import BatchPolicy
from stockroom.batching import Batcher, Order


def order(oid, hhmm, service="standard", weight=100):
    return Order(oid, service, batch_window.parse("2025-03-04 " + hhmm), weight)


EXPRESS3 = [order("E%d" % i, "08:%02d" % i, "express") for i in range(3)]


class HiddenBatching(unittest.TestCase):
    def test_two_policies_do_not_share_caps(self):
        a = BatchPolicy().set_cap("express", 5)
        b = BatchPolicy()
        self.assertEqual(a.cap_for("express"), 5)
        self.assertEqual(b.cap_for("express"), 2)

    def test_default_caps_constant_never_changes(self):
        before = dict(batch_policy.DEFAULT_CAPS)
        BatchPolicy().set_cap("standard", 9).set_cap("freight", 7)
        self.assertEqual(batch_policy.DEFAULT_CAPS, before)

    def test_caller_dict_is_not_modified(self):
        mine = {"standard": 3}
        p = BatchPolicy(mine)
        p.set_cap("standard", 1)
        p.set_cap("express", 1)
        self.assertEqual(mine, {"standard": 3})
        self.assertEqual(p.cap_for("standard"), 1)

    def test_two_policies_from_one_dict_are_independent(self):
        shared = {"standard": 4, "express": 2}
        p, q = BatchPolicy(shared), BatchPolicy(shared)
        p.set_cap("express", 1)
        self.assertEqual(q.cap_for("express"), 2)

    def test_with_max_weight_does_not_tie_policies_together(self):
        base = BatchPolicy()
        light = base.with_max_weight(200)
        light.set_cap("standard", 1)
        self.assertEqual(base.cap_for("standard"), 4)
        self.assertEqual(light.max_weight, 200)
        self.assertEqual(base.max_weight, 500)

    def test_later_batcher_sees_default_caps(self):
        Batcher(BatchPolicy().set_cap("express", 3))
        Batcher(BatchPolicy().set_cap("express", 3))
        self.assertEqual([len(b.orders) for b in Batcher().build(EXPRESS3)], [2, 1])
        self.assertEqual([len(b.orders) for b in Batcher(BatchPolicy()).build(EXPRESS3)], [2, 1])

    def test_loose_policy_still_applies_to_its_own_batcher(self):
        loose = Batcher(BatchPolicy().set_cap("express", 3))
        self.assertEqual([len(b.orders) for b in loose.build(EXPRESS3)], [3])
        self.assertEqual([len(b.orders) for b in loose.build(EXPRESS3)], [3])

    def test_set_cap_validation_and_chaining(self):
        p = BatchPolicy()
        self.assertIs(p.set_cap("standard", 2), p)
        with self.assertRaises(ValueError):
            p.set_cap("standard", 0)
        self.assertEqual(p.cap_for("standard"), 2)

    def test_unknown_service_uses_standard_cap(self):
        self.assertEqual(BatchPolicy().cap_for("drone"), 4)
        p = BatchPolicy().set_cap("standard", 3)
        self.assertEqual(p.cap_for("drone"), 3)
        self.assertEqual(BatchPolicy().cap_for("drone"), 4)

    def test_describe_shows_own_caps(self):
        BatchPolicy().set_cap("freight", 6)
        self.assertEqual(BatchPolicy().describe(),
                         "caps(express=2, freight=1, standard=4) weight<=500")

    def test_window_helpers_unchanged(self):
        a = batch_window.parse("2025-03-04 09:59")
        b = batch_window.parse("2025-03-04 10:00")
        self.assertFalse(batch_window.same_window(a, b))
        self.assertEqual(batch_window.label(b), "2025-03-04 10:00-12:00")
        self.assertEqual(Batcher().counts_by_service(EXPRESS3), {"express": 2})


if __name__ == "__main__":
    unittest.main()
