"""Demo data seeding for local development and tests."""

from config.database import get_db, utcnow
from services import auth_service, pricing_service
from models import request as request_model
from models import storage as storage_model


def seed_demo_data():
    """Seed default admin, sample users, requests, facilities, and prices."""
    pricing_service.seed_market_prices()
    db = get_db()
    if db.execute("SELECT COUNT(*) AS count FROM users").fetchone()["count"]:
        return

    admin_id = auth_service.register_user(
        {
            "phone": "+255700000000",
            "password": "Admin@123",
            "role": "admin",
            "name": "System Administrator",
        }
    )
    farmer_user = auth_service.register_user(
        {
            "phone": "+255711111111",
            "password": "Farmer123",
            "role": "farmer",
            "name": "Asha Mwakalinga",
            "village": "Mbuyuni",
            "district": "Kilosa",
            "region": "Morogoro",
        }
    )
    driver_user = auth_service.register_user(
        {
            "phone": "+255722222222",
            "password": "Driver123",
            "role": "driver",
            "name": "Juma Logistics",
            "vehicle_type": "truck",
            "vehicle_registration": "T 123 AGR",
            "license_number": "DRV-2026-001",
        }
    )
    buyer_user = auth_service.register_user(
        {
            "phone": "+255733333333",
            "password": "Buyer123",
            "role": "buyer",
            "company_name": "Dar Fresh Foods",
        }
    )
    manager_user = auth_service.register_user(
        {
            "phone": "+255744444444",
            "password": "Store123",
            "role": "storage_manager",
            "facility_name": "Morogoro Grain Hub",
            "district": "Morogoro Urban",
            "region": "Morogoro",
        }
    )

    farmer = db.execute("SELECT * FROM farmers WHERE user_id = ?", (farmer_user,)).fetchone()
    buyer = db.execute("SELECT * FROM buyers WHERE user_id = ?", (buyer_user,)).fetchone()
    manager = db.execute(
        "SELECT * FROM storage_managers WHERE user_id = ?",
        (manager_user,),
    ).fetchone()
    db.execute(
        """
        INSERT INTO buyer_offers
            (buyer_id, crop_name, quantity, offered_price, location, description, created_at)
        VALUES (?, 'Maize', 5000, 1120, 'Dar es Salaam', 'Grade A dry maize', ?)
        """,
        (buyer["id"], utcnow()),
    )
    request_model.create_request(
        farmer["id"],
        "Mbuyuni, Morogoro",
        "Dar es Salaam Port",
        "Maize",
        "120 bags",
        distance_km=195,
        eta_minutes=260,
        price=420000,
    )
    storage_model.create_facility(
        manager["id"],
        {
            "name": "Morogoro Grain Hub",
            "facility_type": "warehouse",
            "region": "Morogoro",
            "district": "Morogoro Urban",
            "village": "Kihonda",
            "gps_lat": -6.8278,
            "gps_lng": 37.6591,
            "capacity_tons": 1000,
            "available_tons": 740,
            "contact_phone": "+255744444444",
            "cost_per_bag_per_month_tzs": 1500,
            "accepts_wrs": 1,
        },
    )
    db.execute(
        """
        INSERT INTO system_logs (user_id, action, detail, created_at)
        VALUES (?, 'seed_demo_data', 'Initial AgriMove demo data created', ?)
        """,
        (admin_id, utcnow()),
    )
    db.commit()
