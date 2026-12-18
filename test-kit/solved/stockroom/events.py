"""An in-memory event log."""
from . import config
from .ttl import compute_ttl


class EventLog:
    def __init__(self):
        self._events = []
        self.retention = compute_ttl(config.EVENT_RETENTION_BASE)

    def record(self, name, **payload):
        self._events.append((name, dict(payload)))

    def names(self):
        return [name for name, _ in self._events]

    def last(self):
        return self._events[-1] if self._events else None
