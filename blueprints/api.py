"""JSON API endpoints for AgriMove AI."""
from flask import Blueprint, jsonify, request, session
from config.database import get_db, now_iso
from middleware.auth import login_required, role_required
from models import buyer, driver, farmer, request as request_model, storage, storage_manager, user
from services.analytics_service import system_summary
from services.gps_service import estimate_eta_minutes, haversine_km
from services.payment_service import initiate_escrow, release_escrow
from services.pricing_service import estimate_transport_price
from utils.helpers import rows_to_dicts
bp = Blueprint('api', __name__, url_prefix='/api')
def payload() -> dict:
    """Return JSON request payload."""
    return request.get_json(silent=True) or {}
def current_profile():
    """Return the current user's role profile."""
    role=session.get('user_role')
    if role=='farmer': return farmer.get_by_user_id(session['user_id'])
    if role=='driver': return driver.get_by_user_id(session['user_id'])
    if role=='buyer': return buyer.get_by_user_id(session['user_id'])
    if role=='storage_manager': return storage_manager.get_by_user_id(session['user_id'])
    return None
@bp.route('/requests', methods=['GET'])
@login_required
def requests_list():
    """List transport requests for the current role."""
    role=session.get('user_role'); profile=current_profile(); kwargs={'role': role}
    if role=='farmer': kwargs['farmer_id']=profile['id']
    if role=='driver': kwargs['driver_id']=profile['id']
    return jsonify({'requests': rows_to_dicts(request_model.list_requests(**kwargs))})
@bp.route('/requests', methods=['POST'])
@role_required('farmer')
def requests_create():
    """Create a transport request."""
    data=payload(); profile=current_profile(); distance=data.get('distance_km')
    if not distance and all(k in data for k in ['pickup_lat','pickup_lng','destination_lat','destination_lng']):
        distance=haversine_km(float(data['pickup_lat']), float(data['pickup_lng']), float(data['destination_lat']), float(data['destination_lng']))
    distance=float(distance or 25); price=float(data.get('price') or estimate_transport_price(distance, data.get('quantity',''))); eta=estimate_eta_minutes(distance)
    request_id=request_model.create_request(profile['id'], data['pickup_location'], data['destination'], data['goods_type'], data['quantity'], distance, price, eta)
    return jsonify({'message':'Request created','request_id':request_id,'price':price,'eta_minutes':eta}), 201
@bp.route('/requests/<int:request_id>/accept', methods=['POST'])
@role_required('driver')
def request_accept(request_id: int):
    """Accept a pending transport request."""
    ok=request_model.accept_request(request_id, current_profile()['id']); return (jsonify({'message':'Request accepted'}), 200) if ok else (jsonify({'error':'Request unavailable'}), 409)
@bp.route('/requests/<int:request_id>/status', methods=['PUT'])
@role_required('driver')
def request_status(request_id: int):
    """Update a delivery status."""
    try: request_model.update_status(request_id, current_profile()['id'], payload().get('status',''))
    except Exception as exc: return jsonify({'error': str(exc)}), 400
    return jsonify({'message':'Status updated'})
@bp.route('/prices', methods=['GET'])
def prices_list():
    """Return market prices."""
    region=request.args.get('region'); crop=request.args.get('crop'); sql='SELECT * FROM market_prices'; clauses=[]; params=[]
    if region: clauses.append('region = ?'); params.append(region)
    if crop: clauses.append('crop_name = ?'); params.append(crop)
    if clauses: sql += ' WHERE ' + ' AND '.join(clauses)
    sql += ' ORDER BY updated_at DESC'
    return jsonify({'prices': rows_to_dicts(get_db().execute(sql, params).fetchall())})
@bp.route('/buyer-offers', methods=['GET'])
@login_required
def offers_list():
    """List buyer offers."""
    profile=current_profile(); buyer_id=profile['id'] if session.get('user_role')=='buyer' else None
    return jsonify({'offers': rows_to_dicts(buyer.list_offers(buyer_id=buyer_id, active_only=session.get('user_role')=='farmer'))})
@bp.route('/buyer-offers', methods=['POST'])
@role_required('buyer')
def offers_create():
    """Create a buyer crop demand."""
    data=payload(); offer_id=buyer.create_offer(current_profile()['id'], data['crop_name'], float(data['quantity']), float(data['offered_price']), data['location'], data.get('description',''))
    return jsonify({'message':'Offer created','offer_id':offer_id}), 201
@bp.route('/buyer-offers/<int:offer_id>/accept', methods=['POST'])
@role_required('farmer')
def offer_accept(offer_id: int):
    """Accept a buyer offer as a farmer."""
    buyer.accept_offer(offer_id, current_profile()['id']); return jsonify({'message':'Offer accepted'})
