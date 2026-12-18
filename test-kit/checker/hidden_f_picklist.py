import unittest
from stockroom.picklist import Bin, OrderLine, Pick, PicklistError, ShortageError, allocate, route


def L(sku, qty, oid="o1"):
    return OrderLine(oid, sku, qty)


class Allocate(unittest.TestCase):
    def test_empty(self):
        self.assertEqual(allocate([], []), [])
        self.assertEqual(allocate([], [Bin("W", "A-01-1", 4)]), [])

    def test_single_bin_partial(self):
        self.assertEqual(allocate([L("W", 3)], [Bin("W", "A-01-1", 10)]), [Pick("W", "A-01-1", 3)])

    def test_demand_summed_across_orders(self):
        got = allocate([L("W", 3, "o1"), L("W", 4, "o2")], [Bin("W", "A-01-1", 10)])
        self.assertEqual(got, [Pick("W", "A-01-1", 7)])

    def test_smallest_bin_first_then_location(self):
        bins = [Bin("W", "A-02-1", 5), Bin("W", "A-01-1", 5), Bin("W", "B-01-1", 2)]
        got = allocate([L("W", 3, "o1"), L("W", 5, "o2")], bins)
        self.assertEqual(got, [Pick("W", "B-01-1", 2), Pick("W", "A-01-1", 5), Pick("W", "A-02-1", 1)])

    def test_tie_by_location_tuple_numeric_shelf(self):
        bins = [Bin("W", "A-10-1", 5), Bin("W", "A-2-1", 5)]
        self.assertEqual(allocate([L("W", 1)], bins), [Pick("W", "A-2-1", 1)])
        bins = [Bin("W", "A-01-2", 5), Bin("W", "A-01-1", 5), Bin("W", "B-01-1", 5)]
        self.assertEqual(allocate([L("W", 1)], bins), [Pick("W", "A-01-1", 1)])

    def test_stops_when_met(self):
        bins = [Bin("W", "A-01-1", 2), Bin("W", "A-02-1", 2), Bin("W", "A-03-1", 2)]
        got = allocate([L("W", 4)], bins)
        self.assertEqual(got, [Pick("W", "A-01-1", 2), Pick("W", "A-02-1", 2)])

    def test_same_location_bins_merged(self):
        bins = [Bin("W", "A-01-1", 2), Bin("W", "A-01-1", 3), Bin("W", "A-02-1", 4)]
        got = allocate([L("W", 5)], bins)
        self.assertEqual(got, [Pick("W", "A-02-1", 4), Pick("W", "A-01-1", 1)])

    def test_zero_qty_bin_ignored(self):
        bins = [Bin("W", "A-01-1", 0), Bin("W", "A-02-1", 3)]
        self.assertEqual(allocate([L("W", 3)], bins), [Pick("W", "A-02-1", 3)])

    def test_skus_in_ascending_order(self):
        bins = [Bin("Z", "A-01-1", 5), Bin("B", "A-02-1", 5), Bin("M", "A-03-1", 5)]
        got = allocate([L("Z", 1), L("B", 2), L("M", 3)], bins)
        self.assertEqual([p.sku for p in got], ["B", "M", "Z"])
        self.assertEqual([p.qty for p in got], [2, 3, 1])

    def test_shortage_lists_all_short_skus(self):
        with self.assertRaises(ShortageError) as cm:
            allocate([L("X", 4), L("Y", 1), L("Z", 2)],
                     [Bin("X", "A-01-1", 3), Bin("Z", "A-02-1", 2)])
        self.assertEqual(cm.exception.shortages, {"X": 1, "Y": 1})

    def test_shortage_is_picklist_error(self):
        with self.assertRaises(PicklistError):
            allocate([L("X", 1)], [])

    def test_validation_beats_shortage(self):
        with self.assertRaises(PicklistError) as cm:
            allocate([L("X", 5), L("Y", 0)], [Bin("X", "A-01-1", 1)])
        self.assertNotIsInstance(cm.exception, ShortageError)
        with self.assertRaises(PicklistError) as cm:
            allocate([L("X", 5)], [Bin("X", "bad", 1)])
        self.assertNotIsInstance(cm.exception, ShortageError)

    def test_inputs_not_modified(self):
        lines, bins = [L("W", 1)], [Bin("W", "A-01-1", 1)]
        allocate(lines, bins)
        self.assertEqual(lines, [L("W", 1)])
        self.assertEqual(bins, [Bin("W", "A-01-1", 1)])


class Route(unittest.TestCase):
    def locs(self, *locations):
        return [p.location for p in route([Pick("s", x, 1) for x in locations])]

    def test_empty(self):
        self.assertEqual(route([]), [])

    def test_serpentine(self):
        got = self.locs("B-09-1", "A-09-1", "B-01-1", "A-01-1")
        self.assertEqual(got, ["A-01-1", "A-09-1", "B-09-1", "B-01-1"])

    def test_three_aisles(self):
        got = self.locs("C-01-1", "C-02-1", "B-01-1", "B-02-1", "A-01-1", "A-02-1")
        self.assertEqual(got, ["A-01-1", "A-02-1", "B-02-1", "B-01-1", "C-01-1", "C-02-1"])

    def test_rank_uses_present_aisles_only(self):
        got = self.locs("A-01-1", "C-01-1", "C-02-1", "E-01-1", "E-02-1")
        self.assertEqual(got, ["A-01-1", "C-02-1", "C-01-1", "E-01-1", "E-02-1"])

    def test_level_ascending_in_descending_aisle(self):
        got = self.locs("A-01-1", "B-05-3", "B-05-1", "B-07-2")
        self.assertEqual(got, ["A-01-1", "B-07-2", "B-05-1", "B-05-3"])

    def test_numeric_shelf_and_string_aisle_order(self):
        got = self.locs("AA-01-1", "B-02-1", "B-10-1")
        self.assertEqual(got, ["AA-01-1", "B-10-1", "B-02-1"])

    def test_same_location_tie_by_sku(self):
        picks = [Pick("Y", "A-01-1", 1), Pick("X", "A-01-1", 2)]
        self.assertEqual([p.sku for p in route(picks)], ["X", "Y"])

    def test_bad_location(self):
        with self.assertRaises(PicklistError):
            route([Pick("s", "nope", 1)])

    def test_new_list(self):
        picks = [Pick("s", "B-01-1", 1), Pick("s", "A-01-1", 1)]
        out = route(picks)
        self.assertEqual(picks[0].location, "B-01-1")
        self.assertIsNot(out, picks)


if __name__ == "__main__":
    unittest.main()
