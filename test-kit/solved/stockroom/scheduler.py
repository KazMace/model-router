"""Expiry of unconfirmed holds."""
from . import config
from .ttl import compute_ttl


class HoldScheduler:
    def __init__(self, service, hold_base=config.HOLD_BASE):
        self.service = service
        self.hold_base = hold_base
        self._due = {}

    def default_hold(self):
        return compute_ttl(self.hold_base)

    def track(self, reservation, now):
        self._due[reservation.id] = now + self.default_hold()

    def due(self, now):
        return sorted(rid for rid, t in self._due.items() if t <= now)

    def expire(self, now):
        expired = self.due(now)
        for rid in expired:
            self.service.cancel(rid)
            del self._due[rid]
        return expired
