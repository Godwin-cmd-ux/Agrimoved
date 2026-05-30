"""SQLite database helpers, schema creation, and seed data."""
from __future__ import annotations
import sqlite3
from datetime import datetime, timezone
from pathlib import Path
import bcrypt
from flask import current_app, g
from config.constants import CROPS, REGIONS

def now_iso() -> str:
    """Return a UTC timestamp string."""
    return datetime.now(timezone.utc).isoformat(timespec='seconds')

def get_db() -> sqlite3.Connection:
    """Return the request-local SQLite connection."""
    if 'db' not in g:
        db_path = Path(current_app.config['DATABASE'])
        db_path.parent.mkdir(parents=True, exist_ok=True)
        g.db = sqlite3.connect(db_path)
        g.db.row_factory = sqlite3.Row
        g.db.execute('PRAGMA foreign_keys = ON')
    return g.db

def close_db(error: Exception | None = None) -> None:
    """Close the request-local database connection."""
    db = g.pop('db', None)
    if db is not None: db.close()

def init_app(app) -> None:
    """Attach database teardown hooks to an app."""
    app.teardown_appcontext(close_db)

def init_db(seed: bool = True) -> None:
    """Create all database tables and optionally seed demo data."""
    db = get_db()
    for statement in SCHEMA: db.execute(statement)
    db.commit()
    if seed: seed_demo_data()

def hash_seed_password(password: str) -> str:
    """Hash a seed password with bcrypt."""
    return bcrypt.hashpw(password.encode(), bcrypt.gensalt(rounds=12)).decode()

def log_system_event(user_id: int | None, action: str, details: str) -> None:
    """Record an auditable system event."""
    get_db().execute('INSERT INTO system_logs (user_id, action, details, created_at) VALUES (?, ?, ?, ?)', (user_id, action, details, now_iso()))

def seed_demo_data() -> None:
    """Seed safe demo data without overwriting existing records."""
    db = get_db()
    if db.execute('SELECT COUNT(*) AS count FROM users').fetchone()['count']: return
    ts = now_iso()
    users = [('+255700000000','Admin@123','admin'),('+255711111111','Farmer@123','farmer'),('+255722222222','Driver@123','driver'),('+255733333333','Buyer@123','buyer'),('+255744444444','Storage@123','storage_manager')]
    ids = {}
    for phone, password, role in users:
        cur = db.execute('INSERT INTO users (phone, password_hash, role, created_at) VALUES (?, ?, ?, ?)', (phone, hash_seed_password(password), role, ts)); ids[role] = cur.lastrowid
    db.execute('INSERT INTO farmers (user_id, name, member_since, points, village, district, region) VALUES (?, ?, ?, ?, ?, ?, ?)', (ids['farmer'], 'Asha Mkulima', ts, 180, 'Kibaigwa', 'Kongwa', 'Dodoma'))
    farmer_id = db.execute('SELECT id FROM farmers WHERE user_id=?', (ids['farmer'],)).fetchone()['id']
    db.execute('INSERT INTO drivers (user_id, name, vehicle_type, vehicle_registration, license_number, points) VALUES (?, ?, ?, ?, ?, ?)', (ids['driver'], 'Juma Dereva', 'truck', 'T123 AGR', 'DL-90871', 240))
    driver_id = db.execute('SELECT id FROM drivers WHERE user_id=?', (ids['driver'],)).fetchone()['id']
    db.execute('INSERT INTO buyers (user_id, company_name, verification_status, verified_by, verified_at) VALUES (?, ?, ?, ?, ?)', (ids['buyer'], 'Dar Fresh Produce Ltd', 'verified', ids['admin'], ts))
    buyer_id = db.execute('SELECT id FROM buyers WHERE user_id=?', (ids['buyer'],)).fetchone()['id']
    db.execute('INSERT INTO storage_managers (user_id, facility_name, region, district, verified) VALUES (?, ?, ?, ?, ?)', (ids['storage_manager'], 'Dodoma Grain Hub', 'Dodoma', 'Kongwa', 1))
    manager_id = db.execute('SELECT id FROM storage_managers WHERE user_id=?', (ids['storage_manager'],)).fetchone()['id']
    db.execute('INSERT INTO storage_facilities (manager_id, name, facility_type, region, district, village, gps_lat, gps_lng, capacity_tons, available_tons, contact_phone, cost_per_bag_per_month_tzs, accepts_wrs) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)', (manager_id, 'Dodoma Grain Hub', 'Silo', 'Dodoma', 'Kongwa', 'Kibaigwa', -6.17, 36.41, 1200, 840, '+255744444444', 750, 1))
    db.execute('INSERT INTO requests (farmer_id, driver_id, pickup_location, destination, goods_type, quantity, status, eta_minutes, distance_km, price, created_at) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)', (farmer_id, driver_id, 'Kibaigwa Farm Gate', 'Dodoma Market', 'Maize', '45 bags', 'Accepted', 95, 72.4, 160000, ts))
    db.execute('INSERT INTO buyer_offers (buyer_id, crop_name, quantity, offered_price, location, description, status, created_at) VALUES (?, ?, ?, ?, ?, ?, ?, ?)', (buyer_id, 'Maize', 10.0, 820.0, 'Dar es Salaam', 'Clean dry maize, minimum 10 tons, payment via escrow.', 'Active', ts))
    for index, region in enumerate(REGIONS):
        crop = CROPS[index % len(CROPS)]; price = 700 + (index % 9) * 45
        db.execute('INSERT OR IGNORE INTO market_prices (crop_name, crop_name_swahili, region, market_name, price, price_per_kg_tzs, demand_level, trend, updated_at) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)', (crop['name'], crop['swahili'], region, f'{region} Central Market', price, price, ['Low','Medium','High'][index%3], ['Falling','Stable','Rising'][index%3], ts))
    log_system_event(ids['admin'], 'seed_data', 'Initial demo data seeded'); db.commit()
