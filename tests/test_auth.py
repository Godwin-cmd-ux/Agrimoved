from config.database import get_db
from tests.conftest import login

def test_register_and_login_farmer(client):
    response = client.post('/auth/register', json={'phone': '+255755123456', 'password': 'Strong@123', 'role': 'farmer', 'name': 'Test Farmer', 'region': 'Dodoma'})
    assert response.status_code == 201
    login_response = client.post('/auth/login', json={'phone': '+255755123456', 'password': 'Strong@123'})
    assert login_response.status_code == 200
    assert login_response.json['role'] == 'farmer'
    assert login_response.json['redirect'] == '/farmer/'

def test_login_lockout_after_five_failures(client):
    for _ in range(5): client.post('/auth/login', json={'phone': '+255700000000', 'password': 'wrong'})
    response = client.post('/auth/login', json={'phone': '+255700000000', 'password': 'Admin@123'})
    assert response.status_code == 401
    assert 'Too many failed attempts' in response.json['error']

def test_password_reset_sms_is_simulated(client, app):
    response = client.post('/auth/reset-password', json={'phone': '+255700000000'})
    assert response.status_code == 200
    with app.app_context():
        row = get_db().execute('SELECT * FROM pending_sms ORDER BY id DESC LIMIT 1').fetchone()
        assert row['status'] == 'simulated'
