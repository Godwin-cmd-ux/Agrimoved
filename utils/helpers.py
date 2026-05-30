"""Display and serialization helpers."""
from datetime import datetime
def row_to_dict(row):
    """Convert a sqlite Row to a plain dict."""
    return dict(row) if row is not None else None
def rows_to_dicts(rows):
    """Convert sqlite Row objects to dictionaries."""
    return [dict(row) for row in rows]
def format_tzs(value) -> str:
    """Format a value in Tanzanian shillings."""
    return f"TZS {float(value or 0):,.0f}"
def format_date(value: str | None) -> str:
    """Format an ISO date string for humans."""
    if not value: return ''
    try: return datetime.fromisoformat(value).strftime('%d %b %Y %H:%M')
    except ValueError: return value
