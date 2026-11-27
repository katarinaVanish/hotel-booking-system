from uuid import UUID

from fastapi import APIRouter, Depends, status

from app.application.dto.booking_dto import (
    CreateBookingDTO,
    GuestInputDTO,
)

from app.application.use_cases.create_booking import CreateBooking
from app.application.use_cases.get_booking import GetBooking
from app.application.use_cases.get_user_bookings import GetUserBookings
from app.application.use_cases.confirm_booking import ConfirmBooking
from app.application.use_cases.cancel_booking import CancelBooking
from app.application.use_cases.complete_booking import CompleteBooking
from app.application.use_cases.change_booking_dates import ChangeBookingDates

from app.application.sagas.booking_saga import BookingSagaOrchestrator

from app.presentation.api.schemas import (
    CreateBookingRequest,
    BookingResponse,
    GuestResponse,
    CancelBookingRequest,
    ChangeBookingDatesRequest,
)

from app.presentation.api.dependencies import (
    get_create_booking,
    get_get_booking,
    get_get_user_bookings,
    get_confirm_booking,
    get_cancel_booking,
    get_complete_booking,
    get_change_booking_dates,
    get_booking_saga,
)

from app.domain.value_objects.booking_id import BookingId


router = APIRouter(
    prefix="/bookings",
    tags=["Bookings"],
)


@router.post(
    "",
    response_model=BookingResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Create a booking",
)
def create_booking(
    request: CreateBookingRequest,
    use_case: CreateBooking = Depends(get_create_booking),
):
    dto = CreateBookingDTO(
        user_id=request.user_id,
        room_id=request.room_id,
        check_in=request.check_in,
        check_out=request.check_out,
        total_price=request.total_price,
        currency=request.currency,
        guests=[
            GuestInputDTO(
                full_name=guest.full_name,
                email=str(guest.email),
                phone=guest.phone,
            )
            for guest in request.guests
        ],
    )

    result = use_case.execute(dto)

    return BookingResponse.model_validate(result)

@router.post(
    "/saga",
    response_model=BookingResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Create booking using Saga orchestration",
)
def create_booking_saga(
    request: CreateBookingRequest,
    saga: BookingSagaOrchestrator = Depends(get_booking_saga),
):
    dto = CreateBookingDTO(
        user_id=request.user_id,
        room_id=request.room_id,
        check_in=request.check_in,
        check_out=request.check_out,
        total_price=request.total_price,
        currency=request.currency,
        guests=[
            GuestInputDTO(
                full_name=guest.full_name,
                email=str(guest.email),
                phone=guest.phone,
            )
            for guest in request.guests
        ],
    )

    result = saga.execute(dto)

    booking = saga.booking_repository.get_by_id(
        BookingId(result.booking_id)
    )

    if booking is None:
        raise RuntimeError(
            "Booking was not found after successful Saga execution"
        )

    from app.application.dto.mappers import booking_to_dto

    return BookingResponse.model_validate(
        booking_to_dto(booking)
    )

@router.get(
    "/{booking_id}",
    response_model=BookingResponse,
    summary="Get booking by ID",
)
def get_booking(
    booking_id: UUID,
    use_case: GetBooking = Depends(get_get_booking),
):
    result = use_case.execute(booking_id)

    return BookingResponse.model_validate(result)


@router.get(
    "/user/{user_id}",
    response_model=list[BookingResponse],
    summary="Get all bookings of a user",
)
def get_user_bookings(
    user_id: UUID,
    use_case: GetUserBookings = Depends(get_get_user_bookings),
):
    results = use_case.execute(user_id)

    return [
        BookingResponse.model_validate(booking)
        for booking in results
    ]


@router.post(
    "/{booking_id}/confirm",
    response_model=BookingResponse,
    summary="Confirm booking",
)
def confirm_booking(
    booking_id: UUID,
    use_case: ConfirmBooking = Depends(get_confirm_booking),
):
    result = use_case.execute(booking_id)

    return BookingResponse.model_validate(result)


@router.post(
    "/{booking_id}/cancel",
    response_model=BookingResponse,
    summary="Cancel booking",
)
def cancel_booking(
    booking_id: UUID,
    request: CancelBookingRequest,
    use_case: CancelBooking = Depends(get_cancel_booking),
):
    result = use_case.execute(
        booking_id=booking_id,
        reason=request.reason,
    )

    return BookingResponse.model_validate(result)


@router.post(
    "/{booking_id}/complete",
    response_model=BookingResponse,
    summary="Complete booking",
)
def complete_booking(
    booking_id: UUID,
    use_case: CompleteBooking = Depends(get_complete_booking),
):
    result = use_case.execute(booking_id)

    return BookingResponse.model_validate(result)


@router.patch(
    "/{booking_id}/dates",
    response_model=BookingResponse,
    summary="Change booking dates",
)
def change_booking_dates(
    booking_id: UUID,
    request: ChangeBookingDatesRequest,
    use_case: ChangeBookingDates = Depends(get_change_booking_dates),
):
    result = use_case.execute(
        booking_id=booking_id,
        new_check_in=request.new_check_in,
        new_check_out=request.new_check_out,
    )

    return BookingResponse.model_validate(result)
