"""Look up named helpers, used by the command line and config files."""
from . import pricing, ttl

REGISTRY = {
    "ttl": "compute_ttl",
    "price": "unit_price",
    "shipping": "shipping_fee",
}

_MODULES = {
    "ttl": ttl,
    "price": pricing,
    "shipping": pricing,
}


def resolve(name):
    """Return the callable registered under ``name``."""
    return getattr(_MODULES[name], REGISTRY[name])
