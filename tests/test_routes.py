"""Route and API integration tests."""

from tests.conftest import login


def test_public_pages_render(client):
    """Core public pages render successfully."""
    for path in [
        "/",
        "/market/prices",
        "/transport/shamba-connect",
        "/storage/hifadhi-yangu",
        "/ussd/simulator",
    ]:
        response = client.get(path)
        assert response.status_code == 200


def test_role_access_denies_farmer_admin_api(client):
    """A farmer cannot access admin analytics."""
    login(client, "+255711111111", "Farmer123")
    response = client.get("/api/analytics")
    assert response.status_code == 403


def test_transport_request_api_flow(client):
    """Farmer-created requests can be accepted and delivered by a driver."""
    login(client, "+255711111111", "Farmer123")
    response = client.post(
        "/api/requests",
        json={
            "pickup_location": "Morogoro",
            "destination": "Dar es Salaam",
            "goods_type": "Maize",
            "quantity": "30 bags",
            "price": 120000,
        },
    )
    assert response.status_code == 201
    request_id = response.json["id"]

    client.post("/auth/logout")
    login(client, "+255722222222", "Driver123")
    response = client.post(f"/api/requests/{request_id}/accept")
    assert response.status_code == 200

    response = client.put(
        f"/api/requests/{request_id}/status",
        json={"status": "In Transit"},
    )
    assert response.status_code == 200
    response = client.put(
        f"/api/requests/{request_id}/status",
        json={"status": "Delivered"},
    )
    assert response.status_code == 200


def test_admin_prices_api(client):
    """Admin can create and list market prices."""
    login(client)
    response = client.post(
        "/api/admin/prices",
        json={
            "crop_name": "Maize",
            "region": "Test Region",
            "market_name": "Test Market",
            "price": 1234,
            "price_per_kg_tzs": 1234,
        },
    )
    assert response.status_code == 201
    response = client.get("/api/prices?region=Test%20Region")
    assert response.status_code == 200
    assert response.json[0]["market_name"] == "Test Market"
