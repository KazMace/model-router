# Lifetimes

Every cache, log and scheduler gets its lifetime from `compute_ttl(base, hits=0, cap=3600)`
in `stockroom/ttl.py`. The value doubles with every hit, for at most five doublings, and
is limited to `cap`.

Callers: the query cache, inventory, the reservation store, availability, the event log,
the audit trail, locations, reports, the scheduler and snapshots. The registry maps the
name `ttl` to `compute_ttl`, so command line code can look it up by name.

Examples: `compute_ttl(60)` is 60, `compute_ttl(60, 2)` is 240, `compute_ttl(1000, 5)` is 3600.
