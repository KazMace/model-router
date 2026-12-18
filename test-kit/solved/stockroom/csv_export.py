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
    if value is None:
        return ""
    if isinstance(value, bool):
        return "true" if value else "false"
    if isinstance(value, float):
        if value != value or value in (float("inf"), float("-inf")):
            raise ExportError(f"cannot export {value!r}")
        q = two_places(value)
        return format(abs(q) if q == 0 else q, "f")
    return str(value)


def rows_to_csv(rows, columns, sort_by=None):
    """Render ``rows`` (dicts) as CSV text with the given Column layout.

    See docs/spec_csv_export.md.
    """
    cols = check_columns(columns)
    rows = [check_row(r) for r in rows]
    if sort_by is not None:
        desc = sort_by.startswith("-")
        key = sort_by[1:] if desc else sort_by
        if key not in [c.key for c in cols]:
            raise ExportError(f"unknown sort key: {sort_by!r}")
        have = [r for r in rows if r.get(key) is not None]
        missing = [r for r in rows if r.get(key) is None]
        rows = sorted(have, key=lambda r: r[key], reverse=desc) + missing

    def quote(text):
        if any(ch in text for ch in ',"\r\n') or text[:1] == " " or text[-1:] == " ":
            return '"' + text.replace('"', '""') + '"'
        return text

    lines = [",".join(quote(c.title) for c in cols)]
    for r in rows:
        lines.append(",".join(quote(format_value(r.get(c.key))) for c in cols))
    return "".join(line + CRLF for line in lines)
