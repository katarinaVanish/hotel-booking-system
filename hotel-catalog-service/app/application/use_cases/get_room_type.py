from uuid import UUID

from app.domain.repositories.room_type_repository import RoomTypeRepository


class GetRoomType:

    def __init__(self, repository: RoomTypeRepository):
        self.repository = repository

    def execute(self, room_type_id: UUID):
        room_type = self.repository.get_by_id(room_type_id)

        if room_type is None:
            raise ValueError("Room type not found")

        return room_type