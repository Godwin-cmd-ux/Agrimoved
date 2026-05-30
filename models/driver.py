"""Driver model helpers."""
from config.database import get_db

def create_profile(user_id: int, name: str, vehicle_type: str='truck', vehicle_registration: str='', license_number: str='') -> int:
    """Create a driver profile for a user."""
    cur = get_db().execute('INSERT INTO drivers (user_id, name, vehicle_type, vehicle_registration, license_number) VALUES (?, ?, ?, ?, ?)', (user_id, name, vehicle_type, vehicle_registration, license_number))
    return cur.lastrowid
def get_by_user_id(user_id: int):
    """Return a driver profile by user ID."""
    return get_db().execute('SELECT * FROM drivers WHERE user_id = ?', (user_id,)).fetchone()
def get(driver_id: int):
    """Return a driver profile by ID."""
    return get_db().execute('SELECT * FROM drivers WHERE id = ?', (driver_id,)).fetchone()
def set_availability(driver_id: int, availability: str) -> None:
    """Update driver availability."""
    if availability not in {'available','busy','offline'}: raise ValueError('Invalid availability.')
    db=get_db(); db.execute('UPDATE drivers SET availability = ? WHERE id = ?', (availability, driver_id)); db.commit()
def leaderboard():
    """Return drivers ordered by performance points and rating."""
    return get_db().execute('SELECT * FROM drivers ORDER BY points DESC, rating DESC LIMIT 20').fetchall()
