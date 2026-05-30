"""SQLite connection and schema management."""

from __future__ import annotations

import sqlite3
from datetime import UTC, datetime

from flask import current_app, g


def utcnow() -> str:
    """Return a UTC timestamp formatted for SQLite storage."""
    return datetime.now(UTC).replace(microsecond=0).isoformat()


def get_db() -> sqlite3.Connection:
    """Return the request-scoped SQLite connection."""
    if "db" not in g:
        g.db = sqlite3.connect(current_app.config["DATABASE"])
        g.db.row_factory = sqlite3.Row
        g.db.execute("PRAGMA foreign_keys = ON")
    return g.db


def close_db(error=None) -> None:
    """Close the request-scoped database connection."""
    db = g.pop("db", None)
    if db is not None:
        db.close()


SCHEMA = """
CREATE TABLE IF NOT EXISTS users (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    phone TEXT UNIQUE NOT NULL,
    password_hash TEXT NOT NULL,
    role TEXT NOT NULL,
    is_active BOOLEAN DEFAULT 1,
    created_at TEXT NOT NULL,
    last_login TEXT
);

CREATE TABLE IF NOT EXISTS user_sessions (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER NOT NULL,
    session_token TEXT UNIQUE NOT NULL,
    ip_address TEXT,
    user_agent TEXT,
    expires_at TEXT NOT NULL,
    created_at TEXT NOT NULL,
    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
);

CREATE TABLE IF NOT EXISTS login_attempts (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    phone TEXT NOT NULL,
    failed_count INTEGER DEFAULT 0,
    locked_until TEXT,
    last_failed_at TEXT,
    UNIQUE(phone)
);

CREATE TABLE IF NOT EXISTS password_resets (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER NOT NULL,
    code TEXT NOT NULL,
    expires_at TEXT NOT NULL,
    used BOOLEAN DEFAULT 0,
    created_at TEXT NOT NULL,
    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
);

CREATE TABLE IF NOT EXISTS pending_sms (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    phone TEXT NOT NULL,
    message TEXT NOT NULL,
    status TEXT DEFAULT 'pending',
    provider_response TEXT,
    created_at TEXT NOT NULL,
    sent_at TEXT
);

CREATE TABLE IF NOT EXISTS farmers (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER UNIQUE NOT NULL,
    name TEXT NOT NULL,
    rating REAL DEFAULT 5.0,
    total_requests INTEGER DEFAULT 0,
    total_delivered INTEGER DEFAULT 0,
    member_since TEXT NOT NULL,
    points INTEGER DEFAULT 0,
    village TEXT,
    district TEXT,
    region TEXT,
    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
);

CREATE TABLE IF NOT EXISTS drivers (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER UNIQUE NOT NULL,
    name TEXT NOT NULL,
    availability TEXT DEFAULT 'available',
    rating REAL DEFAULT 5.0,
    total_deliveries INTEGER DEFAULT 0,
    completed_today INTEGER DEFAULT 0,
    earnings REAL DEFAULT 0.0,
    vehicle_type TEXT DEFAULT 'truck',
    vehicle_registration TEXT,
    license_number TEXT,
    points INTEGER DEFAULT 0,
    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
);

CREATE TABLE IF NOT EXISTS buyers (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER UNIQUE NOT NULL,
    company_name TEXT,
    verification_status TEXT DEFAULT 'pending',
    verified_by INTEGER,
    verified_at TEXT,
    rating REAL DEFAULT 5.0,
    total_purchases INTEGER DEFAULT 0,
    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE,
    FOREIGN KEY (verified_by) REFERENCES users(id)
);

CREATE TABLE IF NOT EXISTS storage_managers (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER UNIQUE NOT NULL,
    facility_name TEXT,
    region TEXT,
    district TEXT,
    verified BOOLEAN DEFAULT 0,
    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
);

CREATE TABLE IF NOT EXISTS requests (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    farmer_id INTEGER NOT NULL,
    driver_id INTEGER,
    pickup_location TEXT NOT NULL,
    destination TEXT NOT NULL,
    goods_type TEXT NOT NULL,
    quantity TEXT NOT NULL,
    status TEXT NOT NULL,
    eta_minutes INTEGER,
    actual_time INTEGER,
    distance_km REAL,
    price REAL,
    rating INTEGER,
    review TEXT,
    created_at TEXT NOT NULL,
    completed_at TEXT,
    FOREIGN KEY (farmer_id) REFERENCES farmers(id),
    FOREIGN KEY (driver_id) REFERENCES drivers(id)
);

CREATE TABLE IF NOT EXISTS buyer_offers (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    buyer_id INTEGER NOT NULL,
    crop_name TEXT NOT NULL,
    quantity REAL NOT NULL,
    offered_price REAL NOT NULL,
    location TEXT NOT NULL,
    description TEXT,
    status TEXT DEFAULT 'Active',
    farmer_id INTEGER,
    accepted_at TEXT,
    created_at TEXT NOT NULL,
    FOREIGN KEY (buyer_id) REFERENCES buyers(id),
    FOREIGN KEY (farmer_id) REFERENCES farmers(id)
);

CREATE TABLE IF NOT EXISTS transactions (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    buyer_id INTEGER NOT NULL,
    farmer_id INTEGER NOT NULL,
    request_id INTEGER,
    amount_tzs REAL NOT NULL,
    mpesa_reference TEXT NOT NULL,
    status TEXT DEFAULT 'pending',
    created_at TEXT NOT NULL,
    released_at TEXT,
    FOREIGN KEY (buyer_id) REFERENCES buyers(id),
    FOREIGN KEY (farmer_id) REFERENCES farmers(id),
    FOREIGN KEY (request_id) REFERENCES requests(id)
);

CREATE TABLE IF NOT EXISTS storage_facilities (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    manager_id INTEGER,
    name TEXT NOT NULL,
    facility_type TEXT NOT NULL,
    region TEXT NOT NULL,
    district TEXT NOT NULL,
    village TEXT NOT NULL,
    gps_lat REAL NOT NULL,
    gps_lng REAL NOT NULL,
    capacity_tons REAL NOT NULL,
    available_tons REAL NOT NULL,
    contact_phone TEXT NOT NULL,
    cost_per_bag_per_month_tzs REAL NOT NULL,
    accepts_wrs INTEGER DEFAULT 0,
    FOREIGN KEY (manager_id) REFERENCES storage_managers(id)
);

CREATE TABLE IF NOT EXISTS storage_bookings (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    facility_id INTEGER NOT NULL,
    farmer_id INTEGER NOT NULL,
    quantity_tons REAL NOT NULL,
    months INTEGER NOT NULL,
    status TEXT DEFAULT 'pending',
    wrs_number TEXT,
    created_at TEXT NOT NULL,
    FOREIGN KEY (facility_id) REFERENCES storage_facilities(id),
    FOREIGN KEY (farmer_id) REFERENCES farmers(id)
);

CREATE TABLE IF NOT EXISTS notifications (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER NOT NULL,
    request_id INTEGER,
    message TEXT NOT NULL,
    type TEXT DEFAULT 'info',
    is_read BOOLEAN DEFAULT 0,
    created_at TEXT NOT NULL,
    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE,
    FOREIGN KEY (request_id) REFERENCES requests(id)
);

CREATE TABLE IF NOT EXISTS market_prices (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    crop_name TEXT NOT NULL,
    crop_name_swahili TEXT,
    region TEXT NOT NULL,
    market_name TEXT,
    price REAL NOT NULL,
    price_per_kg_tzs REAL DEFAULT 0.0,
    demand_level TEXT DEFAULT 'Medium',
    trend TEXT DEFAULT 'Stable',
    updated_at TEXT NOT NULL,
    UNIQUE(crop_name, region, market_name)
);

CREATE TABLE IF NOT EXISTS system_logs (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER,
    action TEXT NOT NULL,
    detail TEXT,
    ip_address TEXT,
    created_at TEXT NOT NULL,
    FOREIGN KEY (user_id) REFERENCES users(id)
);

CREATE INDEX IF NOT EXISTS idx_users_phone ON users(phone);
CREATE INDEX IF NOT EXISTS idx_users_role ON users(role);
CREATE INDEX IF NOT EXISTS idx_sessions_token ON user_sessions(session_token);
CREATE INDEX IF NOT EXISTS idx_requests_status ON requests(status);
CREATE INDEX IF NOT EXISTS idx_requests_farmer ON requests(farmer_id);
CREATE INDEX IF NOT EXISTS idx_requests_driver ON requests(driver_id);
CREATE INDEX IF NOT EXISTS idx_prices_crop_region ON market_prices(crop_name, region);
CREATE INDEX IF NOT EXISTS idx_notifications_user ON notifications(user_id, is_read);
"""


def init_db() -> None:
    """Create all database tables and indexes."""
    db = get_db()
    db.executescript(SCHEMA)
    db.commit()
