"""Public storage finder routes."""

from flask import Blueprint, render_template

from models import storage as storage_model

storage_public_bp = Blueprint("storage_public", __name__, url_prefix="/storage")


@storage_public_bp.route("/hifadhi-yangu")
def hifadhi_yangu():
    """Render storage finder page."""
    return render_template("storage/hifadhi_yangu.html", facilities=storage_model.list_facilities())
