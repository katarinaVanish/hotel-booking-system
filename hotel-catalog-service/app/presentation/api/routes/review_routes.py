from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, Response, status

from app.presentation.api.schemas import (
    ReviewCreate,
    ReviewUpdate,
    ReviewResponse,
)

from app.presentation.api.dependencies import (
    get_add_review,
    get_edit_review,
    get_delete_review,
)

from app.application.use_cases.add_review import AddReview
from app.application.use_cases.edit_review import EditReview
from app.application.use_cases.delete_review import DeleteReview


router = APIRouter(
    tags=["Reviews"],
)


@router.post(
    "/hotels/{hotel_id}/reviews",
    response_model=ReviewResponse,
    status_code=status.HTTP_201_CREATED,
)
def add_review(
    hotel_id: UUID,
    review_data: ReviewCreate,
    use_case: AddReview = Depends(get_add_review),
):
    return use_case.execute(
        hotel_id=hotel_id,
        author_id=review_data.author_id,
        rating=review_data.rating,
        comment=review_data.comment,
    )


@router.put(
    "/reviews/{review_id}",
    response_model=ReviewResponse,
)
def edit_review(
    review_id: UUID,
    review_data: ReviewUpdate,
    use_case: EditReview = Depends(get_edit_review),
):
    try:
        return use_case.execute(
            review_id=review_id,
            rating=review_data.rating,
            comment=review_data.comment,
        )
    except ValueError:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Review not found",
        )


@router.delete(
    "/reviews/{review_id}",
    status_code=status.HTTP_204_NO_CONTENT,
)
def delete_review(
    review_id: UUID,
    use_case: DeleteReview = Depends(get_delete_review),
):
    try:
        use_case.execute(review_id)
    except ValueError:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Review not found",
        )

    return Response(status_code=status.HTTP_204_NO_CONTENT)