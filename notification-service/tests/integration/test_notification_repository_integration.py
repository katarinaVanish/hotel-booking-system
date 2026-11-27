
from uuid import uuid4

from app.domain.entities.notification import Notification
from app.domain.value_objects.notification_channel import (
    NotificationChannel,
)
from app.domain.value_objects.notification_status import (
    NotificationStatus,
)
from app.infrastructure.persistence.repositories.sqlalchemy_notification_repository import (
    SQLAlchemyNotificationRepository,
)


def test_add_and_get_notification(db_session):
    repository = SQLAlchemyNotificationRepository(db_session)

    notification = Notification(
        user_id=uuid4(),
        channel=NotificationChannel.EMAIL,
        recipient="integration@example.com",
        subject="Booking confirmed",
        message="Your booking has been confirmed.",
        event_type="BookingConfirmed",
        booking_id=uuid4(),
    )

    repository.add(notification)

    result = repository.get_by_id(notification.notification_id)

    assert result is not None
    assert result.notification_id == notification.notification_id
    assert result.user_id == notification.user_id
    assert result.channel == NotificationChannel.EMAIL
    assert result.recipient == "integration@example.com"
    assert result.subject == "Booking confirmed"
    assert result.message == "Your booking has been confirmed."
    assert result.status == NotificationStatus.PENDING
    assert result.event_type == "BookingConfirmed"
    assert result.booking_id == notification.booking_id


def test_get_notification_not_found(db_session):
    repository = SQLAlchemyNotificationRepository(db_session)

    result = repository.get_by_id(uuid4())

    assert result is None


def test_get_notifications_by_user_id(db_session):
    repository = SQLAlchemyNotificationRepository(db_session)

    user_id = uuid4()

    first = Notification(
        user_id=user_id,
        channel=NotificationChannel.EMAIL,
        recipient="user@example.com",
        subject="First notification",
        message="First message",
    )

    second = Notification(
        user_id=user_id,
        channel=NotificationChannel.IN_APP,
        recipient="user@example.com",
        subject="Second notification",
        message="Second message",
    )

    other_user_notification = Notification(
        user_id=uuid4(),
        channel=NotificationChannel.SMS,
        recipient="+49123456789",
        subject="Other notification",
        message="Other message",
    )

    repository.add(first)
    repository.add(second)
    repository.add(other_user_notification)

    result = repository.get_by_user_id(user_id)

    assert len(result) == 2

    result_ids = {
        item.notification_id
        for item in result
    }

    assert result_ids == {
        first.notification_id,
        second.notification_id,
    }


def test_update_notification_status(db_session):
    repository = SQLAlchemyNotificationRepository(db_session)

    notification = Notification(
        user_id=uuid4(),
        channel=NotificationChannel.EMAIL,
        recipient="user@example.com",
        subject="Payment successful",
        message="Your payment was successful.",
    )

    repository.add(notification)

    notification.mark_as_sent("provider-123")

    repository.update(notification)

    result = repository.get_by_id(notification.notification_id)

    assert result is not None
    assert result.status == NotificationStatus.SENT
    assert result.provider_message_id == "provider-123"
    assert result.sent_at is not None


def test_update_notification_to_failed(db_session):
    repository = SQLAlchemyNotificationRepository(db_session)

    notification = Notification(
        user_id=uuid4(),
        channel=NotificationChannel.EMAIL,
        recipient="user@example.com",
        subject="Notification",
        message="Message",
    )

    repository.add(notification)

    notification.mark_as_failed("SMTP server unavailable")

    repository.update(notification)

    result = repository.get_by_id(notification.notification_id)

    assert result.status == NotificationStatus.FAILED
    assert result.failure_reason == "SMTP server unavailable"


def test_update_notification_to_read(db_session):
    repository = SQLAlchemyNotificationRepository(db_session)

    notification = Notification(
        user_id=uuid4(),
        channel=NotificationChannel.IN_APP,
        recipient="user@example.com",
        subject="Booking confirmed",
        message="Your booking has been confirmed.",
    )

    repository.add(notification)

    notification.mark_as_sent("provider-123")
    notification.mark_as_read()

    repository.update(notification)

    result = repository.get_by_id(notification.notification_id)

    assert result.status == NotificationStatus.READ
    assert result.read_at is not None
    assert result.provider_message_id == "provider-123"


def test_get_notifications_by_user_id_empty(db_session):
    repository = SQLAlchemyNotificationRepository(db_session)

    result = repository.get_by_user_id(uuid4())

    assert result == []
