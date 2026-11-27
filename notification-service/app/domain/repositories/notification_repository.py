from abc import ABC, abstractmethod
from uuid import UUID

from app.domain.entities.notification import Notification


class NotificationRepository(ABC):

    @abstractmethod
    def add(self, notification: Notification) -> None:
        pass

    @abstractmethod
    def get_by_id(
        self,
        notification_id: UUID,
    ) -> Notification | None:
        pass

    @abstractmethod
    def get_by_user_id(
        self,
        user_id: UUID,
    ) -> list[Notification]:
        pass

    @abstractmethod
    def update(self, notification: Notification) -> None:
        pass