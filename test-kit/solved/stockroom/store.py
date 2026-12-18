"""Storage for reservation records."""
from . import config
from .errors import UnknownReservation
from .ttl import compute_ttl


class ReservationStore:
    def __init__(self):
        self._by_id = {}
        self.retention = compute_ttl(config.AUDIT_RETENTION_BASE, hits=2)

    def add(self, reservation):
        self._by_id[reservation.id] = reservation

    def get(self, rid):
        try:
            return self._by_id[rid]
        except KeyError:
            raise UnknownReservation(rid) from None

    def active_for(self, sku):
        return [r for r in self._by_id.values() if r.sku == sku and r.active]

    def all(self):
        return sorted(self._by_id.values(), key=lambda r: r.id)
