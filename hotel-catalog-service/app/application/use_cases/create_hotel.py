
from app.domain.entities.hotel import Hotel
from app.domain.repositories.hotel_repository import HotelRepository


class CreateHotel:

    def __init__(self, repository: HotelRepository):
        self.repository = repository

    def execute(
        self,
        name: str,
        description: str,
        address: str,
        city: str,
        country: str,
        star_rating: int,
    ) -> Hotel:

        hotel = Hotel(
            name=name,
            description=description,
            address=address,
            city=city,
            country=country,
            star_rating=star_rating,
        )

        self.repository.add(hotel)

        return hotel
