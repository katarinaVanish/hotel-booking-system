from uuid import UUID

from app.domain.repositories.room_repository import RoomRepository


class DeactivateRoom:

    def __init__(self, repository: RoomRepository):
        self.repository = repository

    def execute(self, room_id: UUID):

        room = self.repository.get_by_id(room_id)

        if room is None:
            raise ValueError("Room not found")

        room.deactivate()

        self.repository.update(room)

        return room