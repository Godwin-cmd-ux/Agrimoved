"""Escrow transaction model helpers."""
from config.database import get_db, now_iso

def create_transaction(buyer_id: int, farmer_id: int, amount_tzs: float, mpesa_reference: str, request_id: int | None=None) -> int:
    """Create a simulated M-Pesa escrow transaction."""
    cur=get_db().execute("INSERT INTO transactions (buyer_id, farmer_id, request_id, amount_tzs, mpesa_reference, status, created_at) VALUES (?, ?, ?, ?, ?, 'held', ?)", (buyer_id, farmer_id, request_id, amount_tzs, mpesa_reference, now_iso())); get_db().commit(); return cur.lastrowid
def release(transaction_id: int, farmer_id: int) -> bool:
    """Release escrow funds to a farmer."""
    db=get_db(); cur=db.execute("UPDATE transactions SET status='released', released_at=? WHERE id=? AND farmer_id=? AND status='held'", (now_iso(), transaction_id, farmer_id)); db.commit(); return cur.rowcount > 0
def list_transactions(buyer_id: int | None=None, farmer_id: int | None=None):
    """List escrow transactions."""
    sql='SELECT t.*, b.company_name, f.name AS farmer_name FROM transactions t JOIN buyers b ON b.id=t.buyer_id JOIN farmers f ON f.id=t.farmer_id'; clauses=[]; params=[]
    if buyer_id: clauses.append('t.buyer_id = ?'); params.append(buyer_id)
    if farmer_id: clauses.append('t.farmer_id = ?'); params.append(farmer_id)
    if clauses: sql += ' WHERE ' + ' AND '.join(clauses)
    sql += ' ORDER BY t.created_at DESC'
    return get_db().execute(sql, params).fetchall()
