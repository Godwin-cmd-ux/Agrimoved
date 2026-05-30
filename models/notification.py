"""Notification model helpers."""
from config.database import get_db, now_iso

def create(user_id: int, message: str, type_: str='info', request_id: int | None=None) -> int:
    """Create a notification."""
    cur=get_db().execute('INSERT INTO notifications (user_id, request_id, message, type, created_at) VALUES (?, ?, ?, ?, ?)', (user_id, request_id, message, type_, now_iso())); get_db().commit(); return cur.lastrowid
def list_for_user(user_id: int):
    """List notifications for a user."""
    return get_db().execute('SELECT * FROM notifications WHERE user_id=? ORDER BY created_at DESC LIMIT 50', (user_id,)).fetchall()
def mark_read(notification_id: int, user_id: int) -> None:
    """Mark a notification as read."""
    db=get_db(); db.execute('UPDATE notifications SET is_read=1 WHERE id=? AND user_id=?', (notification_id, user_id)); db.commit()
