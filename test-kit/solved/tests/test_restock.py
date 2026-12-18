import unittest

from stockroom import restock as rs


def item(sku, **kw):
    base = dict(sku=sku, on_hand=0, on_order=0, weekly_demand=14, lead_days=5,
                safety_days=2, review_days=7)
    base.update(kw)
    return base


class DemandTests(unittest.TestCase):
    def test_demand_over_rounds_up(self):
        self.assertEqual(rs.demand_over(14, 7), 14)
        self.assertEqual(rs.demand_over(10, 3), 5)      # 4.28
        self.assertEqual(rs.demand_over(1, 1), 1)
        self.assertEqual(rs.demand_over(0, 9), 0)
        self.assertEqual(rs.demand_over(5, 0), 0)

    def test_points(self):
        self.assertEqual(rs.reorder_point(14, 5, 2), 14)
        self.assertEqual(rs.reorder_point(10, 4, 0), 6)  # 5.71
        self.assertEqual(rs.target_level(14, 5, 2, 7), 28)
        self.assertEqual(rs.target_level(10, 4, 0, 0), 6)

    def test_errors(self):
        with self.assertRaises(ValueError):
            rs.demand_over(-1, 3)
        with self.assertRaises(ValueError):
            rs.reorder_point(5, -1, 0)
        with self.assertRaises(TypeError):
            rs.target_level(5, 1.5, 0, 0)


class ReorderTests(unittest.TestCase):
    def test_boundary_is_inclusive(self):
        self.assertTrue(rs.should_reorder(10, 4, 14))
        self.assertTrue(rs.should_reorder(5, 0, 14))
        self.assertFalse(rs.should_reorder(10, 5, 14))

    def test_backorders(self):
        self.assertTrue(rs.should_reorder(-20, 5, 0))
        self.assertFalse(rs.should_reorder(-20, 40, 0))
        with self.assertRaises(ValueError):
            rs.should_reorder(5, -1, 3)


class OrderQuantityTests(unittest.TestCase):
    def test_simple_need(self):
        self.assertEqual(rs.order_quantity(10, 0, 28), 18)
        self.assertEqual(rs.order_quantity(10, 8, 28), 10)
        self.assertEqual(rs.order_quantity(28, 0, 28), 0)
        self.assertEqual(rs.order_quantity(30, 0, 28), 0)

    def test_negative_stock_adds_need(self):
        self.assertEqual(rs.order_quantity(-5, 0, 28), 33)

    def test_pack_rounding(self):
        self.assertEqual(rs.order_quantity(10, 0, 28, pack_size=6), 18)
        self.assertEqual(rs.order_quantity(9, 0, 28, pack_size=6), 24)
        self.assertEqual(rs.order_quantity(27, 0, 28, pack_size=12), 12)

    def test_min_order(self):
        self.assertEqual(rs.order_quantity(27, 0, 28, min_order=10), 10)
        self.assertEqual(rs.order_quantity(27, 0, 28, pack_size=6, min_order=10), 12)
        self.assertEqual(rs.order_quantity(0, 0, 28, min_order=10), 28)
        self.assertEqual(rs.order_quantity(28, 0, 28, min_order=10), 0)

    def test_max_order_caps(self):
        self.assertEqual(rs.order_quantity(0, 0, 100, max_order=40), 40)
        self.assertEqual(rs.order_quantity(0, 0, 100, pack_size=12, max_order=40), 36)
        self.assertEqual(rs.order_quantity(0, 0, 100, max_order=100), 100)
        self.assertEqual(rs.order_quantity(0, 0, 100, min_order=60, max_order=40), 40)

    def test_invalid_config(self):
        with self.assertRaises(ValueError):
            rs.order_quantity(0, 0, 10, pack_size=0)
        with self.assertRaises(ValueError):
            rs.order_quantity(0, 0, 10, pack_size=6, max_order=5)
        with self.assertRaises(ValueError):
            rs.order_quantity(0, -1, 10)


class CoverTests(unittest.TestCase):
    def test_days_of_cover(self):
        self.assertEqual(rs.days_of_cover(14, 14), 7)
        self.assertEqual(rs.days_of_cover(10, 14), 5)
        self.assertEqual(rs.days_of_cover(1, 14), 0)
        self.assertEqual(rs.days_of_cover(5, 3), 11)     # 11.67 rounds down
        self.assertEqual(rs.days_of_cover(0, 14), 0)
        self.assertEqual(rs.days_of_cover(-3, 14), 0)
        self.assertIsNone(rs.days_of_cover(10, 0))


class PlanTests(unittest.TestCase):
    def test_skips_discontinued_and_healthy(self):
        items = [item("A", on_hand=1), item("B", on_hand=1, discontinued=True),
                 item("C", on_hand=100)]
        self.assertEqual(rs.plan(items), [("A", 27)])

    def test_order_by_cover_then_sku(self):
        items = [item("Z", on_hand=7), item("M", on_hand=2), item("B", on_hand=2),
                 item("K", on_hand=0)]
        self.assertEqual([s for s, _ in rs.plan(items)], ["K", "B", "M", "Z"])

    def test_no_demand_items_last(self):
        items = [item("N", weekly_demand=0, on_hand=0), item("A", on_hand=14)]
        # N: reorder point 0, position 0 -> reorders, but target 0 -> qty 0 -> skipped
        self.assertEqual(rs.plan(items), [("A", 14)])

    def test_options_flow_through(self):
        items = [item("P", on_hand=9, pack_size=6, max_order=18)]
        self.assertEqual(rs.plan(items), [("P", 18)])

    def test_on_order_suppresses(self):
        self.assertEqual(rs.plan([item("A", on_hand=0, on_order=15)]), [])
        self.assertEqual(rs.plan([item("A", on_hand=0, on_order=14)]), [("A", 14)])


if __name__ == "__main__":
    unittest.main()
