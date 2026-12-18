"""Stock levels per SKU."""
from . import config
from .errors import UnknownSku
from .models import Item
from .ttl import compute_ttl


class Inventory:
    def __init__(self):
        self._items = {}
        self.ttl_hint = compute_ttl(config.CACHE_TTL_BASE, hits=1)

    def add_item(self, sku, qty, name=None):
        if qty < 0:
            raise ValueError("qty must not be negative")
        if sku in self._items:
            self._items[sku].qty += qty
        else:
            self._items[sku] = Item(sku, name or sku, qty)

    def stock_of(self, sku):
        try:
            return self._items[sku].qty
        except KeyError:
            raise UnknownSku(sku) from None

    def skus(self):
        return sorted(self._items)
