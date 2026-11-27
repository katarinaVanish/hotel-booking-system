from uuid import UUID

from app.domain.repositories.room_type_repository import RoomTypeRepository


class UpdateRoomType:

    def __init__(self, repository: RoomTypeRepository):
        self.repository = repository

    def execute(
        self,
        room_type_id: UUID,
        name: str,
        description: str,
        max_guests: int,
    ):

        room_type = self.repository.get_by_id(room_type_id)

        if room_type is None:
            raise ValueError("Room type not found")

        room_type.update(
            name=name,
            description=description,
            max_guests=max_guests,
        )

        self.repository.update(room_type)

        return room_type