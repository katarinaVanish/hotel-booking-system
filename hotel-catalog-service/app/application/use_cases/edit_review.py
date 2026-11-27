from uuid import UUID

from app.domain.entities.review import Review
from app.domain.repositories.review_repository import ReviewRepository


class EditReview:

    def __init__(self, repository: ReviewRepository):
        self.repository = repository

    def execute(
        self,
        review_id: UUID,
        rating: int,
        comment: str,
    ) -> Review:

        review = self.repository.get_by_id(review_id)

        if review is None:
            raise ValueError("Review not found")

        review.edit(
            rating=rating,
            comment=comment,
        )

        self.repository.update(review)

        return review