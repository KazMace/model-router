"""Time-to-live calculation shared by the caches, logs and schedulers."""
from . import config


def compute_ttl(base, hits=0, cap=config.TTL_CAP):
    """Return how long (seconds) an entry should live.

    The lifetime doubles with every hit, up to 5 doublings, and never exceeds ``cap``.
    """
    if base < 0:
        raise ValueError("base must not be negative")
    if hits < 0:
        raise ValueError("hits must not be negative")
    return min(cap, base * (2 ** min(hits, 5)))
