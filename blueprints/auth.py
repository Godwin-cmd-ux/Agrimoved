"""Authentication routes."""
from flask import Blueprint, flash, jsonify, redirect, render_template, request, session, url_for
from flask_login import logout_user
from config.roles import ROLE_REDIRECTS, ROLES
from services.auth_service import authenticate, complete_password_reset, destroy_session, initiate_password_reset, register_user
bp = Blueprint('auth', __name__, url_prefix='/auth')
def _payload() -> dict:
    """Return JSON or form data as a dict."""
    return request.get_json(silent=True) or request.form.to_dict()
def _json_request() -> bool:
    """Return True if the request should receive JSON."""
    return request.is_json or request.accept_mimetypes.best == 'application/json'
@bp.route('/register', methods=['GET','POST'])
def register():
    """Register a new user with a selected role."""
    if request.method == 'GET': return render_template('register.html', roles=ROLES)
    data=_payload()
    try: user_id, role = register_user(data)
    except Exception as exc:
        if _json_request(): return jsonify({'error': str(exc)}), 400
        flash(str(exc), 'danger'); return render_template('register.html', roles=ROLES, form=data), 400
    if _json_request(): return jsonify({'message':'Registration successful','user_id':user_id,'role':role}), 201
    flash('Registration successful. Please login.', 'success'); return redirect(url_for('auth.login'))
@bp.route('/login', methods=['GET','POST'])
def login():
    """Authenticate a user and redirect to the correct dashboard."""
    if request.method == 'GET': return render_template('login.html')
    data=_payload(); ok, message, row = authenticate(data.get('phone',''), data.get('password',''))
    if not ok:
        if _json_request(): return jsonify({'error': message}), 401
        flash(message, 'danger'); return render_template('login.html', form=data), 401
    endpoint=ROLE_REDIRECTS[row['role']]
    if _json_request(): return jsonify({'message': message, 'redirect': url_for(endpoint), 'role': row['role']})
    flash(message, 'success'); return redirect(url_for(endpoint))
@bp.route('/logout', methods=['POST','GET'])
def logout():
    """Log the user out and remove the database-backed session."""
    destroy_session(session.get('session_token')); session.clear(); logout_user()
    if _json_request(): return jsonify({'message': 'Logged out'})
    flash('You have been logged out.', 'info'); return redirect(url_for('auth.login'))
@bp.route('/reset-password', methods=['GET','POST'])
def reset_password():
    """Start or complete SMS-based password reset."""
    if request.method == 'GET': return render_template('login.html', reset_mode=True)
    data=_payload()
    try:
        message = 'Password reset successful. Please login.' if data.get('code') and data.get('new_password') else initiate_password_reset(data.get('phone',''))
        if data.get('code') and data.get('new_password'): complete_password_reset(data.get('phone',''), data.get('code',''), data.get('new_password',''))
    except Exception as exc:
        if _json_request(): return jsonify({'error': str(exc)}), 400
        flash(str(exc), 'danger'); return redirect(url_for('auth.reset_password'))
    if _json_request(): return jsonify({'message': message})
    flash(message, 'success'); return redirect(url_for('auth.login'))
