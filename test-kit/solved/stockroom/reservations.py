"""The reservation service: the public entry point for holding stock."""
from . import config
from .audit import AuditTrail
from .availability import Availability
from .errors import InsufficientStock, InvalidWindow
from .events import EventLog
from .intervals import validate_window
from .models import Reservation
from .store import ReservationStore
from .ttl import compute_ttl


class ReservationService:
    def __init__(self, inventory, store=None, availability=None, events=None, audit=None):
        self.inventory = inventory
        self.store = store if store is not None else ReservationStore()
        self.availability = availability or Availability(inventory, self.store)
        self.events = events if events is not None else EventLog()
        self.audit = audit if audit is not None else AuditTrail()
        self.default_hold = compute_ttl(config.HOLD_BASE)
        self._counter = 0

    def _next_id(self):
        self._counter += 1
        return "R%d" % self._counter

    def can_reserve(self, sku, qty, start, end):
        return self.availability.available(sku, start, end) >= qty

    def reserve(self, sku, qty, start, end):
        if qty <= 0:
            raise ValueError("qty must be positive")
        validate_window(start, end)
        if not self.can_reserve(sku, qty, start, end):
            raise InsufficientStock("%s x%d in [%d, %d)" % (sku, qty, start, end))
        res = Reservation(self._next_id(), sku, qty, start, end)
        self.store.add(res)
        self.availability.invalidate()
        self.events.record("reserved", id=res.id, sku=sku, qty=qty)
        self.audit.log("reserve", res.id)
        return res

    def cancel(self, rid):
        res = self.store.get(rid)
        res.status = "cancelled"
        self.availability.invalidate()
        self.events.record("cancelled", id=rid)
        self.audit.log("cancel", rid)
        return res

    def extend(self, rid, new_end):
        """Move the end of an active reservation later, keeping its start."""
        res = self.store.get(rid)
        if new_end <= res.end:
            raise InvalidWindow("new end must be later than the current end")
        free = self.availability.available(res.sku, res.start, new_end, ignore_id=rid)
        if free < res.qty:
            raise InsufficientStock("cannot extend %s to %d" % (rid, new_end))
        res.end = new_end
        self.availability.invalidate()
        self.events.record("extended", id=rid, end=new_end)
        self.audit.log("extend", rid)
        return res

    def reschedule(self, rid, new_start, new_end):
        """Move an active reservation to a new window."""
        validate_window(new_start, new_end)
        res = self.store.get(rid)
        free = self.availability.available(res.sku, new_start, new_end, ignore_id=rid)
        if free < res.qty:
            raise InsufficientStock("cannot move %s to [%d, %d)" % (rid, new_start, new_end))
        res.start, res.end = new_start, new_end
        self.availability.invalidate()
        self.events.record("rescheduled", id=rid, start=new_start, end=new_end)
        self.audit.log("reschedule", rid)
        return res
