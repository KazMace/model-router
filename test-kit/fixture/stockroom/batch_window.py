"""Dispatch windows: fixed-width slots of the day that orders are batched into."""
from datetime import datetime, timedelta

DEFAULT_WIDTH_MINUTES = 120


def check_width(width):
    """Validate a window width in minutes; it has to divide a day evenly."""
    if not isinstance(width, int) or isinstance(width, bool) or width <= 0:
        raise ValueError("window width must be a positive number of minutes")
    if (24 * 60) % width:
        raise ValueError("window width must divide 24 hours evenly: %r" % (width,))
    return width


def window_start(when, width=DEFAULT_WIDTH_MINUTES):
    """Start of the window that contains ``when`` (windows are [start, end))."""
    check_width(width)
    minutes = when.hour * 60 + when.minute
    slot = minutes - minutes % width
    return when.replace(hour=slot // 60, minute=slot % 60, second=0, microsecond=0)


def window_end(when, width=DEFAULT_WIDTH_MINUTES):
    return window_start(when, width) + timedelta(minutes=width)


def window_key(when, width=DEFAULT_WIDTH_MINUTES):
    """Sortable key of a window: the ISO text of its start time."""
    return window_start(when, width).isoformat(timespec="minutes")


def same_window(a, b, width=DEFAULT_WIDTH_MINUTES):
    return window_key(a, width) == window_key(b, width)


def label(when, width=DEFAULT_WIDTH_MINUTES):
    """Human label such as ``2025-03-04 10:00-12:00``."""
    start = window_start(when, width)
    end = start + timedelta(minutes=width)
    return "%s-%s" % (start.strftime("%Y-%m-%d %H:%M"), end.strftime("%H:%M"))


def windows_between(first, last, width=DEFAULT_WIDTH_MINUTES):
    """Every window start from the one containing ``first`` to the one containing ``last``."""
    if last < first:
        raise ValueError("last is before first")
    cur = window_start(first, width)
    stop = window_start(last, width)
    out = []
    while cur <= stop:
        out.append(cur)
        cur += timedelta(minutes=width)
    return out


def parse(text):
    """Read ``YYYY-MM-DD HH:MM`` into a datetime."""
    return datetime.strptime(text, "%Y-%m-%d %H:%M")
