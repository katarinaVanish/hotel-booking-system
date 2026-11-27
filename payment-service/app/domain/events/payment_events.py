from dataclasses import dataclass
from datetime import datetime, timezone
from uuid import UUID, uuid4


@dataclass(frozen=True)
class DomainEvent:
    event_id: UUID
    occurred_at: datetime


@dataclass(frozen=True)
class PaymentSucceeded(DomainEvent):
    payment_id: UUID
    booking_id: UUID
    user_id: UUID
    amount: str
    currency: str


@dataclass(frozen=True)
class PaymentFailed(DomainEvent):
    payment_id: UUID
    booking_id: UUID
    reason: str


@dataclass(frozen=True)
class PaymentRefunded(DomainEvent):
    payment_id: UUID
    booking_id: UUID
    refund_id: UUID


def create_event(event_class, **kwargs):
    return event_class(
        event_id=uuid4(),
        occurred_at=datetime.now(timezone.utc),
        **kwargs,
    )