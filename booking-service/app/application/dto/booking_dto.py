from dataclasses import dataclass
from datetime import date, datetime
from decimal import Decimal
from uuid import UUID

from app.domain.value_objects.booking_status import BookingStatus


@dataclass(frozen=True)
class GuestInputDTO:
    full_name: str
    email: str
    phone: str | None = None


@dataclass(frozen=True)
class GuestDTO:
    guest_id: UUID
    full_name: str
    email: str
    phone: str | None


@dataclass(frozen=True)
class CreateBookingDTO:
    user_id: UUID
    room_id: UUID
    check_in: date
    check_out: date
    total_price: Decimal
    currency: str
    guests: list[GuestInputDTO]


@dataclass(frozen=True)
class BookingDTO:
    booking_id: UUID
    user_id: UUID
    room_id: UUID
    availability_reservation_id: UUID
    check_in: date
    check_out: date
    nights: int
    total_price: Decimal
    currency: str
    status: BookingStatus
    payment_id: UUID | None
    guests: list[GuestDTO]
    created_at: datetime
    updated_at: datetime