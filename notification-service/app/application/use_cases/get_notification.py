from app.domain.exceptions.notification_exceptions import (
    NotificationNotFoundError,
)

from app.application.use_cases.create_notification import (
    CreateNotification,
)


class GetNotification:

    def __init__(self, repository):
        self.repository = repository

    def execute(self, notification_id):
        notification = self.repository.get_by_id(notification_id)

        if notification is None:
            raise NotificationNotFoundError(
                f"Notification {notification_id} was not found"
            )

        return CreateNotification._to_dto(notification)