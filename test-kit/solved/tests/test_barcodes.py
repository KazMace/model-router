import unittest

from stockroom import barcodes as bc


class CheckDigitTests(unittest.TestCase):
    def test_known_digits(self):
        self.assertEqual(bc.check_digit("400638133393"), 1)    # EAN-13
        self.assertEqual(bc.check_digit("03600029145"), 2)     # UPC-A
        self.assertEqual(bc.check_digit("9638507"), 4)         # EAN-8
        self.assertEqual(bc.check_digit("1234567"), 0)         # sum is a multiple of 10
        self.assertEqual(bc.check_digit("0"), 0)

    def test_check_digit_can_be_zero(self):
        self.assertEqual(bc.check_digit("10"), 9)
        self.assertEqual(bc.check_digit("01"), 7)
        self.assertEqual(bc.check_digit("55"), 0)    # 5 * 3 + 5 = 20
        self.assertEqual(bc.check_digit("5"), 5)
        self.assertEqual(bc.check_digit("2"), 4)
        self.assertEqual(bc.check_digit("0000010"), 9)

    def test_bad_payload(self):
        for bad in ("", "12a", "12 3", "-123", None):
            with self.assertRaises((ValueError, AttributeError), msg=repr(bad)):
                bc.check_digit(bad)

    def test_with_check_digit(self):
        self.assertEqual(bc.with_check_digit("400638133393"), "4006381333931")
        self.assertEqual(bc.with_check_digit("9638507"), "96385074")
        self.assertEqual(bc.with_check_digit("03600029145"), "036000291452")
        self.assertEqual(bc.with_check_digit("0000000"), "00000000")
        with self.assertRaises(ValueError):
            bc.with_check_digit("12345")


class GtinTests(unittest.TestCase):
    def test_valid_codes(self):
        for code in ("4006381333931", "036000291452", "96385074", "00036000291452",
                     "0000000000000", "00000000"):
            self.assertTrue(bc.is_valid_gtin(code), code)

    def test_separators_ignored(self):
        self.assertTrue(bc.is_valid_gtin("4006-3813-33931"))
        self.assertTrue(bc.is_valid_gtin(" 9638 5074 "))

    def test_invalid_codes(self):
        for code in ("4006381333932", "036000291453", "96385075", "", "12345",
                     "400638133393a", "40063813339311", "400638133393", None, 4006381333931):
            self.assertFalse(bc.is_valid_gtin(code), repr(code))

    def test_upca_to_ean13(self):
        self.assertEqual(bc.upca_to_ean13("036000291452"), "0036000291452")
        self.assertTrue(bc.is_valid_gtin(bc.upca_to_ean13("036000291452")))
        for bad in ("036000291453", "4006381333931", "96385074"):
            with self.assertRaises(ValueError):
                bc.upca_to_ean13(bad)

    def test_gtin14(self):
        self.assertEqual(bc.to_gtin14("96385074"), "00000096385074")
        self.assertEqual(bc.to_gtin14("4006381333931"), "04006381333931")
        self.assertEqual(bc.to_gtin14("00036000291452"), "00036000291452")
        with self.assertRaises(ValueError):
            bc.to_gtin14("4006381333932")


class ClassifyTests(unittest.TestCase):
    def test_classify(self):
        self.assertEqual(bc.classify("9780306406157"), "isbn")
        self.assertEqual(bc.classify(bc.with_check_digit("979123456789")), "isbn")
        self.assertEqual(bc.classify(bc.with_check_digit("977123456789")), "issn")
        self.assertEqual(bc.classify(bc.with_check_digit("021234567890")), "internal")
        self.assertEqual(bc.classify(bc.with_check_digit("041234567890")), "internal")
        self.assertEqual(bc.classify(bc.with_check_digit("201234567890")), "internal")
        self.assertEqual(bc.classify(bc.with_check_digit("291234567890")), "internal")
        self.assertEqual(bc.classify("4006381333931"), "gtin")
        self.assertEqual(bc.classify(bc.with_check_digit("031234567890")), "gtin")
        self.assertEqual(bc.classify("036000291452"), "gtin")
        self.assertEqual(bc.classify("96385074"), "gtin")

    def test_classify_invalid(self):
        with self.assertRaises(ValueError):
            bc.classify("9780306406158")


class IsbnTests(unittest.TestCase):
    def test_isbn10_valid(self):
        for code in ("0306406152", "0-306-40615-2", "080442957X", "080442957x",
                     "0-8044-2957-X", "0000000000"):
            self.assertTrue(bc.isbn10_is_valid(code), code)

    def test_isbn10_invalid(self):
        for code in ("0306406153", "030640615", "03064061522", "X306406152",
                     "08044295X7", "", "abcdefghij", None):
            self.assertFalse(bc.isbn10_is_valid(code), repr(code))

    def test_x_counts_as_ten(self):
        # 0-8044-2957-X: sum is 253 = 11 * 23 only if X is worth 10
        self.assertTrue(bc.isbn10_is_valid("080442957X"))
        self.assertFalse(bc.isbn10_is_valid("0804429570"))

    def test_isbn10_to_isbn13(self):
        self.assertEqual(bc.isbn10_to_isbn13("0306406152"), "9780306406157")
        self.assertEqual(bc.isbn10_to_isbn13("0-8044-2957-X"), "9780804429573")
        self.assertTrue(bc.isbn13_is_valid(bc.isbn10_to_isbn13("0000000000")))
        with self.assertRaises(ValueError):
            bc.isbn10_to_isbn13("0306406153")

    def test_isbn13(self):
        self.assertTrue(bc.isbn13_is_valid("9780306406157"))
        self.assertTrue(bc.isbn13_is_valid("978-0-306-40615-7"))
        self.assertTrue(bc.isbn13_is_valid(bc.with_check_digit("979123456789")))
        self.assertFalse(bc.isbn13_is_valid("9780306406158"))
        self.assertFalse(bc.isbn13_is_valid("4006381333931"))
        self.assertFalse(bc.isbn13_is_valid("0306406152"))

    def test_isbn13_to_isbn10(self):
        self.assertEqual(bc.isbn13_to_isbn10("9780306406157"), "0306406152")
        self.assertEqual(bc.isbn13_to_isbn10("9780804429573"), "080442957X")
        for bad in (bc.with_check_digit("979123456789"), "9780306406158", "4006381333931"):
            with self.assertRaises(ValueError):
                bc.isbn13_to_isbn10(bad)

    def test_round_trip(self):
        for code in ("0306406152", "080442957X", "0000000000"):
            self.assertEqual(bc.isbn13_to_isbn10(bc.isbn10_to_isbn13(code)), code)


if __name__ == "__main__":
    unittest.main()
