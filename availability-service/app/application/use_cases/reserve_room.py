from datetime import datetime, timedelta, timezone

from app.application.dto.availability_dto import ReservationResult

from app.domain.entities.room_availability import RoomAvailability

from app.domain.exceptions.availability_exceptions import (
    RoomNotAvailableError,
)

from app.domain.repositories.room_availability_repository import (
    RoomAvailabilityRepository,
)

from app.domain.value_objects.date_range import DateRange
from app.domain.value_objects.room_id import RoomId


class ReserveRoom:
    def __init__(
        self,
        repository: RoomAvailabilityRepository,
        ttl_minutes: int = 15,
    ):
        if ttl_minutes <= 0:
            raise ValueError("ttl_minutes must be positive")

        self.repository = repository
        self.ttl_minutes = ttl_minutes

    def execute(
        self,
        room_id: RoomId,
        date_range: DateRange,
    ) -> ReservationResult:

        overlapping_reservations = (
            self.repository.find_active_overlapping(
                room_id=room_id,
                date_range=date_range,
            )
        )

        if overlapping_reservations:
            raise RoomNotAvailableError(
                "Room is not available for the selected dates"
            )

        current_time = datetime.now(timezone.utc)

        expires_at = current_time + timedelta(
            minutes=self.ttl_minutes
        )

        reservation = RoomAvailability(
            room_id=room_id,
            date_range=date_range,
            expires_at=expires_at,
        )

        self.repository.add(reservation)

        return ReservationResult(
            reservation_id=reservation.reservation_id.value,
            room_id=reservation.room_id.value,
            start_date=reservation.date_range.start_date,
            end_date=reservation.date_range.end_date,
            status=reservation.status,
            expires_at=reservation.expires_at,
        )