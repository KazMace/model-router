import unittest

from stockroom.registry import resolve
from stockroom.ttl import compute_ttl


class TtlTests(unittest.TestCase):
    def test_no_hits(self):
        self.assertEqual(compute_ttl(60), 60)

    def test_doubles_per_hit(self):
        self.assertEqual(compute_ttl(60, 2), 240)

    def test_capped(self):
        self.assertEqual(compute_ttl(1000, 5), 3600)

    def test_negative(self):
        with self.assertRaises(ValueError):
            compute_ttl(-1)

    def test_registry(self):
        self.assertIs(resolve("ttl"), compute_ttl)


if __name__ == "__main__":
    unittest.main()
