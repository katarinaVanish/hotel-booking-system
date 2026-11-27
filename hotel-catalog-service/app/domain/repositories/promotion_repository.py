from abc import ABC, abstractmethod
from uuid import UUID

from app.domain.entities.promotion import Promotion


class PromotionRepository(ABC):

    @abstractmethod
    def add(self, promotion: Promotion) -> None:
        pass

    @abstractmethod
    def get_by_id(self, promotion_id: UUID) -> Promotion | None:
        pass

    @abstractmethod
    def update(self, promotion: Promotion) -> None:
        pass

    @abstractmethod
    def delete(self, promotion_id: UUID) -> None:
        pass