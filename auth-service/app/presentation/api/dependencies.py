from uuid import UUID
from typing import Annotated

from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials

from app.config.settings import settings

from app.infrastructure.persistence.sqlalchemy_user_repository import (
    SQLAlchemyUserRepository
)
from app.infrastructure.security.argon2_password_hasher import (
    Argon2PasswordHasher
)
from app.infrastructure.security.jwt_token_service import (
    JWTTokenService
)
from app.infrastructure.event_logger import LoggingEventPublisher

from app.application.use_cases.register_user import RegisterUser
from app.application.use_cases.authenticate_user import AuthenticateUser
from app.application.use_cases.get_user import GetUser
from app.application.use_cases.change_user_role import ChangeUserRole
from app.application.use_cases.block_user import BlockUser
from app.application.use_cases.unblock_user import UnblockUser

from app.domain.exceptions.domain_exceptions import (
    UserBlockedError,
    UserNotFoundError
)
from app.domain.value_objects.user_role import UserRole


# Общие экземпляры компонентов на время жизни процесса

# user_repository = InMemoryUserRepository()
user_repository = SQLAlchemyUserRepository()
password_hasher = Argon2PasswordHasher()

token_service = JWTTokenService(
    secret_key=settings.JWT_SECRET_KEY,
    algorithm=settings.JWT_ALGORITHM,
    expire_minutes=settings.JWT_EXPIRE_MINUTES
)

event_publisher = LoggingEventPublisher()


# Создание Use Cases

def get_register_user():
    return RegisterUser(
        user_repository,
        password_hasher,
        event_publisher
    )


def get_authenticate_user():
    return AuthenticateUser(
        user_repository,
        password_hasher,
        token_service,
        event_publisher
    )


def get_get_user():
    return GetUser(user_repository)


def get_change_user_role():
    return ChangeUserRole(user_repository, event_publisher)


def get_block_user():
    return BlockUser(user_repository, event_publisher)


def get_unblock_user():
    return UnblockUser(user_repository, event_publisher)


# JWT Authentication

bearer_scheme = HTTPBearer()

def get_current_user(
    credentials: Annotated[
        HTTPAuthorizationCredentials,
        Depends(bearer_scheme)
    ]
):
    token = credentials.credentials

    try:
        payload = token_service.verify_access_token(token)

        user_id = UUID(payload["sub"])

        user = user_repository.get_by_id(user_id)

        if user is None:
            raise ValueError("User not found")

        if user.is_blocked:
            raise UserBlockedError("User is blocked")

        if payload.get("role") != user.role.value:
            raise ValueError("User role has changed")

        return user

    except (ValueError, KeyError, UserBlockedError) as exc:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid authentication credentials",
            headers={"WWW-Authenticate": "Bearer"}
        ) from exc


def require_admin(
    current_user=Depends(get_current_user)
):
    if current_user.role != UserRole.ADMIN:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Administrator permissions required"
        )

    return current_user