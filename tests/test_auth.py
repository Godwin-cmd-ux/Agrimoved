"""Authentication flow tests."""

from config.database import get_db
from tests.conftest import login


def test_register_login_and_role_redirect(client):
    """A farmer can register and login to the farmer dashboard."""
    response = client.post(
        "/auth/register",
        json={
            "phone": "+255755000001",
            "password": "Farm1234",
            "role": "farmer",
            "name": "Test Farmer",
            "region": "Morogoro",
        },
    )
    assert response.status_code == 201

    response = client.post(
        "/auth/login",
        json={"phone": "+255755000001", "password": "Farm1234"},
    )
    assert response.status_code == 200
    assert response.json["redirect"] == "/farmer/"


def test_failed_login_is_rejected(client):
    """Invalid credentials do not create a session."""
    response = client.post(
        "/auth/login",
        json={"phone": "+255700000000", "password": "wrong"},
    )
    assert response.status_code == 401
    assert "Invalid" in response.json["error"]


def test_password_reset_uses_sms_simulation(client, app):
    """Password reset creates a pending SMS row when no API key is configured."""
    response = client.post("/auth/reset-password", json={"phone": "+255700000000"})
    assert response.status_code == 200
    assert response.json["message"]
    with app.app_context():
        row = get_db().execute(
            "SELECT * FROM pending_sms WHERE phone = '+255700000000'"
        ).fetchone()
    assert row is not None
    assert row["status"] == "simulated"


def test_admin_login_helper(client):
    """The seeded admin account can login."""
    response = login(client)
    assert response.status_code == 200
    assert response.json["redirect"] == "/admin/"
