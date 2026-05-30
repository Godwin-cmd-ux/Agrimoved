"""Formatting and serialization helpers."""

from datetime import datetime


def row_to_dict(row):
    """Convert a sqlite row to a plain dict."""
    return dict(row) if row is not None else None


def rows_to_dicts(rows):
    """Convert sqlite rows to serializable dictionaries."""
    return [dict(row) for row in rows]


def format_tzs(amount):
    """Format Tanzanian shillings for display."""
    return f"TZS {float(amount or 0):,.0f}"


def parse_iso(value):
    """Parse an ISO timestamp when available."""
    return datetime.fromisoformat(value) if value else None
