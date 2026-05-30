"""Role-based access control decorators."""

from functools import wraps

from flask import flash, jsonify, redirect, request, session, url_for

from config.roles import has_permission


def _wants_json():
    """Return whether the current request expects a JSON response."""
    return request.path.startswith("/api/") or request.accept_mimetypes.best == "application/json"


def login_required(f):
    """Require an authenticated browser/API session."""
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if "user_id" not in session:
            if _wants_json():
                return jsonify({"error": "Authentication required"}), 401
            flash("Please login to access this page", "warning")
            return redirect(url_for("auth.login"))
        return f(*args, **kwargs)

    return decorated_function


def role_required(*roles):
    """Require one of the supplied user roles."""
    def decorator(f):
        @wraps(f)
        def decorated_function(*args, **kwargs):
            if "user_id" not in session:
                if _wants_json():
                    return jsonify({"error": "Authentication required"}), 401
                flash("Please login to access this page", "warning")
                return redirect(url_for("auth.login"))
            if session.get("user_role") not in roles:
                if _wants_json():
                    return jsonify({"error": "Access denied"}), 403
                flash("Access denied. Insufficient permissions.", "danger")
                return redirect(url_for("auth.login"))
            return f(*args, **kwargs)

        return decorated_function

    return decorator


def permission_required(permission):
    """Require a role permission."""
    def decorator(f):
        @wraps(f)
        def decorated_function(*args, **kwargs):
            role = session.get("user_role")
            if not role or not has_permission(role, permission):
                if _wants_json():
                    return jsonify({"error": "Access denied"}), 403
                flash("Access denied. Insufficient permissions.", "danger")
                return redirect(url_for("auth.login"))
            return f(*args, **kwargs)

        return decorated_function

    return decorator
