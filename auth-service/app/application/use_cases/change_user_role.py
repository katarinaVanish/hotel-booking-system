from uuid import UUID

from app.domain.value_objects.user_role import UserRole
from app.domain.repositories.user_repository import UserRepository
from app.domain.exceptions.domain_exceptions import (
    UserNotFoundError,
    InvalidUserRoleError
)
from app.domain.events.user_events import (
    UserRoleChanged,
    create_event
)
from app.application.ports.event_publisher import EventPublisher


class ChangeUserRole:

    def __init__(
        self,
        repository: UserRepository,
        event_publisher: EventPublisher
    ):
        self.repository = repository
        self.event_publisher = event_publisher

    def execute(self, user_id: UUID, new_role: str):

        try:
            role = UserRole(new_role)
        except ValueError:
            raise InvalidUserRoleError("Invalid user role")

        user = self.repository.get_by_id(user_id)

        if not user:
            raise UserNotFoundError("User not found")

        user.change_role(role)
        self.repository.update(user)

        self.event_publisher.publish(
            create_event(
                UserRoleChanged,
                user_id=user.id,
                new_role=role.value
            )
        )

        return user