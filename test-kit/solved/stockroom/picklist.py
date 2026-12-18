"""Turn customer order lines into a stock-picking list."""
import re
from dataclasses import dataclass

LOCATION_RE = re.compile(r"^([A-Z]+)-(\d{1,3})-(\d)$")


class PicklistError(ValueError):
    """Raised for malformed order lines, bins or locations."""


class ShortageError(PicklistError):
    """Raised when stock cannot cover demand; ``shortages`` maps sku -> units missing."""

    def __init__(self, shortages):
        items = ", ".join(f"{k}={v}" for k, v in sorted(shortages.items()))
        super().__init__("short of stock: " + items)
        self.shortages = dict(shortages)


@dataclass(frozen=True)
class OrderLine:
    order_id: str
    sku: str
    qty: int


@dataclass(frozen=True)
class Bin:
    sku: str
    location: str
    qty: int


@dataclass(frozen=True)
class Pick:
    sku: str
    location: str
    qty: int


def parse_location(text):
    """Split "B-12-3" into ("B", 12, 3): aisle letters, shelf number, level digit."""
    m = LOCATION_RE.match(text) if isinstance(text, str) else None
    if not m:
        raise PicklistError(f"bad location: {text!r}")
    return m.group(1), int(m.group(2)), int(m.group(3))


def is_count(n):
    return isinstance(n, int) and not isinstance(n, bool)


def validate_line(line):
    """Raise PicklistError unless sku is non-empty text and qty is an int >= 1."""
    if not isinstance(line.sku, str) or not line.sku:
        raise PicklistError(f"bad sku on order {line.order_id}")
    if not is_count(line.qty) or line.qty < 1:
        raise PicklistError(f"bad qty on order {line.order_id}: {line.qty!r}")


def validate_bin(b):
    """Raise PicklistError unless location parses and qty is an int >= 0."""
    parse_location(b.location)
    if not is_count(b.qty) or b.qty < 0:
        raise PicklistError(f"bad bin qty at {b.location}: {b.qty!r}")


def allocate(lines, bins):
    """Decide which bins supply the demand in ``lines``.

    See docs/spec_picklist.md.
    """
    lines, bins = list(lines), list(bins)
    for line in lines:
        validate_line(line)
    for b in bins:
        validate_bin(b)
    demand = {}
    for line in lines:
        demand[line.sku] = demand.get(line.sku, 0) + line.qty
    stock = {}
    for b in bins:
        key = (b.sku, b.location)
        stock[key] = stock.get(key, 0) + b.qty
    picks, short = [], {}
    for sku in sorted(demand):
        need = demand[sku]
        cands = sorted((q, parse_location(loc), loc)
                       for (s, loc), q in stock.items() if s == sku and q > 0)
        for q, _, loc in cands:
            if need == 0:
                break
            take = min(need, q)
            picks.append(Pick(sku, loc, take))
            need -= take
        if need:
            short[sku] = need
    if short:
        raise ShortageError(short)
    return picks


def route(picks):
    """Order picks for a serpentine walk through the aisles.

    See docs/spec_picklist.md.
    """
    parsed = [(parse_location(p.location), p) for p in picks]
    rank = {a: i for i, a in enumerate(sorted({k[0] for k, _ in parsed}))}

    def key(item):
        (aisle, shelf, level), p = item
        r = rank[aisle]
        return (r, -shelf if r % 2 else shelf, level, p.sku)

    return [p for _, p in sorted(parsed, key=key)]
