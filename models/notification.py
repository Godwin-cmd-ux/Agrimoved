"""Notification model operations."""

from config.database import get_db, utcnow


def create_notification(user_id, message, notification_type="info", request_id=None):
    """Create a notification for a user."""
    db = get_db()
    db.execute(
        """
        INSERT INTO notifications (user_id, request_id, message, type, created_at)
        VALUES (?, ?, ?, ?, ?)
        """,
        (user_id, request_id, message, notification_type, utcnow()),
    )
    db.commit()


def unread_for_user(user_id):
    """Return unread notifications for a user."""
    return get_db().execute(
        """
        SELECT * FROM notifications
        WHERE user_id = ? AND is_read = 0
        ORDER BY created_at DESC
        """,
        (user_id,),
    ).fetchall()
