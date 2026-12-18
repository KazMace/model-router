"""A small in-memory query cache."""
from . import config
from .ttl import compute_ttl


def make_key(*parts, **opts):
    """Build a hashable cache key from the arguments of a call."""
    return tuple(parts) + tuple(sorted(opts.items()))


class QueryCache:
    def __init__(self, base=config.CACHE_TTL_BASE):
        self._data = {}
        self.hits = 0
        self.misses = 0
        self.ttl = compute_ttl(base)

    def get(self, key):
        if key in self._data:
            self.hits += 1
            return self._data[key]
        self.misses += 1
        return None

    def put(self, key, value):
        self._data[key] = value

    def clear(self):
        self._data.clear()

    def __len__(self):
        return len(self._data)
