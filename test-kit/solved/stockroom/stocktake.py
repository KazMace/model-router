"""Reconcile physical stock counts against the expected stock levels."""
from dataclasses import dataclass
from decimal import Decimal, ROUND_HALF_UP


class StocktakeError(ValueError):
    """Raised for malformed count lines, quantities or tolerances."""


@dataclass(frozen=True)
class Count:
    sku: str
    location: str
    qty: int
    recount: bool = False


@dataclass(frozen=True)
class Variance:
    sku: str
    expected: int
    counted: int
    diff: int
    pct: object
    status: str


def parse_count_line(line):
    """Parse "SKU,LOCATION,QTY" or "SKU,LOCATION,QTY,R" (R marks a recount)."""
    parts = [p.strip() for p in line.split(",")]
    if len(parts) not in (3, 4) or not parts[0] or not parts[1]:
        raise StocktakeError(f"bad count line: {line!r}")
    if not parts[2].isdigit():
        raise StocktakeError(f"bad quantity in: {line!r}")
    if len(parts) == 4 and parts[3] != "R":
        raise StocktakeError(f"bad flag in: {line!r}")
    return Count(parts[0], parts[1], int(parts[2]), len(parts) == 4)


def check_qty(value, what):
    """Return ``value`` if it is an int >= 0, else raise StocktakeError."""
    if isinstance(value, bool) or not isinstance(value, int) or value < 0:
        raise StocktakeError(f"bad quantity for {what}: {value!r}")
    return value


def percent_of(diff, expected):
    """diff as a percent of expected, to one decimal, ties away from zero; None if expected is 0."""
    if expected == 0:
        return None
    return (Decimal(diff) * 100 / Decimal(expected)).quantize(Decimal("0.1"), rounding=ROUND_HALF_UP)


def merge_counts(counts):
    """Combine Count records into {(sku, location): qty}.

    See docs/spec_stocktake.md.
    """
    merged = {}
    for c in counts:
        check_qty(c.qty, f"{c.sku} at {c.location}")
        key = (c.sku, c.location)
        if c.recount:
            merged[key] = c.qty
        else:
            merged[key] = merged.get(key, 0) + c.qty
    return merged


def reconcile(expected, counted, tolerance_pct=0):
    """Compare expected per-sku stock with merged counts; return Variance rows.

    See docs/spec_stocktake.md.
    """
    try:
        tol = Decimal(str(tolerance_pct))
    except Exception:
        raise StocktakeError(f"bad tolerance: {tolerance_pct!r}") from None
    if not tol.is_finite() or tol < 0:
        raise StocktakeError(f"bad tolerance: {tolerance_pct!r}")
    totals = {}
    for (sku, _loc), q in counted.items():
        totals[sku] = totals.get(sku, 0) + check_qty(q, sku)
    for sku, q in expected.items():
        check_qty(q, sku)
    rows = []
    for sku in set(expected) | set(totals):
        exp, got = expected.get(sku, 0), totals.get(sku, 0)
        diff = got - exp
        if abs(diff) * 100 <= exp * tol:
            status = "ok"
        else:
            status = "over" if diff > 0 else "short"
        rows.append(Variance(sku, exp, got, diff, percent_of(diff, exp), status))
    rows.sort(key=lambda v: (-abs(v.diff), v.sku))
    return rows
