from app.application.dto.booking_dto import (
    BookingDTO,
    GuestDTO,
)

from app.domain.entities.booking import Booking


def booking_to_dto(booking: Booking) -> BookingDTO:
    return BookingDTO(
        booking_id=booking.booking_id.value,
        user_id=booking.user_id.value,
        room_id=booking.room_id.value,
        availability_reservation_id=(
            booking.availability_reservation_id
        ),
        check_in=booking.stay_period.check_in,
        check_out=booking.stay_period.check_out,
        nights=booking.stay_period.nights,
        total_price=booking.total_price.amount,
        currency=booking.total_price.currency,
        status=booking.status,
        payment_id=booking.payment_id,
        guests=[
            GuestDTO(
                guest_id=guest.guest_id,
                full_name=guest.full_name,
                email=guest.email,
                phone=guest.phone,
            )
            for guest in booking.guests
        ],
        created_at=booking.created_at,
        updated_at=booking.updated_at,
    )