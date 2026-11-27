from app.domain.repositories.room_type_repository import RoomTypeRepository


class GetRoomTypes:

    def __init__(self, repository: RoomTypeRepository):
        self.repository = repository

    def execute(self):
        return self.repository.get_all()