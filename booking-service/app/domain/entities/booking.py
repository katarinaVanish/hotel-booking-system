from dataclasses import dataclass, field
from datetime import datetime, timezone
from uuid import UUID

from app.domain.entities.guest import Guest
from app.domain.entities.cancellation_info import CancellationInfo

from app.domain.exceptions.booking_exceptions import (
    InvalidBookingStateError,
    PaymentRequiredError,
)

from app.domain.value_objects.booking_id import BookingId
from app.domain.value_objects.user_id import UserId
from app.domain.value_objects.room_id import RoomId
from app.domain.value_objects.stay_period import StayPeriod
from app.domain.value_objects.money import Money
from app.domain.value_objects.booking_status import BookingStatus


@dataclass
class Booking:
    user_id: UserId
    room_id: RoomId
    stay_period: StayPeriod
    total_price: Money
    guests: list[Guest]
    availability_reservation_id: UUID

    booking_id: BookingId = field(
        default_factory=BookingId.generate
    )

    status: BookingStatus = BookingStatus.PENDING

    payment_id: UUID | None = None

    cancellation_info: CancellationInfo | None = None

    created_at: datetime = field(
        default_factory=lambda: datetime.now(timezone.utc)
    )

    updated_at: datetime = field(
        default_factory=lambda: datetime.now(timezone.utc)
    )

    def __post_init__(self):
        if not self.guests:
            raise ValueError("Booking must contain at least one guest")

        if self.created_at.tzinfo is None:
            raise ValueError("created_at must be timezone-aware")

        if self.updated_at.tzinfo is None:
            raise ValueError("updated_at must be timezone-aware")

    def start_payment(self) -> None:
        if self.status != BookingStatus.PENDING:
            raise InvalidBookingStateError(
                "Only PENDING bookings can start payment"
            )

        self.status = BookingStatus.AWAITING_PAYMENT
        self.updated_at = datetime.now(timezone.utc)

    def confirm(self, payment_id: UUID) -> None:
        if self.status != BookingStatus.AWAITING_PAYMENT:
            raise InvalidBookingStateError(
                "Only AWAITING_PAYMENT bookings can be confirmed"
            )

        if not isinstance(payment_id, UUID):
            raise PaymentRequiredError(
                "A valid payment ID is required"
            )

        self.payment_id = payment_id
        self.status = BookingStatus.CONFIRMED
        self.updated_at = datetime.now(timezone.utc)

    def cancel(self, cancellation_info: CancellationInfo) -> None:
        if self.status not in {
            BookingStatus.PENDING,
            BookingStatus.AWAITING_PAYMENT,
            BookingStatus.CONFIRMED,
        }:
            raise InvalidBookingStateError(
                "This booking cannot be cancelled"
            )

        if (
            self.status == BookingStatus.CONFIRMED
            and cancellation_info.refund_id is None
        ):
            raise PaymentRequiredError(
                "A refund is required to cancel a confirmed booking"
            )

        self.cancellation_info = cancellation_info
        self.status = BookingStatus.CANCELLED
        self.updated_at = datetime.now(timezone.utc)

    def complete(self) -> None:
        if self.status != BookingStatus.CONFIRMED:
            raise InvalidBookingStateError(
                "Only CONFIRMED bookings can be completed"
            )

        self.status = BookingStatus.COMPLETED
        self.updated_at = datetime.now(timezone.utc)