"""Reset the local SQLite database."""

from pathlib import Path

from app import create_app
from config.database import init_db
from services.seeding_service import seed_demo_data


def main():
    """Delete database.db and recreate schema with demo data."""
    db_path = Path("database.db")
    if db_path.exists():
        db_path.unlink()
    app = create_app()
    with app.app_context():
        init_db()
        seed_demo_data()
    print("Database reset complete.")


if __name__ == "__main__":
    main()
