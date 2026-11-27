from uuid import UUID

from app.domain.repositories.room_repository import RoomRepository


class UpdateRoom:

    def __init__(self, repository: RoomRepository):
        self.repository = repository

    def execute(
        self,
        room_id: UUID,
        room_type_id: UUID,
        room_number: str,
        floor: int,
    ):

        room = self.repository.get_by_id(room_id)

        if room is None:
            raise ValueError("Room not found")

        room.update(
            room_type_id=room_type_id,
            room_number=room_number,
            floor=floor,
        )

        self.repository.update(room)

        return room