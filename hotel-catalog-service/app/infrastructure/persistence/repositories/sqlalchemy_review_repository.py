from uuid import UUID

from sqlalchemy.orm import Session

from app.domain.entities.review import Review
from app.domain.repositories.review_repository import ReviewRepository
from app.infrastructure.persistence.review_model import ReviewModel


class SQLAlchemyReviewRepository(ReviewRepository):

    def __init__(self, db: Session):
        self.db = db

    def add(self, review: Review) -> None:
        model = ReviewModel(
            id=review.id,
            hotel_id=review.hotel_id,
            author_id=review.author_id,
            rating=review.rating,
            comment=review.comment,
            created_at=review.created_at,
            updated_at=review.updated_at,
        )

        try:
            self.db.add(model)
            self.db.commit()
        except Exception:
            self.db.rollback()
            raise

    def get_by_id(self, review_id: UUID) -> Review | None:
        model = self.db.query(ReviewModel).filter(
            ReviewModel.id == review_id
        ).first()

        if model is None:
            return None

        return Review(
            id=model.id,
            hotel_id=model.hotel_id,
            author_id=model.author_id,
            rating=model.rating,
            comment=model.comment,
            created_at=model.created_at,
            updated_at=model.updated_at,
        )

    def update(self, review: Review) -> None:
        model = self.db.query(ReviewModel).filter(
            ReviewModel.id == review.id
        ).first()

        if model is None:
            return

        try:
            model.rating = review.rating
            model.comment = review.comment
            model.updated_at = review.updated_at

            self.db.commit()
        except Exception:
            self.db.rollback()
            raise

    def delete(self, review_id: UUID) -> None:
        model = self.db.query(ReviewModel).filter(
            ReviewModel.id == review_id
        ).first()

        if model is None:
            return

        try:
            self.db.delete(model)
            self.db.commit()
        except Exception:
            self.db.rollback()
            raise