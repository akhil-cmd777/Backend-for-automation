import sys
import os
import json
import time
import boto3
from typing import Any, Dict

sys.path.append(os.path.join(os.path.dirname(__file__), '..', '..'))
from shared.config import config
from shared.logging import setup_logging

logger = setup_logging()

class LambdaInvokeService:
    def __init__(self):
        self.client = boto3.client('lambda', region_name=config.AWS_REGION)

    def invoke(self, function_name: str, payload: Dict[str, Any], retries: int = 3, backoff: int = 1) -> Dict[str, Any]:
        last_error = None
        for attempt in range(1, retries + 1):
            try:
                response = self.client.invoke(
                    FunctionName=function_name,
                    InvocationType='Event',
                    Payload=json.dumps(payload).encode('utf-8')
                )
                status_code = response.get('StatusCode')
                if status_code in (200, 202):
                    logger.info(
                        f"lambda_invoke status=success function={function_name} attempt={attempt} payload={payload}"
                    )
                    return response
                if response.get('FunctionError'):
                    raise RuntimeError(response.get('FunctionError'))
                logger.warning(
                    f"lambda_invoke unexpected_status function={function_name} attempt={attempt} status={status_code}"
                )
            except Exception as exc:
                last_error = exc
                logger.warning(
                    f"lambda_invoke failed function={function_name} attempt={attempt} error={exc}"
                )
                time.sleep(backoff * attempt)

        logger.error(f"lambda_invoke exhausted function={function_name} error={last_error}")
        raise last_error

    def invoke_pdf_generator(self, report_id: str) -> Dict[str, Any]:
        function_name = config.PDF_GENERATOR_FUNCTION
        payload = {"report_id": report_id}
        return self.invoke(function_name, payload)

    def invoke_notification(self, report_id: str) -> Dict[str, Any]:
        function_name = config.NOTIFICATION_FUNCTION_NAME
        payload = {"report_id": report_id}
        return self.invoke(function_name, payload)
