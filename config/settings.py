"""Runtime settings loaded from environment variables."""
from pathlib import Path
import os
from dotenv import load_dotenv
load_dotenv()
BASE_DIR = Path(__file__).resolve().parent.parent
class Config:
    """Default Flask configuration."""
    SECRET_KEY = os.environ.get('SECRET_KEY', 'dev-agrimove-change-me')
    DATABASE = os.environ.get('DATABASE_PATH', str(BASE_DIR / 'database.db'))
    SESSION_TIMEOUT_MINUTES = int(os.environ.get('SESSION_TIMEOUT_MINUTES', '30'))
    SESSION_COOKIE_HTTPONLY = True
    SESSION_COOKIE_SAMESITE = 'Lax'
    SESSION_COOKIE_SECURE = os.environ.get('SESSION_COOKIE_SECURE', '0') == '1'
    WTF_CSRF_ENABLED = os.environ.get('WTF_CSRF_ENABLED', '0') == '1'
    AT_USERNAME = os.environ.get('AT_USERNAME', 'sandbox')
    AT_API_KEY = os.environ.get('AT_API_KEY', '')
    AT_SENDER_ID = os.environ.get('AT_SENDER_ID', 'AGRIMOVE')
    SMS_SIMULATION = os.environ.get('SMS_SIMULATION', '1') == '1'
    SEED_DATA = os.environ.get('SEED_DATA', '1') == '1'
    JSON_SORT_KEYS = False
