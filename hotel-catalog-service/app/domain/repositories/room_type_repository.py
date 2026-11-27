from abc import ABC, abstractmethod
from uuid import UUID

from app.domain.entities.room_type import RoomType


class RoomTypeRepository(ABC):

    @abstractmethod
    def add(self, room_type: RoomType) -> None:
        pass

    @abstractmethod
    def get_all(self) -> list[RoomType]:
        pass

    @abstractmethod
    def get_by_id(self, room_type_id: UUID) -> RoomType | None:
        pass

    @abstractmethod
    def update(self, room_type: RoomType) -> bool:
        pass