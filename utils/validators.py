"""Validation helpers for forms and APIs."""
import re
PHONE_RE = re.compile(r'^(?:\+255|0)?[67]\d{8}$')
def normalize_phone(phone: str) -> str:
    """Normalize Tanzanian phone numbers to +255 format."""
    phone = (phone or '').strip().replace(' ', '').replace('-', '')
    if phone.startswith('0') and len(phone) == 10:
        return '+255' + phone[1:]
    if phone.startswith('255') and len(phone) == 12:
        return '+' + phone
    return phone
def is_valid_phone(phone: str) -> bool:
    """Validate a Tanzanian mobile phone number."""
    return bool(PHONE_RE.match(normalize_phone(phone)))
def validate_password_strength(password: str) -> tuple[bool, str]:
    """Validate password strength for account security."""
    if len(password or '') < 8: return False, 'Password must be at least 8 characters long.'
    if not re.search(r'[A-Z]', password): return False, 'Password must include an uppercase letter.'
    if not re.search(r'[a-z]', password): return False, 'Password must include a lowercase letter.'
    if not re.search(r'\d', password): return False, 'Password must include a number.'
    if not re.search(r'[^A-Za-z0-9]', password): return False, 'Password must include a symbol.'
    return True, 'Password is strong.'
