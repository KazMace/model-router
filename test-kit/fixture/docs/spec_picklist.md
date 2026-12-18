# Spec: picklist

Module `stockroom/picklist.py`. Implement `allocate` and `route`. Keep the
existing dataclasses, validators and exceptions. Location text looks like
`B-12-3` (aisle letters, shelf, level); `parse_location` splits it.

## allocate(lines, bins) -> list[Pick]
1. Validate first: every `OrderLine` with `validate_line` and every `Bin` with
   `validate_bin` (they raise `PicklistError`). Validation errors win over
   shortages.
2. Demand per sku is the sum of `qty` over all lines for that sku, whatever
   the order id.
3. Bins with the same sku and the identical location string are merged (qty
   added). Bins with qty 0 are ignored.
4. Process skus in ascending string order. For one sku, use its bins in this
   order: smaller qty first (to empty small bins), ties by `parse_location`
   tuple ascending (aisle, then shelf, then level). From each bin take
   `min(still_needed, bin.qty)` and emit `Pick(sku, location, taken)`; stop
   when the demand is met. Bins are never split into several picks.
5. The result lists picks in that processing order (sku, then bin order). No
   lines gives `[]`. The inputs are not modified.
6. If any sku has less stock than demand (a sku with no bins has stock 0),
   raise `ShortageError` carrying `shortages = {sku: units_missing}` for
   every short sku (not just the first). No partial result is returned.

## route(picks) -> list[Pick]
Return a new list in walking order, a serpentine through the aisles:
- Aisles present in `picks` are sorted by plain string order (`"AA" < "B"`);
  the first is rank 0, the next rank 1, and so on.
- Even-rank aisles are walked with shelf ascending, odd-rank aisles with shelf
  descending. Within a shelf, level is always ascending. Remaining ties are
  broken by sku ascending, then input order.
- A location that does not parse raises `PicklistError`. Empty input gives `[]`.

## Examples
```
bins = [Bin("W", "A-02-1", 5), Bin("W", "A-01-1", 5), Bin("W", "B-01-1", 2)]
allocate([OrderLine("o1", "W", 3), OrderLine("o2", "W", 5)], bins)
  == [Pick("W", "B-01-1", 2), Pick("W", "A-01-1", 5), Pick("W", "A-02-1", 1)]
# demand 8: smallest bin first (2), then the 5-unit bins by location (A-01-1 full, A-02-1 gets 1)

allocate([OrderLine("o1", "X", 4), OrderLine("o1", "Y", 1)], [Bin("X", "A-01-1", 3)])
  -> ShortageError, .shortages == {"X": 1, "Y": 1}

route([Pick("s","A-01-1",1), Pick("s","A-09-1",1), Pick("s","B-01-1",1), Pick("s","B-09-1",1)])
  locations -> A-01-1, A-09-1, B-09-1, B-01-1
```
