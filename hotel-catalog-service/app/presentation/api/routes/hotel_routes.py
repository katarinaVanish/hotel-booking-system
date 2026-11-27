
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, Response, status

from app.presentation.api.schemas import (
    HotelCreate,
    HotelUpdate,
    HotelResponse,
)

from app.presentation.api.dependencies import (
    get_create_hotel,
    get_get_hotels,
    get_get_hotel,
    get_update_hotel,
    get_delete_hotel,
)

from app.application.use_cases.create_hotel import CreateHotel
from app.application.use_cases.get_hotels import GetHotels
from app.application.use_cases.get_hotel import GetHotel
from app.application.use_cases.update_hotel import UpdateHotel
from app.application.use_cases.delete_hotel import DeleteHotel


router = APIRouter(
    prefix="/hotels",
    tags=["Hotels"],
)


@router.post(
    "",
    response_model=HotelResponse,
    status_code=status.HTTP_201_CREATED,
)
def create_hotel(
    hotel_data: HotelCreate,
    use_case: CreateHotel = Depends(get_create_hotel),
):
    return use_case.execute(
        name=hotel_data.name,
        description=hotel_data.description,
        address=hotel_data.address,
        city=hotel_data.city,
        country=hotel_data.country,
        star_rating=hotel_data.star_rating,
    )


@router.get(
    "",
    response_model=list[HotelResponse],
)
def get_hotels(
    use_case: GetHotels = Depends(get_get_hotels),
):
    return use_case.execute()


@router.get(
    "/{hotel_id}",
    response_model=HotelResponse,
)
def get_hotel(
    hotel_id: UUID,
    use_case: GetHotel = Depends(get_get_hotel),
):
    try:
        return use_case.execute(hotel_id)
    except ValueError:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Hotel not found",
        )


@router.put(
    "/{hotel_id}",
    response_model=HotelResponse,
)
def update_hotel(
    hotel_id: UUID,
    hotel_data: HotelUpdate,
    use_case: UpdateHotel = Depends(get_update_hotel),
):
    try:
        return use_case.execute(
            hotel_id=hotel_id,
            name=hotel_data.name,
            description=hotel_data.description,
            address=hotel_data.address,
            city=hotel_data.city,
            country=hotel_data.country,
            star_rating=hotel_data.star_rating,
        )
    except ValueError:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Hotel not found",
        )


@router.delete(
    "/{hotel_id}",
    status_code=status.HTTP_204_NO_CONTENT,
)
def delete_hotel(
    hotel_id: UUID,
    use_case: DeleteHotel = Depends(get_delete_hotel),
):
    try:
        use_case.execute(hotel_id)
    except ValueError:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Hotel not found",
        )

    return Response(status_code=status.HTTP_204_NO_CONTENT)
