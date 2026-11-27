from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, status

from app.presentation.api.schemas import (
    PromotionCreate,
    PromotionResponse,
)

from app.presentation.api.dependencies import (
    get_create_promotion,
    get_activate_promotion,
    get_deactivate_promotion,
)

from app.application.use_cases.create_promotion import CreatePromotion
from app.application.use_cases.activate_promotion import ActivatePromotion
from app.application.use_cases.deactivate_promotion import DeactivatePromotion


router = APIRouter(
    prefix="/promotions",
    tags=["Promotions"],
)


@router.post(
    "",
    response_model=PromotionResponse,
    status_code=status.HTTP_201_CREATED,
)
def create_promotion(
    promotion_data: PromotionCreate,
    use_case: CreatePromotion = Depends(get_create_promotion),
):
    try:
        return use_case.execute(
            hotel_id=promotion_data.hotel_id,
            name=promotion_data.name,
            description=promotion_data.description,
            discount_percent=promotion_data.discount_percent,
            start_date=promotion_data.start_date,
            end_date=promotion_data.end_date,
        )
    except ValueError as exc:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(exc),
        )


@router.patch(
    "/{promotion_id}/activate",
    response_model=PromotionResponse,
)
def activate_promotion(
    promotion_id: UUID,
    use_case: ActivatePromotion = Depends(get_activate_promotion),
):
    try:
        return use_case.execute(promotion_id)
    except ValueError:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Promotion not found",
        )


@router.patch(
    "/{promotion_id}/deactivate",
    response_model=PromotionResponse,
)
def deactivate_promotion(
    promotion_id: UUID,
    use_case: DeactivatePromotion = Depends(get_deactivate_promotion),
):
    try:
        return use_case.execute(promotion_id)
    except ValueError:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Promotion not found",
        )