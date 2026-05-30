"""Reset the AgriMove AI SQLite database."""
from pathlib import Path
from app import create_app
from config.database import init_db
app = create_app({'SKIP_DB_INIT': True})
path = Path(app.config['DATABASE'])
if path.exists(): path.unlink()
with app.app_context(): init_db(seed=True)
print(f'Reset database at {path}')
