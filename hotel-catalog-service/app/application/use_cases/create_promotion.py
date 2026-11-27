from datetime import date
from uuid import UUID

from app.domain.entities.promotion import Promotion
from app.domain.repositories.promotion_repository import PromotionRepository


class CreatePromotion:

    def __init__(self, repository: PromotionRepository):
        self.repository = repository

    def execute(
        self,
        hotel_id: UUID,
        name: str,
        description: str,
        discount_percent: float,
        start_date: date,
        end_date: date,
    ) -> Promotion:

        if end_date < start_date:
            raise ValueError("End date cannot be earlier than start date")

        promotion = Promotion(
            hotel_id=hotel_id,
            name=name,
            description=description,
            discount_percent=discount_percent,
            start_date=start_date,
            end_date=end_date,
        )

        self.repository.add(promotion)

        return promotion