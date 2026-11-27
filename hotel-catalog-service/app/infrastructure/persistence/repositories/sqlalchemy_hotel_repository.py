from uuid import UUID

from sqlalchemy.orm import Session

from app.domain.entities.hotel import Hotel
from app.domain.repositories.hotel_repository import HotelRepository
from app.infrastructure.persistence.hotel_model import HotelModel


class SQLAlchemyHotelRepository(HotelRepository):

    def __init__(self, session: Session):
        self.session = session

    @staticmethod
    def _to_domain(model: HotelModel) -> Hotel:
        return Hotel(
            id=model.id,
            name=model.name,
            description=model.description,
            address=model.address,
            city=model.city,
            country=model.country,
            star_rating=model.star_rating,
            is_active=model.is_active,
            created_at=model.created_at,
            updated_at=model.updated_at,
        )

    def add(self, hotel: Hotel) -> None:
        model = HotelModel(
            id=hotel.id,
            name=hotel.name,
            description=hotel.description,
            address=hotel.address,
            city=hotel.city,
            country=hotel.country,
            star_rating=hotel.star_rating,
            is_active=hotel.is_active,
            created_at=hotel.created_at,
            updated_at=hotel.updated_at,
        )

        try:
            self.session.add(model)
            self.session.commit()
        except Exception:
            self.session.rollback()
            raise

    def get_all(self) -> list[Hotel]:
        models = self.session.query(HotelModel).all()

        return [
            self._to_domain(model)
            for model in models
        ]

    def get_by_id(self, hotel_id: UUID) -> Hotel | None:
        model = self.session.get(HotelModel, hotel_id)

        if model is None:
            return None

        return self._to_domain(model)

    def update(self, hotel: Hotel) -> bool:
        model = self.session.get(HotelModel, hotel.id)

        if model is None:
            return False

        model.name = hotel.name
        model.description = hotel.description
        model.address = hotel.address
        model.city = hotel.city
        model.country = hotel.country
        model.star_rating = hotel.star_rating
        model.is_active = hotel.is_active
        model.updated_at = hotel.updated_at

        try:
            self.session.commit()
            return True
        except Exception:
            self.session.rollback()
            raise

    def delete(self, hotel_id: UUID) -> bool:
        model = self.session.get(HotelModel, hotel_id)

        if model is None:
            return False

        try:
            self.session.delete(model)
            self.session.commit()
            return True
        except Exception:
            self.session.rollback()
            raise
