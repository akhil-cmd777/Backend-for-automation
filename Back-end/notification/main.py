import json
import sys
import os
from datetime import datetime

# Add shared to path
sys.path.append(os.path.join(os.path.dirname(__file__), '..'))
from shared.config import config
from shared.logging import setup_logging
from shared.database import db
from services.notification_service import NotificationService

logger = setup_logging()

def lambda_handler(event, context):
    try:
        detail = json.loads(event['detail'])
        report_id = detail['report_id']

        item = db.get_item({"id": report_id})
        if not item or item.get('status') != 'pdf_generated':
            raise ValueError("Report not found or PDF not generated")

        pdf_url = item['pdf_url']
        target = item['target']

        notification_service = NotificationService()
        delivery_summary = notification_service.notify_clients(target, pdf_url)

        item['status'] = 'notified'
        item['notifications'] = delivery_summary
        item['updated_at'] = datetime.utcnow().isoformat()
        db.put_item(item)

        logger.info(f"Notification completed for {report_id}")
        return {"status": "success", "report_id": report_id, "delivery": delivery_summary}
    except Exception as e:
        logger.error(f"Error in notification: {e}")
        raise