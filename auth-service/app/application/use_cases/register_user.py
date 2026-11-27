from app.domain.entities.user import User
from app.domain.value_objects.email import Email
from app.domain.value_objects.password_hash import PasswordHash
from app.domain.value_objects.user_role import UserRole
from app.domain.events.user_events import (
    UserRegistered,
    create_event
)
from app.domain.exceptions.domain_exceptions import (
    UserAlreadyExistsError
)
from app.domain.repositories.user_repository import UserRepository

from app.application.ports.password_hasher import PasswordHasher
from app.application.ports.event_publisher import EventPublisher


class RegisterUser:

    def __init__(
        self,
        repository: UserRepository,
        password_hasher: PasswordHasher,
        event_publisher: EventPublisher
    ):
        self.repository = repository
        self.password_hasher = password_hasher
        self.event_publisher = event_publisher

    def execute(self, email: str, password: str) -> User:
        email_vo = Email(email)

        if self.repository.get_by_email(email_vo):
            raise UserAlreadyExistsError(
                "User with this email already exists"
            )

        hashed_password = self.password_hasher.hash(password)

        user = User(
            email=email_vo,
            password_hash=PasswordHash(hashed_password),
            role=UserRole.CUSTOMER # не принимается от пользователя
        )

        self.repository.add(user)

        event = create_event(
            UserRegistered,
            user_id=user.id,
            email=user.email.value
        )

        # self.event_publisher.publish(event)

        return user