"""Buyer and buyer-offer model helpers."""
from config.database import get_db, now_iso

def create_profile(user_id: int, company_name: str='') -> int:
    """Create a buyer profile."""
    cur = get_db().execute('INSERT INTO buyers (user_id, company_name) VALUES (?, ?)', (user_id, company_name)); return cur.lastrowid
def get_by_user_id(user_id: int):
    """Return a buyer profile by user ID."""
    return get_db().execute('SELECT * FROM buyers WHERE user_id = ?', (user_id,)).fetchone()
def get(buyer_id: int):
    """Return a buyer by ID."""
    return get_db().execute('SELECT * FROM buyers WHERE id = ?', (buyer_id,)).fetchone()
def create_offer(buyer_id: int, crop_name: str, quantity: float, offered_price: float, location: str, description: str='') -> int:
    """Create a buyer crop-demand offer."""
    cur = get_db().execute('INSERT INTO buyer_offers (buyer_id, crop_name, quantity, offered_price, location, description, created_at) VALUES (?, ?, ?, ?, ?, ?, ?)', (buyer_id, crop_name, quantity, offered_price, location, description, now_iso())); return cur.lastrowid
def list_offers(buyer_id: int | None=None, active_only: bool=False):
    """List buyer offers."""
    sql='SELECT bo.*, b.company_name FROM buyer_offers bo JOIN buyers b ON b.id=bo.buyer_id'; clauses=[]; params=[]
    if buyer_id: clauses.append('bo.buyer_id = ?'); params.append(buyer_id)
    if active_only: clauses.append("bo.status = 'Active'")
    if clauses: sql += ' WHERE ' + ' AND '.join(clauses)
    sql += ' ORDER BY bo.created_at DESC'
    return get_db().execute(sql, params).fetchall()
def accept_offer(offer_id: int, farmer_id: int) -> None:
    """Accept a buyer offer on behalf of a farmer."""
    db=get_db(); db.execute("UPDATE buyer_offers SET status='Accepted', farmer_id=?, accepted_at=? WHERE id=? AND status='Active'", (farmer_id, now_iso(), offer_id)); db.commit()
def verify(buyer_id: int, admin_user_id: int, status: str) -> None:
    """Update buyer verification status."""
    db=get_db(); db.execute('UPDATE buyers SET verification_status=?, verified_by=?, verified_at=? WHERE id=?', (status, admin_user_id, now_iso(), buyer_id)); db.commit()
