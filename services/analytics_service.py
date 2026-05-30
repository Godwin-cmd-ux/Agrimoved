"""Analytics queries for admin dashboards."""
from config.database import get_db
def system_summary() -> dict:
    """Return aggregate platform metrics and chart-ready data."""
    db=get_db(); counts={}
    for table in ['users','farmers','drivers','buyers','storage_facilities','requests','transactions']:
        counts[table]=db.execute(f'SELECT COUNT(*) AS count FROM {table}').fetchone()['count']
    request_status=[dict(row) for row in db.execute('SELECT status, COUNT(*) AS count FROM requests GROUP BY status ORDER BY status').fetchall()]
    regional_prices=[dict(row) for row in db.execute('SELECT region, ROUND(AVG(price_per_kg_tzs),2) AS average_price FROM market_prices GROUP BY region ORDER BY region LIMIT 31').fetchall()]
    revenue=db.execute("SELECT COALESCE(SUM(amount_tzs),0) AS total FROM transactions WHERE status='released'").fetchone()['total']
    return {'counts': counts, 'request_status': request_status, 'regional_prices': regional_prices, 'released_escrow_tzs': revenue}
