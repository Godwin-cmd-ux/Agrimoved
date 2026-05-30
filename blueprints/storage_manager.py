"""Storage manager dashboard routes."""
from flask import Blueprint, flash, redirect, render_template, request, session, url_for
from middleware.auth import role_required
from models import storage, storage_manager
bp = Blueprint('storage_manager', __name__, url_prefix='/storage-manager')
def _profile(): return storage_manager.get_by_user_id(session['user_id'])
def _facility_form() -> dict:
    """Normalize facility form fields."""
    return {'name':request.form['name'], 'facility_type':request.form.get('facility_type','Warehouse'), 'region':request.form['region'], 'district':request.form['district'], 'village':request.form['village'], 'gps_lat':request.form.get('gps_lat','0'), 'gps_lng':request.form.get('gps_lng','0'), 'capacity_tons':request.form['capacity_tons'], 'available_tons':request.form.get('available_tons') or request.form['capacity_tons'], 'contact_phone':request.form['contact_phone'], 'cost_per_bag_per_month_tzs':request.form['cost_per_bag_per_month_tzs'], 'accepts_wrs':request.form.get('accepts_wrs')=='on'}
@bp.route('/')
@role_required('storage_manager')
def dashboard():
    """Render storage manager dashboard."""
    profile=_profile(); return render_template('storage_manager/dashboard.html', profile=profile, facilities=storage.list_facilities(manager_id=profile['id']), bookings=storage.list_bookings(manager_id=profile['id']))
@bp.route('/facilities', methods=['GET','POST'])
@role_required('storage_manager')
def facilities():
    """Manage storage facilities."""
    profile=_profile()
    if request.method == 'POST': storage.create_facility(profile['id'], _facility_form()); flash('Storage facility saved.', 'success'); return redirect(url_for('storage_manager.facilities'))
    return render_template('storage_manager/facilities.html', profile=profile, facilities=storage.list_facilities(manager_id=profile['id']))
@bp.route('/facilities/<int:facility_id>/delete', methods=['POST'])
@role_required('storage_manager')
def delete_facility(facility_id: int):
    """Delete a storage facility owned by the manager."""
    storage.delete_facility(facility_id, _profile()['id']); flash('Facility deleted.', 'info'); return redirect(url_for('storage_manager.facilities'))
@bp.route('/bookings')
@role_required('storage_manager')
def bookings():
    """Show storage bookings."""
    return render_template('storage_manager/bookings.html', profile=_profile(), bookings=storage.list_bookings(manager_id=_profile()['id']))
@bp.route('/reports')
@role_required('storage_manager')
def reports():
    """Show capacity and revenue report."""
    profile=_profile(); return render_template('storage_manager/reports.html', profile=profile, facilities=storage.list_facilities(manager_id=profile['id']))
