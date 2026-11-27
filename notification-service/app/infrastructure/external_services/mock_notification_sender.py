from uuid import uuid4

from app.application.interfaces.notification_sender import (
    NotificationSender,
)

from app.application.dto.notification_dto import (
    NotificationDeliveryResultDTO,
)

from app.domain.entities.notification import Notification

from app.domain.value_objects.notification_channel import (
    NotificationChannel,
)


class MockNotificationSender(NotificationSender):
    """
    Имитация отправки EMAIL, SMS и IN_APP уведомлений.

    Реальная отправка сообщений не выполняется.
    """

    def send(
        self,
        notification: Notification,
    ) -> NotificationDeliveryResultDTO:

        provider_message_id = f"mock-msg-{uuid4()}"

        if notification.channel == NotificationChannel.EMAIL:
            print(
                f"[MOCK EMAIL]\n"
                f"To: {notification.recipient}\n"
                f"Subject: {notification.subject}\n"
                f"Message: {notification.message}\n"
            )

        elif notification.channel == NotificationChannel.SMS:
            print(
                f"[MOCK SMS]\n"
                f"To: {notification.recipient}\n"
                f"Message: {notification.message}\n"
            )

        elif notification.channel == NotificationChannel.IN_APP:
            print(
                f"[IN-APP NOTIFICATION]\n"
                f"User: {notification.user_id}\n"
                f"Subject: {notification.subject}\n"
                f"Message: {notification.message}\n"
            )

        return NotificationDeliveryResultDTO(
            provider_message_id=provider_message_id
        )