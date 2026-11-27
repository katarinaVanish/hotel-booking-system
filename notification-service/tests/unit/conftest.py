
import pytest
from unittest.mock import MagicMock
from uuid import uuid4

from app.domain.entities.notification import Notification
from app.domain.value_objects.notification_channel import (
    NotificationChannel,
)
from app.application.dto.notification_dto import (
    CreateNotificationDTO,
    NotificationDeliveryResultDTO,
)


@pytest.fixture
def user_id():
    return uuid4()


@pytest.fixture
def notification(user_id):
    return Notification(
        user_id=user_id,
        channel=NotificationChannel.IN_APP,
        recipient="user@example.com",
        subject="Booking confirmed",
        message="Your booking has been confirmed.",
    )


@pytest.fixture
def create_notification_dto(user_id):
    return CreateNotificationDTO(
        user_id=user_id,
        channel=NotificationChannel.EMAIL,
        recipient="user@example.com",
        subject="Booking confirmed",
        message="Your booking has been confirmed.",
        event_type="BookingConfirmed",
        booking_id=uuid4(),
    )


@pytest.fixture
def repository():
    mock = MagicMock()
    mock.get_by_id.return_value = None
    mock.get_by_user_id.return_value = []
    return mock


@pytest.fixture
def notification_sender():
    mock = MagicMock()
    mock.send.return_value = NotificationDeliveryResultDTO(
        provider_message_id="provider-123"
    )
    return mock


@pytest.fixture
def event_publisher():
    return MagicMock()
