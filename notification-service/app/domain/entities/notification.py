from dataclasses import dataclass, field
from datetime import datetime, timezone
from uuid import UUID, uuid4

from app.domain.value_objects.notification_channel import (
    NotificationChannel,
)

from app.domain.value_objects.notification_status import (
    NotificationStatus,
)

from app.domain.exceptions.notification_exceptions import (
    InvalidNotificationStateError,
)


@dataclass
class Notification:
    user_id: UUID
    channel: NotificationChannel
    recipient: str
    subject: str
    message: str

    notification_id: UUID = field(default_factory=uuid4)

    status: NotificationStatus = NotificationStatus.PENDING

    event_type: str | None = None
    booking_id: UUID | None = None

    provider_message_id: str | None = None
    failure_reason: str | None = None

    created_at: datetime = field(
        default_factory=lambda: datetime.now(timezone.utc)
    )

    sent_at: datetime | None = None
    read_at: datetime | None = None

    def __post_init__(self):
        if not self.recipient.strip():
            raise ValueError("Recipient cannot be empty")

        if not self.subject.strip():
            raise ValueError("Subject cannot be empty")

        if not self.message.strip():
            raise ValueError("Message cannot be empty")

    def mark_as_sent(self, provider_message_id: str):
        if self.status != NotificationStatus.PENDING:
            raise InvalidNotificationStateError(
                "Only pending notifications can be sent"
            )

        self.status = NotificationStatus.SENT
        self.provider_message_id = provider_message_id
        self.sent_at = datetime.now(timezone.utc)

    def mark_as_failed(self, reason: str):
        if self.status != NotificationStatus.PENDING:
            raise InvalidNotificationStateError(
                "Only pending notifications can be marked as failed"
            )

        self.status = NotificationStatus.FAILED
        self.failure_reason = reason

    def mark_as_read(self):
        if self.channel != NotificationChannel.IN_APP:
            raise InvalidNotificationStateError(
                "Only in-app notifications can be marked as read"
            )

        if self.status != NotificationStatus.SENT:
            raise InvalidNotificationStateError(
                "Only sent notifications can be marked as read"
            )

        self.status = NotificationStatus.READ
        self.read_at = datetime.now(timezone.utc)