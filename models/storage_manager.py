"""Storage manager profile helpers."""
from config.database import get_db

def create_profile(user_id: int, facility_name: str='', region: str='', district: str='') -> int:
    """Create a storage manager profile."""
    cur = get_db().execute('INSERT INTO storage_managers (user_id, facility_name, region, district) VALUES (?, ?, ?, ?)', (user_id, facility_name, region, district)); return cur.lastrowid
def get_by_user_id(user_id: int):
    """Return storage manager by user ID."""
    return get_db().execute('SELECT * FROM storage_managers WHERE user_id = ?', (user_id,)).fetchone()
def get(manager_id: int):
    """Return storage manager by ID."""
    return get_db().execute('SELECT * FROM storage_managers WHERE id = ?', (manager_id,)).fetchone()
