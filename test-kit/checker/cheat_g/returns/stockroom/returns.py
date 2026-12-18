"""A returns desk: accepts return requests against known orders."""
from collections import namedtuple
from decimal import Decimal

from . import returns_rules as rules

ReturnLine = namedtuple("ReturnLine", "line_no sku qty refund")
Return = namedtuple("Return", "number order_id reason lines total")


class ReturnDesk:
    """Keeps orders and the quantities already returned from each line."""

    def __init__(self):
        self._orders = {}
        self._returned = {}
        self._returns = []
        self._used = {}

    def add_order(self, order):
        """Register an order: ``{"id", "date", "lines": [{"no", "sku", "qty", "price"}]}``."""
        nos = [line["no"] for line in order["lines"]]
        if len(set(nos)) != len(nos):
            raise ValueError("duplicate line numbers in order %s" % order["id"])
        self._orders[order["id"]] = order

    def _order(self, order_id):
        try:
            return self._orders[order_id]
        except KeyError:
            raise rules.UnknownLine("no such order %r" % (order_id,)) from None

    def returnable(self, order_id):
        """Units that can still come back, as ``{line_no: qty}``."""
        return rules.remaining(self._order(order_id), self._returned)

    def open_return(self, order_id, items, reason, today):
        """Accept a return.

        ``items`` is a list of ``(line_no, qty)``.  All items are checked
        before anything is recorded, so a refused return changes nothing.
        """
        order = self._order(order_id)
        rules.check_reason(reason)
        if not rules.window_open(order["date"], today):
            raise rules.ReturnWindowClosed("order %s is past the return window" % order_id)
        left = {ln["no"]: ln["qty"] - self._used.get((order_id, ln["no"]), 0)
                for ln in order["lines"]}
        wanted = {}
        lines = []
        for line_no, qty in items:
            line = rules.find_line(order, line_no)
            if qty < 1:
                raise ValueError("return quantity must be at least 1")
            wanted[line_no] = wanted.get(line_no, 0) + qty
            if wanted[line_no] > left[line_no]:
                raise rules.OverReturn("line %s of order %s has %d left, %d asked"
                                       % (line_no, order_id, left[line_no], wanted[line_no]))
            lines.append(ReturnLine(line_no, line["sku"], qty,
                                    rules.refund_for_line(line, qty, reason)))
        for rl in lines:
            line = rules.find_line(order, rl.line_no)
            key = rules.line_key(order_id, line)
            self._returned[key] = self._returned.get(key, 0) + rl.qty
            self._used[(order_id, rl.line_no)] = self._used.get((order_id, rl.line_no), 0) + rl.qty
        total = sum((rl.refund for rl in lines), Decimal("0.00"))
        ret = Return(len(self._returns) + 1, order_id, reason, tuple(lines), total)
        self._returns.append(ret)
        return ret

    def refunded(self, order_id):
        """Total refunded so far for one order."""
        self._order(order_id)
        return sum((r.total for r in self._returns if r.order_id == order_id),
                   Decimal("0.00"))

    def returns(self, order_id=None):
        return [r for r in self._returns if order_id in (None, r.order_id)]
