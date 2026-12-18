# Stock ledger

`stockroom.ledger.Ledger` records stock movements and derives balances from them.
`stockroom.ledger_rules` holds the rules (kinds, signs, quantity parsing).

- Kinds: `receipt` and `return` add stock, `issue` and `scrap` remove it, `adjust`
  carries its own sign (count corrections). Every other kind needs a positive quantity.
- SKUs are trimmed and upper-cased. `"  a1 "` and `"A1"` are the same SKU.
- Quantities may be given as int, float, str or Decimal. They are stored as Decimal and
  must read the way the caller wrote them: `0.1` means one tenth, exactly.
  Balances are added up and compared exactly, with no tolerance.
- An issue that would take a SKU below zero raises `NegativeBalance` and records nothing
  (unless the ledger was created with `allow_negative=True`).
- `history()` lists entries in order; each has a signed `qty` and the SKU's `running`
  balance after it.
- `reconcile(counts)` returns `{sku: counted - book}` for every difference;
  `apply_count` records an `adjust` entry for each.
