"""Payment pages."""
from flask import Blueprint, render_template
bp = Blueprint('payment', __name__, url_prefix='/payment')
@bp.route('/escrow')
def escrow():
    """Render M-Pesa escrow explanation page."""
    return render_template('payment/malango_salama.html')
