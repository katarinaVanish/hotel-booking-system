from uuid import UUID

from app.domain.entities.hotel import Hotel
from app.domain.repositories.hotel_repository import HotelRepository


class UpdateHotel:

    def __init__(self, repository: HotelRepository):
        self.repository = repository

    def execute(
        self,
        hotel_id: UUID,
        name: str,
        description: str,
        address: str,
        city: str,
        country: str,
        star_rating: int,
    ) -> Hotel:

        hotel = self.repository.get_by_id(hotel_id)

        if hotel is None:
            raise ValueError("Hotel not found")

        hotel.update(
            name=name,
            description=description,
            address=address,
            city=city,
            country=country,
            star_rating=star_rating,
        )

        if not self.repository.update(hotel):
            raise ValueError("Hotel could not be updated")

        return hotel
