from app.application.dto.availability_dto import (
    AvailabilityCheckResult,
)

from app.domain.repositories.room_availability_repository import (
    RoomAvailabilityRepository,
)

from app.domain.value_objects.date_range import DateRange
from app.domain.value_objects.room_id import RoomId


class CheckRoomAvailability:

    def __init__(
        self,
        repository: RoomAvailabilityRepository,
    ):
        self.repository = repository

    def execute(
        self,
        room_id: RoomId,
        date_range: DateRange,
    ) -> AvailabilityCheckResult:

        overlapping_reservations = (
            self.repository.find_active_overlapping(
                room_id=room_id,
                date_range=date_range,
            )
        )

        is_available = len(overlapping_reservations) == 0

        return AvailabilityCheckResult(
            room_id=room_id.value,
            start_date=date_range.start_date,
            end_date=date_range.end_date,
            is_available=is_available,
        )