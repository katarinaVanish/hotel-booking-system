
from uuid import UUID

from app.domain.entities.hotel import Hotel
from app.domain.repositories.hotel_repository import HotelRepository


class InMemoryHotelRepository(HotelRepository):

    def __init__(self) -> None:
        self.hotels: dict[UUID, Hotel] = {}

    def add(self, hotel: Hotel) -> None:
        if hotel.id in self.hotels:
            raise ValueError("Hotel with this ID already exists")

        self.hotels[hotel.id] = hotel

    def get_all(self) -> list[Hotel]:
        return list(self.hotels.values())

    def get_by_id(self, hotel_id: UUID) -> Hotel | None:
        return self.hotels.get(hotel_id)

    def update(self, hotel: Hotel) -> bool:
        if hotel.id not in self.hotels:
            return False

        self.hotels[hotel.id] = hotel
        return True

    def delete(self, hotel_id: UUID) -> bool:
        if hotel_id not in self.hotels:
            return False

        del self.hotels[hotel_id]
        return True
