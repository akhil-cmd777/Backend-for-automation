import boto3
from typing import bytes
from .config import config
from .logging import setup_logging

logger = setup_logging()

class Storage:
    def __init__(self):
        self.s3 = boto3.client('s3', region_name=config.AWS_REGION)

    def upload_file(self, file_content: bytes, key: str, content_type: str = "application/pdf"):
        try:
            self.s3.put_object(
                Bucket=config.S3_BUCKET,
                Key=key,
                Body=file_content,
                ContentType=content_type
            )
            logger.info(f"File uploaded: {key}")
            return f"https://{config.S3_BUCKET}.s3.{config.AWS_REGION}.amazonaws.com/{key}"
        except Exception as e:
            logger.error(f"Error uploading file: {e}")
            raise

    def download_file(self, key: str) -> bytes:
        try:
            response = self.s3.get_object(Bucket=config.S3_BUCKET, Key=key)
            return response['Body'].read()
        except Exception as e:
            logger.error(f"Error downloading file: {e}")
            raise

storage = Storage()