from uuid import UUID

from app.domain.entities.hotel import Hotel
from app.domain.repositories.hotel_repository import HotelRepository


class GetHotel:

    def __init__(self, repository: HotelRepository):
        self.repository = repository

    def execute(self, hotel_id: UUID) -> Hotel:

        hotel = self.repository.get_by_id(hotel_id)

        if hotel is None:
            raise ValueError("Hotel not found")

        return hotel
