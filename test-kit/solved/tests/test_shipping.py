import unittest

from stockroom import shipping as sh


class WeightTests(unittest.TestCase):
    def test_parcel_weight(self):
        self.assertEqual(sh.parcel_weight_g([]), 0)
        self.assertEqual(sh.parcel_weight_g([(250, 3), (0, 2), (10, 1)]), 760)

    def test_parcel_weight_errors(self):
        with self.assertRaises(ValueError):
            sh.parcel_weight_g([(-1, 1)])
        with self.assertRaises(ValueError):
            sh.parcel_weight_g([(100, 0)])
        with self.assertRaises(TypeError):
            sh.parcel_weight_g([(1.5, 1)])

    def test_volumetric_rounds_up(self):
        self.assertEqual(sh.volumetric_g(10, 10, 10), 200)
        self.assertEqual(sh.volumetric_g(1, 1, 1), 1)
        self.assertEqual(sh.volumetric_g(3, 3, 3), 6)
        with self.assertRaises(ValueError):
            sh.volumetric_g(10, 0, 10)

    def test_billable_rounds_up_to_100(self):
        self.assertEqual(sh.billable_g(0), 0)
        self.assertEqual(sh.billable_g(1), 100)
        self.assertEqual(sh.billable_g(100), 100)
        self.assertEqual(sh.billable_g(101), 200)
        self.assertEqual(sh.billable_g(1250), 1300)

    def test_billable_uses_larger_weight(self):
        self.assertEqual(sh.billable_g(800, (30, 20, 10)), 1200)
        self.assertEqual(sh.billable_g(5000, (30, 20, 10)), 5000)
        self.assertEqual(sh.billable_g(10, (5, 5, 5)), 100)

    def test_billable_limits(self):
        self.assertEqual(sh.billable_g(30000), 30000)
        with self.assertRaises(ValueError):
            sh.billable_g(30001)
        with self.assertRaises(ValueError):
            sh.billable_g(-5)


class RateTests(unittest.TestCase):
    def test_included_weight(self):
        self.assertEqual(sh.rate_cents(100, 1), 500)
        self.assertEqual(sh.rate_cents(500, 2), 800)
        self.assertEqual(sh.rate_cents(500, 3), 1400)

    def test_extra_steps(self):
        self.assertEqual(sh.rate_cents(600, 1), 540)
        self.assertEqual(sh.rate_cents(1200, 2), 800 + 7 * 70)
        self.assertEqual(sh.rate_cents(1250, 3), 1400 + 8 * 120)
        self.assertEqual(sh.rate_cents(30000, 1), 500 + 295 * 40)

    def test_rate_errors(self):
        for zone in (0, 4, True, "1"):
            with self.assertRaises(ValueError):
                sh.rate_cents(100, zone)
        with self.assertRaises(ValueError):
            sh.rate_cents(0, 1)
        with self.assertRaises(ValueError):
            sh.rate_cents(30100, 1)

    def test_is_free_boundaries(self):
        self.assertFalse(sh.is_free(4999, 1))
        self.assertTrue(sh.is_free(5000, 1))
        self.assertFalse(sh.is_free(7999, 2))
        self.assertTrue(sh.is_free(8000, 2))
        self.assertFalse(sh.is_free(10 ** 7, 3))
        with self.assertRaises(ValueError):
            sh.is_free(-1, 1)

    def test_express_surcharge(self):
        self.assertEqual(sh.express_surcharge(500), 150)
        self.assertEqual(sh.express_surcharge(600), 150)
        self.assertEqual(sh.express_surcharge(640), 160)
        self.assertEqual(sh.express_surcharge(870), 218)    # 217.5 rounds up
        self.assertEqual(sh.express_surcharge(1290), 323)   # 322.5 rounds up
        with self.assertRaises(ValueError):
            sh.express_surcharge(-1)


class QuoteTests(unittest.TestCase):
    def test_plain_quote(self):
        q = sh.quote([(400, 2)], (30, 20, 10), 2, 3000)
        self.assertEqual(q, {"billable_g": 1200, "base_cents": 1290,
                             "surcharge_cents": 0, "shipping_cents": 1290,
                             "free": False})

    def test_express_quote(self):
        q = sh.quote([(400, 2)], (30, 20, 10), 2, 3000, express=True)
        self.assertEqual(q["surcharge_cents"], 323)
        self.assertEqual(q["shipping_cents"], 1613)

    def test_free_keeps_express_surcharge(self):
        q = sh.quote([(300, 1)], None, 1, 5000, express=True)
        self.assertTrue(q["free"])
        self.assertEqual(q["base_cents"], 0)
        self.assertEqual(q["surcharge_cents"], 150)
        self.assertEqual(q["shipping_cents"], 150)
        q = sh.quote([(300, 1)], None, 1, 5000)
        self.assertEqual(q["shipping_cents"], 0)

    def test_cap(self):
        q = sh.quote([(30000, 1)], None, 3, 0)
        self.assertEqual(q["shipping_cents"], 9900)
        q = sh.quote([(30000, 1)], None, 3, 0, express=True)
        self.assertEqual(q["shipping_cents"], 9900)
        self.assertEqual(q["surcharge_cents"], 9200)

    def test_empty_parcel(self):
        with self.assertRaises(ValueError):
            sh.quote([], None, 1, 0)


if __name__ == "__main__":
    unittest.main()
