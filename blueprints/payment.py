"""Public payment information routes."""

from flask import Blueprint, render_template

payment_bp = Blueprint("payment", __name__, url_prefix="/payment")


@payment_bp.route("/malango-salama")
def malango_salama():
    """Render escrow payment feature page."""
    return render_template("payment/malango_salama.html")
