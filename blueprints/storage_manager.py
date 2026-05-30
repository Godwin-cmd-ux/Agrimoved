"""Storage manager dashboard routes."""

from flask import Blueprint, flash, redirect, render_template, request, session, url_for

from middleware.auth import role_required
from models import storage as storage_model
from services import auth_service

storage_manager_bp = Blueprint(
    "storage_manager",
    __name__,
    url_prefix="/storage-manager",
)


@storage_manager_bp.route("/")
@role_required("storage_manager")
def dashboard():
    """Render storage manager dashboard."""
    profile = auth_service.profile_for_user(session["user_id"], "storage_manager")
    return render_template(
        "storage_manager/dashboard.html",
        profile=profile,
        facilities=storage_model.list_facilities(profile["id"]),
        bookings=storage_model.list_bookings(manager_id=profile["id"]),
    )


@storage_manager_bp.route("/facilities", methods=["GET", "POST"])
@role_required("storage_manager")
def facilities():
    """Create and list storage facilities."""
    profile = auth_service.profile_for_user(session["user_id"], "storage_manager")
    if request.method == "POST":
        storage_model.create_facility(profile["id"], request.form.to_dict())
        flash("Facility saved.", "success")
        return redirect(url_for("storage_manager.facilities"))
    return render_template(
        "storage_manager/facilities.html",
        facilities=storage_model.list_facilities(profile["id"]),
    )


@storage_manager_bp.route("/bookings")
@role_required("storage_manager")
def bookings():
    """Render storage bookings."""
    profile = auth_service.profile_for_user(session["user_id"], "storage_manager")
    return render_template(
        "storage_manager/bookings.html",
        bookings=storage_model.list_bookings(manager_id=profile["id"]),
    )


@storage_manager_bp.route("/reports")
@role_required("storage_manager")
def reports():
    """Render storage capacity and revenue reports."""
    profile = auth_service.profile_for_user(session["user_id"], "storage_manager")
    return render_template(
        "storage_manager/reports.html",
        facilities=storage_model.list_facilities(profile["id"]),
    )
