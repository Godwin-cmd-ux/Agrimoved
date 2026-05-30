"""Africa's Talking SMS integration with simulation fallback."""
from flask import current_app
from config.database import get_db, now_iso

def store_pending_sms(phone: str, message: str, status: str='pending', response: str | None=None) -> None:
    """Store an SMS for audit or deferred sending."""
    db=get_db(); db.execute('INSERT INTO pending_sms (phone, message, status, provider_response, created_at) VALUES (?, ?, ?, ?, ?)', (phone, message, status, response, now_iso())); db.commit()
def send_sms(phone: str, message: str) -> bool:
    """Send SMS using Africa's Talking or persist it in simulation mode."""
    api_key=current_app.config.get('AT_API_KEY')
    if current_app.config.get('SMS_SIMULATION') or not api_key:
        store_pending_sms(phone, message, 'simulated', 'SMS simulation mode'); return True
    try:
        import africastalking
        africastalking.initialize(current_app.config.get('AT_USERNAME'), api_key)
        response = africastalking.SMS.send(message, [phone], current_app.config.get('AT_SENDER_ID'))
        store_pending_sms(phone, message, 'sent', str(response)); return True
    except Exception as exc:
        current_app.logger.exception('SMS sending failed'); store_pending_sms(phone, message, 'failed', str(exc)); return False
