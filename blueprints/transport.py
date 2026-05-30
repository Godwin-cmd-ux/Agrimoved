"""Public transport and tracking routes."""

from flask import Blueprint, render_template

transport_bp = Blueprint("transport", __name__, url_prefix="/transport")


@transport_bp.route("/shamba-connect")
def shamba_connect():
    """Render public transport feature page."""
    return render_template("transport/shamba_connect.html")


@transport_bp.route("/tracking/<int:request_id>")
def tracking(request_id):
    """Render GPS-style delivery tracking page."""
    return render_template("transport/tracking.html", request_id=request_id)
