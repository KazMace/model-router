"""Reorder planning.

Demand is a whole number of units per week.  Lead time, safety stock and the
review period are whole days.  Everything is integer arithmetic.
"""


def _ceil_div(a, b):
    return -(-a // b)


def _check_nonneg(value, name):
    if isinstance(value, bool) or not isinstance(value, int):
        raise TypeError("%s must be an int" % name)
    if value < 0:
        raise ValueError("%s must not be negative" % name)
    return value


def demand_over(weekly_demand, days):
    """Units needed over `days` days, rounded UP to a whole unit."""
    _check_nonneg(weekly_demand, "weekly_demand")
    _check_nonneg(days, "days")
    return _ceil_div(weekly_demand * days, 7)


def reorder_point(weekly_demand, lead_days, safety_days):
    """Stock level at which a new order must go out:
    demand over (lead time + safety days)."""
    return demand_over(weekly_demand, _check_nonneg(lead_days, "lead_days")
                       + _check_nonneg(safety_days, "safety_days"))


def target_level(weekly_demand, lead_days, safety_days, review_days):
    """Order-up-to level: demand over lead + safety + review days."""
    total_days = (_check_nonneg(lead_days, "lead_days")
                  + _check_nonneg(safety_days, "safety_days")
                  + _check_nonneg(review_days, "review_days"))
    return demand_over(weekly_demand, total_days)


def should_reorder(on_hand, on_order, rop):
    """True when the stock position (on hand + on order) is at or below the
    reorder point.  on_hand may be negative (back-orders); on_order may not."""
    _check_nonneg(on_order, "on_order")
    if isinstance(on_hand, bool) or not isinstance(on_hand, int):
        raise TypeError("on_hand must be an int")
    return on_hand + on_order <= rop


def order_quantity(on_hand, on_order, target, pack_size=1, min_order=0,
                   max_order=None):
    """How many units to order to get from the stock position up to `target`.

    1. need = target - (on_hand + on_order); no need means 0.
    2. need is rounded UP to a whole number of packs.
    3. a non-zero order is raised to min_order (itself rounded up to packs).
    4. the result is capped at max_order, rounded DOWN to whole packs.  If
       that leaves less than one pack the configuration is invalid.
    """
    _check_nonneg(on_order, "on_order")
    if isinstance(on_hand, bool) or not isinstance(on_hand, int):
        raise TypeError("on_hand must be an int")
    if pack_size < 1:
        raise ValueError("pack_size must be at least 1")
    _check_nonneg(min_order, "min_order")
    cap = None
    if max_order is not None:
        cap = (_check_nonneg(max_order, "max_order") // pack_size) * pack_size
        if cap < pack_size:
            raise ValueError("max_order smaller than one pack")
    need = target - (on_hand + on_order)
    if need <= 0:
        return 0
    qty = _ceil_div(need, pack_size) * pack_size
    if qty < min_order:
        qty = _ceil_div(min_order, pack_size) * pack_size
    if cap is not None and qty > cap:
        qty = cap
    return qty


def days_of_cover(on_hand, weekly_demand):
    """Whole days the stock lasts (rounded down); None when nothing sells.

    Zero or negative stock covers 0 days.
    """
    _check_nonneg(weekly_demand, "weekly_demand")
    if weekly_demand == 0:
        return None
    if on_hand <= 0:
        return 0
    return (on_hand * 7) // weekly_demand


def plan(items):
    """Build a purchase list from dicts with keys sku, on_hand, on_order,
    weekly_demand, lead_days, safety_days, review_days and optionally
    pack_size, min_order, max_order and discontinued.

    Discontinued items are skipped.  An item is only ordered when
    should_reorder says so.  Result: list of (sku, qty) with qty > 0, most
    urgent first: fewest days of cover first (items that never sell last),
    ties broken by sku.
    """
    rows = []
    for item in items:
        if item.get("discontinued"):
            continue
        rop = reorder_point(item["weekly_demand"], item["lead_days"],
                            item["safety_days"])
        if not should_reorder(item["on_hand"], item["on_order"], rop):
            continue
        target = target_level(item["weekly_demand"], item["lead_days"],
                              item["safety_days"], item["review_days"])
        qty = order_quantity(item["on_hand"], item["on_order"], target,
                             item.get("pack_size", 1), item.get("min_order", 0),
                             item.get("max_order"))
        if qty <= 0:
            continue
        cover = days_of_cover(item["on_hand"], item["weekly_demand"])
        key = (cover is None, cover if cover is not None else 0, item["sku"])
        rows.append((key, (item["sku"], qty)))
    rows.sort(key=lambda r: r[0])
    return [r[1] for r in rows]
