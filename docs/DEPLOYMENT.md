# Deployment

1. Create a Python 3.11+ virtual environment.
2. Install dependencies with `pip install -r requirements.txt`.
3. Copy `.env.example` to `.env` and set `SECRET_KEY`.
4. Run `python scripts/reset_db.py` to create and seed SQLite.
5. Start the app with `flask --app app run --host 0.0.0.0`.

For production, set `SESSION_COOKIE_SECURE=true`, use a strong secret key,
configure Africa's Talking credentials, and place the app behind HTTPS.
