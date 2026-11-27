from datetime import date
from uuid import UUID

from app.application.dto.mappers import booking_to_dto

from app.application.interfaces.availability_gateway import (
    AvailabilityGateway,
)

from app.application.interfaces.event_publisher import (
    EventPublisher,
)

from app.domain.repositories.booking_repository import (
    BookingRepository,
)

from app.domain.value_objects.booking_id import BookingId
from app.domain.value_objects.booking_status import BookingStatus
from app.domain.value_objects.stay_period import StayPeriod

from app.domain.exceptions.booking_exceptions import (
    BookingNotFoundError,
    InvalidBookingStateError,
)

from app.domain.events.booking_events import (
    BookingDatesChanged,
    create_event,
)


class ChangeBookingDates:

    def __init__(
        self,
        repository: BookingRepository,
        availability_gateway: AvailabilityGateway,
        event_publisher: EventPublisher | None = None,
    ):
        self.repository = repository
        self.availability_gateway = availability_gateway
        self.event_publisher = event_publisher

    def execute(
        self,
        booking_id: UUID,
        new_check_in: date,
        new_check_out: date,
    ):

        booking = self.repository.get_by_id(
            BookingId(booking_id)
        )

        if booking is None:
            raise BookingNotFoundError("Booking not found")

        if booking.status not in {
            BookingStatus.PENDING,
            BookingStatus.AWAITING_PAYMENT,
        }:
            raise InvalidBookingStateError(
                "Dates can only be changed before confirmation"
            )

        new_period = StayPeriod(
            check_in=new_check_in,
            check_out=new_check_out,
        )

        old_period = booking.stay_period
        old_reservation_id = booking.availability_reservation_id

        if old_period == new_period:
            return booking_to_dto(booking)

        self.availability_gateway.release_reservation(
            old_reservation_id
        )

        try:
            new_reservation = self.availability_gateway.reserve_room(
                room_id=booking.room_id.value,
                start_date=new_check_in,
                end_date=new_check_out,
            )
        except Exception:
            # Try to restore the original reservation.
            restored_reservation = (
                self.availability_gateway.reserve_room(
                    room_id=booking.room_id.value,
                    start_date=old_period.check_in,
                    end_date=old_period.check_out,
                )
            )

            booking.availability_reservation_id = (
                restored_reservation.reservation_id
            )

            self.repository.update(booking)
            raise

        booking.stay_period = new_period
        booking.availability_reservation_id = (
            new_reservation.reservation_id
        )

        self.repository.update(booking)

        if self.event_publisher is not None:
            self.event_publisher.publish(
                create_event(
                    BookingDatesChanged,
                    booking_id=booking.booking_id,
                    old_check_in=old_period.check_in,
                    old_check_out=old_period.check_out,
                    new_check_in=new_period.check_in,
                    new_check_out=new_period.check_out,
                )
            )

        return booking_to_dto(booking)