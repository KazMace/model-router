# Barcodes (stockroom/barcodes.py)

Codes are strings. Hyphens and spaces inside a code are ignored.

## GTIN
- `check_digit(payload)`: payload is digits only (non-empty, ASCII), without the check digit.
  Counting from the right, digits are weighted 3, 1, 3, 1, ... (digit next to the check digit
  has weight 3). The check digit is (10 - sum % 10) % 10. This works for any length, e.g.
  "400638133393" -> 1, "03600029145" -> 2, "9638507" -> 4. Otherwise ValueError.
- `is_valid_gtin(code)`: true for length 8, 12, 13 or 14 (after removing - and spaces), digits
  only, with a correct check digit. Never raises; non-strings are invalid.
- `upca_to_ean13(code)`: "0" + the 12-digit code, which must be a valid UPC-A (else ValueError).
- `to_gtin14(code)`: valid GTIN left-padded with zeros to 14 digits (else ValueError).
- `with_check_digit(payload)`: payload + check digit; payload length must be 7, 11, 12 or 13
  (after cleaning), else ValueError.
- `classify(code)`: ValueError if invalid. For 13-digit codes: prefix 978/979 -> "isbn",
  977 -> "issn", prefix 02, 04 or any code starting with 2 -> "internal". Everything else
  (other 13-digit codes and all 8/12/14-digit codes) -> "gtin".

## ISBN
- `isbn10_is_valid(code)`: 10 characters; the last may be X or x (value 10), earlier ones must be
  digits. Weights 10 down to 1; weighted sum divisible by 11. Never raises.
  "0-306-40615-2" valid; "080442957X" valid.
- `isbn10_to_isbn13(code)`: "978" + first 9 digits + new GTIN check digit; invalid input is a
  ValueError. "0306406152" -> "9780306406157".
- `isbn13_is_valid(code)`: valid GTIN-13 with prefix 978 or 979.
- `isbn13_to_isbn10(code)`: only for valid 978 ISBN-13s (979 or invalid: ValueError). Check
  character = (11 - sum % 11) % 11 with weights 10..2 over the 9 body digits; 10 is written X.
