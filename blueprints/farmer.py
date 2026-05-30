"""Farmer dashboard routes."""
from flask import Blueprint, flash, redirect, render_template, request, session, url_for
from config.database import get_db
from middleware.auth import role_required
from models import buyer, farmer, request as request_model, storage
from services.pricing_service import estimate_transport_price, profit_estimate
bp = Blueprint('farmer', __name__, url_prefix='/farmer')
def _profile(): return farmer.get_by_user_id(session['user_id'])
@bp.route('/')
@role_required('farmer')
def dashboard():
    """Render the farmer dashboard."""
    profile=_profile(); return render_template('farmer/dashboard.html', profile=profile, requests=request_model.list_requests(farmer_id=profile['id']), offers=buyer.list_offers(active_only=True), facilities=storage.list_facilities(), prices=get_db().execute('SELECT * FROM market_prices ORDER BY updated_at DESC LIMIT 8').fetchall())
@bp.route('/transport', methods=['POST'])
@role_required('farmer')
def create_transport():
    """Create a farmer transport request from the web form."""
    profile=_profile(); distance=float(request.form.get('distance_km') or 25); price=estimate_transport_price(distance, request.form.get('quantity',''))
    request_model.create_request(profile['id'], request.form['pickup_location'], request.form['destination'], request.form['goods_type'], request.form['quantity'], distance, price)
    flash('Transport request submitted.', 'success'); return redirect(url_for('farmer.dashboard'))
@bp.route('/offers')
@role_required('farmer')
def offers():
    """Show buyer offers available to farmers."""
    return render_template('farmer/offers.html', offers=buyer.list_offers(active_only=True), profile=_profile())
@bp.route('/offers/<int:offer_id>/accept', methods=['POST'])
@role_required('farmer')
def accept_offer(offer_id: int):
    """Accept a buyer offer."""
    buyer.accept_offer(offer_id, _profile()['id']); flash('Buyer offer accepted.', 'success'); return redirect(url_for('farmer.offers'))
@bp.route('/profit-estimator', methods=['GET','POST'])
@role_required('farmer')
def profit_estimator():
    """Render a profit estimator."""
    estimate=None
    if request.method == 'POST': estimate=profit_estimate(request.form.get('revenue',0), request.form.get('transport_cost',0), request.form.get('storage_cost',0))
    return render_template('farmer/profit_estimator.html', estimate=estimate, profile=_profile())
@bp.route('/history')
@role_required('farmer')
def history():
    """Show request and invoice history."""
    profile=_profile(); return render_template('farmer/history.html', profile=profile, requests=request_model.list_requests(farmer_id=profile['id']))
@bp.route('/profile')
@role_required('farmer')
def profile():
    """Show farmer profile."""
    return render_template('farmer/profile.html', profile=_profile())
