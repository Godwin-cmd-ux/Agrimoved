"""Farmer dashboard routes."""

from flask import Blueprint, flash, redirect, render_template, request, session, url_for

from config.database import get_db
from middleware.auth import role_required
from models import farmer as farmer_model
from models import request as request_model
from models import storage as storage_model
from services import auth_service, pricing_service

farmer_bp = Blueprint("farmer", __name__, url_prefix="/farmer")


@farmer_bp.route("/")
@role_required("farmer")
def dashboard():
    """Render the farmer dashboard."""
    profile = auth_service.profile_for_user(session["user_id"], "farmer")
    requests = farmer_model.list_farmer_requests(profile["id"])
    offers = get_db().execute(
        "SELECT * FROM buyer_offers WHERE status = 'Active' ORDER BY created_at DESC LIMIT 10"
    ).fetchall()
    prices = pricing_service.list_prices(region=profile["region"]) if profile["region"] else pricing_service.list_prices()
    return render_template(
        "farmer/dashboard.html",
        profile=profile,
        requests=requests,
        offers=offers,
        prices=prices[:10],
        facilities=storage_model.list_facilities()[:10],
    )


@farmer_bp.route("/requests", methods=["POST"])
@role_required("farmer")
def create_transport_request():
    """Create a transport request from the farmer dashboard form."""
    profile = auth_service.profile_for_user(session["user_id"], "farmer")
    data = request.form.to_dict()
    request_model.create_request(
        profile["id"],
        data["pickup_location"],
        data["destination"],
        data["goods_type"],
        data["quantity"],
        distance_km=data.get("distance_km") or None,
        price=data.get("price") or None,
    )
    flash("Transport request submitted.", "success")
    return redirect(url_for("farmer.dashboard"))


@farmer_bp.route("/offers")
@role_required("farmer")
def offers():
    """Render buyer offers available to farmers."""
    offers_rows = get_db().execute(
        "SELECT * FROM buyer_offers ORDER BY created_at DESC"
    ).fetchall()
    return render_template("farmer/offers.html", offers=offers_rows)


@farmer_bp.route("/history")
@role_required("farmer")
def history():
    """Render farmer request history."""
    profile = auth_service.profile_for_user(session["user_id"], "farmer")
    return render_template(
        "farmer/history.html",
        requests=farmer_model.list_farmer_requests(profile["id"]),
    )


@farmer_bp.route("/profit-estimator")
@role_required("farmer")
def profit_estimator():
    """Render a simple crop profit estimator."""
    return render_template("farmer/profit_estimator.html")


@farmer_bp.route("/profile")
@role_required("farmer")
def profile():
    """Render farmer profile."""
    return render_template(
        "farmer/profile.html",
        profile=auth_service.profile_for_user(session["user_id"], "farmer"),
    )
