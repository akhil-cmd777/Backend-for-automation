import json
import boto3
import sys
import os
import time
from datetime import datetime

# Add shared to path
sys.path.append(os.path.join(os.path.dirname(__file__), '..'))
from shared.config import config
from shared.logging import setup_logging
from shared.database import db
from shared.storage import storage
from services.pdf_service import PDFService

logger = setup_logging()

MAX_RETRY_ATTEMPTS = 3


def lambda_handler(event, context):
    try:
        detail = json.loads(event['detail'])
        report_id = detail['report_id']

        item = db.get_item({"id": report_id})
        if not item or item.get('status') != 'generated':
            raise ValueError("Report not found or not generated")

        content = item['content']

        tlp_level = "AMBER"
        if "TLP: RED" in content:
            tlp_level = "RED"
        elif "TLP: GREEN" in content:
            tlp_level = "GREEN"
        elif "TLP: WHITE" in content:
            tlp_level = "WHITE"

        pdf_service = PDFService()
        pdf_content = pdf_service.generate_pdf(content, report_id, tlp_level)

        key = f"reports/{report_id}.pdf"
        pdf_url = None
        last_error = None
        for attempt in range(1, MAX_RETRY_ATTEMPTS + 1):
            try:
                pdf_url = storage.upload_file(pdf_content, key, "application/pdf")
                break
            except Exception as exc:
                last_error = exc
                logger.warning(
                    f"storage_upload attempt={attempt} report_id={report_id} error={exc}"
                )
                time.sleep(attempt)

        if not pdf_url:
            raise last_error

        item['status'] = 'pdf_generated'
        item['pdf_url'] = pdf_url
        item['updated_at'] = datetime.utcnow().isoformat()
        db.put_item(item)

        logger.info(f"pdf_generated report_id={report_id} pdf_url={pdf_url}")
        return {"status": "success", "report_id": report_id, "pdf_url": pdf_url}
    except Exception as e:
        logger.error(f"error=pdf_generator_failure report_id={locals().get('report_id', None)} exception={e}")
        raise