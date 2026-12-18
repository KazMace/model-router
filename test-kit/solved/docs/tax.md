# Tax (stockroom/tax.py)

Money is integer cents, rates are basis points (1 bp = 0.01 %). Non-int money raises TypeError.
Every rounding in this module is "half away from zero": 2.5 -> 3 and -2.5 -> -3.

## Rates
standard 2000, reduced 700, super_reduced 250, zero 0. Unknown category: ValueError.

## Functions
- `div_round(n, d)`: n / d rounded half away from zero; d <= 0 is a ValueError.
- `tax_on(net, category)`: net * rate / 10000, rounded. Works for negative net (credit
  notes): tax_on(-105, "reduced") = -7 (7.35 rounds to 7), tax_on(-50, "standard") = -10.
- `split_gross(gross, category)`: net = gross * 10000 / (10000 + rate) rounded; tax = gross - net.
  So net + tax == gross always. Example: 1000 standard -> (833, 167).
- `apply_discount(net, discount_bp)`: net minus the rounded discount (net * bp / 10000).
  discount_bp must be 0..10000 inclusive (10000 = 100 % is allowed), else ValueError.
- `invoice_totals(lines, discount_bp=0, export=False)`: lines are (net_cents, category).
  1. Net amounts are summed per category.
  2. The discount is applied to each category sum.
  3. Tax is computed once per category on the discounted sum (not per line).
  4. export=True means tax is 0 everywhere.
  Returns {"net", "tax", "gross", "by_category": {category: (net, tax)}}.
  Empty lines give all zeros and an empty by_category. Unknown category: ValueError.
- `cash_round(cents)`: round to a multiple of 5. Remainder 0-2 rounds down, 3-4 rounds up,
  mirrored for negatives: 1002 -> 1000, 1003 -> 1005, -1003 -> -1005, -1002 -> -1000.
- `effective_rate_bp(net, tax)`: tax * 10000 / net, rounded half away from zero; net 0 gives 0.
  A negative net is handled by negating both, so credit notes give the same rate as invoices.

Example: lines [(1050, "reduced"), (1050, "reduced")] give tax 147 (2100 * 7 % = 147), whereas
per-line rounding would give 74 + 74 = 148.
