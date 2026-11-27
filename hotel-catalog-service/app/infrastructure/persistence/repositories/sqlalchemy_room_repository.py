from uuid import UUID

from sqlalchemy.orm import Session

from app.domain.entities.room import Room
from app.domain.repositories.room_repository import RoomRepository
from app.infrastructure.persistence.room_model import RoomModel


class SQLAlchemyRoomRepository(RoomRepository):

    def __init__(self, session: Session):
        self.session = session

    @staticmethod
    def _to_domain(model: RoomModel) -> Room:
        return Room(
            id=model.id,
            hotel_id=model.hotel_id,
            room_type_id=model.room_type_id,
            room_number=model.room_number,
            floor=model.floor,
            is_active=model.is_active,
        )

    def add(self, room: Room) -> None:
        model = RoomModel(
            id=room.id,
            hotel_id=room.hotel_id,
            room_type_id=room.room_type_id,
            room_number=room.room_number,
            floor=room.floor,
            is_active=room.is_active,
        )

        try:
            self.session.add(model)
            self.session.commit()
        except Exception:
            self.session.rollback()
            raise

    def get_all(self) -> list[Room]:
        models = self.session.query(RoomModel).all()

        return [
            self._to_domain(model)
            for model in models
        ]

    def get_by_id(
        self,
        room_id: UUID,
    ) -> Room | None:

        model = self.session.get(
            RoomModel,
            room_id,
        )

        if model is None:
            return None

        return self._to_domain(model)

    def update(self, room: Room) -> bool:
        model = self.session.get(
            RoomModel,
            room.id,
        )

        if model is None:
            return False

        model.room_type_id = room.room_type_id
        model.room_number = room.room_number
        model.floor = room.floor
        model.is_active = room.is_active

        try:
            self.session.commit()
            return True
        except Exception:
            self.session.rollback()
            raise

    def delete(self, room_id: UUID) -> bool:
        model = self.session.get(
            RoomModel,
            room_id,
        )

        if model is None:
            return False

        try:
            self.session.delete(model)
            self.session.commit()
            return True
        except Exception:
            self.session.rollback()
            raise