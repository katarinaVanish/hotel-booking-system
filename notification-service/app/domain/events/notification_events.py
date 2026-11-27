from dataclasses import dataclass
from datetime import datetime, timezone
from uuid import UUID, uuid4


@dataclass(frozen=True)
class DomainEvent:
    event_id: UUID
    occurred_at: datetime


@dataclass(frozen=True)
class NotificationCreated(DomainEvent):
    notification_id: UUID
    user_id: UUID
    channel: str


@dataclass(frozen=True)
class NotificationSent(DomainEvent):
    notification_id: UUID
    user_id: UUID


@dataclass(frozen=True)
class NotificationFailed(DomainEvent):
    notification_id: UUID
    user_id: UUID
    reason: str


@dataclass(frozen=True)
class NotificationRead(DomainEvent):
    notification_id: UUID
    user_id: UUID


def create_event(event_class, **kwargs):
    return event_class(
        event_id=uuid4(),
        occurred_at=datetime.now(timezone.utc),
        **kwargs,
    )