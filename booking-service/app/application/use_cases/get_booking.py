from uuid import UUID

from app.application.dto.mappers import booking_to_dto

from app.domain.repositories.booking_repository import (
    BookingRepository,
)

from app.domain.value_objects.booking_id import BookingId

from app.domain.exceptions.booking_exceptions import (
    BookingNotFoundError,
)


class GetBooking:

    def __init__(self, repository: BookingRepository):
        self.repository = repository

    def execute(self, booking_id: UUID):

        booking = self.repository.get_by_id(
            BookingId(booking_id)
        )

        if booking is None:
            raise BookingNotFoundError(
                "Booking not found"
            )

        return booking_to_dto(booking)