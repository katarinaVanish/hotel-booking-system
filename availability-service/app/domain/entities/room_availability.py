from dataclasses import dataclass, field
from datetime import datetime, timezone

from app.domain.value_objects.room_id import RoomId
from app.domain.value_objects.reservation_id import ReservationId
from app.domain.value_objects.date_range import DateRange
from app.domain.value_objects.availability_status import AvailabilityStatus

from app.domain.exceptions.availability_exceptions import (
    ReservationExpiredError,
    InvalidReservationStateError
)


@dataclass
class RoomAvailability:
    room_id: RoomId
    date_range: DateRange
    expires_at: datetime

    reservation_id: ReservationId = field(
        default_factory=ReservationId.generate
    )

    status: AvailabilityStatus = AvailabilityStatus.RESERVED

    created_at: datetime = field(
        default_factory=lambda: datetime.now(timezone.utc)
    )

    updated_at: datetime = field(
        default_factory=lambda: datetime.now(timezone.utc)
    )

    def __post_init__(self):
        if self.expires_at.tzinfo is None:
            raise ValueError("expires_at must be timezone-aware")

        if self.created_at.tzinfo is None:
            raise ValueError("created_at must be timezone-aware")

        if self.updated_at.tzinfo is None:
            raise ValueError("updated_at must be timezone-aware")

        if self.expires_at <= self.created_at:
            raise ValueError(
                "expires_at must be later than created_at"
            )

        """
        if self.status != AvailabilityStatus.RESERVED:
            raise ValueError(
                "A new reservation must have RESERVED status"
            )
        """

    @property
    def occupies_room(self) -> bool:
        return self.status.occupies_room

    def is_expired(self, current_time: datetime | None = None) -> bool:
        current_time = current_time or datetime.now(timezone.utc)

        return (
            self.status == AvailabilityStatus.RESERVED
            and current_time >= self.expires_at
        )

    def confirm(self, current_time: datetime | None = None) -> None:
        current_time = current_time or datetime.now(timezone.utc)

        if self.status == AvailabilityStatus.CONFIRMED:
            raise InvalidReservationStateError(
                "Reservation is already confirmed"
            )

        if self.status != AvailabilityStatus.RESERVED:
            raise InvalidReservationStateError(
                "Only RESERVED reservations can be confirmed"
            )

        if self.is_expired(current_time):
            raise ReservationExpiredError(
                "Reservation has expired"
            )

        self.status = AvailabilityStatus.CONFIRMED
        self.updated_at = current_time

    def release(self, current_time: datetime | None = None) -> None:
        current_time = current_time or datetime.now(timezone.utc)

        if not self.occupies_room:
            raise InvalidReservationStateError(
                "Reservation is not active"
            )

        self.status = AvailabilityStatus.RELEASED
        self.updated_at = current_time

    def expire(self, current_time: datetime | None = None) -> None:
        current_time = current_time or datetime.now(timezone.utc)

        if self.status != AvailabilityStatus.RESERVED:
            raise InvalidReservationStateError(
                "Only RESERVED reservations can expire"
            )

        if not self.is_expired(current_time):
            raise InvalidReservationStateError(
                "Reservation expiration time has not been reached"
            )

        self.status = AvailabilityStatus.EXPIRED
        self.updated_at = current_time