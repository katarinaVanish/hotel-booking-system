from sqlalchemy.orm import Session

from fastapi import Depends

from app.infrastructure.persistence.database import get_db

from app.infrastructure.persistence.repositories.sqlalchemy_booking_repository import (
    SQLAlchemyBookingRepository,
)

from app.infrastructure.persistence.repositories.outbox_repository import (
    OutboxRepository,
)

from app.infrastructure.external_services.availability_client import (
    AvailabilityServiceClient,
)

from app.infrastructure.external_services.payment_client import (
    PaymentServiceClient,
)

from app.infrastructure.messaging.logging_event_publisher import (
    LoggingEventPublisher,
)

from app.infrastructure.persistence.database import get_db

from app.application.use_cases.create_booking import CreateBooking
from app.application.use_cases.get_booking import GetBooking
from app.application.use_cases.get_user_bookings import GetUserBookings
from app.application.use_cases.confirm_booking import ConfirmBooking
from app.application.use_cases.cancel_booking import CancelBooking
from app.application.use_cases.complete_booking import CompleteBooking
from app.application.use_cases.change_booking_dates import ChangeBookingDates

from app.application.sagas.booking_saga import BookingSagaOrchestrator

def get_booking_repository(
    db: Session = Depends(get_db),
):
    return SQLAlchemyBookingRepository(db)


def get_availability_gateway():
    return AvailabilityServiceClient()


def get_payment_gateway():
    return PaymentServiceClient()


def get_event_publisher():
    return LoggingEventPublisher()


def get_create_booking(
    db: Session = Depends(get_db),
    repository=Depends(get_booking_repository),
    availability_gateway=Depends(get_availability_gateway),
):
    return CreateBooking(
        repository=repository,
        availability_gateway=availability_gateway,
        db=db,
    )


def get_get_booking(
    repository=Depends(get_booking_repository),
):
    return GetBooking(repository=repository)


def get_get_user_bookings(
    repository=Depends(get_booking_repository),
):
    return GetUserBookings(repository=repository)


def get_confirm_booking(
    repository=Depends(get_booking_repository),
    payment_gateway=Depends(get_payment_gateway),
    availability_gateway=Depends(get_availability_gateway),
    event_publisher=Depends(get_event_publisher),
):
    return ConfirmBooking(
        repository=repository,
        payment_gateway=payment_gateway,
        availability_gateway=availability_gateway,
        event_publisher=event_publisher,
    )


def get_cancel_booking(
    repository=Depends(get_booking_repository),
    availability_gateway=Depends(get_availability_gateway),
    payment_gateway=Depends(get_payment_gateway),
    event_publisher=Depends(get_event_publisher),
):
    return CancelBooking(
        repository=repository,
        availability_gateway=availability_gateway,
        payment_gateway=payment_gateway,
        event_publisher=event_publisher,
    )


def get_complete_booking(
    repository=Depends(get_booking_repository),
    event_publisher=Depends(get_event_publisher),
):
    return CompleteBooking(
        repository=repository,
        event_publisher=event_publisher,
    )


def get_change_booking_dates(
    repository=Depends(get_booking_repository),
    availability_gateway=Depends(get_availability_gateway),
    event_publisher=Depends(get_event_publisher),
):
    return ChangeBookingDates(
        repository=repository,
        availability_gateway=availability_gateway,
        event_publisher=event_publisher,
    )

def get_outbox_repository(
    db: Session = Depends(get_db),
):
    return OutboxRepository(db)

def get_booking_saga(
    repository=Depends(get_booking_repository),
    availability_gateway=Depends(get_availability_gateway),
    payment_gateway=Depends(get_payment_gateway),
    outbox_repository=Depends(get_outbox_repository),
):
    return BookingSagaOrchestrator(
        booking_repository=repository,
        availability_gateway=availability_gateway,
        payment_gateway=payment_gateway,
        outbox_repository=outbox_repository,
    )