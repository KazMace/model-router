"""Sales tax helpers.

Money is integer cents, rates are integer basis points (1 bp = 0.01 %).
All rounding is "half away from zero", so credit notes (negative amounts)
round symmetrically to invoices.
"""

RATES_BP = {
    "standard": 2000,
    "reduced": 700,
    "super_reduced": 250,
    "zero": 0,
}
BP_SCALE = 10000
CASH_STEP = 5


def rate_bp(category):
    """Basis points for a category; unknown categories raise ValueError."""
    try:
        return RATES_BP[category]
    except (KeyError, TypeError):
        raise ValueError("unknown tax category: %r" % (category,))


def _check_cents(value, name="amount"):
    if isinstance(value, bool) or not isinstance(value, int):
        raise TypeError("%s must be an int number of cents" % name)
    return value


def div_round(numerator, denominator):
    """Integer division rounded half away from zero.  Denominator > 0."""
    if denominator <= 0:
        raise ValueError("denominator must be positive")
    sign = -1 if numerator < 0 else 1
    n = abs(numerator)
    return sign * ((2 * n + denominator) // (2 * denominator))


def tax_on(net_cents, category):
    """Tax charged on a net amount (may be negative)."""
    _check_cents(net_cents, "net_cents")
    return div_round(net_cents * rate_bp(category), BP_SCALE)


def split_gross(gross_cents, category):
    """Split a tax-inclusive amount into (net, tax).

    net is gross / (1 + rate) rounded half away from zero, tax is the rest,
    so net + tax always equals gross exactly.
    """
    _check_cents(gross_cents, "gross_cents")
    bp = rate_bp(category)
    net = div_round(gross_cents * BP_SCALE, BP_SCALE + bp)
    return net, gross_cents - net


def apply_discount(net_cents, discount_bp):
    """Reduce a net amount by discount_bp (0..10000 inclusive)."""
    _check_cents(net_cents, "net_cents")
    _check_cents(discount_bp, "discount_bp")
    if discount_bp < 0 or discount_bp > BP_SCALE:
        raise ValueError("discount out of range: %d" % discount_bp)
    return net_cents - div_round(net_cents * discount_bp, BP_SCALE)


def invoice_totals(lines, discount_bp=0, export=False):
    """Totals for (net_cents, category) lines.

    Lines are first summed per category, the discount is applied to each
    category sum, and tax is worked out once per category on the discounted
    sum (not per line).  `export=True` means no tax at all.  Returns a dict
    with net, tax, gross and by_category ({category: (net, tax)}).
    """
    sums = {}
    lines_tax = {}
    for net_cents, category in lines:
        _check_cents(net_cents, "net_cents")
        rate_bp(category)
        sums[category] = sums.get(category, 0) + net_cents
        lines_tax[category] = lines_tax.get(category, 0) + tax_on(net_cents, category)
    by_category = {}
    net_total = 0
    tax_total = 0
    for category in sorted(sums):
        net = apply_discount(sums[category], discount_bp)
        tax = 0 if export else lines_tax[category]
        by_category[category] = (net, tax)
        net_total += net
        tax_total += tax
    return {
        "net": net_total,
        "tax": tax_total,
        "gross": net_total + tax_total,
        "by_category": by_category,
    }


def cash_round(cents):
    """Round an amount to the nearest 5 cents for cash payment.

    Remainders 1-2 round down, 3-4 round up, and negative amounts mirror the
    positive ones (-3 -> -5, -2 -> 0).
    """
    _check_cents(cents, "cents")
    sign = -1 if cents < 0 else 1
    n = abs(cents)
    rest = n % CASH_STEP
    n -= rest
    if rest >= 3:
        n += CASH_STEP
    return sign * n


def effective_rate_bp(net_cents, tax_cents):
    """Observed tax rate in basis points, rounded half away from zero.

    A zero net gives 0 rather than a division error.
    """
    _check_cents(net_cents, "net_cents")
    _check_cents(tax_cents, "tax_cents")
    if net_cents == 0:
        return 0
    if net_cents < 0:
        net_cents, tax_cents = -net_cents, -tax_cents
    return div_round(tax_cents * BP_SCALE, net_cents)
