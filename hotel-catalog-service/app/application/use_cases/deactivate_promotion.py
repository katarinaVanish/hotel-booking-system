from uuid import UUID

from app.domain.entities.promotion import Promotion
from app.domain.repositories.promotion_repository import PromotionRepository


class DeactivatePromotion:

    def __init__(self, repository: PromotionRepository):
        self.repository = repository

    def execute(self, promotion_id: UUID) -> Promotion:

        promotion = self.repository.get_by_id(promotion_id)

        if promotion is None:
            raise ValueError("Promotion not found")

        promotion.deactivate()

        self.repository.update(promotion)

        return promotion