"""Limits that decide how many orders may share one dispatch batch."""

# service level -> most orders allowed in one batch
DEFAULT_CAPS = {"standard": 4, "express": 2, "freight": 1}
DEFAULT_MAX_WEIGHT = 500  # grams per batch


class BatchPolicy:
    """Per-service order caps plus a total weight limit for a batch."""

    def __init__(self, caps=None, max_weight=DEFAULT_MAX_WEIGHT):
        self.caps = dict(caps if caps is not None else DEFAULT_CAPS)
        self.max_weight = self._check_weight(max_weight)

    @staticmethod
    def _check_weight(value):
        if value <= 0:
            raise ValueError("max_weight must be positive")
        return value

    @staticmethod
    def _check_cap(cap):
        if not isinstance(cap, int) or isinstance(cap, bool) or cap < 1:
            raise ValueError("cap must be a whole number of at least 1")
        return cap

    def cap_for(self, service):
        """Order cap for a service; unknown services use the "standard" cap."""
        if service in self.caps:
            return self.caps[service]
        return self.caps.get("standard", 1)

    def set_cap(self, service, cap):
        """Change the cap for one service.  Returns the policy for chaining."""
        self.caps[service] = self._check_cap(cap)
        return self

    def with_max_weight(self, grams):
        """A policy like this one with another weight limit."""
        return BatchPolicy(self.caps, self._check_weight(grams))

    def accepts(self, batch, order):
        """True if ``order`` still fits into ``batch`` (a Batch-like object)."""
        if len(batch.orders) >= self.cap_for(batch.service):
            return False
        return batch.weight + order.weight <= self.max_weight

    def describe(self):
        parts = ["%s=%d" % (s, c) for s, c in sorted(self.caps.items())]
        return "caps(%s) weight<=%d" % (", ".join(parts), self.max_weight)
