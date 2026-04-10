import sys
import os
import uuid
import boto3
from datetime import datetime
from typing import Dict, List, Optional
from boto3.dynamodb.conditions import Attr

# Add shared to path
sys.path.append(os.path.join(os.path.dirname(__file__), '..', '..'))
from shared.database import db
from shared.config import config
from shared.logging import setup_logging
from services.lambda_invoke_service import LambdaInvokeService

logger = setup_logging()

class ReportService:
    def __init__(self):
        self.lambda_invoker = LambdaInvokeService()

    def create_report_request(self, target: str, report_type: str) -> str:
        report_id = str(uuid.uuid4())
        item = {
            'id': report_id,
            'item_type': 'report',
            'target': target,
            'report_type': report_type,
            'status': 'pending',
            'created_at': datetime.utcnow().isoformat()
        }
        db.put_item(item)
        self._invoke_report_generator(report_id)
        return report_id

    def list_reports(self) -> List[Dict]:
        filter_expression = Attr('item_type').eq('report') | Attr('report_type').exists()
        return db.scan_items(filter_expression)

    def get_report(self, report_id: str) -> Optional[Dict]:
        return db.get_item({'id': report_id})

    def trigger_report(self, report_id: str) -> str:
        item = self.get_report(report_id)
        if not item:
            raise ValueError('Report not found')
        self._invoke_report_generator(report_id)
        return report_id

    def trigger_notification(self, report_id: str) -> str:
        item = self.get_report(report_id)
        if not item:
            raise ValueError('Report not found')
        if not item.get('pdf_url'):
            raise ValueError('PDF not generated yet for this report')
        self.lambda_invoker.invoke_notification(report_id)
        return report_id

    def _invoke_report_generator(self, report_id: str):
        self.lambda_invoker.invoke_pdf_generator(report_id)
        logger.info(f"Invoked report-generator for {report_id}")
