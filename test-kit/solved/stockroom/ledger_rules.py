"""Rules for stock movements: kinds, signs, quantity parsing and checks."""
from decimal import Decimal, InvalidOperation


class LedgerError(Exception):
    """Base class for ledger errors."""


class InvalidMovement(LedgerError, ValueError):
    """Raised for an unknown kind, a bad quantity or an empty SKU."""


class NegativeBalance(LedgerError):
    """Raised when a movement would take a SKU below zero."""


# kind -> sign applied to the (positive) quantity.  "adjust" is the one kind
# that carries its own sign: a stock count correction may go either way.
KINDS = {
    "receipt": 1,
    "return": 1,
    "issue": -1,
    "scrap": -1,
    "adjust": 1,
}

ZERO = Decimal(0)


def normalize_sku(sku):
    """Canonical form of a SKU: trimmed and upper case."""
    if not isinstance(sku, str):
        raise InvalidMovement("sku must be a string, got %r" % (sku,))
    sku = sku.strip().upper()
    if not sku:
        raise InvalidMovement("sku must not be empty")
    return sku


def to_qty(value):
    """Convert an int, float, str or Decimal into a Decimal quantity.

    Quantities are stored as Decimal so that balances can be added up and
    compared exactly.
    """
    if isinstance(value, bool):
        raise InvalidMovement("quantity must be a number, got %r" % (value,))
    if isinstance(value, Decimal):
        qty = value
    elif isinstance(value, float):
        qty = Decimal(repr(value))
    elif isinstance(value, (int, str)):
        try:
            qty = Decimal(value.strip() if isinstance(value, str) else value)
        except InvalidOperation:
            raise InvalidMovement("not a number: %r" % (value,)) from None
    else:
        raise InvalidMovement("quantity must be a number, got %r" % (value,))
    if not qty.is_finite():
        raise InvalidMovement("quantity must be finite: %r" % (value,))
    return qty


def check_kind(kind):
    if kind not in KINDS:
        raise InvalidMovement("unknown movement kind %r" % (kind,))
    return kind


def signed_qty(kind, qty):
    """Return ``qty`` with the sign this kind of movement applies to stock.

    ``qty`` must already be a Decimal.  Every kind except "adjust" needs a
    strictly positive quantity; "adjust" may be negative but not zero.
    """
    check_kind(kind)
    if qty == 0:
        raise InvalidMovement("quantity must not be zero")
    if kind != "adjust" and qty < 0:
        raise InvalidMovement("%s needs a positive quantity" % kind)
    return qty * KINDS[kind]


def would_go_negative(balance, delta):
    return balance + delta < ZERO


def format_qty(qty):
    """Plain decimal text without trailing zeros, e.g. ``2.5`` or ``3``."""
    text = format(qty.normalize(), "f")
    return "0" if text in ("-0", "") else text


def differences(book, counted):
    """SKUs whose counted quantity differs from the book balance.

    Both arguments map SKU -> Decimal.  Returns ``{sku: counted - book}`` for
    every SKU where the two disagree, in SKU order.
    """
    out = {}
    for sku in sorted(set(book) | set(counted)):
        delta = counted.get(sku, ZERO) - book.get(sku, ZERO)
        if delta != 0:
            out[sku] = delta
    return out
