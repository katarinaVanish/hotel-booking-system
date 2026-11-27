from app.domain.exceptions.notification_exceptions import (
    NotificationNotFoundError,
)

from app.domain.events.notification_events import (
    NotificationRead,
    create_event,
)

from app.application.use_cases.create_notification import (
    CreateNotification,
)


class MarkNotificationAsRead:

    def __init__(
        self,
        repository,
        event_publisher,
    ):
        self.repository = repository
        self.event_publisher = event_publisher

    def execute(self, notification_id):
        notification = self.repository.get_by_id(notification_id)

        if notification is None:
            raise NotificationNotFoundError(
                f"Notification {notification_id} was not found"
            )

        notification.mark_as_read()

        self.repository.update(notification)

        self.event_publisher.publish(
            create_event(
                NotificationRead,
                notification_id=notification.notification_id,
                user_id=notification.user_id,
            )
        )

        return CreateNotification._to_dto(notification)