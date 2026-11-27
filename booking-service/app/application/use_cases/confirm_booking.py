
from uuid import UUID

from app.application.dto.mappers import booking_to_dto

from app.application.interfaces.payment_gateway import (
    PaymentGateway,
)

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

from app.domain.exceptions.booking_exceptions import (
    BookingNotFoundError,
    InvalidBookingStateError,
)

from app.domain.events.booking_events import (
    BookingConfirmed,
    create_event,
)


class ConfirmBooking:

    def __init__(
        self,
        repository: BookingRepository,
        payment_gateway: PaymentGateway,
        availability_gateway: AvailabilityGateway,
        event_publisher: EventPublisher | None = None,
    ):
        self.repository = repository
        self.payment_gateway = payment_gateway
        self.availability_gateway = availability_gateway
        self.event_publisher = event_publisher

    def execute(self, booking_id: UUID):

        booking = self.repository.get_by_id(
            BookingId(booking_id)
        )

        if booking is None:
            raise BookingNotFoundError("Booking not found")

        if booking.status != BookingStatus.AWAITING_PAYMENT:
            raise InvalidBookingStateError(
                "Booking is not awaiting payment"
            )

        payment = self.payment_gateway.charge(
            booking_id=booking.booking_id.value,
            user_id=booking.user_id.value,
            amount=booking.total_price.amount,
            currency=booking.total_price.currency,
        )

        try:
            self.availability_gateway.confirm_reservation(
                booking.availability_reservation_id
            )
        except Exception:
            # Compensation if availability confirmation fails.
            self.payment_gateway.refund(payment.payment_id)
            raise

        booking.confirm(payment.payment_id)

        self.repository.update(booking)

        if self.event_publisher is not None:
            self.event_publisher.publish(
                create_event(
                    BookingConfirmed,
                    booking_id=booking.booking_id,
                    payment_id=payment.payment_id,
                )
            )

        return booking_to_dto(booking)