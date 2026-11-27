from uuid import UUID

from app.domain.repositories.hotel_repository import HotelRepository


class DeleteHotel:

    def __init__(self, repository: HotelRepository):
        self.repository = repository

    def execute(self, hotel_id: UUID) -> None:

        deleted = self.repository.delete(hotel_id)

        if not deleted:
            raise ValueError("Hotel not found")
