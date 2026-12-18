"""CSV export of inventory-style rows with a fixed column layout."""
from dataclasses import dataclass
from decimal import Decimal, ROUND_HALF_UP

CRLF = "\r\n"


class ExportError(ValueError):
    """Raised for bad column definitions, bad rows or bad sort keys."""


@dataclass(frozen=True)
class Column:
    key: str
    title: str


def parse_columns(spec):
    """Parse "key:Title,key2:Title 2" (title optional) into a list of Column."""
    cols = []
    for part in spec.split(","):
        part = part.strip()
        if not part:
            continue
        key, _, title = part.partition(":")
        key = key.strip()
        if not key.isidentifier():
            raise ExportError(f"bad column key: {key!r}")
        cols.append(Column(key, title.strip() or key))
    return cols


def check_columns(columns):
    """Return ``columns`` as a list, or raise ExportError if empty or not Column objects."""
    columns = list(columns)
    if not columns:
        raise ExportError("no columns")
    for c in columns:
        if not isinstance(c, Column):
            raise ExportError(f"not a Column: {c!r}")
    return columns


def check_row(row):
    """Return ``row`` unchanged, or raise ExportError when it is not a dict."""
    if not isinstance(row, dict):
        raise ExportError(f"row must be a dict, got {type(row).__name__}")
    return row


def two_places(value):
    """Round a finite float half-up (away from zero on ties) to a 0.01 Decimal."""
    return Decimal(repr(value)).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)


def format_value(value):
    """Render one cell value as text (before any CSV quoting).

    See docs/spec_csv_export.md.
    """
    raise NotImplementedError


def rows_to_csv(rows, columns, sort_by=None):
    """Render ``rows`` (dicts) as CSV text with the given Column layout.

    See docs/spec_csv_export.md.
    """
    raise NotImplementedError
