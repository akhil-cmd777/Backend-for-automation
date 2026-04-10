import sys
import os
import hmac
from datetime import datetime, timedelta
from typing import Optional
from jose import JWTError, jwt

sys.path.append(os.path.join(os.path.dirname(__file__), '..', '..'))
from shared.config import config
from shared.logging import setup_logging

logger = setup_logging()

class AuthService:
    def authenticate_admin(self, username: str, password: str) -> bool:
        expected_username = config.ADMIN_USERNAME
        expected_password = config.ADMIN_PASSWORD
        username_match = hmac.compare_digest(username, expected_username)
        password_match = hmac.compare_digest(password, expected_password)
        return username_match and password_match

    def create_access_token(self, subject: str, expires_delta: Optional[timedelta] = None) -> str:
        expire = datetime.utcnow() + (expires_delta or timedelta(minutes=config.JWT_ACCESS_TOKEN_EXPIRE_MINUTES))
        payload = {
            "sub": subject,
            "exp": expire
        }
        token = jwt.encode(payload, config.JWT_SECRET, algorithm=config.JWT_ALGORITHM)
        return token

    def decode_access_token(self, token: str) -> dict:
        try:
            payload = jwt.decode(token, config.JWT_SECRET, algorithms=[config.JWT_ALGORITHM])
            return payload
        except JWTError as exc:
            logger.error(f"JWT decode error: {exc}")
            raise

    def get_current_admin(self, token: str):
        payload = self.decode_access_token(token)
        user = payload.get("sub")
        if not user:
            raise ValueError("Invalid authentication token")
        return user
