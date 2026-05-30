"""Driver and farmer matching helpers."""

from config.database import get_db


def available_jobs():
    """Return transport jobs available for drivers."""
    return get_db().execute(
        """
        SELECT requests.*, farmers.name AS farmer_name
        FROM requests
        JOIN farmers ON farmers.id = requests.farmer_id
        WHERE requests.status = 'Pending'
        ORDER BY requests.created_at ASC
        """
    ).fetchall()


def available_drivers():
    """Return drivers marked as available."""
    return get_db().execute(
        "SELECT * FROM drivers WHERE availability = 'available' ORDER BY rating DESC"
    ).fetchall()
