from datetime import date
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, Query

from app.application.use_cases.check_room_availability import (
    CheckRoomAvailability,
)
from app.domain.value_objects.date_range import DateRange
from app.domain.value_objects.room_id import RoomId
from app.presentation.api.dependencies import get_check_room_availability
from app.presentation.api.schemas import AvailabilityCheckResponse


router = APIRouter(
    prefix="/availability",
    tags=["Availability"],
)


@router.get("", response_model=AvailabilityCheckResponse)
def check_availability(
    room_id: UUID = Query(...),
    start_date: date = Query(...),
    end_date: date = Query(...),
    use_case: CheckRoomAvailability = Depends(
        get_check_room_availability
    ),
):
    try:
        date_range = DateRange(
            start_date=start_date,
            end_date=end_date,
        )
    except ValueError as error:
        raise HTTPException(
            status_code=422,
            detail=str(error),
        )

    result = use_case.execute(
        room_id=RoomId(room_id),
        date_range=date_range,
    )

    return AvailabilityCheckResponse(
        room_id=result.room_id,
        start_date=result.start_date,
        end_date=result.end_date,
        is_available=result.is_available,
    )