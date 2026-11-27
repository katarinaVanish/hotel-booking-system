from uuid import UUID

from sqlalchemy.orm import Session

from app.domain.entities.promotion import Promotion
from app.domain.repositories.promotion_repository import PromotionRepository
from app.infrastructure.persistence.promotion_model import PromotionModel


class SQLAlchemyPromotionRepository(PromotionRepository):

    def __init__(self, db: Session):
        self.db = db

    def add(self, promotion: Promotion) -> None:
        model = PromotionModel(
            id=promotion.id,
            hotel_id=promotion.hotel_id,
            name=promotion.name,
            description=promotion.description,
            discount_percent=promotion.discount_percent,
            start_date=promotion.start_date,
            end_date=promotion.end_date,
            is_active=promotion.is_active
        )

        try:
            self.db.add(model)
            self.db.commit()
        except Exception:
            self.db.rollback()
            raise

    def get_by_id(self, promotion_id: UUID) -> Promotion | None:
        model = self.db.query(PromotionModel).filter(
            PromotionModel.id == promotion_id
        ).first()

        if model is None:
            return None

        return Promotion(
            id=model.id,
            hotel_id=model.hotel_id,
            name=model.name,
            description=model.description,
            discount_percent=model.discount_percent,
            start_date=model.start_date,
            end_date=model.end_date,
            is_active=model.is_active
        )

    def update(self, promotion: Promotion) -> None:
        model = self.db.query(PromotionModel).filter(
            PromotionModel.id == promotion.id
        ).first()

        if model is None:
            return

        try:
            model.hotel_id = promotion.hotel_id
            model.name = promotion.name
            model.description = promotion.description
            model.discount_percent = promotion.discount_percent
            model.start_date = promotion.start_date
            model.end_date = promotion.end_date
            model.is_active = promotion.is_active

            self.db.commit()
        except Exception:
            self.db.rollback()
            raise

    def delete(self, promotion_id: UUID) -> None:
        model = self.db.query(PromotionModel).filter(
            PromotionModel.id == promotion_id
        ).first()

        if model is None:
            return

        try:
            self.db.delete(model)
            self.db.commit()
        except Exception:
            self.db.rollback()
            raise