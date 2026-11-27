from uuid import UUID
from datetime import date

from app.application.dto.mappers import booking_to_dto

from app.application.interfaces.event_publisher import (
    EventPublisher,
)

from app.domain.repositories.booking_repository import (
    BookingRepository,
)

from app.domain.value_objects.booking_id import BookingId
from app.domain.value_objects.booking_status import BookingStatus

from app.domain.exceptions.booking_exceptions import (
    BookingNotFoundError,
    InvalidBookingStateError,
)

from app.domain.events.booking_events import (
    BookingCompleted,
    create_event,
)


class CompleteBooking:

    def __init__(
        self,
        repository: BookingRepository,
        event_publisher: EventPublisher | None = None,
    ):
        self.repository = repository
        self.event_publisher = event_publisher

    def execute(self, booking_id: UUID):

        booking = self.repository.get_by_id(
            BookingId(booking_id)
        )

        if booking is None:
            raise BookingNotFoundError("Booking not found")

        if booking.stay_period.check_out > date.today():
            raise InvalidBookingStateError(
                "The stay period has not finished yet"
            )

        booking.complete()

        self.repository.update(booking)

        if self.event_publisher is not None:
            self.event_publisher.publish(
                create_event(
                    BookingCompleted,
                    booking_id=booking.booking_id,
                )
            )

        return booking_to_dto(booking)