@bp.route('/payment/initiate', methods=['POST'])
@role_required('buyer')
def payment_initiate():
    """Initiate simulated M-Pesa escrow."""
    data=payload(); return jsonify(initiate_escrow(current_profile()['id'], int(data['farmer_id']), float(data['amount_tzs']), data.get('request_id'))), 201
@bp.route('/payment/confirm', methods=['POST'])
@role_required('farmer')
def payment_confirm():
    """Release escrow to the current farmer."""
    ok=release_escrow(int(payload()['transaction_id']), current_profile()['id']); return (jsonify({'message':'Escrow released'}), 200) if ok else (jsonify({'error':'Transaction not releasable'}), 400)
@bp.route('/storage', methods=['GET'])
def storage_list():
    """List storage facilities."""
    return jsonify({'storage': rows_to_dicts(storage.list_facilities(region=request.args.get('region')))})
@bp.route('/storage/<int:facility_id>/book', methods=['POST'])
@role_required('farmer')
def storage_book(facility_id: int):
    """Book storage capacity."""
    data=payload()
    try: booking_id=storage.book_storage(facility_id, current_profile()['id'], float(data['quantity_tons']), int(data['months']))
    except Exception as exc: return jsonify({'error': str(exc)}), 400
    return jsonify({'message':'Storage booked','booking_id':booking_id}), 201
@bp.route('/admin/users', methods=['GET','POST'])
@role_required('admin')
def admin_users():
    """List or create users as admin."""
    if request.method == 'GET': return jsonify({'users': rows_to_dicts(user.list_all())})
    from services.auth_service import register_user
    try: user_id, role = register_user(payload())
    except Exception as exc: return jsonify({'error': str(exc)}), 400
    return jsonify({'message':'User created','user_id':user_id,'role':role}), 201
@bp.route('/admin/users/<int:user_id>', methods=['PUT','DELETE'])
@role_required('admin')
def admin_user_detail(user_id: int):
    """Update or delete a user as admin."""
    if request.method == 'DELETE': user.delete(user_id); return jsonify({'message':'User deleted'})
    data=payload()
    if 'is_active' in data: user.set_active(user_id, bool(data['is_active']))
    return jsonify({'message':'User updated'})
@bp.route('/admin/prices', methods=['GET','POST'])
@role_required('admin')
def admin_prices():
    """List or create market prices as admin."""
    db=get_db()
    if request.method == 'GET': return jsonify({'prices': rows_to_dicts(db.execute('SELECT * FROM market_prices ORDER BY region, crop_name').fetchall())})
    data=payload(); cur=db.execute('INSERT INTO market_prices (crop_name, crop_name_swahili, region, market_name, price, price_per_kg_tzs, demand_level, trend, updated_at) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?) ON CONFLICT(crop_name, region, market_name) DO UPDATE SET price=excluded.price, price_per_kg_tzs=excluded.price_per_kg_tzs, demand_level=excluded.demand_level, trend=excluded.trend, updated_at=excluded.updated_at', (data['crop_name'], data.get('crop_name_swahili',''), data['region'], data.get('market_name',''), float(data['price']), float(data.get('price_per_kg_tzs', data['price'])), data.get('demand_level','Medium'), data.get('trend','Stable'), now_iso()))
    db.commit(); return jsonify({'message':'Price saved','price_id':cur.lastrowid}), 201
@bp.route('/admin/prices/<int:price_id>', methods=['PUT','DELETE'])
@role_required('admin')
def admin_price_detail(price_id: int):
    """Update or delete a market price."""
    db=get_db()
    if request.method == 'DELETE': db.execute('DELETE FROM market_prices WHERE id=?', (price_id,)); db.commit(); return jsonify({'message':'Price deleted'})
    data=payload(); db.execute('UPDATE market_prices SET crop_name=?, crop_name_swahili=?, region=?, market_name=?, price=?, price_per_kg_tzs=?, demand_level=?, trend=?, updated_at=? WHERE id=?', (data['crop_name'], data.get('crop_name_swahili',''), data['region'], data.get('market_name',''), float(data['price']), float(data.get('price_per_kg_tzs', data['price'])), data.get('demand_level','Medium'), data.get('trend','Stable'), now_iso(), price_id)); db.commit(); return jsonify({'message':'Price updated'})
@bp.route('/analytics', methods=['GET'])
@role_required('admin')
def analytics():
    """Return admin analytics."""
    return jsonify(system_summary())
@bp.route('/distance', methods=['POST'])
@login_required
def distance():
    """Calculate distance and ETA between two GPS points."""
    data=payload(); km=haversine_km(float(data['lat1']), float(data['lng1']), float(data['lat2']), float(data['lng2']))
    return jsonify({'distance_km': km, 'eta_minutes': estimate_eta_minutes(km)})
