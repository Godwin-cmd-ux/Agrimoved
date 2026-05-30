from tests.conftest import login

def test_role_based_access_denies_farmer_admin(client):
    client.post('/auth/login', json={'phone': '+255711111111', 'password': 'Farmer@123'})
    response = client.get('/api/admin/users')
    assert response.status_code == 403

def test_farmer_can_create_and_driver_can_accept_request(client):
    client.post('/auth/login', json={'phone': '+255711111111', 'password': 'Farmer@123'})
    response = client.post('/api/requests', json={'pickup_location': 'Farm A', 'destination': 'Market B', 'goods_type': 'Maize', 'quantity': '30 bags', 'distance_km': 40})
    assert response.status_code == 201
    request_id = response.json['request_id']
    client.post('/auth/logout')
    client.post('/auth/login', json={'phone': '+255722222222', 'password': 'Driver@123'})
    accept = client.post(f'/api/requests/{request_id}/accept')
    assert accept.status_code == 200
    status = client.put(f'/api/requests/{request_id}/status', json={'status': 'In Transit'})
    assert status.status_code == 200

def test_public_prices_and_storage_endpoints(client):
    prices = client.get('/api/prices')
    storage = client.get('/api/storage')
    assert prices.status_code == 200
    assert len(prices.json['prices']) >= 31
    assert storage.status_code == 200
    assert storage.json['storage']

def test_admin_analytics(client):
    login(client)
    response = client.get('/api/analytics')
    assert response.status_code == 200
    assert 'counts' in response.json
