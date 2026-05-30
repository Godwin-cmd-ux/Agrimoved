"""Driver dashboard routes."""

from flask import Blueprint, flash, redirect, render_template, request, session, url_for

from middleware.auth import role_required
from models import driver as driver_model
from models import request as request_model
from services import auth_service, matching_service

driver_bp = Blueprint("driver", __name__, url_prefix="/driver")


@driver_bp.route("/")
@role_required("driver")
def dashboard():
    """Render the driver dashboard."""
    profile = auth_service.profile_for_user(session["user_id"], "driver")
    return render_template(
        "driver/dashboard.html",
        profile=profile,
        jobs=matching_service.available_jobs(),
        deliveries=request_model.list_requests("driver", profile["id"]),
    )


@driver_bp.route("/availability", methods=["POST"])
@role_required("driver")
def availability():
    """Toggle driver availability."""
    profile = auth_service.profile_for_user(session["user_id"], "driver")
    driver_model.set_availability(profile["id"], request.form["availability"])
    flash("Availability updated.", "success")
    return redirect(url_for("driver.dashboard"))


@driver_bp.route("/earnings")
@role_required("driver")
def earnings():
    """Render driver earnings."""
    profile = auth_service.profile_for_user(session["user_id"], "driver")
    return render_template("driver/earnings.html", profile=profile)


@driver_bp.route("/leaderboard")
@role_required("driver")
def leaderboard():
    """Render driver leaderboard."""
    return render_template("driver/leaderboard.html", drivers=matching_service.available_drivers())


@driver_bp.route("/profile")
@role_required("driver")
def profile():
    """Render driver profile."""
    return render_template(
        "driver/profile.html",
        profile=auth_service.profile_for_user(session["user_id"], "driver"),
    )
