# Pricing

All money values are `Decimal`, rounded to cents with halves going away from zero.

- `round_money(x)`: round to two places.
- `tier_multiplier(qty)`: 1 for fewer than 10 units, 0.95 from 10, 0.90 from 50, 0.85 from 100.
  `qty` must be positive.
- `unit_price(base, qty)`: `base` times the tier multiplier, rounded. `base` must not be negative.
- `apply_discount(amount, pct)`: take `pct` percent off. The percentage is capped at 40.
  Negative inputs raise `ValueError`.
- `line_total(base, qty, coupon_pct=0)`: tier price times `qty`, rounded to cents, then the coupon.
- `shipping_fee(order_total)`: 0.00 for an empty order, 7.99 below 50, 4.99 from 50 up to
  (not including) 100, and 0.00 from 100. Negative totals raise `ValueError`.
