# AgriMove AI

AgriMove AI is a Flask-based agricultural logistics platform for Tanzania and
East Africa. It connects farmers, drivers, buyers, storage managers, and admins
with role-based dashboards, transport workflows, market prices, storage booking,
SMS simulation, and M-Pesa escrow simulation.

## Features

- Phone-number registration and login for farmer, driver, buyer,
  storage-manager, and admin roles.
- Database-backed sessions with 30-minute inactivity timeout.
- bcrypt password hashing and login lockout after repeated failures.
- Role-based dashboards and JSON APIs.
- Transport request creation, driver acceptance, and delivery status updates.
- Buyer crop demand offers and simulated escrow payments.
- Storage facility management, booking, and warehouse receipt numbers.
- Admin user management, market price CRUD, logs, and analytics charts.
- Market prices seeded across all 31 Tanzanian regions.
- Dark mode, responsive CSS, offline market-price cache, and USSD simulator.

## Quick start

```bash
python3 -m venv .venv
. .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
python scripts/reset_db.py
flask --app app run --debug
```

The app also initializes schema and demo data on first startup.

## Demo accounts

| Role | Phone | Password |
| --- | --- | --- |
| Admin | `+255700000000` | `Admin@123` |
| Farmer | `+255711111111` | `Farmer123` |
| Driver | `+255722222222` | `Driver123` |
| Buyer | `+255733333333` | `Buyer123` |
| Storage Manager | `+255744444444` | `Store123` |

## Documentation

- [API documentation](docs/API.md)
- [Deployment notes](docs/DEPLOYMENT.md)
