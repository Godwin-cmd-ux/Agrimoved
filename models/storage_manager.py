"""Storage manager model operations."""

from config.database import get_db


def create_storage_manager(user_id, facility_name, region=None, district=None):
    """Create a storage manager profile."""
    db = get_db()
    cursor = db.execute(
        """
        INSERT INTO storage_managers (user_id, facility_name, region, district)
        VALUES (?, ?, ?, ?)
        """,
        (user_id, facility_name, region, district),
    )
    db.commit()
    return cursor.lastrowid


def get_manager_by_user(user_id):
    """Return storage manager profile by user id."""
    return get_db().execute(
        "SELECT * FROM storage_managers WHERE user_id = ?",
        (user_id,),
    ).fetchone()
