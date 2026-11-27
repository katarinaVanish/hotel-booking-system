from app.domain.entities.notification import Notification

from app.domain.events.notification_events import (
    NotificationCreated,
    NotificationSent,
    NotificationFailed,
    create_event,
)

from app.domain.value_objects.notification_status import (
    NotificationStatus,
)

from app.application.dto.notification_dto import (
    CreateNotificationDTO,
    NotificationDTO,
)

from app.domain.exceptions.notification_exceptions import (
    NotificationDeliveryError,
)


class CreateNotification:

    def __init__(
        self,
        repository,
        notification_sender,
        event_publisher,
    ):
        self.repository = repository
        self.notification_sender = notification_sender
        self.event_publisher = event_publisher

    def execute(
        self,
        dto: CreateNotificationDTO,
    ) -> NotificationDTO:

        notification = Notification(
            user_id=dto.user_id,
            channel=dto.channel,
            recipient=dto.recipient,
            subject=dto.subject,
            message=dto.message,
            event_type=dto.event_type,
            booking_id=dto.booking_id,
        )

        self.repository.add(notification)

        self.event_publisher.publish(
            create_event(
                NotificationCreated,
                notification_id=notification.notification_id,
                user_id=notification.user_id,
                channel=notification.channel.value,
            )
        )

        try:
            result = self.notification_sender.send(notification)

            notification.mark_as_sent(
                result.provider_message_id
            )

            self.repository.update(notification)

            self.event_publisher.publish(
                create_event(
                    NotificationSent,
                    notification_id=notification.notification_id,
                    user_id=notification.user_id,
                )
            )

        except Exception as exc:
            if notification.status == NotificationStatus.PENDING:
                notification.mark_as_failed(str(exc))
                self.repository.update(notification)

                self.event_publisher.publish(
                    create_event(
                        NotificationFailed,
                        notification_id=notification.notification_id,
                        user_id=notification.user_id,
                        reason=str(exc),
                    )
                )

            raise NotificationDeliveryError(
                f"Notification delivery failed: {exc}"
            ) from exc

        return self._to_dto(notification)

    @staticmethod
    def _to_dto(notification: Notification) -> NotificationDTO:
        return NotificationDTO(
            notification_id=notification.notification_id,
            user_id=notification.user_id,
            channel=notification.channel,
            recipient=notification.recipient,
            subject=notification.subject,
            message=notification.message,
            status=notification.status,
            event_type=notification.event_type,
            booking_id=notification.booking_id,
            provider_message_id=notification.provider_message_id,
            failure_reason=notification.failure_reason,
            created_at=notification.created_at,
            sent_at=notification.sent_at,
            read_at=notification.read_at,
        )