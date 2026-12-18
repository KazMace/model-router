# Stockroom overview

Stockroom tracks units of stock per SKU and lets callers hold units for a time window.

Modules:

- `inventory`: stock levels per SKU
- `store`: reservation records
- `availability`: free units for a window, cached per query
- `reservations`: reserve, cancel, extend and reschedule
- `events`, `audit`: what happened, and when entries expire (see `ttl.md`)
- `pricing`: tier prices, coupons and shipping (see `pricing.md`)

Time windows are half-open: `[start, end)`. A reservation ending at 5 does not collide with
one starting at 5.
