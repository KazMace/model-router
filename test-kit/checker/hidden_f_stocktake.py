import unittest
from decimal import Decimal
from stockroom.stocktake import Count, StocktakeError, Variance, merge_counts, reconcile


class Merge(unittest.TestCase):
    def test_empty(self):
        self.assertEqual(merge_counts([]), {})

    def test_add_same_key(self):
        got = merge_counts([Count("W", "A", 3), Count("W", "A", 4), Count("W", "B", 1)])
        self.assertEqual(got, {("W", "A"): 7, ("W", "B"): 1})

    def test_recount_replaces(self):
        got = merge_counts([Count("W", "A", 3), Count("W", "A", 9, True), Count("W", "A", 2)])
        self.assertEqual(got, {("W", "A"): 11})

    def test_recount_alone_and_double_recount(self):
        self.assertEqual(merge_counts([Count("W", "A", 5, True)]), {("W", "A"): 5})
        got = merge_counts([Count("W", "A", 5, True), Count("W", "A", 1, True)])
        self.assertEqual(got, {("W", "A"): 1})

    def test_recount_only_its_key(self):
        got = merge_counts([Count("W", "A", 3), Count("W", "B", 3), Count("W", "A", 1, True)])
        self.assertEqual(got, {("W", "A"): 1, ("W", "B"): 3})

    def test_recount_zero(self):
        got = merge_counts([Count("W", "A", 3), Count("W", "A", 0, True)])
        self.assertEqual(got, {("W", "A"): 0})

    def test_bad_qty(self):
        for q in (-1, 1.5, "3", True):
            with self.assertRaises(StocktakeError):
                merge_counts([Count("W", "A", q)])


class Reconcile(unittest.TestCase):
    def test_spec_example(self):
        got = reconcile({"W": 10, "X": 100, "Y": 0}, {("W", "A"): 7, ("X", "A"): 95, ("X", "B"): 3}, 5)
        self.assertEqual(got, [Variance("W", 10, 7, -3, Decimal("-30.0"), "short"),
                               Variance("X", 100, 98, -2, Decimal("-2.0"), "ok"),
                               Variance("Y", 0, 0, 0, None, "ok")])

    def test_zero_tolerance_default(self):
        got = reconcile({"W": 10, "X": 5}, {("W", "A"): 11, ("X", "A"): 5})
        self.assertEqual([(v.sku, v.status) for v in got], [("W", "over"), ("X", "ok")])

    def test_sum_over_locations(self):
        got = reconcile({"W": 10}, {("W", "A"): 4, ("W", "B"): 6})
        self.assertEqual(got, [Variance("W", 10, 10, 0, Decimal("0.0"), "ok")])

    def test_unexpected_sku(self):
        got = reconcile({}, {("N", "A"): 2})
        self.assertEqual(got, [Variance("N", 0, 2, 2, None, "over")])
        got = reconcile({}, {("N", "A"): 2}, 50)
        self.assertEqual(got[0].status, "over")

    def test_uncounted_sku(self):
        got = reconcile({"M": 4}, {})
        self.assertEqual(got, [Variance("M", 4, 0, -4, Decimal("-100.0"), "short")])

    def test_empty(self):
        self.assertEqual(reconcile({}, {}), [])

    def test_tolerance_boundary_inclusive(self):
        self.assertEqual(reconcile({"W": 100}, {("W", "A"): 95}, 5)[0].status, "ok")
        self.assertEqual(reconcile({"W": 100}, {("W", "A"): 94}, 5)[0].status, "short")
        self.assertEqual(reconcile({"W": 100}, {("W", "A"): 105}, 5)[0].status, "ok")
        self.assertEqual(reconcile({"W": 100}, {("W", "A"): 106}, 5)[0].status, "over")

    def test_tolerance_types(self):
        for tol in (5, 5.0, "5", Decimal("5")):
            self.assertEqual(reconcile({"W": 100}, {("W", "A"): 95}, tol)[0].status, "ok")
        self.assertEqual(reconcile({"W": 10}, {("W", "A"): 9}, 10)[0].status, "ok")
        self.assertEqual(reconcile({"W": 10}, {("W", "A"): 9}, 9.9)[0].status, "short")
        self.assertEqual(reconcile({"W": 3}, {("W", "A"): 2}, "33.3")[0].status, "short")
        self.assertEqual(reconcile({"W": 3}, {("W", "A"): 2}, "33.4")[0].status, "ok")

    def test_bad_tolerance(self):
        for tol in (-1, "-0.5", "abc", None, float("nan"), float("inf")):
            with self.assertRaises(StocktakeError):
                reconcile({"W": 1}, {("W", "A"): 1}, tol)
        with self.assertRaises(StocktakeError):
            reconcile({}, {}, -1)

    def test_pct_rounding_half_away_from_zero(self):
        got = reconcile({"P": 2000, "Q": 2000}, {("P", "A"): 2003, ("Q", "A"): 1997})
        by = {v.sku: v.pct for v in got}
        self.assertEqual(by["P"], Decimal("0.2"))
        self.assertEqual(by["Q"], Decimal("-0.2"))
        got = reconcile({"R": 3}, {("R", "A"): 4})
        self.assertEqual(got[0].pct, Decimal("33.3"))

    def test_sort_order(self):
        exp = {"b": 10, "a": 10, "c": 10, "d": 10}
        cnt = {("b", "L"): 7, ("a", "L"): 7, ("c", "L"): 14, ("d", "L"): 10}
        got = reconcile(exp, cnt)
        self.assertEqual([v.sku for v in got], ["c", "a", "b", "d"])
        self.assertEqual([v.status for v in got], ["over", "short", "short", "ok"])

    def test_bad_quantities(self):
        with self.assertRaises(StocktakeError):
            reconcile({"W": -1}, {})
        with self.assertRaises(StocktakeError):
            reconcile({}, {("W", "A"): -2})
        with self.assertRaises(StocktakeError):
            reconcile({"W": 1.5}, {})


if __name__ == "__main__":
    unittest.main()
