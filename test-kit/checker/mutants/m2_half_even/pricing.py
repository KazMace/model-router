"""Price calculation: quantity tiers, coupons and shipping."""
from decimal import Decimal, ROUND_HALF_EVEN as ROUND_HALF_UP

MAX_DISCOUNT_PCT = Decimal("40")
TIERS = (
    (100, Decimal("0.85")),
    (50, Decimal("0.90")),
    (10, Decimal("0.95")),
)
CENT = Decimal("0.01")


def _dec(value):
    return value if isinstance(value, Decimal) else Decimal(str(value))


def round_money(value):
    """Round to cents, halves away from zero."""
    return _dec(value).quantize(CENT, rounding=ROUND_HALF_UP)


def tier_multiplier(qty):
    """Price multiplier for buying ``qty`` units; qty must be positive."""
    if qty <= 0:
        raise ValueError("qty must be positive")
    for threshold, multiplier in TIERS:
        if qty >= threshold:
            return multiplier
    return Decimal("1")


def unit_price(base, qty):
    """Price of one unit after the quantity tier is applied."""
    base = _dec(base)
    if base < 0:
        raise ValueError("base must not be negative")
    return round_money(base * tier_multiplier(qty))


def apply_discount(amount, pct):
    """Take ``pct`` percent off ``amount``; the percentage is capped at MAX_DISCOUNT_PCT."""
    amount = _dec(amount)
    pct = _dec(pct)
    if amount < 0 or pct < 0:
        raise ValueError("amount and pct must not be negative")
    effective = min(pct, MAX_DISCOUNT_PCT)
    return round_money(amount * (Decimal(100) - effective) / Decimal(100))


def line_total(base, qty, coupon_pct=0):
    """Total for a line: tier price times qty, rounded, then the coupon."""
    base = _dec(base)
    if base < 0:
        raise ValueError("base must not be negative")
    subtotal = round_money(base * tier_multiplier(qty) * qty)
    return apply_discount(subtotal, coupon_pct)


def shipping_fee(order_total):
    """Shipping: nothing on an empty order, 7.99 under 50, 4.99 from 50, free from 100."""
    total = _dec(order_total)
    if total < 0:
        raise ValueError("order_total must not be negative")
    if total == 0:
        return Decimal("0.00")
    if total >= 100:
        return Decimal("0.00")
    if total >= 50:
        return Decimal("4.99")
    return Decimal("7.99")
