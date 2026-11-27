
from unittest.mock import MagicMock
from uuid import uuid4

import pytest

from app.domain.entities.notification import Notification
from app.domain.value_objects.notification_channel import (
    NotificationChannel,
)
from app.domain.value_objects.notification_status import (
    NotificationStatus,
)
from app.infrastructure.persistence.notification_model import (
    NotificationModel,
)
from app.infrastructure.persistence.repositories.sqlalchemy_notification_repository import (
    SQLAlchemyNotificationRepository,
)


@pytest.fixture
def session():
    return MagicMock()


@pytest.fixture
def notification_repository(session):
    return SQLAlchemyNotificationRepository(session)


def test_add_notification(
    notification_repository,
    session,
    notification,
):
    notification_repository.add(notification)

    session.add.assert_called_once()
    session.flush.assert_called_once()

    model = session.add.call_args.args[0]

    assert isinstance(model, NotificationModel)

    assert model.notification_id == notification.notification_id
    assert model.user_id == notification.user_id
    assert model.channel == notification.channel
    assert model.recipient == notification.recipient
    assert model.subject == notification.subject
    assert model.message == notification.message
    assert model.status == notification.status

    assert model.event_type == notification.event_type
    assert model.booking_id == notification.booking_id

    assert model.provider_message_id == notification.provider_message_id
    assert model.failure_reason == notification.failure_reason

    assert model.created_at == notification.created_at
    assert model.sent_at == notification.sent_at
    assert model.read_at == notification.read_at


def test_get_notification_by_id_success(
    notification_repository,
    session,
    notification,
):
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

    session.scalar.return_value = model

    result = notification_repository.get_by_id(
        notification.notification_id
    )

    assert isinstance(result, Notification)

    assert result.notification_id == notification.notification_id
    assert result.user_id == notification.user_id
    assert result.channel == notification.channel
    assert result.recipient == notification.recipient
    assert result.subject == notification.subject
    assert result.message == notification.message
    assert result.status == notification.status

    assert result.event_type == notification.event_type
    assert result.booking_id == notification.booking_id

    assert result.provider_message_id == notification.provider_message_id
    assert result.failure_reason == notification.failure_reason

    assert result.created_at == notification.created_at
    assert result.sent_at == notification.sent_at
    assert result.read_at == notification.read_at

    session.scalar.assert_called_once()


def test_get_notification_by_id_not_found(
    notification_repository,
    session,
):
    notification_id = uuid4()
    session.scalar.return_value = None

    result = notification_repository.get_by_id(notification_id)

    assert result is None
    session.scalar.assert_called_once()


def test_get_notifications_by_user_id_success(
    notification_repository,
    session,
    user_id,
    notification,
):
    second_notification = Notification(
        user_id=user_id,
        channel=NotificationChannel.EMAIL,
        recipient="user@example.com",
        subject="Payment completed",
        message="Your payment has been completed.",
        status=NotificationStatus.SENT,
        provider_message_id="provider-456",
    )

    models = [
        NotificationModel(
            notification_id=item.notification_id,
            user_id=item.user_id,
            channel=item.channel,
            recipient=item.recipient,
            subject=item.subject,
            message=item.message,
            status=item.status,
            event_type=item.event_type,
            booking_id=item.booking_id,
            provider_message_id=item.provider_message_id,
            failure_reason=item.failure_reason,
            created_at=item.created_at,
            sent_at=item.sent_at,
            read_at=item.read_at,
        )
        for item in [notification, second_notification]
    ]

    session.scalars.return_value.all.return_value = models

    result = notification_repository.get_by_user_id(user_id)

    assert len(result) == 2

    assert result[0].notification_id == notification.notification_id
    assert result[1].notification_id == second_notification.notification_id

    assert result[0].status == NotificationStatus.PENDING
    assert result[1].status == NotificationStatus.SENT

    session.scalars.assert_called_once()


def test_get_notifications_by_user_id_empty(
    notification_repository,
    session,
    user_id,
):
    session.scalars.return_value.all.return_value = []

    result = notification_repository.get_by_user_id(user_id)

    assert result == []
    session.scalars.assert_called_once()


def test_update_notification_success(
    notification_repository,
    session,
    notification,
):
    notification.mark_as_sent("provider-123")

    model = NotificationModel(
        notification_id=notification.notification_id,
        user_id=notification.user_id,
        channel=notification.channel,
        recipient=notification.recipient,
        subject=notification.subject,
        message=notification.message,
        status=NotificationStatus.PENDING,
        created_at=notification.created_at,
    )

    session.get.return_value = model

    notification_repository.update(notification)

    session.get.assert_called_once_with(
        NotificationModel,
        notification.notification_id,
    )

    assert model.status == NotificationStatus.SENT
    assert model.provider_message_id == "provider-123"
    assert model.failure_reason is None
    assert model.sent_at == notification.sent_at

    session.flush.assert_called_once()


def test_update_read_notification(
    notification_repository,
    session,
    notification,
):
    notification.mark_as_sent("provider-123")
    notification.mark_as_read()

    model = NotificationModel(
        notification_id=notification.notification_id,
        user_id=notification.user_id,
        channel=notification.channel,
        recipient=notification.recipient,
        subject=notification.subject,
        message=notification.message,
        status=NotificationStatus.SENT,
        provider_message_id="provider-123",
        created_at=notification.created_at,
        sent_at=notification.sent_at,
    )

    session.get.return_value = model

    notification_repository.update(notification)

    assert model.status == NotificationStatus.READ
    assert model.read_at == notification.read_at

    session.flush.assert_called_once()


def test_update_failed_notification(
    notification_repository,
    session,
    notification,
):
    notification.mark_as_failed("SMTP server unavailable")

    model = NotificationModel(
        notification_id=notification.notification_id,
        user_id=notification.user_id,
        channel=notification.channel,
        recipient=notification.recipient,
        subject=notification.subject,
        message=notification.message,
        status=NotificationStatus.PENDING,
        created_at=notification.created_at,
    )

    session.get.return_value = model

    notification_repository.update(notification)

    assert model.status == NotificationStatus.FAILED
    assert model.failure_reason == "SMTP server unavailable"

    session.flush.assert_called_once()


def test_update_notification_not_found(
    notification_repository,
    session,
    notification,
):
    session.get.return_value = None

    with pytest.raises(
        ValueError,
        match="Notification record does not exist",
    ):
        notification_repository.update(notification)

    session.get.assert_called_once_with(
        NotificationModel,
        notification.notification_id,
    )

    session.flush.assert_not_called()
