
from abc import ABC, abstractmethod
from uuid import UUID

from app.domain.entities.hotel import Hotel


class HotelRepository(ABC):

    @abstractmethod
    def add(self, hotel: Hotel) -> None:
        pass

    @abstractmethod
    def get_all(self) -> list[Hotel]:
        pass

    @abstractmethod
    def get_by_id(self, hotel_id: UUID) -> Hotel | None:
        pass

    @abstractmethod
    def update(self, hotel: Hotel) -> bool:
        pass

    @abstractmethod
    def delete(self, hotel_id: UUID) -> bool:
        pass
