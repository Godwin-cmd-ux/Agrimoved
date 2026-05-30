"""Driver dashboard routes."""
from flask import Blueprint, flash, redirect, render_template, request, session, url_for
from middleware.auth import role_required
from models import driver, request as request_model, transaction
bp = Blueprint('driver', __name__, url_prefix='/driver')
def _profile(): return driver.get_by_user_id(session['user_id'])
@bp.route('/')
@role_required('driver')
def dashboard():
    """Render driver dashboard."""
    profile=_profile(); return render_template('driver/dashboard.html', profile=profile, jobs=request_model.list_requests(driver_id=profile['id']))
@bp.route('/availability', methods=['POST'])
@role_required('driver')
def availability():
    """Toggle driver availability."""
    driver.set_availability(_profile()['id'], request.form.get('availability','available')); flash('Availability updated.', 'success'); return redirect(url_for('driver.dashboard'))
@bp.route('/jobs/<int:request_id>/accept', methods=['POST'])
@role_required('driver')
def accept_job(request_id: int):
    """Accept a pending delivery job."""
    ok=request_model.accept_request(request_id, _profile()['id']); flash('Job accepted.' if ok else 'Job is no longer available.', 'success' if ok else 'warning'); return redirect(url_for('driver.dashboard'))
@bp.route('/jobs/<int:request_id>/status', methods=['POST'])
@role_required('driver')
def update_status(request_id: int):
    """Update delivery status from driver dashboard."""
    try: request_model.update_status(request_id, _profile()['id'], request.form['status']); flash('Delivery status updated.', 'success')
    except Exception as exc: flash(str(exc), 'danger')
    return redirect(url_for('driver.dashboard'))
@bp.route('/earnings')
@role_required('driver')
def earnings():
    """Show driver earnings."""
    return render_template('driver/earnings.html', profile=_profile(), transactions=transaction.list_transactions())
@bp.route('/leaderboard')
@role_required('driver')
def leaderboard():
    """Show driver leaderboard."""
    return render_template('driver/leaderboard.html', profile=_profile(), drivers=driver.leaderboard())
@bp.route('/profile')
@role_required('driver')
def profile():
    """Show driver profile."""
    return render_template('driver/profile.html', profile=_profile())
