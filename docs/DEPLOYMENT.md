# Deployment

1. Copy `.env.example` to `.env` and set a strong `SECRET_KEY`.
2. Install dependencies with `pip install -r requirements.txt`.
3. Reset or seed the SQLite database with `python3 scripts/reset_db.py`.
4. Start locally with `flask --app app run` or `python3 app.py`.
5. For production, run behind a WSGI server, set `SESSION_COOKIE_SECURE=1`, and provide Africa's Talking credentials if real SMS is required.

The app defaults to SMS simulation mode and stores simulated messages in `pending_sms`.
