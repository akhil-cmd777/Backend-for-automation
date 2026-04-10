import json
import boto3
import asyncio
import sys
import os
import time
from datetime import datetime

# Add shared to path
sys.path.append(os.path.join(os.path.dirname(__file__), '..'))
from shared.config import config
from shared.logging import setup_logging
from shared.database import db
from services.scraper import Scraper
from services.ai_service import AIService

logger = setup_logging()

MAX_INVOKE_RETRIES = 3

def _invoke_lambda(function_name: str, payload: dict) -> dict:
    client = boto3.client('lambda', region_name=config.AWS_REGION)
    last_error = None

    for attempt in range(1, MAX_INVOKE_RETRIES + 1):
        try:
            response = client.invoke(
                FunctionName=function_name,
                InvocationType='Event',
                Payload=json.dumps(payload).encode('utf-8')
            )
            status_code = response.get('StatusCode')
            if status_code in (200, 202):
                logger.info(
                    f"lambda_invoke status=success function={function_name} attempt={attempt} report_id={payload.get('report_id')}"
                )
                return response
            logger.warning(
                f"lambda_invoke unexpected_status function={function_name} attempt={attempt} status={status_code}"
            )
        except Exception as exc:
            last_error = exc
            logger.warning(
                f"lambda_invoke failed function={function_name} attempt={attempt} error={exc}"
            )
            time.sleep(attempt)

    logger.error(f"lambda_invoke exhausted function={function_name} report_id={payload.get('report_id')} error={last_error}")
    raise last_error

async def async_handler(event, context):
    try:
        detail = json.loads(event['detail'])
        report_id = detail['report_id']
        target = detail.get('target')
        report_type = detail['report_type']

        scraper = Scraper()
        scraped_data = await scraper.fetch_data()
        logger.info(f"scrape result_count={len(scraped_data)} report_id={report_id}")

        ai_service = AIService()
        report_content = ai_service.generate_report(scraped_data, target)

        item = db.get_item({"id": report_id})
        if item:
            item['status'] = 'generated'
            item['content'] = report_content
            item['data_sources'] = len(scraped_data)
            item['updated_at'] = datetime.utcnow().isoformat()
            db.put_item(item)
        else:
            raise ValueError(f"Report record not found: {report_id}")

        _invoke_lambda(config.PDF_GENERATOR_FUNCTION, {"report_id": report_id})

        logger.info(f"report_generated report_id={report_id}")
        return {"status": "success", "report_id": report_id, "data_items": len(scraped_data)}
    except Exception as e:
        logger.error(f"error=report_generator_failure report_id={locals().get('report_id', None)} exception={e}")
        raise

def lambda_handler(event, context):
    return asyncio.run(async_handler(event, context))