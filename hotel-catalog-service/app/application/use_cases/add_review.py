from uuid import UUID

from app.domain.entities.review import Review
from app.domain.repositories.review_repository import ReviewRepository


class AddReview:

    def __init__(self, repository: ReviewRepository):
        self.repository = repository

    def execute(
        self,
        hotel_id: UUID,
        author_id: UUID,
        rating: int,
        comment: str,
    ) -> Review:

        review = Review(
            hotel_id=hotel_id,
            author_id=author_id,
            rating=rating,
            comment=comment,
        )

        self.repository.add(review)

        return review