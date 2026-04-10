import boto3
import uuid
from datetime import datetime
from shared.database import db
from shared.config import config

class APIService:
    def create_report_request(self, target: str, report_type: str):
        report_id = str(uuid.uuid4())
        item = {
            "id": report_id,
            "target": target,
            "report_type": report_type,
            "status": "pending",
            "created_at": datetime.utcnow().isoformat()
        }
        db.put_item(item)

        # Trigger EventBridge event
        eventbridge = boto3.client('events', region_name=config.AWS_REGION)
        eventbridge.put_events(
            Entries=[
                {
                    'Source': 'cybersecurity.api',
                    'DetailType': 'Report Generation Requested',
                    'Detail': f'{{"report_id": "{report_id}", "target": "{target}", "report_type": "{report_type}"}}',
                    'EventBusName': 'default'
                }
            ]
        )
        return report_id

    def get_report(self, report_id: str):
        return db.get_item({"id": report_id})