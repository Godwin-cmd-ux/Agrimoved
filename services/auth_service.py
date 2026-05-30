"""Authentication and session management services."""

from __future__ import annotations

import random
import secrets
from datetime import UTC, datetime, timedelta

from flask import current_app, request, session

from config.database import get_db, utcnow
from config.roles import ROLE_DASHBOARDS
from models import buyer, driver, farmer, storage_manager, user
from services.sms_service import send_sms
from utils.validators import normalize_phone


class AuthError(ValueError):
    """Raised when authentication fails."""


def _now():
    """Return a timezone-aware UTC datetime."""
    return datetime.now(UTC)


def _parse_time(value):
    """Parse stored timestamps defensively."""
    if not value:
        return None
    parsed = datetime.fromisoformat(value)
    return parsed.replace(tzinfo=UTC) if parsed.tzinfo is None else parsed


def _profile_name(data):
    """Return a role-appropriate display name from request data."""
    return (
        data.get("name")
        or data.get("company_name")
        or data.get("facility_name")
        or "AgriMove User"
    )


def register_user(data):
    """Create a user and matching role profile."""
    role = data.get("role")
    user_id = user.create_user(data.get("phone"), data.get("password"), role)
    name = _profile_name(data)
    if role == "farmer":
        farmer.create_farmer(
            user_id,
            name,
            data.get("village"),
            data.get("district"),
            data.get("region"),
        )
    elif role == "driver":
        driver.create_driver(
            user_id,
            name,
            data.get("vehicle_type", "truck"),
            data.get("vehicle_registration"),
            data.get("license_number"),
        )
    elif role == "buyer":
        buyer.create_buyer(user_id, data.get("company_name") or name)
    elif role == "storage_manager":
        storage_manager.create_storage_manager(
            user_id,
            data.get("facility_name") or name,
            data.get("region"),
            data.get("district"),
        )
    elif role == "admin":
        # Admins do not need a secondary profile.
        pass
    return user_id


def _locked_until(phone):
    """Return lockout timestamp for a phone if currently locked."""
    attempt = get_db().execute(
        "SELECT * FROM login_attempts WHERE phone = ?",
        (phone,),
    ).fetchone()
    if not attempt:
        return None
    locked_until = _parse_time(attempt["locked_until"])
    if locked_until and locked_until > _now():
        return locked_until
    return None


def _record_failed_login(phone):
    """Increment failed login attempts and apply lockout after 5 failures."""
    db = get_db()
    attempt = db.execute(
        "SELECT * FROM login_attempts WHERE phone = ?",
        (phone,),
    ).fetchone()
    failed_count = (attempt["failed_count"] if attempt else 0) + 1
    locked_until = None
    if failed_count >= 5:
        locked_until = (_now() + timedelta(minutes=15)).isoformat()
    db.execute(
        """
        INSERT INTO login_attempts
            (phone, failed_count, locked_until, last_failed_at)
        VALUES (?, ?, ?, ?)
        ON CONFLICT(phone) DO UPDATE SET
            failed_count = excluded.failed_count,
            locked_until = excluded.locked_until,
            last_failed_at = excluded.last_failed_at
        """,
        (phone, failed_count, locked_until, utcnow()),
    )
    db.commit()


def _clear_failed_logins(phone):
    """Clear failed login attempts after successful authentication."""
    db = get_db()
    db.execute("DELETE FROM login_attempts WHERE phone = ?", (phone,))
    db.commit()


def authenticate(phone, password):
    """Authenticate a user by phone and password."""
    normalized_phone = normalize_phone(phone)
    lockout = _locked_until(normalized_phone)
    if lockout:
        raise AuthError("Too many failed attempts. Try again after 15 minutes.")
    row = user.get_user_by_phone(normalized_phone)
    if row is None or not user.verify_password(password, row["password_hash"]):
        _record_failed_login(normalized_phone)
        raise AuthError("Invalid phone number or password")
    if not row["is_active"]:
        raise AuthError("This account is inactive")
    _clear_failed_logins(normalized_phone)
    user.update_last_login(row["id"])
    return row


def create_session(user_row):
    """Create a database-backed session and store it in Flask's session."""
    session.clear()
    session.permanent = True
    token = secrets.token_urlsafe(32)
    expires_at = _now() + current_app.permanent_session_lifetime
    db = get_db()
    db.execute(
        """
        INSERT INTO user_sessions
            (user_id, session_token, ip_address, user_agent, expires_at, created_at)
        VALUES (?, ?, ?, ?, ?, ?)
        """,
        (
            user_row["id"],
            token,
            request.remote_addr,
            request.headers.get("User-Agent", ""),
            expires_at.isoformat(),
            utcnow(),
        ),
    )
    db.commit()
    session["user_id"] = user_row["id"]
    session["user_role"] = user_row["role"]
    session["session_token"] = token
    session["last_seen"] = utcnow()
    return token


def destroy_session():
    """Remove current session from database and browser cookie."""
    token = session.get("session_token")
    if token:
        db = get_db()
        db.execute("DELETE FROM user_sessions WHERE session_token = ?", (token,))
        db.commit()
    session.clear()


def validate_current_session():
    """Validate session timeout and database session presence."""
    user_id = session.get("user_id")
    token = session.get("session_token")
    if not user_id or not token:
        return False
    last_seen = _parse_time(session.get("last_seen"))
    timeout = timedelta(minutes=current_app.config["SESSION_TIMEOUT_MINUTES"])
    if last_seen and _now() - last_seen > timeout:
        destroy_session()
        return False
    row = get_db().execute(
        """
        SELECT * FROM user_sessions
        WHERE user_id = ? AND session_token = ? AND expires_at > ?
        """,
        (user_id, token, _now().isoformat()),
    ).fetchone()
    if row is None:
        session.clear()
        return False
    session["last_seen"] = utcnow()
    return True


def dashboard_endpoint(role):
    """Return the endpoint name for a role dashboard."""
    return ROLE_DASHBOARDS.get(role, "index")


def request_password_reset(phone):
    """Create a reset code and deliver it by SMS or pending queue."""
    normalized_phone = normalize_phone(phone)
    user_row = user.get_user_by_phone(normalized_phone)
    if user_row is None:
        return None
    code = f"{random.randint(100000, 999999)}"
    expires_at = (_now() + timedelta(minutes=15)).isoformat()
    db = get_db()
    db.execute(
        """
        INSERT INTO password_resets (user_id, code, expires_at, created_at)
        VALUES (?, ?, ?, ?)
        """,
        (user_row["id"], code, expires_at, utcnow()),
    )
    db.commit()
    send_sms(normalized_phone, f"Your AgriMove AI password reset code is {code}.")
    return code


def profile_for_user(user_id, role):
    """Return the role profile row for a user."""
    lookups = {
        "farmer": farmer.get_farmer_by_user,
        "driver": driver.get_driver_by_user,
        "buyer": buyer.get_buyer_by_user,
        "storage_manager": storage_manager.get_manager_by_user,
    }
    lookup = lookups.get(role)
    return lookup(user_id) if lookup else None
