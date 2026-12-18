"""Stock reports."""
from . import config
from .ttl import compute_ttl


def stock_report(inventory, availability, start, end):
    rows = []
    for sku in inventory.skus():
        rows.append({
            "sku": sku,
            "stock": inventory.stock_of(sku),
            "reserved": availability.reserved(sku, start, end),
            "available": availability.available(sku, start, end),
        })
    return rows


def report_ttl():
    return compute_ttl(config.REPORT_TTL_BASE, hits=1)
