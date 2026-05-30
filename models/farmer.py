"""Farmer model helpers."""
from config.database import get_db, now_iso

def create_profile(user_id: int, name: str, village: str = '', district: str = '', region: str = '') -> int:
    """Create a farmer profile for a user."""
    cur = get_db().execute('INSERT INTO farmers (user_id, name, member_since, village, district, region) VALUES (?, ?, ?, ?, ?, ?)', (user_id, name, now_iso(), village, district, region))
    return cur.lastrowid
def get_by_user_id(user_id: int):
    """Return a farmer profile by user ID."""
    return get_db().execute('SELECT * FROM farmers WHERE user_id = ?', (user_id,)).fetchone()
def get(farmer_id: int):
    """Return a farmer by profile ID."""
    return get_db().execute('SELECT * FROM farmers WHERE id = ?', (farmer_id,)).fetchone()
def list_all():
    """List all farmers."""
    return get_db().execute('SELECT f.*, u.phone FROM farmers f JOIN users u ON u.id = f.user_id').fetchall()
