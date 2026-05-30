"""Authentication routes."""

from flask import Blueprint, flash, jsonify, redirect, render_template, request, session, url_for

from config.roles import ROLES
from middleware.rate_limit import rate_limit
from services import auth_service

auth_bp = Blueprint("auth", __name__, url_prefix="/auth")


@auth_bp.route("/register", methods=["GET", "POST"])
@rate_limit(limit=20, window_seconds=300)
def register():
    """Register a new user and role profile."""
    if request.method == "POST":
        data = request.get_json(silent=True) or request.form.to_dict()
        try:
            auth_service.register_user(data)
            flash("Registration successful. Please login.", "success")
            if request.is_json:
                return jsonify({"message": "registered"}), 201
            return redirect(url_for("auth.login"))
        except Exception as exc:
            if request.is_json:
                return jsonify({"error": str(exc)}), 400
            flash(str(exc), "danger")
    return render_template("register.html", roles=ROLES)


@auth_bp.route("/login", methods=["GET", "POST"])
@rate_limit(limit=30, window_seconds=300)
def login():
    """Authenticate a user and redirect to their role dashboard."""
    if request.method == "POST":
        data = request.get_json(silent=True) or request.form.to_dict()
        try:
            user_row = auth_service.authenticate(data.get("phone"), data.get("password"))
            auth_service.create_session(user_row)
            endpoint = auth_service.dashboard_endpoint(user_row["role"])
            if request.is_json:
                return jsonify({"message": "logged_in", "redirect": url_for(endpoint)})
            return redirect(url_for(endpoint))
        except Exception as exc:
            if request.is_json:
                return jsonify({"error": str(exc)}), 401
            flash(str(exc), "danger")
    if session.get("user_role"):
        return redirect(url_for(auth_service.dashboard_endpoint(session["user_role"])))
    return render_template("login.html")


@auth_bp.route("/logout", methods=["POST", "GET"])
def logout():
    """Logout the active user."""
    auth_service.destroy_session()
    flash("You have been logged out.", "info")
    return redirect(url_for("index"))


@auth_bp.route("/reset-password", methods=["GET", "POST"])
@rate_limit(limit=10, window_seconds=300)
def reset_password():
    """Request a password reset code by SMS."""
    if request.method == "POST":
        data = request.get_json(silent=True) or request.form.to_dict()
        code = auth_service.request_password_reset(data.get("phone"))
        message = "If the account exists, a reset SMS has been sent."
        if request.is_json:
            payload = {"message": message}
            if code:
                payload["simulation_code"] = code
            return jsonify(payload)
        flash(message, "info")
    return render_template("login.html", reset_mode=True)
