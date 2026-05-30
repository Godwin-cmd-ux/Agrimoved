"""Transport request model helpers."""
from config.constants import STATUS_FLOW
from config.database import get_db, now_iso

def create_request(farmer_id: int, pickup_location: str, destination: str, goods_type: str, quantity: str, distance_km: float | None=None, price: float | None=None, eta_minutes: int | None=None) -> int:
    """Create a transport request."""
    db=get_db(); cur=db.execute("INSERT INTO requests (farmer_id, pickup_location, destination, goods_type, quantity, status, distance_km, price, eta_minutes, created_at) VALUES (?, ?, ?, ?, ?, 'Pending', ?, ?, ?, ?)", (farmer_id, pickup_location, destination, goods_type, quantity, distance_km, price, eta_minutes, now_iso()))
    db.execute('UPDATE farmers SET total_requests = total_requests + 1 WHERE id = ?', (farmer_id,)); db.commit(); return cur.lastrowid
def get(request_id: int):
    """Fetch a transport request with farmer and driver names."""
    return get_db().execute('SELECT r.*, f.name AS farmer_name, d.name AS driver_name FROM requests r JOIN farmers f ON f.id=r.farmer_id LEFT JOIN drivers d ON d.id=r.driver_id WHERE r.id=?', (request_id,)).fetchone()
def list_requests(role: str | None=None, farmer_id: int | None=None, driver_id: int | None=None):
    """List transport requests filtered for a user role."""
    sql='SELECT r.*, f.name AS farmer_name, d.name AS driver_name FROM requests r JOIN farmers f ON f.id=r.farmer_id LEFT JOIN drivers d ON d.id=r.driver_id'; clauses=[]; params=[]
    if farmer_id: clauses.append('r.farmer_id = ?'); params.append(farmer_id)
    if driver_id: clauses.append("(r.driver_id = ? OR r.status = 'Pending')"); params.append(driver_id)
    elif role == 'driver': clauses.append("r.status = 'Pending'")
    if clauses: sql += ' WHERE ' + ' AND '.join(clauses)
    sql += ' ORDER BY r.created_at DESC'
    return get_db().execute(sql, params).fetchall()
def accept_request(request_id: int, driver_id: int) -> bool:
    """Assign a pending transport request to a driver."""
    db=get_db(); cur=db.execute("UPDATE requests SET driver_id=?, status='Accepted' WHERE id=? AND status='Pending'", (driver_id, request_id))
    if cur.rowcount: db.execute("UPDATE drivers SET availability='busy' WHERE id=?", (driver_id,))
    db.commit(); return cur.rowcount > 0
def update_status(request_id: int, driver_id: int, status: str) -> None:
    """Update a delivery status according to the allowed status flow."""
    db=get_db(); current=get(request_id)
    if not current or current['driver_id'] != driver_id: raise ValueError('Request not assigned to this driver.')
    if status not in STATUS_FLOW.get(current['status'], []): raise ValueError(f"Cannot change status from {current['status']} to {status}.")
    completed_at = now_iso() if status == 'Delivered' else None
    db.execute('UPDATE requests SET status=?, completed_at=COALESCE(?, completed_at) WHERE id=?', (status, completed_at, request_id))
    if status == 'Delivered':
        db.execute("UPDATE drivers SET availability='available', total_deliveries=total_deliveries+1, completed_today=completed_today+1, earnings=earnings+COALESCE(?,0), points=points+20 WHERE id=?", (current['price'], driver_id))
        db.execute('UPDATE farmers SET total_delivered=total_delivered+1, points=points+10 WHERE id=?', (current['farmer_id'],))
    db.commit()
def rate_request(request_id: int, farmer_id: int, rating: int, review: str='') -> None:
    """Rate a completed delivery."""
    if rating < 1 or rating > 5: raise ValueError('Rating must be between 1 and 5.')
    db=get_db(); db.execute("UPDATE requests SET rating=?, review=? WHERE id=? AND farmer_id=? AND status='Delivered'", (rating, review, request_id, farmer_id)); db.commit()
