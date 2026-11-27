from abc import ABC, abstractmethod

from app.domain.entities.notification import Notification

from app.application.dto.notification_dto import (
    NotificationDeliveryResultDTO,
)


class NotificationSender(ABC):

    @abstractmethod
    def send(
        self,
        notification: Notification,
    ) -> NotificationDeliveryResultDTO:
        pass