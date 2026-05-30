"""Authentication, RBAC decorators, and inactivity timeout middleware."""
from functools import wraps
from flask import flash, jsonify, redirect, request, session, url_for
from flask_login import logout_user
from services.auth_service import destroy_session, extend_session

def wants_json() -> bool:
    """Return True when a request expects JSON."""
    return request.path.startswith('/api/') or request.accept_mimetypes.best == 'application/json'
def login_required(f):
    """Require a valid authenticated session."""
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'user_id' not in session:
            if wants_json(): return jsonify({'error': 'Authentication required'}), 401
            flash('Please login to access this page', 'warning'); return redirect(url_for('auth.login', next=request.full_path))
        return f(*args, **kwargs)
    return decorated_function
def role_required(*roles):
    """Require one of the provided roles."""
    def decorator(f):
        @wraps(f)
        def decorated_function(*args, **kwargs):
            if 'user_id' not in session:
                if wants_json(): return jsonify({'error': 'Authentication required'}), 401
                flash('Please login to access this page', 'warning'); return redirect(url_for('auth.login'))
            if session.get('user_role') not in roles:
                if wants_json(): return jsonify({'error': 'Access denied', 'required_roles': roles}), 403
                flash('Access denied. Insufficient permissions.', 'danger'); return redirect(url_for('auth.login'))
            return f(*args, **kwargs)
        return decorated_function
    return decorator
def init_auth_middleware(app) -> None:
    """Install session-timeout checks for every request."""
    @app.before_request
    def enforce_session_security():
        if request.endpoint == 'static': return None
        token=session.get('session_token')
        if not token: return None
        if not extend_session(token):
            destroy_session(token); session.clear(); logout_user()
            if wants_json(): return jsonify({'error': 'Session expired'}), 401
            flash('Your session expired. Please login again.', 'warning'); return redirect(url_for('auth.login'))
        from config.database import now_iso
        session['last_activity']=now_iso(); return None
