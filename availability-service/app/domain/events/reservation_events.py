from dataclasses import dataclass
from datetime import datetime, timezone
from uuid import UUID, uuid4

from app.domain.value_objects.reservation_id import ReservationId
from app.domain.value_objects.room_id import RoomId


@dataclass(frozen=True)
class DomainEvent:
    event_id: UUID
    occurred_at: datetime


@dataclass(frozen=True)
class RoomReserved(DomainEvent):
    reservation_id: ReservationId
    room_id: RoomId


@dataclass(frozen=True)
class ReservationConfirmed(DomainEvent):
    reservation_id: ReservationId
    room_id: RoomId


@dataclass(frozen=True)
class ReservationReleased(DomainEvent):
    reservation_id: ReservationId
    room_id: RoomId


@dataclass(frozen=True)
class ReservationExpired(DomainEvent):
    reservation_id: ReservationId
    room_id: RoomId


def create_event(event_class, **kwargs):
    return event_class(
        event_id=uuid4(),
        occurred_at=datetime.now(timezone.utc),
        **kwargs
    )