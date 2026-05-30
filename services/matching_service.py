"""Driver matching helpers."""
from config.database import get_db
def available_drivers(limit: int=10):
    """Return currently available drivers sorted by rating."""
    return get_db().execute("SELECT * FROM drivers WHERE availability='available' ORDER BY rating DESC, points DESC LIMIT ?", (limit,)).fetchall()
