"""A stock movements ledger: every change is an entry, balances are derived."""
from collections import namedtuple

from . import ledger_rules as rules

Entry = namedtuple("Entry", "seq sku kind qty ref running")


class Ledger:
    """Append-only list of movements plus a balance per SKU.

    ``qty`` in an entry is signed (positive adds stock, negative removes it) and
    ``running`` is the SKU's balance right after that entry.
    """

    def __init__(self, allow_negative=False):
        self.allow_negative = allow_negative
        self._entries = []
        self._balances = {}

    def record(self, sku, kind, qty, ref=""):
        """Append a movement and return its Entry."""
        sku = rules.normalize_sku(sku)
        delta = rules.signed_qty(kind, rules.to_qty(qty))
        before = self._balances.get(sku, rules.ZERO)
        if not self.allow_negative and rules.would_go_negative(before, delta):
            raise rules.NegativeBalance(
                "%s would go to %s" % (sku, rules.format_qty(before + delta)))
        after = before + delta
        self._balances[sku] = after
        entry = Entry(len(self._entries) + 1, sku, kind, delta, ref, after)
        self._entries.append(entry)
        return entry

    def balance(self, sku):
        """Current balance of one SKU (zero if it has never moved)."""
        from decimal import Decimal
        got = self._balances.get(rules.normalize_sku(sku), rules.ZERO)
        return got.quantize(Decimal("0.000001"))

    def balances(self):
        """All non-zero balances as ``{sku: Decimal}`` in SKU order."""
        from decimal import Decimal
        q = Decimal("0.000001")
        return {s: b.quantize(q) for s, b in sorted(self._balances.items()) if b.quantize(q) != 0}

    def history(self, sku=None):
        """Entries in the order they were recorded, optionally for one SKU."""
        if sku is None:
            return list(self._entries)
        sku = rules.normalize_sku(sku)
        return [e for e in self._entries if e.sku == sku]

    def total_by_kind(self, kind):
        """Sum of the signed quantities of all entries of one kind."""
        rules.check_kind(kind)
        total = rules.ZERO
        for e in self._entries:
            if e.kind == kind:
                total += e.qty
        return total

    def low_stock(self, threshold):
        """SKUs whose balance is below ``threshold``, in SKU order."""
        limit = rules.to_qty(threshold)
        return [s for s, b in sorted(self._balances.items()) if b < limit]

    def reconcile(self, counts):
        """Compare a stock count ``{sku: qty}`` with the books.

        Returns ``{sku: counted - book}`` for each SKU that disagrees.
        """
        counted = {rules.normalize_sku(s): rules.to_qty(q) for s, q in counts.items()}
        return rules.differences(self._balances, counted)

    def apply_count(self, counts, ref="count"):
        """Record an "adjust" entry for every difference found by reconcile."""
        diffs = self.reconcile(counts)
        for sku, delta in diffs.items():
            self.record(sku, "adjust", delta, ref=ref)
        return diffs

    def snapshot(self):
        """Plain-text balances, one ``SKU quantity`` line each."""
        return "\n".join("%s %s" % (s, rules.format_qty(b))
                         for s, b in self.balances().items())
