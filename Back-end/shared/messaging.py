import boto3
from twilio.rest import Client
from typing import List
from .config import config
from .logging import setup_logging

logger = setup_logging()

class Messaging:
    def __init__(self):
        self.ses = boto3.client('ses', region_name=config.AWS_REGION)
        self.twilio = Client(config.TWILIO_ACCOUNT_SID, config.TWILIO_AUTH_TOKEN)

    def send_email(self, to: List[str], subject: str, body: str):
        try:
            self.ses.send_email(
                Source=config.SES_FROM_EMAIL,
                Destination={'ToAddresses': to},
                Message={
                    'Subject': {'Data': subject},
                    'Body': {'Text': {'Data': body}}
                }
            )
            logger.info(f"Email sent to {to}")
        except Exception as e:
            logger.error(f"Error sending email: {e}")
            raise

    def send_whatsapp(self, to: str, message: str):
        try:
            self.twilio.messages.create(
                from_=f"whatsapp:{config.WHATSAPP_NUMBER}",
                body=message,
                to=f"whatsapp:{to}"
            )
            logger.info(f"WhatsApp sent to {to}")
        except Exception as e:
            logger.error(f"Error sending WhatsApp: {e}")
            raise

messaging = Messaging()