from uuid import UUID

from app.domain.repositories.review_repository import ReviewRepository


class DeleteReview:

    def __init__(self, repository: ReviewRepository):
        self.repository = repository

    def execute(self, review_id: UUID) -> None:

        review = self.repository.get_by_id(review_id)

        if review is None:
            raise ValueError("Review not found")

        self.repository.delete(review_id)