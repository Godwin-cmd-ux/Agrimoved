"""User model and authentication persistence helpers."""
import bcrypt
from config.database import get_db, now_iso
from config.roles import ROLES
from utils.validators import normalize_phone, validate_password_strength

def hash_password(password: str) -> str:
    """Hash a password with bcrypt using 12 salt rounds."""
    return bcrypt.hashpw(password.encode('utf-8'), bcrypt.gensalt(rounds=12)).decode('utf-8')
def verify_password(password: str, password_hash: str) -> bool:
    """Verify a password against a bcrypt hash."""
    return bcrypt.checkpw(password.encode('utf-8'), password_hash.encode('utf-8'))
def create(phone: str, password: str, role: str) -> int:
    """Create a user and return the new ID."""
    if role not in ROLES: raise ValueError('Invalid role.')
    valid, message = validate_password_strength(password)
    if not valid: raise ValueError(message)
    cur = get_db().execute('INSERT INTO users (phone, password_hash, role, created_at) VALUES (?, ?, ?, ?)', (normalize_phone(phone), hash_password(password), role, now_iso()))
    return cur.lastrowid
def get_by_phone(phone: str):
    """Fetch a user by phone number."""
    return get_db().execute('SELECT * FROM users WHERE phone = ?', (normalize_phone(phone),)).fetchone()
def get_by_id(user_id: int | str):
    """Fetch a user by ID."""
    return get_db().execute('SELECT * FROM users WHERE id = ?', (user_id,)).fetchone()
def update_last_login(user_id: int) -> None:
    """Update the last-login timestamp for a user."""
    db=get_db(); db.execute('UPDATE users SET last_login = ? WHERE id = ?', (now_iso(), user_id)); db.commit()
def list_all():
    """List all users with role profile names where available."""
    return get_db().execute("SELECT u.*, COALESCE(f.name, d.name, b.company_name, sm.facility_name, 'Administrator') AS display_name FROM users u LEFT JOIN farmers f ON f.user_id=u.id LEFT JOIN drivers d ON d.user_id=u.id LEFT JOIN buyers b ON b.user_id=u.id LEFT JOIN storage_managers sm ON sm.user_id=u.id ORDER BY u.created_at DESC").fetchall()
def set_active(user_id: int, is_active: bool) -> None:
    """Enable or disable a user account."""
    db=get_db(); db.execute('UPDATE users SET is_active = ? WHERE id = ?', (1 if is_active else 0, user_id)); db.commit()
def delete(user_id: int) -> None:
    """Delete a user and cascaded role profile data."""
    db=get_db(); db.execute('DELETE FROM users WHERE id = ?', (user_id,)); db.commit()
