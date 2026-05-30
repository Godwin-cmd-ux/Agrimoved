"""Authentication and session business logic."""
import secrets
from datetime import datetime, timedelta, timezone
from flask import current_app, request, session
from flask_login import UserMixin, login_user
from config.database import get_db, now_iso
from models import buyer, driver, farmer, storage_manager, user
from services.sms_service import send_sms
from utils.validators import is_valid_phone, normalize_phone
class AuthUser(UserMixin):
    """Small Flask-Login adapter over a sqlite user row."""
    def __init__(self, row):
        self.row = row
        self.id = str(row['id'])
        self.phone = row['phone']
        self.role = row['role']
        self._is_active = bool(row['is_active'])

    @property
    def is_active(self):
        """Return whether Flask-Login should treat the account as active."""
        return self._is_active

def load_user_by_id(user_id: str):
    """Load a user row for Flask-Login."""
    return user.get_by_id(user_id)
def register_user(data: dict) -> tuple[int, str]:
    """Register a user and matching role profile."""
    phone=normalize_phone(data.get('phone','')); role=data.get('role',''); password=data.get('password','')
    name=data.get('name') or data.get('company_name') or data.get('facility_name') or 'AgriMove User'
    if not is_valid_phone(phone): raise ValueError('Use a valid Tanzanian phone number.')
    if user.get_by_phone(phone): raise ValueError('A user with this phone already exists.')
    db=get_db()
    try:
        user_id=user.create(phone, password, role)
        if role=='farmer': farmer.create_profile(user_id, name, data.get('village',''), data.get('district',''), data.get('region',''))
        elif role=='driver': driver.create_profile(user_id, name, data.get('vehicle_type','truck'), data.get('vehicle_registration',''), data.get('license_number',''))
        elif role=='buyer': buyer.create_profile(user_id, data.get('company_name') or name)
        elif role=='storage_manager': storage_manager.create_profile(user_id, data.get('facility_name') or name, data.get('region',''), data.get('district',''))
        elif role=='admin': pass
        else: raise ValueError('Invalid role.')
        db.commit(); return user_id, role
    except Exception:
        db.rollback(); raise
def authenticate(phone: str, password: str) -> tuple[bool, str, dict | None]:
    """Authenticate phone/password with lockout protection."""
    normalized=normalize_phone(phone); locked_until=get_lockout(normalized)
    if locked_until: return False, f'Too many failed attempts. Try again after {locked_until}.', None
    row=user.get_by_phone(normalized)
    if not row or not row['is_active'] or not user.verify_password(password, row['password_hash']):
        record_failed_login(normalized); return False, 'Invalid phone or password.', None
    clear_failed_logins(normalized); token=create_session(row['id']); session.clear(); session.permanent=True
    session['user_id']=row['id']; session['user_role']=row['role']; session['session_token']=token; session['last_activity']=now_iso()
    login_user(AuthUser(row)); user.update_last_login(row['id']); return True, 'Login successful.', dict(row)
def create_session(user_id: int) -> str:
    """Create a database-backed session token."""
    expires=datetime.now(timezone.utc)+timedelta(minutes=int(current_app.config.get('SESSION_TIMEOUT_MINUTES',30)))
    token=secrets.token_urlsafe(32); db=get_db()
    db.execute('INSERT INTO user_sessions (user_id, session_token, ip_address, user_agent, expires_at, created_at) VALUES (?, ?, ?, ?, ?, ?)', (user_id, token, request.remote_addr, request.headers.get('User-Agent',''), expires.isoformat(timespec='seconds'), now_iso())); db.commit(); return token
def destroy_session(token: str | None) -> None:
    """Remove a session token from the database."""
    if token: db=get_db(); db.execute('DELETE FROM user_sessions WHERE session_token=?', (token,)); db.commit()
