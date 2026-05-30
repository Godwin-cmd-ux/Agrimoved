"""Application factory for AgriMove AI."""
from __future__ import annotations
import logging, os
from datetime import timedelta
from flask import Flask, jsonify, render_template, request
from flask_login import LoginManager
from config.settings import Config
from config import database
from middleware.auth import init_auth_middleware
from services.auth_service import AuthUser, load_user_by_id
login_manager = LoginManager(); login_manager.login_view = 'auth.login'; login_manager.login_message_category = 'warning'
@login_manager.user_loader
def load_user(user_id: str):
    """Load a Flask-Login user from the SQLite store."""
    row = load_user_by_id(user_id); return AuthUser(row) if row else None
def create_app(test_config: dict | None = None) -> Flask:
    """Create and configure the Flask application."""
    app = Flask(__name__); app.config.from_object(Config)
    if test_config: app.config.update(test_config)
    app.permanent_session_lifetime = timedelta(minutes=int(app.config.get('SESSION_TIMEOUT_MINUTES', 30)))
    app.logger.setLevel(logging.INFO); database.init_app(app); login_manager.init_app(app); init_auth_middleware(app)
    register_blueprints(app); register_error_handlers(app)
    if not app.config.get('SKIP_DB_INIT', False):
        with app.app_context(): database.init_db(seed=app.config.get('SEED_DATA', True))
    return app
def register_blueprints(app: Flask) -> None:
    """Register all route blueprints."""
    from blueprints import admin, api, auth, buyer, driver, farmer, market, payment, storage_manager, transport
    for bp in [auth.bp, farmer.bp, driver.bp, buyer.bp, storage_manager.bp, admin.bp, market.bp, transport.bp, payment.bp, api.bp]: app.register_blueprint(bp)
    @app.route('/')
    def index():
        """Render the public landing page."""
        return render_template('index.html')
    @app.route('/ussd')
    def ussd_simulator():
        """Render a browser-based USSD simulator."""
        return render_template('ussd/simulator.html')
def register_error_handlers(app: Flask) -> None:
    """Register JSON-aware error handlers."""
    @app.errorhandler(404)
    def not_found(error):
        if request.path.startswith('/api/'): return jsonify({'error': 'Not found'}), 404
        return render_template('base.html', page_title='Not Found', content='Page not found'), 404
    @app.errorhandler(500)
    def server_error(error):
        app.logger.exception('Unhandled application error: %s', error)
        if request.path.startswith('/api/'): return jsonify({'error': 'Internal server error'}), 500
        return render_template('base.html', page_title='Server Error', content='Something went wrong'), 500
if __name__ == '__main__':
    create_app().run(host='0.0.0.0', port=int(os.environ.get('PORT', 5000)), debug=True)
