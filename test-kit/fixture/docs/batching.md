# Dispatch batching

`stockroom.batching.Batcher` groups orders into batches. `batch_window` defines the time
windows and `batch_policy` the limits.

- Orders are taken oldest first (ties by id). Input order does not matter.
- An order joins the newest open batch with the same service and the same window, or starts
  a new batch. Batches are numbered from 1.
- Windows are fixed-width slots of the day, `[start, end)`. 10:00 belongs to the window that
  starts at 10:00, not the one before. The width must divide 24 hours.
- `BatchPolicy` caps how many orders a batch holds per service level (default: standard 4,
  express 2, freight 1; unknown services use the standard cap) and the total weight in grams.
- A policy belongs to whoever made it: changing a cap with `set_cap` on one policy must never
  change any other policy, the defaults, or a dict the caller passed in.
