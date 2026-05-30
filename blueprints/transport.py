"""Public transport pages."""
from flask import Blueprint, render_template
from models import request as request_model
bp = Blueprint('transport', __name__, url_prefix='/transport')
@bp.route('/connect')
def connect():
    """Render transport marketplace overview."""
    return render_template('transport/shamba_connect.html', requests=request_model.list_requests(role='driver'))
@bp.route('/tracking/<int:request_id>')
def tracking(request_id: int):
    """Render delivery tracking page."""
    return render_template('transport/tracking.html', delivery=request_model.get(request_id))
