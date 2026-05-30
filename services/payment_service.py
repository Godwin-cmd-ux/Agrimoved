"""M-Pesa escrow simulation service."""

import secrets

from models import transaction


def initiate_escrow(buyer_id, farmer_id, amount_tzs, request_id=None):
    """Create a simulated M-Pesa escrow transaction."""
    reference = "MPESA-" + secrets.token_hex(6).upper()
    transaction_id = transaction.create_transaction(
        buyer_id,
        farmer_id,
        amount_tzs,
        reference,
        request_id=request_id,
    )
    return {
        "transaction_id": transaction_id,
        "mpesa_reference": reference,
        "status": "pending",
        "amount_tzs": amount_tzs,
    }


def release_escrow(transaction_id, farmer_id):
    """Release a simulated escrow transaction."""
    transaction.release_transaction(transaction_id, farmer_id)
    return {"transaction_id": transaction_id, "status": "released"}
