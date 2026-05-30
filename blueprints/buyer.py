"""Buyer dashboard routes."""

from flask import Blueprint, flash, redirect, render_template, request, session, url_for

from config.database import get_db, utcnow
from middleware.auth import role_required
from services import auth_service

buyer_bp = Blueprint("buyer", __name__, url_prefix="/buyer")


@buyer_bp.route("/")
@role_required("buyer")
def dashboard():
    """Render buyer dashboard."""
    profile = auth_service.profile_for_user(session["user_id"], "buyer")
    offers = get_db().execute(
        "SELECT * FROM buyer_offers WHERE buyer_id = ? ORDER BY created_at DESC",
        (profile["id"],),
    ).fetchall()
    transactions = get_db().execute(
        "SELECT * FROM transactions WHERE buyer_id = ? ORDER BY created_at DESC",
        (profile["id"],),
    ).fetchall()
    return render_template(
        "buyer/dashboard.html",
        profile=profile,
        offers=offers,
        transactions=transactions,
    )


@buyer_bp.route("/offers", methods=["GET", "POST"])
@role_required("buyer")
def offers():
    """Create or list buyer crop demand offers."""
    profile = auth_service.profile_for_user(session["user_id"], "buyer")
    if request.method == "POST":
        data = request.form.to_dict()
        get_db().execute(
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
        flash("Crop demand posted.", "success")
        return redirect(url_for("buyer.offers"))
    rows = get_db().execute(
        "SELECT * FROM buyer_offers WHERE buyer_id = ? ORDER BY created_at DESC",
        (profile["id"],),
    ).fetchall()
    return render_template("buyer/offers.html", offers=rows)


@buyer_bp.route("/marketplace")
@role_required("buyer")
def marketplace():
    """Render placeholder marketplace of farmer-visible offers."""
    rows = get_db().execute(
        "SELECT * FROM buyer_offers ORDER BY created_at DESC"
    ).fetchall()
    return render_template("buyer/marketplace.html", offers=rows)


@buyer_bp.route("/transactions")
@role_required("buyer")
def transactions():
    """Render buyer transaction history."""
    profile = auth_service.profile_for_user(session["user_id"], "buyer")
    rows = get_db().execute(
        "SELECT * FROM transactions WHERE buyer_id = ? ORDER BY created_at DESC",
        (profile["id"],),
    ).fetchall()
    return render_template("buyer/transactions.html", transactions=rows)
