import unittest
from stockroom.csv_export import Column, ExportError, format_value, parse_columns, rows_to_csv

COLS = parse_columns("sku:SKU,price:Price")


class FormatValue(unittest.TestCase):
    def test_none_bool_int_str(self):
        self.assertEqual(format_value(None), "")
        self.assertEqual(format_value(True), "true")
        self.assertEqual(format_value(False), "false")
        self.assertEqual(format_value(7), "7")
        self.assertEqual(format_value("ab"), "ab")

    def test_float_two_places(self):
        self.assertEqual(format_value(3.0), "3.00")
        self.assertEqual(format_value(1.5), "1.50")

    def test_float_half_up_on_repr(self):
        self.assertEqual(format_value(2.675), "2.68")
        self.assertEqual(format_value(0.125), "0.13")
        self.assertEqual(format_value(-0.125), "-0.13")
        self.assertEqual(format_value(1.005), "1.01")

    def test_no_negative_zero(self):
        self.assertEqual(format_value(-0.004), "0.00")
        self.assertEqual(format_value(-0.0), "0.00")

    def test_nan_inf(self):
        for v in (float("nan"), float("inf"), float("-inf")):
            with self.assertRaises(ExportError):
                format_value(v)


class RowsToCsv(unittest.TestCase):
    def test_basic_and_final_crlf(self):
        out = rows_to_csv([{"sku": "A", "price": 2.5}, {"sku": "B", "price": 1}], COLS)
        self.assertEqual(out, "SKU,Price\r\nA,2.50\r\nB,1\r\n")

    def test_empty_rows_header_only(self):
        self.assertEqual(rows_to_csv([], COLS), "SKU,Price\r\n")

    def test_missing_and_none_cells_empty(self):
        out = rows_to_csv([{"sku": "A"}, {"price": None, "sku": "B"}], COLS)
        self.assertEqual(out, "SKU,Price\r\nA,\r\nB,\r\n")

    def test_quoting_rules(self):
        rows = [{"sku": "A,1", "price": 1}, {"sku": 'say "hi"', "price": 1},
                {"sku": "two\nlines", "price": 1}, {"sku": " pad", "price": 1},
                {"sku": "pad ", "price": 1}, {"sku": "a\rb", "price": 1},
                {"sku": "", "price": 1}, {"sku": "in side", "price": 1}]
        lines = rows_to_csv(rows, COLS).split("\r\n")
        self.assertEqual(lines[0], "SKU,Price")
        self.assertEqual(lines[1], '"A,1",1')
        self.assertEqual(lines[2], '"say ""hi""",1')
        self.assertEqual(rows_to_csv(rows[2:4], COLS), 'SKU,Price\r\n"two\nlines",1\r\n" pad",1\r\n')
        self.assertEqual(rows_to_csv(rows[4:6], COLS), 'SKU,Price\r\n"pad ",1\r\n"a\rb",1\r\n')
        self.assertEqual(rows_to_csv(rows[6:], COLS), "SKU,Price\r\n,1\r\nin side,1\r\n")

    def test_header_quoted_too(self):
        cols = [Column("a", "Unit, price"), Column("b", 'The "b"')]
        self.assertEqual(rows_to_csv([], cols), '"Unit, price","The ""b"""\r\n')

    def test_extra_keys_ignored_and_column_order(self):
        cols = [Column("price", "P"), Column("sku", "S")]
        self.assertEqual(rows_to_csv([{"sku": "A", "price": 1, "zz": 9}], cols), "P,S\r\n1,A\r\n")

    def test_bad_columns(self):
        with self.assertRaises(ExportError):
            rows_to_csv([], [])
        with self.assertRaises(ExportError):
            rows_to_csv([], ["sku"])

    def test_bad_row(self):
        with self.assertRaises(ExportError):
            rows_to_csv([{"sku": "A"}, ["A", 1]], COLS)

    def test_sort_ascending_none_last_stable(self):
        rows = [{"sku": "a", "price": 3}, {"sku": "b"}, {"sku": "c", "price": 1},
                {"sku": "d", "price": None}, {"sku": "e", "price": 3}]
        out = rows_to_csv(rows, COLS, sort_by="price")
        self.assertEqual([l.split(",")[0] for l in out.split("\r\n")[1:-1]], ["c", "a", "e", "b", "d"])

    def test_sort_descending_none_last_stable(self):
        rows = [{"sku": "a", "price": 3}, {"sku": "b"}, {"sku": "c", "price": 1},
                {"sku": "d", "price": None}, {"sku": "e", "price": 3}, {"sku": "f", "price": 5}]
        out = rows_to_csv(rows, COLS, sort_by="-price")
        self.assertEqual([l.split(",")[0] for l in out.split("\r\n")[1:-1]], ["f", "a", "e", "c", "b", "d"])

    def test_sort_by_unknown_key(self):
        with self.assertRaises(ExportError):
            rows_to_csv([{"sku": "A"}], COLS, sort_by="qty")
        with self.assertRaises(ExportError):
            rows_to_csv([], COLS, sort_by="-qty")

    def test_input_not_modified(self):
        rows = [{"sku": "b", "price": 2}, {"sku": "a", "price": 1}]
        rows_to_csv(rows, COLS, sort_by="price")
        self.assertEqual([r["sku"] for r in rows], ["b", "a"])


if __name__ == "__main__":
    unittest.main()
