"""Buyer dashboard routes."""
from flask import Blueprint, flash, redirect, render_template, request, session, url_for
from middleware.auth import role_required
from models import buyer, transaction
bp = Blueprint('buyer', __name__, url_prefix='/buyer')
def _profile(): return buyer.get_by_user_id(session['user_id'])
@bp.route('/')
@role_required('buyer')
def dashboard():
    """Render buyer dashboard."""
    profile=_profile(); return render_template('buyer/dashboard.html', profile=profile, offers=buyer.list_offers(profile['id']), transactions=transaction.list_transactions(buyer_id=profile['id']))
@bp.route('/offers', methods=['GET','POST'])
@role_required('buyer')
def offers():
    """Create and list buyer crop-demand offers."""
    profile=_profile()
    if request.method == 'POST':
        buyer.create_offer(profile['id'], request.form['crop_name'], float(request.form['quantity']), float(request.form['offered_price']), request.form['location'], request.form.get('description',''))
        flash('Crop demand posted.', 'success'); return redirect(url_for('buyer.offers'))
    return render_template('buyer/offers.html', profile=profile, offers=buyer.list_offers(profile['id']))
@bp.route('/marketplace')
@role_required('buyer')
def marketplace():
    """Show active farmer-facing offers and sellers."""
    return render_template('buyer/marketplace.html', profile=_profile(), offers=buyer.list_offers(active_only=True))
@bp.route('/transactions')
@role_required('buyer')
def transactions():
    """Show buyer escrow transactions."""
    profile=_profile(); return render_template('buyer/transactions.html', profile=profile, transactions=transaction.list_transactions(buyer_id=profile['id']))
