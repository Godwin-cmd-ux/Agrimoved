"""Admin dashboard and management routes."""

from flask import Blueprint, flash, redirect, render_template, request, url_for

from config.database import get_db
from middleware.auth import role_required
from models import user as user_model
from services import analytics_service, pricing_service

admin_bp = Blueprint("admin", __name__, url_prefix="/admin")


@admin_bp.route("/")
@role_required("admin")
def dashboard():
    """Render admin analytics dashboard."""
    return render_template("admin/dashboard.html", metrics=analytics_service.dashboard_metrics())


@admin_bp.route("/users")
@role_required("admin")
def users():
    """Render user management."""
    return render_template("admin/users.html", users=user_model.all_users())


@admin_bp.route("/users/<int:user_id>/toggle", methods=["POST"])
@role_required("admin")
def toggle_user(user_id):
    """Toggle user active state."""
    row = user_model.get_user_by_id(user_id)
    if row:
        user_model.set_user_active(user_id, not bool(row["is_active"]))
        flash("User status updated.", "success")
    return redirect(url_for("admin.users"))


@admin_bp.route("/prices", methods=["GET", "POST"])
@role_required("admin")
def prices():
    """Create/update and list market prices."""
    if request.method == "POST":
        pricing_service.upsert_price(request.form.to_dict())
        flash("Market price saved.", "success")
        return redirect(url_for("admin.prices"))
    return render_template("admin/prices.html", prices=pricing_service.list_prices())


@admin_bp.route("/analytics")
@role_required("admin")
def analytics():
    """Render analytics charts."""
    return render_template("admin/analytics.html", metrics=analytics_service.dashboard_metrics())


@admin_bp.route("/logs")
@role_required("admin")
def logs():
    """Render system logs."""
    rows = get_db().execute("SELECT * FROM system_logs ORDER BY created_at DESC LIMIT 100").fetchall()
    return render_template("admin/logs.html", logs=rows)
