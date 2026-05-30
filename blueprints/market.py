"""Public market price routes."""

from flask import Blueprint, render_template, request

from services import pricing_service

market_bp = Blueprint("market", __name__, url_prefix="/market")


@market_bp.route("/prices")
def prices():
    """Render public market prices."""
    return render_template(
        "market/bei_za_soko.html",
        prices=pricing_service.list_prices(
            crop_name=request.args.get("crop"),
            region=request.args.get("region"),
        ),
    )


@market_bp.route("/insights")
def insights():
    """Render market insights page."""
    return render_template("market/market_insights.html", prices=pricing_service.list_prices())


@market_bp.route("/profit-estimator")
def profit_estimator():
    """Render public profit estimator."""
    return render_template("market/profit_estimator.html")
