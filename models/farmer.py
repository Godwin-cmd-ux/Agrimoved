"""Farmer model operations."""

from config.database import get_db, utcnow


def create_farmer(user_id, name, village=None, district=None, region=None):
    """Create a farmer profile."""
    db = get_db()
    cursor = db.execute(
        """
        INSERT INTO farmers (user_id, name, member_since, village, district, region)
        VALUES (?, ?, ?, ?, ?, ?)
        """,
        (user_id, name, utcnow(), village, district, region),
    )
    db.commit()
    return cursor.lastrowid


def get_farmer_by_user(user_id):
    """Return farmer profile by user id."""
    return get_db().execute("SELECT * FROM farmers WHERE user_id = ?", (user_id,)).fetchone()


def list_farmer_requests(farmer_id):
    """Return transport requests for a farmer."""
    return get_db().execute(
        "SELECT * FROM requests WHERE farmer_id = ? ORDER BY created_at DESC",
        (farmer_id,),
    ).fetchall()
