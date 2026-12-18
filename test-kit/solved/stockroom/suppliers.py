"""Supplier offers with quantity price breaks, minimum orders and rebates."""
from dataclasses import dataclass


class SupplierError(ValueError):
    """Raised for malformed offers or quantities an offer cannot serve."""


class NoOffer(SupplierError):
    """Raised when no supplier can serve a sku at the requested quantity."""


@dataclass(frozen=True)
class PriceBreak:
    min_qty: int
    unit_cents: int


@dataclass(frozen=True)
class Offer:
    supplier: str
    sku: str
    breaks: tuple
    moq: int = 1
    lead_days: int = 0
    rebate_bp: int = 0


@dataclass(frozen=True)
class Quote:
    supplier: str
    sku: str
    qty: int
    unit_cents: int
    total_cents: int
    lead_days: int


def parse_breaks(text):
    """Parse "1:500,10:450" into a tuple of PriceBreak sorted by min_qty."""
    seen = {}
    for part in text.split(","):
        lo, _, price = part.partition(":")
        try:
            pb = PriceBreak(int(lo), int(price))
        except ValueError:
            raise SupplierError(f"bad price break: {part!r}") from None
        if pb.min_qty < 1 or pb.unit_cents < 1 or pb.min_qty in seen:
            raise SupplierError(f"bad price break: {part!r}")
        seen[pb.min_qty] = pb
    return tuple(seen[k] for k in sorted(seen))


def parse_offer(line):
    """Parse "ACME|W-1|1:500,10:450|moq=10|lead=5|rebate_bp=250" into an Offer.

    The first three fields are required; the key=value fields are optional.
    """
    fields = [f.strip() for f in line.split("|")]
    if len(fields) < 3 or not fields[0] or not fields[1]:
        raise SupplierError(f"bad offer line: {line!r}")
    opts = {"moq": 1, "lead": 0, "rebate_bp": 0}
    for f in fields[3:]:
        k, _, v = f.partition("=")
        if k not in opts or not v.strip().isdigit():
            raise SupplierError(f"bad option: {f!r}")
        opts[k] = int(v)
    if opts["moq"] < 1 or opts["rebate_bp"] > 10000:
        raise SupplierError(f"option out of range in {line!r}")
    return Offer(fields[0], fields[1], parse_breaks(fields[2]),
                 opts["moq"], opts["lead"], opts["rebate_bp"])


def unit_price(offer, qty):
    """Unit price in cents that ``offer`` charges for ``qty`` units.

    See docs/spec_suppliers.md.
    """
    if isinstance(qty, bool) or not isinstance(qty, int) or qty < 1:
        raise SupplierError(f"bad quantity: {qty!r}")
    if qty < offer.moq:
        raise SupplierError(f"{qty} is below the minimum order of {offer.moq}")
    fitting = [b for b in offer.breaks if b.min_qty <= qty]
    if not fitting:
        raise SupplierError(f"no price break covers quantity {qty}")
    return max(fitting, key=lambda b: b.min_qty).unit_cents


def best_offer(offers, sku, qty):
    """Choose the cheapest eligible offer for ``qty`` units of ``sku``.

    See docs/spec_suppliers.md.
    """
    if isinstance(qty, bool) or not isinstance(qty, int) or qty < 1:
        raise SupplierError(f"bad quantity: {qty!r}")
    options = []
    for o in offers:
        if o.sku != sku:
            continue
        try:
            unit = unit_price(o, qty)
        except SupplierError:
            continue
        total = (unit * qty * (10000 - o.rebate_bp) + 5000) // 10000
        options.append(((total, o.lead_days, o.supplier), Quote(o.supplier, sku, qty, unit, total, o.lead_days)))
    if not options:
        raise NoOffer(f"no offer for {qty} x {sku}")
    return min(options, key=lambda t: t[0])[1]
