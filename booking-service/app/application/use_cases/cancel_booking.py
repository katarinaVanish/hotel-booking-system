
from datetime import datetime, timezone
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

from app.domain.entities.cancellation_info import (
    CancellationInfo,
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
    BookingCancelled,
    create_event,
)


class CancelBooking:

    def __init__(
        self,
        repository: BookingRepository,
        availability_gateway: AvailabilityGateway,
        payment_gateway: PaymentGateway,
        event_publisher: EventPublisher | None = None,
    ):
        self.repository = repository
        self.availability_gateway = availability_gateway
        self.payment_gateway = payment_gateway
        self.event_publisher = event_publisher

    def execute(
        self,
        booking_id: UUID,
        reason: str,
    ):

        booking = self.repository.get_by_id(
            BookingId(booking_id)
        )

        if booking is None:
            raise BookingNotFoundError("Booking not found")

        if booking.status not in {
            BookingStatus.PENDING,
            BookingStatus.AWAITING_PAYMENT,
            BookingStatus.CONFIRMED,
        }:
            raise InvalidBookingStateError(
                "This booking cannot be cancelled"
            )

        refund_id = None

        if booking.status == BookingStatus.CONFIRMED:
            if booking.payment_id is None:
                raise InvalidBookingStateError(
                    "Confirmed booking has no payment ID"
                )

            refund = self.payment_gateway.refund(
                booking.payment_id
            )

            refund_id = refund.refund_id

        self.availability_gateway.release_reservation(
            booking.availability_reservation_id
        )

        cancellation_info = CancellationInfo(
            reason=reason,
            cancelled_at=datetime.now(timezone.utc),
            refund_id=refund_id,
        )

        booking.cancel(cancellation_info)

        self.repository.update(booking)

        if self.event_publisher is not None:
            self.event_publisher.publish(
                create_event(
                    BookingCancelled,
                    booking_id=booking.booking_id,
                    reason=reason,
                    refund_id=refund_id,
                )
            )

        return booking_to_dto(booking)