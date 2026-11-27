from uuid import UUID

from app.domain.entities.room import Room
from app.domain.repositories.room_repository import RoomRepository


class CreateRoom:

    def __init__(self, repository: RoomRepository):
        self.repository = repository

    def execute(
        self,
        hotel_id: UUID,
        room_type_id: UUID,
        room_number: str,
        floor: int,
    ) -> Room:

        room = Room(
            hotel_id=hotel_id,
            room_type_id=room_type_id,
            room_number=room_number,
            floor=floor,
        )

        self.repository.add(room)

        return room