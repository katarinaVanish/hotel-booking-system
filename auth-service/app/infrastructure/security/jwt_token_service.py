from datetime import datetime, timedelta, timezone
from uuid import UUID

import jwt
from jwt.exceptions import InvalidTokenError

from app.application.ports.token_service import TokenService


class JWTTokenService(TokenService):

    def __init__(
        self,
        secret_key: str,
        algorithm: str,
        expire_minutes: int
    ):
        self.secret_key = secret_key
        self.algorithm = algorithm
        self.expire_minutes = expire_minutes

    def create_access_token(
        self,
        user_id: UUID,
        role: str
    ) -> str:

        now = datetime.now(timezone.utc)

        payload = {
            "sub": str(user_id),
            "role": role,
            "iat": now,
            "exp": now + timedelta(
                minutes=self.expire_minutes
            )
        }

        return jwt.encode(
            payload,
            self.secret_key,
            algorithm=self.algorithm
        )

    def verify_access_token(self, token: str) -> dict:

        try:
            return jwt.decode(
                token,
                self.secret_key,
                algorithms=[self.algorithm]
            )

        except InvalidTokenError as exc:
            raise ValueError("Invalid or expired token") from exc