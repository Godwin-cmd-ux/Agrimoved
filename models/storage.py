"""Storage facility and booking operations."""

from config.database import get_db, utcnow


def create_facility(manager_id, data):
    """Create a storage facility."""
    db = get_db()
    cursor = db.execute(
        """
        INSERT INTO storage_facilities (
            manager_id, name, facility_type, region, district, village,
            gps_lat, gps_lng, capacity_tons, available_tons, contact_phone,
            cost_per_bag_per_month_tzs, accepts_wrs
        )
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """,
        (
            manager_id,
            data["name"],
            data.get("facility_type", "warehouse"),
            data["region"],
            data["district"],
            data.get("village", "Town"),
            float(data.get("gps_lat", -6.8)),
            float(data.get("gps_lng", 39.2)),
            float(data["capacity_tons"]),
            float(data.get("available_tons", data["capacity_tons"])),
            data["contact_phone"],
            float(data["cost_per_bag_per_month_tzs"]),
            1 if data.get("accepts_wrs") else 0,
        ),
    )
    db.commit()
    return cursor.lastrowid


def list_facilities(manager_id=None):
    """Return storage facilities, optionally scoped to a manager."""
    db = get_db()
    if manager_id:
        return db.execute(
            "SELECT * FROM storage_facilities WHERE manager_id = ? ORDER BY name",
            (manager_id,),
        ).fetchall()
    return db.execute("SELECT * FROM storage_facilities ORDER BY region, name").fetchall()


def book_facility(facility_id, farmer_id, quantity_tons, months):
    """Create a booking request for storage."""
    db = get_db()
    cursor = db.execute(
        """
        INSERT INTO storage_bookings
            (facility_id, farmer_id, quantity_tons, months, created_at)
        VALUES (?, ?, ?, ?, ?)
        """,
        (facility_id, farmer_id, quantity_tons, months, utcnow()),
    )
    db.commit()
    return cursor.lastrowid


def update_booking_status(booking_id, manager_id, status):
    """Approve or reject a booking for a manager's facility."""
    if status not in {"accepted", "rejected"}:
        raise ValueError("Booking status must be accepted or rejected")
    db = get_db()
    wrs_number = f"WRS-{booking_id:06d}" if status == "accepted" else None
    cursor = db.execute(
        """
        UPDATE storage_bookings
        SET status = ?, wrs_number = COALESCE(?, wrs_number)
        WHERE id = ?
          AND facility_id IN (SELECT id FROM storage_facilities WHERE manager_id = ?)
        """,
        (status, wrs_number, booking_id, manager_id),
    )
    db.commit()
    if cursor.rowcount == 0:
        raise ValueError("Booking not found for this manager")


def list_bookings(manager_id=None, farmer_id=None):
    """List storage bookings."""
    db = get_db()
    if manager_id:
        return db.execute(
            """
            SELECT storage_bookings.*, storage_facilities.name AS facility_name
            FROM storage_bookings
            JOIN storage_facilities ON storage_facilities.id = storage_bookings.facility_id
            WHERE storage_facilities.manager_id = ?
            ORDER BY storage_bookings.created_at DESC
            """,
            (manager_id,),
        ).fetchall()
    if farmer_id:
        return db.execute(
            "SELECT * FROM storage_bookings WHERE farmer_id = ? ORDER BY created_at DESC",
            (farmer_id,),
        ).fetchall()
    return db.execute("SELECT * FROM storage_bookings ORDER BY created_at DESC").fetchall()
