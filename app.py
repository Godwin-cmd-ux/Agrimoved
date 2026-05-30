"""AgriMove AI Flask application factory."""

from __future__ import annotations

import logging

from flask import Flask, flash, redirect, render_template, request, session, url_for

from blueprints.admin import admin_bp
from blueprints.api import api_bp
from blueprints.auth import auth_bp
from blueprints.buyer import buyer_bp
from blueprints.driver import driver_bp
from blueprints.farmer import farmer_bp
from blueprints.market import market_bp
from blueprints.payment import payment_bp
from blueprints.storage_manager import storage_manager_bp
from blueprints.storage_public import storage_public_bp
from blueprints.transport import transport_bp
from blueprints.ussd import ussd_bp
from config.database import close_db, get_db, init_db, utcnow
from config.settings import Config
from services import auth_service, pricing_service, seeding_service


def create_app(config_object=Config):
    """Create and configure the Flask application."""
    app = Flask(__name__)
    app.config.from_object(config_object)
    logging.basicConfig(level=app.config["LOG_LEVEL"])

    app.teardown_appcontext(close_db)
    register_blueprints(app)
    register_request_hooks(app)
    register_context_processors(app)
    register_routes(app)
    register_error_handlers(app)

    with app.app_context():
        init_db()
        seeding_service.seed_demo_data()

    return app


def register_blueprints(app):
    """Register feature blueprints."""
    app.register_blueprint(auth_bp)
    app.register_blueprint(farmer_bp)
    app.register_blueprint(driver_bp)
    app.register_blueprint(buyer_bp)
    app.register_blueprint(storage_manager_bp)
    app.register_blueprint(admin_bp)
    app.register_blueprint(market_bp)
    app.register_blueprint(transport_bp)
    app.register_blueprint(payment_bp)
    app.register_blueprint(storage_public_bp)
    app.register_blueprint(ussd_bp)
    app.register_blueprint(api_bp)


def register_request_hooks(app):
    """Register security and audit request hooks."""

    @app.before_request
    def enforce_session_timeout():
        """Expire idle authenticated sessions before route handling."""
        if request.endpoint and request.endpoint.startswith("static"):
            return None
        if session.get("user_id") and not auth_service.validate_current_session():
            flash("Your session expired. Please login again.", "warning")
            return redirect(url_for("auth.login"))
        return None

    @app.after_request
    def add_security_headers(response):
        """Apply baseline browser security headers."""
        response.headers.setdefault("X-Content-Type-Options", "nosniff")
        response.headers.setdefault("X-Frame-Options", "SAMEORIGIN")
        response.headers.setdefault("Referrer-Policy", "strict-origin-when-cross-origin")
        return response



def register_error_handlers(app):
    """Register JSON-aware error handlers."""

    @app.errorhandler(ValueError)
    def handle_value_error(error):
        if request.path.startswith("/api/"):
            return {"error": str(error)}, 400
        flash(str(error), "danger")
        return redirect(request.referrer or url_for("index"))

    @app.errorhandler(404)
    def handle_not_found(error):
        if request.path.startswith("/api/"):
            return {"error": "Not found"}, 404
        return render_template("base.html"), 404


def register_context_processors(app):
    """Expose common template values."""

    @app.context_processor
    def inject_globals():
        user_id = session.get("user_id")
        notifications = []
        if user_id:
            notifications = get_db().execute(
                """
                SELECT * FROM notifications
                WHERE user_id = ? AND is_read = 0
                ORDER BY created_at DESC LIMIT 5
                """,
                (user_id,),
            ).fetchall()
        return {
            "current_role": session.get("user_role"),
            "current_user_id": user_id,
            "notifications": notifications,
            "now": utcnow(),
        }


def register_routes(app):
    """Register top-level public routes."""

    @app.route("/")
    def index():
        """Render the public landing page."""
        prices = pricing_service.list_prices()[:6]
        return render_template("index.html", prices=prices)

    @app.route("/health")
    def health():
        """Return a simple health response."""
        return {"status": "ok"}


app = create_app()


if __name__ == "__main__":
    app.run(debug=True)
