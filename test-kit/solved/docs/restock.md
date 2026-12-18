# Restock (stockroom/restock.py)

Demand is units per week (int). Lead, safety and review times are whole days. Negative
weekly demand, days, on_order, min_order or max_order is a ValueError; non-int values for
those raise TypeError. on_hand may be negative (back-orders) and counts as such in sums.

## Functions
- `demand_over(weekly, days)`: weekly * days / 7 rounded UP to a whole unit.
- `reorder_point(weekly, lead, safety)`: demand_over(weekly, lead + safety).
- `target_level(weekly, lead, safety, review)`: demand_over(weekly, lead + safety + review).
- `should_reorder(on_hand, on_order, rop)`: true when on_hand + on_order <= rop (equal counts).
- `order_quantity(on_hand, on_order, target, pack_size=1, min_order=0, max_order=None)`:
  1. need = target - (on_hand + on_order). need <= 0 returns 0.
  2. Round need UP to a multiple of pack_size.
  3. If that is below min_order, use min_order rounded UP to a multiple of pack_size.
  4. Cap at max_order rounded DOWN to a multiple of pack_size (cap wins over min_order).
  pack_size < 1 is a ValueError. If max_order is given and the rounded-down cap is below one
  pack (e.g. max 5, pack 6) it is a ValueError, even when nothing is needed.
- `days_of_cover(on_hand, weekly)`: on_hand * 7 / weekly rounded DOWN. weekly 0 gives None.
  on_hand <= 0 gives 0.
- `plan(items)`: items are dicts with sku, on_hand, on_order, weekly_demand, lead_days,
  safety_days, review_days and optional pack_size (1), min_order (0), max_order (None),
  discontinued (False). Discontinued items are skipped. Others are included only if
  should_reorder(on_hand, on_order, reorder_point) is true and the order quantity (against
  target_level) is above 0. Returns [(sku, qty)] sorted by days_of_cover ascending, items with
  cover None last, ties by sku ascending.

Example: weekly 14, lead 5, safety 2: reorder point 14. Review 7: target 28. on_hand 10,
on_order 0, pack 6: need 18 -> 18. on_hand 9 -> need 19 -> 24.
