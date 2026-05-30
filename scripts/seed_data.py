"""Seed local AgriMove AI demo data."""

from app import create_app
from config.database import init_db
from services.seeding_service import seed_demo_data


def main():
    """Initialize the database and seed demo data."""
    app = create_app()
    with app.app_context():
        init_db()
        seed_demo_data()
    print("Demo data is ready.")


if __name__ == "__main__":
    main()
