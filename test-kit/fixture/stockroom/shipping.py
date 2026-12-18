"""Shipping cost calculation.

All money is integer cents and all weights are integer grams, all lengths
whole centimetres.  Nothing in here touches the store or the other modules.
"""

ZONES = (1, 2, 3)
BASE_CENTS = {1: 500, 2: 800, 3: 1400}
STEP_CENTS = {1: 40, 2: 70, 3: 120}
INCLUDED_G = 500
STEP_G = 100
MAX_BILLABLE_G = 30000
VOLUMETRIC_DIVISOR = 5          # cm3 per gram of volumetric weight
FREE_THRESHOLD_CENTS = {1: 5000, 2: 8000}
EXPRESS_PERCENT = 25
EXPRESS_MIN_CENTS = 150
MAX_SHIPPING_CENTS = 9900


def _check_zone(zone):
    if isinstance(zone, bool) or zone not in ZONES:
        raise ValueError("unknown zone: %r" % (zone,))
    return zone


def _check_int(value, name):
    if isinstance(value, bool) or not isinstance(value, int):
        raise TypeError("%s must be an int" % name)
    return value


def parcel_weight_g(items):
    """Total weight of (weight_g, qty) pairs.

    An empty list weighs 0.  A weight may be 0 but not negative, a quantity
    must be at least 1.
    """
    total = 0
    for weight_g, qty in items:
        _check_int(weight_g, "weight")
        _check_int(qty, "qty")
        if weight_g < 0:
            raise ValueError("negative weight")
        if qty < 1:
            raise ValueError("qty must be at least 1")
        total += weight_g * qty
    return total


def volumetric_g(length_cm, width_cm, height_cm):
    """Volumetric weight: volume / 5, rounded up to a whole gram."""
    for name, v in (("length", length_cm), ("width", width_cm), ("height", height_cm)):
        _check_int(v, name)
        if v <= 0:
            raise ValueError("%s must be positive" % name)
    volume = length_cm * width_cm * height_cm
    return -(-volume // VOLUMETRIC_DIVISOR)


def billable_g(actual_g, dims=None):
    """Weight we charge for: the larger of actual and volumetric weight,
    rounded UP to the next multiple of 100 g.

    `dims` is None or a (length, width, height) tuple.  Result 0 means an
    empty parcel.  Anything above 30000 g is refused.
    """
    _check_int(actual_g, "actual_g")
    if actual_g < 0:
        raise ValueError("negative weight")
    raw = actual_g
    if dims is not None:
        raw = max(raw, volumetric_g(*dims))
    rounded = -(-raw // STEP_G) * STEP_G
    if rounded > MAX_BILLABLE_G:
        raise ValueError("parcel too heavy: %d g" % rounded)
    return rounded


def rate_cents(billable, zone):
    """Base rate: the zone price covers the first 500 g, then every further
    100 g (or part of it) adds the zone step price."""
    _check_zone(zone)
    _check_int(billable, "billable")
    if billable <= 0:
        raise ValueError("nothing to ship")
    if billable > MAX_BILLABLE_G:
        raise ValueError("parcel too heavy: %d g" % billable)
    if billable <= INCLUDED_G:
        return BASE_CENTS[zone]
    steps = -(-(billable - INCLUDED_G) // STEP_G)
    return BASE_CENTS[zone] + steps * STEP_CENTS[zone]


def is_free(subtotal_cents, zone):
    """Free shipping when the goods subtotal reaches the zone threshold.

    Zone 3 never ships free.
    """
    _check_zone(zone)
    _check_int(subtotal_cents, "subtotal_cents")
    if subtotal_cents < 0:
        raise ValueError("negative subtotal")
    threshold = FREE_THRESHOLD_CENTS.get(zone)
    if threshold is None:
        return False
    return subtotal_cents >= threshold


def express_surcharge(rate):
    """25 % of the base rate, rounded half up, but at least 150 cents."""
    _check_int(rate, "rate")
    if rate < 0:
        raise ValueError("negative rate")
    pct = (rate * EXPRESS_PERCENT + 50) // 100
    return max(EXPRESS_MIN_CENTS, pct)


def quote(items, dims, zone, subtotal_cents, express=False):
    """Full shipping quote.

    Free shipping waives the base rate only; the express surcharge is still
    worked out on the undiscounted base rate and still charged.  The total is
    capped at 9900 cents.  Returns a dict with billable_g, base_cents,
    surcharge_cents, shipping_cents and free.
    """
    billable = billable_g(parcel_weight_g(items), dims)
    rate = rate_cents(billable, zone)
    free = is_free(subtotal_cents, zone)
    surcharge = express_surcharge(rate) if express else 0
    base = 0 if free else rate
    total = min(base + surcharge, MAX_SHIPPING_CENTS)
    return {
        "billable_g": billable,
        "base_cents": base,
        "surcharge_cents": surcharge,
        "shipping_cents": total,
        "free": free,
    }
