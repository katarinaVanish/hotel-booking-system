from dataclasses import dataclass
from datetime import date, datetime, timezone
from uuid import UUID, uuid4

from app.domain.value_objects.booking_id import BookingId
from app.domain.value_objects.user_id import UserId
from app.domain.value_objects.room_id import RoomId


@dataclass(frozen=True)
class DomainEvent:
    event_id: UUID
    occurred_at: datetime


@dataclass(frozen=True)
class BookingCreated(DomainEvent):
    booking_id: BookingId
    user_id: UserId
    room_id: RoomId


@dataclass(frozen=True)
class BookingPaymentStarted(DomainEvent):
    booking_id: BookingId


@dataclass(frozen=True)
class BookingConfirmed(DomainEvent):
    booking_id: BookingId
    payment_id: UUID


@dataclass(frozen=True)
class BookingCancelled(DomainEvent):
    booking_id: BookingId
    reason: str
    refund_id: UUID | None


@dataclass(frozen=True)
class BookingCompleted(DomainEvent):
    booking_id: BookingId


@dataclass(frozen=True)
class BookingDatesChanged(DomainEvent):
    booking_id: BookingId
    old_check_in: date
    old_check_out: date
    new_check_in: date
    new_check_out: date


def create_event(event_class, **kwargs):
    return event_class(
        event_id=uuid4(),
        occurred_at=datetime.now(timezone.utc),
        **kwargs,
    )