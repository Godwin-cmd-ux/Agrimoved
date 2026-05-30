import pytest
from app import create_app
@pytest.fixture()
def app(tmp_path):
    db_path = tmp_path / 'test.db'
    app = create_app({'TESTING': True, 'DATABASE': str(db_path), 'SEED_DATA': True, 'WTF_CSRF_ENABLED': False})
    yield app
@pytest.fixture()
def client(app):
    return app.test_client()
def login(client, phone='+255700000000', password='Admin@123'):
    return client.post('/auth/login', json={'phone': phone, 'password': password})
