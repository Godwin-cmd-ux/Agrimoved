"""Driver model operations."""

from config.database import get_db


def create_driver(
    user_id,
    name,
    vehicle_type="truck",
    vehicle_registration=None,
    license_number=None,
):
    """Create a driver profile."""
    db = get_db()
    cursor = db.execute(
        """
        INSERT INTO drivers
            (user_id, name, vehicle_type, vehicle_registration, license_number)
        VALUES (?, ?, ?, ?, ?)
        """,
        (user_id, name, vehicle_type, vehicle_registration, license_number),
    )
    db.commit()
    return cursor.lastrowid


def get_driver_by_user(user_id):
    """Return driver profile by user id."""
    return get_db().execute("SELECT * FROM drivers WHERE user_id = ?", (user_id,)).fetchone()


def set_availability(driver_id, availability):
    """Update a driver's availability."""
    if availability not in {"available", "busy"}:
        raise ValueError("Availability must be available or busy")
    db = get_db()
    db.execute(
        "UPDATE drivers SET availability = ? WHERE id = ?",
        (availability, driver_id),
    )
    db.commit()
