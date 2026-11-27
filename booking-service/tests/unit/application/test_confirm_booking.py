
from types import SimpleNamespace
from unittest.mock import Mock
from uuid import uuid4

import pytest

from app.application.use_cases.confirm_booking import ConfirmBooking
from app.domain.exceptions.booking_exceptions import (
    BookingNotFoundError,
    InvalidBookingStateError,
)
from app.domain.value_objects.booking_status import BookingStatus


@pytest.fixture
def confirm_dependencies():
    repository = Mock()
    payment_gateway = Mock()
    availability_gateway = Mock()
    event_publisher = Mock()

    payment_id = uuid4()
    payment_gateway.charge.return_value = SimpleNamespace(
        payment_id=payment_id,
    )

    return (
        repository,
        payment_gateway,
        availability_gateway,
        event_publisher,
        payment_id,
    )


def test_confirm_booking_success(
    awaiting_payment_booking,
    confirm_dependencies,
):
    (
        repository,
        payment,
        availability,
        publisher,
        payment_id,
    ) = confirm_dependencies

    repository.get_by_id.return_value = awaiting_payment_booking

    result = ConfirmBooking(
        repository,
        payment,
        availability,
        publisher,
    ).execute(awaiting_payment_booking.booking_id.value)

    assert awaiting_payment_booking.status == BookingStatus.CONFIRMED
    assert awaiting_payment_booking.payment_id == payment_id

    payment.charge.assert_called_once()
    availability.confirm_reservation.assert_called_once_with(
        awaiting_payment_booking.availability_reservation_id
    )
    repository.update.assert_called_once_with(
        awaiting_payment_booking
    )
    publisher.publish.assert_called_once()

    assert result.booking_id == awaiting_payment_booking.booking_id.value


def test_confirm_booking_without_event_publisher(
    awaiting_payment_booking,
    confirm_dependencies,
):
    repository, payment, availability, _, payment_id = (
        confirm_dependencies
    )
    repository.get_by_id.return_value = awaiting_payment_booking

    result = ConfirmBooking(
        repository,
        payment,
        availability,
    ).execute(awaiting_payment_booking.booking_id.value)

    assert result.booking_id == awaiting_payment_booking.booking_id.value
    assert awaiting_payment_booking.payment_id == payment_id


def test_confirm_booking_not_found(confirm_dependencies):
    repository, payment, availability, publisher, _ = (
        confirm_dependencies
    )
    repository.get_by_id.return_value = None

    with pytest.raises(BookingNotFoundError):
        ConfirmBooking(
            repository,
            payment,
            availability,
            publisher,
        ).execute(uuid4())

    payment.charge.assert_not_called()
    availability.confirm_reservation.assert_not_called()


def test_confirm_booking_invalid_status(
    booking,
    confirm_dependencies,
):
    repository, payment, availability, publisher, _ = (
        confirm_dependencies
    )
    repository.get_by_id.return_value = booking

    with pytest.raises(InvalidBookingStateError):
        ConfirmBooking(
            repository,
            payment,
            availability,
            publisher,
        ).execute(booking.booking_id.value)

    payment.charge.assert_not_called()
    availability.confirm_reservation.assert_not_called()


def test_confirm_booking_refunds_if_availability_confirmation_fails(
    awaiting_payment_booking,
    confirm_dependencies,
):
    repository, payment, availability, publisher, payment_id = (
        confirm_dependencies
    )
    repository.get_by_id.return_value = awaiting_payment_booking
    availability.confirm_reservation.side_effect = RuntimeError(
        "Availability confirmation failed"
    )

    with pytest.raises(
        RuntimeError,
        match="Availability confirmation failed",
    ):
        ConfirmBooking(
            repository,
            payment,
            availability,
            publisher,
        ).execute(awaiting_payment_booking.booking_id.value)

    payment.refund.assert_called_once_with(payment_id)
    repository.update.assert_not_called()
    publisher.publish.assert_not_called()


def test_confirm_booking_payment_error(
    awaiting_payment_booking,
    confirm_dependencies,
):
    repository, payment, availability, publisher, _ = (
        confirm_dependencies
    )
    repository.get_by_id.return_value = awaiting_payment_booking
    payment.charge.side_effect = RuntimeError("Payment failed")

    with pytest.raises(RuntimeError, match="Payment failed"):
        ConfirmBooking(
            repository,
            payment,
            availability,
            publisher,
        ).execute(awaiting_payment_booking.booking_id.value)

    availability.confirm_reservation.assert_not_called()
    repository.update.assert_not_called()
    publisher.publish.assert_not_called()
