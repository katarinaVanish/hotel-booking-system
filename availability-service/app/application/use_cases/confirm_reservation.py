from uuid import UUID

from app.application.dto.availability_dto import ReservationResult

from app.domain.exceptions.availability_exceptions import (
    ReservationNotFoundError,
)

from app.domain.repositories.room_availability_repository import (
    RoomAvailabilityRepository,
)

from app.domain.value_objects.reservation_id import ReservationId


class ConfirmReservation:

    def __init__(
        self,
        repository: RoomAvailabilityRepository,
    ):
        self.repository = repository

    def execute(
        self,
        reservation_id: UUID,
    ) -> ReservationResult:

        reservation = self.repository.get_by_reservation_id(
            ReservationId(reservation_id)
        )

        if reservation is None:
            raise ReservationNotFoundError(
                "Reservation not found"
            )

        reservation.confirm()

        self.repository.update(reservation)

        return ReservationResult(
            reservation_id=reservation.reservation_id.value,
            room_id=reservation.room_id.value,
            start_date=reservation.date_range.start_date,
            end_date=reservation.date_range.end_date,
            status=reservation.status,
            expires_at=reservation.expires_at,
        )