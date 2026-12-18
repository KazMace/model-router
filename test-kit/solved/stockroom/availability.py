"""Free-unit queries over a time window, with result caching."""
from . import config
from .cache import QueryCache, make_key
from .intervals import overlaps, validate_window
from .ttl import compute_ttl


class Availability:
    def __init__(self, inventory, store, cache=None):
        self.inventory = inventory
        self.store = store
        self.cache = cache if cache is not None else QueryCache()
        self.cache_ttl = compute_ttl(config.CACHE_TTL_BASE, hits=3)

    def reserved(self, sku, start, end, ignore_id=None):
        """Units of ``sku`` held by active reservations overlapping [start, end)."""
        validate_window(start, end)
        key = make_key("reserved", sku, start, end, ignore_id=ignore_id)
        hit = self.cache.get(key)
        if hit is not None:
            return hit
        total = 0
        for r in self.store.active_for(sku):
            if r.id == ignore_id:
                continue
            if overlaps(r.start, r.end, start, end):
                total += r.qty
        self.cache.put(key, total)
        return total

    def available(self, sku, start, end, ignore_id=None):
        """Free units of ``sku`` in the window, never below zero."""
        stock = self.inventory.stock_of(sku)
        held = self.reserved(sku, start, end, ignore_id=ignore_id)
        return max(0, stock - held)

    def invalidate(self):
        self.cache.clear()
