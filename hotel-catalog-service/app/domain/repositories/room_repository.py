from abc import ABC, abstractmethod
from uuid import UUID

from app.domain.entities.room import Room


class RoomRepository(ABC):

    @abstractmethod
    def add(self, room: Room) -> None:
        pass

    @abstractmethod
    def get_all(self) -> list[Room]:
        pass

    @abstractmethod
    def get_by_id(self, room_id: UUID) -> Room | None:
        pass

    @abstractmethod
    def update(self, room: Room) -> bool:
        pass

    @abstractmethod
    def delete(self, room_id: UUID) -> bool:
        pass