from boto3.dynamodb.conditions import Attr
from shared.config import config
from shared.logging import setup_logging
from shared.database import db
from .email_service import EmailService
from .whatsapp_service import WhatsAppService

logger = setup_logging()

class NotificationService:
    def __init__(self):
        self.email_service = EmailService()
        self.whatsapp_service = WhatsAppService()

    def _get_clients(self):
        filter_expr = Attr('item_type').eq('client') | Attr('email').exists() | Attr('whatsapp_number').exists()
        return db.scan_items(filter_expr)

    def notify_clients(self, target: str, pdf_url: str):
        clients = self._get_clients()
        if not clients:
            raise ValueError('No notification clients found in DynamoDB')

        subject = f"Cybersecurity Report for {target}"
        body = f"A new cybersecurity report for {target} is ready. Download the PDF: {pdf_url}"
        whatsapp_message = f"Cybersecurity report for {target} is ready. PDF: {pdf_url}"

        delivery = []
        for client in clients:
            client_id = client.get('id') or client.get('client_id') or client.get('email', client.get('whatsapp_number'))
            email_recipients = []
            phone_recipients = []

            if client.get('email'):
                email_recipients.append(client['email'])
            if client.get('email_addresses'):
                email_recipients.extend(client['email_addresses'])
            if client.get('whatsapp_number'):
                phone_recipients.append(client['whatsapp_number'])
            if client.get('whatsapp_numbers'):
                phone_recipients.extend(client['whatsapp_numbers'])

            email_status = self.email_service.send_bulk_email(email_recipients, subject, body) if email_recipients else []
            whatsapp_status = self.whatsapp_service.send_bulk_whatsapp(phone_recipients, whatsapp_message) if phone_recipients else []

            delivery.append({
                'client_id': client_id,
                'email': email_status,
                'whatsapp': whatsapp_status
            })

        return delivery