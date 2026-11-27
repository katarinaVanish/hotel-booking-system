from fastapi import Depends
from sqlalchemy.orm import Session

from app.infrastructure.persistence.database import get_db

from app.infrastructure.persistence.repositories.sqlalchemy_notification_repository import (
    SQLAlchemyNotificationRepository,
)

from app.infrastructure.external_services.mock_notification_sender import (
    MockNotificationSender,
)

from app.infrastructure.messaging.logging_event_publisher import (
    LoggingEventPublisher,
)

from app.application.use_cases.create_notification import CreateNotification
from app.application.use_cases.get_notification import GetNotification
from app.application.use_cases.get_user_notifications import GetUserNotifications
from app.application.use_cases.mark_notification_as_read import MarkNotificationAsRead


def get_notification_repository(
    db: Session = Depends(get_db),
):
    return SQLAlchemyNotificationRepository(db)


def get_notification_sender():
    return MockNotificationSender()


def get_event_publisher():
    return LoggingEventPublisher()


def get_create_notification(
    repository=Depends(get_notification_repository),
    sender=Depends(get_notification_sender),
    publisher=Depends(get_event_publisher),
):
    return CreateNotification(
        repository=repository,
        notification_sender=sender,
        event_publisher=publisher,
    )


def get_get_notification(
    repository=Depends(get_notification_repository),
):
    return GetNotification(repository=repository)


def get_get_user_notifications(
    repository=Depends(get_notification_repository),
):
    return GetUserNotifications(repository=repository)


def get_mark_notification_as_read(
    repository=Depends(get_notification_repository),
    publisher=Depends(get_event_publisher),
):
    return MarkNotificationAsRead(
        repository=repository,
        event_publisher=publisher,
    )