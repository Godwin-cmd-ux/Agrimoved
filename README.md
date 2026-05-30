# Agrimoved / AgriMove AI

AgriMove AI is a Flask-based agricultural logistics platform for Tanzania and East Africa. It connects farmers, drivers, buyers, storage managers, and administrators with role-based dashboards, secure sessions, transport workflows, market prices, escrow simulation, storage booking, analytics, and a USSD simulator.

## Quick start

```bash
python3 -m venv .venv
. .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
python3 scripts/reset_db.py
flask --app app run
```

Default seeded admin credentials:

- Phone: `+255700000000`
- Password: `Admin@123`

Seeded demo role users are also available:

- Farmer: `+255711111111` / `Farmer@123`
- Driver: `+255722222222` / `Driver@123`
- Buyer: `+255733333333` / `Buyer@123`
- Storage manager: `+255744444444` / `Storage@123`

## Features

- Phone-first registration and login for farmer, driver, buyer, storage manager, and admin roles.
- Bcrypt password hashing, login lockout after five failures, database-backed sessions, and 30-minute inactivity timeout.
- SMS password reset through Africa's Talking when configured, with simulation fallback stored in SQLite.
- Farmer transport requests, buyer offers, profit estimator, storage finder, history, invoices, and rewards.
- Driver job acceptance, delivery status flow, availability, earnings, GPS navigation links, ratings, and leaderboard.
- Buyer crop demand posting, accepted offers, transaction history, verified buyer status, and M-Pesa escrow simulation.
- Storage facility CRUD, capacity tracking, bookings, and warehouse receipt generation.
- Admin user management, market price CRUD, buyer/driver oversight data, analytics charts, and system logs.
- Responsive templates, dark mode persisted in localStorage, bilingual UI hook, offline market-price cache, toast notifications, and USSD simulator.

## Project structure

The codebase follows the requested modular structure with `config/`, `models/`, `blueprints/`, `services/`, `middleware/`, `utils/`, `templates/`, `static/`, `scripts/`, `tests/`, and `docs/`.

## Testing

```bash
pytest
```

## API documentation

See [docs/API.md](docs/API.md). Deployment notes are in [docs/DEPLOYMENT.md](docs/DEPLOYMENT.md).