def extend_session(token: str) -> bool:
    """Extend an active database session and return whether it is valid."""
    db=get_db(); row=db.execute('SELECT * FROM user_sessions WHERE session_token=?', (token,)).fetchone()
    if not row: return False
    expires=datetime.fromisoformat(row['expires_at']); expires=expires if expires.tzinfo else expires.replace(tzinfo=timezone.utc)
    now=datetime.now(timezone.utc)
    if expires <= now: db.execute('DELETE FROM user_sessions WHERE session_token=?', (token,)); db.commit(); return False
    db.execute('UPDATE user_sessions SET expires_at=? WHERE session_token=?', ((now+timedelta(minutes=int(current_app.config.get('SESSION_TIMEOUT_MINUTES',30)))).isoformat(timespec='seconds'), token)); db.commit(); return True
def get_lockout(phone: str) -> str | None:
    """Return lockout expiry if the phone is currently locked."""
    row=get_db().execute('SELECT * FROM login_attempts WHERE phone=?', (phone,)).fetchone()
    if not row or not row['locked_until']: return None
    locked=datetime.fromisoformat(row['locked_until']); locked=locked if locked.tzinfo else locked.replace(tzinfo=timezone.utc)
    if locked > datetime.now(timezone.utc): return locked.strftime('%H:%M UTC')
    clear_failed_logins(phone); return None
def record_failed_login(phone: str) -> None:
    """Record a failed login and lock the account after five failures."""
    db=get_db(); row=db.execute('SELECT attempts FROM login_attempts WHERE phone=?', (phone,)).fetchone(); attempts=(row['attempts'] if row else 0)+1
    locked_until=(datetime.now(timezone.utc)+timedelta(minutes=15)).isoformat(timespec='seconds') if attempts>=5 else None
    db.execute('INSERT INTO login_attempts (phone, attempts, locked_until, last_failed) VALUES (?, ?, ?, ?) ON CONFLICT(phone) DO UPDATE SET attempts=excluded.attempts, locked_until=excluded.locked_until, last_failed=excluded.last_failed', (phone, attempts, locked_until, now_iso())); db.commit()
def clear_failed_logins(phone: str) -> None:
    """Clear failed login records for a phone."""
    db=get_db(); db.execute('DELETE FROM login_attempts WHERE phone=?', (phone,)); db.commit()
def initiate_password_reset(phone: str) -> str:
    """Create and send a password-reset code via SMS or SMS simulation."""
    normalized=normalize_phone(phone); row=user.get_by_phone(normalized)
    if not row: return 'If the phone is registered, a reset code has been sent.'
    code=f"{secrets.randbelow(900000)+100000}"; expires=datetime.now(timezone.utc)+timedelta(minutes=15); db=get_db()
    db.execute('INSERT INTO password_resets (user_id, code, expires_at, created_at) VALUES (?, ?, ?, ?)', (row['id'], code, expires.isoformat(timespec='seconds'), now_iso())); db.commit()
    send_sms(normalized, f'Your AgriMove AI password reset code is {code}. It expires in 15 minutes.'); return 'If the phone is registered, a reset code has been sent.'
def complete_password_reset(phone: str, code: str, new_password: str) -> None:
    """Validate a reset code and set a new password."""
    normalized=normalize_phone(phone); row=user.get_by_phone(normalized)
    if not row: raise ValueError('Invalid reset code.')
    db=get_db(); reset=db.execute('SELECT * FROM password_resets WHERE user_id=? AND code=? AND used=0 ORDER BY created_at DESC LIMIT 1', (row['id'], code)).fetchone()
    if not reset: raise ValueError('Invalid reset code.')
    expires=datetime.fromisoformat(reset['expires_at']); expires=expires if expires.tzinfo else expires.replace(tzinfo=timezone.utc)
    if expires < datetime.now(timezone.utc): raise ValueError('Reset code has expired.')
    db.execute('UPDATE users SET password_hash=? WHERE id=?', (user.hash_password(new_password), row['id'])); db.execute('UPDATE password_resets SET used=1 WHERE id=?', (reset['id'],)); db.commit()
