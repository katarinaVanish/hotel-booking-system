from uuid import UUID

from app.domain.repositories.user_repository import UserRepository
from app.domain.exceptions.domain_exceptions import UserNotFoundError
from app.domain.events.user_events import UserUnblocked, create_event
from app.application.ports.event_publisher import EventPublisher


class UnblockUser:

    def __init__(
        self,
        repository: UserRepository,
        event_publisher: EventPublisher
    ):
        self.repository = repository
        self.event_publisher = event_publisher

    def execute(self, user_id: UUID):

        user = self.repository.get_by_id(user_id)

        if not user:
            raise UserNotFoundError("User not found")

        if user.is_blocked:
            user.unblock()
            self.repository.update(user)

            self.event_publisher.publish(
                create_event(UserUnblocked, user_id=user.id)
            )

        return user