from uuid import UUID

from fastapi import APIRouter, Depends, status

from app.application.use_cases import (
    ReserveRoom,
    GetReservation,
    ReleaseRoom,
    ConfirmReservation,
)
from app.domain.value_objects.date_range import DateRange
from app.domain.value_objects.room_id import RoomId
from app.presentation.api.dependencies import (
    get_reserve_room,
    get_get_reservation,
    get_release_room,
    get_confirm_reservation,
)
from app.presentation.api.schemas import (
    ReservationCreateRequest,
    ReservationResponse,
)


router = APIRouter(
    prefix="/reservations",
    tags=["Reservations"],
)


@router.post(
    "",
    response_model=ReservationResponse,
    status_code=status.HTTP_201_CREATED,
)
def create_reservation(
    request: ReservationCreateRequest,
    use_case: ReserveRoom = Depends(get_reserve_room),
):
    date_range = DateRange(
        start_date=request.start_date,
        end_date=request.end_date,
    )

    result = use_case.execute(
        room_id=RoomId(request.room_id),
        date_range=date_range,
    )

    return ReservationResponse(
        reservation_id=result.reservation_id,
        room_id=result.room_id,
        start_date=result.start_date,
        end_date=result.end_date,
        status=result.status,
        expires_at=result.expires_at,
    )


@router.get(
    "/{reservation_id}",
    response_model=ReservationResponse,
)
def get_reservation(
    reservation_id: UUID,
    use_case: GetReservation = Depends(get_get_reservation),
):
    result = use_case.execute(reservation_id)

    return ReservationResponse(
        reservation_id=result.reservation_id,
        room_id=result.room_id,
        start_date=result.start_date,
        end_date=result.end_date,
        status=result.status,
        expires_at=result.expires_at,
    )


@router.post(
    "/{reservation_id}/confirm",
    response_model=ReservationResponse,
)
def confirm_reservation(
    reservation_id: UUID,
    use_case: ConfirmReservation = Depends(
        get_confirm_reservation
    ),
):
    result = use_case.execute(reservation_id)

    return ReservationResponse(
        reservation_id=result.reservation_id,
        room_id=result.room_id,
        start_date=result.start_date,
        end_date=result.end_date,
        status=result.status,
        expires_at=result.expires_at,
    )


@router.post(
    "/{reservation_id}/release",
    response_model=ReservationResponse,
)
def release_reservation(
    reservation_id: UUID,
    use_case: ReleaseRoom = Depends(get_release_room),
):
    result = use_case.execute(reservation_id)

    return ReservationResponse(
        reservation_id=result.reservation_id,
        room_id=result.room_id,
        start_date=result.start_date,
        end_date=result.end_date,
        status=result.status,
        expires_at=result.expires_at,
    )