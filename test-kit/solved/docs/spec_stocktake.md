# Spec: stocktake

Module `stockroom/stocktake.py`. Implement `merge_counts` and `reconcile`.
Keep the existing dataclasses, `parse_count_line`, `check_qty`, `percent_of`
and `StocktakeError`.

## merge_counts(counts) -> dict
`counts` is an iterable of `Count`. Return `{(sku, location): qty}`.
- Every `Count.qty` must pass `check_qty` (int >= 0, not bool), else
  `StocktakeError`.
- Several counts of the same `(sku, location)` are added together (different
  people counted different pallets) -- except a count with `recount=True`,
  which replaces everything accumulated so far for that key, in list order.
  Non-recount counts that come after it add on top of it.
- No counts gives `{}`.

## reconcile(expected, counted, tolerance_pct=0) -> list[Variance]
- `expected` is `{sku: qty}`; `counted` is a merged dict as returned by
  `merge_counts`. All quantities must pass `check_qty`, else `StocktakeError`.
- The counted total for a sku is the sum over all its locations. A sku missing
  from `counted` has counted 0; a sku missing from `expected` has expected 0.
  There is one `Variance` per sku found in either input.
- `diff = counted - expected`. `pct = percent_of(diff, expected)` (None when
  expected is 0).
- `tolerance_pct` is a number >= 0 (int, float, Decimal or numeric str); it is
  read as `Decimal(str(value))`. Anything else, negative, nan or infinite
  raises `StocktakeError`. Check it before anything else.
- `status` is `"ok"` if `abs(diff) * 100 <= expected * tolerance_pct` (exact
  Decimal arithmetic; so diff 0 is always ok and, with expected 0, only diff 0
  is ok). Otherwise `"over"` when diff > 0 and `"short"` when diff < 0.
- Sort the result by `abs(diff)` descending, then `sku` ascending.

## Examples
```
merge_counts([Count("W","A",3), Count("W","A",4), Count("W","B",1)])
  == {("W","A"): 7, ("W","B"): 1}
merge_counts([Count("W","A",3), Count("W","A",9,True), Count("W","A",2)])
  == {("W","A"): 11}

reconcile({"W": 10, "X": 100, "Y": 0}, {("W","A"): 7, ("X","A"): 95, ("X","B"): 3}, 5)
  == [Variance("W", 10, 7, -3, Decimal("-30.0"), "short"),
      Variance("X", 100, 98, -2, Decimal("-2.0"), "ok"),
      Variance("Y", 0, 0, 0, None, "ok")]
```
