import time
from typing import List, Dict
from twilio.rest import Client
from twilio.base.exceptions import TwilioException
from shared.config import config
from shared.logging import setup_logging

logger = setup_logging()

class WhatsAppService:
    def __init__(self):
        self.client = Client(config.TWILIO_ACCOUNT_SID, config.TWILIO_AUTH_TOKEN)

    def send_bulk_whatsapp(self, recipients: List[str], message: str, max_retries: int = 3) -> List[Dict]:
        results = []
        for recipient in {r.strip() for r in recipients if r}:
            attempt = 0
            status = "failed"
            error_message = None
            while attempt < max_retries:
                try:
                    self.client.messages.create(
                        from_=f"whatsapp:{config.WHATSAPP_NUMBER}",
                        body=message,
                        to=f"whatsapp:{recipient}"
                    )
                    status = "sent"
                    logger.info(f"WhatsApp delivered to {recipient}")
                    error_message = None
                    break
                except TwilioException as exc:
                    attempt += 1
                    error_message = str(exc)
                    logger.warning(f"WhatsApp attempt {attempt} failed for {recipient}: {error_message}")
                    time.sleep(1 * attempt)
                except Exception as exc:
                    attempt += 1
                    error_message = str(exc)
                    logger.warning(f"WhatsApp attempt {attempt} failed for {recipient}: {error_message}")
                    time.sleep(1 * attempt)

            results.append({
                "recipient": recipient,
                "status": status,
                "error": error_message
            })

        return results
