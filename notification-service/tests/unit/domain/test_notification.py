
from datetime import timezone
from uuid import uuid4

import pytest

from app.domain.entities.notification import Notification
from app.domain.value_objects.notification_channel import (
    NotificationChannel,
)
from app.domain.value_objects.notification_status import (
    NotificationStatus,
)
from app.domain.exceptions.notification_exceptions import (
    InvalidNotificationStateError,
)


def test_notification_created_with_default_values(notification):
    assert notification.notification_id is not None
    assert notification.status == NotificationStatus.PENDING

    assert notification.event_type is None
    assert notification.booking_id is None

    assert notification.provider_message_id is None
    assert notification.failure_reason is None

    assert notification.sent_at is None
    assert notification.read_at is None


def test_notification_created_with_custom_values(user_id):
    booking_id = uuid4()

    notification = Notification(
        user_id=user_id,
        channel=NotificationChannel.EMAIL,
        recipient="test@example.com",
        subject="Payment successful",
        message="Your payment was successful.",
        event_type="PaymentSucceeded",
        booking_id=booking_id,
    )

    assert notification.user_id == user_id
    assert notification.channel == NotificationChannel.EMAIL
    assert notification.recipient == "test@example.com"
    assert notification.subject == "Payment successful"
    assert notification.event_type == "PaymentSucceeded"
    assert notification.booking_id == booking_id


@pytest.mark.parametrize(
    "recipient",
    ["", " ", "   "],
)
def test_notification_rejects_empty_recipient(user_id, recipient):
    with pytest.raises(ValueError, match="Recipient cannot be empty"):
        Notification(
            user_id=user_id,
            channel=NotificationChannel.EMAIL,
            recipient=recipient,
            subject="Subject",
            message="Message",
        )


@pytest.mark.parametrize(
    "subject",
    ["", " ", "   "],
)
def test_notification_rejects_empty_subject(user_id, subject):
    with pytest.raises(ValueError, match="Subject cannot be empty"):
        Notification(
            user_id=user_id,
            channel=NotificationChannel.EMAIL,
            recipient="test@example.com",
            subject=subject,
            message="Message",
        )


@pytest.mark.parametrize(
    "message",
    ["", " ", "   "],
)
def test_notification_rejects_empty_message(user_id, message):
    with pytest.raises(ValueError, match="Message cannot be empty"):
        Notification(
            user_id=user_id,
            channel=NotificationChannel.EMAIL,
            recipient="test@example.com",
            subject="Subject",
            message=message,
        )


def test_notification_mark_as_sent(notification):
    provider_message_id = "provider-123"

    notification.mark_as_sent(provider_message_id)

    assert notification.status == NotificationStatus.SENT
    assert notification.provider_message_id == provider_message_id
    assert notification.sent_at is not None
    assert notification.sent_at.tzinfo is not None


def test_notification_cannot_be_sent_twice(notification):
    notification.mark_as_sent("provider-123")

    with pytest.raises(InvalidNotificationStateError):
        notification.mark_as_sent("provider-456")


def test_notification_mark_as_failed(notification):
    reason = "SMTP server unavailable"

    notification.mark_as_failed(reason)

    assert notification.status == NotificationStatus.FAILED
    assert notification.failure_reason == reason


def test_notification_cannot_be_failed_after_sending(notification):
    notification.mark_as_sent("provider-123")

    with pytest.raises(InvalidNotificationStateError):
        notification.mark_as_failed("Delivery failed")


def test_notification_cannot_be_sent_after_failure(notification):
    notification.mark_as_failed("Provider error")

    with pytest.raises(InvalidNotificationStateError):
        notification.mark_as_sent("provider-123")


def test_in_app_notification_mark_as_read(notification):
    notification.mark_as_sent("provider-123")

    notification.mark_as_read()

    assert notification.status == NotificationStatus.READ
    assert notification.read_at is not None
    assert notification.read_at.tzinfo is not None


def test_email_notification_cannot_be_marked_as_read(user_id):
    notification = Notification(
        user_id=user_id,
        channel=NotificationChannel.EMAIL,
        recipient="user@example.com",
        subject="Subject",
        message="Message",
    )

    notification.mark_as_sent("provider-123")

    with pytest.raises(
        InvalidNotificationStateError,
        match="Only in-app notifications can be marked as read",
    ):
        notification.mark_as_read()


def test_sms_notification_cannot_be_marked_as_read(user_id):
    notification = Notification(
        user_id=user_id,
        channel=NotificationChannel.SMS,
        recipient="+49123456789",
        subject="Subject",
        message="Message",
    )

    notification.mark_as_sent("provider-123")

    with pytest.raises(InvalidNotificationStateError):
        notification.mark_as_read()


def test_pending_notification_cannot_be_marked_as_read(notification):
    with pytest.raises(
        InvalidNotificationStateError,
        match="Only sent notifications can be marked as read",
    ):
        notification.mark_as_read()


def test_failed_notification_cannot_be_marked_as_read(notification):
    notification.mark_as_failed("Delivery error")

    with pytest.raises(InvalidNotificationStateError):
        notification.mark_as_read()


def test_notification_created_at_is_timezone_aware(notification):
    assert notification.created_at.tzinfo is not None
    assert notification.created_at.utcoffset() is not None
