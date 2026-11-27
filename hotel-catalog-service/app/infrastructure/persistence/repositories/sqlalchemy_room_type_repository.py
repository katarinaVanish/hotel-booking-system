from uuid import UUID

from sqlalchemy.orm import Session

from app.domain.entities.room_type import RoomType
from app.domain.repositories.room_type_repository import RoomTypeRepository
from app.infrastructure.persistence.room_type_model import RoomTypeModel


class SQLAlchemyRoomTypeRepository(RoomTypeRepository):

    def __init__(self, session: Session):
        self.session = session

    @staticmethod
    def _to_domain(model: RoomTypeModel) -> RoomType:
        return RoomType(
            id=model.id,
            name=model.name,
            description=model.description,
            max_guests=model.max_guests,
        )

    def add(self, room_type: RoomType) -> None:
        model = RoomTypeModel(
            id=room_type.id,
            name=room_type.name,
            description=room_type.description,
            max_guests=room_type.max_guests,
        )

        try:
            self.session.add(model)
            self.session.commit()
        except Exception:
            self.session.rollback()
            raise

    def get_all(self) -> list[RoomType]:
        models = self.session.query(RoomTypeModel).all()

        return [
            self._to_domain(model)
            for model in models
        ]

    def get_by_id(
        self,
        room_type_id: UUID,
    ) -> RoomType | None:

        model = self.session.get(
            RoomTypeModel,
            room_type_id,
        )

        if model is None:
            return None

        return self._to_domain(model)

    def update(self, room_type: RoomType) -> bool:
        model = self.session.get(
            RoomTypeModel,
            room_type.id,
        )

        if model is None:
            return False

        model.name = room_type.name
        model.description = room_type.description
        model.max_guests = room_type.max_guests

        try:
            self.session.commit()
            return True
        except Exception:
            self.session.rollback()
            raise