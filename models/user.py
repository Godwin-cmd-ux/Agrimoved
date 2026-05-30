"""User persistence and profile helpers."""

from __future__ import annotations

from typing import Optional

import bcrypt
from flask import current_app
from flask_login import UserMixin

from config.database import get_db, utcnow
from config.roles import ROLES
from utils.validators import normalize_phone, validate_password_strength


class User(UserMixin):
    """Flask-Login compatible user object backed by SQLite."""

    def __init__(self, row):
        self.id = str(row["id"])
        self.phone = row["phone"]
        self.role = row["role"]
        self.is_active_flag = bool(row["is_active"])
        self.created_at = row["created_at"]
        self.last_login = row["last_login"]

    @property
    def is_active(self) -> bool:
        """Return whether the account can authenticate."""
        return self.is_active_flag


def hash_password(password: str) -> str:
    """Hash a password with bcrypt."""
    rounds = current_app.config.get("BCRYPT_ROUNDS", 12)
    salt = bcrypt.gensalt(rounds=rounds)
    return bcrypt.hashpw(password.encode("utf-8"), salt).decode("utf-8")


def verify_password(password: str, password_hash: str) -> bool:
    """Verify a plaintext password against a bcrypt hash."""
    return bcrypt.checkpw(password.encode("utf-8"), password_hash.encode("utf-8"))


def get_user_by_id(user_id: int) -> Optional[dict]:
    """Return a user row by id."""
    return get_db().execute("SELECT * FROM users WHERE id = ?", (user_id,)).fetchone()


def get_user_by_phone(phone: str) -> Optional[dict]:
    """Return a user row by normalized phone number."""
    return get_db().execute(
        "SELECT * FROM users WHERE phone = ?",
        (normalize_phone(phone),),
    ).fetchone()


def create_user(phone: str, password: str, role: str) -> int:
    """Create a user account and return its id."""
    if role not in ROLES:
        raise ValueError("Invalid role selected")
    normalized_phone = normalize_phone(phone)
    validate_password_strength(password)
    db = get_db()
    cursor = db.execute(
        """
        INSERT INTO users (phone, password_hash, role, created_at)
        VALUES (?, ?, ?, ?)
        """,
        (normalized_phone, hash_password(password), role, utcnow()),
    )
    db.commit()
    return cursor.lastrowid


def update_last_login(user_id: int) -> None:
    """Record a successful login timestamp."""
    db = get_db()
    db.execute("UPDATE users SET last_login = ? WHERE id = ?", (utcnow(), user_id))
    db.commit()


def set_user_active(user_id: int, is_active: bool) -> None:
    """Enable or disable a user account."""
    db = get_db()
    db.execute(
        "UPDATE users SET is_active = ? WHERE id = ?",
        (1 if is_active else 0, user_id),
    )
    db.commit()


def all_users() -> list[dict]:
    """Return all users with basic profile display names."""
    return get_db().execute(
        """
        SELECT users.*,
               COALESCE(farmers.name, drivers.name, buyers.company_name,
                        storage_managers.facility_name, 'Administrator') AS display_name
        FROM users
        LEFT JOIN farmers ON farmers.user_id = users.id
        LEFT JOIN drivers ON drivers.user_id = users.id
        LEFT JOIN buyers ON buyers.user_id = users.id
        LEFT JOIN storage_managers ON storage_managers.user_id = users.id
        ORDER BY users.created_at DESC
        """
    ).fetchall()
