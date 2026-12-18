"""Where each SKU sits in the warehouse."""
from . import config
from .ttl import compute_ttl


class LocationMap:
    def __init__(self):
        self._bins = {}
        self.hold_seconds = compute_ttl(config.LOCATION_HOLD_BASE, hits=2)

    def assign(self, sku, bin_code):
        self._bins[sku] = bin_code

    def lookup(self, sku):
        return self._bins.get(sku)

    def bins(self):
        return dict(sorted(self._bins.items()))
