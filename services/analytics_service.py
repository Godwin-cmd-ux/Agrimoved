"""Analytics aggregation for admin dashboards and API."""

from config.database import get_db


def dashboard_metrics():
    """Return system-level metrics for charts and summaries."""
    db = get_db()
    counts = {}
    for table in [
        "users",
        "farmers",
        "drivers",
        "buyers",
        "storage_facilities",
        "requests",
        "transactions",
    ]:
        counts[table] = db.execute(f"SELECT COUNT(*) AS count FROM {table}").fetchone()[
            "count"
        ]
    requests_by_status = db.execute(
        "SELECT status, COUNT(*) AS count FROM requests GROUP BY status"
    ).fetchall()
    prices_by_region = db.execute(
        """
        SELECT region, ROUND(AVG(price_per_kg_tzs), 2) AS average_price
        FROM market_prices
        GROUP BY region
        ORDER BY region
        """
    ).fetchall()
    return {
        "counts": counts,
        "requests_by_status": [dict(row) for row in requests_by_status],
        "prices_by_region": [dict(row) for row in prices_by_region],
    }
