from uuid import UUID

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.domain.entities.notification import Notification
from app.domain.repositories.notification_repository import (
    NotificationRepository,
)

from app.infrastructure.persistence.notification_model import (
    NotificationModel,
)


class SQLAlchemyNotificationRepository(NotificationRepository):

    def __init__(self, session: Session):
        self.session = session

    def add(self, notification: Notification) -> None:
        model = NotificationModel(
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

        self.session.add(model)
        self.session.flush()

    def get_by_id(
        self,
        notification_id: UUID,
    ) -> Notification | None:

        model = self.session.scalar(
            select(NotificationModel).where(
                NotificationModel.notification_id == notification_id
            )
        )

        return self._to_domain(model) if model else None

    def get_by_user_id(
        self,
        user_id: UUID,
    ) -> list[Notification]:

        models = self.session.scalars(
            select(NotificationModel)
            .where(NotificationModel.user_id == user_id)
            .order_by(NotificationModel.created_at.desc())
        ).all()

        return [
            self._to_domain(model)
            for model in models
        ]

    def update(self, notification: Notification) -> None:
        model = self.session.get(
            NotificationModel,
            notification.notification_id,
        )

        if model is None:
            raise ValueError("Notification record does not exist")

        model.status = notification.status
        model.provider_message_id = notification.provider_message_id
        model.failure_reason = notification.failure_reason
        model.sent_at = notification.sent_at
        model.read_at = notification.read_at

        self.session.flush()

    @staticmethod
    def _to_domain(model: NotificationModel) -> Notification:
        return Notification(
            notification_id=model.notification_id,
            user_id=model.user_id,
            channel=model.channel,
            recipient=model.recipient,
            subject=model.subject,
            message=model.message,
            status=model.status,
            event_type=model.event_type,
            booking_id=model.booking_id,
            provider_message_id=model.provider_message_id,
            failure_reason=model.failure_reason,
            created_at=model.created_at,
            sent_at=model.sent_at,
            read_at=model.read_at,
        )