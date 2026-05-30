"""Public market-price pages."""
from flask import Blueprint, render_template, request
from config.database import get_db
from services.pricing_service import profit_estimate
bp = Blueprint('market', __name__, url_prefix='/market')
@bp.route('/prices')
def prices():
    """Render public market prices."""
    return render_template('market/bei_za_soko.html', prices=get_db().execute('SELECT * FROM market_prices ORDER BY region, crop_name').fetchall())
@bp.route('/insights')
def insights():
    """Render public market insights."""
    rows=get_db().execute('SELECT crop_name, AVG(price_per_kg_tzs) AS average_price, COUNT(*) AS markets FROM market_prices GROUP BY crop_name ORDER BY average_price DESC').fetchall()
    return render_template('market/market_insights.html', insights=rows)
@bp.route('/profit-estimator', methods=['GET','POST'])
def public_profit_estimator():
    """Render public profit estimator."""
    estimate=None
    if request.method == 'POST': estimate=profit_estimate(request.form.get('revenue',0), request.form.get('transport_cost',0), request.form.get('storage_cost',0))
    return render_template('market/profit_estimator.html', estimate=estimate)
