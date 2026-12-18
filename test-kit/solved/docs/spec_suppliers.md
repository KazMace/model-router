# Spec: suppliers

Module `stockroom/suppliers.py`. Implement `unit_price` and `best_offer`. Keep
the existing dataclasses, `parse_offer` and the exceptions. Money is integer
cents. `NoOffer` is a subclass of `SupplierError`.

## unit_price(offer, qty) -> int
Unit price in cents that `offer` charges for `qty` units.
- `qty` must be an int >= 1 (a bool is not accepted); otherwise raise
  `SupplierError`.
- If `qty < offer.moq` raise `SupplierError`.
- The applicable price break is the one with the greatest `min_qty` that is
  `<= qty`; return its `unit_cents`. `offer.breaks` may be in any order (do not
  assume it is sorted). If no break has `min_qty <= qty`, raise `SupplierError`.
- Rebates are not part of the unit price.

## best_offer(offers, sku, qty) -> Quote
Pick the cheapest eligible offer for `qty` units of `sku`.
- Validate `qty` as above first; a bad `qty` raises `SupplierError`, even with
  no offers.
- Only offers whose `sku` equals `sku` are considered. An offer is eligible if
  `unit_price(offer, qty)` does not raise. Ineligible offers are skipped.
- For an eligible offer: `total_cents = unit * qty * (10000 - rebate_bp) / 10000`,
  rounded half up to a whole cent (`rebate_bp` is a rebate in basis points;
  totals are never negative, so half up is the same as away from zero).
- Choose the lowest `total_cents`. Ties: lower `lead_days` wins, then the
  supplier name that sorts first in plain string order, then the earlier offer
  in `offers`. Several offers from the same supplier are treated separately.
- Return `Quote(supplier, sku, qty, unit_cents, total_cents, lead_days)`;
  `unit_cents` is the pre-rebate unit price.
- If no offer is eligible (including an unknown sku or an empty list), raise
  `NoOffer`.

## Examples
```
a = parse_offer("ACME|W|1:500,10:450,100:400|moq=5|lead=7")
unit_price(a, 12)  == 450        # break 10 applies
unit_price(a, 100) == 400
unit_price(a, 4)   -> SupplierError (below moq 5)

b = parse_offer("BOLT|W|1:460|lead=3|rebate_bp=1000")   # 10% rebate
best_offer([a, b], "W", 12)
  == Quote("BOLT", "W", 12, 460, 4968, 3)
# ACME total 5400; BOLT 460*12 = 5520, minus 10% = 4968

best_offer([a], "W", 3) -> NoOffer
```
