"""JSON API routes for AgriMove AI."""

from flask import Blueprint, jsonify, request, session

from config.database import get_db, utcnow
from middleware.auth import login_required, role_required
from models import request as request_model
from models import storage as storage_model
from models import user as user_model
from services import analytics_service, auth_service, payment_service, pricing_service
from utils.helpers import row_to_dict, rows_to_dicts
from utils.validators import require_fields

api_bp = Blueprint("api", __name__, url_prefix="/api")


def _profile():
    """Return the active user's role profile."""
    return auth_service.profile_for_user(session["user_id"], session["user_role"])


@api_bp.route("/requests", methods=["GET"])
@login_required
def list_requests():
    """List transport requests visible to the active user."""
    profile = _profile()
    role = session["user_role"]
    rows = request_model.list_requests(role, profile["id"] if profile else None)
    return jsonify(rows_to_dicts(rows))


@api_bp.route("/requests", methods=["POST"])
@role_required("farmer")
def create_request():
    """Create a farmer transport request."""
    data = request.get_json(silent=True) or {}
    require_fields(data, ["pickup_location", "destination", "goods_type", "quantity"])
    profile = _profile()
    request_id = request_model.create_request(
        profile["id"],
        data["pickup_location"],
        data["destination"],
        data["goods_type"],
        data["quantity"],
        eta_minutes=data.get("eta_minutes"),
        distance_km=data.get("distance_km"),
        price=data.get("price"),
    )
    return jsonify({"id": request_id, "status": "Pending"}), 201


@api_bp.route("/requests/<int:request_id>/accept", methods=["POST"])
@role_required("driver")
def accept_request(request_id):
    """Accept a pending transport job."""
    profile = _profile()
    request_model.accept_request(request_id, profile["id"])
    return jsonify({"message": "request accepted"})


@api_bp.route("/requests/<int:request_id>/status", methods=["PUT"])
@role_required("driver")
def update_request_status(request_id):
    """Update delivery status for an accepted request."""
    data = request.get_json(silent=True) or {}
    require_fields(data, ["status"])
    profile = _profile()
    request_model.update_status(request_id, profile["id"], data["status"])
    return jsonify({"message": "status updated", "status": data["status"]})


@api_bp.route("/prices", methods=["GET"])
def list_prices():
    """List public market prices."""
    rows = pricing_service.list_prices(
        crop_name=request.args.get("crop_name"),
        region=request.args.get("region"),
    )
    return jsonify(rows_to_dicts(rows))


@api_bp.route("/buyer-offers", methods=["GET", "POST"])
@login_required
def buyer_offers():
    """List or create buyer offers."""
    if request.method == "GET":
        rows = get_db().execute(
            "SELECT * FROM buyer_offers ORDER BY created_at DESC"
        ).fetchall()
        return jsonify(rows_to_dicts(rows))
    if session["user_role"] != "buyer":
        return jsonify({"error": "Only buyers can post offers"}), 403
    data = request.get_json(silent=True) or {}
    require_fields(data, ["crop_name", "quantity", "offered_price", "location"])
    profile = _profile()
    cursor = get_db().execute(
        """
        INSERT INTO buyer_offers
            (buyer_id, crop_name, quantity, offered_price, location, description, created_at)
        VALUES (?, ?, ?, ?, ?, ?, ?)
        """,
        (
            profile["id"],
            data["crop_name"],
            data["quantity"],
            data["offered_price"],
            data["location"],
            data.get("description"),
            utcnow(),
        ),
    )
    get_db().commit()
    return jsonify({"id": cursor.lastrowid, "status": "Active"}), 201


@api_bp.route("/payment/initiate", methods=["POST"])
@role_required("buyer")
def initiate_payment():
    """Initiate a simulated M-Pesa escrow payment."""
    data = request.get_json(silent=True) or {}
    require_fields(data, ["farmer_id", "amount_tzs"])
    buyer_profile = _profile()
    payload = payment_service.initiate_escrow(
        buyer_profile["id"],
        int(data["farmer_id"]),
        float(data["amount_tzs"]),
        request_id=data.get("request_id"),
    )
    return jsonify(payload), 201


@api_bp.route("/payment/confirm", methods=["POST"])
@role_required("farmer")
def confirm_payment():
    """Release simulated escrow payment."""
    data = request.get_json(silent=True) or {}
    require_fields(data, ["transaction_id"])
    farmer_profile = _profile()
    return jsonify(payment_service.release_escrow(data["transaction_id"], farmer_profile["id"]))


@api_bp.route("/storage", methods=["GET", "POST"])
@login_required
def storage_collection():
    """List storage facilities or create one as a storage manager."""
    if request.method == "GET":
        return jsonify(rows_to_dicts(storage_model.list_facilities()))
    if session["user_role"] != "storage_manager":
        return jsonify({"error": "Only storage managers can create facilities"}), 403
    profile = _profile()
    facility_id = storage_model.create_facility(profile["id"], request.get_json(silent=True) or {})
    return jsonify({"id": facility_id}), 201


@api_bp.route("/storage/<int:facility_id>/book", methods=["POST"])
@role_required("farmer")
def book_storage(facility_id):
    """Book a storage facility as a farmer."""
    data = request.get_json(silent=True) or {}
    require_fields(data, ["quantity_tons", "months"])
    profile = _profile()
    booking_id = storage_model.book_facility(
        facility_id,
        profile["id"],
        float(data["quantity_tons"]),
        int(data["months"]),
    )
    return jsonify({"id": booking_id, "status": "pending"}), 201


@api_bp.route("/admin/users", methods=["GET", "POST"])
@role_required("admin")
def admin_users():
    """List users or create users as admin."""
    if request.method == "GET":
        return jsonify(rows_to_dicts(user_model.all_users()))
    user_id = auth_service.register_user(request.get_json(silent=True) or {})
    return jsonify({"id": user_id}), 201


@api_bp.route("/admin/users/<int:user_id>", methods=["GET", "PUT", "DELETE"])
@role_required("admin")
def admin_user_detail(user_id):
    """Read, update active state, or deactivate a user."""
    row = user_model.get_user_by_id(user_id)
    if row is None:
        return jsonify({"error": "User not found"}), 404
    if request.method == "GET":
        return jsonify(row_to_dict(row))
    data = request.get_json(silent=True) or {}
    is_active = False if request.method == "DELETE" else bool(data.get("is_active", True))
    user_model.set_user_active(user_id, is_active)
    return jsonify({"id": user_id, "is_active": is_active})


@api_bp.route("/admin/prices", methods=["GET", "POST"])
@role_required("admin")
def admin_prices():
    """List or create/update market prices."""
    if request.method == "GET":
        return jsonify(rows_to_dicts(pricing_service.list_prices()))
    pricing_service.upsert_price(request.get_json(silent=True) or {})
    return jsonify({"message": "price saved"}), 201


@api_bp.route("/admin/prices/<int:price_id>", methods=["DELETE"])
@role_required("admin")
def delete_price(price_id):
    """Delete a market price."""
    get_db().execute("DELETE FROM market_prices WHERE id = ?", (price_id,))
    get_db().commit()
    return jsonify({"message": "price deleted"})


@api_bp.route("/analytics")
@role_required("admin")
def analytics():
    """Return system analytics."""
    return jsonify(analytics_service.dashboard_metrics())
