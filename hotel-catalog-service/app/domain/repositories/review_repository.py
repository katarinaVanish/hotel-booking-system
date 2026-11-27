from abc import ABC, abstractmethod
from uuid import UUID

from app.domain.entities.review import Review


class ReviewRepository(ABC):

    @abstractmethod
    def add(self, review: Review) -> None:
        pass

    @abstractmethod
    def get_by_id(self, review_id: UUID) -> Review | None:
        pass

    @abstractmethod
    def update(self, review: Review) -> None:
        pass

    @abstractmethod
    def delete(self, review_id: UUID) -> None:
        pass