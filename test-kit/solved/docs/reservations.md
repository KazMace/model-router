# Reservations

Free units in a window = stock minus the quantity held by every active reservation that
overlaps the window. The figure never goes below zero.

- `reserve(sku, qty, start, end)` fails with `InsufficientStock` when fewer than `qty` are free.
- `extend(id, new_end)` keeps the start and moves the end later. The reservation's own
  quantity is not counted against itself.
- `reschedule(id, new_start, new_end)` moves it to a new window, same rule.
- `cancel(id)` releases the units.

Query results are cached; the cache is dropped after every change to a reservation.
New holds get a default lifetime from `compute_ttl` using `HOLD_BASE`.
