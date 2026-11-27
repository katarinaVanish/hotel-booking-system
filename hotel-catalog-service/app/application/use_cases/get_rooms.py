from app.domain.repositories.room_repository import RoomRepository


class GetRooms:

    def __init__(self, repository: RoomRepository):
        self.repository = repository

    def execute(self):
        return self.repository.get_all()