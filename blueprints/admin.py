"""Admin dashboard routes."""
from flask import Blueprint, flash, redirect, render_template, request, url_for
from config.database import get_db, now_iso
from middleware.auth import role_required
from models import user
from services.analytics_service import system_summary
bp = Blueprint('admin', __name__, url_prefix='/admin')
@bp.route('/')
@role_required('admin')
def dashboard():
    """Render admin dashboard."""
    return render_template('admin/dashboard.html', analytics=system_summary())
@bp.route('/users')
@role_required('admin')
def users():
    """Render user management."""
    return render_template('admin/users.html', users=user.list_all())
@bp.route('/users/<int:user_id>/toggle', methods=['POST'])
@role_required('admin')
def toggle_user(user_id: int):
    """Enable or disable a user account."""
    user.set_active(user_id, request.form.get('is_active')=='1'); flash('User status updated.', 'success'); return redirect(url_for('admin.users'))
@bp.route('/prices', methods=['GET','POST'])
@role_required('admin')
def prices():
    """Manage market prices."""
    db=get_db()
    if request.method == 'POST':
        db.execute('INSERT INTO market_prices (crop_name, crop_name_swahili, region, market_name, price, price_per_kg_tzs, demand_level, trend, updated_at) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?) ON CONFLICT(crop_name, region, market_name) DO UPDATE SET price=excluded.price, price_per_kg_tzs=excluded.price_per_kg_tzs, demand_level=excluded.demand_level, trend=excluded.trend, updated_at=excluded.updated_at', (request.form['crop_name'], request.form.get('crop_name_swahili',''), request.form['region'], request.form.get('market_name',''), float(request.form['price']), float(request.form['price']), request.form.get('demand_level','Medium'), request.form.get('trend','Stable'), now_iso()))
        db.commit(); flash('Market price saved.', 'success'); return redirect(url_for('admin.prices'))
    return render_template('admin/prices.html', prices=db.execute('SELECT * FROM market_prices ORDER BY region, crop_name').fetchall())
@bp.route('/analytics')
@role_required('admin')
def analytics():
    """Render analytics charts."""
    return render_template('admin/analytics.html', analytics=system_summary())
@bp.route('/logs')
@role_required('admin')
def logs():
    """Render system activity logs."""
    rows=get_db().execute('SELECT sl.*, u.phone FROM system_logs sl LEFT JOIN users u ON u.id=sl.user_id ORDER BY sl.created_at DESC LIMIT 100').fetchall()
    return render_template('admin/logs.html', logs=rows)