SCHEMA = [
"CREATE TABLE IF NOT EXISTS users (id INTEGER PRIMARY KEY AUTOINCREMENT, phone TEXT UNIQUE NOT NULL, password_hash TEXT NOT NULL, role TEXT NOT NULL CHECK(role IN ('farmer','driver','buyer','storage_manager','admin')), is_active BOOLEAN DEFAULT 1, created_at TEXT NOT NULL, last_login TEXT)",
"CREATE TABLE IF NOT EXISTS user_sessions (id INTEGER PRIMARY KEY AUTOINCREMENT, user_id INTEGER NOT NULL, session_token TEXT UNIQUE NOT NULL, ip_address TEXT, user_agent TEXT, expires_at TEXT NOT NULL, created_at TEXT NOT NULL, FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE)",
"CREATE TABLE IF NOT EXISTS login_attempts (phone TEXT PRIMARY KEY, attempts INTEGER NOT NULL DEFAULT 0, locked_until TEXT, last_failed TEXT)",
"CREATE TABLE IF NOT EXISTS password_resets (id INTEGER PRIMARY KEY AUTOINCREMENT, user_id INTEGER NOT NULL, code TEXT NOT NULL, expires_at TEXT NOT NULL, used BOOLEAN DEFAULT 0, created_at TEXT NOT NULL, FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE)",
"CREATE TABLE IF NOT EXISTS pending_sms (id INTEGER PRIMARY KEY AUTOINCREMENT, phone TEXT NOT NULL, message TEXT NOT NULL, status TEXT DEFAULT 'pending', provider_response TEXT, created_at TEXT NOT NULL, sent_at TEXT)",
"CREATE TABLE IF NOT EXISTS farmers (id INTEGER PRIMARY KEY AUTOINCREMENT, user_id INTEGER UNIQUE NOT NULL, name TEXT NOT NULL, rating REAL DEFAULT 5.0, total_requests INTEGER DEFAULT 0, total_delivered INTEGER DEFAULT 0, member_since TEXT NOT NULL, points INTEGER DEFAULT 0, village TEXT, district TEXT, region TEXT, FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE)",
"CREATE TABLE IF NOT EXISTS drivers (id INTEGER PRIMARY KEY AUTOINCREMENT, user_id INTEGER UNIQUE NOT NULL, name TEXT NOT NULL, availability TEXT DEFAULT 'available' CHECK(availability IN ('available','busy','offline')), rating REAL DEFAULT 5.0, total_deliveries INTEGER DEFAULT 0, completed_today INTEGER DEFAULT 0, earnings REAL DEFAULT 0.0, vehicle_type TEXT DEFAULT 'truck', vehicle_registration TEXT, license_number TEXT, points INTEGER DEFAULT 0, FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE)",
"CREATE TABLE IF NOT EXISTS buyers (id INTEGER PRIMARY KEY AUTOINCREMENT, user_id INTEGER UNIQUE NOT NULL, company_name TEXT, verification_status TEXT DEFAULT 'pending', verified_by INTEGER, verified_at TEXT, rating REAL DEFAULT 5.0, total_purchases INTEGER DEFAULT 0, FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE, FOREIGN KEY (verified_by) REFERENCES users(id))",
"CREATE TABLE IF NOT EXISTS storage_managers (id INTEGER PRIMARY KEY AUTOINCREMENT, user_id INTEGER UNIQUE NOT NULL, facility_name TEXT, region TEXT, district TEXT, verified BOOLEAN DEFAULT 0, FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE)",
"CREATE TABLE IF NOT EXISTS requests (id INTEGER PRIMARY KEY AUTOINCREMENT, farmer_id INTEGER NOT NULL, driver_id INTEGER, pickup_location TEXT NOT NULL, destination TEXT NOT NULL, goods_type TEXT NOT NULL, quantity TEXT NOT NULL, status TEXT NOT NULL, eta_minutes INTEGER, actual_time INTEGER, distance_km REAL, price REAL, rating INTEGER, review TEXT, created_at TEXT NOT NULL, completed_at TEXT, FOREIGN KEY (farmer_id) REFERENCES farmers(id) ON DELETE CASCADE, FOREIGN KEY (driver_id) REFERENCES drivers(id) ON DELETE SET NULL)",
"CREATE TABLE IF NOT EXISTS buyer_offers (id INTEGER PRIMARY KEY AUTOINCREMENT, buyer_id INTEGER NOT NULL, crop_name TEXT NOT NULL, quantity REAL NOT NULL, offered_price REAL NOT NULL, location TEXT NOT NULL, description TEXT, status TEXT DEFAULT 'Active', farmer_id INTEGER, accepted_at TEXT, created_at TEXT NOT NULL, FOREIGN KEY (buyer_id) REFERENCES buyers(id) ON DELETE CASCADE, FOREIGN KEY (farmer_id) REFERENCES farmers(id) ON DELETE SET NULL)",
"CREATE TABLE IF NOT EXISTS transactions (id INTEGER PRIMARY KEY AUTOINCREMENT, buyer_id INTEGER NOT NULL, farmer_id INTEGER NOT NULL, request_id INTEGER, amount_tzs REAL NOT NULL, mpesa_reference TEXT NOT NULL UNIQUE, status TEXT DEFAULT 'pending', created_at TEXT NOT NULL, released_at TEXT, FOREIGN KEY (buyer_id) REFERENCES buyers(id) ON DELETE CASCADE, FOREIGN KEY (farmer_id) REFERENCES farmers(id) ON DELETE CASCADE, FOREIGN KEY (request_id) REFERENCES requests(id) ON DELETE SET NULL)",
"CREATE TABLE IF NOT EXISTS storage_facilities (id INTEGER PRIMARY KEY AUTOINCREMENT, manager_id INTEGER, name TEXT NOT NULL, facility_type TEXT NOT NULL, region TEXT NOT NULL, district TEXT NOT NULL, village TEXT NOT NULL, gps_lat REAL NOT NULL, gps_lng REAL NOT NULL, capacity_tons REAL NOT NULL, available_tons REAL NOT NULL, contact_phone TEXT NOT NULL, cost_per_bag_per_month_tzs REAL NOT NULL, accepts_wrs INTEGER DEFAULT 0, FOREIGN KEY (manager_id) REFERENCES storage_managers(id) ON DELETE SET NULL)",
"CREATE TABLE IF NOT EXISTS storage_bookings (id INTEGER PRIMARY KEY AUTOINCREMENT, facility_id INTEGER NOT NULL, farmer_id INTEGER NOT NULL, quantity_tons REAL NOT NULL, months INTEGER NOT NULL, status TEXT DEFAULT 'pending', warehouse_receipt TEXT, created_at TEXT NOT NULL, decided_at TEXT, FOREIGN KEY (facility_id) REFERENCES storage_facilities(id) ON DELETE CASCADE, FOREIGN KEY (farmer_id) REFERENCES farmers(id) ON DELETE CASCADE)",
"CREATE TABLE IF NOT EXISTS notifications (id INTEGER PRIMARY KEY AUTOINCREMENT, user_id INTEGER NOT NULL, request_id INTEGER, message TEXT NOT NULL, type TEXT DEFAULT 'info', is_read BOOLEAN DEFAULT 0, created_at TEXT NOT NULL, FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE, FOREIGN KEY (request_id) REFERENCES requests(id) ON DELETE SET NULL)",
"CREATE TABLE IF NOT EXISTS market_prices (id INTEGER PRIMARY KEY AUTOINCREMENT, crop_name TEXT NOT NULL, crop_name_swahili TEXT, region TEXT NOT NULL, market_name TEXT, price REAL NOT NULL, price_per_kg_tzs REAL DEFAULT 0.0, demand_level TEXT DEFAULT 'Medium', trend TEXT DEFAULT 'Stable', updated_at TEXT NOT NULL, UNIQUE(crop_name, region, market_name))",
"CREATE TABLE IF NOT EXISTS system_logs (id INTEGER PRIMARY KEY AUTOINCREMENT, user_id INTEGER, action TEXT NOT NULL, details TEXT, created_at TEXT NOT NULL, FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE SET NULL)",
'CREATE INDEX IF NOT EXISTS idx_users_phone ON users(phone)', 'CREATE INDEX IF NOT EXISTS idx_sessions_token ON user_sessions(session_token)', 'CREATE INDEX IF NOT EXISTS idx_requests_status ON requests(status)', 'CREATE INDEX IF NOT EXISTS idx_requests_farmer ON requests(farmer_id)', 'CREATE INDEX IF NOT EXISTS idx_requests_driver ON requests(driver_id)', 'CREATE INDEX IF NOT EXISTS idx_prices_region_crop ON market_prices(region, crop_name)', 'CREATE INDEX IF NOT EXISTS idx_storage_region ON storage_facilities(region, district)']
