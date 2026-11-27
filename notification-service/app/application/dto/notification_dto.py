from dataclasses import dataclass
from datetime import datetime
from uuid import UUID

from app.domain.value_objects.notification_channel import (
    NotificationChannel,
)

from app.domain.value_objects.notification_status import (
    NotificationStatus,
)


@dataclass(frozen=True)
class CreateNotificationDTO:
    user_id: UUID
    channel: NotificationChannel
    recipient: str
    subject: str
    message: str

    event_type: str | None = None
    booking_id: UUID | None = None


@dataclass(frozen=True)
class NotificationDTO:
    notification_id: UUID
    user_id: UUID

    channel: NotificationChannel
    recipient: str
    subject: str
    message: str

    status: NotificationStatus

    event_type: str | None
    booking_id: UUID | None

    provider_message_id: str | None
    failure_reason: str | None

    created_at: datetime
    sent_at: datetime | None
    read_at: datetime | None


@dataclass(frozen=True)
class NotificationDeliveryResultDTO:
    provider_message_id: str