from uuid import UUID

from app.application.dto.mappers import booking_to_dto

from app.domain.repositories.booking_repository import (
    BookingRepository,
)

from app.domain.value_objects.user_id import UserId


class GetUserBookings:

    def __init__(self, repository: BookingRepository):
        self.repository = repository

    def execute(self, user_id: UUID):

        bookings = self.repository.get_by_user_id(
            UserId(user_id)
        )

        return [
            booking_to_dto(booking)
            for booking in bookings
        ]