# Shipping (stockroom/shipping.py)

Money is integer cents, weights integer grams, lengths whole centimetres.
Non-int arguments raise TypeError (bool counts as non-int).

## Weights
- `parcel_weight_g(items)`: sum of weight_g * qty over (weight_g, qty) pairs.
  Empty list gives 0. Weight may be 0, never negative (ValueError). qty must be >= 1 (ValueError).
- `volumetric_g(l, w, h)`: l*w*h / 5, rounded UP to a whole gram. Any side <= 0 is a ValueError.
- `billable_g(actual_g, dims=None)`: the larger of actual and volumetric weight (dims is
  None or an (l, w, h) tuple), rounded UP to a multiple of 100 g. Negative actual is a
  ValueError. 0 stays 0. A rounded result above 30000 is a ValueError; exactly 30000 is fine.

## Rates
- `rate_cents(billable, zone)`: zones are 1, 2, 3, anything else is a ValueError.
  Base price covers the first 500 g: zone 1 = 500, zone 2 = 800, zone 3 = 1400.
  Every further 100 g (or part of 100 g) adds 40 / 70 / 120 cents for zones 1 / 2 / 3.
  billable <= 0 is a ValueError, billable > 30000 is a ValueError.
- `is_free(subtotal_cents, zone)`: free when subtotal >= 5000 (zone 1) or >= 8000 (zone 2).
  Zone 3 is never free. Negative subtotal is a ValueError.
- `express_surcharge(rate)`: 25 % of the rate, rounded half up, but never below 150.
  Negative rate is a ValueError.

## Quote
`quote(items, dims, zone, subtotal_cents, express=False)` returns a dict with keys
billable_g, base_cents, surcharge_cents, shipping_cents, free.
- billable = billable_g(parcel_weight_g(items), dims); rate = rate_cents(billable, zone).
- Free shipping sets base_cents to 0 but does NOT remove the express surcharge, which is
  still worked out on the full (undiscounted) rate.
- shipping_cents = min(base_cents + surcharge_cents, 9900).
- An empty parcel (billable 0) raises ValueError.

Example: items [(400, 2)], dims (30, 20, 10), zone 2, subtotal 3000, express:
actual 800 g, volumetric 6000/5 = 1200 g, billable 1200; rate 800 + 7*70 = 1290;
surcharge 323; shipping 1613.
