import os
from typing import Optional

class Config:
    ANTHROPIC_API_KEY: str = os.getenv("ANTHROPIC_API_KEY", "")
    AWS_REGION: str = os.getenv("AWS_REGION", "us-east-1")
    DYNAMODB_TABLE: str = os.getenv("DYNAMODB_TABLE", "cybersecurity-reports")
    S3_BUCKET: str = os.getenv("S3_BUCKET", "cybersecurity-pdfs")
    PDF_GENERATOR_FUNCTION: str = os.getenv("PDF_GENERATOR_FUNCTION", "pdf-generator")
    NOTIFICATION_FUNCTION_NAME: str = os.getenv("NOTIFICATION_FUNCTION_NAME", "notification")
    SES_FROM_EMAIL: str = os.getenv("SES_FROM_EMAIL", "")
    TWILIO_ACCOUNT_SID: str = os.getenv("TWILIO_ACCOUNT_SID", "")
    TWILIO_AUTH_TOKEN: str = os.getenv("TWILIO_AUTH_TOKEN", "")
    WHATSAPP_NUMBER: str = os.getenv("WHATSAPP_NUMBER", "")
    NOTIFICATION_EMAIL: str = os.getenv("NOTIFICATION_EMAIL", "")
    NOTIFICATION_PHONE: str = os.getenv("NOTIFICATION_PHONE", "")
    JWT_SECRET: str = os.getenv("JWT_SECRET", "supersecretkey")
    JWT_ALGORITHM: str = os.getenv("JWT_ALGORITHM", "HS256")
    JWT_ACCESS_TOKEN_EXPIRE_MINUTES: int = int(os.getenv("JWT_ACCESS_TOKEN_EXPIRE_MINUTES", "60"))
    ADMIN_USERNAME: str = os.getenv("ADMIN_USERNAME", "admin")
    ADMIN_PASSWORD: str = os.getenv("ADMIN_PASSWORD", "changeme")
    LOG_LEVEL: str = os.getenv("LOG_LEVEL", "INFO")

config = Config()