"""Buyer model operations."""

from config.database import get_db, utcnow


def create_buyer(user_id, company_name):
    """Create a buyer profile."""
    db = get_db()
    cursor = db.execute(
        "INSERT INTO buyers (user_id, company_name) VALUES (?, ?)",
        (user_id, company_name),
    )
    db.commit()
    return cursor.lastrowid


def get_buyer_by_user(user_id):
    """Return buyer profile by user id."""
    return get_db().execute("SELECT * FROM buyers WHERE user_id = ?", (user_id,)).fetchone()


def verify_buyer(buyer_id, admin_user_id, verified=True):
    """Mark a buyer as verified or unverified."""
    db = get_db()
    db.execute(
        """
        UPDATE buyers
        SET verification_status = ?, verified_by = ?, verified_at = ?
        WHERE id = ?
        """,
        ("verified" if verified else "pending", admin_user_id, utcnow(), buyer_id),
    )
    db.commit()
