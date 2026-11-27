from app.domain.value_objects.email import Email
from app.domain.exceptions.domain_exceptions import (
    InvalidCredentialsError
)
from app.domain.repositories.user_repository import UserRepository
from app.domain.events.user_events import (
    UserAuthenticated,
    create_event
)

from app.application.ports.password_hasher import PasswordHasher
from app.application.ports.token_service import TokenService
from app.application.ports.event_publisher import EventPublisher


class AuthenticateUser:

    def __init__(
        self,
        repository: UserRepository,
        password_hasher: PasswordHasher,
        token_service: TokenService,
        event_publisher: EventPublisher
    ):
        self.repository = repository
        self.password_hasher = password_hasher
        self.token_service = token_service
        self.event_publisher = event_publisher

    def execute(self, email: str, password: str) -> dict:

        user = self.repository.get_by_email(Email(email))

        if not user:
            raise InvalidCredentialsError("Invalid email or password")

        user.ensure_not_blocked()

        if not self.password_hasher.verify(
            password,
            user.password_hash.value
        ):
            raise InvalidCredentialsError("Invalid email or password")

        token = self.token_service.create_access_token(
            user_id=user.id,
            role=user.role.value
        )

        self.event_publisher.publish(
            create_event(
                UserAuthenticated,
                user_id=user.id
            )
        )

        return {
            "access_token": token,
            "token_type": "bearer"
        }