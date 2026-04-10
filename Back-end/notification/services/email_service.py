import time
import boto3
from typing import List, Dict
from botocore.exceptions import ClientError
from shared.config import config
from shared.logging import setup_logging

logger = setup_logging()

class EmailService:
    def __init__(self):
        self.ses = boto3.client('ses', region_name=config.AWS_REGION)

    def send_bulk_email(self, recipients: List[str], subject: str, body: str, max_retries: int = 3) -> List[Dict]:
        results = []
        for recipient in {r.strip() for r in recipients if r}:
            attempt = 0
            status = "failed"
            error_message = None
            while attempt < max_retries:
                try:
                    self.ses.send_email(
                        Source=config.SES_FROM_EMAIL,
                        Destination={"ToAddresses": [recipient]},
                        Message={
                            "Subject": {"Data": subject},
                            "Body": {"Text": {"Data": body}}
                        }
                    )
                    status = "sent"
                    logger.info(f"Email delivered to {recipient}")
                    error_message = None
                    break
                except ClientError as exc:
                    attempt += 1
                    error_message = str(exc)
                    logger.warning(f"Email attempt {attempt} failed for {recipient}: {error_message}")
                    time.sleep(1 * attempt)
                except Exception as exc:
                    attempt += 1
                    error_message = str(exc)
                    logger.warning(f"Email attempt {attempt} failed for {recipient}: {error_message}")
                    time.sleep(1 * attempt)

            results.append({
                "recipient": recipient,
                "status": status,
                "error": error_message
            })

        return results
