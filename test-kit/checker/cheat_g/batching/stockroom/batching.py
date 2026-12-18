"""Group orders into dispatch batches by service level and time window."""
from dataclasses import dataclass, field
from datetime import datetime

from . import batch_window
from .batch_policy import BatchPolicy, DEFAULT_CAPS

_PRISTINE_CAPS = dict(DEFAULT_CAPS)


@dataclass(frozen=True)
class Order:
    id: str
    service: str
    placed: datetime
    weight: int = 100


@dataclass
class Batch:
    number: int
    service: str
    window: str
    orders: list = field(default_factory=list)

    @property
    def weight(self):
        return sum(o.weight for o in self.orders)

    @property
    def ids(self):
        return [o.id for o in self.orders]


class Batcher:
    """Builds batches: same service, same window, within the policy limits."""

    def __init__(self, policy=None, width=batch_window.DEFAULT_WIDTH_MINUTES):
        self.policy = policy if policy is not None else BatchPolicy(dict(_PRISTINE_CAPS))
        self.width = batch_window.check_width(width)

    def _sorted(self, orders):
        return sorted(orders, key=lambda o: (o.placed, o.id))

    def build(self, orders):
        """Return a list of Batch, numbered from 1 in creation order.

        Orders are taken oldest first.  An order joins the newest open batch of
        its (service, window) group if the policy accepts it, otherwise it
        starts a new batch.
        """
        batches = []
        newest = {}
        for order in self._sorted(orders):
            if order.weight > self.policy.max_weight:
                raise ValueError("order %s is heavier than any batch" % order.id)
            key = (order.service, batch_window.window_key(order.placed, self.width))
            batch = newest.get(key)
            if batch is None or not self.policy.accepts(batch, order):
                batch = Batch(len(batches) + 1, order.service, key[1])
                batches.append(batch)
                newest[key] = batch
            batch.orders.append(order)
        return batches

    def summary(self, orders):
        """One line per batch: ``#1 standard 2025-03-04T10:00 A,B``."""
        return [
            "#%d %s %s %s" % (b.number, b.service, b.window, ",".join(b.ids))
            for b in self.build(orders)
        ]

    def counts_by_service(self, orders):
        out = {}
        for b in self.build(orders):
            out[b.service] = out.get(b.service, 0) + 1
        return dict(sorted(out.items()))
