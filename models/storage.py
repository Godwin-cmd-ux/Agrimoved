"""Storage facility and booking model helpers."""
from config.database import get_db, now_iso

def create_facility(manager_id: int | None, data: dict) -> int:
    """Create a storage facility."""
    cur=get_db().execute('INSERT INTO storage_facilities (manager_id, name, facility_type, region, district, village, gps_lat, gps_lng, capacity_tons, available_tons, contact_phone, cost_per_bag_per_month_tzs, accepts_wrs) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)', (manager_id, data['name'], data['facility_type'], data['region'], data['district'], data['village'], float(data['gps_lat']), float(data['gps_lng']), float(data['capacity_tons']), float(data.get('available_tons', data['capacity_tons'])), data['contact_phone'], float(data['cost_per_bag_per_month_tzs']), 1 if data.get('accepts_wrs') else 0)); get_db().commit(); return cur.lastrowid
def update_facility(facility_id: int, manager_id: int | None, data: dict) -> None:
    """Update a facility owned by a manager, or any facility for admins."""
    db=get_db(); sql='UPDATE storage_facilities SET name=?, facility_type=?, region=?, district=?, village=?, gps_lat=?, gps_lng=?, capacity_tons=?, available_tons=?, contact_phone=?, cost_per_bag_per_month_tzs=?, accepts_wrs=? WHERE id=?'; params=(data['name'], data['facility_type'], data['region'], data['district'], data['village'], float(data['gps_lat']), float(data['gps_lng']), float(data['capacity_tons']), float(data['available_tons']), data['contact_phone'], float(data['cost_per_bag_per_month_tzs']), 1 if data.get('accepts_wrs') else 0, facility_id)
    if manager_id is not None: sql += ' AND manager_id=?'; params += (manager_id,)
    db.execute(sql, params); db.commit()
def delete_facility(facility_id: int, manager_id: int | None=None) -> None:
    """Delete a storage facility."""
    db=get_db(); db.execute('DELETE FROM storage_facilities WHERE id=?' + ('' if manager_id is None else ' AND manager_id=?'), (facility_id,) if manager_id is None else (facility_id, manager_id)); db.commit()
def list_facilities(manager_id: int | None=None, region: str | None=None):
    """List storage facilities."""
    sql='SELECT * FROM storage_facilities'; clauses=[]; params=[]
    if manager_id: clauses.append('manager_id = ?'); params.append(manager_id)
    if region: clauses.append('region = ?'); params.append(region)
    if clauses: sql += ' WHERE ' + ' AND '.join(clauses)
    sql += ' ORDER BY region, district, name'
    return get_db().execute(sql, params).fetchall()
def book_storage(facility_id: int, farmer_id: int, quantity_tons: float, months: int) -> int:
    """Create a storage booking and reserve capacity."""
    db=get_db(); facility=db.execute('SELECT * FROM storage_facilities WHERE id=?', (facility_id,)).fetchone()
    if not facility: raise ValueError('Storage facility not found.')
    if float(facility['available_tons']) < float(quantity_tons): raise ValueError('Insufficient storage capacity.')
    receipt=f"WRS-{facility_id}-{farmer_id}-{now_iso().replace('-', '').replace(':', '')[:12]}"
    cur=db.execute("INSERT INTO storage_bookings (facility_id, farmer_id, quantity_tons, months, status, warehouse_receipt, created_at) VALUES (?, ?, ?, ?, 'accepted', ?, ?)", (facility_id, farmer_id, quantity_tons, months, receipt, now_iso()))
    db.execute('UPDATE storage_facilities SET available_tons=available_tons-? WHERE id=?', (quantity_tons, facility_id)); db.commit(); return cur.lastrowid
def list_bookings(manager_id: int | None=None, farmer_id: int | None=None):
    """List storage bookings."""
    sql='SELECT sb.*, sf.name AS facility_name, f.name AS farmer_name FROM storage_bookings sb JOIN storage_facilities sf ON sf.id=sb.facility_id JOIN farmers f ON f.id=sb.farmer_id'; clauses=[]; params=[]
    if manager_id: clauses.append('sf.manager_id = ?'); params.append(manager_id)
    if farmer_id: clauses.append('sb.farmer_id = ?'); params.append(farmer_id)
    if clauses: sql += ' WHERE ' + ' AND '.join(clauses)
    sql += ' ORDER BY sb.created_at DESC'
    return get_db().execute(sql, params).fetchall()
