"""Barcode helpers: GTIN (EAN-8, UPC-A, EAN-13, GTIN-14) and ISBN.

Codes are strings.  Spaces and hyphens inside a code are ignored.
"""

GTIN_LENGTHS = (8, 12, 13, 14)


def _clean(code):
    if not isinstance(code, str):
        raise ValueError("code must be a string")
    return code.replace("-", "").replace(" ", "")


def check_digit(payload):
    """GTIN check digit for a digit string WITHOUT its check digit.

    Counting from the right, the payload digits are weighted 3, 1, 3, 1, ...
    (so the digit next to the check digit has weight 3).  The check digit
    brings the weighted sum up to a multiple of 10.
    """
    if not payload or not payload.isdigit() or not payload.isascii():
        raise ValueError("payload must be digits only")
    total = 0
    for pos, ch in enumerate(reversed(payload)):
        total += int(ch) * (3 if pos % 2 == 0 else 1)
    return (10 - total % 10) % 10


def is_valid_gtin(code):
    """True for a well-formed GTIN of length 8, 12, 13 or 14 with a correct
    check digit.  Never raises for strings; non-strings are simply invalid."""
    if not isinstance(code, str):
        return False
    c = _clean(code)
    if len(c) not in GTIN_LENGTHS or not c.isdigit() or not c.isascii():
        return False
    return check_digit(c[:-1]) == int(c[-1])


def upca_to_ean13(code):
    """A UPC-A is an EAN-13 with a leading zero."""
    c = _clean(code)
    if len(c) != 12 or not is_valid_gtin(c):
        raise ValueError("not a valid UPC-A: %r" % code)
    return "0" + c


def to_gtin14(code):
    """Left-pad a valid GTIN to 14 digits."""
    if not is_valid_gtin(code):
        raise ValueError("not a valid GTIN: %r" % code)
    return _clean(code).zfill(14)


def isbn10_is_valid(code):
    """ISBN-10: nine digits plus a check character (0-9 or X/x worth 10).

    Weights run 10 down to 1; the weighted sum must be divisible by 11.  An
    X is only allowed as the last character.
    """
    if not isinstance(code, str):
        return False
    c = _clean(code)
    if len(c) != 10:
        return False
    total = 0
    for i, ch in enumerate(c):
        if ch in "Xx" and i == 9:
            value = 10
        elif ch.isdigit() and ch.isascii():
            value = int(ch)
        else:
            return False
        total += value * (10 - i)
    return total % 11 == 0


def isbn10_to_isbn13(code):
    """Convert a valid ISBN-10 to ISBN-13 (prefix 978, new check digit)."""
    if not isbn10_is_valid(code):
        raise ValueError("not a valid ISBN-10: %r" % code)
    body = "978" + _clean(code)[:9]
    return body + str(check_digit(body))


def classify(code):
    """Kind of a valid GTIN-13 / GTIN-8, by prefix.

    "isbn"      13 digits starting 978 or 979
    "issn"      13 digits starting 977
    "internal"  13 digits starting 02, 04 or 2 (restricted circulation)
    "gtin"      any other valid code, including 8, 12 and 14 digit ones
    Invalid codes raise ValueError.
    """
    if not is_valid_gtin(code):
        raise ValueError("not a valid GTIN: %r" % code)
    c = _clean(code)
    if len(c) == 13:
        if c[:3] in ("978", "979"):
            return "isbn"
        if c[:3] == "977":
            return "issn"
        if c[:2] in ("02", "04") or c[0] == "2":
            return "internal"
    return "gtin"


def with_check_digit(payload):
    """Append the check digit to a payload; the result must be a valid
    GTIN length (7, 11, 12 or 13 digits before the check digit)."""
    payload = _clean(payload)
    if len(payload) + 1 not in GTIN_LENGTHS:
        raise ValueError("payload has the wrong length")
    return payload + str(check_digit(payload))


def isbn13_is_valid(code):
    """True for a valid 13-digit GTIN whose prefix is 978 or 979."""
    if not is_valid_gtin(code):
        return False
    c = _clean(code)
    return len(c) == 13 and c[:3] in ("978", "979")


def isbn13_to_isbn10(code):
    """Convert a 978-prefixed ISBN-13 back to ISBN-10.

    979 books have no ISBN-10 and raise ValueError, as does anything that is
    not a valid ISBN-13.  The new check character is X when the remainder
    works out to 10.
    """
    if not isbn13_is_valid(code):
        raise ValueError("not a valid ISBN-13: %r" % code)
    c = _clean(code)
    if c[:3] != "978":
        raise ValueError("no ISBN-10 for prefix %s" % c[:3])
    body = c[3:12]
    total = sum(int(ch) * (10 - i) for i, ch in enumerate(body))
    check = (11 - total % 11) % 11
    return body + ("X" if check == 10 else str(check))
