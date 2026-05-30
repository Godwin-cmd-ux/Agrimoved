"""Seed the AgriMove AI database."""
from app import create_app
from config.database import init_db
app = create_app({'SEED_DATA': False})
with app.app_context():
    init_db(seed=True)
    print('Database seeded successfully.')
