"""Helpers for half-open time windows [start, end)."""
from .errors import InvalidWindow


def validate_window(start, end):
    if not start < end:
        raise InvalidWindow("window must satisfy start < end, got [%r, %r)" % (start, end))


def overlaps(a_start, a_end, b_start, b_end):
    """True when [a_start, a_end) and [b_start, b_end) share at least one instant."""
    return a_start < b_end and b_start < a_end
