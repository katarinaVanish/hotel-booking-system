from dataclasses import dataclass
from datetime import datetime, timezone
from uuid import UUID, uuid4


@dataclass(frozen=True)
class DomainEvent:
    event_id: UUID
    occurred_at: datetime


@dataclass(frozen=True)
class UserRegistered(DomainEvent):
    user_id: UUID
    email: str


@dataclass(frozen=True)
class UserAuthenticated(DomainEvent):
    user_id: UUID


@dataclass(frozen=True)
class UserRoleChanged(DomainEvent):
    user_id: UUID
    new_role: str


@dataclass(frozen=True)
class UserBlocked(DomainEvent):
    user_id: UUID


@dataclass(frozen=True)
class UserUnblocked(DomainEvent):
    user_id: UUID


def create_event(event_class, **kwargs):
    return event_class(
        event_id=uuid4(),
        occurred_at=datetime.now(timezone.utc),
        **kwargs
    )