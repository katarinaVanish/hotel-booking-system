from app.domain.entities.room_type import RoomType
from app.domain.repositories.room_type_repository import RoomTypeRepository


class CreateRoomType:

    def __init__(self, repository: RoomTypeRepository):
        self.repository = repository

    def execute(
        self,
        name: str,
        description: str,
        max_guests: int,
    ) -> RoomType:

        room_type = RoomType(
            name=name,
            description=description,
            max_guests=max_guests,
        )

        self.repository.add(room_type)

        return room_type