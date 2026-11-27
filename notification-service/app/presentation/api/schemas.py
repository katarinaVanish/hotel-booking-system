from datetime import datetime
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field

from app.domain.value_objects.notification_channel import (
    NotificationChannel,
)

from app.domain.value_objects.notification_status import (
    NotificationStatus,
)


class CreateNotificationRequest(BaseModel):
    user_id: UUID

    channel: NotificationChannel

    recipient: str = Field(min_length=1, max_length=255)
    subject: str = Field(min_length=1, max_length=255)
    message: str = Field(min_length=1)

    event_type: str | None = Field(default=None, max_length=100)
    booking_id: UUID | None = None


class NotificationResponse(BaseModel):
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

    model_config = ConfigDict(from_attributes=True)