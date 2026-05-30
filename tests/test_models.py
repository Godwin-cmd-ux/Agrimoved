"""Model and service tests."""

from services.gps_service import estimate_eta_minutes, haversine_km
from tests.conftest import login


def test_gps_distance_and_eta():
    """GPS service returns usable distance and ETA values."""
    distance = haversine_km(-6.8, 39.2, -6.17, 35.74)
    assert distance > 300
    assert estimate_eta_minutes(distance) > 0


def test_storage_booking_api(client):
    """Farmers can book seeded storage facilities."""
    login(client, "+255711111111", "Farmer123")
    facilities = client.get("/api/storage").json
    assert facilities
    response = client.post(
        f"/api/storage/{facilities[0]['id']}/book",
        json={"quantity_tons": 3, "months": 2},
    )
    assert response.status_code == 201
    assert response.json["status"] == "pending"


def test_payment_escrow_simulation(client):
    """Buyer can initiate and farmer can release simulated escrow."""
    login(client, "+255733333333", "Buyer123")
    response = client.post(
        "/api/payment/initiate",
        json={"farmer_id": 1, "amount_tzs": 50000},
    )
    assert response.status_code == 201
    transaction_id = response.json["transaction_id"]

    client.post("/auth/logout")
    login(client, "+255711111111", "Farmer123")
    response = client.post(
        "/api/payment/confirm",
        json={"transaction_id": transaction_id},
    )
    assert response.status_code == 200
    assert response.json["status"] == "released"
