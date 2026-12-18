"""Rules for customer returns: who may return what, and what is refunded."""
from datetime import timedelta
from decimal import Decimal, ROUND_HALF_UP

RETURN_WINDOW_DAYS = 30
CENT = Decimal("0.01")

# Share of the goods value kept as a restocking fee, by reason.
RESTOCK_FEE = {
    "defective": Decimal("0"),
    "wrong_item": Decimal("0"),
    "damaged": Decimal("0.50"),
    "changed_mind": Decimal("0.15"),
}


class ReturnError(Exception):
    """Base class for return errors."""


class ReturnWindowClosed(ReturnError):
    """The order is older than the return window."""


class OverReturn(ReturnError):
    """More units were asked back than the line still has."""


class UnknownLine(ReturnError, KeyError):
    """The order has no such line (or no such order exists)."""


def money(value):
    """Round a Decimal amount to whole cents, halves going up."""
    return Decimal(value).quantize(CENT, rounding=ROUND_HALF_UP)


def line_key(order_id, line):
    """Identity of one order line, used to count how much of it came back.

    A line is one row of the order.  The same SKU may well sit on two rows,
    for instance one at list price and one bought later on promotion.
    """
    return (order_id, line["sku"])


def check_reason(reason):
    if reason not in RESTOCK_FEE:
        raise ReturnError("unknown return reason %r" % (reason,))
    return reason


def window_open(order_date, today, days=RETURN_WINDOW_DAYS):
    """True while ``today`` is no later than ``days`` after the order date."""
    return today <= order_date + timedelta(days=days)


def find_line(order, line_no):
    for line in order["lines"]:
        if line["no"] == line_no:
            return line
    raise UnknownLine("order %s has no line %r" % (order["id"], line_no))


def remaining(order, returned):
    """Units still returnable per line: ``{line_no: qty}``.

    ``returned`` maps ``line_key`` -> units already sent back.
    """
    out = {}
    for line in order["lines"]:
        back = returned.get(line_key(order["id"], line), 0)
        out[line["no"]] = line["qty"] - back
    return out


def refund_for_line(line, qty, reason):
    """Refund for ``qty`` units of a line: goods value minus restocking fee."""
    check_reason(reason)
    goods = Decimal(line["price"]) * qty
    fee = money(goods * RESTOCK_FEE[reason])
    return money(goods) - fee
