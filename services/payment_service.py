"""M-Pesa escrow simulation service."""
import secrets
from models import transaction

def initiate_escrow(buyer_id: int, farmer_id: int, amount_tzs: float, request_id: int | None=None) -> dict:
    """Create a held escrow transaction with a simulated M-Pesa reference."""
    reference='MPESA-'+secrets.token_hex(5).upper(); tx_id=transaction.create_transaction(buyer_id, farmer_id, amount_tzs, reference, request_id)
    return {'transaction_id': tx_id, 'mpesa_reference': reference, 'status': 'held'}
def release_escrow(transaction_id: int, farmer_id: int) -> bool:
    """Release held escrow funds."""
    return transaction.release(transaction_id, farmer_id)
