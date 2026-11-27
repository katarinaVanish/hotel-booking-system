from app.domain.entities.hotel import Hotel
from app.domain.repositories.hotel_repository import HotelRepository


class GetHotels:

    def __init__(self, repository: HotelRepository):
        self.repository = repository

    def execute(self) -> list[Hotel]:
        return self.repository.get_all()
