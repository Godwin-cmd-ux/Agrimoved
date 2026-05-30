"""Africa's Talking SMS integration with durable simulation fallback."""

from flask import current_app

from config.database import get_db, utcnow


def _store_pending_sms(phone, message, status="pending", provider_response=None):
    """Persist an SMS attempt for auditing and local simulation."""
    db = get_db()
    db.execute(
        """
        INSERT INTO pending_sms
            (phone, message, status, provider_response, created_at, sent_at)
        VALUES (?, ?, ?, ?, ?, ?)
        """,
        (
            phone,
            message,
            status,
            provider_response,
            utcnow(),
            utcnow() if status == "sent" else None,
        ),
    )
    db.commit()


def send_sms(phone, message):
    """Send SMS using Africa's Talking or store it for later sending."""
    api_key = current_app.config.get("AT_API_KEY")
    username = current_app.config.get("AT_USERNAME")
    if not api_key:
        _store_pending_sms(phone, message, status="simulated")
        return {"status": "simulated", "phone": phone}
    try:
        import africastalking

        africastalking.initialize(username, api_key)
        sms = africastalking.SMS
        response = sms.send(message, [phone])
        _store_pending_sms(phone, message, status="sent", provider_response=str(response))
        return response
    except Exception as exc:  # pragma: no cover - external provider safety net.
        _store_pending_sms(phone, message, status="failed", provider_response=str(exc))
        raise
