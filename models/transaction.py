"""Transaction model operations."""

from config.database import get_db, utcnow


def create_transaction(buyer_id, farmer_id, amount_tzs, mpesa_reference, request_id=None):
    """Create an escrow transaction."""
    db = get_db()
    cursor = db.execute(
        """
        INSERT INTO transactions
            (buyer_id, farmer_id, request_id, amount_tzs, mpesa_reference, created_at)
        VALUES (?, ?, ?, ?, ?, ?)
        """,
        (buyer_id, farmer_id, request_id, amount_tzs, mpesa_reference, utcnow()),
    )
    db.commit()
    return cursor.lastrowid


def release_transaction(transaction_id, farmer_id):
    """Release a pending escrow payment to a farmer."""
    db = get_db()
    cursor = db.execute(
        """
        UPDATE transactions
        SET status = 'released', released_at = ?
        WHERE id = ? AND farmer_id = ? AND status = 'pending'
        """,
        (utcnow(), transaction_id, farmer_id),
    )
    db.commit()
    if cursor.rowcount == 0:
        raise ValueError("Transaction is not available for release")


def list_transactions():
    """Return all transactions."""
    return get_db().execute(
        "SELECT * FROM transactions ORDER BY created_at DESC"
    ).fetchall()
