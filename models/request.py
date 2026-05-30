"""Transport request model operations."""

from config.database import get_db, utcnow
from config.constants import REQUEST_STATUS_FLOW


def create_request(farmer_id, pickup_location, destination, goods_type, quantity, **extra):
    """Create a transport request."""
    db = get_db()
    cursor = db.execute(
        """
        INSERT INTO requests (
            farmer_id, pickup_location, destination, goods_type, quantity,
            status, eta_minutes, distance_km, price, created_at
        )
        VALUES (?, ?, ?, ?, ?, 'Pending', ?, ?, ?, ?)
        """,
        (
            farmer_id,
            pickup_location,
            destination,
            goods_type,
            quantity,
            extra.get("eta_minutes"),
            extra.get("distance_km"),
            extra.get("price"),
            utcnow(),
        ),
    )
    db.execute(
        "UPDATE farmers SET total_requests = total_requests + 1 WHERE id = ?",
        (farmer_id,),
    )
    db.commit()
    return cursor.lastrowid


def list_requests(role=None, profile_id=None):
    """List transport requests scoped by role when applicable."""
    db = get_db()
    if role == "farmer":
        return db.execute(
            "SELECT * FROM requests WHERE farmer_id = ? ORDER BY created_at DESC",
            (profile_id,),
        ).fetchall()
    if role == "driver":
        return db.execute(
            """
            SELECT * FROM requests
            WHERE driver_id = ? OR status = 'Pending'
            ORDER BY created_at DESC
            """,
            (profile_id,),
        ).fetchall()
    return db.execute("SELECT * FROM requests ORDER BY created_at DESC").fetchall()


def accept_request(request_id, driver_id):
    """Assign a pending request to a driver."""
    db = get_db()
    cursor = db.execute(
        """
        UPDATE requests
        SET driver_id = ?, status = 'Accepted'
        WHERE id = ? AND status = 'Pending'
        """,
        (driver_id, request_id),
    )
    db.execute("UPDATE drivers SET availability = 'busy' WHERE id = ?", (driver_id,))
    db.commit()
    if cursor.rowcount == 0:
        raise ValueError("Request is not available")


def update_status(request_id, driver_id, status):
    """Move a request through the allowed delivery status flow."""
    db = get_db()
    request = db.execute(
        "SELECT * FROM requests WHERE id = ? AND driver_id = ?",
        (request_id, driver_id),
    ).fetchone()
    if request is None:
        raise ValueError("Request not found for this driver")
    if status not in REQUEST_STATUS_FLOW.get(request["status"], []):
        raise ValueError(f"Cannot move from {request['status']} to {status}")
    completed_at = utcnow() if status == "Delivered" else None
    db.execute(
        """
        UPDATE requests
        SET status = ?, completed_at = COALESCE(?, completed_at)
        WHERE id = ?
        """,
        (status, completed_at, request_id),
    )
    if status == "Delivered":
        db.execute(
            """
            UPDATE drivers
            SET availability = 'available',
                total_deliveries = total_deliveries + 1,
                completed_today = completed_today + 1,
                earnings = earnings + COALESCE((SELECT price FROM requests WHERE id = ?), 0)
            WHERE id = ?
            """,
            (request_id, driver_id),
        )
        db.execute(
            """
            UPDATE farmers
            SET total_delivered = total_delivered + 1, points = points + 10
            WHERE id = ?
            """,
            (request["farmer_id"],),
        )
    db.commit()


def rate_request(request_id, farmer_id, rating, review=None):
    """Record farmer feedback for a delivered request."""
    db = get_db()
    db.execute(
        """
        UPDATE requests
        SET rating = ?, review = ?
        WHERE id = ? AND farmer_id = ? AND status = 'Delivered'
        """,
        (rating, review, request_id, farmer_id),
    )
    db.commit()
