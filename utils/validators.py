"""Validation helpers for forms and APIs."""

import re


PHONE_RE = re.compile(r"^\+255\d{9}$")


def normalize_phone(phone: str) -> str:
    """Normalize Tanzanian phone numbers to +255XXXXXXXXX."""
    cleaned = re.sub(r"\s+", "", phone or "")
    if cleaned.startswith("0") and len(cleaned) == 10:
        cleaned = "+255" + cleaned[1:]
    if cleaned.startswith("255"):
        cleaned = "+" + cleaned
    if not PHONE_RE.match(cleaned):
        raise ValueError("Phone number must be a valid Tanzanian number")
    return cleaned


def validate_password_strength(password: str) -> None:
    """Validate minimum password/PIN requirements."""
    if not password or len(password) < 6:
        raise ValueError("Password must be at least 6 characters")
    if len(password) >= 8:
        has_letter = any(char.isalpha() for char in password)
        has_digit = any(char.isdigit() for char in password)
        if not (has_letter and has_digit):
            raise ValueError("Password must include letters and numbers")


def require_fields(data, fields):
    """Raise ValueError when required fields are missing."""
    missing = [field for field in fields if data.get(field) in (None, "")]
    if missing:
        raise ValueError(f"Missing required fields: {', '.join(missing)}")
