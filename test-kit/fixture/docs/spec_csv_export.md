# Spec: csv_export

Module `stockroom/csv_export.py`. Implement `format_value` and `rows_to_csv`.
Keep the existing helpers and `ExportError` as they are. Use no third-party code.

## format_value(value) -> str
Text for one cell, before any CSV quoting:
- `None` -> `""`.
- `bool` -> `"true"` or `"false"` (check bool before int).
- `float` -> fixed two decimals, rounded half away from zero on the decimal
  repr of the float (`two_places` does this). A result that rounds to zero is
  `"0.00"`, never `"-0.00"`. `nan` and infinities raise `ExportError`.
- anything else (int, str, ...) -> `str(value)`; ints get no decimals.

## rows_to_csv(rows, columns, sort_by=None) -> str
- `columns` is a list of `Column`; validate it with `check_columns` (empty or
  non-Column items raise `ExportError`). Each row must pass `check_row`
  (a non-dict raises `ExportError`). Validation happens even when `rows` is empty.
- Line 1 is the header: the column titles, in order. Then one line per row,
  one cell per column: `format_value(row.get(column.key))`. A missing key is an
  empty cell.
- Cells are joined with `,`. Every line, including the last, ends in `\r\n`.
  No rows means the header line only.
- Quoting (applies to header titles and data cells alike): if the text contains
  `,`, `"`, `\r` or `\n`, or begins or ends with a space, wrap it in double
  quotes and double every inner `"`. Other text, including `""` (empty), is
  written bare.
- `sort_by` (optional) is a column key; a leading `-` means descending.
  The key (without the `-`) must be one of the column keys, else `ExportError`
  (also when `rows` is empty). Rows are ordered by the raw value
  `row[key]` (values of one key are mutually comparable). Rows whose value is
  missing or `None` always go last, in their input order. The sort is stable:
  rows with equal values keep input order, in both directions.
  With `sort_by=None` the input order is kept.
- `rows` is not modified.

## Examples
```
cols = parse_columns("sku:SKU,price:Price")
rows_to_csv([{"sku": "A,1", "price": 2.675}], cols)
  == 'SKU,Price\r\n"A,1",2.68\r\n'

rows_to_csv([{"sku": 'say "hi"', "price": -0.004}, {"sku": "B"}], cols)
  == 'SKU,Price\r\n"say ""hi""",0.00\r\nB,\r\n'

rows_to_csv([{"sku": "x", "price": 1}, {"sku": "y"}, {"sku": "z", "price": 3}],
            cols, sort_by="-price")
  == 'SKU,Price\r\nz,3\r\nx,1\r\ny,\r\n'
```
